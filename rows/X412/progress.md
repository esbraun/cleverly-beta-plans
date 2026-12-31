# X412 progress

## Current state

- State: [plan rev 2](plan.md) written after round one, waiting for round two of the independent review.
- Branches: none in cleverly-tmle.
- Open PRs: none.
- Running jobs: none.
- Open decisions: none. The plan's section 9 has five questions with a recommended answer for the reviewer.
- Next step: check the findings of round two, then build. If a blocker is still open then, stop amending and take the simplest safe form (`guide/early-challenge.md`, Stop).
- What X413 can rely on: plan section 3, "What X413 gets from this row".

## Log

One dated entry per step, newest last.

- 2026-12-31: row opened.
- 2026-12-31: plan rev 1. Prototype and its output are in [evidence/plan](evidence/plan/proto.py). `python proto.py LAW DATASETS DRAWS` runs one law; 0 draws gives the
  interval's true coverage. `coverage-*.txt` came from an earlier group rule; only their true-coverage column is used.
- 2026-12-31: round one checked, all findings confirmed ([check](independent-plan-review-check.md)). Plan rev 2 with a new prototype in [evidence/plan-2](evidence/plan-2/proto2.py): `python proto2.py LAW DATASETS DRAWS`.
  It imports `proto.py` beside it. `run1.txt` stopped at the time limit before its last law, and that law ran again into `thinfold.txt`. Its line for `opposite` is a fault of the law's own learner and is replaced by `run3.txt`.
