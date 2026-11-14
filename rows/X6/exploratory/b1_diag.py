"""X6 plan rev 2, finding B1: why the predictable-variation (PV) variance reads below the IC variance
at the middle and late target times.

Fresh draws of the base law of tests/studies/continuous_survival_law.py at n = 1,000, on seeds
SeedSequence((20261113, 62, r)), a stream no declared study and no earlier X6 run reads.  Each draw
is fitted twice, cross-fitted on 10 folds: with the default hazard library (selected) and with the
true Cox model ("interaction") as the only hazard member.  For each fit, target time 0.46, 1.12 and
2.32, cause and arm (and the risk difference) it records:

- the estimate and the shipped IC standard error;
- the IC variance split as var_plug + var_mart_emp + cross (plug-in part, realized martingale part,
  twice their covariance);
- var_mart_pv: the PV martingale term at the fitted (targeted) hazards and weights;
- var_plug_true and var_mart_true: the same two PV terms at the true nuisances on this draw's
  covariates (closed form in u by Gauss-Legendre), so var_plug_true + var_mart_true is the PV
  variance at the truth;
- var_oracle: the empirical variance of the exact EIF at the true nuisances on the draw;
- the selected cause-1 and cause-2 hazard members.

Usage: python b1_diag.py <first> <last> <out.csv>
"""
import os
import sys
import time
import warnings

for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS",
            "VECLIB_MAXIMUM_THREADS"):
    os.environ[key] = "1"

import numpy as np
import pandas as pd
from scipy.special import expit

sys.path.insert(0, "/home/user/cleverly-tmle")
import cleverly.survival.engine as engine_module
from cleverly.survival import ContinuousSurvivalTMLE, CoxHazard
from tests.studies import continuous_survival_law as law

N = 1_000
TIMES = law.TIMES
CAPTURED = {}
_walk = engine_module.walk


def capturing_walk(problem, dlam, **kwargs):
    result = _walk(problem, dlam, **kwargs)
    CAPTURED["problem"], CAPTURED["result"] = problem, result
    return result


engine_module.walk = capturing_walk
U, WU = np.polynomial.legendre.leggauss(64)


def pv_fitted(problem, result, a, j, m_k):
    """Fitted plug-in values and per-unit PV martingale variance (floor not binding: S w v)."""
    ev = result.evaluation
    S = ev.survival[a]
    before = np.concatenate([np.ones((S.shape[0], 1)), S[:, :-1]], axis=1)
    F = ev.incidence[a]
    dl = result.dlam[a]
    J = dl.shape[0]
    m = slice(0, m_k + 1)
    gap = (F[j][:, [m_k]] - F[j][:, m]) / S[:, m]
    c = [(1.0 if l == j else 0.0) - gap for l in range(J)]
    first = sum(c[l] ** 2 * dl[l][:, m] for l in range(J))
    second = sum(c[l] * dl[l][:, m] for l in range(J)) ** 2
    return F[j][:, m_k], np.sum(before[:, m] * problem.weight[a][:, m] * (first - second), axis=1)


def pv_true(frame, a, code, t):
    """True plug-in values and per-unit martingale variance (1/pi) int S/S_c sum_l h_l c_l^2 du."""
    x1, x2, x3 = (frame[k].to_numpy() for k in ("X1", "X2", "X3"))
    h1, h2 = law.rates(x1, x2, x3, a)
    h = h1 + h2
    hj = h1 if code == 1 else h2
    p1 = expit(law.OMEGA[0] * x1 + law.OMEGA[1] * x2 + law.OMEGA[2] * x3)
    pi = p1 if a == 1 else 1.0 - p1
    u, wu = t / 2.0 * (U + 1.0), t / 2.0 * WU
    g = (hj / h)[:, None] * (1.0 - np.exp(-h[:, None] * (t - u[None, :])))
    terms = hj[:, None] * (1.0 - g) ** 2 + (h - hj)[:, None] * g ** 2
    ratio = np.exp(-(h[:, None] - law.CENSORING_RATE) * u[None, :])
    return hj / h * (1.0 - np.exp(-h * t)), (terms * ratio) @ wu / pi


def oracle_curve(frame, a, code, t, psi0):
    x1, x2, x3 = (frame[k].to_numpy() for k in ("X1", "X2", "X3"))
    z, T, D = frame["Z"].to_numpy(), frame["time"].to_numpy(), frame["event"].to_numpy()
    h1, h2 = law.rates(x1, x2, x3, a)
    h = h1 + h2
    hj = h1 if code == 1 else h2
    p1 = expit(law.OMEGA[0] * x1 + law.OMEGA[1] * x2 + law.OMEGA[2] * x3)
    pi = p1 if a == 1 else 1.0 - p1
    c = law.CENSORING_RATE
    plug = hj / h * (1.0 - np.exp(-h * t))
    s = np.minimum(T, t)
    comp = hj * np.exp(-h * t) / pi * (np.exp((h + c) * s) - 1.0) / (h + c)
    gapT = hj / h * (1.0 - np.exp(-h * (t - T)))
    cl = np.where(D == code, 1.0 - gapT, -gapT)
    jump = np.where((D > 0) & (T <= t), cl * np.exp(c * T) / pi, 0.0)
    return np.where(z == a, jump - comp, 0.0) + plug - psi0


def var(x):
    return float(np.mean((x - x.mean()) ** 2))


LIBRARIES = {"selected": None, "true_hazard": (CoxHazard("interaction"),)}


def one_draw(r):
    seed = int(np.random.SeedSequence((20261113, 62, r)).generate_state(1)[0])
    frame = law.sample(N, seed)
    truth_parts, oracle = {}, {}
    for code, cause in law.CAUSES.items():
        for t in TIMES:
            for arm, a in law.ARMS.items():
                truth_parts[(a, code, t)] = pv_true(frame, a, code, t)
                name = law.level_name(arm, cause, t)
                oracle[name] = oracle_curve(frame, a, code, t, law.TRUTH[name])
            oracle[law.difference_name(cause, t)] = (
                oracle[law.level_name("treated", cause, t)] - oracle[law.level_name("control", cause, t)])
    rows = []
    for library, members in LIBRARIES.items():
        settings = {} if members is None else {"hazard_library": members}
        subject = ContinuousSurvivalTMLE(TIMES, arms=law.ARMS, reference=law.REFERENCE,
                                         causes=law.CAUSES, cross_fit=True, n_folds=10,
                                         learner_folds=5, simultaneous=False, random_state=0,
                                         **settings)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            start = time.perf_counter()
            try:
                res = subject.fit(frame, time="time", event="event", treatment="Z",
                                  baseline=list(law.BASELINE))
            except Exception as error:
                rows.append({"draw": r, "library": library, "error": type(error).__name__})
                continue
            seconds = time.perf_counter() - start
        problem, result = CAPTURED["problem"], CAPTURED["result"]
        chosen = [s.chosen_name for s in res.record.hazards]
        K, J = len(TIMES), 2
        for ci, (code, cause) in enumerate(law.CAUSES.items()):
            for k, t in enumerate(TIMES):
                m_k = int(problem.target_index[k])
                fit = {a: pv_fitted(problem, result, a, ci, m_k) for a in (0, 1)}
                tru = {a: truth_parts[(a, code, t)] for a in (0, 1)}
                for arm, a in list(law.ARMS.items()) + [("rd", None)]:
                    if a is None:
                        name = law.difference_name(cause, t)
                        plug = fit[1][0] - fit[0][0]
                        mart_pv = fit[1][1].mean() + fit[0][1].mean()
                        plug0 = tru[1][0] - tru[0][0]
                        mart0 = tru[1][1].mean() + tru[0][1].mean()
                        ic = (result.evaluation.influence[:, (J + ci) * K + k]
                              - result.evaluation.influence[:, ci * K + k])
                    else:
                        name = law.level_name(arm, cause, t)
                        plug, mart_pv = fit[a][0], fit[a][1].mean()
                        plug0, mart0 = tru[a][0], tru[a][1].mean()
                        ic = result.evaluation.influence[:, (a * J + ci) * K + k]
                    parts = ic - (plug - plug.mean())
                    rows.append({
                        "draw": r, "library": library, "estimand": name, "t": t,
                        "truth": law.TRUTH[name], "estimate": res[name].psi,
                        "se_ic": res[name].std_error,
                        "var_ic": float(np.mean(ic ** 2)),
                        "var_plug": var(plug), "var_mart_emp": float(np.mean(parts ** 2)),
                        "cross": float(2 * np.mean(parts * (plug - plug.mean()))),
                        "var_mart_pv": float(mart_pv),
                        "var_plug_true": var(plug0), "var_mart_true": float(mart0),
                        "var_oracle": var(oracle[name]),
                        "cause1_model": chosen[0], "cause2_model": chosen[1],
                        "seconds": seconds, "error": "",
                    })
    return rows


if __name__ == "__main__":
    first, last, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    header = not os.path.exists(out)
    for r in range(first, last):
        pd.DataFrame(one_draw(r)).to_csv(out, mode="a", header=header, index=False)
        header = False
