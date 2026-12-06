# X156 Continuous modified treatment policies and densities

Audit row of the [adversarial library audit](../../external-review/library-audit-2026-12-06/README.md)
(Eric, 2026-12-06, first priority; roster approved 2026-12-06 21:46Z). Wave 2. The plan is
this row's plan: no separate plan or plan review for the audit phase (plan section 5).

## Scope

- Checklist types: T4, plus the common checklist C1 to C7 (plan sections 2 and 3).
- Owns: MTP estimands, `interventions/` policy classes and support checks, `learners/density.py`, `learners/density_ratio.py`, `estimators/_tuned_policies.py`, `_ratio_route.py`.
- Symbols and modules: the `## X156` section of
  [symbol-map.md](../../external-review/library-audit-2026-12-06/symbol-map.md); tutorials as the
  [roster](../../external-review/library-audit-2026-12-06/roster.md#tutorials) assigns them.
- Extra focus: binned density and the sparse route at p = 100; vector treatments.
- Its scale evidence feeds X142: write `rows/<X13x>/audit-evidence-X156.md` (plan section 7).

## First steps

1. Read the plan sections 1 to 7 and the reading list of section 5. Wait for X145's harness before running scale cells (C1 to C5 can start at once).
2. Write `promises.md` (C1), then probes in `probes/`, findings as one file each in the plan's
   `findings/` folder, and `coverage.md`, pushing after each step through plans PRs.
3. Findings review (plan section 5), then the fix-table entries `X156-F<n>` for confirmed
   blockers and majors; the row stays open with status "fixing" until they are done.
