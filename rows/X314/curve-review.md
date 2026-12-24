Merge after fixes for the curve fixtures only. 0 blockers, 0 majors, 0 minors, 0 nits. No clearance for the row.

# X314 independent curve review

Reviewed check 5 of [targeting repair](targeting-repair.md) at plans
`9dbcae6b4d7d`. Library `codex/x314-treatment`, test commits
`182e34a6392`, `710358fac82` and `066b8519f64`, implementation read at
`066b8519f64`. These commits only add or extend
`tests/unit/test_treatment_curve.py`. No shared test, exemption or threshold
changed. Static review only. [Progress](progress.md) records 36 passes and
16 expected reference warnings, one per estimated combination. No reruns,
mutations, trace dispatch or study here.

## Verified, no finding

- Lines 28-175 cross two guards, two orders, two reductions, two treatment
  sources and two cross-fitting modes. At entry the estimated low group
  has two treated rows out of 20 at .12, below the former limit of about
  .158. The declared low group starts at .18. Primary predictions and
  reduced outputs are controlled. The production solves and public
  influence construction run through the estimator.
- In `estimators/targeting.py:2350-2610,3610-3710` the prime uses (8).
  The drtmle order moves g before the optional gr refit and (10), then
  solves (8) and refits qr. Benkeser moves (8) first and refits qr before
  (9). Closing repeats (9) on frozen regressions, then solves (8) with
  (10) only under both guards. The event check distinguishes these orders
  and forbids another refit in closing. Final score scales, objective,
  arm means, arm curves and their ATE difference have direct checks.
- Lines 179-223 separately pin four treated per ten at declared .3.
  The constant columns span an intercept so the Q-guard root is .4.
  The empty and g-only guards keep .3. Balanced outcomes leave nonzero
  individual residuals in all four curve comparisons.

## Mutation discrimination by inspection

The comparisons below are against learner inputs, solver inputs or the
public result. They do not require the optimizer to fail on the mutant.

| Single change | First discriminating witness in the test |
| --- | --- |
| Restore the old treatment floor | The treated low rows in (8) require 1/.12 at prime. The final low probability remains below the limit for the curve check. |
| Replace the qr index with Q | The first qr design must read arm probabilities varying across groups, while Q is .46 throughout. |
| Remove the signed quotient or floor its denominator | Initial univariate gr2 requires -1 off arm and .88/.12 on treated low rows. |
| Swap the bivariate index columns | gr1 requires the ordered pair (Q,g) with distinct entries. |
| Drop the separate gr1 bound | .01 and .99 hit opposite limits in (10) and in the g-guard subtraction. |
| Reverse the complement sign | The lower qr column is nonzero in the middle group and enters (9) with a minus sign. |
| Restore the initial reductions in closing | The upper qr multiplier changes from .7 to 1.1 in the last group. The closing design uses the latest qr over moving g. Middle-group gr values also change under both guards. |

These checks match `estimators/reduced.py:726-752,959-1032`,
`fluctuation/reduced.py:150-163,252-300` and
`inference/influence.py:5198-5262` under `src/cleverly/`.

## Evidence remaining before closing check 5

- Record each of the seven actual single-mutation failures at its direct
  equality. The passing matrix establishes the unmodified reference only.
- Lines 84-95 use identical training and production values on required
  rows. A substitution of production for training can survive that
  comparison. Include the distinct-fold controls in
  `test_drtmle_crossfit.py:224-255,1008-1055` and the separate carry and
  isolation evidence in the final audit. Use a differing slab at refit
  to check a policy-specific substitution. One outer round cannot
  establish later-round behavior.
- The policy test at `test_treatment_policy.py:65-79` distinguishes equal
  pairs at entry. The held override in `test_treatment_replay.py:31-63`
  starts from auto. Pin both full-fit origins through save, load and
  replay, checking the active and fitted rules and returned curves.
- Carry the unaffected-route comparison against `613d6582743` forward
  through the actual release diff, including initialization and carries.
  [Route audit](route-audit.md) already records two blockers separately.
  Neither the no-Q controls nor this review clears them or the row hold.
