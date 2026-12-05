# X132 Part A plan review 12

**Verdict: implement.** Rev 12 fixes review 11's major. The point `nuisance_models` row keeps
`deterministic_from_saved=True`. The plan gives the reason and names the four consumers. The W1
witness can run on the SUBSET point kinds, because all five are seeded. The other fixes hold,
with one exception: the `nuisance.py` file row still lacks the three private keywords. The open
items are three minors and five nits. Each can be fixed in the PR, or when the S1N declaration
is written. None needs a new P0 measurement or a change of design.

Plan read: `rows/X132/plan.md` rev 12 at plans commit **`54bd2a8c`**. Diff read:
`git diff afb1ec3a 54bd2a8c -- rows/X132/plan.md`. Code read on the row branch
`claude/project-thread-nzzhpp` (`f903dcba`):
- `validation/_weight_calibration.py:525-575, 695-720, 855-880`;
- `validation/nuisance.py:845-880, 1121-1135`;
- `utils/random.py:71-83`;
- `tests/unit/test_assessment_cache_budget.py:40-110, 160-200`;
- `tests/unit/_capability_sweep_support.py` (the `fit_*` builders of the five point SUBSET kinds,
  `KINDS` at `:3739`);
- `tests/conftest.py:465-500`.

The pass probabilities were recomputed with `scipy.stats` (exact binomial against the plan's
Clopper-Pearson convention).

This is a narrow review. It checks each review-11 fix and what the fix touched. Q1 and Q8 are
decided by Eric (2026-12-03, `guide/decisions.md`), and the plan now records both decisions.

Counts: **0 blocker, 0 major, 3 minor, 5 nit.**

## Review-11 findings

| finding | status | note |
| --- | --- | --- |
| N-1 capability row | **resolved** | 2.3 keeps `deterministic_from_saved=True` and `cost="cheap"`. It explains the choice: the answer is recomputed bit for bit on seeded fits, and `_classify` pins it on unseeded fits. It names the four consumers, and none of them changes. Test 32(d) names the W1 witness and the unseeded non-evictable case. That witness works. `_refill` passes `random_state=0` to `assess`, and `nuisance_models()` is argument-free, so its seed comes from the fit. The five point SUBSET kinds are all built with an estimator `random_state=0`: `ordinary` and `multi_arm` through `linear_in_sample` (`conftest.py:477`), `known_score` the same way, `drtmle` through `linear_drtmle`, and `ctmle_ordered` through `linear_ctmle`. `resolve_assessment_seed` (`random.py:80-81`) therefore notes no fresh entropy, the entry stays evictable, and `:177-178` holds. Only `known_score` (declared) and `drtmle` (cross-fitted) have tested members that draw. The in-sample kinds and the selected kind have omissions. The witness is still not vacuous (nit 4). |
| minor 1 section 3 streams and standalone call | **resolved** | The `_weight_calibration.py` row now has identity-keyed streams, and the standalone call goes through `nuisance_diagnostics(result, _weight_seed=, _weight_draws=)`. |
| minor 2 skip form | **mostly resolved** | 2.3 states the representation: `members(..., statistics=False)` returns `tested` and groups, with NaN statistics. `_family_size` (`nuisance.py:858`) therefore matches the full reading. That holds because `tested` is decided only from label-free conditions in `member` (`_weight_calibration.py:556-560`), and `members`' family (`:866`) counts the same flag. Test 32(k) has the 2- and 4-member witness and the `None` mutation control. **Not done:** the `nuisance.py` row in section 3 still does not list `_weight_reading`, `_weight_seed` or `_weight_draws`, although the remediation table says it does (minor 1). The skip form's seed handling is unstated (minor 3). |
| minor 3 S1N cost and descriptive branch | **resolved, one number wrong** | Cost: 0.9 CPU-hours gated and 0.22 descriptive. The declared total is 0.6 + 0.7 + 2.5 + 4 + 0.6 + 0.9 = 9.3 of 12, and P0 is about 3.9 of 5. Both are correct. The descriptive row is now explicit. Its pass probability "1.000 at any rate up to 0.04" is wrong, and a measured rate high enough to fail the gate has no defined reading (minor 2). |
| minor 4 R at a selected rate | **resolved** | R = 40,000 whenever S1N is gated. Recomputed: the admission count is at most 156 of 10,000, and at R = 40,000 the largest passing count is 687. The pass probability is 1.000 at 0.014, 0.991 at 0.0157 and 0.970 at 0.016, as the plan states. It falls to 0.62 at 0.017. That is the residual lottery review 11 accepted. |
| nit 1 `_overfit_gap_check` | **resolved** | Named in 2.3 and in section 3 (`:767`, call at `:879`). |
| nit 2 product floor | **resolved** | 0.94 · 0.97 ≈ 0.91, and at worst 0.94 · 0.90 ≈ 0.85. Both are correct. |
| nit 3 5.4 tense and citations | **resolved, new fragment** | The order is fixed and `:360`/`:362` are cited. The edit leaves a sentence fragment (nit 3). |
| nit 4 `draws=0` on a clustered fit | **resolved** | It gives the statistics with no p-value. This is stated in 2.3 and test 32(d). |

## Minor

1. **Section 3's `nuisance.py` row still lacks the skip form's keywords.** The rev-12
   remediation table says "the three keywords are in section 3". The `nuisance.py` row (plan
   line 786) still describes `nuisance_diagnostics` (`:1024`) only as "builds the reading after
   the reports". It does not list `_weight_reading`, `_weight_seed`, `_weight_draws` or the
   `members(..., statistics=False)` call. They appear only in 2.3's "The skip form" bullet.
   *Remediation:* append to the row:
   "`nuisance_diagnostics(result, *, _weight_reading=True, _weight_seed=None, _weight_draws=None)`
   (2.3); `_weight_reading=False` calls `members(..., statistics=False)`".

2. **The descriptive S1N gate's pass probability is misstated, and a high measured rate fails
   it by construction.**
   - Recomputed at R = 10,000 against a 99% upper bound of at most 0.05, the largest passing
     count is 449. The pass probability is 1.000 up to 0.035, 0.9998 at 0.038, **0.9935 at
     0.04**, 0.93 at 0.042 and 0.68 at 0.044. "1.000 at any rate up to 0.04" (2.3, and "1.000"
     in the 5.3 row and product sentence) holds only up to about 0.035.
   - The descriptive branch is taken when P0-d's count is above 156 (a measured rate of 0.0157
     or more), and nothing bounds that rate from above. At a measured rate of about 0.043 or
     more, the gate is below 0.90 by construction. The 5.3 rule "any cell below 0.90 has its R
     raised" cannot fix that, since a larger R makes a true rate above 0.05 fail more surely.
   - The red-cell reading "A red S1N also ships the path descriptive" is circular here, because
     the path is already descriptive.

   *Remediation:*
   - Correct the number to "at least 0.99 at any rate up to 0.04".
   - State what happens when P0-d's rate makes the descriptive gate fail before the declaration.
     For example: S1N is a recorded rate with no gate, the fallback note prints that rate, and
     the docs say the fallback does not hold 0.05 at the member level. Alternatively, raise the
     gate's ceiling to a stated multiple of the measured rate.
   - Give the descriptive form's red reading. For example: "a red descriptive S1N changes no
     output; the printed rate is the measured one".

3. **The skip form's seed handling is unstated.** 2.3 has `nuisance_diagnostics` pass `seed`
   into `members(result, family_size, seed, draws)`. Suppose the seed is resolved before the
   `_weight_reading` branch. Then `_overfit_gap_check`'s two skip-form calls on an unseeded fit
   call `resolve_assessment_seed`, which runs `note_fresh_entropy()` (`random.py:82`) for a
   reading that draws nothing. That is a recorded-entropy side effect the full design avoids
   elsewhere: the chi-square references "resolve no seed and note no entropy". *Remediation:*
   state that the skip form resolves no seed and notes no entropy, and records `seed=None`.
   Add to test 32(k): on an unseeded fit, `_weight_reading=False` notes no fresh entropy inside
   `recording_marks()`.

## Nit

1. Test 32(k)'s mutation control quotes "2.2414 in place of 2.4977". That fits only the
   2-member fit, where the family drops from 4 to 2. On the 4-member fit, the family drops from
   6 to 2. Say "the critical value of the smaller family" or give both pairs.
2. The S1N row's threshold column still says "else a recorded rate plus a 0.05 size gate, 2.3".
   2.3 points to "the descriptive row of 5.3", but that row is folded into S1N's pass-probability
   column. Use one wording in both places.
3. 5.4 now ends with a fragment: "With `read` recording the family size and `rule_covers` using
   it, so the `covered` column and the finding share one critical value." Join it to the earlier
   sentence about the change to `read`, or drop it, since that sentence already says this.
4. The W1 recompute witness sits in 32(d), the clustered item. Review 11 asked for it in 32(c),
   the seeds item. Move it, and name the kinds whose members draw (`known_score`, `drtmle`), so a
   future SUBSET change that drops both is caught. The in-sample and selected kinds have only
   omissions.
5. `members` has three forms in the plan:
   - `members(result) -> InverseWeightCalibration` (file table);
   - `members(result, family_size, seed, draws)` (2.3);
   - `members(..., statistics=False)` (2.3 and the file table).

   The row-branch code has `members(result, treatment_role, slopes, floor)`. Give one full
   signature. Section 6's `reference` value set should also include the skip form's `None`.

## Remediation (rev 13)

| finding | adopted or rejected | section changed | reason for rejection |
| --- | --- | --- | --- |
| minor 1 | adopted | 3 (`nuisance.py` row lists the three keywords and the `statistics=False` call) | |
| minor 2 | adopted | 2.3, 5.3 (S1N row, product sentence, red-cell reading) | Number corrected to "at least 0.99 at any rate up to 0.04" (recomputed: largest passing count 449; 0.9935 at 0.04). The descriptive gate applies only when P0-d's upper bound is at most 0.04 (its largest admitted rate, 0.0354, passes at 1.000). Above that, S1N records the rate with no gate. A red descriptive gate gives the same output: above the cap, the statistic with no p-value and the measured rate; the docs say the fallback does not hold 0.05 at the member level and point to `draws=`. |
| minor 3 | adopted | 2.3 skip form, 3 `nuisance.py` row, test 32(k) | The skip form branches before seed resolution: no `resolve_assessment_seed`, no entropy mark, `seed=None`. |
| nits 1-5 | adopted | 32(k) (both critical-value pairs: 2.2414 vs 2.4977 and vs 2.6383); S1N threshold column ("the descriptive form, 2.3"); 5.4 fragment joined; W1 witness moved to 32(c), and the test asserts that the sweep includes a drawing kind (`known_score` or `drtmle`); one `members` signature, matching the row branch's keywords plus `seed`, `draws`, `statistics`, and `reference` None in sections 3 and 6 | |
