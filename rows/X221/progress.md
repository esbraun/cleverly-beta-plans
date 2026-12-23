# X221 progress

## Current state

- **State:** Part A of [plan.md](plan.md) rev 4 merged as cleverly-tmle PR #1264 (`2d05ab21`, 2026-12-22).
  Its reviews are `impl-review.md` and `impl-review-2.md`. Part B is open as PR #1274.
- **Part B:** built from [plan-b.md](plan-b.md) rev 2 and reviewed twice in [impl-b-review.md](impl-b-review.md).
- **Open PRs:** cleverly-tmle #1274 (Part B), and #1271 (the memory fix for issue #1268).
- **Next step:** merge both when CI is green, check main's run, then `python tools/plans.py close-row X221`.
- **Other work:** row X316 owns the study of the risks that Part A marks experimental, and X317 the `G42.*` rows.

## Differences from the plan

- `MeasuredTarget` has no `cell` field. `tests/unit/test_measured_target_inventory.py` ties each
  declaration to the scored cells of the committed artifacts instead, in both directions.
- The summary gained a reason kind, `target`, because the old sentence ("a feature the study does not
  cover") was false for these labels.
- Part B: `G05.in_sample` declares the point estimate of always alone, because the difference cell of its
  percentile interval is red. The red cell of the limit `mtp-longitudinal-limits` is `categorical_mtp`, so
  the limit moved from `G10.continuous` to `G10.categorical`.
- `docs/user-guide/longitudinal.md` called a 12-cluster fit `supported`. It read experimental before X221 too,
  because `G07` measured no fewer than 20 clusters. The page is corrected in PR #1274.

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
