# External follow-up audit findings

- Auditor: Codex (GPT-6), C scalar contrasts and exports
- Date: 2026-12-20
- cleverly-tmle commit: `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`
- PyPI version checked: none in this packet. The worker used the pinned checkout, version 0.2.11.
- Machine: [GCP, Debian 12 x86_64](runs/wave-contrast-review.txt), 8 vCPUs, 31 GiB, Python 3.13.18, NumPy 2.5.4, SciPy 1.18.1, pandas 3.1.1, scikit-learn 1.9.1 and matplotlib 3.11.2. One job, one native thread and Agg.
- Time spent: [8.17 seconds](runs/C/contrast-review.time) for the fixed probe plus source and record review. Maximum RSS 343,672 KiB.

## Summary

Two analyst-defined functions of the same arm risks received the same positive validation claim as the ordinary risk difference and ratio. Neither attached study measured those two intervals. A separate export issue hides an experimental simultaneous band beside supported individual intervals. The stored band and summary correctly distinguish the two labels. The earlier forest, default-null and adaptive-trial interpretation issues also reproduced. These five fixed fits test reporting, evidence scope and arithmetic. They do not estimate coverage.

| id | severity | confidence | lens | area | title |
| --- | --- | --- | --- | --- | --- |
| C-112 | S1 | confirmed | validity | SUPPORT | Point contrasts receive measured support for two unmeasured functions of arm risks |
| C-113 | S3 | confirmed | seam | RESULT | The point table exports simultaneous limits without their separate support label |

Both are provisional findings for independent challenge. The [locked brief](briefs/C-contrast-review.md) and [probe](probes/C/contrast_review.py) preceded the [25 records](runs/C/contrast-review.jsonl) in packet #123. Lines 1 and 25 mark the revision and completion. The [status](runs/C/contrast-review.status) was zero and stderr was empty. The worker ran the following command from the audit directory.

```bash
python -u -B -I probes/C/contrast_review.py 3b81765e9029ae4538904b7683f6dccc1543354f
```

## Findings

### C-112: Point contrasts receive measured support for two unmeasured functions of arm risks

- **Severity:** S1
- **Confidence:** confirmed
- **Lens:** validity
- **Area:** SUPPORT
- **Component:** `TMLEResult.contrast()` for two supported binary counterfactual means
- **Location:** `src/cleverly/_support_rows.py:178–180,210–211,356–373` adds `kinds = kinds | {"derived"}`. `src/cleverly/estimators/base.py:1133–1152` calls `smooth_contrast`. `src/cleverly/inference/results.py:795–807,875–899` uses `combine_support((estimates[key].support for key in chosen), kind=support_kind)`. See also `src/cleverly/_support.py:291–324,1902–1915,3503–3511`.

**What is wrong.** The row licenses differences and ratios of arm means because the studies measured those questions. The support check receives the input records and the common kind `derived`. It has no information about the requested function. Both the reciprocal risk difference and the excess fraction relative to the intervention risk return “Row T02.binary covers this configuration.” The only qualification concerns learner convergence. The limits are empty. Both exported estimates read `supported`, and neither summary identifies a gap in the interval evidence.

**Why it is wrong.** [Read the support label](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/reading-output.md#L228-L265) asks whether a simulation checked the interval and includes the question in the setup. It expressly includes values computed from other estimates. [Labels of ratios and other derived estimates](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/reading-output.md#L289-L296) describes the two necessary conditions, supported inputs and a row granting the derived kind. Both conditions hold here. The problem is the scope of that grant. Its [rationale](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_support_rows.py#L178-L180) relies on a difference or ratio being the same estimand as a measured P1 or P2 quantity. The two functions below fall outside that rationale.

The actual support objects cite exactly two studies.

| Study | Declaration and committed evidence | What the evidence covers |
| --- | --- | --- |
| `canonical-cvtmle` | `tests/studies/canonical_cvtmle.py:84–90` imports the list in `tests/studies/canonical_tmle.py:43–50`. See [binary summary](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/tmle3_cvtmle/summary.csv#L2-L11) and `tests/canonical/tmle3_cvtmle/properties.csv:11`. | ATC, ATE, ATT, both arm means, observed mean, OR, PAF, PAR and RR. The separate [calibration cell](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/stacked-point-treatment-cv-tmle.md#L123-L125) targets an ATE. |
| `default-simultaneous-bands` | `tests/studies/default_bands.py:58–59,232`, [default-fit summary](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/default_bands/summary.csv#L2-L8) and `tests/canonical/default_bands/properties.csv:14–15`. The band cell is mapped at `src/cleverly/_support_rows.py:9344–9347`. | ATC, ATE, ATT, both arm means, OR and RR, with a joint band and pointwise control. |

The measured [population attributable fraction](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/targets/builtin.py#L666-L685) divides by the observed mean. Our excess fraction divides by the mean under treatment. The two questions differ even though both report a fraction.

One possible defense is that each function is a re-expression of a measured effect. The [delta-method construction](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/inference.md#L1229-L1255) explains how to compute a new interval. The actual intervals rule out an appeal to simply relabeling measured confidence sets. The ordinary risk difference interval starts below 0.1 and stays positive. Its reciprocal image ends **above 10**, while the new upper limit is **8.81024**. The RR interval ends below 1.82, so its image under `1 - 1/RR` ends below 0.451. The new upper limit is **0.45856**. Both derived frames explicitly report identity-scale limits. No additional validation of either interval appears in the cited evidence. The severity rests on the affirmative label under audit §§3, 6 and 9. No observed undercoverage is claimed.

**Reproduction.** Run the worker command above or the following reduced example on the pin. The same seeded builder is used in C-113.

```python
import numpy as np
import pandas as pd
from scipy.special import expit
from sklearn.linear_model import LogisticRegression
import cleverly as cl

def point(**options):
    seed = 47610
    g = np.random.default_rng(seed)
    w, z = g.standard_normal((2, 1200))
    a = g.binomial(1, expit(.65*w - .4*z))
    y = g.binomial(1, expit(-1 + .75*a + .5*w - .5*z))
    study = cl.CausalStudy(pd.DataFrame(dict(A=a, W=w, Z=z, Y=y)),
        design=cl.PointTreatment(treatment="A", outcome="Y", adjustment=("W", "Z")))
    model = lambda: LogisticRegression(random_state=seed, max_iter=1000)
    return study.estimate(cl.CounterfactualMean(), n_folds=3, simultaneous=True,
        random_state=seed, n_jobs=1, outcome_learner=model(), treatment_learner=model(), **options)

names = ["ey[1]", "ey[0]"]
for r in (point(), point(g_bounds=(.35, .65))):
    for e in (r.contrast(lambda p: p[0]-p[1], names), r.ratio(*names),
              r.contrast(lambda p: 1/(p[0]-p[1]), names,
                         name="number per extra event", scale="level"),
              r.contrast(lambda p: (p[0]-p[1])/p[0], names,
                         name="excess fraction", scale="fraction")):
        print(e.name, e.psi, e.ci, e.support, e.to_frame()["support"].iloc[0])
```

[Ordinary records 2–9](runs/C/contrast-review.jsonl#L2-L9) give risks 0.442760 and 0.287395. [Capped records 11–18](runs/C/contrast-review.jsonl#L11-L18) give 0.439653 and 0.288387. Both pairs are positive and separated. The extra functions are smooth in a neighborhood of both fitted pairs.

| Function | Ordinary point and 95% interval | Observed / expected label on ordinary | Capped point and 95% interval | Capped label |
| --- | --- | --- | --- | --- |
| Difference | 0.155365 [0.097372, 0.211783] | supported / supported for this target | 0.151266 [0.099750, 0.201650] | experimental |
| Native RR | 1.540597 [1.305149, 1.818520] | supported / supported for this target | 1.524526 [1.316169, 1.765867] | experimental |
| Reciprocal difference | 6.436464 [4.062687, 8.810241] | supported / experimental | 6.610855 [4.381219, 8.840491] | experimental |
| Excess fraction | 0.350901 [0.243246, 0.458556] | supported / experimental | 0.344058 [0.247662, 0.440454] | experimental |

The controls isolate target eligibility. The tighter propensity cap withdraws support from all seven derived records, including both extra functions, and supplies the truncation reason. On the ordinary fit the reciprocal summary and fraction summary discuss the t reference. Their forest notes contain respectively no note and a note about the off-axis zero. Neither explains the unmeasured interval. No claim here adjudicates other eligibility dimensions such as fold count or sample size.

**Impact.** A recipient can treat the 4.06–8.81 range for people per extra event as simulation-checked. The two studies cited by the estimate give no such evidence. The calculation can be useful with a clear statement about the limits of its validation.

**Suggested fix.** Grant measured support to identified functions and interval constructions with matching evidence. For other callables, return experimental support while preserving evidence about the input estimates separately.

**Related.** X162-F1 and EFA-042 concern lower-level mediation helpers with missing row IDs. The public point route here has a matched row with an overbroad grant. CDR-008 concerned loss of provenance on repeated longitudinal contrasts. The [initial challenge](reviews/C-postfit-challenge.md) also distinguishes other direct-target and malformed-input cases. No change in theory, learner certification or hard refusal is needed to narrow the claim.

---

### C-113: The point table exports simultaneous limits without their separate support label

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** RESULT
- **Component:** `TMLEResult.to_frame()` with `simultaneous=True`
- **Location:** `src/cleverly/estimators/base.py:1514–1533` builds `rows = [estimate.to_dict() for estimate in self.estimates.values()]` and adds `simultaneous_lower` and `simultaneous_upper`. See `src/cleverly/_support.py:223–243,4765–4800` for band eligibility.

**What is wrong.** A point frame can hold an experimental simultaneous band alongside two `supported` rows. The only support field describes the individual estimates. Nothing in the table or pandas metadata identifies which band has validation evidence.

**Why it is wrong.** The [band guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/inference.md#L244-L272) distinguishes pointwise and simultaneous evidence. The [label inventory](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/reading-output.md#L274-L281) directs readers to `result.simultaneous.support`. Both the object and summary report the experimental status correctly. The defect is confined to the information available to a table recipient. There is no affirmative stored claim that the identity band is supported.

**Reproduction.** Use the preceding seeded `point` definition. Compare [ordinary line 2](runs/C/contrast-review.jsonl#L2), [identity line 10](runs/C/contrast-review.jsonl#L10) and [cap line 11](runs/C/contrast-review.jsonl#L11).

```python
for r in (point(), point(band_scale="identity"), point(g_bounds=(.35, .65))):
    f = r.to_frame()
    bounds = f[["simultaneous_lower", "simultaneous_upper"]].to_numpy()
    actual = np.array([r.simultaneous.bands[k] for k in f.estimand])
    print(set(f.support), r.simultaneous.support, list(f), f.attrs)
    print(np.array_equal(bounds, actual), np.array_equal(bounds, actual[::-1]))
    print(r.summary())
```

| Fit | Both point labels | Band object | Exported band for treatment 1 | Separate band label or reason |
| --- | --- | --- | --- | --- |
| Default logit | supported | supported | [0.394308, 0.492326] | absent |
| Identity band only | supported | experimental | [0.393595, 0.491924] | absent |
| Capped propensity | experimental | experimental | [0.395185, 0.485112] | absent |

Changing only the band scale preserved the individual values, intervals and labels exactly. The frame still had the same 15 columns and empty attributes. Its `interval_scale="range_logit"` describes the point interval. The band object cited the unmeasured identity option, and the summary expressly called the bands experimental. Neither fit emitted or retained a warning. The cap control changed both point and band values. It added the point reason and evidence columns, and emitted and retained the same truncation warning for 44.1% of units (529 of 1,200 in the summary). All three exports matched the stored limits by name exactly. The reversed pairing failed all three comparisons. Expected an independent band label beside the exported limits.

**Impact.** A table shared without its parent object can make a joint comparison look as well validated as each separate risk.

**Suggested fix.** Export band eligibility and the experimental reason alongside simultaneous limits, identifying excluded rows where necessary.

**Related.** EFA-022 has the same handoff risk in a separate dose implementation at `src/cleverly/estimators/dose_response.py:684–705`. X148-F2 concerned family schemas and absent dose point labels. C-111 concerns omitted longitudinal endpoints. EFA-046 concerns support calculation for a separately constructed band.

---

## Prior finding dispositions and numerical checks

The earlier [C-108 through C-111](C-postfit-results.md) retain their original severities. The independent script recorded seven contrasts for each of two point fits and three functions for each of two adaptive fits. All 20 values match the specified functions of the reported inputs. For arm risks x and y with curves dx and dy, the reciprocal comparison uses `(dy-dx)/(x-y)**2`, the excess fraction uses `y*dx/x**2 - dy/x`, and the log ratio uses `dx/x - dy/y`. The largest absolute curve differences are 3.86e−9 or smaller across the numerical-gradient cases, 3.56e−15 or smaller for the analytic quotients, and zero for native RR and each trial function. These are comparisons to the actual inputs, without an independent claim about the nuisance fits or interval calibration.

* **C-108, S3 confirmed.** [Lines 3–7](runs/C/contrast-review.jsonl#L3-L7) show “Difference” on a linear axis for the subtraction and the guide's quotient with and without an analytic gradient. All have tick `contrast(ey[1], ey[0])`. The native RR and explicit `scale="ratio"` both read “Ratio (log scale)”. The guide example returns 1.540597 while the subtraction returns 0.155365. The reciprocal record also shows the generic “Mean outcome” for an analyst-supplied level. A neutral axis would avoid assuming a function's meaning.
* **C-109, S4 confirmed.** [Lines 5–7](runs/C/contrast-review.jsonl#L5-L7) and [14–16](runs/C/contrast-review.jsonl#L14-L16) directly compare `scale="ratio"` against `transform=Transform.log()` with identical analytic gradients. Within each fit, their SEs, intervals and explicit p-values match exactly in the packet. The ordinary p-values are 7.630784092086976e−7 at 1 and 0.7509233851146686 at 1.5. The capped values are 2.993194652392643e−8 and 0.8284048919855901. The ratio defaults to the former in each pair. Both log-transform constructions reject zero and export NaN in the default p-value cell. This resolves the earlier gap in the direct comparison and confines the issue to wording.
* **C-110, S3 confirmed.** [Lines 19–24](runs/C/contrast-review.jsonl#L19-L24) use seed 19, 200 trial members and 2,000 external controls with trial population in both estimation forms. Identity, doubling and named reversal have exactly the expected points and ordered endpoints. Doubling doubles the SE and reversal preserves it. All records have `same_reason=true`, experimental support, F40 and `working_model_projection`. Even with the explicit name “reverse effect” in both table and plot, the frame and forest note say the interval covers the original working-model projection. The caveat is necessary, but the target wording fails for the changed functions.
* **C-111, S3 retained from the [earlier records](runs/C/postfit-scalar.jsonl#L5).** This packet repeats the point-side export controls only. It contains no longitudinal fit or trajectory check.

| Trial form | Identity, point [95% CI] | Twice, point [95% CI] | Reversal, point [95% CI] |
| --- | --- | --- | --- |
| CV | 0.648495 [0.361314, 0.938872] | 1.296991 [0.722627, 1.877745] | −0.648495 [−0.938872, −0.361314] |
| Pooled | 0.657964 [0.373243, 0.945737] | 1.315929 [0.746487, 1.891474] | −0.657964 [−0.945737, −0.373243] |

The worker's warning capture covers point fitting and band inspection. Contrast handling occurred outside that capture. No claim about universal absence of warnings or behavior on other backends, repeated splits or bootstrap fits follows.
