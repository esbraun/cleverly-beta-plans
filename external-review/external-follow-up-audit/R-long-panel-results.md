# R · Longitudinal inputs, classifiers and positivity diagnostics

**One part of X163-F1 still reproduces.** Direct continuous-time survival fitting gives a raw conversion error on the archived string column. The wide, panel and discrete survival examples now handle categories as expected. The separation warnings, multi-finding summaries and classifier refusals passed the comparisons below.

## Regression of earlier fixes

| earlier id | still reproduces? | close variant fails? | EFA id |
| --- | --- | --- | --- |
| [X163-F1](../library-audit-2026-12-06/findings/X163-F1.md) | Partly. The last reported X170 witness still fails. No recurrence on the inline fit, p05, r12, panel or discrete survival cases. | No additional failure on pandas string, Arrow, time-varying category, panel engagement or oversized category. | R-128 |
| [X163-F4](../library-audit-2026-12-06/findings/X163-F4.md) | No. Both original fold settings warned and reported the at-risk signal. Point and one-node comparators warned too. | No on three folds or iterated survival. Restoring treatment silenced the warning. | — |
| [X163-F6](../library-audit-2026-12-06/findings/X163-F6.md) | No. Three breaches yielded one finding note and a nonempty assessment summary. | No with two repeats and four breaches. Reconstructing per-breach codes exposed the collision. | — |
| [X163-F7](../library-audit-2026-12-06/findings/X163-F7.md) | No on the reconstructed two-node classifier calls. | No with forest or on SDR and sequential g-computation. Declaring a pseudo regressor worked throughout. | — |
| [X163-F8](../library-audit-2026-12-06/findings/X163-F8.md) | No on the recovered count fixture with logistic regression or CatBoost. | No on three other estimators. Numeric regression and binary CatBoost controls ran. | — |
| [X168-F4](../library-audit-2026-12-06/findings/X168-F4.md) | No. One-step hazard targeting warned and detected both arms. | No with ten folds. Unmodified treatment was quiet in sample. | — |

## Evidence and limits

Read at plans checkpoint `41c65037d17901a83149261a79fc9a90fa78e100`. The [worker](runs/wave-long-all.txt) records library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e` and plans `aafd64606630fabbc2c7f0a25ada24eee5810dc2`. Debian 12 x86-64, eight CPUs, 31 GiB, no swap, six native thread limits at one. Python 3.13.18, cleverly 0.2.11 from source, NumPy 2.5.4, pandas 3.1.1, scikit-learn 1.9.1 and CatBoost 1.2.10. No PyPI comparison.

[Expectations and historical revisions](R-long.md), [brief](briefs/R-long.md), [dispatcher](probes/R/long.sh) and [source selection](probes/R/long.py#L84-L238). The recorded assignment was

```bash
bash briefs/short.sh long-all aafd64606630fabbc2c7f0a25ada24eee5810dc2 categories,views,separate,hazard,classes,trim,identity,bca,blip,control,placebo,keys
```

These five text receipts all end with their completion marker, status and GNU time exit 0, and empty stderr. The driver also records caught exceptions in stdout. These are fixed frames with no simulation verdict.

| receipt | elapsed / cap (s) | peak RSS (KiB) |
| --- | ---: | ---: |
| [categories](runs/R-long/categories.jsonl) | 7.29 / 300 | 325924 |
| [views](runs/R-long/views.jsonl) | 6.49 / 300 | 368692 |
| [separate](runs/R-long/separate.jsonl) | 11.28 / 360 | 473444 |
| [hazard](runs/R-long/hazard.jsonl) | 7.08 / 360 | 314972 |
| [classes](runs/R-long/classes.jsonl) | 7.79 / 420 | 393784 |

### Encoding and refusal controls

[Categories](runs/R-long/categories.jsonl#L4-L20) shows three estimands and a `SparseInfluenceWarning` for the inline 500-row fit. On p05, replacing W2 by its sign as a pandas category, the historical “object string” assignment, explicit string or Arrow table gave the same printed contrast and SE (0.3352, 0.0291). The historical assignment did not force or print object dtype. The original numeric W2 gave 0.3285 and categorizing L2 instead gave 0.3459. All six p05 rows were supported with no warnings.

The r12 integer category and explicit indicators both gave 0.3924350385829995 with four level columns. Reading the same codes as floats gave 0.390362710212983 with one R column. This control detects the historical silent conversion. The panel's second history acquired `age__lo` or both `eng__lo@1` and `eng__lo@2` when changing those roles separately. These are ingestion checks.

[Views](runs/R-long/views.jsonl#L3-L8) shows p10 point and binned `TimeToEvent` calls completed. The p18 numeric codes gave −0.132646. The categorical numeric strings raised `DataError` naming `cat` and its 780 observed levels. These are successive random draws. They test the two input policies and cannot establish a paired effect of changing dtype. Both scripts suppress warnings.

### Separation and assessment

[Separate](runs/R-long/separate.jsonl) uses r06, n = 2,000, seed 3, fit seed 0. Setting A1 to the sign indicator of W1 gave a `PositivityWarning` in each fit below despite zero follower truncation throughout. The at-risk shares are for node one, always then never. Node two was zero. All four contrasts retained the supported label.

| folds × repeats | at-risk shares | contrast | inverse-weight breaches | current / reconstructed finding codes | summary characters |
| --- | --- | ---: | ---: | ---: | ---: |
| 1 × 1 | .3420 / .3625 | .1670 | 0 | 0 / 0 | 4815 |
| 2 × 1 | .3075 / .3275 | .1794 | 4 | 1 / 4 | 4840 |
| 3 × 1 | .3235 / .3425 | .1819 | 3 | 1 / 3 | 4840 |
| 3 × 2 | .3225 / .3425 | .1681 | 4 | 1 / 4 | 4840 |

For two repeats the diagnostic rows describe the first split. [The mutation](probes/R/long.py#L128-L137) regenerates `inverse_weight_finding` once per failing test. It demonstrates duplicate codes without running the old summary builder. One fold alone could not test the collision. The summaries were measured by length, so their wording and individual assessment flags remain unchecked. Restoring A1 at one and two folds cleared both shares and warnings, with no breaches. The r07 restriction to C1 = 1 gave a point warning (69.6% outside bounds) and a one-node warning (plan c, 36.8%). These are different diagnostics. The generating truth predates the treatment overwrite.

[Hazard](runs/R-long/hazard.jsonl#L4-L238) uses 1,500 units, seed 1, fit seed 0 on p03. With A = W1, both iterated and one-step hazard fits warned in sample and with ten folds. At time one the reported shares .501333 and .498667 match 752/1500 and 748/1500 for the opposite arm. All later shares and all follower truncation shares were zero. A follower-only rule would miss the violation. The warning threshold .0177 exceeds the displayed .01 probability limit as [specified](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/longitudinal-tmle.md#L171-L194).

The in-sample contrasts were .092615 (iterated, supported) and .079329 (hazard, experimental), then .092583 and .083743 with ten folds (both experimental). The p04 point comparator warned on 100% of units. With [original A](runs/R-long/hazard.jsonl#L239-L333) both in-sample models were quiet with zero shares. The driver's final “nonfollowers” line still counts W1 levels there and cannot validate actual following after restoration. Hazard node epsilon is intentionally NaN with a fit-level convergence verdict (`src/cleverly/validation/longitudinal.py:961–963,1008–1021`). The warnings address extrapolation. These comparisons cannot establish identification or interval performance.

### Classifier controls

[Classes](runs/R-long/classes.jsonl) reconstructs F7 and F8 from the historical descriptions and recovered fixtures. The exact original random frames were unavailable. Counters wrap selected local learner classes only.

* On the two-node p05 panel, logistic regression and random forest without a pseudo learner raised `MethodConfigurationError` naming `pseudo_learner` for LTMLE, SDR and sequential g-computation. All six counters were empty. Adding linear pseudo regression gave six finite contrasts (.32805–.33712), each with two linear fits and active classifier counters.
* The 600-row fixture had 69, 143, 172 and 107 observed outcomes at 0 through 3, with `q_bounds=(0,3)`. All three estimators plus parametric g-formula refused logistic and 50-iteration CatBoost classifiers with `CapabilityError` identifying the Gaussian outcome and remedy. All eight counters were empty. Linear regression yielded 1.04301, 1.04238, 1.06287 and 1.10430 respectively with active counters. The binary LTMLE control fitted CatBoost twice and gave .26412. The count helper suppresses warnings internally.

## Findings

### R-128: Direct continuous-time survival fitting raises a raw error without naming the text covariate

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** SURV
- **Component:** `ContinuousSurvivalTMLE.fit` frame validation
- **Location:** [src/cleverly/survival/engine.py:1058–1059,1076–1077,1093–1107](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/survival/engine.py#L1058-L1107)

**What is wrong.** A text baseline on the public direct fit raises a raw `ValueError` naming the value `'hi'`. It omits the column and the encoding remedy.

**Why it is wrong.** [What is refused](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/continuous-time-survival.md#L1062-L1068) promises “`DataError` naming the column” for a text or category covariate. The direct fit and its planning method share a private container builder that calls `frame[name].to_numpy().astype(float)` at line 1105. Its finiteness check comes too late. The continuous study route in `src/cleverly/study.py:2319–2332` goes through `survival/data.py:114`, which calls `refuse_non_numeric` (`utils/frames.py:237–267`). The related test in `tests/unit/test_longitudinal_text_covariates.py:293–300` exercises that container. These route and planning distinctions follow from source.

**Reproduction.** The command above runs `views`. The seeded case uses `rows/X170/probes/law.py` at plans `3b49d2bad7b3adad1c8da6cda6f9cab484b20eb9` alongside `p02_edges.py` line 55.

```python
import numpy as np
from law import draw
from cleverly.survival import ContinuousSurvivalTMLE, CoxHazard

f = draw(600, seed=3)
g = f.assign(x3=np.where(f.x1 > 0, "hi", "lo"))
m = ContinuousSurvivalTMLE((1., 2.), cross_fit=False, random_state=0,
                           hazard_library=[CoxHazard("main")],
                           censoring_library=[CoxHazard("main")])
m.fit(g, time="time", event="event", treatment="A", baseline=["x1", "x2", "x3"])
```

[Observed](runs/R-long/views.jsonl#L9-L12) `ValueError: could not convert string to float: 'hi'`. Expected `DataError` naming `x3`. The base numeric fit on `f` with just `x1,x2` completed without warnings. The control removes x3 entirely.

**Impact.** A caller catching `DataError` can miss this one. `DataError` subclasses `ValueError` (`src/cleverly/exceptions.py:166`), so catching the narrower type leaves a plain `ValueError` uncaught. A user with several text columns has to locate the culprit. Numeric-looking labels could pass this cast as magnitudes, a source-level risk only. The receipt demonstrates a wrong refusal on an unsupported input, with no numerical result.

**Suggested fix.** Apply the same dtype guard before the direct cast. Cover direct fitting and planning with text and numeric-looking categories and keep the numeric control.

**Related.** This is the surviving X170 example explicitly recorded in [X163-F1](../library-audit-2026-12-06/findings/X163-F1.md#L47-L50). [X170-F1](../library-audit-2026-12-06/findings/X170-F1.md) covered other invalid shapes, columns and fold counts in the same script. X170-F2 concerned invalid settings and F3/F4 concerned scale. No matching EFA cause found.
