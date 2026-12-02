<!-- body -->
Requested by **Eric** (bugs first, found in row X131).

## Claim

The continuous-time survival TMLE no longer refuses a fit because a unit's initial survival
underflows at the arm it did not receive, or after it left follow-up. Such a *deep* pair
(survival at the grid's end below 1e-250) has its clever covariate computed by a backward
recurrence that holds no survival. The engine refuses only a unit whose survival at the arm it
received underflows by its own observed time, where the score divides a nonzero residual by it.
A fit with no deep pair is bit for bit what it was.

Read `src/cleverly/survival/_targeting.py` first (`tail_ratio`, `conditional_risk`,
`evaluate_rows`), then `_chunked.py` (`DeepFloor`, `run_walk`) and the guard in `engine.py`.

## What was wrong

The product-limit survival `S = cumprod(1 - sum_j dLambda_j)` underflows to zero once an
extrapolating hazard puts about forty near-one jumps on a row (the jump bound scales each to
`1 - 1e-8`). Every quotient of the clever covariate then reads 0/0. The engine refused any fit
with such a row at either arm. That included the counterfactual arm, where the score never divides
a nonzero residual by S. With the guard off, the walk returned NaN standard errors after 0 steps
and raised nothing. In law NPHc of row X131's censored-PIT study, 36 of 1,000 D4 fits were
refused this way. Their received-arm survival at the units' own times was 0.019 to 0.038.

## What changed

- `conditional_risk` and the walk's `reach`: on a deep row, `H_j(u_k) = W(u_{k+1}) dLambda_j(u_{k+1}) + {1 - dLambda(u_{k+1})} H_j(u_{k+1})`, with the all-cause jump summed cause by cause as `curves()` sums it. Ordinary rows keep the old expression unchanged.
- `evaluate_rows`: on a deep row, the residual ratio divides only its nonzero entries (`np.divide(where=numerator != 0)`).
- `engine.py`: the guard counts units whose survival at the received arm is below 1e-250 at the last grid time at or before their own time. The message names the count and appends the jump-bound text only when the bound acted at a received arm while the unit was at risk.
- `run_walk`: each deep pair takes its own floor on the log scale (`sum log1p(-dLambda)`), so it lowers no other pair's floor. A pair deep at its received arm also keeps its survival at its own time at or above `min(1e-8, initial)` (`DeepFloor.low`). A non-finite initial influence curve with no NaN jump now raises `DataError` rather than walking NaN.
- `ContinuousSurvivalRecord.survival_underflow_share`: a new reading. No label or warning depends on it.

## Evidence

- New `tests/unit/test_continuous_survival_underflow.py` has 13 tests. They compare quotients, score parts and martingale moments against Decimal arithmetic with an unbounded exponent. They cover reduced grids with a restricted mean, the own-time hold and the per-pair floors. They also cover an engine fit whose deep pairs are all counterfactual: it fits finitely and is bitwise equal across block sizes. The refusal boundary is tested on both sides (crossing at the own time refuses; one grid time later fits). On `main`, 12 of the 13 fail.
- Deliberate mutations, each applied to the file, run, then restored with a sha256 check, were all caught: factor of 1, off-by-one factor, one cause's factor, deep rows by the first time, deep rows from the other arm, reduced grid without `take`, the old guard, the guard at the grid end, the guard at the time before, deep pairs sharing the floor, no post-condition with an unconditional divide, no own-time check, and chained indexing.
- Targeted fast tests (continuous survival, Cox blocks and entry, planned-fit refits, the refuter design, the bootstrap fast path): 873 + 1 passed. After the `to_dict` change: the block and record tests (86), docs map, provenance and tier tests (337) passed.
- A/B replay (`tests/studies/continuous_survival_underflow_replay.py`, base `249ed4ce9` against this branch, `rtol 0`): 399 keys a side. 394 fits are identical in every estimate and standard error (causes 80, functionals 40, variance 207 including the seven fits the jump bound recovered, continuous-time 64, refuter trials 3). 5 refused on `main` and fit now: `v3_half_n` 4272, `functionals_cf_1k` 10023, `positivity_4k` 283 and 292, and refuter size trial 465. None changed and none newly fails.
- Row X131 D4: all 36 previously refused replicates, refitted with this fix on the declared X131 branch: 36 of 36 fit, converge in 2 to 5 steps, and have finite standard errors on all 8 estimates; 0.025% to 0.05% of pairs are deep. The survival PIT rejects in 34 of 36 and the censoring PIT in none. That is row X131's reading of law NPHc, not a defect of this fix.

## Studies that evaluate the changed path

The registered studies are `continuous-time-survival`, `continuous-survival-variance`,
`continuous-survival-functionals`, `continuous-survival-causes`, `continuous-survival-bootstrap`
and `refuter-calibration-continuous-survival`. The replay shows that this PR moves only the fits
that refused on underflow. Their targeted reruns, under `docs/development/testing-strategy.md`
"targeted reruns", follow in a separate evidence PR, so no committed artifact changes here. The
method-evidence pages that described those refusals now say that their record predates the change.

## Not in this PR

The continuous longitudinal engine (`_longitudinal_targeting.py`) has a different silent guard,
`np.where(survival > 0, ...)`. It gets its own PR with its own witness and replay.

Docs-waiver: docs/user-guide/survival-exact-times.md: the user-facing options and outputs are unchanged apart from a record field the technical reference documents

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_015s36Cjgw2fWw4kBSEtCUVq
