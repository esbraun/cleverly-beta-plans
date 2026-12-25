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