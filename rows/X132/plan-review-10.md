# X132 Part A plan review 10

**Verdict: amend, then implement.** Rev 10 adopts every review-9 finding, and most of the fixes
hold against the code:
- The redraw cap and the cost model now rest on review 9's timing.
- `nuisance_models()` stays argument-free, which keeps the battery contract and the cache key `()`
  intact.
- The clustered rate is disclosed with all three LC rungs.
- The printed sentence depends on `reference`.

Two major findings remain, and neither needs a new P0 measurement before the plan is fixed:
- The "one cached computation" behind the accepted battery cost is false for `learners()`. That
  check calls `nuisance_diagnostics` directly, three times, so on an unseeded fit it prints
  p-values that differ from the `nuisance_models()` row.
- S1N's new member-level gate passes with probability 0.918 at the only measured rate. P0-d's
  2,000 fallback draws cannot resolve that rate well enough for the design test to set `R`.

Plan read: `rows/X132/plan.md` rev 10 at plans commit **`813f70e8`**. Diff read:
`git diff c6332c71 813f70e8 -- rows/X132/plan.md rows/X132/p0-reading.md`. Code read on the row
branch `claude/project-thread-nzzhpp` (`f903dcba`):
- `assessment.py:160-170, 285-400, 4161-4202, 6230-6250, 8056-8086`;
- `_assessment_cache.py:1-260`;
- `utils/random.py:71-83`;
- `validation/_learner_assessment.py:668-730, 860-900`;
- `validation/_weight_calibration.py:908-966`;
- `tests/unit/test_assessment_cache_budget.py:800-970`;
- `tests/studies/calibration_slope_warning.py:362`.

This is a narrow review. Earlier accepted items and Eric's decisions (`guide/decisions.md`,
2026-12-03) stand.

Counts: **0 blocker, 2 major, 8 minor, 4 nit.**

Script: `rows/X132/review10/s1n.py`, run with `/home/user/cleverly-tmle/.venv/bin/python -I`.
It computes the S1N and S3 pass probabilities and the `R` sweep, the Clopper-Pearson intervals of
the fallback's measured rates, and the tail counts at `B = 200 m`.

## Review-9 findings

| finding | status | note |
| --- | --- | --- |
| M-1 cost model and cap | **resolved**, with new major N-1 | `_IW_DRAW_CAP = 2 · 10^9` drawn indicators matches `cost.py`: 10.9 s / (2000 · 10^6) = 5.45 ns, and 1.08 s / 2 · 10^8 = 5.4 ns. The binary arithmetic is right: the reduction starts at `n = 5 · 10^5` (4,000 `n` = cap), the fallback at `1.25 · 10^6` (1,600 `n` = cap), and `n = 10^6` gives `B = 1000` ≥ 800, about 11 s. The cap sums over members, so 11 s bounds any fit's reading. The `reduceat` kernel is stated. The budgets are restated, and B2N is stated not to compute the reading (no fit-time caller of `nuisance_diagnostics` exists in `src/`). The claim that `validate_result`, `run_all` and `learners()` "share one computation" is false for `learners()` (N-1). |
| M-2 seed argument | **resolved** | Option (b) fits the code. `VALIDATION_OPERATIONS` and the `assess_result` refusal are untouched, the cache key `()` is correct because the reading records its own seed, and `accepts_random_state` stays false. The cache keeps an unseeded answer pinned, because `_classify` refuses eviction when `recording_marks()` saw fresh entropy (`_assessment_cache.py:147-160`, `:184-187`). It is saved with the result (`AssessmentCache` docstring), so "a saved and reloaded result shows the same p-values" holds. The `_QUICK` sweep kind (`drtmle`, `random_state=0`, `conftest.py:500`) is seeded, so `test_a_refit_marks_and_no_answer_the_rule_allows_does` stays green. Open: how `inverse_weight_calibration` passes `random_state`/`draws` (minor 5), and the capability row's `deterministic_from_saved` (minor 6). |
| M-3 fallbacks and sentence | **resolved in part** | S1N is a member-level gate on L1 at R = 10,000 with ceiling 0.01875. Its pass probabilities recompute (0.9970 at 0.0125, 0.9180 at 0.014), but 0.918 is the probability at the only measured rate (N-2). The clustered disclosure is complete: the three LC rungs match P0, as do the 0.0130 and 0.16% `IW_NOT_PSD` on the L1-type law, and the 0.66 at R = 3,200 recomputes (largest passing count 42, 0.6626). The redraw sentence is conditional, the `chi_square_large` note is added, and `draws=` exists. Open: `draws=` on a clustered member (minor 2), and the unconditional "exact" sentence (minor 3). |
| minor 1 M1 seam | **resolved** | `_observed_moment` appears in 2.3, section 3 and test 32(g). Its agreement with the draw routine is untested (minor 7). M1's study row does not name it (nit 2). |
| minor 2 `member` and `m` | **resolved** | `member(..., draws=None)` is set by `members`. |
| minor 3 budgets | **resolved** for 5.2 and 5.3 | 5.4 is stale (minor 8). |
| minor 4 streams and allowlist | **resolved**, with a contradiction | One child per member, the `_SAFE` entry and `0x5EED` are all in the plan. Test 32(c)'s "swapping the member order leaves each `p` unchanged" is false under positional `spawn` (minor 1). |
| minor 5 battery marks | **resolved** | Test 32(c) covers `validate_result` on an unseeded fit. |
| minor 6 learned-score size | **resolved** | C4 reads F1's fits and quotes 0.002 and 0.006. |
| nits 1-4 | **resolved** | The 2.4 paragraph, the `Wald` and `_iw_wald` names, the cap statement and the cost line are fixed. A new slip in the tail count is nit 1. |

## Major

**N-1. `learners()` does not share the cached reading. It recomputes the redraws up to three
times, and on an unseeded fit it prints different p-values from `nuisance_models()`.**

*Evidence.* 2.3 ("Battery cost, accepted") says that `diagnostics.nuisance_models()` is cached
per result, "so `validate_result`, `run_all` and the `learners()` check share one computation".
`validate_result` (`assessment.py:6241`) goes through the facade, so its reading is cached. But
`validation/_learner_assessment.py` calls the uncached function:
- `_calibration_check`, `:676`: `report = nuisance_diagnostics(result)`. Section 3 makes this check
  print each member's line and its `_iw_p` value.
- `_overfit_gap`, `:879`: `first, second = nuisance_diagnostics(result), nuisance_diagnostics(refitted)`.
  It reads only `_risk(...)`, so its two weight readings are discarded.

What this does:
- **Cost.** `learners()` repeats the reading three times beyond the cached one. At `n = 10^6` that
  is about 33 s of redraws that 2.3 does not count, and about 6.6 s at `n = 10^5`.
- **Consistency.** On an unseeded fit each call reaches `resolve_assessment_seed`, which draws a
  new root (`utils/random.py:81-83`). The `calibration` check's member p-values and findings can
  then differ from the `nuisance_models()` row on the same result. The printed `learners()` line
  and the diagnostics table would then disagree on whether a member is a finding near the
  threshold, and each call notes fresh entropy again.
- **Seeded fits.** The numbers agree, but the cost is still paid three times.

*Remediation.*
- `_calibration_check` reads `result.diagnostics.nuisance_models()` (cached) instead of
  `nuisance_diagnostics(result)`. Say so in section 3's `_learner_assessment.py` row.
- `_overfit_gap` needs only the slope and risk reports. Give `nuisance_diagnostics` a private
  keyword that skips the weight reading (`_weight_reading=False`) and use it at `:879`, for both
  `result` and `refitted`.
- Correct 2.3's sentence. Add to test 32(c) that the `learners()` calibration values (`_iw_p`)
  equal `nuisance_models().weight_calibration`'s on an unseeded fit, and that `learners()` makes
  exactly one reading. A counter on `_member_draws` works for the second check.

**N-2. S1N's pass probability is 0.918 at the only measured rate, and P0-d's 2,000 fallback draws
cannot pin the rate that the design test needs.**

*Evidence* (`s1n.py`). S1N gates the member level at R = 10,000 with ceiling 0.01875, so the
largest passing count is 156. Pass probability against the true rate:

| true member rate | 0.0125 | 0.013 | 0.014 | 0.015 | 0.016 | 0.017 |
| --- | --- | --- | --- | --- | --- | --- |
| R = 10,000 (plan) | 0.997 | 0.989 | **0.918** | 0.707 | 0.395 | 0.148 |
| R = 20,000 | 1.000 | 1.000 | 0.998 | 0.960 | 0.725 | - |
| R = 40,000 | 1.000 | 1.000 | 1.000 | 1.000 | 0.970 | - |

The only evidence on this path is review 9's prototype: 0.0140 over 3,000 draws. Its 99%
Clopper-Pearson interval is [0.0095, 0.0198]. Rev 8's chi-square on L1 at `n = 2000` gave 0.0160.
The table's 0.997 is at the reference rate 0.0125, which this asymptotic reference does not hold
at `n = 10^5`.

The plan has the design test "recompute every gated cell's probability at P0's measured rate ...
any cell below 0.90 has its R raised". S1N's row says "recomputed at P0-d's fallback rate". But:
- P0-d draws only 2,000 fallback statistics, whose 99% interval at 0.014 is [0.0086, 0.0214]. Over
  that interval S1N's pass probability runs from 1.0 to about 0. The recompute would pass or raise
  `R` on noise.
- S1N is missing from the list of the paragraph that names each cell's measured source ("S1, S3
  and S4 at P0-d's member rate, ...").
- At 0.014 the family's product falls from about 0.94 to about 0.86. At 0.015 it falls to about
  0.66.

A red S1N is handled: the path ships descriptive. But the plan should not declare a cell whose
expected outcome it cannot state.

*Remediation.* Pick one, and write it into 5.2 and 5.3:
- **(a) Measure, then size R.** Raise P0-d's fallback arm to 10,000 L1 draws at `n = 10^5`. At
  about 0.08 s each, that is about 0.22 CPU-hours. Add S1N to the design test's list at that rate,
  and size R from it. R = 20,000, about 0.45 CPU-hours, gives 0.96 at 0.015.
- **(b) Ship descriptive now.** Declare `chi_square_large` descriptive at the member level, with no
  finding above the fallback threshold and the measured rate printed. Keep S1N as a recorded
  member-level rate plus a 0.05 size gate.

Either way, restate the gated-cell product with S1N at its measured rate.

## Minor

1. **Test 32(c) contradicts positional streams.** `SeedSequence([seed, IW_TAG]).spawn(len(members))`
   gives member `i` the child at index `i`. If two members swap places, each gets the other's
   stream and its `p` changes. Test 32(c) asserts the opposite. The property 2.3 actually claims,
   that a member's `p` does not depend on earlier members' `B`, does hold. *Remediation:* key each
   child by the member's identity, for example `SeedSequence([seed, IW_TAG, code(name)])` with a
   fixed code per member kind and level. Otherwise, drop the swap clause and test that changing one
   member's `B` (via `draws=`) leaves the others' `p` unchanged. Name both `_SAFE` entries in the
   test (nit 3).
2. **`draws=` on a clustered member.** 2.3 says `draws=` "overrides the default, the cap and the
   fallback". Section 3 calls both chi-square references "the fallbacks". As written, a forced
   `draws=` on a clustered fit would run independent redraws, which 2.3 itself rejects because they
   ignore the within-cluster dependence. *Remediation:* state that clustered members keep
   `chi_square_clustered` whatever `draws=` is, and that `draws > 0` on a clustered fit either
   raises `ValueError` or is ignored with a note. Add the case to test 32(d).
3. **One "exact" sentence is still printed under every reference.** The `IW_CANNOT_SHOW` bullet
   "... declare them with functions=. Its p-value is exact only for a declared mechanism." stays
   unconditional. Under `chi_square_clustered` and `chi_square_large` the p-value is not exact even
   for a declared mechanism. The block is also printed "with each balance table with bands". The
   plan does not say whether the inverse-weight reference sentences appear there, where the
   references are `randomization`, `normal_clustered` and `normal_large`. *Remediation:* move "Its
   p-value is exact only for a declared mechanism" into the `redraw` branch, and state that a
   balance table prints 2.7's reference sentence and none of the inverse-weight ones. Extend test
   32(i) to the balance summary.
4. **`chi_square_large` resolves and records a seed that it never uses.** "Under
   `chi_square_large` the seed is recorded, because `draws=` may still force redraws." A forced
   `draws=` gives `reference = "redraw"`, not `chi_square_large`, so that branch draws nothing. On
   an unseeded fit it still notes fresh entropy and pins the cached answer. Balance's `normal_large`
   sets `seed` to None with no seed resolved (2.7). *Remediation:* resolve no seed under either
   chi-square reference, as balance does, and print the forced-draws hint without a seed.
5. **How `inverse_weight_calibration(random_state=, draws=)` reaches the reading is unstated.**
   `nuisance_diagnostics(result)` now takes no seed (section 3), but the standalone call needs the
   full family size `m` (1.1 item 3: "returns the same object"). Today it does exactly
   `nuisance_diagnostics(result).weight_calibration` (`_weight_calibration.py:966`). Followed as
   written, it would run the default redraws and then a second set with the caller's seed.
   *Remediation:* name the plumbing in section 3, for example private keyword-only
   `_weight_seed=`/`_weight_draws=` on `nuisance_diagnostics`, or `members(result, family_size,
   seed, draws)` fed from the slope count, and state that one call makes one reading.
6. **The `nuisance_models` capability row now says something false on unseeded fits.** The point
   rows keep `deterministic_from_saved=True` (the `_capability` default, `assessment.py:380-398`)
   and `cost="cheap"`. On an unseeded fit the reading is no longer determined by the saved
   artifacts: the seed exists only in the cached answer. The cache stays safe, because the marks pin
   the answer whatever the row says. But `assessment_capabilities()` reports a determinism that
   does not hold, and a reading of up to 11 s is listed as "cheap". *Remediation:* state the row
   either way. Keep `deterministic_from_saved=True` with a sentence that the seed is recorded on
   the reading and the answer is pinned, or set it per fit. Say whether `cost` moves to
   `"moderate"`.
7. **No agreement witness between `_observed_moment` and the draw routine.** The seam makes the
   observed statistic and the reference two separate implementations of one moment. A drift between
   them, such as a different weight, clip or group order, is exactly the mismatch M1 shows is
   detectable at large size. A small drift would show only as an S1 size shift. *Remediation:* add
   to test 32 that the draw routine applied to the observed indicator vector reproduces
   `_observed_moment`'s moment and `W` to `atol`, on a fixture with weights, unequal groups and a
   clipped row.
8. **5.4's cost omits redraws.** `tests/studies/calibration_slope_warning.py:362` calls
   `nuisance_diagnostics(result)` on every one of the 70,000 fits at `n = 2000`. Each fit now runs
   two members' redraws: about 0.12 s against the measured 0.025 s per fit, or about 2.3
   CPU-hours. 5.4 still says 0.5. That fits its budget of 4, but the line is wrong. Option (b) of
   N-1 removes the cost if `read` passes `_weight_reading=False`, since it needs only
   `_family_size`, which is label-free. Its eligibility count must not need the draws. Note too
   that the redraw does not change the slope study's verdicts, so it needs no regeneration on that
   account. *Remediation:* restate 5.4's cost, or skip the reading in `read`.

## Nit

1. 2.3, "Work count and cap": at `B = 200 m` the expected count in the tail at `α/m` is
   `200 m · 0.05/m = 10`, not "about five". The finding needs `k ≤ 9` at `m = 4`, `B = 800`.
   Balance's "five" is per tail of a two-sided band, but the inverse-weight Wald test is one-sided.
2. M1's row in 5.3 ("arm-1 weight `1/(1 − s)` in the observed statistic") should name
   `_observed_moment`, as review 9 minor 1 asked.
3. `test_every_generator_seeding_site_is_classified` matches each line containing `SeedSequence(`
   or `default_rng(`. A `spawn` line and a separate `default_rng(child)` line are two sites, so they
   need two `_SAFE` entries. 2.3 and test 32(h) say "the new RNG site".
4. 1.1 item 3 ("returns the same object") is true only on seeded fits, or with the recorded seed
   passed. Section 3 still lists `IW_CANNOT_SHOW` among the constants, but its text now depends on
   `reference`, so it becomes a function or a mapping.

## Remediation (rev 11)

| finding | adopted or rejected | section changed | reason for rejection |
| --- | --- | --- | --- |
| N-1 | adopted: `_calibration_check` reads the cached facade; `_overfit_gap` passes `_weight_reading=False` (eligibility only, no draws); 2.3's sentence is corrected; test 32(c) checks equal `_iw_p` on an unseeded fit and exactly one reading | 2.3, 3, 4 | - |
| N-2 | adopted, option (a) on its merits: P0-d measures the fallback over 10,000 L1 draws at `n = 10^5`. If the 99% upper bound is at most 0.01875, S1N is gated, with R sized to at least 0.90 at the measured rate (at most 40,000); otherwise the path ships descriptive before the declaration. S1N joins the design test's list, and the product is restated. Measuring first gives large data a tested path when the rate allows it, and avoids a red-cell lottery when it does not | 2.3, 5.2, 5.3 | - |
| minor 1 | adopted: streams keyed by member identity (`SeedSequence([seed, IW_TAG, crc32(name)])`); test 32(c) checks swapping members and changing one member's `B`; two `_SAFE` entries | 2.3, 4 | - |
| minor 2 | adopted: clustered members keep `chi_square_clustered`, and `draws > 0` on a clustered fit raises `ValueError`; test 32(d) | 2.3, 4 | - |
| minor 3 | adopted: the "exact" sentence moves to the redraw branch; a balance table prints only 2.7's reference sentence; test 32(i) | 2.12, 4 | - |
| minor 4 | adopted: both chi-square references resolve no seed | 2.3, 4 | - |
| minor 5 | adopted: private `_weight_seed=` and `_weight_draws=` on `nuisance_diagnostics` reach `members`, so the standalone call makes one reading; 1.1 item 3 is qualified | 1.1, 2.3, 4 | - |
| minor 6 | adopted: the point `nuisance_models` row sets `deterministic=False` and `cost` stays `"cheap"` (cached, capped at about 11 s); the implementer greps the battery for any branch on those fields | 2.3 | - |
| minor 7 | adopted: agreement witness, test 32(j) | 4 | - |
| minor 8 | adopted: `read` passes `_weight_reading=False`, which keeps the cost and `_family_size`; 5.4 states that the run at `f903dcba` stands, because the reference change leaves the label-free family size, and so every cell, unchanged | 5.4 | - |
| nits 1-4 | adopted: ten draws in the tail at `200 m`; M1 names `_observed_moment`; two seeding sites; `iw_cannot_show(references)` replaces the constant, and 1.1 item 3 is qualified | 1.1, 2.3, 3, 5.3 | - |
