"""X6 (a) exploratory diagnostic: what drives the early-time standard-error shortfall.

Fresh draws of the registered law (tests/studies/continuous_survival_law.py, base law) at
n = 1,000, the default cross-fitted engine, on seeds SeedSequence((20261113, 6, r)), a stream no
declared study reads.  Each draw is fitted three times with fold seeds 0, 1, 2.  Per draw, split
and target it records: the estimate, the shipped IC standard error and its decomposition (plug-in
part, martingale part, cross term), a model-based standard error from the fitted targeted hazards
and weights (the predictable variation of the martingale integrated over the intervened arm, plus
the plug-in variance), the oracle IC standard error (the exact efficient influence function at the
true nuisances, evaluated on the draw), and the largest factual weight.

Usage: python x6_early_diag.py <first> <last> <out.csv>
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
from cleverly.survival import ContinuousSurvivalTMLE
from tests.studies import continuous_survival_law as law

N = 1_000
SPLITS = (0, 1, 2)
TIMES = law.TIMES[:2]  # the early time and the middle (gated) time, for contrast
CAPTURED = {}
_walk = engine_module.walk


def capturing_walk(problem, dlam, **kwargs):
    result = _walk(problem, dlam, **kwargs)
    CAPTURED["problem"], CAPTURED["result"] = problem, result
    return result


engine_module.walk = capturing_walk


def model_based(problem, result, a, j, m_k):
    """Plug-in values and per-unit martingale variance of target (a, j, grid index m_k)."""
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
    mart = np.sum(before[:, m] * problem.weight[a][:, m] * (first - second), axis=1)
    return F[j][:, m_k], mart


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


def one_draw(r):
    seed = int(np.random.SeedSequence((20261113, 6, r)).generate_state(1)[0])
    frame = law.sample(N, seed)
    rows = []
    oracle = {}
    for code, cause in law.CAUSES.items():
        for t in TIMES:
            for arm, a in law.ARMS.items():
                name = law.level_name(arm, cause, t)
                oracle[name] = oracle_curve(frame, a, code, t, law.TRUTH[name])
            oracle[law.difference_name(cause, t)] = (
                oracle[law.level_name("treated", cause, t)] - oracle[law.level_name("control", cause, t)])
    for split in SPLITS:
        subject = ContinuousSurvivalTMLE(law.TIMES, arms=law.ARMS, reference=law.REFERENCE,
                                         causes=law.CAUSES, cross_fit=True, n_folds=10,
                                         learner_folds=5, simultaneous=False, random_state=split)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            start = time.perf_counter()
            try:
                res = subject.fit(frame, time="time", event="event", treatment="Z",
                                  baseline=list(law.BASELINE))
            except Exception as error:
                rows.append({"draw": r, "split": split, "error": type(error).__name__})
                continue
            seconds = time.perf_counter() - start
        problem, result = CAPTURED["problem"], CAPTURED["result"]
        K = len(law.TIMES)
        J = 2
        cache = {}
        for code_index, (code, cause) in enumerate(law.CAUSES.items()):
            for k, t in enumerate(TIMES):
                m_k = int(problem.target_index[k])
                for arm, a in law.ARMS.items():
                    cache[(a, code_index, k)] = model_based(problem, result, a, code_index, m_k)
                for arm, a in list(law.ARMS.items()) + [("rd", None)]:
                    if a is None:
                        name = law.difference_name(cause, t)
                        f1, m1 = cache[(1, code_index, k)]
                        f0, m0 = cache[(0, code_index, k)]
                        plug, mart_mean = f1 - f0, m1.mean() + m0.mean()
                        p1 = (1 * J + code_index) * K + k
                        p0 = (0 * J + code_index) * K + k
                        ic = result.evaluation.influence[:, p1] - result.evaluation.influence[:, p0]
                    else:
                        name = law.level_name(arm, cause, t)
                        plug, mart = cache[(a, code_index, k)]
                        mart_mean = mart.mean()
                        p = (a * J + code_index) * K + k
                        ic = result.evaluation.influence[:, p]
                    est = res[name]
                    parts = ic - (plug - plug.mean())
                    var_plug = float(np.mean((plug - plug.mean()) ** 2))
                    d0 = oracle[name]
                    rows.append({
                        "draw": r, "split": split, "estimand": name, "truth": law.TRUTH[name],
                        "estimate": est.psi, "se_ic": est.std_error,
                        "var_plug": var_plug, "var_mart_emp": float(np.mean(parts ** 2)),
                        "cross": float(2 * np.mean(parts * (plug - plug.mean()))),
                        "var_mart_mb": float(mart_mean),
                        "se_mb": float(np.sqrt((var_plug + mart_mean) / N)),
                        "se_oracle": float(np.sqrt(np.mean((d0 - d0.mean()) ** 2) / N)),
                        "oracle_mean": float(d0.mean()),
                        "max_w0": float(problem.weight[0][problem.arm == 0, 0].max()),
                        "max_w1": float(problem.weight[1][problem.arm == 1, 0].max()),
                        "seconds": seconds, "steps": result.steps, "error": "",
                    })
    return rows


if __name__ == "__main__":
    first, last, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    header = not os.path.exists(out)
    for r in range(first, last):
        frame = pd.DataFrame(one_draw(r))
        frame.to_csv(out, mode="a", header=header, index=False)
        header = False
