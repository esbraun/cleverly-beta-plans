Merge after fixes for this slice only. 0 blockers, 0 majors, 2 minors, 0 nits.

# X314 B1 numerical implementation review

Static review of `codex/x314-treatment` from
`35739201f69a9e25440b5aed4a986dbc9ad3724a` through
`07e95999cd5606f14b90e4c74c7a98497f9f9780`. Reviewed the four added files
against [missing safety](missing-safety.md), [its review](missing-review-8.md)
and the fixed-design, acceptance and path sections of [targeting repair](targeting-repair.md).
The owner reports 15 step and 10 path cases passed. No execution, replay or
study here. Wiring, rollback, public evidence and release decisions are outside
this review. The independent hold stays in force.

## Verified, no finding

- Positive solve weights alone select the basis, rank and coefficient. Required
  off-arm rows receive their own guarded tilt and clipping check. Excluded
  placeholders cannot enter the score. With weights 3 and 5 on responses 1 and
  0, the fitted intercept takes .5 to .375 and the four-row initial mean is
  -.25. The weightless doubled column tilts .4 below .25 before clipping.
- The solver uses the independent scaled basis. Exact spanning and original
  minimum-norm mapping preserve the tiny independent direction. The mapped
  endpoint goes through original gradient, full-span projection and strict
  signed residual checks in qualification and again on return. The certificate
  includes subtraction and the full n versus block mass minimum. Blocked
  columns and the assembled reported means are checked separately. Zero mass
  and zero rank give zero coefficients. Positive mass still prices the guard.
- Actual weighted gain equals the sum of KL from the endpoint to entry,
  residual times actual log-odds change, and direct endpoint contributions
  at observation entry one. A positive-weight miss there refuses. Each block
  stands alone. The pinned-group tests distinguish descent from an improving
  root and from an excessive increment. Equality at log(3) is allowed.
- Frozen column-specific ranks, tied cutoffs, floor groups including the
  complemented arm, within-arm misses, zero-mass strata and both displacement
  boundaries agree. Doubling both factors quadruples the product. Reciprocal
  motion can still fail a factor. No shared test, floor, allowance, exemption,
  public claim or learner change in this diff.

## Findings

1. **Minor. Trial diagnostics can be attached to a different rejected proposal.**
   `src/cleverly/fluctuation/_missing_step.py:150-187`. Qualification writes
   gradient and certificate fields directly into the final record. If recovery
   qualifies a new candidate unsuccessfully, `_bounded_root.py:438` returns
   None and `mechanism.py:841-869` retains the prior failed fit. Its proposal
   and solver score now sit beside the recovery candidate's checks. This
   cannot authorize a fit. Keep trial fields local or explicitly label the
   tested basis coefficient separately. Recompute or omit proposal-specific
   checks when rejecting a failed return, preserving its original reason.
   Pin with a stub calling qualify on one coefficient and returning failure
   at another. The same shared-state pattern occurs in the existing
   `_treatment_step.py:143-168` and `_treatment_fit.py` failure handler.
2. **Minor. An invalid path probability loses the stratum and check values.**
   `src/cleverly/fluctuation/_missing_path.py:25-33,83,164`. For example, a
   required row in stratum 1 with finite factors 1e-200 and 1e-120 has a
   joint product with infinite reciprocal. The pre-group veto reports the
   component and arm alone, leaving stratum None like a pooled failure. Pass
   the aligned stratum and population into validation at entry and check.
   Record the first failing stratum, invalid count and failure kind, with a
   finite offending value where available. Pin the product case and an
   invalid factor. The ordinary group ratio veto already retains its context.

## Response

| Finding | Adoption |
| --- | --- |
| 1 | 42912487a25 isolates qualification diagnostics on both routes. A recovery trial cannot leave checks on another returned coefficient. Stub the mismatch on each route. |
| 2 | ac2583a1638 reports the stratum and population, cause, count and offending value where finite. Pin a factor failure and a nonfinite product reciprocal. |

All 28 fit and missing step checks passed through 379dbaf289f. All 42 treatment step and missing path checks passed at ac2583a1638. No solver choice or tolerance changed.
