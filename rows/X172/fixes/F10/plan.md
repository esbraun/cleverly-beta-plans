# X172-F10 fix plan: refuse a negative control that the adjustment set determines

Finding: [X172-F10](../../../../external-review/library-audit-2026-12-06/findings/X172-F10.md)
(F6(b), the constant control, folded in). Code branch (cleverly-tmle): `claude/x172-f1-f10` from
main after the F2 PR, shipped with F1 in one PR. Revision 2 folds in plan review 1 (2026-12-06),
which showed that the 0.01 floor refuses valid informative default-kind controls.

## Change

The Wald guard is the primary fix; the preflight refusals catch only exact degeneracy.

1. **Wald guard** (the control refit's test, `refute.py:~6972`): when the control fit's standard
   error is at rounding scale, `z` and the p-value are NaN, `passed` is `None`, and `withheld`
   says the control's estimate is 0 by construction (the adjustment set determines the control).
   Rounding scale: below `1e-8 x sd(control)` on the analysis rows for a difference estimand, and
   below `1e-8` on the estimate's inference scale otherwise (`plugin_std_error` is on that scale,
   e.g. `log_psi` for a ratio, so it is unitless). Review 1 measured rounding
   SEs of 4e-17 to 8e-17 at sd 1 and an informative SE of 2e-3, so the margins are wide. This
   catches nonlinear exact functions a flexible learner fits (`W1*W2` with a polynomial learner
   gives z = -8.03 today and passes any linear floor) and repeated-outcome controls (n x K
   values, which the preflight skips).
2. **Preflight, default kind** (`_refuse_negative_control_design`, `refute.py:1402`): refuse only
   exact degeneracy, before any refit: a control equal to an adjustment column, a constant
   control (F6(b)), and a linear cross-fitted residual share below `1e-8`. Not the 0.01 floor:
   `N = W1 + 0.05 U` (U drives A) has share 0.0025 and today detects the bias with z = 8, so the
   floor measures how much W explains, not whether the residual is informative. The 0.01 floor
   stays on `pre_treatment` only. The message is kind-specific: on the default kind, "the
   adjustment set determines the control, so its contrast is 0 by construction and the test
   cannot detect bias"; the pre-treatment text (dropped confounder, false alarm) is unchanged.
   Longitudinal fits read the baseline (`_adjustment_set`): a control determined by time-varying
   L has a nonzero contrast, since L is treatment-affected.
3. `_planned_refits.py:696` counts `_residual_check_fits` for the default kind too, under the same
   gates as the preflight (one value per unit, all finite, no repeated outcome), so
   `planned_refits` stays equal to the counted fits.
4. The new preflight branch sits in the existing `negative_control_design` rule of
   `_REQUEST_RULES`, which `refute_refusal` (the capability row) reads too.

## Tests (targeted)

- Point fit, in sample and cross-fitted, default kind: `W1`, `2 W1 - W3` (share below 1e-8) and a
  constant control refuse before any refit (a counting learner sees no fit), and `planned_refits`
  raises the same record.
- Power witnesses that must run: `W1 + 0.05 U` with U driving A gives `|z| > 4`; `W1 + 0.05 e`
  gives `|z| < 3` (seeded, n = 2,000). Mutation control: the 0.01 floor on the default kind
  refuses the first and fails the test.
- Guard end to end: a `PolynomialFeatures(2) + LinearRegression` learner with control `W1*W2`
  gives NaN z and the withheld reason, on the default kind and on `pre_treatment` (where the
  linear floor passes `W1*W2`); removing the guard makes both print z = -8 and fail.
- A repeated-outcome longitudinal fit with a baseline column copied to every node: guarded.
- A ratio estimand (`rr`) with an exact control: guarded on the unitless scale.
- Run: the NCO test modules, `test_planned_refits.py`, `test_capability_row_predicates.py`,
  `test_longitudinal_negative_controls.py`.

## Docs

TR "Negative controls": the exact-degeneracy refusals on both kinds, the 0.01 floor on
`pre_treatment` only, and the rounding-scale guard on the Wald test. The
sequential-offers notebook text (already says tenure cannot serve) needs no change; X163 is told.
`python -m tests.docs_impact` decides the rest.

## Studies

The registered point and longitudinal NCO studies draw controls with their own noise
(`refuter_calibration_point.py`), far above a 0.01 residual share, so no study result moves (review 1 checked).
