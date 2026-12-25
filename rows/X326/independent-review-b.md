_Independent review, 2026-12-25 (UTC). Row X326, Part B, cleverly-tmle 9d282be4...9abbff7f. The text below is unedited._

# Verdict — request changes

**3 blockers · 2 major · 2 minor**

The committed results pass their declared numerical gates. I independently reproduced the population targets and coverage calculations. The main problems are what the registry licenses and what the gates can fail to detect.

## Blockers

### 1. A benchmark estimated from the same data inherits a fixed-strength coverage license

`src/cleverly/sensitivity/omitted_variable.py:3761–3774,3802–3804`  
`src/cleverly/validation/_interpretation.py:3453–3457`

**Failing input.** A supported five-fold continuous ATE with 2,000 observations and ten covariates. Benchmark an observed covariate on that fit, then pass the resulting record to `omitted_variable_bounds(benchmark=record)`. For example, gains of `.20` and `.10` give a multiplier of `.1491`, inside the measured row.

The benchmark estimates both gains from the long and short fits at `omitted_variable.py:4802–4808`. The handoff discards that provenance. The registry receives exactly the configuration it would receive for strengths declared in advance.

The study fixes its strengths before drawing the data. Its influence curve for an endpoint is

\[
\phi_\psi \pm S\phi_b,\qquad b=\sigma\nu.
\]

For the population endpoint calibrated by the benchmark, the curve also needs \(\pm b\phi_S\). The omitted term can have first-order sampling variation. The study provides no coverage evidence for that target.

The bounds remain useful as sensitivity calculations conditional on the chosen numerical strengths. The unqualified coverage license is the problem.

**Confidence:** High.

**Smallest fix.** Preserve benchmark provenance and mark the benchmark-calibrated limits descriptive, or explicitly restrict the license to treating the supplied strengths as fixed. Add a test comparing a benchmark record with the same strengths supplied numerically. Keep the robustness-value reading separate since its calculation does not depend on those benchmark gains.

### 2. The 97.5% gate accepts arbitrarily wide limits

`tests/studies/ovb_limit_plain_properties.py:398–409`  
`tests/studies/ovb_limit_default_level_properties.py:398–416`

**Failing input.** Leave the 95%, 85% and 99.5% calculations intact. Make the 97.5% limits at the measured strength excessively wide, while preserving their reported level.

The 97.5% gate checks only that the lower confidence endpoint exceeds `.955`. The paired check requires a positive coverage gain over 95%. Both reward excessive width.

For example, in a 24,000-draw cell with 95% coverage of `.95`, a 97.5% calculation covering every draw gives:

- Exact 99% lower coverage endpoint of **.999779**.
- Paired coverage gain of **.05**.
- Passing verdicts for both checks.

The 99.5% control checks its own limits. It cannot reject this defect. The primary phase examines the default strength only, so it cannot catch a defect confined to the measured or strong strengths.

The rebuild catches a disagreement between implementations, but shares the package's interval machinery. A defect in that common machinery can survive it. The existing confused-level mutation at `test_ovb_limit_plain_design.py:503–506` exercises the other direction.

**Confidence:** High. This is a gate defect. I found no corresponding excessive coverage in the committed results.

**Smallest fix.** Declare an upper calibration criterion for 97.5%, or require an independent calibration check of width at each licensed strength. Add an excessive-width mutation specific to 97.5% that must fail. Choose the criterion independently of these results.

### 3. Coverage outside the licensed population can rescue a failing licensed population

`tests/studies/ovb_limit_plain_properties.py:364–404`  
`tests/studies/ovb_limit_default_level_properties.py:398–410`

**Failing input.** Consider a 24,000-draw binary cell with no refusals and the following coverage.

| Draws | Count | Covered | Coverage |
|---|---:|---:|---:|
| Inside the registry scope | 22,080 | 20,280 | .91848 |
| Outside the registry scope | 1,920 | 1,920 | 1.00000 |
| All reported draws | 24,000 | 22,200 | .92500 |

The exact 99% lower endpoint for the in-scope share is `.91538`, clearing the `.90` gate. The lower endpoint for pooled coverage is `.92051`, clearing the `.92` gate. The lower endpoint for coverage among the fits that actually receive the license is **.91362**.

The study computes `in_scope_coverage`, but the verdict ignores it. The separate in-scope share gate does not establish coverage conditional on receiving the license. This matters because the event floor and the estimate's support label depend on the observed sample.

The committed results survive the stronger check. I recomputed minimum in-scope lower endpoints of `.93511` and `.96604` at the two levels.

**Confidence:** High.

**Smallest fix.** Gate coverage among reported, in-scope draws as well. Retain the refusal and in-scope share checks. Add the mixture above as a mutation test.

## Major

### 4. The plug-in row licenses a different interval rule from the one measured

`src/cleverly/validation/_interpretation.py:3546–3590`  
`tests/studies/omitted_variable_bound_plugin.py:1123–1155`  
`tests/unit/test_ovb_limit_plugin_registry.py:72–84`

**Failing input.** The plug-in study's own continuous, five-fold logistic ATE at \(n=1{,}000\), `cf_y=cf_d=.5`, `level=.975`, with a nonzero skew correction.

The old study deliberately extracts the **unscaled influence SE** from the package limit. It removes the reference multiplier and any arm-leverage variance adjustment. The new registry test then reconstructs a normal limit as `estimate ± norm.ppf(.975) * std_error`.

The public API uses the endpoint's signed curve, the estimate's variance adjustment and the skew-widened t reference. See `omitted_variable.py:3995–4062` and `inference/delta.py:462–478`.

Consequently, the test measuring the claimed minimum does not exercise the actual 97.5% public limit. It could continue passing after a substantial change to that limit.

The distinction matters less for lower-bound coverage because the skew-widened rule contains the ordinary t interval. The existing evidence supports the SE calculation and a conservative argument. It does not establish calibration of the actual reported limits.

The 12 cited rows themselves are sound for their original purpose. Their two-sided coverage ranges from `.94817` to `.95619`, with SE-ratio confidence endpoints from `.97965` to `1.05269`.

**Confidence:** High.

**Smallest fix.** Describe this explicitly as transferred SE evidence with a proved conservative coverage implication, or measure the actual public limits and gate those. Add a nonzero-skew witness that distinguishes the public limit from the normal reconstruction.

### 5. Equivalent two-arm mean estimates receive different evidence labels

`src/cleverly/validation/_interpretation.py:513,3447,3489`  
`src/cleverly/targets/builtin.py:615–642`  
`src/cleverly/sensitivity/_parameters.py:195–203`

**Failing input.** On an otherwise eligible two-arm fit with treatment levels `0` and `1`, request the arm means using `ey` instead of `ey1` and `ey0`. Compare the omitted-variable bounds for `ey[1]` and `ey1`.

Both targets read the very same arm mean and influence curve. The sensitivity parameter resolver also gives them the same group and arm. Nevertheless, `fit_configuration` takes the reported estimate name literally, and `_PLAIN_ESTIMANDS` contains only the short names.

The labeled arm mean therefore misses the row even when the measured short-name fit would receive it. The registry tests iterate only over the study's five literal names, so they cannot detect this discrepancy.

**Confidence:** High.

**Smallest fix.** Canonicalize the resolved two-arm mean to `ey1` or `ey0` for this evidence lookup, using the internal arm code. Test equivalence of the point bound, both limits, robustness value and evidence reading. Retain a three-arm negative control.

## Minor

### 6. The E-value explanation incorrectly equates two different coverage probabilities

`src/cleverly/validation/_interpretation.py:4660–4665`  
`src/cleverly/sensitivity/evalue.py:1303–1322,1344–1357`

**Failing input.** A plain risk ratio well above one, with a conventional two-sided 95% interval.

The confidence-limit E-value uses the lower endpoint in that case. Under an approximately symmetric regular sampling law, that endpoint has approximately **97.5% one-sided coverage**. The original interval has 95% two-sided coverage. Applying a monotone transformation to that endpoint does not make the probabilities equal.

The selected endpoint also depends on the observed direction, and intervals crossing the null produce an E-value of one. The standardized conversion estimates its outcome SD from the data.

The decision to leave plain E-values without a new row is reasonable. The new explanatory assertion is too strong.

**Confidence:** High.

**Smallest fix.** State that the E-value derives from the estimate's interval, with no separate E-value coverage claim. Mention the fixed-conversion assumption where applicable. Keep the width-only routing.

### 7. The evidence documentation promises details that the page and tests omit

`docs/technical-reference/validation-methods.md:2112–2119`  
`docs/technical-reference/method-evidence/ovb-limit-plain.md:50–51,803–827`  
`tests/studies/ovb_limit_plain.py:273–279`

**Failing input.** Read the results for individual endpoints whose 99% coverage interval lies wholly below nominal.

I count **30** such positive rows at 95% and **23** at 97.5%. The results section gives the minima and selected explanations. It does not identify each shortfall as promised in the technical reference and the declared green-cell reading.

The page also says the study publishes nuisance errors beside coverage. Those quantities exist in `properties.csv`, but the generated evidence table does not show them. For example, the adaptive continuous cell has mean representer error `.21696`, mean outcome error `.10820` and scaled mean product `1.05087`.

There is another small classification error at `docs/technical-reference/index.md:81`, which lists this study among reporting-policy studies despite `publication_policy="gated"` at `ovb_limit_plain.py:306`.

**Confidence:** High.

**Smallest fix.** Generate a shortfall table and a ten-row nuisance-error table from the committed properties. Alternatively, narrow the promises and link directly to the CSV. Correct the index classification and test the generated claims against the tables.

## What I checked and found sound

### Registry and public API

**No finding** on the ordinary categorical and numerical scope checks, apart from the issues above.

| Rule | Outcome | Fitting | Minimum n | Maximum \(p^2/n\) | Maximum multiplier | One-sided levels |
|---|---|---|---:|---:|---:|---|
| Plain | Continuous | 5 or 10 folds | 2,000 | .05 | .273861 | .95, .975 |
| Plain | Binary | 5 or 10 folds | 2,000 | .05 | .273861 | .95, .975 |
| Plain | Binary | In sample | 2,000 | .05 | .707107 | .95, .975 |
| Plug-in | Continuous | 5 folds | 1,000 | .016 | .707107 | .975 |

The binary rows also require 275 events **and non-events in each arm**. The plug-in row additionally requires \(p/n\le .004\).

I traced the two-arm, TMLE, estimated-mechanism, pooled-targeting, influence-curve, weight, cluster, missingness, strata, repeat, width and estimate-support restrictions. The plug-in estimator has a distinct rule. An unavailable confidence limit cannot acquire a license through this change.

### Theory and inversion

**No finding** in the ordinary plain-bound arithmetic.

- The multiplier is \(|\rho|\sqrt{c_Yc_D/(1-c_D)}\).
- The doubly robust second-moment score, ATT/ATC conditioning-share correction and square-root delta-method curve have the expected signs and factors.
- The variance uses the combined signed curve, retaining its covariance.
- The lower endpoint moves downward and the upper endpoint upward. The one-sided reference uses the requested tail probability.
- At zero strength, the ordinary available limits reduce to the estimate's own corresponding one-sided limits. At `.975`, these reproduce its two-sided 95% endpoints under the matching reference.
- The binary-mean calculation avoids applying the logit at a moved endpoint and permits an endpoint outside the outcome range.
- The robustness solver calls the same limit on the null-facing side, handles a baseline limit already reaching the null, and converts the resulting multiplier back to the equal-share parameter correctly. Its evidence reading uses its own strength.

The moved-mean repair is already present at the base of this diff. I reviewed the implementation used by the new study.

### Study and committed verdicts

**No finding** in the committed numerical verdicts under the declared gates.

I independently integrated the four outcome/law combinations using standard-library numerical integration. The largest absolute discrepancy against the stored population endpoints was \(1.06\times10^{-12}\). The target is the population bound endpoint, including its bias term. This avoids the easy coverage test of checking whether a widened bound contains the unshifted effect.

I also checked the exact binomial interval endpoints by evaluating binomial tails. The largest discrepancy from the required tail probability across 2,432 nontrivial endpoints was approximately \(1.1\times10^{-12}\).

| Recomputed result | Value |
|---|---:|
| Primary performance passes | 100/100 |
| Gated property passes | 622/622 |
| Additional diagnostic rows | 4 |
| Lowest primary coverage | .94475 |
| Lowest primary coverage lower endpoint | .93478 |
| Primary SE-ratio interval extrema | .95762–1.06250 |
| Lowest 95% coverage lower endpoint | .93521 |
| Highest 95% coverage upper endpoint | .96879 |
| Lowest 97.5% coverage lower endpoint | .96609 |
| Lowest in-scope share lower endpoint | .98620 |
| Highest refusal-rate upper endpoint | .000525 |
| Lowest paired-gain lower endpoint | .01576 |

The registry minima also recompute.

| Measured population | 95% | 97.5% |
|---|---:|---:|
| Cross-fitted continuous | .940583 | .970250 |
| Cross-fitted binary | .939292 | .969083 |
| In-sample binary | .948400 | .973300 |

The old-rule controls cover `.87792` and `.87604`, against `.947625` and `.946750` for the shipped rule at the same settings. The shipped strong cross-fitted cells are correctly diagnostic and excluded from the license.

**No finding** of verdict-driven threshold selection from the available evidence. The pilot uses separate streams. I reproduced its stated sizing calculation at approximately **.98477** joint pass probability under its approximation. The event-floor rule uses primary sample counts independently of property-phase coverage. The recorded property tables report zero failed replicates, with the small number of withheld adaptive fits accounted for separately.

## What I could not check

I did not fetch or read either parquet file, run a test or study, import the library or its numerical dependencies, or modify the workspace. Consequently, I could not independently reconstruct draw-level flags, bootstrap SE-ratio intervals, the exact plug-in one-sided minimum, or realized fit behavior from execution. I could verify the summary tables, numerical identities, gate logic and source-level routing.

I read only `plan.md` rev 7 and `scope.md` in the specified planning directory.

_Second pass, 2026-12-25 (UTC). Row X326, Part B, cleverly-tmle 9abbff7f..21e357e4. The text below is unedited._

**Verdict — Request changes.** The new width cap can be bypassed, and the study's published scope verdicts no longer agree with the registry.

**4 blockers · 2 major · 0 minor**

## Findings

### 1. Blocker — An unrecognized pipeline hides a wide logistic regression

`src/cleverly/_design_width.py:513–514`, `src/cleverly/validation/_interpretation.py:1173–1175`

**Input.** A supported five-fold binary TMLE with 2,500 observations, ten covariates, sufficient events, an ordinary logistic outcome regression, and this treatment learner:

```python
make_pipeline(
    MinMaxScaler(),
    PolynomialFeatures(2, include_bias=False),
    LogisticRegression(max_iter=2000),
)
```

The treatment regression fits 65 columns. Its squared width is **1.69**, against the permitted 0.05.

`donsker()` recognizes only a limited set of pipeline transformations. `MinMaxScaler` makes this pipeline adaptive, so `_countable` returns `None` before examining its logistic regression. The outcome regression supplies a count of ten, giving 0.04 and allowing the measured row.

Replacing `MinMaxScaler` with `StandardScaler` causes the cap to work. The same escape exists for `FunctionTransformer`, other preprocessing wrappers and pipelines ending in a mixed Super Learner. It also affects a plug-in fit with an eligible treatment learner and an expanded outcome regression.

The new test at `tests/unit/test_ovb_limit_plain_registry.py:211` exercises only a recognized pipeline.

**Confidence:** High.

**Smallest fix.** Separate recognition of a column-fitting final estimator from recognition of its statistical class. Return an unreadable width when a linear final estimator has an unsupported transformation. Add a test using the pipeline above alongside the existing polynomial test.

### 2. Blocker — An undeclared width is treated as an exact count

`src/cleverly/_design_width.py:516–520`, `src/cleverly/_design_width.py:674–682`

**Input.** A cross-fitted treatment learner declaring `cleverly_learner_family = "parametric"` that internally constructs pairwise products, without implementing `cleverly_design_columns`.

With ten covariates and 2,000 observations, the learner can fit 55 distinct main and interaction terms. Its actual squared width is 1.5125.

`_declared` correctly returns a `DesignColumns` record with `lower_bound=True`. The new `_countable` discards that flag and returns ten. The fit passes at exactly 0.05.

This contradicts the new function's promise at lines 475–477 that unreadable linear widths are infinite. The existing in-sample width machinery already distinguishes a lower bound from a measured count.

`tests/unit/test_design_width.py:129` even supplies an `UndeclaredLogistic` fixture. The new parameterization tests a broken declaration and omits this case.

**Confidence:** High.

**Smallest fix.** Retain the `DesignColumns` object and return `math.inf` when `lower_bound` is true. Test both a missing declaration and a declaration that raises.

### 3. Blocker — Excluding the treatment column removes a real interaction when the main effect is absent

`src/cleverly/_design_width.py:520`, `src/cleverly/_design_width.py:741–765`

**Input.** A supported cross-fitted binary TMLE with 4,000 observations, five covariates, a main-terms propensity regression and this outcome learner:

```python
make_pipeline(
    PolynomialFeatures(
        degree=(2, 2),
        interaction_only=True,
        include_bias=False,
    ),
    LogisticRegression(max_iter=2000),
)
```

There are ten covariate pairs and five treatment-by-covariate products. There is no standalone treatment column.

The existing polynomial reader correctly calculates fifteen total columns. `_countable` always subtracts the original treatment count, yielding fourteen.

| Count | Squared width | Reading |
|---|---:|---|
| Actual 15 | 0.05625 | Descriptive |
| Recorded 14 | 0.04900 | Licensed |

All fifteen terms involve covariates. This violates the new rule that treatment-by-covariate products count.

**Confidence:** High.

**Smallest fix.** Track how many standalone treatment directions survive the transformation and subtract that number. Add a boundary test for an interaction-only expansion with its first degree excluded.

### 4. Blocker — Forty adaptive coverage cells pass an impossible registry-scope gate

`src/cleverly/validation/_interpretation.py:3528–3529`, `docs/technical-reference/method-evidence/ovb-limit-plain.md:166,175,805,925`

**Input.** The study's own AC10 and AB10 fits at either gated strength.

The revised page correctly says their spline models construct eighteen covariate columns. At 2,000 observations,

\[
d^2/n=18^2/2000=0.162>0.05.
\]

Consequently **zero draws** of either adaptive design can satisfy the current registry row.

Nevertheless, the committed default-level results report:

| Cell | Published in-scope share across ends and strengths | Actual registry share |
|---|---:|---:|
| AC10 | 99.9208%–99.9792% | 0% |
| AB10 | 99.7917%–99.8833% | 0% |

The gate requires a 99% lower confidence bound of at least 90%.

`tests/studies/ovb_limit_plain.py:617–625` checks the estimate label and event count alone, assuming the design fixes every remaining axis inside the row. That assumption ceased to hold in this diff. The design test at `tests/unit/test_ovb_limit_plain_design.py:170–184` does not check the new width axis.

This affects 40 default-level positives, two designs × ten ends × two strengths. Their empirical coverage remains useful. Their published registry-scope verdict is false. The adaptive designs do not supply the three parametric registry rows, so this finding does not invalidate those rows' measured coverage.

**Confidence:** High.

**Smallest fix.** Distinguish the adaptive study's support-and-events diagnostic from registry membership. Correct the gate description, published tables and verdict accounting under an explicit evidence revision. Test actual registry membership on the adaptive designs as well as on the licensing designs.

## Major findings

### 5. Major — Equivalent main-terms regressions can lose their measured reading

`src/cleverly/_design_width.py:516–520,584–589,709–721`

**Input.** The C5 continuous design with 2,000 observations and ten covariates. Replace its unpenalized linear outcome regression with:

```python
make_pipeline(
    PolynomialFeatures(1, include_bias=False),
    SplineTransformer(
        n_knots=2,
        degree=1,
        include_bias=True,
        extrapolation="linear",
    ),
    LinearRegression(),
)
```

The first transformation is the identity. The second supplies two affine basis functions per input that sum to one. With an intercept and linear extrapolation, the outcome regression spans exactly the original main-terms regression, including on held-out observations.

The width reader marks the identity transformation as an expansion. The spline reader then counts both basis functions per input and loses the indicator treatment flag. It returns 22 total columns, and the new reader subtracts one, leaving 21.

The recorded width is 0.2205 instead of 0.05. A fit equivalent to the measured C5 regression becomes descriptive.

The existing design-width reader uses conservative spanning counts for some compositions. Reusing those counts as the exact number of fitted covariate columns introduces this discrepancy.

**Confidence:** High for the count and mathematical equivalence. I could not execute the fit.

**Smallest fix.** Preserve the untransformed state through identity polynomial steps. Add an equivalence test comparing predictions and registry readings with the original C5 learner.

### 6. Major — The fixed-strength evidence also licenses estimated benchmark strengths without stating the condition

`src/cleverly/validation/_interpretation.py:3481–3485,3543–3549,3619–3621`

**Input.** A supported C5 fit with `benchmark=` computed on the same observations, whose resulting multiplier is below 0.273861.

The study fixes the strengths before sampling. The row's theory also expressly concerns fixed strengths. The benchmark instead estimates both gains from the data. `_benchmark_strengths` hands those gains to the ordinary bound calculation, and `_limit_reading` receives only their realized multiplier.

For a population benchmark target, the first-order expansion of the upper end contains

\[
IF_\psi+S\,IF_{\sigma\nu}+\sigma\nu\,IF_S.
\]

The reported fixed-strength variance omits the last term. The lower end has the corresponding negative signs.

There is a legitimate narrower interpretation in which the observed benchmark supplies a sensitivity scenario and is subsequently held fixed. The new coverage sentence does not explain that restriction. No study cell checks coverage of a population benchmark-calibrated end.

**Confidence:** High on the routing and variance distinction. Medium on how users intend to interpret benchmark calibration.

**Smallest fix.** State explicitly that the reading treats benchmark gains as fixed and excludes uncertainty in their estimation. If the reading is intended to cover a population benchmark target, make that use descriptive pending separate evidence. Test both benchmark and declared-strength calls.

## Checks with no finding

### Registry and consumers

No finding in the routing for ordinary supported fits, apart from the width and benchmark issues above.

| Row | Outcome | Folds | Estimands | Minimum \(n\) | Maximum multiplier | One-sided levels |
|---|---|---|---|---:|---:|---|
| Plain | Continuous | 5, 10 | ATE, ATT, ATC, EY1, EY0 | 2,000 | 0.273861 | .95, .975 |
| Plain | Binary | 5, 10 | Same | 2,000 | 0.273861 | .95, .975 |
| Plain | Binary | In sample | Same | 2,000 | 0.707107 | .95, .975 |
| Plug-in | Continuous | 5 | ATE, ATT, ATC | 1,000 | 0.707107 | .975 |

The binary rows require 275 events and non-events in each arm. The estimator, known-mechanism, inference, targeting, weighting, clustering, missingness, strata and repeat restrictions are consistent with the intended plain rows. Experimental estimates withdraw the license.

The robustness-value reading uses its own inverted strength. Plain E-values continue to read the estimate's width fault independently. I found no leakage of these new rows into E-values.

The numerical caps equal the maximum main-terms widths of the licensing cells. Applying them to other bases is a theory-based extrapolation. The study does not establish that equal column counts guarantee equal finite-sample bias across bases, penalties, conditioning and covariate distributions.

### Theory

No finding in the unchanged numerical limit calculations within the requested scope.

I checked the multiplier, the signed bound ends, the signed influence-curve combination including covariance, the one-sided critical value, the zero-strength reduction, the moved binary-mean rule, and inversion of the same limit for robustness values.

The study targets each population bound end separately, including ends outside the outcome range. Its coverage indicator uses the correct outer side. The primary two-sided interval about an end is distinguished from the reported one-sided limit.

### Independent recomputation

I integrated the four outcome/law combinations independently using standard-library Python. The largest absolute discrepancy from any committed property target was **\(1.06\times10^{-12}\)**.

The coverage minima recomputed from the licensing cells are:

| Registry row | 95% | 97.5% |
|---|---:|---:|
| Cross-fitted continuous | 0.940583 | 0.970250 |
| Cross-fitted binary | 0.939292 | 0.969083 |
| In-sample binary | 0.948400 | 0.973300 |

The added shortfall table agrees with the committed estimates and confidence bounds, including the endpoints whose rounded confidence limits appear to equal nominal coverage.

I also independently checked the exact binomial tails of the published coverage, refusal, scope-share and level-gain intervals. The largest tail-probability discrepancy was below \(1.1\times10^{-12}\).

| Check | Recomputed result |
|---|---|
| Primary accuracy | 100/100 pass |
| 95% positive coverage intervals | 210/210 within 0.92–0.98 |
| 97.5% positive coverage intervals | 210/210 above 0.955 |
| Low-level controls | 100/100 pass |
| High-level controls | 100/100 pass |
| Old-rule controls | 2/2 pass |
| Maximum refusal upper bound | 0.000525 |
| Minimum level-gain lower bound | 0.015762 |
| Recorded failed property replicates | 0 |

These reproduce the **622 arithmetic verdicts under the recorded definitions**, subject to finding 4.

The 97.5% gate is a coverage floor only. An excessively wide 97.5% limit could pass it, including the paired-level gain check. That is a limitation of the preceding study design, explicitly reflected in its declared gate. I found no evidence of such inflation in the committed results. The largest positive-cell 97.5% coverage was 0.9848.

I found no evidence that the new numerical width thresholds were selected by optimizing the coverage estimates they judge. The event threshold is derived from primary-draw event counts under a declared rule, independently of the property coverage stream.

## What I could not check

I did not run the library, tests or studies, or read the excluded parquet files. I could verify the twelve cited plug-in cells' published calibration intervals, but could not independently reconstruct their claimed minimum one-sided coverage from the two-sided summaries. That requires the replicate-level data.

The pipeline counterexamples are static derivations from the final code. The end-to-end support labels and numerical equivalence of those particular fitted examples remain unexecuted.
