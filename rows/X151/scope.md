# X151 Point sampling designs

Audit row of the [adversarial library audit](../../external-review/library-audit-2026-12-06/README.md)
(Eric, 2026-12-06, first priority; roster approved 2026-12-06 21:46Z). Wave 3. The plan is
this row's plan: no separate plan or plan review for the audit phase (plan section 5).

## Release checks

Track 0.2.11 on [release PR 1154](https://github.com/esbraun/cleverly-tmle/pull/1154).
The [handoff](progress.md) lists the outstanding checks. Preserve historical pilot inputs
when reviewing regenerated records. Test the shipped estimator separately where the
inference rule changed. The release excludes the deferred reruns listed in the handoff.

## Scope

- Checklist types: T1, plus the common checklist C1 to C7 (plan sections 2 and 3).
- Owns: two-phase and case-control (`estimators/two_phase.py`), weights (`data/weighting.py`), clusters and the few-cluster floors, `ReplicateDesign` (`data/replicates.py`).
- Symbols and modules: the `## X151` section of
  [symbol-map.md](../../external-review/library-audit-2026-12-06/symbol-map.md); tutorials as the
  [roster](../../external-review/library-audit-2026-12-06/roster.md#tutorials) assigns them.
- Extra focus: declared sampling never replaced by a learned one; replicate variance at R0.
- Its scale evidence feeds X136: write `rows/<X13x>/audit-evidence-X151.md` (plan section 7).

## First steps

1. Read the plan sections 1 to 7 and the reading list of section 5. Wait for X145's harness before running scale cells (C1 to C5 can start at once).
2. Write `promises.md` (C1), then probes in `probes/`, findings as one file each in the plan's
   `findings/` folder, and `coverage.md`, pushing after each step through plans PRs.
3. Findings review (plan section 5), then the fix-table entries `X151-F<n>` for confirmed
   blockers and majors; the row stays open with status "fixing" until they are done.
