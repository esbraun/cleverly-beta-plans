# X110 (b)(c)(d): response to review round 2

Fix commit: cleverly-tmle `6e53f20a9` on `claude/project-thread-p970c8` (parent `ff32b0ca0`), local
only. Main-path words (render script, budget 2,000): results-assessment 1,646, assessment 1,837,
sensitivity 1,828, refutation 1,920. All four PASS the gated measures. Renders are in
`/tmp/claude-0/rr3/`. Scratch runs that back the new outputs and readings are in `/tmp/claude-0/rem2/`
(`qs.py`, `full.py`, `sens.py`, `surf.py`, `ref.py`, `plac.py`, `nc.py`, each with output).

Checks: the six documentation test modules (5,833 passed); runtime tests for the four pages (4
passed); `ruff format --check` and `ruff check` clean; `python -m tests.prose` has no unjudged
finding, and `--update` left `tests/prose-report.md` unchanged; `sphinx-build -W --keep-going` exit
0; one colon fence (`sensitivity.md`, Details), closed on its own `:::` line. Renamed or new headings
on assessment, sensitivity and refutation have no inbound links from other files. On
results-assessment only Go deeper headings changed, and none of them had an inbound link.

## Accuracy findings (`accuracy-2.md`)

| # | disposition |
| --- | --- |
| 1 major | Fixed with the reviewer's replacement (`refutation.md` intro). The wording changes "without the design saying so" to "when you have not declared it", because "design" is a library word, and the sentence keeps the link to data and study design. |
| 2 | Fixed on both pages with the reviewer's replacement ("most of the bias ..., when the treatment model is close to right"). |
| 3 | Fixed with the reviewer's replacement in the `influence()` reading. |
| 4 | Fixed: the quickstart fence now ends with its real note, and the notes paragraph reads it. |
| 5 | Fixed with the reviewer's replacement. |
| 6 | Fixed with the reviewer's replacement. The full default report is now shown, so the "does not apply" rows are visible. |
| 7 | Fixed with the reviewer's replacement. |
| 8 | Fixed with the reviewer's text. Bootstrap stability moved under Go deeper ("Stability on bootstrap samples"), now with code, real output, the shift against the SE, and the report note's pointer to `subset`. |
| 9 | Fixed. The fence now bootstraps the quickstart result. Its real output shows `experimental` and note 2. The text says the bootstrap reads `supported` on a yes/no outcome fitted on every row (study link) and `experimental` on a continuous outcome like the quickstart's. |
| 10 | Fixed: "Read those rows, not the generic overlap function." and "not `(b, 1 - b)`" restored. |
| 11 | Fixed ("no theory or study"). |
| 12 | Fixed ("The `unmeasured confounding` and `E-value` rows answer the main question"). |
| 13 | Fixed. The sentence moved into Go deeper "All three numbers on a yes-or-no outcome" and names `dummy_outcome` and `simulated_outcome`. |
| 14 | Fixed with the reviewer's replacement. |

## Persona flags: results-assessment

| flag | disposition |
| --- | --- |
| 1 bootstrap "fit above" (blocking) | Fixed: see accuracy 9. The fence now runs on the quickstart result, and its output is shown. |
| 2 `study` from a result (blocking) | Fixed. `result.identified_effect.estimate(result.method, alpha=0.1, n_bootstrap=20)` refits from the result alone, with its own learners and settings. It also works on a loaded result: in `qs.py`, `load()` then bootstrap gives the same estimate. |
| 3 "row" for the support catalogue (blocking) | Fixed: renamed "support entry" throughout the page, including Go deeper, the table cells and the `row` field gloss. |
| 4 coverage (blocking) | Fixed: defined at the head of the support-label section. |
| 5 band, derived value (blocking) | Fixed: glossed where used ("the band of several estimates described below", "a value computed from other estimates, such as a ratio"). |
| 6 `Out-of-fold predictions: no` (blocking) | Fixed. Fitting on every row is sound for simple linear and logistic models, and it is the only route for a continuous score with no fixed range. With flexible models it can make the interval too narrow, and the summary warns (`in_sample_flexible`, `_point_summary.py:684-694`). The fix is cross-fitting plus the known range (quickstart, on your own data). |
| 7 cap changed no patient | Fixed: "no such note prints here". |
| 8 "the offer" | Fixed: "a care-navigation offer (the treatment)". |
| 9 full-detail settings | Fixed: assumptions, plus "the limits on predicted chances and how many patients reached them" (real full output). |
| 10 "limits" | Fixed: "the conditions the study checked, such as the learners or the smallest number of rows". |
| 11 influence wording | Removed from the main path. |
| 12 stacked qualifiers in intervals | Fixed: the main path now says the interval may be asymmetric and why, and points at the note. The case list moved to Go deeper "Which interval each estimate carries", with every case kept. "Misses" became "more likely to miss the true value". |
| 13 `df` sentence | Fixed: split. The cluster condition moved to Go deeper. |
| 14 "given once", "in sample" | Fixed: "decided once (not at several times)", "fitted on every row". |
| 15 rules, policy densities | Fixed: "the treatment rules, learners and other functions you wrote inline". |
| 16 statuses | Fixed: "support labels, check reports and saved check answers". |
| 17 narration | Fixed: the intro now leads with what `summary()` shows. The "laid out like the one below" sentence is gone. |
| 18 heading forms | Not changed. `#reading-a-summary` has 17 inbound links, 13 of them in stamped notebooks, so renaming it would edit notebooks outside scope. "Read the support label" matches the other imperative headings. |
| 19 replay paragraphs (Go deeper, unreadable) | Fixed: rewritten as one plain paragraph that links the owners, [replay-only unavailability](scope-and-refusals.md) and [truncation stability](validation-methods.md). The ledger cells moved there (fate L): the `refit_nuisances` slot, `retarget_cached_nuisances`, `point_replay_refit_configuration`, the guarded DR-TMLE curve, and the example setups. |
| 20 `my_law` | Renamed `simulate_data`. `dgp=` is the API name and stays. |
| 21 restricted mean | Fixed: glossed, and moved to the new heading "Labels of ratios and other derived estimates". |
| 22 backticks in Go deeper | Partly fixed through the rewrites. The remaining backticks are field names the reader types, under R15. |
| 23 contrast null f(0) | Fixed: a paragraph after the table explains the default null. |
| 24 "X, not Y" | Report count is now 2. Both stay because the contrast is the point ("does not mean the estimate is wrong", "does not replace it"). |
| headings | "What a loaded result can redo" now opens with replay, and the effect-curve paragraph moved last. "Where the label appears" is split, with the derived rules under their own heading. The parent intervals section now says what the bootstrap adds. The cache is named "assessment cache" before "Limit the memory". "Clusters" was kept because of an inbound anchor; the subgroup rule it holds is a cluster rule. |

## Persona flags: assessment

| flag | disposition |
| --- | --- |
| cute opener | Fixed: "a fitted result stores what it takes to check them". |
| "which bias" | Fixed: accuracy 2 condition. |
| header 8/8 vs rows shown (blocking) | Fixed: the full default report is shown, with its notes. |
| cap 0.0% (blocking) | Fixed: the reading says what the cap is, that 0.0% is what you want, and what a large share means. |
| confounding rows 0.514 and E-value (blocking, ×2) | Fixed with a new main-path section, "Read the confounding rows". It gives what each strength measures and the reading (0.514, about half on each side, near 0 fragile and near 1 robust), a risk-ratio definition, 3.52 and 3.34, the conversion caveat, and "an E-value of 1 means no confounding is needed". There is no fixed cutoff; the yardstick is the covariate benchmark (sensitivity owner, `validation-methods.md#e-value`). |
| estimating equation (blocking) | Fixed: "adjusts the outcome model's predictions until their weighted errors average to about zero, one such estimating equation per estimate". |
| retarget before definition (blocking) | Fixed: defined in the Not run reading. |
| narration "three kinds of check" | Removed. The groups remain in Go deeper as the `surface` column. |
| "A skipped row is not a failure" | Kept: it is the accuracy reviewer's text, and the contrast is the point. |
| notes not shown | Fixed (full output). |
| refutation test / passing (blocking) | Fixed: the refutation bullet now says what the tests do, and a reading of the slower checks says what passing looks like and where the table is read (`full.report("refute")`). |
| full call output (blocking) | Fixed. Real rows from the quickstart run (13 run, 3 not run) are shown and read. |
| grid numbers (blocking) | Fixed. The text explains what 0.1 and 0.5 mean (`validation-methods.md:1623-1625`, the surface's own note) and advises choosing values near your recorded covariates' strengths. "Planted confounder" is glossed in the bullet. |
| worst-case bounds (blocking) | Fixed: plain meaning in the bullet. |
| cross-fitting, folds, out-of-fold (blocking) | Fixed: folds glossed where first used. "Out-of-fold" is glossed in the calibration section. |
| `missingness()`, `tipping_gamma()` | Moved to Go deeper "Checks that cost more on some fits". |
| seed detail | Moved to Go deeper "Other single checks". |
| cost belongs to the fit; `capability().execution` | Moved to Go deeper. |
| `ate` spelled out (blocking) | Fixed. |
| "the request" (blocking) | Fixed. The main path says "`next_steps` names the call". The record's `arguments` field (`AssessmentItem.arguments`) is described in Go deeper. |
| stacked qualifiers, cost flag, eligible estimate | Fixed: rewritten in plain words. The details moved to Go deeper. |
| status-contract subsection named without a link | The subsection name now sits in Go deeper beside the existing status-contract link in the main path. |
| "Each row ... is also a call" vs `influence()` | Fixed: "Most rows ..."; `influence()` "is not in the report". |
| `corrections()` guard (blocking) | Fixed: moved to Go deeper "Other single checks", with "guard" glossed. |
| influence terms and verdict (blocking) | Fixed. Each column is glossed from the report's own note. The verdict reads "0.034 is far below 0.125 and the predicted loss is zero, so a few rows do not drive this estimate". |
| eight calls with no output | The main path is cut to four calls. The rest are in Go deeper. |
| balance "in absolute value" | Fixed: accuracy 14. |
| calibration jargon, "review the learner", `nuisance` (blocking ×3) | The section moved under Go deeper, so the main-path flag is cleared. Log-odds, the per-fold intercept, AUC, the largest untruncated inverse weight and `nuisance` are glossed. "Review the learner" now says what to look at: the learner's settings, and `support()` for extreme weights. |
| repeated caveat (calibration) | The restated "A correct model can warn too" was removed, since the printed finding says it. |
| repeated "says nothing about" | Down to one: the slope and bias sentence. Balance now says "ignores covariates you did not adjust for"; the new-rows sentence says "cannot show how the model does on new rows". |
| Go deeper: weight load (unreadable) | Fixed: renamed "How concentrated the weights are in each equation". $H$ is explained as the multiplier built from the treatment model, and "targeted rows" and the Kish load ratio are glossed. The observation-weight reading of $w_i$ was not added, because the owner does not define it. |
| Go deeper: More on rows that did not run (unreadable) | Fixed: `NaturalCourseMean`, incremental fit and the doubly robust $\nu^2$ are glossed, and the one-idea sentence run is joined. |
| "surface" | Kept: it is the column name the reader filters on, and it is defined there. |
| backticked field-name sections | Kept in Go deeper as reference for readers who choose it (R15: names the reader types or finds). |
| headings | "What runs by default and what needs a flag" became "Run the slower checks before you report". "Rows that did not run" became "What each status means". The new "Read the confounding rows" covers the missing landmark. "Cost classes by fit" became "Checks that cost more on some fits". "The outcome and treatment model report" became "The model report on other fits". "Run every check at once" was kept because it has one inbound link from the quickstart; its body now reads the report row by row. |

## Persona flags: sensitivity

| flag | disposition |
| --- | --- |
| risk ratio undefined | Fixed: defined in the intro list, and read in the E-value section. |
| "the first two" | Fixed: "The robustness value and the E-value each answer ...". |
| which to report | Fixed. The intro relates the three scales, which the package does not convert into one another. It recommends the benchmark comparison as the manager sentence, with the robustness value and E-value beside it. |
| estimate not printed (blocking) | Fixed: the fence prints `effect 1.463, 95% CI [1.338, 1.588]` (real). |
| `cross_fit=False` etc. (blocking) | Fixed. The setting is required for a continuous outcome with no fixed range (quickstart), and the text says to keep your own fit's settings. |
| 0.509 before strength defined (blocking) | Fixed: a reading under the report says what it means, and the next section defines it. |
| "reads what the fit stored" (blocking) | Fixed: "needs no new model fit". |
| narration of the two done rows | Fixed (nit 12, plus the answer itself). |
| combined report sent away | Removed from the main path. |
| `cf_d` definition (blocking) | Fixed: "how much knowing the confounder would sharpen the prediction of who got the treatment, which would make the weights larger ... at 0.05 the average squared weight would be about 5% larger (1 / (1 - 0.05) times)". This follows `cf_d = 1 - nu_short^2/nu^2`, the bound's note that accuracy-2 verified. |
| values to try (blocking) | Fixed: there is no standard strength; try a recorded covariate's strengths, and the robustness value needs no choice. |
| one-sided | Fixed. |
| `nu2_estimator` paragraph, doubly robust, treatment learner (blocking) | Moved to Go deeper "The weight term of the bound", with "doubly robust" and "treatment learner" glossed. The large-sample condition stays on the main path, twice, as round 1 had it. |
| "as strong as W1" both sides | Fixed. |
| refusal paragraph | Moved to Go deeper (same section). |
| E-value risk-ratio column, cutoff, descriptive (blocking ×3) | Fixed. The column is the effect converted to a risk ratio. There is no cutoff; judge it against your recorded covariates. A descriptive limit prints a note (`_summaries.py:941`), and this example prints none. |
| repeated "descriptive" | The two cases are different analyses, each stated once. |
| `evalue.plot()` not shown | Not changed: the plot is described in words, and the plots tutorial draws it. |
| "the bound's own doubly robust estimate" (blocking) | The main path now says "the bound's own estimate". The doubly robust gloss is in Go deeper. |
| "licenses" (blocking) | It is printed output. The reading now says in plain words what to report ("no simulation study backs it for this fit"). |
| restated warning | Merged into one reporting sentence. |
| support paragraph: TMLE, DRTMLE, CTMLE, arms | Moved to Go deeper "Which fits the worst-case bounds cover", with every claim kept and each term glossed. |
| gamma vs RV vs E-value | Fixed (intro). |
| association table unlabeled (blocking) | Fixed: the real output now carries its section titles (Movement, Associations, Observed covariates on the same scale). |
| grid below the benchmark (blocking) | Fixed: widen the grid to reach `W1`, with an example and its cost. |
| mislabelling reading (blocking) | Fixed. Cells 4 and 7 carry no outcome strength and so no confounding path, yet move the estimate by up to -0.22. The treatment-axis movements on this fit measure mislabelling, not a confounder's bias (surface note 2; validation-methods 1610-1625). |
| folds (blocking) | Fixed: glossed, and qualified to cross-fitted fits. |
| movement, displacement, calibration | The variables were renamed (`w1_strength`, `covariate_strengths`). `displacement` is the frame column and is named once as such. |
| "X, not Y" | Count is now 2. Both stay because the contrast is the point. |
| abstract vocabulary in Go deeper | Main-path "stress surface" link text became "how the confounder is planted". In Go deeper, "law" was replaced. "The anchor" stays because it is defined where it appears. |
| Go deeper: missing outcomes (unreadable) | Fixed. Arms, `ey_obs`, regime parameters, MSM, the incremental fit's joint adjustment, the per-arm outcome-adaptive CTMLE and `nuisance.tilt_missingness` are glossed in place, with every claim kept. |
| Go deeper: provenance quote (unreadable) | Fixed: the quote is introduced as the package's own words for the requirement just stated. |
| long table cells | Kept: the reference table is in Go deeper and compares fits across the same columns. |
| headings | "How strong would a missing confounder have to be?" became "How far could a missing confounder move the estimate?". "E-value" became "The E-value: link strength that explains the effect away". "Sensitivity rows in the combined report" became "Other methods and the combined report". The manager sentence is now announced in the intro. |

## Persona flags: refutation

| flag | disposition |
| --- | --- |
| 1 coverage (blocking) | Fixed: defined in the intro. |
| 2 `cross_fit=False` | Fixed (continuous outcome with no range; keep your own settings). |
| 3 "summary" | Fixed: "the fit's summary". |
| 4 placebo "code path" | Fixed: "checks that the software returns no effect when there is none; it says nothing about confounding in your data". |
| 5 "today", seed spread | "Today" removed. `seed_spread` and the folds aside moved to Go deeper "Use the report in code". |
| 6 0.660 and 0.073 unread (blocking) | Fixed. Each row now has a reading. The 0.660 row has no p-value or cutoff, and 20 refits are rough; on this fit 200 refits give 0.93 (`plac.py`). The 0.073 row is the spread of the shifts, in SE units, set against the interval's width of about four SE. |
| 7 1.286 is the estimate (blocking) | Fixed: the output now shows the header `Estimate tested: ate = 1.2864`, and the prose says so. |
| 8 restated output, no conclusion | Fixed: "All three tests look healthy" leads, then one bullet per test. |
| 9 how far is far (blocking) | Fixed for the noise column (SE yardstick). The placebo and subset rules keep their p-values. |
| 10 `passed`/`bool` plumbing | Moved to Go deeper "Use the report in code". |
| 11 effect size, "process", "adjustment" (blocking) | Fixed. The example's 0.5 is half the default noise SD of 1 (`GaussianAdjustmentOutcome` docstring). To mimic your data, set `effect` near your estimate and `noise=GaussianNoise(...)` near your spread. The covariate term is glossed. "Process" became "simulated outcome" throughout. |
| 12 "honest" | Fixed: replaced by the three properties it means. |
| 13 `EquivalenceBands`, `family` | Fixed: glossed. |
| 14 TMLE (blocking) | Fixed: defined in the example-fit paragraph. |
| 15 `q_bounds` (blocking) | Fixed. You pass it when you fit; `result.method.targeting.q_bounds` shows yours, and `None` means none (checked on the page's fit). |
| 16 arm, target, link (blocking) | Fixed. The main path keeps one plain sentence and a link. The rule moved to Go deeper "All three numbers on a yes-or-no outcome", with "arm" and "logit link" glossed and "target" replaced by "estimate". |
| 17 truncated control output | Fixed: real output shown in full, without notes. |
| 18 survival terms | Fixed: "a fit of the time to an event (survival or competing risks)". |
| 19 bootstrap stability empty (blocking) | Fixed: moved to Go deeper with code, real output and a reading (see accuracy 8). |
| 20 measurement error (blocking) | Fixed. The fence prints the summary, and the real row is shown. The reading says why the estimate drifts (the report's note), that there is no pass or fail, and gives a yardstick: a 0.02 drift against an interval of 1.03 to 1.54. |
| 21 "for you to judge" | Removed everywhere. |
| 22 plan output, opaque phrase | Fixed: the real table is shown, and the phrase is rewritten. |
| 23 combined-report deferral (Go deeper, unreadable) | Fixed: plain sentence. |
| 24 generated-outcome table row 1 (Go deeper, unreadable) | Fixed: terms glossed in the cell. |
| 25 future-treatment node | Kept: optional, and the condition is stated. |
| 26 "refutation operations" links | Three remain on the main path. The Go deeper links stay because each carries a refusal claim (unlinked-claim rule). |
| 27 "X, not Y" | The count is 1, and it is kept because it is the point of the page. |
| 28 "reading(s)" noun | Replaced with "numbers", or by naming the thing. "Reading" survives only as a column header of the printed output. |
| headings | The page now opens with "The example fit" before "Run the default checks". "Which outcome to declare" became "Which simulated outcome fits your data". "Check stability on bootstrap samples" moved to Go deeper as "Stability on bootstrap samples". "Count the refits first" became "Count the refits before a long test" and moved before the expensive tests. "Check for hidden bias with a control outcome" became "Test a control outcome the treatment cannot affect". "All three readings ..." became "All three numbers on a yes-or-no outcome". In-page links were updated, and there are no inbound links from other files. |

## Ledger notes

No claim was dropped. Claims moved by this commit:

- Results-assessment:
  - The interval cases moved to "Which interval each estimate carries" (K).
  - The derived and restricted-mean kinds moved to "Labels of ratios and other derived estimates" (K).
  - The replayability specifics moved to `scope-and-refusals.md#replay-only-unavailability` and `validation-methods.md#truncation-stability` (L).
- Assessment:
  - Calibration-slope paragraphs: moved to Go deeper (K). The restated "a correct model can warn too" remains in the printed finding.
  - Cost-class execution, the retarget list and the seed default: moved to Go deeper (K).
  - The request and seed record and the ambiguous-estimand paragraph: moved to "More on rows that did not run" (K).
  - "Read those rows, not the generic overlap function" and "not `(b, 1 - b)`": restored (accuracy 10).
- Sensitivity:
  - The `nu2_estimator` paragraph and the benchmark refusals moved to "The weight term of the bound" (K).
  - The marginal-bound support paragraph moved to "Which fits the worst-case bounds cover" (K).
- Refutation:
  - The `passed`/`bool`/`random_state` paragraph and `seed_spread` moved to "Use the report in code" (K).
  - The bias-only rule moved to "All three numbers on a yes-or-no outcome" (K, with a one-sentence main-path summary).
  - Bootstrap stability moved to Go deeper (K).
  - The dependent-rows claim was removed as false (accuracy 1), and the clusters instruction was added.
