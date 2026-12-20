# E first-stage results for width and unequal sites

**Two S1 validity candidates for ordinary point TMLE.** At n=500 with 250 adjustment variables, a nominal 95% ATE interval covered **74.38%** of the time. In a randomized study across 26 unequal sites where the treatment helped only at some sites, coverage was **90.04%**. In each of these two cells, all 5,000 intervals were issued, supported and free of recorded Python fit warnings. On separate fixed width examples both printed summaries warned of narrow intervals. The exported tables retained support without that warning. Neither result depends on a subgroup, a convergence warning or a near-line test. The [independent reviewer](reviews/E-plus-challenge.md) challenged both interpretations. A separate no-fit recount reproduced all 251 first-stage records. Only w25 requires a separately reviewed confirmation.

[Declaration](E-stress-plus.md) · [excluded pilot](E-stress-plus-pilot-results.md) · [main brief](briefs/E-stress-plus-main.md) · [verified reader output](runs/E-plus-main/read.jsonl) · [reader](probes/E/plus_read.py). This assessment uses the deposited summaries alone. All library paths refer to `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

## Decisions and denominators

There were 5,000 stage-one attempts per cell. Every attempt gave a finite point and a valid public interval. The reader recorded no invalid, withheld, point-only or failed attempt. Each row below uses the issued intervals labelled supported on the declared support row. Coverage is the fraction containing the independent population truth, inclusive of endpoints. Parentheses give Monte Carlo standard errors. Limits are two-sided exact 99% binomial intervals. Bias is the mean estimate minus truth. The last column gives the prespecified one-sided lower-tail p-value against .95 coverage.

| Cell | Hits / supported | Coverage (MCSE) | Exact 99% | Bias (MCSE) | Coverage decision and p |
| --- | ---: | ---: | --- | ---: | --- |
| w25 | 4,704 / 5,000 | .94080 (.00334) | [.93167, .94907] | −.001284 (.001282) | Confirm, .00196984 |
| w125 | 4,357 / 5,000 | .87140 (.00473) | [.85875, .88334] | −.001282 (.001434) | Alarm, 1.06×10⁻¹⁰² |
| w250 | 3,719 / 5,000 | .74380 (.00617) | [.72757, .75956] | −.001954 (.001586) | Alarm, below numerical resolution |
| strong | 4,604 / 5,000 | .92080 (.00382) | [.91046, .93033] | −.012201 (.001243) | Alarm, 1.11×10⁻¹⁸ |
| larger | 4,341 / 5,000 | .86820 (.00478) | [.85543, .88027] | −.001489 (.000996) | Alarm, 5.66×10⁻¹¹⁰ |
| sites13 | 4,602 / 4,998 | .92077 (.00382) | [.91042, .93030] | +.001098 (.000966) | Alarm retained with hold, 1.04×10⁻¹⁸ |
| flat | 4,922 / 4,998 | .98479 (.00173) | [.97975, .98889] | +.000551 (.000413) | Inconclusive with hold, 1.0 rounded |
| sites26 | 4,502 / 5,000 | .90040 (.00424) | [.88901, .91102] | −.001217 (.000668) | Alarm, 2.24×10⁻⁴⁶ |

The main denominator floor was 4,000 per cell. For h hits per m, MCSE is √[(h/m)(1−h/m)/m]. For bias it is the sample SD of errors divided by √m. Only **strong** exceeded 3.5 MCSE in absolute mean error. Bias is inconclusive for sites13 and flat because of their convergence holds. No other cell alarmed on bias. The decisions are per comparison, with shared samples in specified pairs. They provide no simultaneous error guarantee.

**w25 is unresolved.** Its p-value exceeds .001 but lies inside the prespecified [.0001, .01] confirmation region. The 99% interval and the one-sided decision use different cutoffs. Preserve the first look. Only w25 is eligible for one fresh 20,000-attempt stage 2 in block 0, with at least 16,000 issued supported intervals and p<.001 required on that stage. No pooling, third look, additional bias decision or launch under this report. The other seven cells do not trigger a repeat.

### Support, warning and selection checks

- In all five width cells and sites26 the full, issued and supported denominators coincide. Support among issued was 1.000 per cell (MCSE 0, exact 99% [.99894, 1]). No Python warnings were recorded in these cells. The primary capping records show zero supported fits with a propensity change above 1e−12 in **all eight cells**.
- For sites13 and flat the same 4,998 pairs were jointly supported and the other two pairs were jointly experimental, with status `few_cluster_plugin`. Support among issued was .99960 (.00028) in each, exact 99% [.99815, .99998]. Both experimental intervals in each cell covered. Two observations cannot establish calibration. Pooled hits were 4,604/5,000 (.92080, MCSE .00382) and 4,924/5,000 (.98480, .00173), respectively. Supported hits divided by all attempts were .92040 (.00383) and .98440 (.00175). The corresponding all-point biases were +.001128 (.000966) and +.000541 (.000412).
- Each 13-site cell recorded one `ConvergenceWarning`, on a supported interval that covered. Both stay in the denominators. Supported coverage after excluding Python fit warnings was 4,601/4,997 (.92075, .00382) and 4,921/4,997 (.98479, .00173), descriptive only. The [independent recount](runs/E-plus-main/recount.jsonl) places both warnings at index 4367 and both experimental exclusions at indices 2135 and 3443, with effective counts 8.08174 and 7.45269. The warnings do not identify the learner. The warning cannot explain the misses. The hold still precludes reassurance in each affected cell. Keep the sites13 coverage alarm and both holds. The high flat coverage has no positive calibration verdict under this one-sided rule.
- The two labels convey qualifications even in the absence of warning events. At the pin, `src/cleverly/_support.py:3496–3511` says “Row {row.id} covers this configuration.” It appends the nuisance rate condition. [Read the support label](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/reading-output.md#read-the-support-label) describes evidence on a similar setup and warns that a user's predictions may be poor. The [pilot](runs/E-plus-pilot/pilot.jsonl) shows the actual rate caveat and the additional T11 limits. This study did not evaluate what `result.assess()` would flag.
- Python fit warnings and printed summary notes are distinct. For the width fits, `estimators/_point_summary.py:770–783` checks the estimated treatment learner as well as the outcome learner. The summary's `is_parametric` list omits DummyClassifier (`_summary/_learners.py:63–83`, `_summary/vocabulary.py`). This can trigger the `in_sample_flexible` warning that reusing rows can make intervals too narrow. The first-stage records did not capture rendered summaries. On [independent fixed examples](runs/E-plus-display/display.jsonl#L2-L6), the short and full summaries for all five width settings warn that fitting and evaluation on the same rows can make intervals too narrow. The exported estimates tables retain the supported label without that sentence. On [the three site examples](runs/E-plus-display/display.jsonl#L7-L9), the summaries explain widening with the t reference, with no analogous warning about missing rare site types. The example fits and displays emitted zero Python warnings. These are eight renderings on a [separate, fixed index](briefs/E-plus-display.md). They do not estimate message frequencies on the 40,000 study fits. The width finding concerns calibration under the supported label and makes no claim of silent output.

## E-002 · Width can make supported continuous ATE intervals much too narrow

**Proposed S1 · validity · POINT · T01.continuous.** The empirical finding is supported by four direct coverage alarms, with independent verification of the decision counts. Its scope is the in-sample unbounded Gaussian ATE with the declining feature scales, sparse linear signal and regularization specified here. A user adjusting for many baseline variables in a randomized analysis can get far more confidence than the repeated-sample behavior warrants, even with an ordinary Gaussian error and comfortable treatment balance.

**Location and promise.** In `src/cleverly/_support_rows.py:72,342–345`, `point_row("T01", ["canonical-tmle"], ...)` covers continuous outcomes. The learner reader recognizes Ridge and DummyClassifier in `_support.py:1317–1363`. Its discussion at lines 1396–1415 invokes fixed dimension. The in-sample check at lines 1696–1711 tests `all(donsker(learner) for learner in gated)`. No p/n cap on this path prevented support. The [canonical evidence](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/canonical-point-treatment-tmle.md#what-was-compared) uses GLMs and a bounded, effect-modified continuous outcome. The [quickstart](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/getting-started/quickstart.md#on-your-own-data) directs users of outcomes without known bounds to in-sample fits with simple learners. It also advises caution when assessment flags a problem. These witnesses concern finite-sample reliability of the supported interval under that in-sample regime.

**Truth and mechanism.** Independently draw standard normals Zⱼ and U and randomize A with probability .5. Set Wⱼ=25Zⱼ/(24+j) for j starting at 1 and Y(a)=W₁+.25a+U. Every individual contrast is .25. Ridge uses all p fields and A with an intercept, penalty c(n/500)^.75. The treatment fit estimates the true constant propensity by the empirical arm proportion. The [declared consistency argument](E-stress-plus.md#width-with-a-learnable-model) covers fixed p and a growing design with this particular summable variance spectrum. It establishes nuisance prediction consistency under the specified law. It does not establish a uniform in-sample empirical-process approximation as dimension grows, or good finite-sample predictions. The pilot estimator retained no fitted models for independent-test predictions. Both RMSE columns below use training rows.

| Cell | n × p, c | Initial residual RMSE | Initial RMSE against true Q | Empirical SD of estimate | RMS reported SE / SD | Mean interval width |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| w25 | 500 × 25, 1 | .9733 | .2289 | .09062 | .9670 | .3456 |
| w125 | 500 × 125, 1 | .8644 | .4861 | .10143 | .7674 | .3069 |
| w250 | 500 × 250, 1 | .7163 | .6274 | .11217 | .5752 | .2543 |
| strong | 500 × 250, 50 | .8908 | .2941 | .08791 | .9116 | .3160 |
| larger | 1,000 × 250, 1 | .8661 | .4610 | .07042 | .7804 | .2161 |

For the first three paired fits, widening the adjustment set reduces the residuals on rows used to train Q while increasing its error relative to the true conditional mean. Across repeated samples the ATE varies more, yet the intervals narrow. This is consistent with fitting noise and reusing those residuals in the influence curve. The score and curve checks produced no hold. The empirical propensity is constant within each sample, so the arm leverage calculation sees the arm sample sizes. Mean minimum count, variance multiplier and effective df were the same for all four n=500 cells at 241.19, 1.00830 and 240.19. The multiplier uses `1.0 + (2.0 + self.allowance) / max(self.factor_count, ...)` in `inference/influence.py:1466–1475,3082–3098`. The continuous interval path at lines 2085–2096 calls `skew_widened_ci`. Neither the arm adjustment nor the final interval compensated for the loss on these inputs.

Increasing shrinkage improved coverage but left an alarm and introduced a detectable negative mean error. This observation supplies no general penalty recommendation. At p/n=.25 the independent larger sample also alarmed. One cannot isolate a sample-size effect from that cell alone. This study does not test isotropic proportional-dimensional OLS, all ridge penalties, cross-fitting, or default learner behavior.

**Impact and suggested action.** Explain the finite-sample risk from fitting a wide outcome regression in sample, and narrow the support claim to validated widths and fitting regimes until held-out or other calibrated evidence supports more. Avoid deriving a universal cutoff from this grid.

**Related.** [EFA-001](../external-follow-up-audit-findings.md#efa-001-supported-point-ate-intervals-can-reverse-the-sign-of-a-rare-cost-effect) touches the same row with a rare outcome tail. Here the disturbance is Gaussian with constant variance. [E cell 5](E.md#monte-carlo-results) used a different outcome and propensity fit and its .706 coverage was entirely experimental. [X151-F5](../library-audit-2026-12-06/findings/X151-F5.md) concerned sparse arm weights. The paired width change holds those weights fixed.

## E-003 · Supported ATE intervals can miss a benefit concentrated in a few sites

**Proposed S1 · validity · POINT · T11.in_sample.** The primary witness is sites26, with all 5,000 intervals supported, no recorded Python fit warnings and no holds. The sites13 alarm is corroborating evidence with a learner convergence hold. The risk concerns a patient-average effect generalized to a population of sites. A study can recruit many patients yet observe few sites where treatment works.

**Location and promise.** In `src/cleverly/_support_rows.py:483–503,3344–3346,3388–3390`, T11 uses `dependence="t"`, raw count ≥10 and rounded imbalance ≤3.34. The ATE-specific effective floor is nine rounded clusters in `_inference_status.py:289–297,707–749`. The design count and curve-sensitive df are separate in `inference/cluster.py:1221–1259`. The [inference reference](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/inference.md#L793-L816) relates reliability at a given cluster count to imbalance. The T11 limit says “The in-sample cells draw clusters of 2 to 18 rows.” All our sites exceed that size range. Both the pilot limits and [licensing study](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/clustered-few-cluster-tmle.md) disclose that the study predates the corrections and a rerun is pending. [F28](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/roadmap.md#f28-finite-sample-limits-of-clustered-intervals) describes finite-cluster limits. The finding concerns measured undercoverage beyond the shipped floors with the current corrections in place.

**Truth and mechanism.** Use one or two independent blocks with sizes (140, 70, 5×30, 6×31). Site type Bⱼ is Bernoulli(.10) independent of size. Patients have independent W standard normal, A Bernoulli(.5) and V uniform on [0,1]. Set Y(a)=1[V<.10+.60aBⱼ]. Marginal risks are .10 and .16, giving population ATE **.06**. Both logistic nuisance regressions have the correct marginal form given their inputs, with W slope zero. Their convergence argument requires more independent sites. This analysis resamples site effects at fixed sizes. Estimating the effect conditional on the particular sampled sites would target a different quantity.

All three designs have an imbalance ratio of 3.333… . Among supported returns sites13 and flat had mean effective K=8.575, inflation 1.0275, row count for arm support 261.82 and variance multiplier 1.548. Mean reference df were 4.40 and 6.57 respectively. In sites26 those measurements were K=17.149, inflation 1.0116, arm count 530.81, multiplier 1.271 and df 8.38. RMS reported SE divided by empirical SD was 1.239 for sites13, 1.256 for flat and 1.130 for sites26. Aggregate SE inflation coexists with substantial misses.

| Supported subgroup | Hits / issued | Coverage (MCSE) | Mean error against .06 (MCSE) | Mean width |
| --- | ---: | ---: | ---: | ---: |
| sites13, no responsive site | 859 / 1,252 | .68610 (.01312) | −.05986 (.00072) | .1523 |
| sites13, any responsive site | 3,743 / 3,746 | .99920 (.00046) | +.02147 (.00108) | .6972 |
| sites26, no responsive site | 61 / 350 | .17429 (.02028) | −.06084 (.00092) | .0871 |
| sites26, any responsive site | 4,441 / 4,650 | .95505 (.00304) | +.00327 (.00067) | .2501 |
| sites26, exactly one responsive site | 751 / 932 | .80579 (.01296) | −.03704 (.00080) | .1535 |
| flat, matched sites13 draw had none | 1,233 / 1,252 | .98482 (.00346) | +.00012 (.00081) | .1701 |
| flat, matched sites13 draw had any | 3,689 / 3,746 | .98478 (.00200) | +.00070 (.00048) | .1701 |

These are descriptive, overlapping subgroups. Flat assigns every patient the same .06 risk difference. Its markers describe the matching sites13 sample only. The probability of no responsive site before conditioning on support is .9 raised to the number of sites. When that event occurs, the data have no treatment effect at the sampled sites, although the population effect remains .06. In the 26-site study the 350 such samples had particularly narrow intervals and large negative errors against the population target. Even one response site often proved insufficient. All sites26 misses occurred when neither of the two largest sites responded, with 3,615/4,113 covered in that stratum (.87892, .00509). In sites13 the largest site was inactive on every miss. This pattern can produce undercoverage despite ample mean width and small overall bias. The available summaries do not identify a faulty variance formula, show what happens under equal sizes, or imply that increasing the site count generally harms coverage.

**Impact and suggested action.** Warn that a claim across sites depends on representing the distribution of site effects. Qualify support where the number, sizes and heterogeneity of sites go beyond the validated designs. Extend calibration tests to the probability of observing few responsive sites. The latent marker is unavailable to a real analyst, so a retrospective flag based on its realized count would not solve the problem.

**Related.** [X182-F13](../library-audit-2026-12-06/findings/X182-F13.md) and X182-F14 concern the scope of cluster-size and count checks. Here the imbalance and raw-count gates are present and satisfied. [X151](R-primary-results.md) tested giant shares and sparse or steep treatment weights. This law uses individually randomized treatment, moderate size shares and heterogeneous response. It does not show that the older guard regressed.

## Matched differences and deliberate controls

For each pair, subtract the second cell from the first on jointly supported issued returns. The paired MCSE is the sample SD of differences divided by the square root of the number of pairs. Numbers in the coverage column are changes in proportions. The near-line w25 decision remains open independently of these descriptive differences.

| Pair | Joint m | Coverage difference (MCSE) | Mean error difference (MCSE) |
| --- | ---: | ---: | ---: |
| w125 − w25 | 5,000 | −.06940 (.00404) | +.000002 (.000624) |
| w250 − w25 | 5,000 | −.19700 (.00591) | −.000670 (.000948) |
| w250 − w125 | 5,000 | −.12760 (.00538) | −.000672 (.000722) |
| strong − w250 | 5,000 | +.17700 (.00572) | −.010247 (.000800) |
| sites13 − flat | 4,998 | −.06403 (.00414) | +.000548 (.000914) |

Every quarter-width mutation met p<.0001 and lost at least .05 coverage. In the primary table's order, shortened hits were 1,886, 1,495, 1,086, 1,776, 1,510, 3,047, 2,630 and 2,251 on the unchanged denominators. No control saturated. Both signed bias controls passed for every cell. They centered the original errors and added ±.05 for width or ±.03 for sites with unchanged MCSE. These checks establish sensitivity of the decision calculations. They cannot cancel a hold, establish an estimator mechanism or replace independent review.

## Reproduction and integrity

The minimal witness specification below reads the exact design and fit functions from [plus_pilot.py](probes/E/plus_pilot.py). The commands, wrapper, caps, seed derivation and checkpoints are in the [collection brief](briefs/E-stress-plus-main.md). This excerpt documents the original execution for a reviewer. No repeat is authorized by this file.

```python
from plus_pilot import generate, solve

def witness(cell, i):
    e = solve(generate(cell, 1, i))["ate"]
    lo, hi = e.ci
    truth = {"w250": .25, "sites26": .06}[cell]
    return e.support.label, lo <= truth <= hi

# Original indices 0 through 4999 per witness.
# w250     supported 5000, covered 3719, nominal expectation 4750
# sites26  supported 5000, covered 4502, nominal expectation 4750
```

Worker plans `74da2b23e4106fdc51ba1029af5fbc971ad36504`, full deposit `9914ec933a821458e6a1f9fc715d9ba5f71205ad`, reader deposit `8f0efd8ff62fecd46ba6a0b7d8d8078b1b314672`. The [manifest and results](runs/E-plus-main/read.jsonl) cover 800 matched chunk hashes, 40,000 attempts and 24 commands. The ordered digest is `9a8db4862ddf0da1e9fd251b64977c8451f20e372c7f9286d22d0f273dad8855`. Lines 2–71 cover width, 72–126 sites13, 127–181 flat, 182–245 sites26, 246–250 pairs and 251 decisions, including the exact limits, warning groups and controls in their respective records.

[Collection](runs/wave-rmain-e-plus-a.txt) and [readout](runs/wave-e-plus-read.txt) used Debian 12 x86-64, 8 vCPUs, 31 GiB displayed, Python 3.13.18, cleverly 0.2.11, NumPy 2.5.4, SciPy 1.18.1, pandas 3.1.1 and scikit-learn 1.9.1. Six native thread limits were set to one. Coordinator records report 29 verified collection packets, peak 2,226,232 KiB, 8.3 MiB spool and removal of the collection VM and disk. The separate [reader](runs/E-plus-main/read.time) took 4.23 s and 228,136 KiB with [status zero](runs/E-plus-main/read.status) and empty stderr. This is an author interpretation of verified output. There was no new fit, independent reproduction or adjudication of the final finding numbers here.
