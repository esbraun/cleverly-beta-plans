# X21 plan review, rev3.5 (delta review)

Reviewer: opus, 2026-10-08. Scope: the Rev3.5 changelog, "User decision (2026-10-08): plug-in
diagnostics", "Orchestrator decisions (rev3.4 review)", and every rev3.5 hunk against
`_x21_plan_rev34.md`. The repo was read at `origin/main` `572501b8`:

- `src/cleverly/_inference_status.py` (whole file);
- `tests/unit/test_inference_status_registry.py` (whole file);
- `src/cleverly/inference/results.py:103-150` (`inference_status`, `reported_status`);
- `estimators/base.py:815-830`, `estimators/tmle.py:720-750, 1585-1600, 3505-3515`;
- `estimators/drtmle.py:579-610`, `sensitivity/evalue.py:405-435`, `data/weighting.py:115-130, 655-670`;
- `docs/technical-reference/inference.md:80-110`;
- `tests/studies/evidence/{schema,property_verdicts,properties,descriptions}.py` (the rows cited);
- `tests/studies/evidence/registry.py:35-60`, `tests/unit/test_method_evidence.py:455-500, 905-990`.

No probe was run. The numbers in section 4 are closed-form normal approximations.

## 1. Rev3.4 findings

| # | status | note |
| --- | --- | --- |
| B1 | **resolved** | The rule is per fit, from configuration and prepared data (2.5 "Per fit", 1.1, 2.8, W18 (d)). Section 3 checks it against main |
| B2 (a)-(c) | **resolved** | The reason has both required strings and "X36 in docs/roadmap.md". The assessment note has "X36 in the roadmap". E1 adds the `inference.md` row in precedence order. E2 uses the `### X36. ` heading. Section 2 walks the test. One residue: the test's own `PRECEDENCE` tuple must be edited (N3) |
| B2 (d) | resolved | 2.5 and W18 say that `std_error`, `ci` and `pvalue` raise `CapabilityError` with the reason |
| B2 (e) | resolved by the user decision | The plug-in fields stay. The reason says that they are not valid inference here. See N6 for the precision of that sentence |
| B2-f | resolved by the user decision | The label is `estimated-mechanism se`, in the siblings' form. Residue: `StatusRecord.summary_note()` appends 'The "estimated-mechanism se" column above is that diagnostic'. The new reason never uses the word "diagnostic", so "that diagnostic" has no referent (N6) |
| X3 (a) | resolved | `root_n_points` has no `reported_se` row and reads no coverage or SE ratio. Section 5 checks it |
| X3 (b) | **partly resolved** | The plan says that estimated rows record the plug-in fields "only under their plug-in names". That conflicts with the shared row schema (N1) |
| X3 (c) | resolved | `AdaptiveIPTWFit` stores `plugin_std_error` |
| X4 (a)-(d) | resolved | Item 2 covers every `bias_equivalent` reader. `b` uses the true SD (VL1: -0.697 is the true-SD value, consistent with the rev3.4 review). The first-order term is a cross-check only. `R_LADDER` is split from the necessity rows, and a necessity row takes its cell's R |
| X5 | resolved | `R_VL = 1,200`. The finite-n prediction of about 1.09 is quoted. The budget counts 2 x 1,200 VL1 fits |
| m1 | resolved, with residues (N7) | The generalized reason keeps the DR-TMLE remedy "guard=() fits the ordinary TMLE" |
| m2 | resolved | R2b, the 1.2 objection row and the references edit cite WP302 only |
| m3 | **inconsistent** | `N_MA_CF = 6,500` gives 1.04 (review Part C). The declared fallback needs 1.05 and selects 7,000 (N5) |
| m4, m5, m6, m8 | resolved | m6: the budget arithmetic reproduces 22,900 Python fits, 17,100 R calls, and 4.3 to 19.0 CPU-hours |
| m7 | resolved | 2.2, Q5, the N2 list, and the 2.7 ScoreCheck row are fixed. I did not open the band-probe docstring |
| o1 | **declared, but the band does not do its job** | See section 4 and N2 |

## 2. Registry test, line by line

The record is the rev3.5 text in 2.5. The new member is inserted after `generated_design_plugin`.

| test | result |
| --- | --- |
| `test_every_non_inferential_member_has_one_record` | passes once the Literal and the table both gain the member (2.5) |
| `test_influence_curve_has_no_record`, `test_the_documented_names_are_the_leaf_objects`, `test_the_table_is_read_only` | unaffected |
| `test_every_text_is_present` | passes. All six fields are non-empty with no outer whitespace |
| `test_the_reason_is_whole_sentences` | passes. The reason opens "An" and ends with "." |
| `test_the_reason_withholds_all_three_accessors` | passes. The reason contains "no confidence interval, no p-value and no standard error" and "plugin_std_error and plugin_interval" |
| `test_the_reason_names_its_roadmap_item_and_the_anchor_exists` | passes when E2's heading lands in the same change. The reason has "X36 in docs/roadmap.md", and the note has "X36 in the roadmap". `### X36. Projected ...` matches `^#{2,4} X36\. ` |
| `test_the_summary_labels_are_distinct` | passes. `estimated-mechanism se` is distinct and is not `std_err`, `se` or `standard error` |
| `test_the_diagnostic_nouns_are_distinct` | passes. `estimated-mechanism plug-in diagnostic` is distinct |
| `test_the_page_lists_every_member_once`, `..._in_precedence_order`, `test_each_row_shows_the_label_and_the_reopen_item_of_its_record` | pass with the E1 row. The first cell is `` `"estimated_mechanism_plugin"` ``, the row follows `generated_design_plugin`, and the row contains `` `estimated-mechanism se` `` and `[X36](` |
| `test_the_order_is_pinned` | **fails as written.** It asserts `tuple(NON_INFERENTIAL) == PRECEDENCE`, and the test file writes `PRECEDENCE` out with four members. The test must gain the fifth member in third place, and its comment must change (N3). 1.3 says the test "passes unchanged", and 2.5 says the texts pass the test "as written on main". The first claim is false. 3.4 l. 771 ("gains the new member and record") is the correct statement |
| `test_every_pair_resolves_to_the_earlier_status`, `test_no_non_inferential_status_resolves_to_influence_curve`, `test_an_unknown_status_is_refused`, `test_the_resolution_reads_the_table_order` | pass. They read the table, not the names |
| `TestTheFewClusterThreshold`, including `test_no_count_is_written_by_hand_in_the_module` | pass. The new reason and the generalized `estimated_weight_plugin` reason contain no standalone `10` or `40` ("WP302" and "2012" do not match `\b10\b` or `\b40\b`) |

No other file enumerates the statuses (`git grep` for the member names and for "four statuses").

## 3. Per-fit status (B1) against the shipped code

Implementable. `AdaptiveIPTW(TMLE)` (2.1) overrides `_inference_status(self, data)`, as
`DRTMLE` does (`drtmle.py:579-610`). `TMLE._retarget_detailed` stamps that one status on every
estimate (`tmle.py:3514`), so `reported_status` never sees a mix and never raises. The hook
reads only `self` and the prepared data. The key set comes from the configuration, and the
known `g` and `delta` come from the data, so the rule reads no fitted quantity, as
`inference.md` requires. The band gate at `tmle.py:1591-1595` then skips the band on a
non-inferential fit (W18 (e)). `contrast()` sees one status. The E-value refuses fit-wide
(`evalue.py:425-430`).

| configuration | plan's status | correct? |
| --- | --- | --- |
| all keys H2 (known `g`, complete data), unweighted, unclustered | `influence_curve` | yes |
| any estimated key (estimated `g`, composite, S10, `treatment_adjustment=`) | `estimated_mechanism_plugin` | yes |
| complete-data `ey_obs` beside an estimated key | `estimated_mechanism_plugin`, so `ey_obs` raises | yes. This is the orchestrator's rule, and W18 (d) is its witness |
| `ey_obs` only, complete data | `influence_curve` | yes |
| H2 keys plus `ey_obs`, `par` or `paf` | `influence_curve` | yes. Every key is H2 |
| estimated `g` and estimated weights | `estimated_mechanism_plugin` by precedence | yes (W18 (f)) |
| known `g` and varying weights declared estimated | `estimated_weight_plugin` | yes, by the m1 choice that the orchestrator allowed (W18 (i)). The hook must read `data.declares_estimated_weights`, as DRTMLE does, so that constant weights keep the interval. 2.5 says only `weights_estimated=True` (N7) |
| H2 fit with fewer than 10 clusters | `few_cluster_plugin` through `super()._inference_status` | yes |
| estimated key and few clusters | `estimated_mechanism_plugin` | yes, by precedence |
| `ey_obs` only, with weights declared estimated | not stated | **unspecified.** `ey_obs` reads no `Qr`, so the m1 argument does not reach it. TMLE keeps `influence_curve` there. State it (N7) |

## 4. The chance-red reading (o1)

**Legitimate, and not gaming.** The rule routes a red row to `reporting`. It never turns a red
row into a pass. It requires a diagnosis that finds no defect. It is declared before D3. It
changes no margin, no R and no law. This matches AGENT-BRIEF ("Finite-sample reds with no defect
still go to `reporting` with an owner, declared before the repeat") and the red-cell table in
`method-benchmarking.md` l. 249-260.

**But the band almost coincides with the pass region, so it labels most chance reds "defect
suspected".** The positive rule passes when the 99% interval of the SE ratio lies in
[0.93, 1.07] and the coverage interval lies in [0.92, 0.98] (`registry.py:55, 59`;
`property_verdicts.py:939-943`).

| quantity at `R_CAL = 2,000` (true ratio 1, coverage 0.95) | value |
| --- | --- |
| SD of the SE ratio, `1/sqrt(2R)` | 0.0158 |
| 99% half-width, `2.576 x 0.0158` | 0.041 |
| point ratio needed to pass, `|r - 1| <= 0.07 - 0.041` | within 0.029 of 1, that is [0.971, 1.029]. This reproduces P(pass) = 0.94 |
| point coverage needed to pass, `|c - 0.95| <= 0.03 - 2.576 x 0.0049` | within 0.017 of 0.95, that is [0.933, 0.967] |
| P(red through the ratio) | 0.064 |
| P(red through the ratio, and the point ratio inside o1's [0.97, 1.03]) | about 0.006, one red in ten |
| P(red through coverage) | about 0.0003 |

So a red row almost always has a point ratio outside [0.97, 1.03], and o1 sends about nine of
every ten chance reds to "defect suspected". Of the about 2 expected chance reds, about 1.8 are
mislabelled. A finite-sample shortfall such as the verifier's known-`g` ratios of 0.975 and 0.978
makes this worse. The band is safe but does not do its job. It also invites a reading after the
verdict, which is the outcome o1 was declared to prevent.

Fix (N2): declare the finite-sample band from the sampling law at the declared R. Use the
statement "the 99% interval of the SE ratio contains 1, and the coverage interval contains 0.95
or lies inside its band", with no defect found. At R = 2,000 that is a point ratio within about
0.041 of 1. The design test computes it from `R_CAL`. The row stays red and goes to `reporting`
with an owner. Rename "defect suspected" so that it routes under the general rule (l. 954-957):
diagnose, fix any defect and re-run under a fresh declaration, and otherwise go to `reporting`.
An unfixed defect must not end as an owner row (AGENT-BRIEF l. 16).

## 5. New blockers from rev3.5

None. `root_n_points` and the other changes add no blocker. They add two majors and five minors.

`root_n_points`:

- The positive sizes read only `bias_equivalent`, and the shipped `fitted_rate_row`
  (`property_verdicts.py:408`) fits a slope on `statistic="spread"` from the ladder's rows. No SE
  is read. Correct.
- The slope row is powered at `R_LADDER = 400`. The SD of the log SD per rung is about 0.035,
  the slope SD over n = 500, 1,500 and 4,500 is about 0.023, and the 99% half-width is about
  0.059. That is well inside the shipped `ROOT_N_SLOPE_MARGIN` of 0.125, and -0.25 is excluded.
  P(pass) is about 1. Item 4 ("every verdict row") should list this row (nit).
- The plan does not say what the slope row publishes as. Use `property_name="root_n_rate"` and
  cell `empirical_sd` only, with the shipped `_rate_row` verdict lambda. The existing description
  key `("root_n_rate", "empirical_sd")` then applies.
- The shared `property_role` makes the smallest `root_n_and_efficiency` rung a control
  (`properties.py:140`). A new family name avoids that rule, which matches "positive per size by
  item 2". Say so, so that nobody reuses the shipped name.

## 6. Findings

| # | severity | location | finding | remediation |
| --- | --- | --- | --- | --- |
| N1 | major (text) | 3.5 "Rev3.5 (X3)" paragraph; changelog X3 | Estimated rows "record the plug-in fields only under their plug-in names (`plugin_std_err`, ...)". Replicate rows use the shared `schema.REPLICATE_COLUMNS` (`std_error`, `ci_lower`, `ci_upper`, `covered`). `reported_inference` fills those columns from `plugin_std_error` and `plugin_interval` for every status. Its docstring says "The row schema does not move", and `regenerate.py:390-393` selects exactly those columns. A study cannot rename them without changing every study's contract | State the shipped precedent of the selector rows. The rows keep the shared columns, which hold the plug-in diagnostic. The evidence page says so for every estimated-mechanism row. No verdict outside `spread/parametric_q_ne_qr` reads `std_error`, `covered` or the summary's coverage and SE-ratio columns |
| N2 | major (text; before D3; orchestrator to confirm) | 3.5 item 4 "Declared reading for chance reds" | The o1 band [0.97, 1.03] x [0.93, 0.97] is nearly the pass region at `R_CAL = 2,000`. About 90% of chance reds fall outside it (section 4) | Use the band of section 4: the ratio interval contains 1, and coverage is consistent with 0.95. The design test computes it. Route "defect suspected" through diagnose, then fix or report |
| N3 | minor | 1.3 l. 234; 2.5 "as written on main" | `test_the_order_is_pinned` compares the table with the test file's own four-member `PRECEDENCE`. The test must be edited, so "passes unchanged" is false | Say that the test's `PRECEDENCE` gains `"estimated_mechanism_plugin"` in third place, and that its comment names AdaptiveIPTW. Keep "the record texts pass the test's other assertions as written" |
| N4 | minor | 3.5 cells; 4 checklist | `test_method_evidence.py:469-475` refuses a family that is not in `BIAS_GATED_PROPERTIES`, `ENDPOINT_GATED_PROPERTIES` or `DIAGNOSTIC_PROPERTIES`. `bias` and `spread` (from rev3.4) and `root_n_points` are in none of them. A `DIAGNOSTIC_PROPERTIES` family must publish role `diagnostic`, `passed` true and a coverage interval on every row, so the spread cell's gated `bias_equivalent` companion cannot share its family. Item 2's "reporting" role has no framework role. The new family and cell names need `descriptions.py` entries | Classify `bias` and `root_n_points` as bias-gated, and `spread` as diagnostic. Put the companion in a bias-gated family. Map "reporting" to a framework role (a positive role with a pre-routed red, or `diagnostic`). List `test_method_evidence.py` and the description keys in the checklist |
| N5 | minor | 3.5 item 5; `N_MA_CF` | 6,500 gives 1.04 (Part C), below the declared fallback threshold of 1.05. If the item checks 1.05, it selects 7,000 (about 1.08) | Declare `N_MA_CF = 7,000`, or make the item's threshold 1.0 and keep 6,500. The budget changes by under 0.1 CPU-hour |
| N6 | minor | 2.5 `reason` | (i) "It vanishes **only** when ..." overclaims. The term is zero whenever `g_n - g_0` is orthogonal to `(Q_0 - Qr_0)/g_0`, and the two named cases are sufficient conditions. Rev3.4 said "vanishes when". (ii) "too wide under a parametric mechanism" and "biased at first order under a learner whose error is not a function of the true g" both hold only when `Q_0 != Qr_0`. Under H1 the plug-in interval is valid, and the spread cell's own reading carries that qualifier. (iii) `summary_note()` refers to "that diagnostic", which the reason never names | (i) Use "It vanishes when". (ii) Use "it can be too wide ..., and ... the estimate it is centred on can be biased at first order", or add "when the outcome regression is not a function of the true g". (iii) Use "remains as a diagnostic under plugin_std_error and plugin_interval". All three registry strings stay intact |
| N7 | minor | 2.5 m1 bullet; E1 | (a) The generalized `estimated_weight_plugin` reason keeps "guard=() fits the ordinary TMLE ...". That remedy is printed on an AdaptiveIPTW refusal, and AdaptiveIPTW has no `guard`. (b) `data/weighting.py:126` and the `weights_estimated` note at l. 660-667 name only DRTMLE. The `inference.md` `few_cluster_plugin` row names only TMLE and DRTMLE. (c) The hook must read `data.declares_estimated_weights`. (d) Routing of an `ey_obs`-only fit with weights declared estimated is not stated | (a) Scope the sentence to DR-TMLE, and give the AdaptiveIPTW remedy (unweighted or fixed weights). (b) Add both texts and the row to E1. (c) Name the property in 2.5. (d) State the status and add it to W18 |

## 7. Verdict

**Ready for implementation.** No blocker remains. B1 is implementable through the shipped
`_inference_status` hook and stamping. It is correct for every combination the plan supports,
apart from one unstated case (N7 d). B2 meets the registry test, apart from the test's own
`PRECEDENCE` edit (N3).

N1 to N7 are text edits and need no new decision. Two conditions apply:

- Fold N1 and N3 into the plan before step A1.
- Fold N2, N4 and N5 into the plan before the declaration commit. The orchestrator should confirm
  the N2 band, because it is a declared reading.
