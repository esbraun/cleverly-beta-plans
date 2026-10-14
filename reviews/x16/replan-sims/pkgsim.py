"""Run the package lasso / learners C-TMLE on a candidate B1 law and record mutation quantities."""
import sys, json, time, warnings, contextlib
warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd
from unittest import mock
sys.path.insert(0, "/tmp/claude-0/-home-claude/d3c9fa31-f280-52ea-91c3-af644d46c0fb/scratchpad/x16-replan")
from lawlib import law_b1, truth
from limits import grid_for
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import CTMLE, TMLE, PropensityArrays
from cleverly.estimators import ctmle as C
from cleverly.learners._l1_logistic import L1Logistic

COV = ["W1", "W2", "W3", "W4"]


def logistic():
    return LogisticRegression(C=1e6, max_iter=2000, solver="lbfgs")


def settings():
    return dict(outcome_learner=logistic(), treatment_learner=logistic(), cross_fit=False,
                selection_inner_folds=2, penalty=False, estimands=("ate",), ctmle_estimand="ate",
                simultaneous=False, g_bounds=(0.025, 0.975), stratify_folds="none", max_iter=100,
                tol=1e-10, random_state=0)


@contextlib.contextmanager
def captured():
    held = []
    orig = C._Selector._indexed_candidates_path

    def spy(self, rows, train, tag):
        if train is None:
            held.append(self)
        return orig(self, rows, train, tag)

    with mock.patch.object(C._Selector, "_indexed_candidates_path", spy):
        yield held


def ate(fit):
    return float(np.mean(fit.arms[1.0]) - np.mean(fit.arms[0.0]))


def one(args):
    P, grid, entries, seed, n, which = args
    warnings.filterwarnings("ignore")
    rng = np.random.default_rng(seed)
    w, a, y, m1, m0, g = law_b1(n, rng, P)
    frame = pd.DataFrame(w, columns=COV)
    frame["A"] = a.astype(int)
    frame["Y"] = y.astype(int)
    out = {"seed": seed}
    t = time.time()
    if which == "lasso":
        est = CTMLE(strategy="lasso", lambdas=tuple(grid), selection_folds=5, **settings())
    else:
        folds = rng.permutation(np.arange(n) % 5)
        x = w
        pairs = []
        for e in entries:
            lam = grid[e - 1]
            full = L1Logistic(penalty=lam).fit(x, a.astype(int)).predict_proba(x)[:, 1]
            cv = np.full(n, np.nan)
            for f in range(5):
                h = folds == f
                cv[h] = L1Logistic(penalty=lam).fit(x[~h], a[~h].astype(int)).predict_proba(x[h])[:, 1]
            pairs.append(PropensityArrays(full=full, cv=cv))
        est = CTMLE(strategy="learners", treatment_candidates=pairs, selection_split=folds.tolist(), **settings())
    with captured() as held:
        res = est.fit(frame, outcome="Y", treatment="A", covariates=COV).single()
    sel = res.extra["ctmle"]
    chooser = held[0]
    # path rebuilt? the analysis path: reconstruct by re-running full path through chooser
    path = chooser.build_path(train=None, tag="full")
    per = [ate(c.targeted) for c in path]
    out.update(psi=float(res["ate"].psi), selected=int(sel.selected), final=sel.final, K=len(per),
               per=per, nofinal=per[sel.selected],
               plugin=float(np.mean(chooser.base.outcome.arms[1.0]) - np.mean(chooser.base.outcome.arms[0.0])),
               se=float(res["ate"].plugin_std_error) if hasattr(res["ate"], "plugin_std_error") else np.nan)
    if which == "lasso":
        st = chooser.final_step(path, 0)
        out["stuck0"] = ate(st[1].targeted) if st is not None else per[0]
        out["stuck0_final"] = None if st is None else int(st[0])
    else:
        out["stuck0"] = per[0]
    tm = TMLE(outcome_learner=logistic(), treatment_learner=logistic(), cross_fit=False,
              estimands=("ate",), g_bounds=(0.025, 0.975), random_state=0).fit(
        frame, outcome="Y", treatment="A", covariates=COV).single()["ate"]
    out["tmle_full"] = float(tm.psi)
    out["secs"] = time.time() - t
    return out


if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    P = json.loads(sys.argv[1]); which = sys.argv[2]; R = int(sys.argv[3]); outp = sys.argv[4]
    n = int(sys.argv[5]) if len(sys.argv) > 5 else 2000
    entries = json.loads(sys.argv[6]) if len(sys.argv) > 6 else [4, 8, 12, 16]
    grid = list(grid_for(P, n)) + [0.0]
    psi0, _ = truth(law_b1, P)
    args = [(P, grid, entries, 50_000 + r, n, which) for r in range(R)]
    t = time.time()
    with ProcessPoolExecutor(4) as ex:
        res = list(ex.map(one, args))
    json.dump({"truth": psi0, "grid": grid, "P": P, "which": which, "res": res}, open(outp, "w"))
    print("done", R, "reps", round(time.time() - t), "s")
