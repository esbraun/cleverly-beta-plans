# X106 K4 implementation review

Reviewer: independent implementation review. Code: `/tmp/claude-0/wtk/k4`, branch
`claude/x106-part-k4` (commit `0f12bcb8`) against `b2cc2573`. Plan: comparison-plan.md rev 2.1.

## Verdict: READY

Every refusal decision and message matches the baseline. The findings below are nits and can be
fixed or left as they are.

## What was checked

- **Callers.** `_check_training_support` has three call sites: `TMLE._preflight_training_support`
  (tmle.py:3878; TMLE, DR-TMLE, C-TMLE outer, and AdaptiveIPTW through `super()` at
  iptw.py:1185) and two in `CTMLE` (ctmle.py:3044 for the selection partition, ctmle.py:3054 for
  the nested split on `data.subset(train)`). No subclass overrides it. Survival and longitudinal
  paths do not reach it. Natural-course and arm-indexed stacked fits return before it.
- **`clustered=False` implies `unit_of == arange(n)`.** Both `clustered` and `unit_of` are
  computed inside the function from the same `data` object, and both test `data.cluster is None`
  (tmle.py:564 and tmle.py:3960). `treatment` is 1-D for every kind (vector components are kept in
  `treatment_components`), and `_fitted_cells` returns per-row codes of length n. So
  `count_nonzero(rows)` equals `np.unique(arange(n)[rows]).size` exactly.
- **Uses of the count.** The count appears only in `< 2`, `== 0` and `< 2` tests, and it is
  printed only when it is below two (tmle.py:3963-3969, 3981-3996). Capping at 2 cannot change a
  decision or a message.
- **Label types.** Integer and unsigned labels use the early-exit path. Float (including NaN),
  bool, object and str labels fall back to `np.unique`, so they behave exactly like the baseline
  (including any TypeError on unorderable object labels). Empty selections return 0 on every
  path. Weights and folds do not enter the count.
- **Fuzz.** 20,000 random cases (int64, int32, uint8, float with NaN, object, str, bool, and
  unclustered) compared against the full `np.unique` count found 0 disagreements
  (`scratchpad/review-k4/fuzz.py`). Imports were confirmed to come from the worktree.
- **Tests.** The new file passes (46 tests). Six existing refusal files pass: vector density
  route, fold policy rules, constant target, summary/message accuracy, split plan, and learned-rule
  persistence (336 tests). I checked the witnesses against hand-made mutations:
  - Always returning 2 for integer labels is caught by the one-cluster `[0, 1]` case.
  - Dropping the non-integer guard is caught by the NaN case.
  - Hard-coding `clustered=False` at the call site is caught by the public fixture "an outcome
    class in one cluster".
  - The work guard catches a fallback to `np.unique` on either fast path.
- **Linters.** ruff check, ruff format and mypy are clean on both files.

## Findings

1. **Low (maintainability), tmle.py:3960.** `clustered = data.cluster is not None` repeats the
   test that `_independent_units` already makes. Failure scenario: a later change makes
   `_independent_units` return non-arange units without a cluster, for example after dropping
   rows. The helper would then count rows, not units, and no fast-suite fixture covers that
   change. Fix: derive the flag from the value already returned (`clustered = unit == "cluster"`),
   or have `_independent_units` return the flag.
2. **Nit (docstring), tmle.py:569.** `_units_up_to_two` has no `Parameters` or `Returns` section,
   while its neighbour `_independent_units` has both. numpydoc validation does not run on this
   private function, so the build is not affected. Fix: add the sections to match the
   neighbouring helpers.

## Response (implementer)

Both findings fixed in `claude/x106-part-k4` before any K4 pilot ran: the call site now reads
`clustered = unit == "cluster"` from `_independent_units`, and `_units_up_to_two` has Parameters and
Returns sections. `test_training_support_counts.py` passes; ruff clean.
