# X361 — Arm means with flexible DR-TMLE reductions
Rev 2, 2026-12-30

## 0. Basis

Build against cleverly-tmle `0f6148ebcd62b9615b0c5da8c463ae10797f7b71`. Library paths below start at `src/cleverly/` unless otherwise indicated. The [scope](scope.md), [first investigation](probes/findings.md), [second investigation](probes/second.md) and [review](independent-plan-review.md) record the earlier bases. [Review check](independent-plan-review-check.md) covers this amendment. Keep the [X359 closing note](../../archive/closed/2026-12-30-X359.md) (PR #1372) and [X366 closing note](../../archive/closed/2026-12-30-X366.md) (PR #1370) as regression boundaries.

Follow `docs/architecture-invariants.md` on nuisance learners and width, `guide/science.md` on inference, `docs/technical-reference/dr-tmle/{theorem,nuisance-conditions}.md` and `guide/linear-remainder-audit.md` on the theorem, and `docs/development/{testing-strategy,method-benchmarking}.md` on evidence. The proof below covers the changed calculation. No new literature, parity or one-wrong claim.

## 1. Decision and cost

**Assumption A, pending the owner's answer.** Leave foldwise cross-fitted fits alone. For other complete guarded arm fits with a flexible reduction, use ordinary TMLE with declared probabilities. With estimated probabilities keep the guarded point and interval, mark experimental and warn. Simple reductions keep today's result. No new option. Ask the owner to approve A including the in-sample defaults, the pooled precaution and the cost of the four-coefficient ceiling before the build.

### What the default gives

The two-arm example uses a complete binary outcome and independent rows. The first four rows use `DRTMLE()`, changing only `cross_fit` where shown. Preflight includes ATT and ATC and refuses both (`targets/__init__.py`, `estimators/drtmle.py`, `_check_drtmle`). Preserve that refusal. The review passed `("ate",)` directly to classification. The next four rows set `estimands=("ate",)` and keep every learner at its default. The two-arm ATE labels assume an otherwise eligible fit at n=1,000 with ordinary influence-curve inference. Existing checks can further restrict them. The last four rows are literal three-arm defaults at n=2,000. They resolve to ate, ey, rr and or, so the two-arm refusal does not apply.

| Request | Cross-fit | Probabilities | Before estimate / interval / label | After estimate / interval / label |
| --- | --- | --- | --- | --- |
| Default | yes | estimated | refused / none / none | refused / none / none |
| Default | yes | declared | refused / none / none | refused / none / none |
| Default | no | estimated | refused / none / none | refused / none / none |
| Default | no | declared | refused / none / none | refused / none / none |
| ATE | yes | estimated | guarded / corrected / supported D11 | guarded / corrected / supported D11 |
| ATE | yes | declared | guarded / corrected / experimental | guarded / corrected / experimental |
| ATE | no | estimated | guarded / corrected / experimental D07.estimated_g | same guarded / same corrected / experimental with warning |
| ATE | no | declared | guarded / corrected / experimental D06.qg | ordinary / ordinary / experimental D06.none with warning |
| Three arms | yes | estimated | guarded / corrected / supported D12 | guarded / corrected / supported D12 |
| Three arms | yes | declared | guarded / corrected / experimental | guarded / corrected / experimental |
| Three arms | no | estimated | guarded / corrected / experimental | same guarded / same corrected / experimental with warning |
| Three arms | no | declared | guarded / corrected / experimental | ordinary / ordinary / experimental with warning |

Cross-fitting defaults to ten folds and foldwise reductions. The in-sample ensemble for primary Q remains adaptive even after fallback. A row match alone cannot guarantee support. Corrected means the current guarded procedure including its actual solved terms. All comparisons hold data and randomness fixed. See [readings](probes/routing2.txt).

[Seeded default ensembles](probes/default2.py), n=800 with balanced A,Y,W within each fold, verify both cross-fitted ATE rows numerically. Estimated g gave .000000165 [−.069484,.069484] on 230 ensemble fits. Declared g gave 0 [−.069499,.069499] on 175. The saved arm predictions, influence curve, point, interval, guard and label match byte for byte before and after. In sample the estimated fit remains 0 [−.069481,.069481] with 14 calls. The declared result is 0 [−.069499,.069499] on this balanced sample on both paths, but the call count falls from 13 to 1. These are routing checks only.

**S1.** On binary law two, 1,429 of 2,597 supported in-sample ATE intervals covered in 3,000 residual spline fits. Every supported score passed ([archived readings](probes/readings.txt)). The independent in-sample check gives 52/100 with estimated g. At 50100 the declared spline gave .047241 [−.011018,.105087]. The original continuous tree example gives .622133 [.376979,.870267] against truth 1, experimental. Tree and cubic cover 141 and 191 of 200.

**Cost against today.** In the paired in-sample menu of tree, cubic and 100-piece outcome fits (200 each), 400/600 declared fits switch including 181/361 supported ATEs. Of 333 supported estimated ATEs, 167 lose that label. This menu says nothing about user frequency. Against rev 1 the exemption restores all foldwise guards and labels, including the registered spline, and the broader width reader retains simple penalized and constant fits. No additional class loses its guard or support. These users forgo the fallback or additional warning proposed by rev 1. Pooled fits remain subject to A.

## 2. Exact rule and justification

### Decide before training

1. Preserve validation against the request. Handle projection first with its existing guard. Require point DRTMLE, nonempty guard, discrete arms, no effect modification, `missing_data_route(self,data) == "complete"` on original data and at least one counterfactual mean or function thereof in the resolved request. Use `resolve_estimands` as preflight does. Never enter from a composite view. Leave observed-only, empty, missing, survival, longitudinal and other estimators alone. Include every arm count, both orders and both reductions. Decide once for the joint fit, including accompanying observed means, strata, repeats and derived contrasts.
2. **Exempt foldwise for both probability sources before reading widths.** Use `_uses_foldwise(self.guard,self.cross_fit,self.reduced_crossfit)` in `estimators/drtmle.py`. In this scope it is the original `_foldwise(data)`. Calling the latter inside `guard_in_force` would recurse. In sample both settings train on their own rows. Cross-fitted `pooled` reuses primary predictions across folds and lacks the foldwise isolation. Keep it under the rule as caution (§5).
3. From the requested construction read the initial trained families, including diagnostics even with one guard (`reduced_families`, `_fit_reduced`, `estimators/reduced.py`). In order, qr uses `reduced_outcome_learner`, gr1 `reduced_treatment_learner`, gr2 `reduced_mechanism_residual_learner`. Resolve None once from outcome, treatment, outcome respectively. Another None means default ensemble, flexible. Univariate inputs are (1,1,1). Bivariate reads only qr and gr1 with (1,2).
4. **Require every read slot to pass for a simple fit.** Require `_support.donsker(z)`, exact dimension information from `_design_width.design_columns(z,p,0,indicators=False)` with `lower_bound=False` and `1 + total ≤ 4`. Reserve an intercept even if omitted. Follow the helper's spline bias convention. Accept penalized and dummy classes and fixed basis pipelines by these tests. No separate list of solver, degree or knot settings. A truthful known function has zero fitted columns. Exclude ensembles and tuples even inside pipelines because `_widest` measures only their largest member and omits combination weights. For declared fitted classes require the class's own family and width declarations and a deterministic nonnegative integer column count excluding intercept, independent of n. Require a built-in int and reject bool, missing and inherited-only declarations. Check at the actual transformed input width. Unreadable or exceptional reads fail closed. Keep ordinary validation errors. No global reader changes.
5. On any failure list failed slots in that order. Use `divides_by_declaration(data)`, never `randomized` alone. True gives effective guard `()`, false retains the guard and forces experimental. Never select on realized allocation, fitted rank, predictions, scores, warnings, support, n, weights or precision. Never retry the other branch.

### Why this split

With d balanced cells and m training rows, the mean of independent random signs within cell j has second moment 1/m_j. Weighting by m_j/m gives total expected squared fitted noise d/m. Reusing residuals from the same rows can contribute order d/m to a correction, or d/√m in standard errors. This argument explains one possible failure mechanism. A rule `50d ≤ m` allows d proportional to m and need not even give consistency. At n=4,000 it admits the 50-piece gr2 with .90 coverage and SE/spread .856. Conditioning on a held-out fold's training data removes the own-error product at fixed tilt under independent splitting. The shared fitted tilt and the remaining theorem conditions still matter. A width condition for in-sample empirical processes has no such basis for grading foldwise learners.

Four is caution. It contains the registered scalar cubic and a two-input logistic regression with interaction. Fixed dimension and regularity permit the usual finite-dimensional argument. Neither four nor a passed score proves validity. Five through twenty pieces show no measured fault in the in-sample screen at n=500, 1,000 and 4,000. They still lose guards or eligibility. §5 gives a higher alternative for review only.

### Ordinary branch

Under consistency, conditional exchangeability and positivity write ψ_a = P Q₀a(W), Q₀a = E_P(Y|A=a,W). For fixed nonnegative weights take P f = E(wf)/E(w) and Pn its empirical analogue. Require the declared g to be the true assignment under P bounded away from zero. A wrong declaration has no protection.

Let H_a = I(A=a)/g_a, U_a(q) = q_a + H_a(Y−q_a), s_a = Pn H_a(Y−q_a) after targeting. Report Pn q_a. Conditioning on W at fixed q gives

`P U_a(q) − ψ_a = P[(1−g₀a/g_a)(q_a−Q₀a)] = 0`.

Consequently for a common limit q∞,

`ψ̂_a−ψ_a = (Pn−P)U_a(q∞) + (Pn−P)[U_a(q)−U_a(q∞)] − s_a`.

At truth the two derivative terms are H_a(Y−Q₀a) and Q₀a−ψ_a. At a wrong limit the extra term (1−H_a)(q∞−Q₀a) still has mean zero. Differentiating the weight normalization gives the fitted curve (w/mean(w))[U_a(q)−ψ̂_a]. Sum by independent cluster and retain ordinary leverage and reference corrections. Estimated weights get the existing conditional treatment.

Require negligible s_a and second empirical term on the root independent-unit scale, finite second moments, L2 convergence of unit contributions, nondegenerate variance and a unit CLT without dominating clusters. In sample require stochastic equicontinuity, for example a suitable Donsker class. For fixed splits sum the second difference by validation mass. At fixed limiting tilt its conditional root-scale variance is bounded by the training-conditional second moment tending to zero. Require equicontinuity for the fitted common tilt, which sees validation outcomes. Fixed repeats with the same leading term preserve it through the median. Retain the split adjustment.

Use joint curves. Subtract for a difference. Log RR uses D₁/ψ₁−D₀/ψ₀, log OR uses D₁/[ψ₁(1−ψ₁)]−D₀/[ψ₀(1−ψ₀)] on their domains. PAR and PAF keep the observed mean and covariance. Apply the identity within strata with empirical masses. Keep parameter-space restrictions and sparse statuses.

### Estimated mechanism

Ordinary routing eliminates all estimated-index corrections only in the declared branch. With estimated g and F equal to outcome error centered given g₀, the leftover includes P[E(F | ĝ,g₀)(g₀−ĝ)/ĝ] = P[F(g₀−ĝ)/ĝ]. Substituting g₀ for ĝ in the denominator leaves P[F(g₀−ĝ)²/(ĝg₀)] as the difference, quadratic under positivity and bounded errors. The mirror branch has an outcome-index problem. Retain the theorem's zero-residual H1, level-set H2 or joint consistency and rate requirements. Width cannot establish them. Dropping corrections lacks justification. Assumption A keeps existing display even outside verifiable H1/H2 with a warning about short intervals. Keep all withholding, including `reduced_regression_plugin` for guarded estimated replicate designs. Subtract only solved terms (`inference/influence.py`).

## 2a. Checks before building

[Earlier challenge](probes/second.md) and [counts](probes/counts.txt) compare ordinary targeting with an oracle on binary law two. With r_a = Q₀a−q_a subtract (H_a−1)r_a from the ordinary summand and curve to obtain U_a(Q₀). On 3,000 paired draws the spline covered .5543, oracle .9447 and ordinary .9490, clearing .92 at unchanged safeguards. The additive alternative produced 1.051923 for a binary mean and the shifted equation lacked a root. Fresh ordinary ATE hits were 2,862/2,993 at 500 (seven bounds refusals) and 2,851/3,000 at 4,000 with SE/spread 1.0124 and 1.0032.

The [amended prototype](probes/routing2.py) tests the numerical route and substitutes a reason for the new classification field. [Output](probes/routing2.txt) shows exact paired curves, endpoints and study controls. Treat earlier [attacks](probes/attack.txt), [edges](probes/edges.txt) and [additional routes](probes/extra.txt) as fixtures. Discard rev 1 expectations of fallback on foldwise fits. Stop delivery if ordinary points, joint curves and eligible intervals cannot reproduce the empty calculation, the oracle comparison fails, or a new limit argument is needed. Never choose a route from the observed coverage.

## 3. Implementation

### Fit and record

- In `estimators/drtmle.py` factor the requested families out of `reduced_families` and add one pure helper beside `guard_in_force`. Return a frozen record for complete arm requests with scope (observed only, empty, foldwise or screened), declaration use, ordered requested and effective guards, reduction, requested cross-fitting and reduction mode, and ordered (family, dimension or None, pass) readings only for screened slots. Derive both changes from this record. Preserve the existing path elsewhere. Reuse the helper in preflight, planning, fitting, classification and cache checks. Do not mutate settings.
- Retain `_check_point_names` from X400 at initial fit, retarget and bootstrap. Keep constructor and preflight checks, classifier refusals on requested signed slots including inherited learners, primary splits, companion, weights, declaration, target and missing-data checks. Retain all foldwise restrictions. On fallback after existing checks require a positive-weight observation per arm overall and per fitted stratum. Raise DataError “No positive-weight row in arm {label}. Its targeting score is unidentified.” Insert “ in stratum {value}” before the first period when applicable. Keep primary training checks in `estimators/_strata.py`.
- Use `guard_in_force(data)` throughout `_uses_corrections`, inference, nuisance and cost planning, `_nuisances`, `_reduction` and targeting. Fallback takes the existing empty branch from the start. No reduction-only validation of training complements, reduced fits or cost, alternation, outer cap, correction calibration or reduced companion. Preserve primary predictions and companion with its own declaration, splits and repeats. Leave the existing empty `ReducedFit.reduced_crossfit="in_sample"` value and `point_key` option `"pooled"` untouched. Display no reduction mode for an empty effective guard. Do not alter `_foldwise`, `point_fit_floor_family` or floor tables. Only declared stacked foldwise reaches the special DR floor. Both fallback modes already read 10 on fit and key.
- Add optional keyword-only record fields to `NuisanceEstimates` in `estimators/_nuisance.py` and `ReducedFit`. Preserve through replace, stripping, draw zero and each repeat. On fallback require absent reduced and inner payloads, empty corrections, `solved_corrections=False` and actual primary convergence. Use existing score, leverage, median, variance and joint band order in `estimators/tmle.py`. Read stored ordinary curves in `estimators/base.py` and `inference/influence.py`. Estimated flexible fits retain every calculation, split, correction and status.

### Support and reporting

- In `_support.py` on fallback only, have `_in_sample_learners` use `_point_nuisance_learners` and `point_key` use the empty guard. Keep projection keys unchanged. Apply current eligibility including D06.none and D06.none_three_arm. An explicit empty request retains its existing behavior even when unused adaptive slots influence its label.
- Add a default-false flexible-estimated field to `Classification`. Set it on the returned classification in `classify` after `classify_key`, leave raw lookup untouched and add the estimated notice below once to experimental reasons in `_configuration_support`. Preserve through `for_estimate`, `classify_point_fit`, `band_support` and restamping, including mixed observed means. Never upgrade a refusal or erase another limitation.
- Record one UserWarning per affected public fit alongside the existing warnings in `TMLE._fit_single` using `_warnings.py`. Deduplicate strata, repeats and internal resamples. Render the same message from the stored record in `ReducedFit.describe`, text, HTML and fit record. Use comma-space joined failed slots and tuple repr for guards.
  - “Flexible reduced regressions ({slots}). Requested guard={requested}, effective guard=(). Ordinary TMLE uses the declared treatment probabilities. Its interval requires a correct declaration and the usual inference conditions.”
  - “Flexible reduced regressions ({slots}). Requested and effective guard={requested}. The guarded estimate is experimental. Its interval, when shown, may be too short.”
- Handle fallback before the projection mismatch explanation in `estimators/_method_summary.py`. In `validation/` show no alternating solve in `_fit_record.py`, actual weighting and refit behavior in `_weight_calibration.py` and `_learner_assessment.py` and no skipped D1/D2 calibration claim in `_interpretation.py`.

### Reuse

- Preserve the decision under current `estimators/serialize.py` version checks. Never relabel old estimates. Refit from requested settings on new data in `_configured_for_refit`, bootstrap and refuters. Never copy the old effective guard onto a new fit.
- Before any cached solve check every draw in `TMLE.retarget`, `_retarget_detailed` and sweep entry points in `estimators/drtmle.py` and `sensitivity/positivity.py`. If either construction is a complete arm request, require identical record from the original request and current settings, consistent reduced/inner presence and identical uncut declarations by row and arm code where used. On a missing required record or mismatch either way raise DataError “The cached DR-TMLE construction differs. Fit again.” A target subset inherits the parent decision. Refuse adding arm targets to an observed-only cache. No general learner identity guarantee for equal widths.
- On fallback apply the initial known bounds check also to changed bounds before using cached propensities. Count moved units with `truncate(bounds).units` and reuse `moved_known_values_refusal` in `data/known_mechanism.py`. Keep projection checks separate. Use ordinary sweep costs without solved corrections. Same-route retarget retains notice and label restriction.

## 4. Required tests

Add a dedicated unit module alongside `tests/unit/test_known_treatment_mechanism.py`. Compare discrete outputs exactly, paired arithmetic at atol 1e−12 and rtol 1e−10, truth at existing exact-law solver tolerances. Compare point, raw and stored curves by arm and contrast, covariance, cluster sums, SE, endpoints, statuses, score rows and support. On fallback use identical settings with empty guard for arithmetic and empty with simple unused slots for primary-only eligibility. At 50100 an explicit empty fit with an unused tree remains experimental while fallback reaches D06.none. Freeze pre-change controls on the pinned base.

| Case | Assertions |
| --- | --- |
| Default and registered | Test all twelve §1 outcomes with the fixtures in [routing2.py](probes/routing2.py) and [default2.py](probes/default2.py). At fixed seed and folds compare the default-learner ATE and `ate__spline_qr` draw zero with their guarded references including initial Q/g, inner slabs, reductions, targeted arrays, influence curves, intervals, both guards, label and no new warning. Remove the exemption and require both controls to fail. Repeat declared default-learner ATE to catch numerical fallback. |
| Split matrix | Both sources, supplied 5 and 10 folds, repeats, each order and both reductions. Foldwise stays guarded even with unreadable widths. In sample either setting screens. Pooled screens with cross-fitting on. The paired declared tree gives .053958 with empty guard. Estimated qr gives .075471 with both guards and loses D01 support. Keep two-fold and one-step foldwise refusals. Check each draw and median. |
| Exact law | Direct, prepared and study API. Four declaration forms give .275. Reconstruct H and U independently. Require nonzero residuals on both arms and distinct columns on wrong-Q data. Sign flip, swapped columns, missing indicator, empirical g, reversed contrast and dropped covariance each break tests. Check reordered labels, unequal weights scaled by 17, zero contribution at weight zero and a wrong admissible declaration changing the fit. |
| Dimension | Vary qr, gr1 and gr2 separately at four and five quantile pieces. Require a nonzero guarded term at four, zero reduction calls on declared fallback (use a throwing learner) and unchanged actual fits and corrections on estimated g. Test Q, g, both, reversed and empty. Mutate guard filtering, inherited gr2, bivariate gr1 input count, inactive gr2, support flag and exemption separately. |
| Reader | Cover None, Ridge, LassoCV, both dummies, GLM, pipelines, splines, polynomials, ensembles, both family markers, invalid declarations, ties and equal ranks. Vary n, allocation, Y and weights without changing the decision. |
| Finite fixture | At seed 50100 declared in-sample spline gives .053533 [−.007690,.114153] on fallback. Estimated .074110 [.015530,.131964] loses support. Test strata, three arms, RR, OR, observed mean, PAR, PAF, custom difference and rescaling 10Y+42. |
| Failure and dependence | Zero-weight arm refuses overall or by stratum. Keep sparse, constant-arm, all-one, nonconverged and cap behavior without retry. Check 9, 10, 14, 15 clusters, both fallback modes and unchanged foldwise controls. Preserve tilted sample-law refusal, conditional estimated weights, BRR df 16, replicate, jackknife, case-control and two-phase restrictions. |
| Replay | Assert exact notices and count, no fictional projection, no new notice on unchanged routes. Compare saved learners, stripped and loaded results, cached subsets, same-bound retarget, changed settings both ways including foldwise transitions, refit, band and four bootstrap draws. At 50100 bounds [.25,.75] moving 126 rows must refuse. Compare costs and companion. |
| Exclusions | Observed only, randomized missing and composite, refused cross-fitted missing, declared projection retaining Q and estimated projection withholding. Keep `test_replicate_weights.py`, `test_cluster_jackknife.py` and `test_drtmle_projection_once.py` controls. |

Match the actual registered reductions in `tests/studies/support_cases.py` when exercising screened guarded study rows. Keep negative tests with unset slots and positive default foldwise tests. Run the full repository checks including study, support, serialization, plots, assessment and documentation. No widened tolerances or changed gates.

## 5. Studies and measured price

### Registered evidence

[Recount](probes/studies2.py) streams `summary.csv` and `properties.csv` for all 250 registry entries using [runner mapping](probes/exposure.py) plus the joint mean correction. [Route totals](probes/routes2.csv) supersede the old exposure and cell counts. These are table rows including controls, diagnostics and repeated readings, never independent draw counts.

| Source | Table | In sample | Pooled cross-fit | Foldwise | Total |
| --- | --- | ---: | ---: | ---: | ---: |
| Declared | Primary | 12 | 0 | 0 | 12 |
| Declared | Property | 6 | 7 | 4,319 | 4,332 |
| Estimated | Primary | 0 | 27 | 31 | 58 |
| Estimated | Property | 24 | 83 | 73 | 180 |

18 mapped studies, 232 others. Of 4,582 rows, 4,423 are exempt and 159 screened. Of the 4,332 declared properties, 3,912 are arm readings and 420 accompany them as `ey_obs` in `few-cluster-point-estimands`. Its `_plain` removes ATT and ATC and the stratum options use the same joint list. Exclude projections and explicitly empty guards. The two complete directories contain 54,000 primary and 36,000 property replicates for `drtmle-foldwise`, 2,400 and 133,200 for `projection-methods` (11 declared projection properties, 61,600 readings). The other 17 mapped studies have absent large files. No per-draw historical support count inferred.

Before implementing the gate add `cleverly_design_columns(p)` to `tests/studies/canonical_drtmle.ColumnLogistic` (p for columns None, otherwise len(columns)) and `drtmle_one_wrong.CubicLeastSquares` and `CubicLogistic` (3 each). No fit changes. Test primary width too. Keep external undeclared wrappers on the flexible side.

- In sample, `known-treatment-mechanism-drtmle` and `drtmle-one-wrong` retain guarded readings .193791 and .083466 on paired smoke draws. The latter and `small-sample-wald` also contain exempt fits.
- Screen pooled canonical, multi-arm and stratified DR-TMLE, default bands, refuter calibration, small-sample and the `ate__pooled` control. All screened reductions are simple after declarations. Cluster, floor and remaining foldwise readings stand.
- `ate__spline_qr` stays D11 supported. At n=3,000 its 1,200 property replicates give 1,135 hits (.9458), SE/spread .9774. Draw zero .052793 [.016056,.089315] is unchanged. The pooled locality control covers .9200 vs .9461 foldwise on 4,400 draws each, with bias .01450 vs .00535. The review's flexible pooled screens at 58/60 each do not justify exemption.

Predicted registered numerical moves **0**, label moves **0**. No new calibration, statistic, gate, study or launch. Registered rerun cost **0 CPU-h**. Recheck mapping and paired smoke on the build. If a measured statistic or gate changes, stop for a Recorded before note, diagnosis on paired fresh seeds, new declaration and sizing before any rerun. Require a defect-free row, 99% SE-ratio interval containing one and coverage upper end ≥.95 to call a red finite-sample. Never drop rows, add draws to pass or relax gates.

### In-sample boundary

[Grid](probes/grid.py) uses independent standard normal V,W and Bernoulli A,Y with logits .6V−.4W and .5V+.5W+.75VW+A(.5+.5V+.25W). Truth by 100-node product Gauss–Hermite. Both guards, wrong logistic main-effects Q, correct logistic g or true declaration. One degree-zero quantile spline replaces a cubic at a time, means for qr and gr2, shares for gr1. Three sizes and three slots, 100 paired draws each, seed [361241,i,n]. [Cell readings](probes/grid.txt) give both arms, scores and SE ratios.

| Pieces | 4 | 5 | 10 | 20 | 50 | 100 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Declared ATE hits / 900 | 856 | 861 | 857 | 851 | 794 | 716 |
| Estimated ATE hits / 900 | 861 | 857 | 858 | 855 | 790 | 694 |

Five to twenty are empirically similar to four here. **Reviewer option only.** Twenty is the largest tested width before the clear loss at fifty, and a fixed twenty still has d/√n tending to zero. The intermediate widths give 2,569/2,700 declared and 2,570/2,700 estimated. The screen has only 100 draws per cell, shares draws across settings and does not establish uniform safety. Build four unless the reviewer expressly changes the plan.

On the 4,500 wider readings per source ordinary routing changes declared hits from 4,079 to 4,275 and supported readings from 2,876 to 2,880. Estimated hits stay 4,054 and 2,771 supported readings lose support, including 1,663 at widths 5 to 20. A passed score never restores it. Even switching the good cubic could cost precision. [Paired widths](probes/counts.txt) increase 47% on continuous law two, 1.5% on D06 and 5.5% on L. The cubic stays guarded.

### Foldwise check

Run [folds.py](probes/folds.py) with 0 and 1 from probes. Each appends and flushes completed cells, one numerical thread per worker. After both, run [misses2.py](probes/misses2.py) separately with `q100` and `t40`, then [count2.py](probes/count2.py) with `final`. Same law, main fits and truth as above with linear, logistic and linear reductions except the indicated slot. Use `[991361,10000+i,n]` for i=0,…,199, random_state=0 and pointwise 95% intervals. Use 100 quantile pieces in gr2 (R) or qr (Q), or trees with minimum leaf size 40 in all three slots (T). Pair draws across settings. [Shortcut](probes/quick.py) uses the same loss, solvers and tree builders for these scalar unit-weight fits. The [unmodified first draw](probes/reference.csv) matches all 24 cells on ATE error, SE, width, three coverage indicators and support.

ATE hits in 200 paired draws per cell. All intervals returned. [Full counts](probes/counts2.txt) include arm hits, SE/spread, support, Monte Carlo SE (variance floor .01) and exact 95% binomial limits. The two workers used 2.2532 CPU-h on this screen.

| n | folds | Declared R | Q | T | Estimated R | Q | T |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 500 | 5 | 196 | 194 | 193 | 194 | 192 | 196 |
| 500 | 10 | 194 | 192 | 191 | 193 | 195 | 189 |
| 1000 | 5 | 195 | 194 | 198 | 196 | 193 | 198 |
| 1000 | 10 | 195 | 193 | 198 | 192 | 187 | 200 |

Two ATE rates fall below .95 with estimated g and ten folds. Trees at 500 give .945 [.904,.972], 188/199 among supported readings. Q at 1,000 gives .935 [.891,.965], 186/199 among supported readings. Both exact intervals include .95. [Unmodified fits](probes/misses2.py) reproduced all 11 [tree](probes/tree_misses2.csv) and 13 [Q](probes/misses2.csv) misses exactly. Arm rates below .95 are Q with estimated g at 1,000, control 189/200 at five folds and treated 187/200 at ten. **All remain exempt.** Keep the guard, interval and existing label even on these cells. Document the limitation without tuning by cell. Across this menu rev 2 preserves 2,400 declared guarded calculations and 1,192 estimated supported readings that rev 1 would change.

## 6. Plots and assessment

No public class, option, engine, target, support key value or capability exemption. Exercise both changes in `tests/unit/test_plotting_result_matrix.py` and the capability sweep. Assert stored curves, scales, intervals and labels in plots. Keep `validation/score.py` ordinary scores and identities on fallback, zero `correction_check` rows and `assessment.py` corrections NOT_APPLICABLE with INVALID_DECLARATION “the fitted DR-TMLE guard subtracts no correction term”. Retain real correction and score checks for estimated g.

In `validation/refute.py` exercise placebo with its empirical arm-share declaration, subset with sliced rows and noise with companion removed. Check three refits each on both branches, captured notices and no calibration promise for skipped terms. Sweeps use the cache check and actual costs. Preserve all other applicability and reasons.

## 7. Documentation

Follow `tests/docs_map.py`. In `docs/technical-reference/dr-tmle/` put §1 and exclusions in index.md and supported-estimands.md, slot resolution, declaration trust and four/five examples in nuisance-conditions.md, the identity and remaining linear term in theorem.md, guard and fold behavior in targeting.md, warnings and scores in diagnostics.md and evidence limits in validation-programme.md. Preserve the observed flexible gr2 bias with one wrong nuisance and the piecewise-constant cap limitation under cross-fitting.

Update sibling point-treatment-tmle.md, inference.md, nuisance-learners.md, DRTMLE docstrings and examples. Explain estimated weights, bounds, cached edits, learner assumptions and precision costs. Clarify applicability in `method-evidence/` pages for known mechanism, foldwise and one inconsistent nuisance. Preserve recorded readings. Remove only a live X361 roadmap entry if present on delivery.

## 8. Build order

1. After approval of A, freeze controls and add failing tests and width declarations. Implement the decision, refusal, storage, fit and reuse together. Then support, reporting, validation and docs.
2. Keep projection dispatch ahead of the new branch. Coordinate with X356 at `estimators/reduced.py` without changing projection bases, normalization or term scores. Run both projection suites and the X366 zero-weight fold regression. Leave calibration policy to X383.
3. Run the suite and study smoke. Record deviations and evidence disposition. Require independent finished-change review before merge.
