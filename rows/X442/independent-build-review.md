# X442: independent review of the build

**Verdict: amend by one addition.** Read at cleverly-tmle `4c1124c7`, and tested together with X436 on PR 1413's head `5f35fa4f`.

Points 1, 3, 4 and 5 are right. The older loop is gone, a request reads its own arms, a stratum's training part of a fold is checked before any learner, and the test now has an unused arm that succeeds.

**Point 2, the open question: refuse early.** A guarded fit trains, stores and shows reductions for every arm, and a loaded fit can retarget to any of them. So an unused arm without weight cannot be fitted around. Today `ey0` with arm 1 weightless ends in "Sample weights must contain at least one non-zero number", with and without strata and missing outcomes. Before any learner, refuse an arm of a guarded fit that has no row with weight in the sample, a stratum or a training fold, also when the request does not use it. Name the arm and the remedy: delete its rows, give them weight, or fit `TMLE` (`guard=()`). The same check covers the `ZeroDivisionError` with missing outcomes.

When a whole stratum has no row of an arm, a declared fallback still refuses it for a request that does not use it. That is the old behaviour and it stays.

## Final reading

The early refusal at `d8e3f25c`, joined with X436: clear, no findings. Two tests from before this change were then repaired for the new count of weighted rows, and that repair was read and found right.
