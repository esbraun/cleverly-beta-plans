# X321 progress

## Current state

- State: the plan phase is done. [plan.md](plan.md) rev 3 is the plan to implement. Two reviews are closed
  ([1](plan-review.md), [2](plan-review-2.md)). No cleverly-tmle code is written.
- Branches: the work goes on cleverly-tmle `claude/project-thread-h6frex`, started from main. The plan cites `6a08da3d`.
- Open PRs: none.
- Running jobs: none.
- Open decisions: none.
- Waits for: nothing. X237 part B edits the same width clause (plan section 8); whichever lands second merges main and keeps both.
- Next step: step 1 of plan section 8 (scope A, B, C and E with their tests, `_OVB_LEVELS` at .975 for every rule), then an
  implementation review. Then study D: module, design test, pilot, declaration, design review, and a run-only thread.

For the implementer:

- [evidence/repro.py](evidence/repro.py) shows every fault and should read differently after step 1. It holds the
  fits for the witnesses of plan section 4.
- [evidence/size.py](evidence/size.py) gives the pass probabilities of study D. Move its method into the design test.
- An E-value report is cached on the fit, so each `alpha_sig` needs a fresh fit in a test.
- The strata of an E-value by stratum must be among the covariates.

## Log

One dated entry per step, newest last.

- 2026-12-23: row opened.
- 2026-12-23: finding rechecked at `6a08da3d` and plan rev 1 written.
- 2026-12-23: review 1 fixed in plan rev 2; study D resized to 20,000 draws; X326 opened.
- 2026-12-23: review 2 found no blocker or major; its minors are fixed in plan rev 3. Handoff written.
- 2026-12-23: implementation phase claimed by its thread.
