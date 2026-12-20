# External follow-up audit findings

- Auditor: Codex, R historical recovery
- Date: 2026-12-19
- cleverly-tmle commit: `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`
- PyPI version checked: none in this packet. Editable source reported 0.2.11.
- Machine: [Debian 12, x86-64](runs/wave-policy-all.txt), eight CPUs, 31 GiB RAM, one thread per native pool, Python 3.13.18, NumPy 2.5.4, pandas 3.1.1, SciPy 1.18.1, scikit-learn 1.9.1
- Time spent: about 96 seconds of probe subprocess time, plus setup and review. Workstream R.

## Summary

All 12 [GCP packets](runs/R-policy/) exited zero with empty stderr. The
[brief](briefs/R-policy.md) ran at plans revision
`f55556a2965f1573cf894fb939a75c0ee28a5b03`. The [independent review](reviews/R-mediation.md)
and the [study-law check](probes/R/mediation_scope.py) both found an unsupported claim
about mediation risk ratios when the design omits an intermediate confounder.
That defect is reachable through the indexed API. A separate discrepancy affects
two lower-level functions outside the API index. These fixed inputs establish
scope and consistency only. They provide no estimate of repeated-sampling coverage.

| id | severity | confidence | lens | area | title |
| --- | --- | --- | --- | --- | --- |
| R-105 | S1 | confirmed | validity | MED | Interventional risk ratios without an intermediate confounder inherit calibration from a different design |
| R-106 | S3 | confirmed | seam | MED | Lower-level contrast functions upgrade unmeasured mediation quantities to supported |
| R-107 | S3 | confirmed | seam | DOCS | The survival reference points to unavailable contrast helpers |
| R-108 | S4 | confirmed | seam | SUPPORT | Rounding makes a dose support floor appear smaller than itself |

## Findings

### R-105: Interventional risk ratios without an intermediate confounder inherit calibration from a different design

- **Severity:** S1
- **Confidence:** confirmed
- **Lens:** validity
- **Area:** MED
- **Component:** `InterventionalMediation(scale="ratio")` and `MediationResult.ratio()`
- **Location:** `src/cleverly/estimators/mediation.py:127–134,584–596,1411–1424`. The scale table includes `"interventional": frozenset({"difference", "ratio"})`. Neither lookup conditions on `data.has_confounder`.

**What is wrong.** A user can omit the treatment-affected mediator–outcome confounder
Z, request interventional risk ratios and get three `supported` intervals. Their
reason says “The registered mediation-static study measures this configuration”.
The corresponding natural ratios on the same data read `experimental` because the
study has no ratio calibration for the branch without Z.

**Why it is wrong.** [Estimate the interventional effects](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/mediation.md#L36-L86)
makes Z optional and offers risk ratios. [How much to trust the interval](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/mediation.md#L166-L181)
reserves support for calibrated block ratios. The [study declaration](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/mediation_static.py#L517-L525)
adds ratio cells only for law S, which has binary Z. Its [calibration table](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/mediation_static/properties.csv#L11-L64)
shows the three S ratio rows at lines 50, 56 and 62. S0, the branch without Z,
has blocks and differences only at lines 11–28. The [study report](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/mediation-effects.md#L450-L454)
confirms the same scope.

The two estimands have [different causal assumptions](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/mediation.md#L67-L73).
That distinction leaves the statistical calculation identical here. The [study engine](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/_mediation_static_law.py#L945-L975)
selects the natural route without Z. The library records the requested class and Z
separately at `src/cleverly/study.py:6676–6689`, and both classes call the same
static estimator at `src/cleverly/estimators/mediation.py:1135–1154`. Removing Z
changes the calculation itself. The [pseudo-outcome](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/_mediation_targeting.py#L368-L375)
loses its mixture over Z and the [influence curve](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/_mediation_targeting.py#L603-L615)
loses a term. Calibration with Z therefore does not measure the implementation without Z.

**Reproduction.** Run `python -I reviews/R-mediation.py` from the audit directory
in the pinned editable environment. The [independent witness](reviews/R-mediation.py)
reduces to the following comparison.

~~~python
import numpy as np
import pandas as pd
import cleverly as c
from sklearn.linear_model import LinearRegression, LogisticRegression

rng = np.random.default_rng(819)
w = rng.binomial(1, .5, 2000)
a = rng.binomial(1, .45 + .1*w)
m = rng.binomial(1, .25 + .35*a + .1*w)
y = rng.binomial(1, .15 + .1*a + .35*m + .1*w)
study = c.CausalStudy(pd.DataFrame(dict(W=w, A=a, M=m, Y=y)),
    design=c.MediatedTreatment(outcome="Y", treatment="A",
                               mediators=("M",), adjustment=("W",)))
def fit(target):
    return study.estimate(target(scale="ratio"), random_state=819,
        outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(),
        pseudo_learner=LinearRegression())

natural, inter = fit(c.NaturalMediation), fit(c.InterventionalMediation)
for x, z in [("nde_rr", "ide_rr"), ("nie_rr", "iie_rr"), ("nte_rr", "ite_rr")]:
    u, v = natural[x], inter[z]
    print(x, u.support.label, z, v.support.label, v.psi, v.ci,
          np.max(np.abs(u.influence_curve - v.influence_curve)))
print(inter.ratio("ey_med[a=1,m=1]", "ey_med[a=1,m=0]").support.label)
~~~

Expected `experimental` for all ratios without Z. [Observed](runs/R-policy/medreview.jsonl)
identical point estimates, standard errors, endpoints and influence curves for each
pair, with different labels.

| effect | natural | interventional | estimate | 95% interval |
| --- | --- | --- | ---: | --- |
| direct | experimental | supported | 1.391422 | 1.232204–1.571214 |
| indirect | experimental | supported | 1.297155 | 1.224379–1.374256 |
| total | experimental | supported | 1.804890 | 1.611090–2.022002 |

The interventional result method also labelled the indirect ratio supported.
A [second witness](runs/R-policy/medscope.jsonl) used the registered S0 sampler
and truth learners once at n = 2,000, seed 440062. Run
`python -I probes/R/mediation_scope.py /path/to/efa-src/tests/studies` with the pinned
library checkout. The total ratio was 1.679727 (1.523033–1.852541) and had the
same label discrepancy. Maximum numerical difference across the matched sets was zero.
Reversing effect order produced a gap above 0.00001. The S control retained support
for the three calibrated ratios and marked the odds ratio experimental.

**Impact.** An analyst can cite a study-backed interval for a direct, indirect or
total risk ratio on a design the study omitted. The tests establish false assurance.
Actual coverage on this branch remains unknown.

**Suggested fix.** Require Z for the interventional ratio license at fit time and
in `result.ratio()` until a registered calibration covers the branch without Z.
Preserve the measured block labels.

**Related.** X162-F1. Its original result-method reproductions now behave correctly.
This variant affects even the fit’s own reported ratios.

---

### R-106: Lower-level contrast functions upgrade unmeasured mediation quantities to supported

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** MED
- **Component:** `cleverly.inference.results.smooth_contrast` and `ratio_contrast`
- **Location:** `src/cleverly/inference/results.py:79,86,891,1654` calls `combine_support` for derived quantities. At `src/cleverly/_support.py:294–311` the loop considers only records with `record.row is not None`.

**What is wrong.** The general functions can return a supported interval for the
same natural ratio, odds ratio or mediated proportion that the result methods
mark experimental. Supported mediation blocks have no row identifier. The generic
check finds no row to challenge the derived quantity and returns the input support.
The [result methods](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/mediation.py#L514-L607)
explicitly downgrade unmeasured quantities.

**Why it is wrong.** [Learners and the support label](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/mediation.md#L380-L391)
requires evidence for derived quantities. The [inference reference](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/inference.md#L638-L644)
names the shared smooth function, and both functions appear in their module’s
`__all__`. However, the [API guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/api/index.md#L7-L9) defines
the supported public API by the [object index](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/api/object-index.rst#L348-L356).
Neither function appears there. This limits the finding to an inconsistency
exposed by direct lower-level calls.

**Reproduction.** Run `python -I reviews/R-mediation.py`. The following excerpt
uses the same seed, fit and block pair.

~~~python
import numpy as np
import pandas as pd
import cleverly as c
from sklearn.linear_model import LinearRegression, LogisticRegression

rng = np.random.default_rng(819)
w = rng.binomial(1, .5, 2000)
a = rng.binomial(1, .45 + .1*w)
m = rng.binomial(1, .25 + .35*a + .1*w)
y = rng.binomial(1, .15 + .1*a + .35*m + .1*w)
study = c.CausalStudy(pd.DataFrame(dict(W=w, A=a, M=m, Y=y)),
    design=c.MediatedTreatment(outcome="Y", treatment="A",
                               mediators=("M",), adjustment=("W",)))
def fit(target):
    return study.estimate(target(scale="ratio"), random_state=819,
        outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(),
        pseudo_learner=LinearRegression())

from cleverly.inference.results import ratio_contrast, smooth_contrast
r = fit(c.NaturalMediation)
x, z = "ey_med[a=1,m=1]", "ey_med[a=1,m=0]"
div = lambda p: p[0] / p[1]
grad = lambda p: np.array([1/p[1], -p[0]/p[1]**2])
for e in [r["nie_rr"], r.ratio(x, z),
          r.contrast(div, [x, z], scale="ratio", gradient=grad),
          ratio_contrast(r.estimates, x, z, n=r.n, name="rebuilt"),
          smooth_contrast(r.estimates, div, [x, z], n=r.n,
                          scale="ratio", gradient=grad)]:
    print(e.psi, e.ci, e.support.label)
~~~

Expected five experimental labels. The [review](runs/R-policy/medreview.jsonl)
returned three experimental and then two supported, all at 1.297155
(1.224379–1.374256). Maximum absolute difference from the native log influence
curve was below 9e-16. The smooth helper preserved the experimental label for
an identity map of `nie_rr`. The [historical comparison](runs/R-policy/derived.jsonl)
also found the upgrade for an incremental risk ratio, interventional odds ratio,
mediated proportion and squared direct effect. The measured interventional risk
ratio with Z remained supported through both routes.

**Impact.** An analyst calling the functions directly can attach an unearned
study claim to a derived estimate. The indexed natural ratio and general
`MediationResult.contrast()` gave the expected experimental labels.

**Suggested fix.** Carry the scope of derived evidence into the shared functions
and default to experimental when it is missing. Retain explicit licenses for
measured ratios.

**Related.** X162-F1, R-105. This path depends on the row identifier and applies
even with Z.

---

### R-107: The survival reference points to unavailable contrast helpers

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** DOCS
- **Component:** Switched variance in continuous-time survival
- **Location:** `docs/technical-reference/continuous-time-survival.md:352–356`, “The switched variance”, names `cleverly.inference.smooth_contrast` and `ratio_contrast`. See `src/cleverly/inference/__init__.py:1–49` and `src/cleverly/inference/results.py:79,86`.

**What is wrong.** Neither function is available on `cleverly.inference`.
Both are available one module deeper, on `cleverly.inference.results`.

**Why it is wrong.** [The switched variance](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/continuous-time-survival.md#L352-L356)
describes a refusal that explains how to handle the variance matrix. Someone
following the given path cannot reach the refusal. The [inference reference](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/inference.md#L642)
gives the correct path for `smooth_contrast`.

**Reproduction.** Run `python -I probes/A/contrast_path.py` for the
[deterministic lookup](probes/A/contrast_path.py). No data or random draws enter.

~~~python
import cleverly.inference as parent
from cleverly.inference import results
for key in ("smooth_contrast", "ratio_contrast", "make_estimate", "absent_probe_control"):
    print(key, callable(getattr(parent, key, None)), callable(getattr(results, key, None)))
~~~

Expected callable helpers on the documented parent. [Observed](runs/R-policy/imports.jsonl)
`False True` for both, `True True` for the available control and `False False`
for the invented name.

**Impact.** A reader trying to verify the restriction encounters a name lookup
failure before the variance check. This probe makes no claim about switched
variance arithmetic.

**Suggested fix.** Direct users to `ContinuousSurvivalResult.contrast()` and
`.ratio()`. If naming the lower-level functions, use their full submodule path
and identify their API status.

**Related.** R-106 concerns the behavior of those functions on other inputs.

---

### R-108: Rounding makes a dose support floor appear smaller than itself

- **Severity:** S4
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** SUPPORT
- **Component:** Dose-response support reason
- **Location:** `src/cleverly/estimators/dose_response.py:1260–1265` compares `support_floor < DEFAULT_SUPPORT_FLOOR` but formats the values using `{support_floor:g}` and `{DEFAULT_SUPPORT_FLOOR:g}`. The band collects the reasons at lines 1767–1776.

**What is wrong.** A valid floating-point value immediately below 60 displays
as 60 in the explanation of why it is below 60.

**Why it is wrong.** [Support label](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/dose-response.md#L381-L385)
draws a strict distinction between 60 and any lower floor.
`src/cleverly/dose_response.py:83,302,338–339` accepts finite nonnegative
floors. The message hides the distinction that controls the label.

**Reproduction.** The [floor packet](runs/R-policy/floor.jsonl) uses X158’s
[original fixed frame and estimators](../library-audit-2026-12-06/evidence/X158/probes/common.py).
From the audit directory run this excerpt with `python -I -` on the pinned source.

~~~python
import numpy as np
from runpy import run_path

src = run_path("../library-audit-2026-12-06/evidence/X158/probes/common.py")
f = src["law"](1500, 1)
for floor in (60., np.nextafter(60., 0.)):
    curve = src["DoseResponse"](doses=[1., 2.5, 4., 4.4], bandwidths=[.8],
                                support=(.5, 4.5), support_floor=floor)
    r = src["est"](curve=curve).fit(f, outcome="Y", treatment="A",
                                   covariates=["W1", "W2"])
    print(float(floor), r[r.pair_support[0].name].support.label, r.band.support.reason)
~~~

At 60 the first two interior pairs read supported. At 59.99999999999999 all
four correctly read experimental, but the band reason begins “The support floor
is 60, below the 60”. The expected reason should preserve the unequal values.
At zero the same formatter displayed two distinct values.

**Impact.** A user passing a computed threshold near the boundary cannot explain
the downgrade from the displayed numbers. The eligibility comparison is correct.

**Suggested fix.** Show round-trip precision whenever the formatted values would
otherwise coincide, or state that the supplied floor is strictly below 60.

**Related.** X158-F7 concerns eligibility. EFA-032 concerns the evidence described
for low-support pairs. This issue comes from numeric formatting.

---

## Regression of earlier fixes

The [source ledger](R-policy.md) pins each archival path, parent revision, Git blob
and line selection. These results supersede its pre-run expectations. Use the
[dispatch command](briefs/R-policy.md) at the plans revision above for provenance.
No registered study ran.

| earlier id | still reproduces? | close variant fails? | EFA id |
| --- | --- | --- | --- |
| X158-F1 | [p10_labels](runs/R-policy/dosemsm.jsonl) found both in-sample stratified links supported. The original absence of calibration cells is resolved. | Six other combinations were experimental. The disclosed calibration learner differs from p10’s five-bin logistic hazard. No coverage inference from this replay. | — |
| X158-F2 | Unrun, sampling spread versus standard error requires the p06 simulation. | Coarse and fine grids pending. | — |
| X158-F6 | Unrun, A1 is a coverage study. | Paired one-step comparison pending. | — |
| X158-F7 | [p15_floor](runs/R-policy/floor.jsonl) found no supported pair at floors 0 or 30. Points agreed across all five historical floors. | Just below 60 all experimental, with a display defect. At 60, 200 and 1e9 respectively two, three and four pairs fell below the floor. | R-108 |
| X158-F8 | [p15_floor](runs/R-policy/floor.jsonl) found four experimental interior pairs and an experimental band for each alternative kernel. All supported on the matched Epanechnikov control. | Uniform at 200 remained experimental even for the pair above the floor. | — |
| X158-F9 | Unrun, default and 17-bin dose curve and MSM memory. | Scale pending. | — |
| X159-F1 | [p04_ep_labels](runs/R-policy/ep.jsonl) retained the first five measured settings. Nonnegative continuous log ratio read experimental. | Outcome and bounds divided by 16 still experimental. Binary log ratio supported. | — |
| X159-F3 | [p13_schedule_label](runs/R-policy/schedule.jsonl) supported only the measured rule. Fixed and callable five gave matching predictions. Zero produced a flat 0.991. | Deviations at 1,500 alone or 2,000 alone were experimental even when the fit predictions were unchanged. | — |
| X159-F4 | [p14_duplicate_terms](runs/R-policy/collision.jsonl) refused the duplicate `a:b`. | Binary Y also refused. Renaming the raw column retained seven terms, including `a.b` 0.781057 and `a:b` 0.031114. | — |
| X159-F5 | Unrun, 30- and 70-modifier projection memory. | Scale pending. | — |
| X159-F6 | [Harness point-bin-bin](runs/R-policy/withheld.jsonl) reported both coefficients via frame and summary, with an empty split-spread mapping on withheld repeats. | One and three splits and the separate x1 reconstruction reported. The TMLE control showed both spread entries. | — |
| X160-F2 | Unrun, exposure ranking memory with retained fits. | Scale pending. | — |
| X161-F1 | Unrun, learned-rule versus ATE design memory. | Scale pending. | — |
| X161-F5 | [p11_frozen](runs/R-policy/frozen.jsonl) reproduced 0.558215 exactly in order with either fold setting. All six reorders refused before any observed logistic fit. | One changed W1 value refused. Removing the binding on a copy allowed reversal, giving 0.453285 and ten observed fits, as many as the in-order control. | — |
| X162-F1 | [p02_labels](runs/R-policy/derived.jsonl) gave matching experimental natural ratios 1.562028 (1.415403–1.723843). All other originally unmeasured result-method cases read experimental. | Yes, interventional ratios without Z and direct shared helpers. Reverse natural ratio experimental. Measured risk ratio with Z supported through both routes. | R-105, R-106 |
| X162-F2 | Unrun, natural mediation memory extrapolation. | Scale pending. | — |
| X162-F9 | [p08_positivity](runs/R-policy/positivity.jsonl) recorded and summarized a warning on the supported mediation fit, 31.4% for g and 34.2% for h. Point TMLE also warned. | Incremental warned for h only, matching 34.2% for h and zero for r. Reducing the treatment slope to 0.4 silenced all three warnings. | — |

The [stratified MSM artifact](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/npcausal_stratified_incremental/properties.csv#L62-L157)
contains diagnostic readings at n = 2,000 and gated cells at n = 8,000 for each link.
The [EP declaration](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/ep_outcome_types.py#L3-L24)
explains why the historical comments “never measured” no longer apply to the
binary difference curve or continuous fixed projection. The nonnegative continuous
log-ratio study remained a pilot.

## Coverage

Ten fixed-input historical findings checked, five scale and two simulation findings
outstanding in this slice. The X159-F4 binary variant changes the historical
1,500-row outcome. It does not reproduce the separate 3,000-row review data.
For X159-F6, the historical harness used x002 and the finding text named x1.
Both are retained separately. The frozen-rule fit counter observes local sklearn
logistic calls only. Neither these checks nor the registered study readings establish
general coverage of user-supplied nuisance learners.
