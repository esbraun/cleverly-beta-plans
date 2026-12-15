# X153-F2 fix plan (rev 2): state a selector search's fit count before it runs

Finding: [X153-F2](../../../../external-review/library-audit-2026-12-06/findings/X153-F2.md).
Branch: cleverly-tmle `claude/x153-f2-f8`. Rev 2 folds in the plan review (`review-1.md`).

## Change

1. **In `_cost_check.check()`**, which `TMLE.fit` already runs before its first learner (CTMLE
   inherits it): nested fits (refits, bootstrap replicates, `rank_exposures`, workers through
   `carry_mark`) are skipped and `_plan_quietly` restores random state and silences warnings.
   Behind a class flag on the engine (`_cost_search_count = True` on `CTMLE`, as
   `_cost_serial_work` does), and *before* the early return on an empty `_cost.COSTS` and
   independent of `may_use_default`, read the plan's existing collaborative search record
   (its learner-fit count, no new counting) and warn with `CostWarning` when it passes
   `SEARCH_FIT_LINE = 100_000` top-level learner fits, whatever the strategy.
2. **Message**: "this collaborative search plans [up to] N top-level learner fits (P mechanism
   fits per branch over p' = K encoded mechanism columns, B branches); strategy='ordered' plans
   about M, strategy='lasso' fits no treatment learner in its search, patience= stops a path
   early; planned_fits gives the count". "up to" when the record is an upper bound
   (`patience=`). M is derived from the record (p' + 1 sets per branch plus the logistic
   preorder), not planned again. With the default library the per-member count is stated too.
3. **One warning per fit**: when the priced time check would also warn, the two statements go
   in one `CostWarning`.
4. **The line** is a count (implementation: the empty set fits no learner, so the search fits
   p'(p'+1)/2 sets per branch and the default greedy search crosses the line at about 90 numeric
   covariates; at 100 it plans 126,250): the default greedy search at 100 numeric covariates plans about 126k
   top-level fits, so the warning names the quadratic search at the width where it first
   matters. It makes no claim about time below the line (a slow learner can take hours under it).
5. `CostWarning` docstring and the docs: `methods-learners.md` strategy table (greedy:
   p'(p'+1)/2 + 1 models per branch over the encoded columns; about 1.6M fits at 100,000 rows
   and 100 covariates, 355 encoded), the technical reference's cost row and variations (formula
   (p'(p'+1)/2 + 1) x (V_outer + S(inner + 1)), the warning and line, the cheaper strategies).
6. Tell X138, through the coordinator, that `default_core_hours` is None at R0 for TMLE, C-TMLE
   and DR-TMLE.

## Tests

- warns before any learner fits (warning as error, spy count 0) with the line monkeypatched under
  a small greedy plan; the message holds the `planned_fits` count; "up to" under `patience=`;
- a discrete or learners search over the (lowered) line warns too; under the line nothing;
- a refit, a bootstrap replicate and `rank_exposures` candidates do not warn (nested);
- silenced, the result is bitwise the result without the check; one warning when both checks fire
  (simulated with a stub price).

Study moved: none.
