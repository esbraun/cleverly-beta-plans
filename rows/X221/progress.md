# X221 progress

## Current state

- **State:** Part A of [plan.md](plan.md) rev 4 merged as cleverly-tmle PR #1264 (`2d05ab21`, 2026-12-22).
  Its reviews are `impl-review.md` and `impl-review-2.md`. Part B is under way.
- **Part B:** [plan-b.md](plan-b.md) rev 2, reviewed in [plan-b-review.md](plan-b-review.md) (0 blockers, 2 majors, built in).
- **Open PRs:** none. **Running jobs:** none.
- **Next step:** implement plan-b.md on cleverly-tmle branch `claude/project-thread-5lwwfq`.
- **Other work:** row X316 owns the study of the risks that Part A marks experimental.

## Differences from the plan

- `MeasuredTarget` has no `cell` field. `tests/unit/test_measured_target_inventory.py` ties each
  declaration to the scored cells of the committed artifacts instead, in both directions.
- The summary gained a reason kind, `target`, because the old sentence ("a feature the study does not
  cover") was false for these labels.

## Part B

The end-of-study regimen rows declare no targets, so their label describes the configuration alone.
They are pinned by name in `UNDECLARED` of the inventory test.

1. Build the inventory: map each row's primary scenarios and calibration cells in `PRIMARIES`, `CELLS`
   and `REPEATED`. Many of the cells already sit in `ELSEWHERE` as "end-of-study rows"; move them. Both
   placement tests then cover every study that joins.
2. Declare the targets in `_measured_targets` (`src/cleverly/_support_rows.py`) and take the rows off
   `UNDECLARED`. Working-model rows hold coefficients: they stay undeclared, and the list becomes theirs.
3. Resolve what plan section 1 warns about: a fit with `simulated_rules` evaluates rules on simulated
   histories, so a plan with a rule node stays `rule` whatever it assigns on the observed rows.
4. Existing tests, tutorials and examples that print `supported` on end-of-study fits will move. Expect
   more of them than in Part A, since these are the common fits.
5. Docs: extend the tables of "Which estimates a support row covers" in `longitudinal-tmle.md`, and remove
   the sentences there and in the user guide that say end-of-study fits are not checked by target.
6. Review the plan of Part B first if the inventory shows a case that the rule of plan section 2 does not
   settle. Then implement, review, and open PR B.

Notes:

- `row.targets is None` means undeclared, and `()` means that nothing was measured.
- When a method-evidence page gains a limit, update its count in `validation-grid.md`, and run
  `pytest tests/unit/test_method_evidence.py -k TheMethodEvidenceGrid` (40 seconds). The whole module does
  not finish in 10 minutes on a cloud container.
- The weekly, separable-effects and discharge tutorials sit at their 2,000-word limit, so a new label
  sentence belongs in a Details dropdown. Re-execute a tutorial whose printed labels move.
