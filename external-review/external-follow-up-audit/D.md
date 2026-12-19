# External follow-up audit findings

- Auditor: Codex (GPT-6), workstream D
- Date: 2026-12-19
- cleverly-tmle commit: e42b72ba6b8aea7dde178f4c02ab8eb85654a62e
- PyPI version checked: none in D, editable 0.2.11
- Machine: Windows 11 build 26300, 10 cores / 16 logical, 31.7 GiB, Python 3.13.18, NumPy 2.5.5, pandas 3.1.2, SciPy 1.18.1, scikit-learn 1.10.0
- Time spent: approximately 0.15 hours so far, workstreams run: D

## Summary

Treat the label as evidence for a specific tested setup. Check the settings before using it to justify a high-stakes decision. A binary ATE remained supported after a major change in the probability bound used for targeting. Tightening the treatment probability limits instead triggered a useful warning. The probes test evidence scope only. They cannot establish bias or undercoverage.

| id | severity | confidence | lens | area | title |
| --- | --- | --- | --- | --- | --- |
| D-001 | S1 | confirmed | validity | SUPPORT | The logistic correction can use a much tighter probability bound than the cited study |

## Confidence scorecard

| family or tool | high-stakes ready? (yes / with stated caveats / no) | validity | seams | scale envelope reached? | decisive findings |
| --- | --- | --- | --- | --- | --- |
| Point TMLE | with stated caveats | Check the actual targeting bound and study setup | A change in the correction goes unflagged | outside D | D-001 |

## Findings

### D-001: The logistic correction can use a much tighter probability bound than the cited study

- **Severity:** S1
- **Confidence:** confirmed
- **Lens:** validity
- **Area:** SUPPORT
- **Component:** Point TMLE, binary ATE, Targeting.submodel_alpha
- **Location:** `src/cleverly/_support.py:2209-2221,3496-3511` (point options, then `"Row {row.id} covers this configuration."`), `src/cleverly/_support_rows.py:337-355` (`point_row("T01", ["canonical-tmle"], families=_ALL_ARM`), `src/cleverly/methods.py:1918-1923` (`"alpha": targeting.submodel_alpha`), `src/cleverly/estimators/tmle.py:1452-1455,1806`.

**What is wrong.** Changing the correction's starting probability limits from [0.0005, 0.9995] to [0.35, 0.65] changes the interval. The estimate still says that T01.binary covers the configuration and lists no limits. This is a setting of the estimator itself, distinct from a user-supplied learner, the treatment propensity bound or the significance level.

**Why it is wrong.** [Read the support label](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/reading-output.md#read-the-support-label) asks whether a simulation checked coverage for this kind of interval and fit. The [settings table](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/settings.md#L104) describes the logistic correction bound. The binary primary uses the engine default (`tests/studies/canonical_tmle.py:239-260`), as does the property estimator (`tests/studies/canonical_properties.py:453-467`). The committed binary ATE at n=1,000 has coverage 0.950625 in 1,600 draws (reported SE 0.00542, `tests/canonical/tmle3/summary.csv:3`). No bound sweep appears in that declaration or `tests/canonical/tmle3/properties.csv:1-13`. The other T01.binary references address a bootstrap and a simultaneous band. Neither was requested. The code keys the fluctuation family but omits this numerical bound.

**Reproduction.** Run `python -B external-review/external-follow-up-audit/probes/D/grid_fit.py` with the pinned checkout installed. The short form uses the same seeded data.

```python
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly import CausalStudy, PointTreatment, ATE
rng = np.random.default_rng(712)
x = rng.normal(size=(1000, 2))
a = rng.binomial(1, 1 / (1 + np.exp(-.3*x[:,0])))
y = rng.binomial(1, 1 / (1 + np.exp(-.4*x[:,1]-.3*a)))
d = pd.DataFrame(x, columns=["x0","x1"]).assign(A=a,Y=y)
q = CausalStudy(d, design=PointTreatment(outcome="Y", treatment="A",
    adjustment=("x0","x1"))).identify(ATE(reference=0))
for b in (.9995, .65):
    e = q.estimate(outcome_learner=LogisticRegression(C=np.inf),
        treatment_learner=LogisticRegression(C=np.inf), random_state=712,
        cross_fit=False, g_bounds=(.01,.99), submodel_alpha=b)["ate"]
    print(b, e.support, e.ci)
```

Expected a scope warning or experimental label for .65. Observed supported with empty limits twice. The intervals are [0.043786, 0.164989] and [0.043567, 0.165179]. As a control, changing only `g_bounds` to (.35, .65) from the baseline gave experimental and named that bound. See `runs/D/grid_fit.txt`. These are individual fits. S1 follows the audit's unmeasured-configuration rule, with no assertion of a coverage failure.

**Impact.** A user limiting extreme predictions can quote the primary study as validation for a correction whose strength the study never tested.

**Suggested fix.** Carry the actual logistic correction bound into the support decision and label departures beyond measured values experimental until validated.

**Related.** X150-F1 concerns malformed settings. The setting here is valid. X151-F5/F18 concern arm leverage and do not explain this difference.

---

## Scale-envelope table

Outside D.

## Support-label scope table

Inventory in progress.

## Journey reports

Outside D.

## Regression of earlier fixes

Outside D.

## Coverage

| workstream | covered in depth | skimmed | not covered (and why) |
| --- | --- | --- | --- |
| D | Individual fits of T01.binary and T02.binary | Related studies and docs | Bias and coverage simulations belong to E |

## Areas that look sound

In the same probe the 80-row and 450-row fits fell below the arm effective-size floor and read experimental. Narrow treatment bounds independently changed the label. A matched row alone therefore does not establish that a released estimate will read supported.

## Open questions

Q1. Should the summary show the tested level when a user changes the confidence level? The 99.9% fit kept the supported label. `docs/user-guide/inference.md:28-29` expressly states that the label is unchanged and the studies checked 95%. This is a documented scope limit.
