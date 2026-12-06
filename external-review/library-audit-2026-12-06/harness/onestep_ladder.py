"""TMLE against one-step on the same nuisances, on a correctness ladder (plan C2).

Status: **design review passed (X145 review 2, 12-06) for its scope only**: a binary treatment,
a binary outcome, the ATE, the ``"mean"`` submodel and ``cross_fit=False``. It checks nothing for
ATT, RR or OR, multi-arm, missing outcomes, weights, survival or cross-fitted targeting; a row
must not cite it for those. The review's probe (R = 200): TMLE -0.922 (SE 0.028, pass),
plug-in -0.420 (fail), mutated -0.450 (fail). ``python -m harness onestep --out DIR`` runs it.

The question. With the same nuisance estimates, a correct TMLE and the one-step estimator differ
by a second-order term, while an implementation that solves the wrong score (a skipped or
misdirected fluctuation) differs from the one-step by a first-order term. The ladder measures how
fast |TMLE - one-step| shrinks with n.

Design (plan section 2, plan reviews 2 to 7, with one change flagged below):

- Law: ``data.point`` with a binary treatment and a binary outcome, p = 10, moderate overlap
  (g in [0.05, 0.95]).
- Nuisances: the law's exact Q and g, perturbed on the logit scale by
  ``delta_n = c * n ** -0.4`` times fixed smooth directions: logit Q~_a = logit Q_a + s_a
  delta_n h_Q(x) with s_1 = +1, s_0 = -1 and h_Q = 1 + 0.5 x001; logit g~ = logit g + delta_n
  h_g(x) with h_g = 0.3 + 0.5 x002 (``learners.OracleOutcomeClassifier`` and
  ``learners.OraclePropensity`` with ``perturb=delta_n``). The outcome moves in opposite
  directions in the two arms, so the plug-in ATE bias E[Q~_1 - Q~_0] - ATE does not cancel; the
  run asserts it is nonzero (its sign and size are recorded).
- Amplitude: ``c`` is set so the plug-in bias is 3 one-step standard errors at n = 64,000, from
  a Monte Carlo draw of 1,000,000 rows.
- Fits: the library's point TMLE through the study API, ``cross_fit=False`` (the nuisances are
  fixed functions of x, so folds change nothing), ``g_bounds=(0.01, 0.99)``; the run asserts the
  perturbed g~ stays inside (0.01, 0.99), so the bounds never bind and the harness's one-step
  uses the same bounded propensity. One-step: psi_os = P_n[Q~_1 - Q~_0] + P_n[(A/g~ -
  (1 - A)/(1 - g~))(Y - Q~_A)].
- Ladder: n = 1,000, 4,000, 16,000, 64,000, with R = 200 replicates each (independent seeds).
- Statistic: for each estimator E, the median over replicates of |E - psi_os| at each n; the
  slope of log median against log n by least squares over the four rungs; its standard error by
  bootstrap (2,000 resamples of the replicates within each rung).
- Rule (fixed before any run): fail line -0.6. A slope whose 99% interval (slope +- 2.576 SE)
  lies below -0.6 passes; one whose interval lies above -0.6 fails; one whose interval crosses
  -0.6 is inconclusive, never a pass. Expected: about -0.8 for a correct TMLE (second order in
  delta_n = n^-0.4), about -0.4 for the controls (first order).
- Controls, each must clearly fail, else the harness is invalid:
  C1, fluctuation skipped: the plug-in P_n[Q~_1 - Q~_0], computed by the harness;
  C2, wrong clever covariate: the library TMLE with its ``"mean"`` submodel mutated so the
  control arm's column divides by the treated arm's propensity g~_1 instead of g~_0 (a
  deliberate mutation through ``cleverly.fluctuation.submodel.register_submodel(...,
  replace=True)``, restored after each fit).
  **Change from the plan:** the plan names "the control-arm term's sign flipped in the clever
  covariate". The library fits one column per arm (``mean_submodel``), so flipping one column's
  sign flips its fitted coefficient and leaves the targeted fit unchanged: that control would
  pass for a reason unrelated to the check and could never fail. C2 is the per-arm analogue
  that does change the solved score.
- Margins: the run reports, for the TMLE and each control, (slope - (-0.6)) / SE; the plan
  requires at least 3 for each before the check is used.

Judges nothing about the library on its own: a failing TMLE slope is an alarm for the owning
row, confirmed by a declared study.
"""

from __future__ import annotations

import json
import math
import os
import time
import warnings
from typing import Any

import numpy as np

N_LADDER = (1_000, 4_000, 16_000, 64_000)
REPLICATES = 200
FAIL_LINE = -0.6
Z = 2.576
G_BOUNDS = (0.01, 0.99)
TARGET_BIAS_SE = 3.0
REFERENCE_N = 64_000


def _expit(x: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-x))


def _logit(p: np.ndarray) -> np.ndarray:
    return np.log(p) - np.log1p(-p)


def perturbed(frame: Any, truth: Any, delta: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """(Q~_0, Q~_1, g~) on the rows of ``frame``."""
    from harness.learners import perturbation_g, perturbation_q

    h = perturbation_q(frame)
    q0 = _expit(_logit(truth.nuisances["Q"](frame, 0.0)) - delta * h)
    q1 = _expit(_logit(truth.nuisances["Q"](frame, 1.0)) + delta * h)
    g = _expit(_logit(truth.nuisances["g"](frame)) + delta * perturbation_g(frame))
    return q0, q1, g


def amplitude(seed: int = 99, rows: int = 1_000_000) -> dict[str, float]:
    """The c of delta_n = c n^-0.4 that puts the plug-in bias at 3 one-step SEs at n = 64,000.

    The plug-in bias is nearly linear in delta for small delta; the root is found by bisection
    on the exact Monte Carlo bias, so nonlinearity does not move it."""
    from harness import data

    frame, truth = data.point(rows, 10, seed=seed, n_truth=1_000)
    q0, q1 = truth.nuisances["Q"](frame, 0.0), truth.nuisances["Q"](frame, 1.0)
    g = truth.nuisances["g"](frame)
    a = frame["A"].to_numpy(float)
    y = frame["Y"].to_numpy(float)
    qa = np.where(a == 1, q1, q0)
    eif = (q1 - q0) + (a / g - (1 - a) / (1 - g)) * (y - qa)
    se_ref = float(np.std(eif, ddof=1) / math.sqrt(REFERENCE_N))
    ate = float(np.mean(q1 - q0))

    def bias(delta: float) -> float:
        p0, p1, _ = perturbed(frame, truth, delta)
        return float(np.mean(p1 - p0)) - ate

    target = TARGET_BIAS_SE * se_ref
    lo, hi = 0.0, 5.0
    sign = math.copysign(1.0, bias(0.1))
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if sign * bias(mid) < target:
            lo = mid
        else:
            hi = mid
    delta_ref = 0.5 * (lo + hi)
    c = delta_ref / REFERENCE_N ** -0.4
    return {"c": c, "delta_at_64k": delta_ref, "bias_at_64k": bias(delta_ref), "se_os_at_64k": se_ref,
            "bias_sign": sign, "ate": ate}


def _library_tmle(frame: Any, truth_name: str, delta: float, mutated: bool, seed: int) -> float:
    import cleverly
    from cleverly.fluctuation import submodel as sm
    from cleverly.methods import CrossFitting, ModelSpec, Targeting, TMLEMethod

    from harness import learners as L

    method = TMLEMethod(
        models=ModelSpec(outcome_learner=L.OracleOutcomeClassifier(truth_name, delta),
                         treatment_learner=L.OraclePropensity(truth_name, delta)),
        cross_fitting=CrossFitting(enabled=False),
        targeting=Targeting(g_bounds=G_BOUNDS),
    )
    _, truth = L._TRUTHS[truth_name]
    study = cleverly.CausalStudy(frame, design=cleverly.PointTreatment(**truth.design))
    original = sm.SUBMODEL_BUILDERS["mean"]
    if mutated:
        def wrong(treatment: Any, propensity: Any, **kw: Any) -> Any:
            p = np.array(propensity, dtype=float, copy=True)
            if p.ndim == 2 and p.shape[1] == 2:
                p[:, 0] = p[:, 1]  # the control column divides by g~_1
            return original(treatment, p, **kw)

        sm.register_submodel("mean", wrong, replace=True)
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            result = study.identify(cleverly.ATE()).estimate(method, random_state=seed)
    finally:
        sm.register_submodel("mean", original, replace=True)
    return float(result.to_frame().set_index("estimand").loc["ate", "psi"])


def replicate(n: int, seed: int, c: float) -> dict[str, Any]:
    from harness import data
    from harness import learners as L

    frame, truth = data.point(n, 10, seed=seed, n_truth=1_000)
    delta = c * n ** -0.4
    name = L.register_truth(f"onestep-{n}-{seed}", frame, truth)
    q0, q1, g = perturbed(frame, truth, delta)
    if g.min() <= G_BOUNDS[0] or g.max() >= G_BOUNDS[1]:
        raise AssertionError(f"perturbed g leaves {G_BOUNDS}: [{g.min()}, {g.max()}]")
    a = frame["A"].to_numpy(float)
    y = frame["Y"].to_numpy(float)
    qa = np.where(a == 1, q1, q0)
    plugin = float(np.mean(q1 - q0))
    onestep = plugin + float(np.mean((a / g - (1 - a) / (1 - g)) * (y - qa)))
    tmle = _library_tmle(frame, name, delta, False, seed)
    tmle_mut = _library_tmle(frame, name, delta, True, seed)
    L._TRUTHS.pop(name, None)
    return {"n": n, "seed": seed, "delta": delta, "onestep": onestep, "plugin": plugin, "tmle": tmle,
            "tmle_mutated": tmle_mut, "sample_ate": truth.sample_values["ate"]}


def slope(rows: list[dict[str, Any]], estimator: str, n_boot: int = 2000, seed: int = 0) -> dict[str, Any]:
    by_n: dict[int, np.ndarray] = {}
    for n in sorted({r["n"] for r in rows}):
        by_n[n] = np.array([abs(r[estimator] - r["onestep"]) for r in rows if r["n"] == n])

    def fit(meds: dict[int, float]) -> float:
        x = np.log(np.array(list(meds)))
        yv = np.log(np.maximum(np.array(list(meds.values())), 1e-300))
        return float(np.polyfit(x, yv, 1)[0])

    medians = {n: float(np.median(v)) for n, v in by_n.items()}
    point = fit(medians)
    rng = np.random.default_rng(seed)
    boots = [fit({n: float(np.median(rng.choice(v, size=len(v)))) for n, v in by_n.items()})
             for _ in range(n_boot)]
    se = float(np.std(boots, ddof=1))
    lo, hi = point - Z * se, point + Z * se
    verdict = "pass" if hi < FAIL_LINE else "fail" if lo > FAIL_LINE else "inconclusive"
    return {"estimator": estimator, "slope": point, "se": se, "ci99": [lo, hi], "verdict": verdict,
            "margin_in_se": (point - FAIL_LINE) / se if se > 0 else None, "medians": medians}


def main(out: str, replicates: int = REPLICATES, ladder: tuple[int, ...] = N_LADDER) -> int:
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, "replicates.jsonl")
    done = set()
    if os.path.exists(path):
        with open(path, encoding="utf-8") as handle:
            done = {(r["n"], r["seed"]) for r in map(json.loads, handle)}
    amp_path = os.path.join(out, "amplitude.json")
    if os.path.exists(amp_path):
        amp = json.load(open(amp_path, encoding="utf-8"))
    else:
        amp = amplitude()
        json.dump(amp, open(amp_path, "w", encoding="utf-8"), indent=1)
    print("amplitude", amp, flush=True)
    if not 0 < amp["delta_at_64k"] < 4.999 or abs(abs(amp["bias_at_64k"]) - 3 * amp["se_os_at_64k"]) > 0.05 * amp["se_os_at_64k"]:
        raise AssertionError(f"amplitude did not solve: {amp}; the controls would be blind")
    with open(path, "a", encoding="utf-8") as handle:
        for n in ladder:
            t0 = time.perf_counter()
            for r in range(replicates):
                seed = 1_000_003 * (ladder.index(n) + 1) + r
                if (n, seed) in done:
                    continue
                handle.write(json.dumps(replicate(n, seed, amp["c"])) + "\n")
                handle.flush()
            print(f"n={n}: {replicates} replicates [{time.perf_counter() - t0:.0f}s]", flush=True)
    wanted = {(n, 1_000_003 * (ladder.index(n) + 1) + r) for n in ladder for r in range(replicates)}
    rows = [row for row in map(json.loads, open(path, encoding="utf-8"))
            if (row["n"], row["seed"]) in wanted]
    report = {"amplitude": amp, "replicates": replicates, "ladder": list(ladder),
              "slopes": [slope(rows, e) for e in ("tmle", "plugin", "tmle_mutated")]}
    # Each control must fail by at least 3 SE (plan C2), else the ladder cannot see its target.
    controls_fail = all(s["verdict"] == "fail" and (s["margin_in_se"] or 0) >= 3
                        for s in report["slopes"][1:])
    report["harness_valid"] = controls_fail
    if not controls_fail:
        report["slopes"][0]["verdict"] = "void (a control did not fail by 3 SE)"
    report["note"] = "margin_in_se is signed: (slope - fail line) / SE, negative below the line"
    json.dump(report, open(os.path.join(out, "report.json"), "w", encoding="utf-8"), indent=1)
    for s in report["slopes"]:
        print(f"{s['estimator']:14s} slope {s['slope']:+.3f} (SE {s['se']:.3f}) {s['verdict']} "
              f"margin {s['margin_in_se']:+.1f} SE", flush=True)
    print("harness valid (both controls fail by 3 SE or more):", controls_fail)
    return 0
