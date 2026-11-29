# Fix-7 plan review 2 (rev 2)

**Verdict: amend then implement.**

Plans commit read: `bf35166` (`rows/Fix-7/plan.md` rev 2; rev 1 at `0e055c2`). Code: cleverly-tmle
`305c37c`. Scope: the fixes in the rev-1 review's remediation table and what they touched.
Unchanged work was not re-reviewed.

Counts: **0 blockers, 3 major, 5 minor, 3 nits.**

All commands ran from `/home/user/cleverly-tmle` with `PYTHONPATH=. .venv/bin/python`. The scratch
scripts were in `/tmp/claude-0/fix7-review2/` and were deleted after the review. Their essential
lines are given with each finding.

## Previous findings

| # | rev-1 finding | fix | verdict |
| --- | --- | --- | --- |
| 1 | bias family cannot reach 0.95 at `R_BIAS` 1,200 (ladder on `R_LADDER`) | members declared, `R_LADDER` 1,400, design test asserts the declared family | **fixed**. 77 rows 0.9968 at 1,200 and 0.9843 at 1,000; 80 rows 0.9507 at `R_LADDER` 1,200 and 0.9767 at 1,400. The family as declared, with displacements and slope, reads 0.9615, not 0.977 (new finding 4) |
| 2 | Part B sized unconditionally; wrong gaming defence | R = 3,600 conditional on the prefix; defence on the power rule and `b_inf` | fixed. The table matches rev-1 A3. "stricter, not easier" is gone |
| 3 | crossfit hook refuses the Hájek primary rows | hook checks rewritten, mutation test | fixed. `std_error == hajek_std_error`, `native == ht`, HT ≠ Hájek witness. `row_for` also builds the ATE rows (`run_study.R:141-145`), so one change covers them. The mutation can fail because native = HT ≠ Hájek |
| 4 | red cells in regenerated studies not declared before the run | readings table in section 5 | fixed. Two numbers in it are off (new findings 2 and 5) |
| 5 | band-rerun bookkeeping | `REGENERATED` entries, `test_band_rerun.py:130-131` | fixed (`band_rerun.py:202`; the test asserts `not regenerated("adaptive-iptw")` at `:131`) |
| 6 | Part E contradicts the `pending_reference` comment | clear `pending_reference` per the comment | **partly**. Clearing is right, but "sets `comparison` to the pairing study" cannot be done in code, and the dependants are missing (new finding 1) |
| 7 | Part E bias defence | conjunction, second look, disjoint diagnostic, guide rule in a separate PR | fixed. The two-look bound is right (see below). The `ate__rate` arithmetic carried over from the rev-1 review is wrong (new finding 5) |
| 8 | Part D closes X82 without the SDR recheck | S1 SE-ratio diagnostic, defect suspect if it excludes 1 | fixed for S1. The `refuter-sampled` row, whose prefix interval already excludes 1, is left as "descriptive" (new finding 3) |
| 9 | Part A label is the cell name | separate seed-suffix field, label kept, probe rerun | fixed |
| 10 | fixed-weights pin missing | listed, frozen constant | fixed (`test_rm18_fixed_weights_diagnostic.py:36-46` in section 3) |
| 11 | `R_CAL` open, rule misnamed, primary grows | 3,600, per-arm-at-target fallback named, primary declared | **partly**. 3,600 gives 0.9767 by the computation named. The fallback rule has a second clause the plan does not apply (new finding 2) |
| 12 | docs list misses pages | `evidence.md:524`, docstring | fixed (the docstring is at `canonical_stochastic_categorical_ltmle.py:42-50`; the plan's `:43-49` covers it) |
| 13 | Part C re-analyses known draws | BD-P2 named as evidence, harness SE stated | fixed |
| 14 | two owners narrowed, not closed; "21 cells" | intro rewritten | fixed. The count "15" is loose (nit 10) |
| 15 | clustered calibration cell wording | "equivalent within 7%" | fixed. See finding 2 for its pass probability |
| 16 | type-I pairing | stated | fixed |

## New claims checked with no finding

- **`RM18-boundary` placement.** `red_cells.CLAIMS["RM18-boundary"]` has eight keys:
  `root_n_and_efficiency/n_500` (`canonical-multi-arm-ctmle-selector`),
  `double_robust_contraction/treatment_correct_n1500` (`canonical-drtmle`), three cells of
  `canonical-multi-arm-drtmle`, `double_robustness/static__both_wrong` and the two paired rows of
  `weighted-ltmle-crossfit`. So five non-paired cells sit in three studies that are not
  regenerated, and one sits in the crossfit study. This matches the plan's lines 39-42 and the
  roadmap row at line 589.
- **Readings that cannot move under part C.** `double_robustness/static__both_wrong` and
  `RM18-fixed-weights`' `interval_calibration/static__correctly_specified` are property cells.
  `weighted_ltmle_crossfit_properties.py` (43 lines) builds them through
  `weighted_longitudinal_properties_common.py`, which fits only `cleverly`. Neither module
  mentions `lmtp`, `std_error` or the reference results. Its `REFERENCE = "never"` (`:55`) is a
  regimen, not the comparator. The R runner and the hook feed only the paired rows and
  `reference-inference.csv.gz`. Both "unchanged" readings are right, up to stack rounding. Part B's
  per-record override leaves the crossfit payloads unchanged, whichever PR merges first.
- **Two-look inflation (Part E).** The bias leg passes when the 99% interval lies inside ±0.25.
  At the margin, one look passes falsely with probability of about 0.005. With the prefix kept,
  the procedure "pass at look 1, else at look 2" passes falsely with probability
  ≤ P(look 1) + P(look 2) ≈ 0.01. This union bound holds under any correlation between the looks,
  so "at most about doubles, to about 0.01" is right per cell. Finding 7 covers the parts that do
  not state it.
- **Recomputed numbers.**
  - Calibration family at `R_CAL` 3,600: 0.9767 over 31 cells (30 `interval_calibration` and 1
    `simultaneous_coverage`). It reads 0.132 at 2,000, 0.926 at 3,200 and 0.993 at 4,000.
  - Part D at a true coverage of 0.94, conditional on the prefixes, with k* = 925 of 1,000: per row
    eos 0.9376, surv 0.9909, binom 0.9981, gauss 0.9870, band 0.9957, sampled 0.9995. The family
    is 0.9110 (0.9109 with the bias and SE legs). At 0.95 the family is 0.9974.
  - Part E, `composite_l3` given its prefix: (400 × -0.153 + 800 × -0.011) / 1,200 = -0.058, half
    width 2.576 / √1,200 = 0.074. Verified.

## New findings

### 1. Major: Part E's comparator change cannot "set `comparison` to the pairing study", and it misses dependants

Evidence:

- `StudyRecord.comparison` is `Literal["matching implementation", "different estimator", "related
  target"] | None` (`tests/studies/evidence/registry.py:161-163`). `__post_init__` requires
  `comparison` to be set **exactly when** `reference` or `pending_reference` is set
  (`registry.py:359-365`). So clearing `pending_reference` while `reference` stays `None` forces
  `comparison=None`. That is what the module comment's "clears pending_reference and comparison"
  (`canonical_adaptive_iptw.py:64`) means. No field holds a pairing study.
- `failure_bound={IMPLEMENTATION: ..., PENDING_REFERENCE: ...}` (`canonical_adaptive_iptw.py`,
  STUDY) raises "failure_bound names undeclared implementations" once `drtmle` is neither the
  reference nor pending (`registry.py:443-447`).
- `tests/studies/evidence/navigation.py:56` maps
  `PAIRED_ELSEWHERE = {"adaptive-iptw": "adaptive-iptw-pairing"}`. The navigation test
  `tests/unit/test_method_evidence.py:4450-4462` asserts `study.pending_reference is not None` for
  each entry, so it fails after the change. The pending-comparators table (`navigation.py:180-200`,
  built only from records with a `pending_reference`) then drops the row that says the comparison
  "ran in the adaptive-iptw-pairing study". That is the reader's current pointer to the pairing
  evidence.
- None of `navigation.py`, `test_method_evidence.py` or the `failure_bound` edit is in section 3.

Remediation:

- State the record change exactly: `pending_reference=None`, `pending_reason` removed,
  `comparison=None`, and `failure_bound` reduced to `{IMPLEMENTATION: FAILURE_BOUND}`. With these,
  `comparator_state` reads `"none"`.
- Remove the `PAIRED_ELSEWHERE` entry, and retire or rewrite its test.
- Say where the page and the grid now link `adaptive-iptw-pairing`, since the generated pending
  table no longer does.
- Add both files to section 3, Part E.

### 2. Major: `R_CAL` is sized by the fallback rule without the rule's second clause

The plan sizes `R_CAL` by "the per-arm-at-target fallback rule of 'Calibration budgets across
arms'". The rule (`guide/studies.md:136-139`) continues: "extend the pilot of any arm whose plug-in
pass probability is below 0.90, and diagnose a confirmed departure before the declaration". The plan
computes only the at-target product (0.977).

Command: `calibration_pass_probability(3600, true_se_ratio=r.se_ratio, coverage=r.coverage,
se_noise=SE_NOISE)` over the 31 calibration rows of `tests/canonical/adaptive_iptw/properties.csv`
(the committed 2,000-draw reading is the plug-in). Output:

```
plug-in below 0.90 at 3600: 7
ate__known_arms__correctly_specified            1.024  0.9525 passed 0.891
ate__one_step_known_arms__correctly_specified   1.0244 0.9535 passed 0.884
ey0__known_clustered__correctly_specified       1.03   0.953  red    0.764
ey_s__known_regimes__correctly_specified        0.9712 0.9425 passed 0.845
ey_s__one_step_known_regimes__correctly_specified 0.9695 0.942 passed 0.808
or__known_arms__correctly_specified             1.0241 0.9535 passed 0.889
or__one_step_known_arms__correctly_specified    1.0246 0.955  passed 0.882
plug-in family 3600 0.141 | 4000 0.268 | 6000 0.835
```

These are unconditional, so they overstate the risk. The prefix is 2,000 of the 3,600 draws, and
it sits at the plug-in. Still, six cells that are green today have plug-in probabilities of 0.81
to 0.89. Section 5 says any other change of verdict is a "defect suspect", so a chance red there
would be sent to defect diagnosis. The clustered cell's "can pass" is about 0.74 at a true 1.031.

Remediation:

- Apply the clause before the declaration. Compute the prefix-conditional pass probability of each
  of the seven cells at 3,600. For each one below 0.90, extend it on disjoint seeds or diagnose
  it, as the rule says.
- Or size `R_CAL` on the plug-in (prefix-conditional) family, and give the reason if it is not.
- Declare in the readings table how a red in one of these six currently green cells is read.
- State the clustered cell's pass probability.

### 3. Major: the `refuter-sampled` truth row's SE-ratio interval already excludes 1, and no reading is declared

The roadmap (`docs/roadmap.md:626`) records the T1 Gaussian row of `refuter-sampled` at 200 draws
as follows:

- SE ratio 1.197, 99% interval 1.066 to 1.373. The interval **excludes 1** and crosses the
  1.20 screen.
- Bias interval 0.0002 to 0.0149, which excludes 0.
- The owner explains the reading through the 1,000 I2-F trials on other seeds (SE ratio 1.015).

Rev 2 makes the S1 row a defect suspect if its interval excludes 1 (it is at 0.927 and contains
1 today). It publishes the other five rows "as descriptive", and expects all six rows to "pass"
with the owner closing. Applying the S1 rule to the sampled row gives the following.

Command: log SE ratio combined from the prefix and 800 fresh draws, SD `(800/1000)/sqrt(2·800)`,
half width `2.576/sqrt(2000)`. Output:

```
sampled P(SE interval excludes 1 | prefix, true 1.000) 0.139
sampled P(SE interval excludes 1 | prefix, true 1.015) 0.313
S1 at true 1: 0.017;  S1 at true 0.93: 0.782
```

So the row that already shows a calibration signal is the one most likely to exclude 1 at 1,000
draws, and the plan declares nothing for it. Its truth-gate legs still pass: the screen and bias
legs are above 0.999 given the prefix at the I2-F values, so Part D's family numbers stand.

Remediation: before the run, declare the sampled row's SE-ratio reading. Either apply the S1 rule
with the I2-F trials named as the confirming evidence, or state why an excluded 1 at 1,000 draws is
read through I2-F and not as a defect suspect. Do the same for any other row whose prefix interval
excludes 1.

### 4. Minor: the declared bias family reads 0.962, not 0.977

The plan declares the family as the bias rows, the ladder rungs, the targeted necessity rows,
their displacements and the slope. Section 5 gives "bias family 0.977", which is the 80-row product
without the displacements.

Command: the 80 gated `bias_readers()` rows (routed and `PRE_ROUTED` excluded), the 7
`necessity_table()` displacements, and `slope_pass_probability`. Scene R is `R_LADDER` for
`p_ladder_*`, `R_CAL` for calibration-hosted scenes, `R_VL` for `vl1`, and otherwise
`max(R_RAISED, R_BIAS)`. Output:

```
(1200,1400,3600) nonladder 0.9968 ladder 0.9799 80row 0.9767 disp 0.9844 slope 1.00000 full 0.9615 reds 0.039
(1200,1200,3600) ... full 0.9359      (1000,1000,3600) ... full 0.8609
rm_d rm 1200 disp 0.9844 (every other displacement 1.0000)
```

The choice stands: 1,200 and 1,400 are still the smallest sizes at which the full family reaches
0.95 (it reads 0.936 at `R_LADDER` 1,200). Remediation: quote 0.962 for the declared family in
section 5 and the `R_LADDER` row. Have the design test assert at least 0.95 over the full member
list, not 0.977.

### 5. Minor: `ate__rate`'s prefix-conditional value is 0.121, not 0.109

`bias/ate__rate` runs on scene `p_rate` at 600 replicates (`properties.csv`: replicates 600,
standardized bias 0.1553). Its design `b` is 0.0863 (`bias_of`). At 1,200 the reading is
(600 × 0.1553 + 600 × 0.0863) / 1,200 = 0.121. The plan's 0.109 is (400 × 0.155 + 800 × 0.086) /
1,200, which treats the prefix as 400 draws. The rev-1 review made the same slip. The conclusion
holds: the upper bound is about 0.195, and the conditional pass probability is about 0.996. Fix the
numbers in Part E and in the readings table.

### 6. Minor: the existing smallest-R tests and the `R_RAISED` assertion contradict the new sizes

- `test_r_cal_is_the_smallest_multiple_of_200...` (`test_adaptive_iptw_study_design.py:624-630`),
  `test_r_bias_is_the_smallest_multiple_of_200...` (`:649-654`) and
  `test_r_ladder_is_the_smallest...` (`:684-703`) each assert that the constant equals the
  per-row smallest R (2,000, 400 and 1,000). All three fail at the declared counts.
- `test_each_bias_scene_runs_the_smallest_count_that_passes_its_rows` (`:656-670`) builds `raised`
  only from scenes whose `scene_replicates` differs from `R_BIAS`. That function starts at
  `R_BIAS`, so with `R_BIAS` at 1,200 `raised` is `{}`. The plan's
  `R_RAISED = max(value, R_BIAS)` (`{"p_rate": 1200, "rm": 1200}`) then fails `raised ==
  study.R_RAISED`.

Remediation: say that these tests are replaced by the family-wise assertions, keeping per-row
floors as a separate check, and that `R_RAISED` becomes `{}`. Section 3 lists the test file but
not these edits, and they are gate rewrites the implementation review should see named.

### 7. Minor: the two-look bound is stated for Part E only

Parts B and D also keep the registered draws as a prefix and read the same cells again: the
control's discrimination, and the coverage floor of the six truth rows. The same union bound
applies (≤ about 0.01 per cell at the margin). State it in both parts, since Part B's defence
rests on the same "no buying replications" question.

### 8. Minor: the S1 reading against [0.93, 1.07] has no consequence

Part D reads S1's interval "against 1 and against the calibration band [0.93, 1.07]", but gives an
outcome only for the case where it excludes 1. Declare what an interval that contains 1 but leaves
the band means: for example, a published "under-resolved" reading that keeps the owner, or a
reading with no consequence, stated as such.

### 9. Nit: Part D's 0.91 is the prefix-conditional figure

The figure at coverage 0.94 is conditional on the prefixes (0.911). Unconditionally the family
reads 0.873 (per row 0.9776). The sentence puts "conditional on the registered prefixes" in the
parenthesis about 0.997 only. Say that both are conditional.

### 10. Nit: "the 15 red cells Fix-7 addresses"

Fix-7 re-declares 14 cells: F1 1, `RM18-ordinary-weighted` 4, `RM18-boundary` 2, X82 6 and
composite-l3 1. The 15th is the ordinary-weighted calibration cell, which is regenerated but
expected to stay red. Say "14 re-declared, 15 regenerated", or similar.

### 11. Nit: Part B's mutation at R = 1,200

Conditional on the prefix, R = 1,200 *is* the prefix, so the "probability" there is 0 (the cell
is red), not a computed probability below 0.80. Name the unconditional `p_1200` = 0.719 as the
mutation value.

## Remediation (plan rev 3)

| finding | outcome | section changed | note |
| --- | --- | --- | --- |
| 1 | adopted, other route | Part E comparator | the record keeps `pending_reference` and `PAIRED_ELSEWHERE`, which is how the registry points to the pairing study; the module comment is rewritten instead |
| 2 | adopted | Part E `R_CAL`, section 5 | both clauses: prefix-conditional per-cell floor 0.90 sets `R_CAL` from 3,600; above 6,000 the holding cells are diagnosed on disjoint seeds first; reading of a red in the six green cells declared |
| 3 | adopted | Part D | SE-ratio reading by direction for all six rows; the sampled row read with its I2-F trials |
| 4 | adopted | Part E, section 5 | 0.962 |
| 5 | adopted | Part E, section 5 | 0.121, prefix 600 |
| 6 | adopted | Part E | per-row smallest-R tests replaced by family-wise ones, per-row floors kept; `R_RAISED = {}` |
| 7 | adopted | Parts B, D | two-look bound stated |
| 8 | adopted | Part D table | under-resolved, no consequence |
| 9 | adopted | Part D | both figures conditional, 0.873 unconditional |
| 10 | adopted | intro | 14 re-declared, 15 regenerated |
| 11 | adopted | Part B | unconditional `p_1200` named as the mutation |
