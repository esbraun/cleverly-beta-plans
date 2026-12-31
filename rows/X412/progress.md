# X412 progress

## Current state

- State: [plan rev 1](plan.md) written, waiting for independent review.
- Branches: none in cleverly-tmle.
- Open PRs: none.
- Running jobs: none.
- Open decisions: none. The plan's section 9 has four questions with a recommended answer for the reviewer.
- Next step: check the review's findings by running its scripts, amend the plan, then build.
- What X413 can rely on: plan section 3, "What X413 gets from this row".

## Log

One dated entry per step, newest last.

- 2026-12-31: row opened.
- 2026-12-31: plan rev 1. Prototype and its output are in [evidence/plan](evidence/plan/proto.py). `python proto.py LAW DATASETS DRAWS` runs one law; 0 draws gives the
  interval's true coverage. `coverage-*.txt` came from an earlier group rule; only their true-coverage column is used.
