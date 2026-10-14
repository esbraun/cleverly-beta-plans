"""B2 package check: cross-fitted property-cell configuration on the interaction law."""
import sys, json, time, warnings
warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd
from scipy.special import expit
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer
from cleverly.estimators import CTMLE
from cleverly.learners._l1_logistic import default_penalty_grid
from tests.studies.fractional_glm import QuasiBinomialGLM

G12, M12, PHI = 2.0, 0.8, 20.0
COV = ["W1", "W2", "W3", "W4"]


def law(n, rng):
    w = rng.standard_normal((n, 4))
    f = np.tanh(w[:, 0]) * np.tanh(w[:, 1])
    g = 0.05 + 0.90 * expit(0.3 * w[:, 0] - 0.2 * w[:, 1] + 0.1 * w[:, 2] + G12 * f)
    a = (rng.uniform(size=n) < g).astype(int)
    lin = lambda aa: -0.15 + 0.45 * aa + 0.30 * (w @ np.array([1.0, 0.5, -0.8, 0.4])) + M12 * f
    m1, m0 = expit(lin(1.0)), expit(lin(0.0))
    mu = np.where(a == 1, m1, m0)
    y = rng.beta(PHI * mu, PHI * (1 - mu))
    fr = pd.DataFrame(w, columns=COV); fr["A"] = a; fr["Y"] = y
    return fr, float(np.mean(m1 - m0))


def add_feature(x):
    x = np.asarray(x, float)
    return np.column_stack([x, np.tanh(x[:, 1]) * np.tanh(x[:, 2])])  # columns A, W1, W2, ...


def correct_outcome():
    return Pipeline([("f", FunctionTransformer(add_feature)), ("glm", QuasiBinomialGLM())])


def main_terms(cols):
    return Pipeline([("c", ColumnTransformer([("k", "passthrough", list(cols))])),
                     ("l", LogisticRegression(max_iter=1000))])


def grid(n):
    tops = [default_penalty_grid(law(n, np.random.default_rng(7000 + d))[0][COV].to_numpy(),
                                 law(n, np.random.default_rng(7000 + d))[0]["A"].to_numpy())[0] for d in range(30)]
    top = 0.8 * np.percentile(tops, 1.0)
    return tuple(top * np.exp(np.linspace(0, np.log(0.01), 11))) + (0.0,)


def one(args):
    cell, seed, n, lam = args
    warnings.filterwarnings("ignore")
    fr, truth = law(n, np.random.default_rng(seed))
    if cell.startswith("lasso"):
        opt = dict(strategy="lasso", lambdas=lam)
    elif cell.startswith("learners"):
        opt = dict(strategy="learners", treatment_candidates=[main_terms((1,)), main_terms((0,))])
    else:
        opt = dict(strategy="discrete", candidates=((),))
    oc = correct_outcome() if "outcome_correct" in cell else DummyRegressor()
    t = time.time()
    r = CTMLE(outcome_learner=oc, treatment_learner=LogisticRegression(max_iter=1000), cross_fit=True,
              n_folds=5, selection_folds=3, selection_inner_folds=2, estimands=("ate",), ctmle_estimand="ate",
              simultaneous=False, stratify_folds="none", max_iter=100, tol=1e-10, random_state=0,
              g_bounds=(0.025, 0.975), q_bounds=(0.0, 1.0), **opt).fit(
        fr, outcome="Y", treatment="A", covariates=COV).single()
    e = r["ate"]
    sel = r.extra["ctmle"]
    return dict(psi=float(e.psi), truth=truth, se=float(e.plugin_std_error), selected=int(sel.selected),
                final=sel.final, secs=time.time() - t)


if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    cell, R, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    n = 700
    lam = grid(n)
    with ProcessPoolExecutor(4) as ex:
        res = list(ex.map(one, [(cell, 90_000 + r, n, lam) for r in range(R)]))
    psi = np.array([r["psi"] for r in res]); tr = res[0]["truth"]
    sd = psi.std(ddof=1)
    se = np.array([r["se"] for r in res])
    print(cell, "reps", R, "std bias %.3f +- %.3f" % ((psi.mean() - tr) / sd, 1 / np.sqrt(R)), "sd %.4f" % sd,
          "se ratio %.3f cov %.3f" % (se.mean() / sd, np.mean(np.abs(psi - tr) <= 1.96 * se)),
          "secs %.1f" % np.mean([r["secs"] for r in res]))
    from collections import Counter
    print(" selected", sorted(Counter(r["selected"] for r in res).items()), "final", sorted(Counter(str(r["final"]) for r in res).items()))
    json.dump(res, open(out, "w"))
