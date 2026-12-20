# External follow-up audit findings

- Auditor: Codex (GPT-6), H2 continuation and independent finding review
- Date: 2026-12-19
- cleverly-tmle commit: e42b72ba6b8aea7dde178f4c02ab8eb85654a62e
- PyPI version checked: none in this continuation. Both runs use the pinned 0.2.11 source.
- Machine: [original](runs/wave-seams.txt) and [independent](runs/wave-scale1.txt) GCP workers on Debian 12 x86_64, 8 vCPUs, 32 GiB provisioned, Python 3.13.18, NumPy 2.5.4, pandas 3.1.1, SciPy 1.18.1, scikit-learn 1.9.1. OpenMP, OpenBLAS, MKL and estimator jobs set to one.
- Time spent: shared H2 continuation and independent review. The [independent process](runs/review1/ties.time) took 7.72 seconds including the safety stops.

## Summary

A sensitivity analysis on 600 people reached a request for a 12.5 GiB table before the first refit. Only one of the 8,388,608 entries per person could have positive probability. Two probes stopped safely before the large allocation.

| id | severity | confidence | lens | area | title |
| --- | --- | --- | --- | --- | --- |
| H2-101 | S2 | confirmed | scale | SENS | Continuous-time confounding replay enumerates impossible ties across all causes |

## Findings

### H2-101: Continuous-time confounding replay enumerates impossible ties across all causes

- **Severity:** S2
- **Confidence:** confirmed
- **Lens:** scale
- **Area:** SENS
- **Component:** `ContinuousSurvivalResult.sensitivity.simulated_confounding`, competing risks
- **Location:** [src/cleverly/sensitivity/_simulated_confounding_continuous.py:491–508](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/sensitivity/_simulated_confounding_continuous.py#L491-L508), `masks = range(1 << len(others))`, `weights = np.zeros((len(masks), m))`. See also lines 470–475, 551–569, 1075–1086, 1172–1189 and 1224–1228.

**What is wrong.** Before evaluating any grid cell, the replay draws which other causes could have tied with the observed event. It groups all m people who had a given cause and allocates a row for every subset of the other J − 1 causes in the study. The table has 2^(J − 1) × m float64 entries even when no two causes share an event time. A cumulative sum adds a second table of the same size. The analysis reaches this step before the estimator can check the next refit's memory use.

**Why it is wrong.** The package's [Continuous-time survival replay, Latent times](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/validation-methods.md#L3238-L3248) gives each included competitor a probability factor p = 1 − exp(−h). A zero hazard jump h at that time makes every set containing that competitor impossible. With A positive jumps including the recorded cause, at most 2^(A − 1) sets can have weight. When A = 1 the answer is deterministic. All 24 causes here have observed events. The [fit rejects absent declared causes](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/survival/engine.py#L1000-L1018).

[The sensitivity guide, Sensitivity analysis of a time-to-event fit](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/sensitivity.md#L670-L675) says “seconds at a few hundred people”. [Assessment](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/continuous-time-survival.md#L614-L621) counts one refit per non-anchor cell. That count omits the exponential work done once per surface. [Memory](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/continuous-time-survival.md#L938-L939) says every refit uses the fit's budget. The defect is in the preparation before those refits. The [evidence table](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/evidence.md#L589) discloses the lack of statistical validation for four or more causes but gives no warning about this resource cost.

**Reproduction.** From the audit directory with the pinned environment, run `python -u -B reviews/H2-ties.py`. The [independent probe](reviews/H2-ties.py) uses public calls and observes local arrays with a Python trace. This short version keeps the first cause's two small controls and the explicit-budget stop. Keep the trace in place for 24 causes.

```python
import sys
import numpy as np
import pandas as pd
import cleverly as cl
from cleverly.sensitivity import ConfounderStrengthGrid

def observe(frame, event, arg):
    if frame.f_code.co_name != "_tied_sets":
        return None
    d = frame.f_locals
    if event == "line" and "masks" in d and "weights" not in d:
        h = d["h"]
        size = 8 * len(d["masks"]) * h.shape[1]
        print("active, table bytes", np.unique((h > 0).sum(axis=0)), size)
        if size > 2**20:
            raise SystemExit("probe stopped before allocation")
    if event == "return" and d["k"] == 0:
        w = d["weights"]
        print("allocated, positive per person", w.nbytes, np.unique((w > 0).sum(axis=0)))
    return observe

for J, shared in [(4, False), (4, True), (24, False)]:
    rng = np.random.default_rng(81723)
    e = np.r_[np.ones(200, int), 2 + np.arange(300) % (J-1), np.zeros(100, int)]
    t = np.where(e == 0, J+1, e)
    if shared:
        t[e == 2] = 1
    df = pd.DataFrame(dict(a=rng.integers(2, size=600), w=rng.normal(size=600), t=t, e=e))
    study = cl.CausalStudy(df, design=cl.TimeToEvent(time="t", event="e", treatment="a",
        baseline=("w",), grid="continuous", causes={i: f"c{i}" for i in range(1, J+1)}))
    fit = study.estimate(cl.RegimeContrast({"on": 1, "off": 0}, reference="off", horizons=(J,)),
        random_state=81723, cross_fit=False, n_jobs=1, variance="influence_curve",
        max_memory_bytes=256 * 2**20)
    key = next(k for k in fit.estimates if k.startswith("ate_regimen[") and ", c1 " in k)
    sys.settrace(observe)
    try:
        fit.sensitivity.simulated_confounding(estimand=key,
            grid=ConfounderStrengthGrid((0.,), (0., .05)), random_state=81723)
    finally:
        sys.settrace(None)
```

[Independent results](runs/review1/ties.jsonl) for the 200 people with cause 1 follow. The control moves only cause 2's events to cause 1's time. Expected the replay to skip impossible sets or refuse excessive work before allocating.

| Causes observed | Fit budget | Expected possible sets per person | Observed |
| --- | --- | --- | --- |
| 4, disjoint times | 256 MiB | 1 | 8 × 200, measured 12,800 bytes. One positive entry per column. Both cells completed. |
| 4, two causes share a time | 256 MiB | 2 | 8 × 200, measured 12,800 bytes. Two positive entries per column. Both cells completed. |
| 24, disjoint times | 1 MiB | fit should refuse | `ContinuousSurvivalMemoryError` as expected. Fit predicted 90,391,056 bytes. |
| 24, disjoint times | 256 MiB | 1 | Fit retained its budget. Trace stopped just before the call for 8,388,608 × 200. |
| 24, disjoint times | default | 1 | Fit completed. Trace stopped before the same call. |

The [original probe](probes/H2/continuation_ties.py), seed 1219, intercepted the replay's NumPy allocation request directly. Run `python -B probes/H2/continuation_ties.py 24` with its safety stop intact. At [10 causes](runs/seams/ties-10.jsonl) the largest weight table was 512 × 200 and both cells completed in all four calls. At [18](runs/seams/ties-18.jsonl) and [24](runs/seams/ties-24.jsonl) the probe stopped the first request before allocation at 209,715,200 and 13,421,772,800 bytes respectively. The latter is **12.5 GiB**, 50 times the explicit fit budget. The weights and their cumulative sum together would require 25 GiB by shape. Neither large table was allocated. These are exact array sizes, with no measured large-case peak or observed crash.

**Impact.** A competing-risk analysis that fits comfortably can face an unexpected memory demand before its first sensitivity refit, even with just one nonzero cell and no ties between causes. This is an S2 scale defect. No estimate or interval was shown to be wrong.

**Suggested fix.** Group event rows by the causes with positive jumps at their times, return deterministic sets directly, and stream or guard genuinely large shared sets while preserving exact posterior probabilities and seeded draw order.

**Related.** New cause. [X175-F2](../library-audit-2026-12-06/findings/X175-F2.md) concerned a separation program for optional benchmark covariates, absent here. [X170-F3](../library-audit-2026-12-06/findings/X170-F3.md) and [X170-F4](../library-audit-2026-12-06/findings/X170-F4.md) concerned targeting time and retained blocks in the original fit.

---

## Coverage

| workstream | covered in depth | skimmed | not covered (and why) |
| --- | --- | --- | --- |
| H2 continuation | Exact-time competing risks, one baseline covariate, 600 people, disjoint and shared event times, fit guard and replay preparation | Two-cell surface with influence-curve variance and no cross-fitting | Large allocations stopped by design. No statistical validation or timing extrapolation. |
