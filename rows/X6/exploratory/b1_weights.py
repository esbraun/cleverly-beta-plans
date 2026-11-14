"""X6 plan rev 2, B1 follow-up: does the PV deficit come from the fitted weights or the hazards?

Fresh draws, seeds SeedSequence((20261113, 63, r)), base law, n = 1,000, the default cross-fitted
fit.  For each target it records the PV martingale term three ways: everything fitted; fitted
hazards with the true weights 1/(pi_0 S_c0(u-)); and the true value by quadrature (as b1_diag.py).
It also records the mean fitted and true inverse propensity in each arm and the selected treatment
model, and, for every level and risk difference, the estimate, the IC and PV variances and the IC's
variance_rel_sd (cleverly.inference.sparse.influence_row: sqrt((kurtosis - 1) / n)), so that a
switched variance (max(IC, PV) only where variance_rel_sd exceeds the library's 0.125) can be read.

Usage: python b1_weights.py <first> <last> <out.csv>
"""
import os, sys, time, warnings
for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS",
            "VECLIB_MAXIMUM_THREADS"):
    os.environ[key] = "1"
import numpy as np, pandas as pd
from scipy.special import expit
sys.path.insert(0, "<scratch>")
import b1_diag as base  # patches the walk
from cleverly.survival import ContinuousSurvivalTMLE
from tests.studies import continuous_survival_law as law
from cleverly.inference.sparse import influence_row


def pv_parts(problem, result, a, j, m_k, weight):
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
    return np.sum(before[:, m] * weight[:, m] * v, axis=1)


def one_draw(r):
    seed = int(np.random.SeedSequence((20261113, 63, r)).generate_state(1)[0])
    frame = law.sample(1_000, seed)
    subject = ContinuousSurvivalTMLE(law.TIMES, arms=law.ARMS, reference=law.REFERENCE,
                                     causes=law.CAUSES, cross_fit=True, n_folds=10,
                                     learner_folds=5, simultaneous=False, random_state=0)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            res = subject.fit(frame, time="time", event="event", treatment="Z", baseline=list(law.BASELINE))
        except Exception as error:
            return [{"draw": r, "kind": "error", "error": type(error).__name__}]
    problem, result = base.CAPTURED["problem"], base.CAPTURED["result"]
    T = frame["time"].to_numpy()
    grid = np.unique(T[T <= law.TIMES[-1]])
    assert grid.size == problem.weight.shape[2]
    before = np.concatenate([[0.0], grid[:-1]])
    x1, x2, x3 = (frame[k].to_numpy() for k in ("X1", "X2", "X3"))
    p1 = expit(law.OMEGA[0] * x1 + law.OMEGA[1] * x2 + law.OMEGA[2] * x3)
    true_w = {a: 1.0 / ((p1 if a == 1 else 1 - p1)[:, None] * np.exp(-law.CENSORING_RATE * before)[None, :])
              for a in (0, 1)}
    try:
        chosen = str(res.record.propensity.names[res.record.propensity.chosen])
    except Exception:
        chosen = ""
    rows = []
    for ci, (code, cause) in enumerate(law.CAUSES.items()):
        for k, t in enumerate(law.TIMES):
            m_k = int(problem.target_index[k])
            plugs = {}
            for arm, a in list(law.ARMS.items()) + [("rd", None)]:
                if a is None:
                    name = law.difference_name(cause, t)
                    ic = (result.evaluation.influence[:, (2 + ci) * 3 + k]
                          - result.evaluation.influence[:, ci * 3 + k])
                    plug = plugs[1][0] - plugs[0][0]
                    mart = plugs[1][1] + plugs[0][1]
                else:
                    name = law.level_name(arm, cause, t)
                    ic = result.evaluation.influence[:, (a * 2 + ci) * 3 + k]
                    plugs[a] = (result.evaluation.incidence[a][ci][:, m_k],
                                pv_parts(problem, result, a, ci, m_k, problem.weight[a]).mean())
                    plug, mart = plugs[a]
                rows.append({"draw": r, "estimand": name, "t": t, "kind": "interval",
                             "truth": law.TRUTH[name], "estimate": res[name].psi,
                             "var_ic": float(np.mean((ic - ic.mean()) ** 2)),
                             "var_pv": float(np.mean((plug - plug.mean()) ** 2) + mart),
                             "rel_sd": influence_row(name, ic).variance_rel_sd, "error": ""})
            for arm, a in law.ARMS.items():
                fitted = pv_parts(problem, result, a, ci, m_k, problem.weight[a]).mean()
                truew = pv_parts(problem, result, a, ci, m_k, true_w[a]).mean()
                _, m0 = base.pv_true(frame, a, code, t)
                rows.append({"draw": r, "estimand": law.level_name(arm, cause, t), "t": t, "kind": "weights",
                             "mart_pv": fitted, "mart_pv_true_weights": truew, "mart_true": m0.mean(),
                             "inv_pi_fitted": float(np.mean(problem.weight[a][:, 0])),
                             "inv_pi_true": float(np.mean(true_w[a][:, 0])),
                             "propensity_model": chosen, "error": ""})
    return rows


COLS = ["draw", "estimand", "t", "kind", "truth", "estimate", "var_ic", "var_pv", "rel_sd",
        "mart_pv", "mart_pv_true_weights", "mart_true", "inv_pi_fitted", "inv_pi_true",
        "propensity_model", "error"]

if __name__ == "__main__":
    first, last, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    header = not os.path.exists(out)
    for r in range(first, last):
        pd.DataFrame(one_draw(r)).reindex(columns=COLS).to_csv(out, mode="a", header=header, index=False)
        header = False
