# X221 progress

## Current state

- **State:** Part A of [plan.md](plan.md) rev 4 is implemented (2026-12-22): the target check, the
  declarations of every curve row, tests, docs and three re-executed tutorials. The implementation review's
  findings are fixed (`impl-review.md`, Remediation); the repeat review (`impl-review-2.md`) found no blocker or major, and its four minors are fixed.
- **Branch:** cleverly-tmle `claude/project-thread-q1n3cw`, head `16e88466`, based on main `4940e26b`.
- **Open PRs:** none. The draft body of PR A is [pr-body.md](pr-body.md).
- **Running jobs:** none. No study run is needed (plan section 6).
- **Hold:** open no cleverly-tmle PR until the coordinator says that the 0.2.12 release PR (#1260) is in.
- **Next step:** wait for the coordinator to release the 0.2.12 hold, merge main if it moved, run the targeted tests, open PR A.
- **After PR A merges:** open a new row for a study that calibrates the risks this row marks experimental
  (plan section 9), then Part B.

## Differences from the plan

- `MeasuredTarget` has no `cell` field. `tests/unit/test_measured_target_inventory.py` ties each declaration
  to the scored cells of the committed artifacts instead, in both directions.
- The summary gained a reason kind, `target`, because the old sentence ("a feature the study does not
  cover") was false for these labels.

## Notes for Part B

- The end-of-study rows are pinned by name in `UNDECLARED` of the inventory test. Part B declares their
  targets and empties that list. Working-model rows hold coefficients and stay undeclared.
- `row.targets is None` means undeclared, and `()` means that nothing was measured.
- The weekly, separable-effects and discharge tutorials sit at their 2,000-word limit, so a new label
  sentence belongs in a Details dropdown.
