<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_01SGEzGjUnRawkmyRzYxJfL9?thread=cmsg_01SGEzGjUnRawkmyRzYxJfL9Pf6VZTcRz1RuYVdsS9fkNr)_

Found in row X131 (bugs first).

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
- `engine.py`: the guard counts units whose survival at the received arm is below 1e-250 at the last grid time at or before their own time. The message names the count. It appends the jump-bound text, whose pair count covers the whole fit, only when the bound acted at a received arm while the unit was at risk. The memory model keeps its terms: measured with tracemalloc, the deep paths of `reach` and the predictable pass peak where ordinary rows peak.
- `run_walk`: each deep pair takes its own floor on the log scale (`sum log1p(-dLambda)`), with a relative slack of 1e-6 so that the rounding of a zero step does not read low, and it lowers no other pair's floor. A pair deep at its received arm also keeps its survival at its own time at or above `min(1e-8, initial)` (`DeepFloor.low`). A non-finite initial influence curve with no NaN survival in any pair, a bounded pair's included, now raises `DataError` rather than walking NaN.
- `ContinuousSurvivalRecord.survival_underflow_share`: a new reading. No label or warning depends on it.

## Evidence

- New `tests/unit/test_continuous_survival_underflow.py` has 18 tests. They compare quotients, score parts, martingale moments and the overflow bound of `reach` against Decimal arithmetic with an unbounded exponent. They cover reduced grids with a restricted mean, the own-time hold (trial, retry and accepted state) and the per-pair floors. They also cover an engine fit whose deep pairs are all counterfactual: it fits finitely, is bitwise equal across block sizes, and walks as the dense reference does (`_continuous_dense_reference.py` now handles deep pairs with its own code). The refusal boundary is tested on both sides: crossing at the own time refuses; crossing one grid time later fits. A tracemalloc fixture holds the deep paths to the ordinary peak. The 13 tests written first all fail on `main`. About 7 of them fail only because the signature is new; the NaN quotient, NaN score and engine tests fail by behaviour. The 5 added in the implementation review (the exact overflow bound, the dense block walk, the accepted state, the memory fixture and the NaN-gate message) were not run on `main`.
- Deliberate mutations: each was applied to the file, run, then restored with a sha256 check. 17 of 18 are caught: a factor of 1, an off-by-one factor, one cause's factor, deep rows chosen by the first time, deep rows from the other arm, a reduced grid without `take`, the old guard, the guard at the grid end, the guard at the time before, deep pairs sharing the floor, no post-condition with an unconditional divide, no own-time check, no deep floor in `trial`, chained indexing, `reach`'s deep quotient set to 1e300, that quotient clamped at 0, and the post-condition gated on `undefined`. The uncaught one keeps `reach`'s reverse sums alive: measured, it does not raise the peak.
- The accepted-state test found a defect, now fixed. A zero step rounds a near-one jump by an ulp, which moved a deep pair's log floor. On a fit with a pair deep at its received arm, the walk then only halved.
- Targeted fast tests: 675 passed, 112 skipped (`test_underflow_rerun.py`, `test_continuous_survival_bootstrap_design.py`, `test_test_tiers.py`, `test_docs_map.py`, `test_study_provenance.py`, and the grid-wide and affected-study tests of `test_method_evidence.py`). The documentation, underflow and bootstrap tests pass. In this shallow clone, 46 `test_band_rerun.py` ancestry checks fail on studies this PR does not touch, because history stops at the graft.
- Shared tests this PR edits:
  - `test_continuous_survival.py`, `test_continuous_survival_blocks.py` and `test_continuous_survival_causes.py` now call `conditional_risk` with the all-cause jump, and match the narrowed refusal's text.
  - `_continuous_dense_reference.py` handles deep pairs with its own code.
  - `test_continuous_survival_bootstrap_design.py` reads one recorded in-sample failure, not two.
  - `test_method_evidence.py` gains the branch that validates the underflow-rerun composites.
  - `tests/tiers.py` lists the new `test_underflow_rerun.py` as `once`.
- A/B replay (`tests/studies/continuous_survival_underflow_replay.py`, base `249ed4ce9` against this branch, `rtol 0`): 399 keys a side. 394 fits are identical in every estimate and standard error (causes 80, functionals 40, variance 207 including the seven fits the jump bound recovered, continuous-time 64, refuter trials 3). 5 refused on `main` and fit now: `v3_half_n` 4272, `functionals_cf_1k` 10023, `positivity_4k` 283 and 292, and refuter size trial 465. None changed and none newly fails.
- Row X131 D4: all 36 previously refused replicates, refitted with this fix on the declared X131 branch: 36 of 36 fit, converge in 2 to 5 steps, and have finite standard errors on all 8 estimates; 0.025% to 0.05% of pairs are deep. The survival PIT rejects in 34 of 36 and the censoring PIT in none. That is row X131's reading of law NPHc, not a defect of this fix.

## Studies that evaluate the changed path, and the targeted rerun

The registered studies are `continuous-time-survival`, `continuous-survival-variance`,
`continuous-survival-functionals`, `continuous-survival-causes`, `continuous-survival-bootstrap`
(with its cross-fitted record) and `refuter-calibration-continuous-survival`. The replay shows
that this PR moves only the fits that refused on underflow.

`tests/studies/continuous_survival_underflow_rerun.py` reruns them under
`docs/development/testing-strategy.md` "Targeted reruns". It runs at 04f068f2, which has the same
source as the head. The record is in `tests/studies/continuous_survival_underflow_rerun.json`.

- The plan names the keys from the committed failure records before any fit. It pins `249ed4ce9` and checks every inherited artifact against its manifest; all match.
- Each key is refitted through its study's own code at its committed seed. Unaffected neighbours are refitted as replay witnesses, with the tolerance of 1e-9 declared before fitting. They reproduce their committed rows: 0 misses, and the bootstrap witnesses b1 2893 and b2 542 agree to 3e-16, intervals included.
- The keys, with one estimand each (treated arm's cause-1 risk, estimate and SE):
  - `v3_half_n` 4272: 0.258 (0.029).
  - `functionals_cf_1k` 10023: 0.221 (0.020).
  - `positivity_4k` 283: 0.141 (0.009), at t = 0.46.
  - `positivity_4k` 292: 0.106 (0.007), at t = 0.46.
  - Bootstrap b1 2894: 0.251 (0.021); 0 of 500 refits failed.
  - Bootstrap b2 543: 0.127 (0.013), at t = 0.46; 0 of 500 refits failed.
  - Refuter trial 465: all 8 readings. Only the cause-2 placebo at t = 1.12 rejects.
- The replacement rows are spliced into the committed rows. Summaries, truth verdicts after failure accounting, reported cells and property verdicts are recomputed with the fast suite's own functions.
  - No verdict changes.
  - Coverage moves by at most 3e-4.
  - `positivity_4k` reads 400 of 400 fits.
  - The refuter's size cells read 600 trials.
  - Failures left: variance 4 (no cause-2 event), bootstrap 1 each (r27 and r171, no cause-2 event).
- Runtime, on 4 cores:
  - The first timings, 5 to 8 times the neighbours', were the cold start of each worker (imports and truth caches).
  - Warm, each key runs in its neighbours' time: 4272 in 1.6 s against 1.4 to 1.5 s, 10023 in 2.9 s against 2.9 s, 292 in 56 s against 45 to 79 s, trial 465 in 98 s against 104 s. Bootstrap b1 2894 took 549 s and b2 543 took 1,393 s, against 443 s and 1,282 s for the witnesses.
  - `positivity_4k` 283 takes 302 s against 45 to 79 s. Its walk takes 63 steps and 68 halvings, against 5 and 9 for its neighbour, at the same cost per step. The extra time is walk length, not the deep path.
- **Installed into the committed records** as generation mode `targeted_underflow_rerun`, following the band and seed-repair composites:
  - `tests/canonical/underflow-rerun-plan.json` was written from the baseline artifacts before the install. It holds each study's manifest digest, its replaced keys, the digest of every row outside them, and the record's digest.
  - The install splices the recorded rows of each key and drops its recorded failure. It then rebuilds every artifact those rows determine with the regeneration's own steps. The functionals and refuter failure files are removed because no failure is left in them.
  - Control: rebuilt with nothing added, every artifact matches what is committed. Four studies match byte for byte. The two bootstrap performance tables differ only in the last bit of a float (relative 1.5e-16).
  - The bootstrap calibration, early-time and paired tables keep their baseline bytes, because their per-fit intervals are not in the committed rows. None carries a verdict.
  - Each manifest embeds the baseline manifest, keeps its provenance fields, and attributes every artifact to its producer.
  - `test_method_evidence` holds each composite to the plan. It also holds the rows outside the replaced keys to their baseline digest, and the replaced rows to the record, bit for bit. `tests/unit/test_underflow_rerun.py` holds every committed composite to the gate. It also refuses seven single-field mutations: a restamped field, a changed baseline artifact, altered keys, an altered receipt, an altered record digest, an unclean producer with no note, and a re-owned carried table. Separately, a row moved by 1e-12 changes the receipt.
  - The quoted tables were regenerated with `tests.studies.evidence.document`. The prose that prints these counts now reads `positivity_4k` 400 fits, refuter 600 trials, and bootstrap 3,199 and 999 fits.
  - Nothing is declared in `provenance-revisions.md`, because no study module or recorded hash changed.
  - The replacement fits ran at 04f068f2e with the rerun module uncommitted. The record and each manifest's `replacement.producer` therefore say `cleverly_worktree_clean: false` and why. The library source at 04f068f2e equals the head's.
  - **Limit:** for the two bootstrap records, the selection is the withheld fits only. A kept fit may have lost up to 1% of its refits to the old refusal, and its committed rows do not say which. The manifests' `replacement.reason`, both evidence pages and the technical reference say so.
- **Follow-up PR: the screen of every bootstrap fit** (Eric chose it). It is about 720 vCPU-hours on 10 cloud runners, from `claude/x131-bootstrap-screen` at fc869eb7d: main's refusal code plus the sharded screen. The runner brief is `rows/X131/brief-bootstrap-screen.md` in the plans repository. Its list of flagged (study, fit, refit) keys decides which kept bootstrap fits a second targeted rerun replaces. The screen was validated on this branch and on `249ed4ce9`: 0, 34, 0 and 7 underflow refits for b1 27, b1 2894, b2 171 and b2 543, identical refit by refit (seed and row-index hash).

## Not in this PR

The continuous longitudinal engine (`_longitudinal_targeting.py`) has a different silent guard,
`np.where(survival > 0, ...)`. It gets its own PR with its own witness and replay.

Docs-waiver: docs/user-guide/survival-exact-times.md: the user-facing options and outputs are unchanged apart from a record field the technical reference documents
Docs-waiver: docs/development/pull-requests.md: the only tests/tiers.py change adds test_underflow_rerun.py to ONCE under the existing rule; the page names no module
Docs-waiver: docs/development/testing-strategy.md: the tier rules are unchanged, and the new module follows the ONCE rule the page states

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_015s36Cjgw2fWw4kBSEtCUVq
