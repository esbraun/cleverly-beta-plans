"""X6 plan rev 4, N5: per-draw IC and PV variances and the IC's variance_rel_sd, regenerated on the
two B1 seed streams so that S can be compared with a width-matched IC on every draw.

The default cross-fitted fit (10 folds, learner_folds 5, random_state 0), the same configuration as
b1_diag.py's "selected" fit and b1_weights.py, on SeedSequence((20261113, stream, r)) with stream 62
(b1_diag, draws 0-1039) or 63 (b1_weights, draws 0-599).  The fits are deterministic, so these are
the same 1,637 fits as the B1 runs.  Per estimand: estimate, truth, IC variance P_n D^2 (centred),
PV variance (2.1.3, floor not binding), and the IC's variance_rel_sd and skewness.

Usage: python r4_draws.py <stream> <first> <last> <out.csv>
"""
import os, sys, warnings
for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS",
            "VECLIB_MAXIMUM_THREADS"):
    os.environ[key] = "1"
import numpy as np, pandas as pd
sys.path.insert(0, "/home/user/cleverly-tmle")
import cleverly.survival.engine as engine_module
from cleverly.survival import ContinuousSurvivalTMLE
from cleverly.inference.sparse import influence_row
from tests.studies import continuous_survival_law as law

CAPTURED = {}
_walk = engine_module.walk
def capturing_walk(problem, dlam, **kwargs):
    result = _walk(problem, dlam, **kwargs)
    CAPTURED["problem"], CAPTURED["result"] = problem, result
    return result
engine_module.walk = capturing_walk

def pv_parts(problem, result, a, j, m_k):
    ev = result.evaluation
    S = ev.survival[a]
    before = np.concatenate([np.ones((S.shape[0], 1)), S[:, :-1]], axis=1)
    F = ev.incidence[a]
    dl = result.dlam[a]
    J = dl.shape[0]
    m = slice(0, m_k + 1)
    gap = (F[j][:, [m_k]] - F[j][:, m]) / S[:, m]
    c = [(1.0 if l == j else 0.0) - gap for l in range(J)]
    v = sum(c[l] ** 2 * dl[l][:, m] for l in range(J)) - sum(c[l] * dl[l][:, m] for l in range(J)) ** 2
    return F[j][:, m_k], float(np.sum(before[:, m] * problem.weight[a][:, m] * v, axis=1).mean())

COLS = ["stream", "draw", "estimand", "t", "truth", "estimate", "var_ic", "var_pv", "rel_sd", "skew", "error"]

def one_draw(stream, r):
    seed = int(np.random.SeedSequence((20261113, stream, r)).generate_state(1)[0])
    frame = law.sample(1_000, seed)
    subject = ContinuousSurvivalTMLE(law.TIMES, arms=law.ARMS, reference=law.REFERENCE,
                                     causes=law.CAUSES, cross_fit=True, n_folds=10,
                                     learner_folds=5, simultaneous=False, random_state=0)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            res = subject.fit(frame, time="time", event="event", treatment="Z", baseline=list(law.BASELINE))
        except Exception as error:
            return [{"stream": stream, "draw": r, "error": type(error).__name__}]
    problem, result = CAPTURED["problem"], CAPTURED["result"]
    rows = []
    for ci, (code, cause) in enumerate(law.CAUSES.items()):
        for k, t in enumerate(law.TIMES):
            m_k = int(problem.target_index[k])
            fit = {a: pv_parts(problem, result, a, ci, m_k) for a in (0, 1)}
            for arm, a in list(law.ARMS.items()) + [("rd", None)]:
                if a is None:
                    name = law.difference_name(cause, t)
                    ic = result.evaluation.influence[:, (2 + ci) * 3 + k] - result.evaluation.influence[:, ci * 3 + k]
                    plug, mart = fit[1][0] - fit[0][0], fit[1][1] + fit[0][1]
                else:
                    name = law.level_name(arm, cause, t)
                    ic = result.evaluation.influence[:, (a * 2 + ci) * 3 + k]
                    plug, mart = fit[a]
                row = influence_row(name, ic)
                rows.append({"stream": stream, "draw": r, "estimand": name, "t": t,
                             "truth": law.TRUTH[name], "estimate": res[name].psi,
                             "var_ic": float(np.mean((ic - ic.mean()) ** 2)),
                             "var_pv": float(np.mean((plug - plug.mean()) ** 2) + mart),
                             "rel_sd": row.variance_rel_sd, "skew": row.skewness, "error": ""})
    return rows

if __name__ == "__main__":
    stream, first, last, out = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    header = not os.path.exists(out)
    for r in range(first, last):
        pd.DataFrame(one_draw(stream, r)).reindex(columns=COLS).to_csv(out, mode="a", header=header, index=False)
        header = False
