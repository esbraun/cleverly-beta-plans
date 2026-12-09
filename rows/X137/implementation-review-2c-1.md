# X137 part 2c implementation review 1

Reviewer: Opus 5.5 medium, on cleverly-tmle `claude/x137-part2c` @ 1572c064 against
`claude/x137-part2b` @ 55f03a8b (plan `plan-f5-walk.md` rev 2). Goldens regenerated at base by
the reviewer: byte-identical. Verdict: READY WITH FIXES.

## Findings and remediation (be451029)

1. Block size (major, performance). `_WALK_BLOCK = 65_536` made the 30k attribution one block,
   so the row-local restructure saved nothing there (37.4 designs). Timed on a synthetic walk at
   30k: 4096 rows 3.5 s and 3.78 cells against 5.17 s and 11.2 cells at 65,536, bits unchanged.
   Fixed: 4096, comment states why.
2. Golden coverage of the lazy path (minor, test). `walk_records` read the start state's arrays
   first, so later records reused arrays it had filled whole and never checked the blocked fill
   for the start state. Fixed: the start state is recorded last.
3. Pooled memory bound (re-baseline, test; floor change reviewed here). The pooled hazard excess
   (pooled peak less node-wise peak, in stacks) rose to 0.88 (one fold) and 0.63 (cross-fitted)
   because the node-wise reference fell 0.345 stacks; the pooled peak itself is unchanged
   (2.168 against 2.167 stacks). Ruled: hazard bounds 1.0 and 0.8 (were 0.8 and 0.45); the
   mutation controls still exceed them (4.75 and 4.67; vstack control 1.79). Iterated mean
   unchanged. A shared-test edit, noted for the PR.

Optional, not taken: widen the laziness test to the msm, declared-rule and best fixtures (the
goldens at block sizes 1, 7, 16 and 10^6 already cover their values).

Targeted tests after the fixes: test_survival_memory, test_hazard_walk_blocks,
test_hazard_survival_mutations, test_hazard_full_cells: 119 passed.
