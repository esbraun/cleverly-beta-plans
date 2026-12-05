# X132 Part A plan review 11

**Verdict: amend, then implement.** Rev 11 adopts every review-10 finding. Most of the fixes hold
against the code. One fix is new and wrong. Minor 6's capability row (`deterministic=False` on the
point `nuisance_models` row) feeds the cache eviction rule. With it, the row-scaling answer that the
budget exists to drop can never be evicted on any point fit, and
`test_each_dropped_answer_is_computed_again_bit_for_bit` fails for the five point kinds. The fix is
one sentence: keep `deterministic_from_saved=True` and say why. No new P0 measurement is needed.

Plan read: `rows/X132/plan.md` rev 11 at plans commit **`afb1ec3a`**. Diff read:
`git diff 813f70e8 afb1ec3a -- rows/X132/plan.md`. Code read on the row branch
`claude/project-thread-nzzhpp` (`f903dcba`):
- `assessment.py:286-400, 540-610, 3835-3870, 4161-4202, 8050-8086`;
- `_assessment_summary.py:535-550`;
- `_exposure_ranking_assessment.py:75-100`;
- `validation/_learner_assessment.py:673-700, 860-900, 2050-2100`;
- `validation/nuisance.py:849-880`;
- `validation/_weight_calibration.py:320-340, 520-570`;
- `tests/unit/test_assessment_cache_budget.py:56-100, 165-190, 970-1000`;
- `tests/studies/calibration_slope_warning.py:355-385`, plus the `manifest.json` that
  `f903dcba` regenerated.

This is a narrow review. It checks each review-10 fix and what the fix touched. Earlier accepted
items and Eric's decisions (`guide/decisions.md`, 2026-12-03) stand.

Counts: **0 blocker, 1 major, 4 minor, 4 nit.**

## Review-10 findings

| finding | status | note |
| --- | --- | --- |
| N-1 `learners()` shares the reading | **resolved** | `_calibration_check` (`_learner_assessment.py:676`) now reads `result.diagnostics.nuisance_models()`. For point families, the facade's `compute` (`assessment.py:4198`) is `nuisance_diagnostics(result)` under the key `()`, so the answer and its p-values are the cached ones. The `learners()` call already resolves its own seed (`:2069`), so it carries marks whether or not the inner answer was cached. `_overfit_gap_check` (`:879`) reads only `_risk`, so `_weight_reading=False` loses nothing. Test 32(c) adds equal `_iw_p` values and a one-reading counter. How the `_weight_reading=False` form keeps `_family_size` is left unstated, and no test covers it (minor 2). |
| N-2 S1N sizing | **resolved** | Option (a). P0-d draws 10,000 times (about 0.22 CPU-hours). The admission rule, a 99% upper bound of at most 0.01875, admits a count of at most 156, which is a measured rate of at most 0.0156. At 0.0157, R = 40,000 passes with probability 0.991, so the cap of 40,000 is always enough at the measured rate. S1N joins the design test's list. Open: the cost line (minor 3), the unspecified descriptive gate (minor 3), and sizing at a measured rate that the admission selected (minor 4). |
| minor 1 streams | **resolved in 2.3**, stale in section 3 | 2.3's `SeedSequence([seed, IW_TAG, zlib.crc32(name)])` makes a member's p-value independent of member order and of the other members' `B`. Member names are fixed per mechanism and level. Section 3's `_weight_calibration.py` row still says `spawn` (minor 1). Two `_SAFE` entries: resolved. |
| minor 2 clustered `draws=` | **resolved** | `draws > 0` raises `ValueError`, and test 32(d) covers it. `draws=0` on a clustered fit is not stated (nit 4). |
| minor 3 "exact" sentence | **resolved** | The sentence moves to the redraw branch. A balance table prints only 2.7's reference sentence. Test 32(i) is extended. |
| minor 4 chi-square seed | **resolved** | Both chi-square references resolve no seed and note no entropy. Test 32(d) covers it. |
| minor 5 standalone plumbing | **resolved in 2.3**, stale in section 3 | 2.3 adds `_weight_seed=` and `_weight_draws=`, and the standalone call makes one reading. Section 3's row still has the standalone call resolve and spawn its own seed. The `nuisance.py` row does not list the three private keywords (minors 1 and 2). |
| minor 6 capability row | **not resolved: the new text is wrong** | See the major finding. |
| minor 7 agreement witness | **resolved** | Test 32(j). |
| minor 8 slope study cost, and the 5.4 statement | **resolved** | The manifest regenerated at `f903dcba` records `cleverly_commit` `12405ff5`, as 5.4 says. The study's `read` (`calibration_slope_warning.py:360-366`) uses only `_family_size` and slope-text findings. `_family_size` counts `test.tested`, which `member` sets from label-free conditions only (`_weight_calibration.py:546-560`: omission, fewer than 40 clusters, no group formed). The reference change cannot move that count, so "no rerun is needed" holds. 5.4 still has a tense slip (nit 3). |
| nits 1-4 | **resolved** | Ten draws in the tail. M1 names `_observed_moment`. Two seeding sites. `iw_cannot_show(references)`. 1.1 item 3 is qualified. |

## Major

**N-1. `deterministic=False` on the point `nuisance_models` row makes the answer never evictable,
and that breaks the cache-budget witness.**

*Evidence.* The plan's 2.3 "Capability row" bullet:
- sets `deterministic=False` on the row "as other seeded Monte Carlo rows do (`:598`)";
- defers the consumers of the field to the PR ("the implementer greps the battery for any branch
  on `deterministic_from_saved` or `cost`").

The grep can be done now. Four consumers read these fields:
- **The eviction rule.** `_cache_eviction_rule` (`assessment.py:8083`) admits an answer for
  eviction only when `row.execution in ("summarize", "retarget") and row.deterministic_from_saved`.
  With `False`, `diagnostics.nuisance_models` is never evictable on any point fit. That holds on
  seeded fits too, and on point fits that have no weight reading.
- **The witness test.** `tests/unit/test_assessment_cache_budget.py:75-79` lists
  `diagnostics.nuisance_models` in `ROW_SCALING` ("the answers that hold rows, which a budget
  exists to drop"). `_assert_recomputes_bit_for_bit` (`:177-178`) asserts `entry.evictable` for
  each such entry. `SUBSET` (`:56-68`) has five point kinds: `ordinary`, `multi_arm`,
  `known_score`, `drtmle` and `ctmle_ordered`. The test fails for each of them.
- **Exposure ranking.** `_exposure_ranking_assessment.py:93` folds the candidates' rows with
  `all(row.deterministic_from_saved ...)`. Its `nuisance_models` row turns `False` as well.
- **Cost.** `_assessment_summary.py:544` and `assessment.py:3855` read `cost` only. With
  `"cheap"` and `summarize`, nothing changes there.

The plan's precedent is not one. Every `deterministic=False` row in `assessment.py`
(`:598, 668, 758, 945, 1290, 7184, 7199, 7291, 7364`) is an `execution="refit"` row. No
`summarize` row declares `False`.

The flag is also not needed:
- **Seeded fits.** The reading is a function of the saved artifacts and the fit's recorded seed,
  so a recomputation is bit for bit. That is what the W1 witness checks, and it is a useful check
  of the identity-keyed streams.
- **Unseeded fits.** `_classify` already refuses eviction when `recording_marks()` saw fresh
  entropy (`_assessment_cache.py:147-160, 184-187`, review 10 M-2). The answer stays pinned
  whatever the row says.

*Remediation.*
- Keep `deterministic_from_saved=True` on the point row. Review 10 minor 6 offered this option.
  2.3 then says: "The reading is determined by the saved artifacts and the fit's seed. On an
  unseeded fit, the drawn seed is recorded on the reading, and the cache marks pin the answer, so
  it is never evicted." Keep `cost="cheap"`.
- Replace the grep instruction with the four consumers above and their outcome. The eviction rule
  stays as it is. `ROW_SCALING` stays as it is. The exposure-ranking fold is unchanged.
- Add to test 32(c): on a seeded point fit, an evicted `nuisance_models` answer is recomputed bit
  for bit. The existing W1 test does this once the reading is in the sweep, so naming it is
  enough. On an unseeded fit the entry is not evictable.

## Minor

1. **Section 3's `_weight_calibration.py` row contradicts 2.3 twice.**
   - It still says "one child stream per member by `SeedSequence([seed, IW_TAG]).spawn(...)`".
   - It says "`inverse_weight_calibration(...)` resolving its seed with `resolve_assessment_seed`
     and spawning `SeedSequence([seed, IW_TAG])`".

   2.3 now keys each stream as `SeedSequence([seed, IW_TAG, zlib.crc32(name)])`. It also routes
   the standalone call through `nuisance_diagnostics(result, _weight_seed=..., _weight_draws=...)`.
   An implementer who works from the file table builds positional streams, and test 32(c)'s swap
   clause then fails. *Remediation:* rewrite both phrases to match 2.3.

2. **The `_weight_reading=False` form is underspecified, and nothing tests it.**
   - Today `_family_size` is `len(self.weight_calibration.tested)` (`nuisance.py:858`). If the
     skip form leaves `weight_calibration` as None, the count drops the members. The slope study
     then gets the old critical value (2.2414 in place of 2.4977), and so does `_overfit_gap_check`
     if it ever reads the family.
   - The plan says the form "builds the members' label-free eligibility", but not where that
     lives. It also does not list `_weight_reading`, `_weight_seed` or `_weight_draws` in
     section 3's `nuisance.py` row.

   *Remediation:*
   - State the representation. For example, `members(..., statistics=False)` returns an
     `InverseWeightCalibration` whose tests carry `tested` and their groups, with NaN statistics
     and `reference=None`. Alternatively, `NuisanceDiagnostics` gains an eligible-member count that
     `_family_size` reads.
   - Add the three keywords to the `nuisance.py` row.
   - Add a test with a nonzero witness. On fits with 2 and with 4 eligible members, the
     `_weight_reading=False` form gives the same `_family_size` as the full reading, and the
     `_member_draws` counter stays at zero.
   - Add a mutation control. If the form returns None, the slope study's `read` gets a smaller
     `tested`, and the test must fail.

3. **S1N's cost and its descriptive branch are not restated.**
   - **Cost.** 2.3 gives "at most 40,000 draws, 0.9 CPU-hours". 5.3's cost paragraph still says
     S1N's draws "add 0.25 CPU-hours", and the P0 total still says "about 3.7". At about 0.08 s
     per draw, 40,000 draws take about 0.89 CPU-hours, and P0 rises by about 0.18. Both budgets
     still hold: 5.3 is about 9.3 of 12, and P0 is about 3.9 of 5.
   - **Descriptive branch.** The branch's "recorded rate plus a 0.05 size gate" names no
     replicate count, no statistic and no bound form. It could be the member level or the family
     level, and a ceiling of 0.05 or an upper bound against 0.075.

   *Remediation:* restate both cost lines. Give the descriptive S1N row explicitly, for example
   "member-level rejection at `0.0125`, recorded; size gate: 99% upper bound of the member rate at
   most 0.05, R = 10,000". Compute its pass probability at P0-d's rate.

4. **Sizing R at a rate that the admission selected biases the pass probability low.** S1N is
   admitted only when P0-d's count is at most 156. Given admission, the measured rate is
   therefore biased low near the edge. Take a true rate of 0.0155 with a measured rate of 0.0145.
   The design test picks R = 20,000, which passes at about 0.98 at the measured rate but about
   0.87 at the true rate. A red S1N is handled (the path ships descriptive), so this is a
   lottery, not a defect. *Remediation:* when S1N is gated, use R = 40,000 outright. That costs
   0.9 CPU-hours, inside the budget, and passes with probability 0.97 at 0.016 and 0.991 at the
   admission edge. The alternative is to size R at the measured rate plus one standard error.

## Nit

1. Section 3 and 2.3 call the function `_overfit_gap`. The code's name is `_overfit_gap_check`
   (`_learner_assessment.py:767`).
2. 5.3's product sentence says S1N enters "at 0.90 or more". Give the resulting floor on the
   product, about 0.94 · 0.90 ≈ 0.85, as review 10 N-2 asked ("restate the gated-cell product").
3. 5.4 now says "It has run ... no rerun is needed. Before the run, `read` (`:364`) records ...".
   Put the second sentence in the past tense, or move it before the first. The file table cites
   `:364` and 5.4 cites `:362`. `read` starts at `:360` and calls `nuisance_diagnostics` at `:362`.
4. `draws=0` on a clustered fit: 2.3 says that `draws > 0` raises. It does not say whether
   `draws=0` gives the statistics with no p-value, as it does elsewhere, or the chi-square
   p-value. State which, and add it to test 32(d).

## Remediation (rev 12)

| finding | adopted or rejected | section changed | reason for rejection |
| --- | --- | --- | --- |
| N-1 | adopted: the point row keeps `deterministic_from_saved=True` and `cost="cheap"`. The reading is determined by the saved artifacts and the seed; unseeded answers are pinned by `_classify`'s fresh-entropy rule. The four consumers are named, and none changes. Test 32(d) names the W1 recompute witness and the unseeded non-evictable case | 2.3, 4 | - |
| minor 1 | adopted: the file table matches 2.3 (identity-keyed streams; the standalone call goes through `nuisance_diagnostics(..., _weight_seed=, _weight_draws=)`) | 3 | - |
| minor 2 | adopted: `members(..., statistics=False)` returns eligibility and groups with NaN statistics, so `_family_size` equals the full reading's; the three keywords are in section 3; test 32(k) has the 2- and 4-member witness and the `None` mutation control | 2.3, 3, 4 | - |
| minor 3 | adopted: S1N's cost (0.9 CPU-hours gated, 0.22 descriptive) and the P0 total (3.9) are restated; the descriptive row is explicit (member rate recorded, 99% upper bound ≤ 0.05 at R = 10,000, pass 1.000) | 2.3, 5.3 | - |
| minor 4 | adopted: R = 40,000 whenever S1N is gated | 2.3, 5.3 | - |
| nits 1-4 | adopted: `_overfit_gap_check` named; the product floor is given (about 0.91, at worst 0.85); 5.4's order and line citations fixed (`:360`/`:362`); `draws=0` on a clustered fit gives no p-value (test 32(d)) | 2.3, 3, 4, 5.3, 5.4 | - |
