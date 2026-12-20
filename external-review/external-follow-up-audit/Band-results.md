# R · Fixed checks of repeated simultaneous bands

Library pin `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. Both checks use the [reviewed script](reviews/band-repeat.py), [GCP output](runs/R-verify/repeat-band.jsonl) and [execution record](runs/R-verify/repeat-band.time). These are deterministic comparisons on two fixed datasets. The 10,000 draws are the band's internal calculation. Neither check estimates sampling coverage or has a coverage MCSE.

### R-109: Duplicating a leverage-corrected family narrows the direct helper's band

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** RESULT
- **Component:** `cleverly.inference.multiplier.median_bands` without replicate weights
- **Location:** `src/cleverly/inference/multiplier.py:1686–1703` uses `_band_std_error(estimate)` at line 1693 where the single-family call at line 937 uses `_critical_std_error(estimate)`.

**What is wrong.** With the fitted cluster codes and the same multiplier seed, each copy of one family gives a smaller critical value in the repeated helper than in the fitted band or the indexed single-family function. Both direct bands read experimental. The repeated helper cancels almost all the leverage widening in this example.

**Why it is wrong.** The [repeated-band rule](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/inference.md#L1429-L1435) takes the median of per-split critical values using one seed. [The clustered regression test](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/unit/test_inference.py#L1092-L1102) explicitly requires equality for duplicate inputs. Separately, [the leverage test](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/unit/test_arm_leverage.py#L1208-L1229) requires the critical value to stay unchanged when the variance correction is applied.

The correction multiplies variance by m without changing the curve (`src/cleverly/inference/influence.py:3088–3098`). The [critical-value rule](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/inference/multiplier.py#L1295-L1315) says “the critical value is the uncorrected fit's”. Both paths use the corrected standard error for endpoints (lines 1551–1554). For the same absolute multiplier numerator U and uncorrected SE s, the single path maximizes U/s across members. The repeated path maximizes U/(s√m) (lines 781–798, 1691–1700). Here every m exceeds one, so the second maximum cannot be larger. The empirical quantile and its common floor preserve this ordering. The difference comes before taking the median of two equal values.

**Reproduction.** From this audit directory with the pinned library installed, run `python -B reviews/band-repeat.py` with the library checkout root on `PYTHONPATH`. The first check uses the following fixed inputs.

~~~python
from dataclasses import replace
import numpy as np
import pandas as pd
from scipy.special import expit
from sklearn.linear_model import LogisticRegression as LR
from cleverly.estimators import TMLE
from cleverly.inference.multiplier import median_bands, simultaneous_bands

rng = np.random.default_rng(149)
c = np.repeat(np.arange(60), 40)
w = rng.normal(size=len(c))
a = rng.binomial(1, expit(.4*w))
y = rng.binomial(1, expit(2.5*rng.normal(size=60)[c] + .5*a + .2*w))
fit = TMLE(outcome_learner=LR(), treatment_learner=LR(), estimands=["ey", "ate"],
           random_state=0, n_multiplier=10000, multiplier_kind="mammen").fit(
    pd.DataFrame(dict(W=w, A=a, Y=y, cl=c)), outcome="Y", treatment="A",
    covariates=["W"], id="cl").single()
fam = {k: fit.estimates[k] for k in fit.simultaneous.bands}
plain = {k: replace(e, variance=e.variance/e.leverage.multiplier, leverage=None)
         for k, e in fam.items()}
for d in (fam, plain):
    one = simultaneous_bands(d, cluster=c, random_state=0)
    two = median_bands([d, d], d, cluster=c, random_state=0)
    print(one.critical_value, two.draw_critical_values, one.bands["ate"], two.bands["ate"])
~~~

[Observed](runs/R-verify/repeat-band.jsonl) lines 1–3, with agreement expected within relative tolerance 1e−12.

| Family | Single critical value | Each duplicate and median | ATE band, single | ATE band, repeated |
| --- | ---: | ---: | --- | --- |
| As fitted, factors 1.07583–1.07652 | 2.2841219753813253 | 2.201462496962051 | [0.036764, 0.146078] | [0.038758, 0.144124] |
| Control removing only the leverage correction | 2.284121975381325 | 2.284121975381325 | [0.038759, 0.144123] | [0.038759, 0.144123] |

**Impact.** An analyst calling the helper directly can obtain tighter limits from duplicate inputs. This is a constructed identity check on a single fit. The [technical reference](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/inference.md#L1381-L1386) discusses direct calls to both functions and `median_bands` appears in the module's `__all__` at line 376. The [API definition](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/api/index.md#L7-L9) limits the supported public API to the [object index](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/api/object-index.rst#L348-L356), which lists `simultaneous_bands` alone of the two. The indexed function agrees with the fit. Ordinary repeated point fits omit or refuse the band. Repeated projections skip arm leverage and learned-rule fits use the single-family path (`src/cleverly/estimators/tmle.py:4879–4896,4911–4928,5131–5167`). No evidence here establishes undercoverage or a wrong fitted band.

**Suggested fix.** Use the single-family critical-value SE rule for each non-replicate draw and add a leverage-corrected family to the duplicate-input test.

**Related.** [X149-F1](../library-audit-2026-12-06/findings/X149-F1.md) remains fixed. Both functions refused absent codes, 30 codes and one code per row in the [original check](runs/evidence/bands-only.jsonl). This is a new interaction with the correction associated with X151-F5. X150-F3 concerned the timing of a refusal.

---

### R-110: The repeated-band helper labels an unmeasured G44 t band supported

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** SUPPORT
- **Component:** `cleverly.inference.multiplier.median_bands` with `band_reference="t"`
- **Location:** `src/cleverly/inference/multiplier.py:1704–1716` passes `support=combine_support([estimate.support for _, estimate in items])`. The t-band constructor keeps it at lines 1208–1226.

**What is wrong.** Rebuilding the G44 longitudinal fit's repeated t band from its actual splits reproduces every endpoint and split critical value. The fit reports experimental. The direct helper reports supported and cites `longitudinal-repeated-crossfit`, even though that study measures a different reference distribution.

**Why it is wrong.** [The t reference](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/inference.md#L1488-L1492) explicitly includes `median_bands` and says a repeated t band “reads `experimental` on every row”. The [evidence limitations](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/band-t-reference.md#L273-L279) exclude repeated fits. G44's [band mapping](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_support_rows.py#L9424) names the default `d_ltmle` band. The [registered cell](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/longitudinal_repeated_crossfit/properties.csv#L59-L60) measured that band at n = 8,000. The [law D study](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/longitudinal_repeated_crossfit.py#L338-L360) uses the defaults, including the normal reference (`src/cleverly/inference/multiplier.py:406–409`). The label check below uses the library's smaller [unit fixture](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/unit/test_longitudinal_repeats.py#L1275-L1285) and compares two reports on that same fit. The reference exclusion holds at every n.

The helper combines only pointwise statuses. [Matching records survive](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_support.py#L253-L260) without any check of the band configuration. By contrast, the [longitudinal engine](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/longitudinal/estimator.py#L10986-L11021) replaces that provisional status after checking options, draw count and fit shape. The [band rule](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_support.py#L4784-L4815) explicitly rejects support for repeated t bands.

**Reproduction.** With the pinned checkout root on `PYTHONPATH`, run `python -B reviews/band-repeat.py` from this audit directory. The second check uses three actual cross-fitting splits.

~~~python
from tests.unit._longitudinal_repeats_support import frame, ltmle
from cleverly.inference.multiplier import median_bands

fit = ltmle(frame(n=2000, seed=4601), repeats=3, random_state=11, simultaneous=True,
            multiplier_kind="mammen", band_scale="logit", band_reference="t",
            n_multiplier=10000)
b = fit.simultaneous
fam = {k: fit.estimates[k] for k in b.bands}
rebuilt = median_bands([r.estimates for r in fit.repeats], fam,
    random_state=fit.config.multiplier_seed, cluster=fit.data.cluster,
    alpha=b.alpha, n_replicates=b.n_replicates, kind=b.kind,
    band_scale=b.band_scale, band_reference=b.reference)
print({(e.support.row, e.support.label) for e in fam.values()})
print(b.bands == rebuilt.bands, b.draw_critical_values == rebuilt.draw_critical_values)
print(b.support, rebuilt.support)
~~~

[Observed](runs/R-verify/repeat-band.jsonl) lines 4–7. All five members were supported on `G44.law_d.tmle`. Both equality checks returned `True`. Expected both band labels to be experimental. The engine control said “No band-t-reference cell measures a repeated t band.” The helper returned `supported` and “Row G44.law_d.tmle covers this configuration.”

**Impact.** A direct caller can mistake pointwise evidence for joint calibration. The [reference describes calling the helper](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/inference.md#L1381-L1386), but the [supported API definition](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/api/index.md#L7-L9) excludes objects missing from the index. Indexed [LTMLE](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/api/object-index.rst#L134) reaches G44 and reports the correct experimental label. A study retaining all members returns that band, and a narrowed family is explicitly experimental (`src/cleverly/study.py:4402–4409,4430–4440`). The indexed [single-family function](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/api/object-index.rst#L349-L355) has no per-split input. Its normal, t and replicate paths use the unclassified default (`src/cleverly/inference/multiplier.py:478,938–984,1092–1125,1208`, `src/cleverly/_support.py:215–218`), which reads experimental. I found no indexed path to this false label. The S3 rating reflects this limited exposure, consistent with R-106. The comparison establishes a label error alone.

**Suggested fix.** Return unclassified support from the standalone helper until a fit checks the joint band's options, draw count and shape.

**Related.** R-106 is a similar exposure through non-indexed contrast functions. X149-F1 and R-109 concern different checks. This check uses actual cross-fitting splits and is independent of leverage correction.
