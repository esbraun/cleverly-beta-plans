# X145 Audit harness, composition fuzzer and support cross-check

Audit row of the [adversarial library audit](../../external-review/library-audit-2026-12-06/README.md)
(Eric, 2026-12-06, first priority; roster approved 2026-12-06 21:46Z). Wave 0. The plan is
this row's plan: no separate plan or plan review for the audit phase (plan section 5).

## Scope

- Checklist types: (tools), plus the common checklist C1 to C7 (plan sections 2 and 3).
- Owns: `harness/` in this folder: the synthetic generator with truths, oracle learners, the instrumented L0 and L1 wrappers, the subprocess cell runner and recorder, the ladders; the composition fuzzer; the automated cross-check of support rows against the validation grid, `available_methods`, `capabilities` and the implementation matrix.
- Symbols and modules: the `## X145` section of
  [symbol-map.md](../../external-review/library-audit-2026-12-06/symbol-map.md); tutorials as the
  [roster](../../external-review/library-audit-2026-12-06/roster.md#tutorials) assigns them.
- Extra focus: a pilot of noise and CatBoost cost; the TMLE against one-step ladder check of C2 with its controls, statistically reviewed before use; a one-page "how to run a cell"; asserts wrapped and unwrapped learners take the same route on every route; judges nothing itself.
- It feeds no scaling row.

## First steps

1. Read the plan sections 1 to 7 and the reading list of section 5. This row builds the tools every other row uses; it judges nothing itself.
2. Write `promises.md` (C1), then probes in `probes/`, findings as one file each in the plan's
   `findings/` folder, and `coverage.md`, pushing after each step through plans PRs.
3. Findings review (plan section 5), then the fix-table entries `X145-F<n>` for confirmed
   blockers and majors; the row stays open with status "fixing" until they are done.
