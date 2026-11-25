# X110 (b)(c)(d): answer key and claim ledger

Accuracy reviewer's key for the four pages at cleverly-tmle `bbf705bb6` (branch
`claude/project-thread-p970c8`, on top of main `eb46f0800`). Line numbers are of the new pages at
`bbf705bb6` (`docs/user-guide/<stem>.md`) and of the old page
`git show eb46f0800:docs/user-guide/results-assessment.md` ("old:N").

The quiz was written for a tutorial. On a reference page, Q1 to Q6 read as follows, and the answer
key uses that reading:

- Q1. What question does this page help you answer?
- Q2. What is the main output, and how do you state it with its uncertainty to a manager?
- Q3. Why is the simple approach (read one number, or trust a quiet report) not enough here?
- Q4. What must be true for the readings to be trusted, and which of those conditions can the
  data not check?
- Q5. Which lines would you change to run this on your own data?
- Q6. What should you not conclude from this page?
- Q7. The page-specific question below.

Approval of Q7: all four Q7s are approved, one with a condition (assessment, see its Q7). The
blocker in `accuracy-1.md` (finding 1: the Details dropdown on `sensitivity.md` swallows the rest
of the page in the built site) must be fixed before the persona round, because the reader view
and the built page then disagree.

**Round 2 (`ff32b0ca0`).** The pages were revised after round 1. The section "Round 2: revised
answers and lines" at the end of this file supersedes the supporting lines above and records the
four answer changes. Grade persona round 2 against it.

**Round 3 (`6e53f20a9`).** The pages were revised again. The section "Round 3: revised answers and
lines" at the end of this file supersedes the round-2 lines and records three answer changes. Grade
persona round 3 against it.

---

## Page 1: `results-assessment.md`, "Read and save results"

| Q | correct answer | supporting lines |
| --- | --- | --- |
| Q1 | How to read a fitted result's summary and intervals, what its support label means, and how to save and reload it. The checks live on the three linked pages | 3-6, 8-11 |
| Q2 | The table row: `estimate` is the effect on the outcome's scale, `std. error` how much it would move from sample to sample, `95% CI` the interval, `p-value` the test of zero; e.g. "the effect is 1.51 points, and the 95% interval runs from 1.42 to 1.60". The support label says whether a simulation study backs that interval for this kind of fit | 13-38, 196-203 |
| Q3 | The interval is not always estimate plus or minus two standard errors (a yes/no mean is kept inside 0 and 1, a difference of two such means is built from both, a continuous outcome uses a widened t). A row can carry no interval. When several rows are read together (pick the largest), the individual intervals are too narrow and the simultaneous band applies | 40-42, 80-99, 165-170 |
| Q4 | The interval rests on the support label's study when the label reads `supported`; `experimental` means no study covers this configuration (not that the estimate is wrong). With clusters, the floor of clusters; below 3 no interval. A bootstrap needs a few hundred replicates. The data cannot check that the setup matches a studied one beyond the label; a coverage study (Go deeper) checks your own configuration only on a process you simulate, whose truth must be the quantity you estimate | 103-104, 128-131, 151-161, 196-208, 254-259, 309-315 |
| Q5 | `study` and the learners in the bootstrap fence (`alpha`, `n_bootstrap`), the file name in `result.save(...)`; in the coverage study, `my_law` (rows, covariates, treated share, outcome type), the learners and `cross_fit`, `n_replicates` (several hundred) and `fit_kwargs` column names | 108-124, 222-230, 261-299, 309-313 |
| Q6 | That `experimental` means wrong; that a 90% interval changes the label; that a bootstrap replaces the usual interval; that your own coverage study changes the support label; that 50 draws can tell 92% from 95%; that the band's label follows the intervals' labels | 103-104, 126-128, 186-192, 205-208, 311-320 |
| Q7 | **Why can the band read experimental while every interval reads supported?** The band carries its own label in `result.simultaneous.support`. It reads `supported` only when a simulation study measured that band, with the same settings, for that kind of fit; the studies behind the interval labels did not measure the band. Changing `multiplier_kind`, `band_scale`, `band_reference` or `n_multiplier` can change the band's label either way, and the label's reason names what was measured | 186-192 |

## Page 2: `assessment.md`, "Check a fitted result"

| Q | correct answer | supporting lines |
| --- | --- | --- |
| Q1 | Whether the fitted models and weights hold up: one `assess()` report of the model, weight, equation and sensitivity checks, and how to read the rows that ran and did not run | 3-6, 10-23 |
| Q2 | The battery summary: counts (ran, need attention, not run), `Results` (descriptive findings such as the E-value), `Checks` (pass/fail, failures first) and `Not run` with the reason and next step. To a manager: "N checks ran, none needs attention; the slow checks did not run by default" | 18-27, 38-41 |
| Q3 | A quiet default report does not mean every check ran: the default refits nothing, so the refutation tests, the benchmark, the planted confounder and the worst-case bounds are deferred until you pass `include_refits=True`; a row can also defer on a missing choice such as `estimand` or `covariates` | 72-80, 98-132 |
| Q4 | The diagnostics describe the fitted procedure: balance says nothing about covariates you did not adjust for; a calibration-slope finding does not show misspecification or bias; the weight-load row does not prove or disprove positivity. No-unmeasured-confounding is never checked by the data | 164-172, 252-259, 363-366 |
| Q5 | `result` (your fit), the `arguments` mapping (`benchmark` covariates, the `simulated_confounding` grid), `random_state`, and the flags `include_refits` / `include_retargets` | 43-59, 89-96 |
| Q6 | That a `completed` or `passed` row clears confounding or positivity; that `Not run` means a failure; that a calibration warning means the estimate is biased; that the cost class can be read from the check's name | 82-87, 104-110, 252-259 |
| Q7 | **Why does the default call not run the worst-case bounds, and how do you ask for them?** The worst-case bounds are `marginal_bounds()`. They fit extra quantile and tail regressions on the fit's folds (without refitting the estimator), so their row is in the `"refit"` class, and `assess()` with no flags refits nothing. Pass `include_refits=True` to `assess()` (or `run_all`), or call `result.sensitivity.marginal_bounds()` directly | 72-80, 89-93; `sensitivity.md` 140-141 |

Condition on Q7: the page never uses the words "worst-case bounds", which is the label the
battery prints for this row (`assessment.py`, the `marginal_bounds` capability; the plan's
`caps.py` run prints `worst-case bounds  not run by default because it refits the models`). A
persona with only the reader view cannot connect the printed row to `marginal_bounds()`. Either add
the words at line 79 (finding 4 in `accuracy-1.md`) or reword Q7 to "the marginal sensitivity
bounds".

## Page 3: `sensitivity.md`, "Sensitivity analysis"

| Q | correct answer | supporting lines |
| --- | --- | --- |
| Q1 | How strong a confounder the data do not record would have to be to change the conclusion | 3-6 |
| Q2 | The omitted-variable range at declared strengths (`cf_y`, `cf_d`), the robustness value, the E-value on the risk-ratio scale, the marginal bounds' range at each `gamma` with `breakdown`; e.g. "a hidden factor as strong as W1 could move the estimate only to [..], which still excludes 0" | 8-16, 82-98, 100-116, 118-141 |
| Q3 | No data can check that every common cause was adjusted for, so the estimate's interval says nothing about a missing confounder | 3-5 |
| Q4 | Each analysis holds under its own model of the confounder (shares of explained variation; risk ratios; at most `gamma` on the treatment odds). The omitted-variable bound needs a treatment model that is right in large samples (this is wrong on the page: finding 2). Whether a confounder of the reported strength is plausible is a judgement, not a data check. The plug-in limits need an admitted treatment learner. The marginal-bound interval is backed only for the studied configuration | 30-36, 63-66, 76-80, 128-138 |
| Q5 | `plugin_fit` (your fit), `cf_y`/`cf_d`, the `benchmark(covariates=...)` names, the `gamma` grid, the `ConfounderStrengthGrid` values, `benchmark_covariates`, and `random_state` set to the fit's seed | 38-61, 86-92, 123-126, 152-166, 168-171 |
| Q6 | That a planted-confounder cell is a corrected estimate, bound, p-value or interval; that an E-value says whether such a confounder exists; that a treatment movement on a binary fit is confounding when the association is near zero (it can be misclassification); that the marginal-bound interval is calibrated on an in-sample fit | 110-116, 135, 173-181, 199-201 |
| Q7 | **Which analysis answers how strong a missing confounder would need to be to explain the effect away, and how do you read its output?** `evalue()`: the strength, on the risk-ratio scale, that a missing confounder would need with both the treatment and the outcome to explain the estimate away, plus a second E-value for the interval limit nearest no effect. Larger means more robust; some configurations print the limit E-value as descriptive (`limit_descriptive`); the plot shows the trade-off between the two links, meeting at the E-value. Also accept `robustness_value()` (the strength that moves the estimate to 0) if the answer reads it as a share of explained variation on both sides, though the page gives no reading of its output | 10-13, 100-116 |

## Page 4: `refutation.md`, "Try to break the result"

| Q | correct answer | supporting lines |
| --- | --- | --- |
| Q1 | Whether the analysis machinery returns a known right answer: change the problem so the answer is known, refit, compare. Not whether a confounder is missing | 3-8 |
| Q2 | One row per test with the refit mean and SD, what to expect, and `passed`/`failed` only where a study or exact reference backs it, else "no pass or fail". To a manager: "the shuffled-treatment refits average about 0 and the subsample spread matches the standard error; none of these tests gives a pass or fail for this fit" | 63-73, 110-113 |
| Q3 | A test with no pass or fail is not a pass: `report.passed` is `None` and `bool(report)` raises; and a refutation cannot show that no confounder is missing | 4-6, 65-71 |
| Q4 | The generated-outcome readings hold for the declared process only; the SE ratio and coverage need the estimated quantity to be the same at every row; a verdict needs 400 draws; a negative control needs an outcome the treatment cannot affect that shares the confounding; a future-treatment control must be measured before the later treatment, which the code cannot check | 91-97, 131-140, 158-172 |
| Q5 | `ate_result` (your fit), `tests=`, the process declared for your outcome type (table), `n_replicates`, `random_state`, the control arrays | 14-31, 99-108, 115-126 |
| Q6 | That passing the tests shows no confounding; that a zero negative-control estimate proves nothing is missing; that a sampled refutation checks the full-data fit; that a test printing "no pass or fail" passed | 4-6, 158-160, 246-262, 65-71 |
| Q7 | **On a yes/no outcome, why might a generated-outcome check report only bias, and how do you get all three readings?** The SE ratio and coverage print only when the quantity estimated takes the same value at every row of the generated data. Under the default logit link of `BernoulliAdjustmentOutcome` a nonzero effect varies from row to row, so the held-data tests read bias only. Declare `link="identity"` with an intercept and effect that keep every row's chance in (0, 1), or run `plasmode`, which reads all three for every target on a fit that reports an interval. (A fit that reports no interval reads bias only in any case.) | 131-140, 146 |

---

## Claim ledger: every scientific claim of the old page

Fates: **K** kept (where), **S** simplified (new sentence), **D** moved to Details, **L** moved to a
linked page (owner paragraph, confirmed to state the claim), **X** dropped (reason). "RA" is
`results-assessment.md`, "AS" `assessment.md`, "SE" `sensitivity.md`, "RF" `refutation.md`,
"VM" `docs/technical-reference/validation-methods.md`, "INF" `inference.md`.

### Title and "Reading a summary" (old:1-74)

| old | claim | fate |
| --- | --- | --- |
| 5-47 | summary layout, columns, notes, short and full forms | K, RA 10-52 verbatim |
| 35-37 | an interval need not be centred, a row can carry none | K, RA 40-42 |
| 49-65 | summary as data (`table`, `row`, `facts`, `notes`, `reading`, `as_html`, `repr`) | K, RA 54-70 |
| 67-68 | the rest of this page uses the same layout | S, RA 3-6 "their reports use the same layout" |
| 70-74 | plotting paragraph | K, RA 72-76 |

### "Confidence intervals, the bootstrap and bands" (old:76-189), part (a)

| old | claim | fate |
| --- | --- | --- |
| 78-97 | interval construction per outcome, `interval_scale`, `effective_df`, `df` column, no interval for a one-value arm | K, RA 80-99 |
| 101-145 | level, bootstrap fence and reading, bootstrap label, refusals of `n_bootstrap`, `bca` | K, RA 103-147 |
| 149-159 | clusters: t with J-2 below 40, floors 10/20, lower measured floor, strata | K, RA 151-161 |
| 163-169 | band by default; "the later examples on this page do [pass `simultaneous=False`]" | S, RA 165-172: "the continuous-dose example in sensitivity analysis does". True: `sensitivity.md:296` passes it |
| 171-189 | fits with no band, band scales, band label | K, RA 174-192 |

### "Run the assessment battery" (old:191-253)

| old | claim | fate |
| --- | --- | --- |
| 193-223 | battery fence, summary tables, ledger, `attention`, `omissions`, `report(...)` | K, AS 10-41 |
| 225-226 | default reads stored artifacts, runs the cheap E-value retarget, refits nothing | S, AS 72-73 "reads what the fit stored and refits no model. It runs every summary of stored numbers, such as the E-value, and every cheap re-estimate". True: `_cost_refusal` `assessment.py:3459-3463`; E-value execution is `summarize`, `retarget` (derived RR) or `refit` (`assessment.py:6499-6503`) |
| 228-253 | `arguments`, opt-in text fence, shared seed, `score_equations` refusal, `support`/`nuisance_models` arguments | K, AS 43-68 |

### "Read the support label" (old:255-292)

| old | claim | fate |
| --- | --- | --- |
| 257-258 | label says whether a registered study covers the configuration; not requested, not switchable | S, RA 196-198 "whether a simulation study that checks this method covers the configuration". True: every row in `_support_rows.py` cites a registered study |
| 260-263 | two-row table (`supported` / `experimental`) | S, RA 200-203, two sentences (R8) |
| 265-267 | experimental does not mean wrong; no row covers -> experimental | K, RA 205-207 |
| 267-271 | derived estimates need the `derived` kind and supported inputs; restricted-mean kinds | K (moved), RA 340-343 under Go deeper |
| 271-272 | the label carries the reason | K, RA 207-208 |
| 274-282 | surface table | K (moved), RA 328-338 |
| 284-292 | evidence slugs / roadmap ids; few clusters; withheld interval | K, RA 210-218 |

### "Result structure" (old:294-333)

| old | claim | fate |
| --- | --- | --- |
| 296-305 | read-only mapping; fence | K, RA 347-357 (adds a `key.value` selection line) |
| 307-313 | list of collaborative strategies that refuse `std_error`/`ci`/`pvalue`; three that report one | L + S, RA 359-364 keeps "greedy" refuses; owner INF 312-313 rows `working_mechanism_plugin` (greedy, ordered, discrete, lasso, learners; derivative and one-candidate discrete take the TMLE status) and `generated_design_plugin` (oat refused unless admitted); `collaborative-tmle.md#parametric-per-arm-intervals` for oat. Confirmed |
| 315-318 | DR-TMLE guard with estimated weights under the experimental label; clustered <3 refused, 3..floor experimental | L, INF 316 (`estimated_weight_plugin`), 318-319 (`no_cluster_variance_plugin`, `few_cluster_plugin`); the cluster half is also K at RA 155-158. Confirmed |
| 318-326 | `inference_status`, `supplies_inference`, `plugin_std_error`, `plugin_interval` as diagnostics | K, RA 364-367 |
| 325-326 | a fit reports an interval only when no non-inferential row applies | L, INF "precedent_status ... A fit that loses its interval for one reason therefore never regains it for another" (`inference.md`, after the status table). Confirmed |
| 328-333 | `parameter_keys` for selection; aliases not a format; `estimate`, `psi()` | K, RA 369-376 (adds the `key.stratum` idiom from old 1287-1289) |

### "Contrasts and simultaneous inference" (old:335-379)

All K, RA 378-422 verbatim.

### "Diagnostics" (old:381-815)

| old | claim | fate |
| --- | --- | --- |
| 383-400 | diagnostics fence; `truncation_curve` reading | K, AS 136-153 |
| 402-405 | `influence()` measures; direct call only | S, AS 155-159 (adds plain definitions: "an effective number of rows behind the standard error", "a skewness correction (the Edgeworth term)"). Kish definition true (`inference/sparse.py:12-13`); "skewness correction" is incomplete, see finding 14 |
| 407-408 | corrections diagnostic only for a subtracting DR-TMLE guard | K, AS 161-162 |
| 410-425 | longitudinal model rows, `evaluation`, losses, `mse`, nested `model` | K, AS 285-300 |
| 426-431 | `LONGITUDINAL_*` reason codes | L + S, AS 301-304 keeps one example; owner VM 469-481 reason table. Confirmed |
| 433-438 | categorical treatment row; calibration slope fields; no longitudinal rule | K, AS 306-311 |
| 440-442 | collaborative selection artifact and role | K, AS 313-315 |
| 444-451 | the role drops exactly two claims and keeps two (table) | S + L, AS 317-321; owner VM 495-504 table states all four. Confirmed |
| 453-456 | the two `test_ctmle.py` test names | L, VM 506-511 names both. Confirmed |
| 458-469 | repeat spread rows, scale, ratio descriptive, frame, omissions | K, AS 325-335 (adds a definition of repeats) |
| 463-464 | `test_a_ratio_takes...` test name | L, VM 542-544. Confirmed |
| 471-477 | draw 1, split shown, longitudinal repeats | K, AS 337-343 |
| 479-482 | combined row draw text; `test_ctmle_repeats_its_selection_per_draw` | K (claim), AS 345-346; test name X (evidence pointer, redundant with the owner's draw rule VM 521-530) |
| 484-505 | product row: complete denominator, raw quantiles, bounded Kish, factor order, counts a cell when any factor moves, no separate product bound, factor rows remain, read product not factors, ATT/ATC get no product row, `composed_excluded`, absent row vs healthy denominator | S + L, AS 371-375 keeps the existence and the named exclusions; owner VM 46-79 states the rest. Confirmed. "Read the product row rather than the factor rows alone" is not stated in those words; implied by VM 60-63 (verdict reads factors, reports product separately). Accept |
| 507-523 | `group_score_load` reading, fence, concentration diagnostic, not ESS, not influence, `n_targeted`, not positivity | K, AS 350-366 |
| 525-531 | which fits get group rows; policy `score_load`; longitudinal none; `support()` name | S + L, AS 368-371; owner VM 97-104 table. Confirmed |
| 533-541 | policy row separate from `score_load`; incremental outcome score only; draw 01 | L, VM 106-117 and 170-172. Confirmed |
| 543-546 | `score_load=None` with `score_load_omission`; do not substitute the generic positivity function | L + K, AS 370-371 keeps "read those rather than the generic positivity function"; omission in VM 119-123. Confirmed |
| 548-549 | group row vs product row answer different questions | S, AS 371-373 |
| 551-560 | status contract: statuses; `deferred` keeps next step and request | K, AS 104-110 |
| 562-577 | ambiguous default estimand: seven default `ate`, `evalue` `None`, table | L, VM 745-765 (h4 "The ambiguous default estimand", named in words at AS 113-114). Confirmed. AS 112 paraphrase overbroad, finding 5 |
| 579-582 | sole eligible name supplied by sensitivity; `refute` defers even for one | S, AS 115-116 "on a fit whose one estimate is not named `ate`". True: VM 772-782 |
| 584-593 | four-row argument-deferral table | K, AS 118-127 (plan-review decision) |
| 595-598 | expected refusal -> `unavailable`; unreported estimand; aggregate continues | K, AS 129-132 |
| 600-613 | known omissions record no arguments; request refusal records arguments; post-invocation refusal; structural errors | K (moved), AS 268-281 |
| 615-619 | costlier classes disjoint; refute/benchmark refit; truncation/missingness/tipping retarget; E-value cheap | S, AS 72-80 (adds `marginal_bounds` as refit, UG-05). True: `assessment.py:5681-5702` |
| 621-623 | guarded DR-TMLE and longitudinal truncation curves are refits; read the row | K, AS 82-86 |
| 625-651 | weight-cap curve: regularisation, columns, longitudinal grid, `estimands=`, combined movement | K, AS 379-406 |
| 653-664 | `run_all` with both flags; `arguments`; first thing wrong | K, AS 89-100 |
| 666 | `tipping_gamma` can return `None` | K, SE 259 |
| 667 | `battery.report(name, surface="diagnostics")` | K, AS 40-41 |
| 669-672 | E-value row records source alias | K, SE 221-224 |
| 674-678 | `TimeToEvent` E-value; descriptive limits | K, SE 106-110 |
| 680-684 | E-value plot | K, SE 112-116 |
| 686-687 | omitted-confounding row wording | K, SE 217-219 |
| 689-691 | dummy: independent Gaussian noise, declares zero; simulated: standardized adjustment, additive term, Gaussian noise | S + generalized, RF 84-89 and the process table RF 120-126 |
| 693-723 | generated-outcome fence and reading | K, RF 14-31 and 99-113 (fence split) |
| 725-750 | measurement error fence and readings | K, RF 183-208 |
| 752-755 | placebo refuses `NaturalCourseMean`; rcc and subset keep descriptive readings | S + generalized, RF 75-80. "and the other tests still run" is false for a direct default call: finding 3 |
| 757-763 | report reading, `passed`, `bool(report)` | K, RF 65-73 |
| 765-767 | defaults 20 each; 400 generated; below 400 no verdict; below 10 refused | K, RF 42-44, 95-97 |
| 768-769 | bands and evidence ladder in the owner | K (link), RF 71-73, 97 |
| 769-770 | "Generated outcomes apply only to identified additive contrasts for binary point treatments" | X, untrue (UG-06): replaced by the which-fits table RF 142-154; owner VM 3282-3299 and the refusal table |
| 772-779 | `planned_refits` | K, RF 214-226 |
| 781-791 | checkpoints | K (moved), RF 232-242 |
| 793-809 | `sample_limit` | K (moved), RF 246-262 |
| 811-815 | score tolerance | K (moved), AS 410-414 |
| 819-884 | covariate balance, over time, feedback, continuous-time | K, AS 166-231 |
| 888-915 | calibration slope rule and table | K, AS 235-262 |

### "Sensitivity analysis" (old:917-1455)

| old | claim | fate |
| --- | --- | --- |
| 919-942 | intro, four analyses, `run_all` | K, SE 3-26 |
| 944-947 | two estimators of $\nu^2$; DR default, limits for any learner; plug-in for known mechanism and plain/fixed-L2 `LogisticRegression` | S, SE 30-36. The added gloss "stays on target in large samples if either the outcome model or the treatment model is right" is false: finding 2 |
| 949-978 | plug-in fence; full summary names the mechanism; outside learner -> `CapabilityError` F26 | K, SE 38-66 |
| 980-983 | plug-in bias O(1/n), constant ~ g^-2, second-order correction, L2, smooth mechanism, SE of uncorrected curve | D, SE 68-74 (dropdown; content is formula and condition, allowed). The dropdown is unclosed: finding 1 |
| 985-991 | three refusal keys with their conditions | S + L, SE 76-80 "a cap on extreme weights binds, ... bias correction is unstable, or ... corrected term is not positive"; owner VM 1514-1516 key table. Confirmed. "binds" drops "or lies within three standard errors of a fitted logit": finding 7 |
| 993-1009 | benchmark fence and reading, refusals, ValueError | K, SE 82-98 |
| 1011-1029 | marginal bounds fence, reading, coverage, study, refusals | K, SE 118-138 |
| new | marginal bounds are a refit for a combined report | N, SE 140-141; true `assessment.py:5681-5702` |
| 1031-1047 | missingness tilt and tipping gamma | K (moved), SE 228-244 |
| 1047-1052 | two-row table of fits that get neither | S, SE 246-249 (R8) |
| 1054-1060 | per-arm OA-CTMLE; capability rows | K, SE 251-257 |
| 1062-1076 | planted-confounder fence on `ate_result`, seed 21 | S, SE 152-166 on `plugin_fit`, `random_state=1` (matches the fit's seed, plan-review finding 8) |
| 1078-1088 | fixed weights: which fits; normalized weight kept; `target_measure`, `weight_report`, `is_weighted`; `fixed_empirical_tilt` conditions on the weights, does not reproduce sampling | S + L, SE 342 row; owner VM 1612-1617 (`target_measure`, `weight_report`, `is_weighted`) and VM 2184-2196 (weights). Confirmed |
| 1090-1094 | repeats kept, coordinatewise median, shared repeat seed | L, VM 2036-2041. Confirmed |
| 1096-1097 | folds do not move | L, VM 2043-2045. Confirmed |
| 1099-1102 | pass the original seed or none; anchor keeps folds | K, SE 168-171 |
| 1104-1106 | one latent; binary treatment flips upper tail; Gaussian outcome subtracts; binomial outcome flips | S, SE 145-150 (treatment and Gaussian outcome kept in plain words). "A binomial outcome flips in the same tail" X on the page, L to VM 1623-1627. Confirmed; finding 8 asks to keep it in the sentence |
| 1108-1111 | `CounterfactualMean` sole mean vs both arms; intervention arm fixed | S, SE 330 row |
| 1113-1125 | regime, MSM, incremental targets; what each preserves; refits; callbacks checked; continuous MSM quadrature; log/logit no exponentiation | S + L, SE 331-332 rows; owner VM 1905-1960 (preserved inputs, callbacks, quadrature/grid). Confirmed |
| 1127-1129 | incremental and MSM keep baseline-stratum support; dose-grid support diagnostic unavailable | L, VM 2016 and 2032-2033. Confirmed |
| 1131-1176 | stochastic-policy example fence | X, example redundant with the table row and owner (plan open question 4) |
| 1178-1180 | probabilities follow fitted treatment-level order; incremental rebuilds from refitted mechanism; multiplier-one refused, contrast accepted | S, SE 332 row (rebuild, multiplier-one); "probabilities follow the fitted treatment-level order" X: an API detail of the `Stochastic` callback that the owner does not state either (grep "level order" in VM: none). Accept as dropped, or route to X115 |
| 1184-1185 | ATT/ATC sole alias selected | S, SE 333 row |
| 1187-1190 | RR/OR: log-ratio displacement | K, SE 334 row |
| 1192-1206 | PAR/PAF definitions; estimate-difference scale; negative PAF valid; zero-risk cell retains failure; `NaturalCourseMean` refused; ordinary TMLE only | S + L, SE 335 row; owner VM 2068-2087 and refusal rows VM 2278-2279. Confirmed |
| 1208-1237 | PAR example fence | X, example (open question 4) |
| 1239-1243 | strata: full alias, stratum fixed, all rows refitted, `stratum`, `association_population`, `calibration_population` | S + L, SE 336 row; owner VM 1743-1758. Confirmed |
| 1245-1249 | ATT/ATC population change; `conditioning_arm`, `target_population_fraction`; stratum fixed; CTMLE/DRTMLE refuse ATT/ATC | S + L, SE 333 row; owner VM 1762-1769. Confirmed |
| 1251-1257 | three channels on an ATT/ATC cell; a near-zero association rules out confounding only; `summary()` prints that guard; battery warns under half | S, SE 333 keeps the warning. The three-channel guard is X on the page and not in the owner (grep "channel", "rules out": none in VM): claim lost without a reason, finding 9 |
| 1259-1295 | strata example fence | X, example; the `key.stratum` idiom is K at RA 371 and SE 336 |
| 1297-1347 | continuous dose: signed strengths, alias, fence, policy means, zero-delta refusal | K (moved), SE 263-316 |
| 1349-1351 | continuous law $A'=A+k_AU$ | K, SE 318-320 |
| 1353-1361 | binary flip is misclassification; association; check the column | K, SE 173-181 |
| 1363-1365 | fixed-weight association and calibration use the weighted law; scale invariance | L, VM 2190-2196. Confirmed |
| 1367-1378 | continuous zero outcome column; zero treatment column; policy-mean artifact | K, SE 183-194 |
| 1380-1385 | zero cell exact; qualitative surface | K, SE 196-201 |
| 1387-1389 | capability row reads the same check; stops at first boundary | K, SE 203-206 |
| 1391-1398 | "Two stops ... A third ... Twelve ... all fifteen" | X, untrue (UG-07: `_FIT_WIDE_RULES` has 19 entries, `_simulated_confounding_request.py:547-567`); replaced by SE 205-211 "lists every boundary" with the owner link |
| 1398-1403 | `provider` example and reason string; refusal before calibration/draw/refit | K, SE 206-209 |
| 1405-1408 | multi-arm pair swap, `arm_pair`, vector treatment | S, SE 337 row; vector case L, VM point-laws table row 2. Confirmed |
| 1410-1412 | clustered `latent_level`, `latent_rho`, constant-within-cluster | K, SE 338 row |
| 1414-1415 | estimated weights fixed, not regenerated | K, SE 342 row |
| 1417-1419 | categorical benchmark as one block; unpenalized logistic; `nan` on separation | L, VM point-laws table "a categorical benchmark covariate". and VM 1733-1734 for the `nan` strength and its count. Confirmed |
| 1421-1426 | fixed-weight collaborative reruns selector with weights; no R weighted comparator | L, VM 2180-2190 (`ctmle3`). Confirmed |
| 1428-1433 | missing outcome/treatment: recorded values only, indicators kept, `observation_reads`, MAR reason, report states it | S, SE 339 row; MAR reason L, VM point-laws row 6. Confirmed |
| 1435-1437 | CDE: intermediate flip, nonzero treatment refused | K, SE 340 row |
| 1439-1443 | `q_bounds` outcome laws | S, SE 341 row; owner VM point-laws last row. Confirmed |
| 1445-1450 | longitudinal latent: shared per unit; end-of-study panels; estimators; one-axis grid moves every node; one node; per-node association | S, SE 343 row. "A one-axis grid moves every node" L, VM node-law row. Confirmed. Owner now also covers survival panels (finding 10) |
| 1452-1455 | combined call excludes refits/retargets; cost skip names flag; choice named instead; longitudinal without derivation unavailable | K, AS 72-87, 98-100 |

### "Persistence and replayability" and "Limit the memory" (old:1457-1535)

| old | claim | fate |
| --- | --- | --- |
| 1459-1467 | save/load fence | K, RA 222-230 (new h2 "Save and load a result") |
| 1469-1472 | effect curve saves | K, RA 426-429 |
| 1474-1479 | replayability, capabilities | K, RA 431-436 |
| 1481-1493 | modified-estimator table | K, RA 438-450 |
| 1495-1497 | cache travels with save, not with `replace` | K, RA 452-454 |
| 1501-1517 | memory cap | K, RA 458-474 |
| 1519-1524 | cloudpickle by reference/by value; minor-version rule | K (moved), RA 232-237 |
| 1526-1535 | pickle trust; version warning | K, RA 239-248 |

### New claims with no old counterpart (checked in `accuracy-1.md`)

- RA 252-326, part (d): `CoverageStudy`, the three numbers, the verdict rule, 50-draw Monte Carlo
  error, label unchanged, `summarize_replications`, the plasmode pointer. Checked by running the
  fence (3.0 s): prints `bias +0.0052`, `MC SD 0.1133`, `SE ratio 1.045`, `coverage 0.940`, full
  detail `root-n bias +0.089`, `coverage SE 0.034`, "No replication failed".
- AS 70-87, the cost classes (UG-05).
- RF entire page, part (c): see `accuracy-1.md` findings 3, 11, 15, 16, 20 and the verified list.

---

## Round 2: revised answers and lines (`ff32b0ca0`)

Line numbers are of the pages at `ff32b0ca0`. An answer not restated here is unchanged in
substance; only its supporting lines moved. The four answer changes are marked **changed**.

### Page 1: `results-assessment.md`

| Q | answer | supporting lines |
| --- | --- | --- |
| Q1 | unchanged | 3-6 |
| Q2 | unchanged; the page now writes the manager sentence itself: "offering navigation raised the mean score by about 1.5 points, with a 95% interval from 1.42 to 1.60" | 14-33, 49-53, 67-85 |
| Q3 | unchanged | 95-103, 112-114, 359-362 |
| Q4 | **changed**: add the causal condition now on the page. The sentence is causal only if the adjusted covariates include everything that drove both the treatment and the outcome, and no data can check that. A `supported` label does not show that the effect is causal. The rest is unchanged (label, cluster floors, a few hundred bootstrap replicates, the coverage study's process and truth) | 55-56, 74-85, 118-119, 143-146, 337-350, 247-253 |
| Q5 | unchanged | 121-137, 162-169, 208-237 |
| Q6 | unchanged, plus "that a `supported` label shows the effect is causal" | 80-85, 118-119, 143, 249-251, 255-258, 380-386 |
| Q7 | unchanged | 380-387 |

### Page 2: `assessment.md`

| Q | answer | supporting lines |
| --- | --- | --- |
| Q1 | unchanged | 3-19 |
| Q2 | unchanged; the page shows the quickstart report and says the header is the manager's summary (checks run, need attention) | 33-75 |
| Q3 | unchanged | 82-83, 96-105, 152-160 |
| Q4 | unchanged; add that solving the equations is needed for the standard error to describe the estimate but does not show it is right | 16-19, 85-87, 233-236, 261-266, 479-482 |
| Q5 | unchanged; the `arguments` fence is now runnable (`ConfounderStrengthGrid`), and the page says to replace `W1`, `W2` | 110-133 |
| Q6 | unchanged | 16-19, 82-83, 135-137, 264-266 |
| Q7 | **changed**: the condition is met. The page names the printed "worst-case bounds" row (69) and maps it to `marginal_bounds()`, a refit (102-105) that `include_refits=True` runs | 69, 96-105 |

### Page 3: `sensitivity.md`

| Q | answer | supporting lines |
| --- | --- | --- |
| Q1 | unchanged | 3-9 |
| Q2 | unchanged; the outputs are now shown on the page's fit. Manager sentence: "a confounder as strong as `W1` could move the estimate at most to between 1.21 and 1.72; that range excludes 0" | 49-85, 97-120, 136-156, 171-188, 203-224 |
| Q3 | unchanged | 3-6 |
| Q4 | unchanged; the omitted-variable condition now reads correctly: a treatment model that is right in large samples, or the bounds are too narrow. The E-value's conversion of a mean difference is approximate | 8-9, 122-127, 153-155, 186-188, 226-236, 288-294 |
| Q5 | `linear_fit` (your fit), `cf_y`/`cf_d`, `covariates=`, the `gamma` grid, the `ConfounderStrengthGrid` values, `benchmark_covariates`, `random_state` set to the fit's seed | 31-48, 98, 137, 204, 250-258, 296-297 |
| Q6 | unchanged, plus "that an E-value has a fixed cutoff" | 8-9, 185, 226, 284-286, 288-292 |
| Q7 | **changed**: accept either fully. The intro says the robustness value and the E-value each answer the question (22-23), and the page now reads both outputs: the robustness value 0.51 (0.48 for the limit), a share of explained variation on both sides, near 0 fragile and near 1 robust (114-120); the E-value 3.4 (3.2 for the interval) on the risk-ratio scale, 1 meaning no confounding needed, no fixed cutoff, links can trade off (166-195) | 22-23, 114-120, 166-195 |

### Page 4: `refutation.md`

| Q | answer | supporting lines |
| --- | --- | --- |
| Q1 | unchanged | 3-13 |
| Q2 | unchanged; the page shows the default report and reads it (placebo mean -0.03, p 0.55; noise shift 0.004 SE; subsample spread ratio 0.87, p 0.48; no pass or fail) | 74-105 |
| Q3 | unchanged | 10-13, 98-101 |
| Q4 | unchanged | 141-151, 146-147, 171-176, 186-188, 217-221, 354-355, 391-396 |
| Q5 | unchanged; add `variables=` and the noise size of the measurement-error test | 25-50, 115-122, 160-166, 192-201, 241-258 |
| Q6 | **changed** (once `accuracy-2.md` finding 1 is fixed): add "that passing the tests shows the standard error accounts for rows that depend on each other". Until the fix, lines 5-6 say the opposite; do not mark a persona down for reading them | 10-13, 98-100, 213-215, 386-387 |
| Q7 | unchanged | 171-182, 289-322 |

### Ledger changes in the round-1 fix commit

| claim | fate at `ff32b0ca0` |
| --- | --- |
| label surfaces, slugs and roadmap ids, derived kinds | K, RA 267-286 (Go deeper "Where the label appears") |
| interval-scale names, `effective_df`, `fold_evaluation` `df` column | K, RA 315-322 |
| `bootstrap_resampling`, refusals of `n_bootstrap`, CTMLE diagnostic, `bca` | K, RA 324-335 |
| few-cluster bootstrap published as diagnostics | K, RA 352-355 |
| "Display aliases are not a serialization format" | S, RA 420-421 "not by parsing the printed name" |
| replayability table | S, RA 489-507, three paragraphs; every cell kept |
| plug-in estimator, F26, `rva`, the refusal keys | K, SE 303-339 (Go deeper) |
| TimeToEvent E-value | K, SE 355-357 |
| planted-confounder anchor, continuous reading, policy-mean artifact, capability check | K, SE 397-428 |
| stress surface "not a ... p-value, ... robustness value" | S, SE 285-286 drops the two words; accept |
| over-time balance | K, AS 353-404 |
| cost classes of guarded DR-TMLE and over-time curves | K, AS 311-318 |
| deferral table, omissions, structural errors | K, AS 320-351 |
| policy rows: "read those rather than the generic positivity function" | X without reason, `accuracy-2.md` finding 10 |
| over-time cap "`(b, 1)`, not `(b, 1 - b)`" | S, the negative dropped (finding 10, nit) |
| calibration Q&A table | S, AS 261-275, two paragraphs; every answer kept |
| placebo level refusal | K, RF 279-287 (round-1 finding 3 text) |

---

## Round 3: revised answers and lines (`6e53f20a9`)

Line numbers are of the pages at `6e53f20a9`. An answer not restated is unchanged in substance from
round 2; only its lines moved. Three answers change, marked **changed**.

### Page 1: `results-assessment.md`

| Q | answer | supporting lines |
| --- | --- | --- |
| Q1 | unchanged | 3-7 |
| Q2 | unchanged in substance. The page now defines the 95% interval (about 95 in 100 such ranges over repeated samples would contain the true effect, in large samples with reasonably accurate models) and writes the manager sentence as "raised the mean score by about 1.5 points, and the data are consistent with an effect between 1.42 and 1.60 points". Accept either phrasing | 41-51 |
| Q3 | unchanged. The case list (yes/no mean, difference of two means, skew-widened t, `att`/`atc` centred) is in Go deeper; the main path keeps "not always estimate plus or minus two standard errors", the yes/no range, the skew widening, the no-interval cases and the band. Accept an answer from the main path alone | 111-127, 339-347, 389-394 |
| Q4 | unchanged (round 2: causal condition, label, cluster floors, a few hundred bootstrap replicates, the coverage study's process and truth). Add, if given, the conditions on the in-sample route: sound for simple linear and logistic models, too narrow with flexible ones | 48-51, 61-67, 83-101, 160-172, 266-272, 377-382 |
| Q5 | **changed**: the bootstrap fence no longer needs `study` or learners. Change `alpha` and `n_bootstrap` in `result.identified_effect.estimate(result.method, ...)`, which refits with the result's own models and settings (also on a loaded result); the file name in `result.save(...)`; in the coverage study, `simulate_data` (rows, covariates, treated share, outcome type), the learners and `cross_fit`, `n_replicates` (several hundred) and the `fit_kwargs` column names | 131-144, 175-187, 217-272 |
| Q6 | unchanged, plus "that the bootstrap reads `supported` on the quickstart fit" (it reads `experimental` on a continuous outcome) | 96-101, 131-132, 160-172, 249-251, 274-280, 412-419 |
| Q7 | unchanged | 412-419 |

### Page 2: `assessment.md`

| Q | answer | supporting lines |
| --- | --- | --- |
| Q1 | unchanged | 3-20 |
| Q2 | unchanged; the page now shows the full default report and reads it: header (8 run, 0 need attention, 8 not run) as the manager summary, the overlap cap at 0.0%, the confounding rows (0.514; E-value 3.52, 3.34), `equations solved` passed, and the `Not run` rows. The fence prints the header block twice (`accuracy-3.md` finding 1); do not mark a persona down for reading it as two reports | 31-135, 137-156 |
| Q3 | unchanged | 129-135, 158-173 |
| Q4 | unchanged (balance ignores unadjusted covariates; calibration slope does not show misspecification or bias, now under Go deeper; weight-load row cannot prove overlap; equations solved does not show the SE is right; no-unmeasured-confounding never checked) | 17-20, 124-127, 300-305, 336-338, 591-594 |
| Q5 | unchanged: `result`, the `arguments` mapping (replace `W1`, `W2`; grid values near your covariates' strengths), `random_state`, the two flags | 178-200 |
| Q6 | **changed**: add "that the E-value or the robustness value has a fixed cutoff for robust enough" (154). The rest unchanged | 17-20, 129-131, 154, 221-230, 336-338 |
| Q7 | unchanged; the page names the printed "worst-case bounds" row (77, 170-173), a refit that `include_refits=True` runs, or `result.sensitivity.marginal_bounds()` directly (note [1], 93) | 77, 89-94, 158-173 |

### Page 3: `sensitivity.md`

| Q | answer | supporting lines |
| --- | --- | --- |
| Q1 | unchanged | 3-9 |
| Q2 | unchanged; the manager sentence is the benchmark comparison, "a confounder as strong as `W1` could move the estimate at most to between 1.21 and 1.72; that range excludes 0", with the robustness value and E-value beside it | 23-29, 96-98, 167-173 |
| Q3 | unchanged | 3-9 |
| Q4 | unchanged; add that the three scales (shares, risk ratios, `gamma` on treatment odds) are not converted into one another | 23-26, 131-144, 167-173, 194-201, 234-241, 305-313 |
| Q5 | unchanged (`linear_fit` with its own settings, `cf_y`/`cf_d`, `covariates=`, `gamma`, the grid, `benchmark_covariates`, `random_state`) | 33-38, 115, 153, 218, 255-263, 316-318 |
| Q6 | unchanged | 7-9, 131-135, 194-201, 234-239, 297-313 |
| Q7 | unchanged (accept the E-value or the robustness value, each with its reading) | 23-24, 137-141, 175-209 |

### Page 4: `refutation.md`

| Q | answer | supporting lines |
| --- | --- | --- |
| Q1 | unchanged | 3-14 |
| Q2 | unchanged; the page now also reads the placebo's `mean std. error / refit SD` 0.660 (no cutoff, 20 refits rough) and the noise `SD of the shifts` 0.073 against an interval about four SE wide | 73-120 |
| Q3 | unchanged in substance. The main path says a `no pass or fail` test is compared by its numbers, not passed (115-120); `report.passed is None` and `bool(report)` raising moved to Go deeper (305-307). Accept either | 11-14, 115-120, 305-307 |
| Q4 | unchanged | 182-195, 213-219, 223-227, 257-261, 326-342, 396-404 |
| Q5 | **changed**: add `effect` and `noise=GaussianNoise(standard_deviation=...)` set near your estimate and leftover spread, and `variables=` with the noise size of the measurement-error test | 25-26, 55, 129, 159-170, 199-211, 229-238, 272-299 |
| Q6 | changed in round 2 and now in force: add "that passing the tests shows the standard error accounts for rows that depend on each other" (7-9) | 7-14, 253-255, 466-471 |
| Q7 | unchanged; main-path summary at 213-219, rule and example in Go deeper | 213-219, 326-369 |

### Ledger changes in the round-2 fix commit

| claim | fate at `6e53f20a9` |
| --- | --- |
| interval cases by scale (yes/no mean, difference, skew t, `att`/`atc`, clusters) | K, RA 339-347 (Go deeper "Which interval each estimate carries") |
| derived and restricted-mean kinds | K, RA 303-310 |
| replay refusal examples (stratified folds, cross-fitted continuous with `q_bounds=None`, C-TMLE on clustered data), the `refit_nuisances` slot, `retarget_cached_nuisances`, `point_replay_refit_configuration` | L, `scope-and-refusals.md:552-553, 613`; the guarded DR-TMLE curve and its reduction-setting refusals L, `validation-methods.md:218-229`. RA 520-529 keeps a plain summary and links both |
| `summary(detail="full")` adds "the description of the study" | S, RA 77-79 names the assumptions and settings only; the real output also prints "Study description". Accept (not a scientific claim) |
| calibration-slope paragraphs, "a correct model can warn too" | K, AS 309-348; the caveat is in the printed finding quoted at 325-329 |
| cost-class execution, retarget list, seed default | K, AS 371-372, 406-418 |
| request/seed record, ambiguous-estimand paragraph | K, AS 232-235, 420-427 |
| policy rows "read those rows, not the generic overlap function"; "`(b, 1)`, not `(b, 1 - b)`" | K, restored, AS 598, 617 |
| `truncation_curve()` summary "the share of units each cap changed" | X without reason (AS 251-253); the printed `capped` column exists. `accuracy-3.md` finding 9 |
| `nu2_estimator` paragraph, benchmark refusals | K, SE 323-339 |
| marginal-bound support paragraph | K, SE 379-390 |
| `passed`/`bool`/`random_state`, `seed_spread` | K, RF 303-313 |
| bias-only rule on a yes/no outcome | K, RF 326-342, with a main-path summary at 213-219 |
| bootstrap stability | K, RF 406-432 |
| dependent-rows claim | removed as false (`accuracy-2.md` finding 1); clusters instruction added, RF 7-9 |
