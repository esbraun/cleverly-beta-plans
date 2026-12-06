# X146 Learners, cross-fitting and the user-learner contract

Audit row of the [adversarial library audit](../../external-review/library-audit-2026-12-06/README.md)
(Eric, 2026-12-06, first priority; roster approved 2026-12-06 21:46Z). Wave 1. The plan is
this row's plan: no separate plan or plan review for the audit phase (plan section 5).

## Scope

- Checklist types: T14, plus the common checklist C1 to C7 (plan sections 2 and 3).
- Owns: `learners/` (not `torch/` or the densities), `SuperLearner`, `ModelSpec`, `CrossFitting`, `SplitPlan`, screeners, folds, `keep_learners`, `thread_limit`, `utils/parallel.py` and memory helpers.
- Symbols and modules: the `## X146` section of
  [symbol-map.md](../../external-review/library-audit-2026-12-06/symbol-map.md); tutorials as the
  [roster](../../external-review/library-audit-2026-12-06/roster.md#tutorials) assigns them.
- Extra focus: CatBoost, LightGBM and pipeline learners in every `ModelSpec` slot; NNLS and `nnloglik`; `nuisance_class` and B2; `n_jobs`.
- Its scale evidence feeds X138: write `rows/<X13x>/audit-evidence-X146.md` (plan section 7).

## First steps

1. Read the plan sections 1 to 7 and the reading list of section 5. Wait for X145's harness before running scale cells (C1 to C5 can start at once).
2. Write `promises.md` (C1), then probes in `probes/`, findings as one file each in the plan's
   `findings/` folder, and `coverage.md`, pushing after each step through plans PRs.
3. Findings review (plan section 5), then the fix-table entries `X146-F<n>` for confirmed
   blockers and majors; the row stays open with status "fixing" until they are done.
