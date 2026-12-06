# X172-F10 fix plan: refuse a negative control that the adjustment set determines

Finding: [X172-F10](../../../../external-review/library-audit-2026-12-06/findings/X172-F10.md)
(F6(b), the constant control, folded in). Code branch (cleverly-tmle): `claude/x172-f10` from
main after the F2 PR, shipped with F1 in one PR.

## Change

1. `_refuse_negative_control_design` (`validation/refute.py:1402`) runs the adjustment-column
   match and `_control_residual_reason` for every `negative_control_kind`, not only
   `"pre_treatment"`. Why it holds for the default kind too: if the control `N` is (nearly)
   `f(W)` for the adjustment set `W`, then `E[N | A, W] = f(W)` for every arm, the contrast is 0
   whatever the confounding, and the test can only report rounding error. A post-treatment
   control that the baseline determines carries no information about bias either. Point fits read
   the covariates; longitudinal fits read the baseline (`_adjustment_set`), against which an
   end-of-study control's contrast vanishes. The texts lose the word "pre-treatment" where the
   kind is the default. `negative_control_floor` (default 0.01) applies to both kinds; its
   docstring says so.
2. The constant control (F6(b)) is the `total <= 0` branch of `_control_residual_reason`, now
   reached on the default kind. The `future_treatment` constant check keeps its own text.
3. A numerical guard on the Wald test (`refute.py:~6972`): when the control fit's standard error
   is below `1e-8` times the control's standard deviation on the analysis rows, `z` and the
   p-value are NaN and `withheld` names the reason. This keeps a rounding ratio from printing
   whenever a near-degenerate control passes the floor (e.g. a floor the user lowered).
4. `planned_refits` raises the same refusal (it runs `_refute_preflight`).

## Tests (targeted)

- `tests/unit/test_refute_negative_control.py` (or the existing NCO module; checked at
  implementation): a point fit, in sample and cross-fitted, refuses `W1`, `2 W1 - W3` and a
  constant control under the default kind, before any refit (a counting learner sees no fit),
  and `planned_refits` raises the same record; a control `W1 + e` with `var(e)/var(W1)` = 0.5 still
  runs (power witness: the check does not refuse informative controls). Mutation control: with
  the kind gate restored the default-kind cases return a z (the test asserts the refusal, so the
  mutation fails it).
- A longitudinal fit (the panel fixture used by the existing pre-treatment refusal tests): the
  baseline column as a default-kind control refuses.
- The Wald guard: a stub control fit with `plugin_std_error = 1e-18` gives NaN z and a withheld
  reason; at `1e-3` it gives the z.
- Run: the NCO test modules, `test_planned_refits.py`, `test_refute_checkpoint.py -k negative`,
  `test_capability_row_predicates.py` (the capability rows read the same refusal).

## Docs

TR "Negative controls": the floor and the adjustment-column match apply to both kinds. The
sequential-offers notebook text (already says tenure cannot serve) needs no change; X163 is told.
`python -m tests.docs_impact` decides the rest.

## Studies

The registered point and longitudinal NCO studies draw controls with their own noise
(`refuter_calibration_point.py`), far above a 0.01 residual share, so no study result moves.
The implementation review checks each registered law's control residual share.
