# X80 design review 4: `option-ratio-trim-hazard` (declared at cleverly-tmle f657097)

**Verdict: queue as is.** 0 blockers, 0 should-fix, 0 nits. Design review 3's S1 and N1 are
resolved as written. The cap and its exit say the same thing in every place that states them, the
new `ValueError` cannot move a declared figure, and R and the gated figures are unchanged.

Scope (narrow): `git diff 9e604b0..f657097` (README, `regenerate.py`, the design test), plan
section 5 "Replicates" and section 8 step 4. Nothing else was re-reviewed. I ran
`tests/unit/test_option_ratio_trim_hazard_design.py -k "PreReadCap or TestTheSizes or PreRead"`:
17 passed and 20 skipped (the pilot readings). I ran neither suite, the pilot nor the study.

## Design review 3's findings

| finding | status | evidence |
| --- | --- | --- |
| S1 pre-read exit not total below the ceiling | **resolved** | **Declared in one place:** `regenerate.py:157` `R_MAX = 4_600`, and the design test reads it (`R_MAX = regenerate.R_MAX`), so the two cannot drift. **Same exit everywhere:** the `regenerate.py` pre-read (lines 132-142), plan 5 "Replicates" and the README state section all say three things. A value above the ceiling, a count above `R_MAX`, or no count is a finding before the run. It takes the red-row end (D1 to D3, then plan review). Neither R nor a tolerance moves to pass it. The README gives that end as "the same end as a value above the ceiling", which is consistent. "Always met" is gone from all three. **Test:** `test_the_pilot_rule_keeps_the_declared_count` asserts `pilot_count(summary) is not None` (that is, a count exists and is at most `R_MAX`) before it runs the unchanged `max(PLANNED_REPLICATES, count) == properties.REPLICATES`. `capped_count` maps both kinds of `ValueError`, the sizing function's "no size" and `replicate_rule`'s "no count", to `None`. `TestThePreReadCap` pins uniform 0.12 SD at the cap (4,600 == `R_MAX`), 0.05 SD at 1,200, and alternating ±0.04 / ±0.05 / ±0.06 at 3,000 / 18,400 / none. These are review 3's figures, and the test asserts that each value lies inside the ceiling. The plan quotes the ±0.05 and ±0.06 witnesses with the same numbers. |
| S1 `ValueError` past 50,000 | **cannot change a declared figure** | The guard runs after `count += PROPERTY_STEP`, and only when `count > MAXIMUM_REPLICATES` (50,000). Every count up to 50,000 is still tested, and any count that returned before still returns the same value. The only change is that a search that would have looped past 50,000 now raises. Every declared figure is at most 4,600: 1,200 at planning, 4,600 at the ceiling, and the `at_zero` / `at_plan` group reads at a 200-draw pilot (`TestTheSizes`, which passes). |
| S1 R and gated figures unchanged | **confirmed** | The diff touches no study module, `properties` or `tests/studies` file. `properties.REPLICATES` and the rules are untouched. `test_the_rule_is_met_at_the_uniform_ceiling` keeps 4,600, and the planning test keeps 1,200. |
| N1 registration bindings | **resolved** | Plan section 8 step 4 states the registration step: run the binding search and commit `tests/canonical/clause-bindings.csv` rows with a witness or a stated reason for every clause used. It names `hazard_trim_necessity`/`limit equivalent`, `bias equivalent` and `bias discriminated`, and it says why the rows cannot land before the run. No row is added now, as review 3 advised. |

## New findings

None.
