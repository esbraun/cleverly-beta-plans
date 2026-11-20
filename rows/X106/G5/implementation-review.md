# X106 G5 implementation review

Independent Opus medium subagent, 2026-11-20, on cleverly-tmle `claude/x106-part-g5` at
`69a39e3cd` against [the comparison plan](comparison-plan.md) rev 4.

**Verdict: READY AFTER FIXES** (one major finding, fixed).

## Findings

1. major: the learner clause of a structural control with a non-binomial outcome named the
   outcome learner, while the refit used the regression learner.
2. minor: witnesses.
   - (a) the G5g witnesses use `dummy_outcome` where the plan named a generated test; the
     substitution was not recorded.
   - (b) no witness shows a refit's value changing when the band is dropped (a nonzero witness).
   - (c) no witness covers the learned-rule refit paths (`subset`, `bootstrap_stability`).
3. minor: the clustered plasmode witness used sorted cluster labels, so it could not tell a
   stable argsort split from a run-length split.
4. nit: `_point_generated.py` assumed integer label codes without saying so.
5. nit: the static-regimen panel size was a literal `10`; the reachability guard had no comment.
6. nit: `swapped` was computed twice, once in `_future_treatment_fit` and once in the clause.
7. nit: the clustered equality witness compares values at the truth level only.

## Resolution (`a288fdbf8`)

1. Fixed: `_control_learner_clause(..., structural=)` names `regression_learner` for a
   structural non-binomial control; `test_g5b_a_structural_continuous_control_names_its_regression_learner`.
2. (a) Recorded in a `G5G_TESTS` comment and in the acceptance packet: `dummy_outcome` runs the
   same `_empirical_draw` path. (b) Not added, a deviation recorded in the packet; the
   acceptance pairs compare every refit value bitwise between baseline and candidate instead. (c) Added
   `test_g5g_a_held_rule_refits_with_the_bandless_estimator`.
3. Fixed: the witness permutes cluster labels.
4. Fixed: comment.
5. Fixed: imports `MIN_OBSERVATIONS`; the guard is documented as defensive.
6. Fixed: `_future_treatment_fit` returns `swapped`, and `_control_swaps` is the one source.
7. Kept, noted in the packet: every acceptance pair also checks all values bitwise.

Targeted tests after the fixes: `tests/unit/test_refuter_input_reuse.py` 27 passed, 1 skipped;
ruff and mypy clean.
