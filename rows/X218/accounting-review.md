Merge after fixes. No accounting changes required. Require green full-ci including Linux RSS before merge.

Blockers 0, majors 0, minors 0, nits 0.

Reviewed audit/x218 `dfc67c7f42a..adcc87b0008` against memory-plan.md Rev 2 at `b69c049ada80`. Supplemental review covers the five changed files only.

## Verified, no finding

- In atmle.py:3649–3697 the task list, raw arrays, fitted outer stacks and map results remain live. The pair dictionary and outer list reuse references. For 301 rows and three folds, CV has six index partitions and four prediction copies including the stack. At eight bytes per index the complete charge is 110,768 bytes and the masked charge is 139,664. Pooled uses three partitions and two copies, or two index vectors with one fold. The implementation uses the native index size for flatnonzero and int64 for every. Both source columns and all three optional values count.
- The planner, fitter and alternative basis receive mask presence. Both parallel routes add the charge once, outside the fold maximum. Serial selection and the later working-unit refusal remain unchanged. At 60,000 complete rows and five folds, 36,000,000 bytes bring the prediction to 902,300,640. This is arithmetic only. The previous measurement does not identify the limiting phase.
- Both shared test edits are necessary. The parallel tests measure the real map, check the one-byte boundary and both branches of the fold maximum, and use zero only for isolated work. In memory I subtracted one eight-byte value per row. Both masked CV and single-fold complete pooled controls failed at test_atmle_parallel.py:170. The 16/4/3/1 GiB ladder retains every assertion and adds the masked three-worker case. Taking the same maximum after exposing both phases preserves the Linux bound, startup, worker identity and growth checks. No factor, 320 MiB allowance, floor, tolerance, exemption or red cell changed. The streamed test updates the required argument and checks the public plan against an actual two-worker route.
- Implementer reports seven failures before correction and 26 Windows passes with four Linux skips afterward. Linux startup, both CV sizes and the isolated solve remain CI gates. No new interpreter-sensitive syntax or floating tolerance. The integer-thread guarantee and unrestricted near-tie qualification stand.
- Worktree docs impact passed after adding the trial guide waiver. Lines 201–202 still describe the fixed-thread example and link to the updated reference. No other waiver or map edit in scope. Reference and planner distinguish retained predictions from learner training. No sibling route implementation found.
- No learner class or settings reads added, learner shipped, certification implied or learner guidance changed. No change to targets, inference, support, refusals, validation, sweep or plot kinds. No interval or remainder change. _atmle_laws.py:903 leaves selection serial and adaptive_tmle_trial.py:490 parallelizes replications. No provenance action, recorded-before entry or study rerun required.
- Independent Windows run of test_sweep_coverage.py and test_plotting_result_matrix.py with one native thread and -n 0 passed all 1,653 cases with 76 warnings.

## Findings

None outstanding.
