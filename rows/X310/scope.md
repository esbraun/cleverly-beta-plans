# X310 Audit two-fold single-split coverage at n = 500

Audit row, opened 2026-12-21 from X165-F10b's open decision D7 (X165 closed, plans #1703).
Source: `external-review/library-audit-2026-12-06/evidence/X165/fixes/F10b/plan.md` sections 1
and 6 (D7), and `.../X165/README.md`, "Follow-ups after the close".

## Why

X165-F10b found that one two-fold split under-covers for `StructuralNestedMean` at n = 500:
each nuisance trains on n/2 rows, the second-order remainder then depends on the split, and the
influence-curve SE and its df cannot see that split noise (paired with ten folds on the same
draws: coverage 0.942 against 0.951 with GLM nuisances, 0.931 against 0.948 with splines). The
mechanism is generic to single-split few-fold cross-fitting. X165 fixed it for the SNMM only (a
refusal below 5 realized folds, or 2 folds with at least 11 repeats, measured).

The other cross-fitted estimators let a user pass `n_folds=2` with one split, and no registered
study measures that composition. Their support keys do not hold the fold count, so such a fit can
read `supported` on evidence measured at ten folds.

## Estimators in scope

`TMLE` (point), `LTMLE`, `SDR`, `IPSI` and `BlipProjection` (it draws its own folds,
`longitudinal/blip.py`, `n_folds=10` default, and has no few-fold refusal at fbfcb136).

## Acceptance criteria

- For each estimator, a measured reading of single-split two-fold coverage at n = 500 against
  ten folds on the same draws, on a correctly specified arm and an adaptive arm, from a study
  whose design passed an Opus design review after a pilot.
- Each estimator either shows no defect, and its support claim states the fold counts that were
  measured, or its defect is fixed inside this row (a refusal of the unmeasured composition with
  a named alternative, or a correction measured by a gated study), with a regression witness.
- No fit at a fold count that no study measured reads `supported` on evidence from another fold
  count unless theory and the row's evidence cover it, stated in the row's limits.
