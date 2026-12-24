Needs another review. 1 blocker, 1 major, 0 minor, 0 nit.

# X314 held treatment replay

Reviewed library branch `codex/x314-treatment` at `939ede429e8`, scoped to
`d41202d0d05`, `b13282e189d`, `7412c8b22c2` and `939ede429e8`.
Static review under the row hold. The parent reported four passing replay
checks. No run launched here.

## Verified, no finding

- Initial fit, bootstrap, derived RR and omitted-variable replay defer to
  the stored rule. An explicit pair equal to the reference remains constrained.
  The closure at `estimators/drtmle.py:1511–1526` keeps fitted gr1 bounds.
  `estimators/targeting.py:2201–2225` rebuilds entry from raw inputs and
  dispatches the active rule. DR disables the variance calibration path
  that compares numeric pairs (`estimators/drtmle.py:790`).
- Mean and effect-modification closing propensities feed arm leverage,
  repeat contrasts and diagnostic submodels without the old floor. Initial
  calibration masks use working bounds. Marginal sensitivity fits a separate
  tail regression. The truncation plot distinguishes the automatic reference
  and the explicit-only grid. Direct production declarations are checked.
- The four new tests pin held metadata, grid membership, a nonzero
  denominator witness and direct declaration refusal. No shared test,
  allowance, threshold or exemption changed in these commits.

## Findings

1. **Blocker. A known evaluation probability can silently change.**
   `estimators/tmle.py:10519–10527` checks only the production declaration.
   `sensitivity/positivity.py:1743–1762,1948–1952` screens the grid on the
   same population. With known production 0.5 and companion 0.03, a held
   [0.1, 0.9] passes both checks. The companion carries its own known
   marker (`estimators/drtmle.py:1138–1145`), but
   `estimators/_treatment_policy.py:164–181,265–273` checks endpoints only,
   then projects 0.03 to 0.1 before applying the learned update. A numeric
   full fit has the same gap. Check the companion's own declaration before
   projection across these paths. Preserve declaration refusals and screen
   inadmissible canned pairs. Pin this asymmetric population example, plus an
   admissible pair and an unchanged free replay.

2. **Major. Public output still describes the automatic gr1 reference as
   applied treatment limits.** For a free Q guard with many raw values
   below the reference, `estimators/tmle.py:5032,8964–8984` warns that
   contributions use bounded values. `plotting/_overlap.py:532–550`
   draws the reference as limits the fit used. The curve table and full
   summary (`_truncation_summary.py:146,165,178` and
   `_summary/vocabulary.py:2798`) do likewise, even though a requested
   numeric pair at that coordinate targets a different rule.
   `assessment.py:5678` can also call that pair unevaluated on the explicit
   grid. Branch these readers locally on the stored free rule, distinguish
   hypothetical contact from actual projection and label the free fitted
   row separately. Preserve ordinary TMLE and constrained wording. Pin
   output on a below-reference witness and a numeric request at the same
   pair, alongside the existing frame checks.

## Response

| Finding | Adoption |
| --- | --- |
| 1 | 1ec466eee88 protects known evaluation declarations before projection in full fits, held replay and sweeps. Asymmetric fixture includes the admissible control. |
| 2 | 1fa9771018e separates reference contact and applied limits in warnings, overlap plots, summaries and assessment. Test both treatments at the same numeric pair. |

All seven fixed refit checks passed across f9261d876a1 and f56c5deb370. Ten replay and 36 curve checks passed through 066b8519f64. Reference warnings expected in the 16 estimated cases. No simulations or dispatch.
