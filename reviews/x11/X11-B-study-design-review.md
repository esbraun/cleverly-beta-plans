# X11 PR B study design review: `learned-rule-split-mean`

Reviewed: `X11-B-study-design.md` against `X11-plan.md` rev 2.1 sections 2.2 and 3, the PR B
implementation review, and the PR A study design and its review as precedent. Code: worktree
`/home/user/x11-pr-b`, branch `x11-pr-b` at 97d5cb8 (`tests/studies/_learned_rule_split_mean_law.py`,
`learned_rule_split_mean.py`, `learned_rule_split_mean_properties.py`,
`tests/canonical/learned_rule_split_mean/`, the two new unit files, and the edits to
`property_verdicts.py`, `learned_rule_run.py`, `test_learned_rule_study_harness.py`,
`test_evidence_framework.py`, `test_method_evidence.py`). Reviewer: Opus, 2026-10-30.

No study was run. I read the pilot rows the record cites (session scratchpad `pilot/<law>.parquet`,
4,000 draws per positive), recomputed the sizing rule, checked the seed claims, ran one fit at
n = 2,000, and ran the unit files: the design, harness, study-harness, provenance, evidence
framework and PR B witness tests (268 passed).

## Verdict: APPROVE WITH CHANGES

The design is valid and every gated verdict is powered at the declared budgets. No finding blocks
the run. Finding 3 must be decided before the run, because it is the only one that would change
the rows the run writes; the decision may be to leave the rows as they are and drop the claim it
concerns from the evidence page. Findings 1, 2, 4 and 5 are wording and registration items and
land before registration. The rest are nits.

## What I checked and found correct

**Positives.** Each `<law>__declared` cell reads the 99% SE-ratio interval against [0.93, 1.07]
and the exact coverage interval against [0.92, 0.98], on the error `estimate - truth` with the
per-replication truth. I recomputed the pilot: SE ratio 1.0196 and 0.9983, coverage 0.9555 and
0.94775, no failure, no solver warning, `rows_checked` 10,000 (5n) on every draw.

**Truth harness (rule L4 per split).** `harness` applies the RM30 `base.harness` to
`(result.data, result.repeats[r].nuisance)` for each split and averages. The unit test rebuilds
each split value from a `repeats=1` fit at that split's seed and requires five distinct values,
and the crossed-split mutation (split r's folds with split r+1's rule) raises `HarnessMismatch`.
The guard that the reported point is the mean of the split points stops the run on a median
regression (unit-witnessed). Both guards raise a `RuntimeError` subclass from a `tests` frame, so
`cleverly.validation._failures.recordable` returns False and the run stops rather than recording
a failure, as rule L4 intends. Mismatch compounding: the run makes 84,000 split checks against the
pilot's 40,000 with none, and each refit goes through `fit_on_rows` on the same rows with a
deterministic learner, so a mismatch is a bug signal, not a rate; RM30 and PR A ran without one.

**Shrunken-SE and noise controls.** Unchanged shared code. The noise scale is right: pilot
sqrt(n) times the error SD is 0.646 and 0.661 against the recomputed limit SDs 0.664 and 0.666,
so the expected noise-control ratio is about 0.70, and both derived controls clear 0.93 by about
0.2 at 6,400.

**Independent-splits control.** Valid and not gameable: it reads the positive's estimate and truth
with `mean(split SE) / sqrt(5)`, each split SE equal to the `repeats=1` SE at that seed (pinned to
1e-12). Pilot SE ratio 0.462 and 0.453, coverage 0.622 and 0.628, so it under-covers as the plan
asks; the gate reads the SE ratio, as PR A's row-variance control does. See finding 1 on what its
failure shows.

**Median.** Descriptive only is right. Plan 2.2 refuses the median because it targets no defined
parameter, so no band can be declared for it, and a gated median cell would contradict the
refusal. The pilot agrees with the o_P(n^-1/2) claim: the SD of mean minus median is 5% to 6% of
the SE, and the median's error SD equals the mean's to 0.3%.

**Sizing.** I reproduced `per_arm_replicates((1.0196, 0.9983), 4000)`: R = 6,400, per cell 0.9563
and 0.9971, family-wise 0.9536; 6,000 gives below 0.95; the arm-pooled rule returns no R. D1 is
the PR A precedent and the helper is now public (PR A finding 4). The binding cell is conservative:
the pilot's split-1 ratio on `non_exceptional` is 1.0193, the same estimator as RM30's registered
`non_exceptional__correctly_specified` at n = 2,000, which reads 0.9988 on 17,000 draws, so the
pilot value sits about 1.7 pilot SEs high. Coverage is not binding (99% exact half-width about
0.007). Primary at 2,000: coverage lower end about 0.944 and 0.935 against 0.90, SE sanity
interval about 0.98 to 1.06 inside 0.80 to 1.20, bias equivalence power above 0.999. Every gated
verdict is powered.

**Seeds.** Named streams on record seed 20263021 and resampling seed 20263022. The 16,800 sample
and 16,800 fold seeds are distinct within the study and disjoint from each other. I confirmed the
pilot coincidence: `SeedSequence([20263199, 0, 2427])` yields fold seed 3066977104, which is the
declared primary sample seed of `non_exceptional` replicate 392, and it is the only overlap
between the 16,000 pilot seeds and the 33,600 declared ones. The pilot used it to partition, not
to draw, so no dataset is shared, and the pilot only sized the run. The second coincidence (a fold
seed equal to an RM30 `n_8000` sample seed) is pinned and also shares no dataset. With 32-bit seeds
and some 250,000 seeds across the learned-rule studies, about two cross-role coincidences are
expected, so both are noise. Split seeds come from `SeedSequence(fold_seed).generate_state(5)`, so
the five partitions of a fit are independent draws.

**Failure accounting.** `_cells_of` names the positive, its independent-splits control and both
derived controls; the cap-3 injection test stamps, reconciles and accounts exactly those four
cells, and the shared `interval_calibration` rule reproduces the module's verdicts. Bounds 0.01
on both phases, as RM30.

**Deviations.** D1 accepted (above). D2 is a faithful reading of "single-split SE / sqrt(R)" and
is symmetric across splits. D3 is right (no property family without a rule). D4 is within the
plan, which fixes n >= 1,000 and no primary count. D5 is result-neutral shared code: the
`RULE_CHECKS_PER_ROW` read defaults to 1 for the other studies, the new `SE_CONTROL_SIDES` entry
is pinned on both sides, and the pin of `row_variance_control` will merge trivially with PR A's
registration commit. Module hashes are recorded, not gated, so the `property_verdicts.py` edit
needs no provenance declaration.

## Findings

### 1. MINOR: the independent-splits control fails by construction, not by measurement

- **Location:** design record "Families and replicates" ("the one that fails for a reason
  specific to the mean over splits"); the properties module docstring; the README "properties"
  row; the future evidence page.
- **Problem:** on every pilot draw `independent_splits_se / std_error` lies in 0.449 to 0.465
  (maximum 0.520 over 8,000 draws). The control's SE ratio is therefore about 0.453 times the
  positive's, and it can only reach 0.93 if the positive's ratio exceeds about 2.05, where the
  positive fails first. The control is valid and required by the plan, and its published coverage
  (0.62) is a good illustration of what treating splits as independent costs. But it resolves
  nothing the shrunken-SE control does not, and its failure is not evidence that the reported
  variance accounts for the correlation between splits. That evidence is the positive passing its
  band while the error SD of the mean is within 1.3% of one split's (correlation of the two errors
  0.983 to 0.987).
- **Fix:** reword the record and the docstring: the control shows the size of the
  independent-splits mistake, and like the derived controls it checks that the instrument sees an
  SE that is too small. On the evidence page, attribute the correlation claim to the positive.
  No run change.

### 2. MINOR: the study cannot tell the declared variance or the per-split truth from close alternatives

- **Location:** evidence page and support row text (registration); optionally `law.measured`.
- **Problem:** the band is plus or minus 7%, and the plausible wrong answers sit well inside it.
  The average of the split variances (the Jensen upper bound, mutation M3 of the implementation
  review) is 1.2% and 1.6% above the reported SE on the pilot; split 1's own SE gives ratios
  1.019 and 1.001. On the truth side, the per-split truth and split 1's truth differ by an SD of
  6.5e-5 and 1.2e-4 against an error SD of 0.0145, so a harness that read one split for all five
  gives the same ratios to three decimals, and even the fixed population value gives 1.010 and
  0.949. So the study validates calibration of the mean-over-splits report, and the exact variance
  formula and the per-split truth rest on the unit witnesses (W-i1, mutations M1 to M3, the
  per-split harness test). That is the right division of labour, but the page must not claim more.
- **Fix:** say so on the evidence page. Optional, cheap, result-neutral: add a run guard beside
  the mean guard that the reported SE is strictly below the mean split SE (Jensen; the pilot
  minimum of the ratio is 1.005). It would stop a run that measured M2 or M3. Not required.

### 3. MINOR, decide before the run: the rows cannot show what the mean over splits buys

- **Location:** `SPLIT_COLUMNS` in `_learned_rule_split_mean_law.py`; `ROW_COLUMNS` and
  `MEDIAN_COLUMNS` in the properties module.
- **Problem:** the design record's motivating numbers (the mean lowers the error SD by about 1.3%
  against split 1; the within-draw SD of the split estimates is 17% to 19% of the SE) come from
  the throwaway pilot. The registered rows carry the median and the mean split SE but no split-1
  estimate, split-1 truth or within-draw spread, so the evidence page could only cite the pilot,
  and adding them later needs a rerun.
- **Fix:** either add descriptive row columns `first_split_estimate`, `first_split_truth` and
  `split_estimate_sd` (all already computed in `measured`; no verdict reads them) and, if wanted,
  a descriptive summary column on the positives, or record in the design that the evidence page
  makes no claim about the gain over one split. Either is acceptable; choose before the run.

### 4. MINOR: keep the registered support row to what the study covers

- **Location:** registration (`_support_rows.py`, `technical-reference/index.md` row 27).
- **Problem:** the cells are rows only, unweighted, pooled targeting, V = 10, R = 5. The PR B
  implementation review (finding 3) asks that weighted and fold-targeted R > 1 fits stay
  experimental. The support key records `repeated` but not R.
- **Fix:** key the row to unweighted pooled targeting without `id=`. State on the page that R = 5
  was studied and that the linearity argument of plan 2.2 covers any fixed R, with the
  degrees-of-freedom loss of about (2V - V/R - 1)/n (0.85% of the variance here) ignored.

### 5. MINOR: the median columns need a reader-safe label

- **Location:** `MEDIAN_COLUMNS`; evidence page.
- **Problem:** `median_aggregate_bias` is the mean of `median - truth` where the truth is the
  mean of the split targets. Published beside the gated cells without context it reads as
  support for a median option the package refuses.
- **Fix:** on the page, present the two columns as what the refused median would have reported
  against the mean target, and repeat that the median estimates no defined parameter. No code
  change.

### 6. NIT: record and README details

- The record says it was declared at 9becdfe, uncommitted; the declaration is commit 97d5cb8.
  Update the line and the "Design review" section.
- The README subject omits `targeting_scheme="pooled"`. It is the default, but the study module's
  `CONFIGURATION` names it, and the README should match.

## Plan items

| item | status |
| --- | --- |
| cells `non_exceptional` and `misspecified_limit`, R = 5, rows only | present |
| invalid inference SE = single-split SE / sqrt(R), must under-cover | present (D2; pilot coverage 0.62); finding 1 on what it shows |
| median aggregate descriptive only | present (D3); finding 5 |
| per-replication truth, rule L4, per split | present and unit-witnessed; finding 2 |
| every primary cell n >= 1,000 | n = 2,000 |
| pilot measures rule-L4 refusals compounding over R x V refits | measured: none in 40,000 split checks |
| distinct named seed streams | present; two 32-bit cross-role coincidences, no shared dataset |
| sized by the arm-pooled rule | per-arm rule instead (D1), accepted as in PR A |
| Opus design review before the run | this review |
