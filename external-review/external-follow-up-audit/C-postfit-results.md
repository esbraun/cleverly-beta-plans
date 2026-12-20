# External follow-up audit findings

- Auditor: Codex (GPT-6), C post-fit seams
- Date: 2026-12-20
- cleverly-tmle commit: `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`
- PyPI version checked: none in this replay. The [worker](runs/wave-postfit.txt) used source version 0.2.11.
- Machine: GCP, Debian 12 x86_64, eight vCPUs, 31 GiB, Python 3.13.18, NumPy 2.5.4, SciPy 1.18.1, pandas 3.1.1, scikit-learn 1.9.1, matplotlib 3.11.2, Agg and one native thread.
- Time spent: [14.19 s scalar](runs/C/postfit-scalar.time) and [6.51 s replay](runs/C/postfit-replay.time), plus source review and adjudication.

## Summary

Seven scalar fits retained the observed result fields across save/load. The named three-arm replay reproduced all six seed-207 refit pairs exactly. The largest numerical flags came from a documented leverage adjustment. Four interpretation issues remain. One additional trajectory comparison stopped inside the probe and is unresolved.

| id | severity | confidence | lens | area | title |
| --- | --- | --- | --- | --- | --- |
| C-108 | S3 | confirmed | seam | PLOT | A forest labels the guide's custom risk ratio as a difference |
| C-109 | S4 | confirmed | seam | DOCS | The technical reference omits the explicit null needed to match log-transform p-values |
| C-110 | S3 | confirmed | seam | RESULT | A doubled trial projection still claims an interval for the original projection |
| C-111 | S3 | confirmed | seam | LONG | The longitudinal table drops simultaneous limits that the point table exports |

These are provisional C IDs. The [brief](briefs/C-postfit.md), [independent preflight](reviews/C-postfit-preflight.md) and [coverage map](C-postfit.md) define scope. The coordinator verified three packets at checkpoint `44dda5d1136`, with both statuses zero and both stderr streams empty. The [scalar records](runs/C/postfit-scalar.jsonl) contain nine lines and the [replay records](runs/C/postfit-replay.jsonl) contain twenty, including revision and end markers. Both end inspection lists are empty. The nested trajectory error below survives that check. I inspected the records and pinned source without rerunning fits.

From the audit directory, with the pinned source installed, the two worker invocations were

```bash
REV=6bb62fc8928806a2ce20b09c33ead45a108a10aa
python -u -B -I probes/C/postfit_scalar.py "$REV"
python -u -B -I probes/C/postfit_replay.py "$REV"
```

The shorter reproductions below import the committed [fixture builders](probes/C/postfit_scalar.py#L55-L128) from that directory in an ordinary Python session.

## Findings

### C-108: A forest labels the guide's custom risk ratio as a difference

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** PLOT
- **Component:** `result.contrast` to `plotting.forest`
- **Location:** `src/cleverly/estimators/base.py:1044–1053,1076–1100`, `src/cleverly/inference/results.py:875–900,932–955`, `src/cleverly/plotting/_forest.py:47–63,127–144,200–223`.

**What is wrong.** The [user guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/inference.md#L295-L323) builds the quotient of two risks both directly and with a log transform. For the second construction, the forest prints “Difference” and the same tick label as an actual subtraction. There is no qualifying note on the ordinary fit.

**Why it is wrong.** The [forest contract](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/plotting/_forest.py#L200-L223) distinguishes differences, ratios and means. The function returns the quotient on the reported scale. The transform determines the inference scale. The table stores `scale="difference"`, `interval_scale="log"` and `transform="log"`. The plot uses the default scale label even though the routine only knows the calculation is a smooth contrast. The transform-domain check suppresses an invalid zero reference but does not correct the label. Explicit ratio scale and a transform together are refused.

**Reproduction.** [Scalar line 2](runs/C/postfit-scalar.jsonl#L2), seed 47610, n = 1,200, three folds. The probe supplies the analytic gradient for the guide's function.

```python
from probes.C.postfit_scalar import point, figure, Transform, np
r = point("means")
names = ["ey[1]", "ey[0]"]
logged = r.contrast(lambda x: x[0]/x[1], names, transform=Transform.log(),
                    gradient=lambda x: np.array([1/x[1], -x[0]/x[1]**2]))
diff = r.contrast(lambda x: x[0]-x[1], names, gradient=lambda x: np.array([1., -1.]))
for e in (logged, diff, r.ratio(*names)):
    print(figure(e))
```

| Calculation | Observed axis | Tick | Printed value |
| --- | --- | --- | --- |
| Custom quotient | Difference, linear | contrast(ey[1], ey[0]) | 1.541 [1.305, 1.819] |
| Actual subtraction | Difference, linear | contrast(ey[1], ey[0]) | 0.155 [0.097, 0.212] |
| Built-in RR | Ratio (log scale), log | rr | 1.541 [1.305, 1.819] |

The capped, greedy and two-visit custom quotients also read “Difference” at 1.525, 1.517 and 1.99 respectively, including after loading the parent. The greedy plot properly withholds its interval.

**Impact.** An exported figure can turn a multiplicative comparison into a purported additive effect. The displayed numbers agree with their calculations. The label is the defect. The caller can avoid it with `ratio`.

**Suggested fix.** Use a neutral contrast label when the meaning of a user function is unknown. Show the built-in ratio route for a ratio plot in the example. A log interval alone cannot establish that the quantity is a ratio.

**Related.** EFA-062 concerns the estimator name on a longitudinal reference fit. EFA-021 concerns dose band warnings. Neither addresses the reported quantity of a scalar contrast.

---

### C-109: The technical reference omits the explicit null needed to match log-transform p-values

- **Severity:** S4
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** DOCS
- **Component:** transformed parameters and default Wald tests
- **Location:** `docs/technical-reference/inference.md:1238–1255`, `src/cleverly/inference/results.py:827–831,865–900`, `src/cleverly/inference/influence.py:2351–2383,2460–2474`.

**What is wrong.** The [technical reference](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/inference.md#L1238-L1255) says `Transform.log()` and `scale="ratio"` give the same p-value “bit for bit”. It omits the explicit common null used for this comparison. The next paragraph gives different defaults.

**Why it is wrong.** A ratio defaults to 1. The transformed difference-scale call defaults to 0, where the log is undefined. The [actual test](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/unit/test_contrast_conveniences.py#L614-L622) explicitly uses `logged.wald_test(null=1.0)`. The user guide correctly explains this restriction.

**Reproduction.** Continue C-108, [scalar line 2](runs/C/postfit-scalar.jsonl#L2).

```python
print(r.ratio(*names).pvalue, logged.wald_test(null=1.).pvalue)
print(logged.to_frame()["p_value"])
print(logged.pvalue)
```

The two finite values are about 7.6307841e−7. The custom table has NaN and the last call raises `ValueError` with explicit-null advice. The worker used the built-in ratio as the numerical comparator. The direct `contrast(..., scale="ratio")` comparison is established here by the source's scale branch and test, without a separate worker call. No last-digit discrepancy is claimed.

**Impact.** A reader expecting interchangeable default p-values can obtain a missing table cell or a failed access. The refusal is correct.

**Suggested fix.** Qualify the p-value equivalence with the explicit common null of 1 in the reference and docstring.

**Related.** C-108 concerns forest meaning. This qualification remains necessary even if plotting changes.

---

### C-110: A doubled trial projection still claims an interval for the original projection

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** RESULT
- **Component:** adaptive TMLE smooth contrasts, support reason and forest notes
- **Location:** `src/cleverly/estimators/atmle_result.py:491–532,826–842`, `src/cleverly/inference/results.py:875–899`, `src/cleverly/_support.py:253–311`, `src/cleverly/_inference_status.py:2057–2062`.

**What is wrong.** A transformed estimate inherits the parent sentence “The interval covers the working-model projection of the trial effect.” It also retains the claim about covering the trial effect itself under the approximation condition. Both appear on the doubled contrast in `to_frame().support_reason` and `plotting.notes`.

**Why it is wrong.** The [method](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/atmle_result.py#L491-L532) returns a function of the input with delta-method inference. For a projection θ and h(θ) = 2θ, the interval targets 2θ. It still depends on the selected working model. Copying the original unconditional target description changes the meaning of that interval. The experimental label and `working_model_projection` status themselves are appropriate.

**Reproduction.** [Scalar lines 7–8](runs/C/postfit-scalar.jsonl#L7-L8), seed 19, 200 trial members and 2,000 external controls, trial population for both forms.

```python
from probes.C.postfit_scalar import trial, figure, np
for form in ("cv", "pooled"):
    r = trial(form)
    e = r.contrast(lambda x: 2*x[0], ["ate"], gradient=lambda x: np.array([2.]))
    print(r["ate"].ci, e.ci, e.to_frame()["support_reason"], figure(e)["notes"])
```

| Form | Parent and interval | Doubled and interval |
| --- | --- | --- |
| CV | 0.648495 [0.361314, 0.938872] | 1.296991 [0.722627, 1.877745] |
| Pooled | 0.657964 [0.373243, 0.945737] | 1.315929 [0.746487, 1.891474] |

The identity control preserves the point, curve and variance. Doubling gives twice the point and curve, four times the variance and twice the endpoints. The explanation remains literal for the identity only. This is an algebraic target comparison. It provides no empirical coverage estimate.

**Impact.** A reader given the derived result alone can attribute a rescaled or otherwise transformed interval to the original trial effect. The default tick `contrast(ate)` does not identify the multiplier.

**Suggested fix.** Refer to the specified function of the projection in the derived reason, including the corresponding conditional interpretation for the same function of the trial effect. Retain the experimental status and approximation caution.

**Related.** EFA-008 concerns assessment of the model inventory. EFA-015 and EFA-018 concern selective enrollment evidence. This result concerns neither model checks nor the study law.

---

### C-111: The longitudinal table drops simultaneous limits that the point table exports

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** LONG
- **Component:** `LongitudinalResult.to_frame()`
- **Location:** `src/cleverly/longitudinal/estimator.py:4041–4080` and `src/cleverly/estimators/base.py:1497–1533`.

**What is wrong.** A three-plan result includes the simultaneous intervals in its summary and band object. The exported frame contains only the pointwise intervals. The corresponding point-treatment export includes both sets.

**Why it is wrong.** The [longitudinal docstring](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/longitudinal/estimator.py#L4041-L4080) describes the columns as those a point-treatment fit reports under the same names. It builds rows from individual estimates. The [point implementation](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/base.py#L1525-L1533) also joins the result's simultaneous bounds by estimand. The [guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/inference.md#L244-L272) distinguishes the pointwise and joint readings. Even if the docstring refers only to common column names, this is a sibling export inconsistency.

**Reproduction.** [Scalar lines 2, 3 and 5](runs/C/postfit-scalar.jsonl#L2-L5), seed 47610, `simultaneous=True` on each fit.

```python
from probes.C.postfit_scalar import point, panel
for r in (point("means"), point("truncated"), panel()):
    print(r.simultaneous.bands, r.to_frame().columns, r.summary())
```

For “always”, `ci_lower` and `ci_upper` are 0.572349 and 0.706380. The experimental simultaneous interval is [0.556340, 0.719702]. Neither `simultaneous_lower` nor `simultaneous_upper` appears on any panel row. Both columns match the band exactly for each point fit, including the experimental one. The difference holds before and after save/load. These data come from the completed scalar snapshot, independent of the trajectory error.

**Impact.** A downstream table reader comparing several plans has no joint limits in the export and may use narrower individual intervals. The individual limits are correctly computed and labelled. The joint limits remain available from `result.simultaneous`.

**Suggested fix.** Carry the band limits by parameter key and distinguish band support from individual support. Document the columns and expected treatment of any excluded row.

**Related.** EFA-022 covers an exported dose band carrying only pointwise support. Here the longitudinal endpoints themselves are absent. EFA-046 concerns the support label of a separately constructed repeated band.

---

## Scalar evidence and controls

[Lines 2–8](runs/C/postfit-scalar.jsonl#L2-L8) use [snapshot and persistence comparisons](probes/C/postfit_scalar.py#L264-L324). All seven preserve exact frame equality, result and method types, parameter keys and influence vectors. No snapshot section changed and no second section was needed. This covers fitted method name, n, key representations, parent and row tables, status, support text, retained warning records, summaries, captured plots, band metadata and limits, full covariance, selected calculations and the requested family checks. Every altered table failed equality. The first curve shifted by 0.125 gave maximum errors from 0.125 to 0.1250000000000001.

| Line and fit | Order used in joint calculations | Point values in that order | RR and OR | Interpretation |
| --- | --- | --- | --- | --- |
| 2 TMLE, n = 1,200 | arm 1, arm 0 | 0.442760, 0.287395 | 1.540597, 1.970133 | Supported. Logit band critical value 2.247906. |
| 3 Same fit capped at (.35, .65) | arm 1, arm 0 | 0.439653, 0.288387 | 1.524526, 1.936074 | Experimental. Logit band critical value 2.258500. |
| 4 Greedy collaborative TMLE, same data | arm 1, arm 0 | 0.436776, 0.287836 | 1.517445, 1.918719 | Supported points, experimental derivatives, inference withheld throughout. |
| 5 Two-visit TMLE, 900 people | always, never | 0.642138, 0.323485 | 1.985064, 3.752633 | Guided mean 0.423112, all three keyed to horizon 2. Experimental logit band critical value 2.395250. |
| 6 Mediation, n = 2,000 | blocks (1,1), (0,0) | 0.597088, 0.367170 | 1.626193, 2.554169 | Six supported parent rows and supported reciprocal risk ratios. Custom difference and OR experimental. |
| 7–8 Adaptive TMLE, n = 2,200 | ate, arm 1 vs 0 | CV 0.648495, pooled 0.657964 | Both ratio requests refused | Experimental trial projection under both forms. |

- **Warnings.** Only line 3 emitted a warning. `PositivityWarning` reported 44.1% outside the bounds for at least one arm and suggested inspecting support and the truncation curve. Retained category and full message matched, count one. Fit, load and both snapshots had cumulative counts 1, 1, 1, 1. Other cases had four zeros each. The summary warned about truncation and the forest notes described the narrower bounds. Greedy's summary warning is explanatory text, without a Python warning.
- **Bands and plots.** The three bands have alpha .05 and retain all keys, labels and endpoints. The summaries separate simultaneous from individual limits. The ordinary arm-1 forest shows [0.400, 0.486] and its simultaneous interval is [0.394308, 0.492326]. Capped arm 1 shows [0.401, 0.479] vs [0.395185, 0.485112]. Panel results follow C-111. Other cases have no band. Original and restored ticks both appear with the requested prefixes on the paired ordinary forest. Parent axes are linear, with arm or plan names, mediation differences separated from levels, and trial score differences. The recorded annotations use individual limits and appropriate experimental notes subject to C-108 and C-110. No separate figure text changed. The probes inspect text and notes, without testing marker shape, pixels, null-line location or CI geometry. Inverse, OR and trial identity plots were not requested.
- **Withheld inference.** Both greedy rows and all five derivatives retain `working_mechanism_plugin`. The summary identifies diagnostic spread. The frames use `plugin_std_err` and `plugin_interval_*`, with no inferential columns. Arm 1's plugin SE is 0.020239 vs 0.021871 for ordinary TMLE. The covariance remains available. SE, CI, p-value and every attempted explicit test raise `CapabilityError` with the collaborative-selection explanation. All captured greedy forests print “(no interval)” and give the reason in notes.
- **Mediation.** Seed 0, binary treatment and intermediate confounder, continuous mediator, binary outcome. The middle block is 0.525790. IDE 0.158621 and IIE 0.071298 add to ITE 0.229919. Subtracting the outer levels matches ITE, SE 0.023091 and [0.184660, 0.275177]. Its generic support reason withholds validation for an arbitrary derived function. This is the public result method, distinct from EFA-042's lower-level path. Each of three support rows has all minima above the 0.014709 bound, smallest 0.036014, Kish sizes 635.72–947.41. The IDE learner report ran calibration (18 tests) and history (four mechanisms, adjusted p-values 1), no flags or refits, with plug-in and power cautions. No adequacy conclusion follows. E-value and refutation raised `CapabilityError` explaining the identification and point-treatment restrictions and citing X82.
- **Adaptive TMLE.** Both support reports show trial population, controls only, zero treated external rows, external-source minimum 0.050999 and zero below 0.01. CV uses `fold_evaluated` variance 0.02108555 and pooled uses `second_moment` 0.02072502. Intervals use skew-t. C-110 checks propagation of the stored scalar variance. Ratio raised `CapabilityError` citing F40 and the difference-scale restriction. E-value and refutation refused a selected projection and changing working models respectively. No independently derived trial variance or projection coverage is claimed.

### Covariance and test adjudication

[All 28 functions](probes/C/postfit_scalar.py#L163-L225) had absolute point error at most 4.45e−16 and curve error at most 7.11e−15. Selected covariance reverse-order and asymmetry errors were zero. Plugin diagonal errors were at most 4.34e−19. Each two-input covariance used the centered rule. Reversal changed the sign of each nonzero difference. Omitting the positive off-diagonal changed every two-input quadratic form. Neither control is informative for a scalar trial estimate.

Ten raw variance comparisons exceeded 1e−9. The [leverage rule](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/inference.md#L359-L365) scales covariance rows and columns by the square roots of their own factors. A derived curve uses the largest factor once (`src/cleverly/inference/results.py:673–692,896–899`, `src/cleverly/inference/influence.py:3003–3055`). For recorded matrix C, factors m and inference-scale gradient g, set dᵢ = gᵢ / √mᵢ. The expected variance is max(m) dᵀ C d. Applying this identity to the recorded entries leaves absolute discrepancies at most 1.05e−17.

| Case | Factors for arm 1, arm 0 | Raw excess, difference | Raw excess, RR, inverse and custom log each | Raw excess, OR |
| --- | --- | --- | --- | --- |
| Means | 1.01227198, 1.01041602 | 7.12321e−7 | 8.81850e−6 | 1.71685e−5 |
| Capped | 1.00433806, 1.00399961 | 1.01731e−7 | 1.25998e−6 | 2.45078e−6 |

The remaining raw discrepancies are at most 2.09e−17. Each reciprocal follows the reversed inputs and sign of the log gradient. Each inferred RR and inverse agrees at null 1, and testing 1.5 changes every available result. For ordinary, capped and panel RR, the custom log and native route agree to rounding on point, SE, interval and explicit tests. The ordinary native and transformed SEs are 0.08398803786423521 and 0.08398803786423523. The capped upper endpoints differ by about 2.22e−16. The three inferred custom log default p-values are undefined as in C-109. OR had its default test only. Mediation supplied no custom log route in this comparison. The first four difference constructions report MOVER, with inference withheld for greedy. Mediation uses identity and the adaptive fits skew-t.

## Named multi-arm replay

[Replay lines 2–6](runs/C/postfit-replay.jsonl#L2-L6) establish the prerequisites. Seed 47611, n = 1,200, reference 1 and partition seed 814 gave 400 held out per fold. The propensity range [0.051273, 0.746074] lies strictly inside (.001, .999). The only fluctuation group was `mean`. Both structured arm keys had experimental support and `influence_curve` status. Arm 0 vs 1 gave −0.18211645 (plugin SE 0.03107193). Arm 2 vs 1 gave 0.14293040 (0.03445725). The ordinary logistic fit matched both instrumented pairs and all 12 captured fields exactly.

Cold and warm load (lines 3 and 9) preserved keys, both estimated pairs, table equality, summary and the [12 arrays](probes/C/postfit_replay.py#L106-L126). These cover propensities, observed initial predictions, three initial arm predictions, fold assignment, observed targeted predictions, three targeted arm predictions and two influence curves. The final warm-object check on line 19 still showed identical field keys and no changed arrays. Both loaded reports list four of six replay actions available, including refitting. Scoring new data and evaluating another quantity from stored weights were unavailable. Refutation, elements and omitted-confounding capabilities all deferred pending an explicit estimand and listed both aliases. Refutation requires nuisance refits. Bare `ate` raised a named `CapabilityError` before any traced fit.

### Sensitivity

Lines 7, 10, 12, 14 and 17 returned the requested arm and doubly robust estimator with no traced fits. At each query, the representer matched I(A=j)/gⱼ − I(A=1)/g₁ exactly. Switching arms moved it by up to 9.620238. The targeted residual second moment exactly matched σ² = 0.2146301656. Initial Q gave 0.2148810139. Both ν² values agreed with the means of 2(1/gⱼ + 1/g₁) − H². Each zero-strength bound collapsed to its named point. At strength .04 on both axes, endpoints matched that point plus and minus the computed halfwidth, with the same inference status.

| Arm vs 1 | ν² | Max bias scale | Halfwidth | Bounds at .04 |
| --- | --- | --- | --- | --- |
| 2, live, cold, warm and cleared | 6.34843311 | 1.16728970 | 0.04765440 | [0.09527599, 0.19058480] |
| 0, changed arm | 6.53159434 | 1.18400894 | 0.04833696 | [−0.23045341, −0.13377949] |

### Refutation and refit controls

The [direct comparator](runs/C/postfit-replay.jsonl#L5) independently appended three noise columns one at a time. Each ordered (point, plugin SE) pair at seed 207 matched its own refutation exactly, including the changed alias. The largest wrong-arm separation was 0.32591149. Rounded values follow.

| Alias | Draw 1 | Draw 2 | Draw 3 |
| --- | --- | --- | --- |
| 2 vs 1 | (0.14069511, 0.03458717) | (0.13912232, 0.03463634) | (0.14171180, 0.03459888) |
| 0 vs 1 | (−0.18370661, 0.03118769) | (−0.18448791, 0.03125855) | (−0.18419969, 0.03123066) |

Changing only Q, only g or the partition on the first augmented frame moved the two points (arm 0, arm 2) by (0.001274, 0.003600), (0.013885, 0.011382) and (0.000284, 0.005216), respectively. All corresponding SEs also moved, by at least 0.000172 in absolute value. The controls separate well beyond the 1e−7 review flag.

| Replay lines | Named request | Successful traced fits | Observation |
| --- | --- | --- | --- |
| 8, 11 | Live and cold, 2 vs 1, 207 | 18 each | Three matching fresh refits each |
| 13 | Warm, 2 vs 1, 207 | 0 | Same report values from cache |
| 15 | Warm, 0 vs 1, 207 | 18 | Both report and test switched aliases |
| 16 | Warm, 2 vs 1, 208 | 18 | New points 0.144628, 0.143021, 0.138745 and changed SEs |
| 18 | Cleared, 2 vs 1, 207 | 18 | Original three pairs recovered |

The six anchor fits used treatment C = 1.7 with two predictors and three classes, outcome C = .28 with four predictors and two classes, 800 training rows each. Fresh refits retained these settings and used three and five predictors respectively. No warning was emitted at any step and all refit warning lists were empty. Named calls agreed on request, report and test aliases, original estimate, seed, `random_common_cause`, inference and L0 status. All reported `passed=None` and expressly described the result without a verdict. The 208 deltas compare against 207 and establish change only. There is no independent 208 comparator. These traces establish invocation and configuration, without identifying fitted learner objects or demonstrating power.

## Interrupted panel comparison and remaining gaps

[Scalar line 5](runs/C/postfit-scalar.jsonl#L5) contains `trajectories.error = TypeError`, with `cleverly=false` and an unsupported `isnan` input type. The [probe](probes/C/postfit_scalar.py#L228-L254) passes `equal_nan=True` to NumPy for every array. IDs are first and the [panel path](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/longitudinal/panel.py#L294-L313) reads object labels, a likely trigger. The packet does not record the failing field or dtype. The exception replaced the entire return dictionary. **No result survives for panel equality, array count, key equality, changed fields, guided error or opposite-rule control.** The scalar snapshot, parameter keys and separate influence comparison completed. There is no evidence here of corrupted trajectories.

A narrow diagnostic needs only the original seed-47610 panel and its own saved copy. Record per-field dtype, shape, key, comparison result and exceptions independently. Compare complete object labels exactly, reserving NaN-aware equality for appropriate numeric types. Verify ordered long-frame equality and the expected 900 IDs at visits 10 and 20, folds, all three named assignments, each bounded and unbounded cumulative product, every visit/arm propensity and each step's initial, targeted, clever, pseudo-outcome and training fields. Require always = 1, never = 0 and guided = I(x > .1) by unit and visit, with the opposite guided rule differing in all 1,800 positions. An altered label and an altered numeric cell should both be detected. This would test the evaluated assignments. Re-executing a loaded closure on new histories is separate.

### Panel adjudication

The [isolated diagnostic](briefs/C-postfit-panel.md) at `3b81765e9029ae4538904b7683f6dccc1543354f` preserved the failed record and compared fields separately. All [58 records](runs/C/postfit-panel.jsonl) arrived at 88374d98ba1. Only the object-typed vector of 900 IDs raised the earlier NumPy error. Direct comparison preserved those labels exactly. All six controls and all 47 array comparisons passed, including shapes, types, IDs, folds and 15 fields per plan. Those fields comprise three assignment and weight arrays, two propensities and five step fields per visit. The live and restored 1,800-row frames agreed in order and content. Each plan matched the intended decisions on both versions with every opposite assignment detected. No warnings. This resolves the earlier probe failure for stored trajectories on this input. It says nothing about applying a saved function to a new population.

The [coverage map](C-postfit.md#earlier-evidence-by-journey) remains open for B1 weighted missing-outcome denominators on a changed query, B2 EP curve covariance, new-row predictions and new-set rule actions, B4 loaded SDR and MSM contrasts and sequential refit routing, B5 noncolliding cause and survival contrasts, and B6 shifted density and dose labels after load. No standalone derived-artifact persistence, cross-version migration, repeated-median or bootstrap inference, independent calibration, scale envelope or general readiness claim follows from these fixed cases.
