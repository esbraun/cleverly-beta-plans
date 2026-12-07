# X155-F1 progress

## Current state

- State: PR cleverly-tmle #1035 open (branch `claude/project-thread-qmmow1`, base main
  `4e57880a`); 1,232 Riesz tests pass locally; witnesses fail on main. Review 1: one major
  (later-regimen witness) fixed in 726e8889; repeat review running. Next: CI green, admin merge
  (merge commit), tell the coordinator.
- Branches: cleverly-tmle `claude/project-thread-qmmow1`.
- Open PRs: cleverly-tmle #1035.
- Running jobs: none.
- Open decisions: none.

## Log

- 2026-12-07: reproduced (p01, 6 GB cap: MemoryError in `Tensor.terms`); fixed; mechanical
  fix, so no separate plan (plan section 6).
- 2026-12-07: implementation review 1 (review-impl-1.md): M1 fixed with a witness; m2 waiver reworded; m1 accepted (node loop is plan_regimen_dictionaries' own; draws differ only in folds). PR #1035 opened.
