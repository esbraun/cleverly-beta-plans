# X139 plan: Cox hazard learner and continuous-time survival engines at 1M rows

Rev 1, 2026-12-03. Base: cleverly-tmle main `628f4134`. Comparison plan under the
[scaling review procedure](../../external-review/scaling-assessment-2026-11-14/review-procedure.md).
Evidence: [survival.md](../../external-review/scaling-review-2026-12-03/survival.md) (C-1 to C-6,
m-2, m-3), [scope.md](scope.md).

Every part here is an **equivalent implementation** (mode of the review procedure): same data,
learners, folds, seeds, grids and targets; only summation order changes where stated. No part
changes an analysis. Analysis changes (coarser grids, sampled fits) stay user choices and are out
of scope.

## 0. Sources

- Breslow (1972) and Cox (1972), the Breslow partial likelihood and its information; the code
  already implements them (`cox.py:1-14`). The rewrite in 3.1 is algebra on the same sums, not a new
  source.
- Andersen, Borgan, Gill and Keiding (1993), section VII.2: the observed information of the Cox
  partial likelihood with left truncation, `I = sum_e d_e [S2_e/S0_e - zbar_e zbar_e^T]` over risk
  sets `{i : entry_i < t_e <= time_i}`. Standard; read from the existing implementation's
  docstrings and `_risk_sets` (`cox.py:110-133`), which define the risk sets this plan keeps.

## 1. Scope

Ships, in two cleverly-tmle PRs (Eric 2026-11-26: natural groups, few PRs):

**PR A, Cox and the nuisance phase (bug first).**

- A1. Exact two-gemm Breslow information in `CoxHazard` (C-2).
- A2. One time-sorted standardised design per fit, blocked running sums, no `(n, b, q)` arrays
  (C-3, Cox side).
- A3. The continuous-survival memory guard rebuilt from the real working set (C-4, the
  wrong-refusal bug), with a wide-p fixture.
- A4. The nuisance phase's independent fits run on `n_jobs` threads with every random draw taken
  first, so results do not depend on `n_jobs` (C-5, m-1).
- A5. Engine standing copies trimmed where they are pure copies (C-3, engine side:
  `engine.py` `column_stack`, `X[train]` per call).
- A6. The per-column per-unit `np.ptp` loop in `_longitudinal_data.py:268-277` vectorised (m-2).
- A7. `ContinuousLongitudinalTMLE`'s guard gains the terms it misses (a p term and the
  continuation's `(cU, d)` repeat), so a fit that cannot fit is refused with
  `ContinuousSurvivalMemoryError` rather than failing with `ArrayMemoryError` (C-6, guard half;
  a wrong-acceptance bug).

**PR B, continuous-time longitudinal engine (C-6, compute half).** Main-terms continuations
evaluated as broadcast `(c,) + (U,)` vectors instead of the `(cU, d)` repeat; dense `(rows x M)`
node arrays built and consumed a block of rows at a time on the C2 pattern. B starts after A merges
and gets its own design section in a plan revision (rev 2) once A's measurements are in, because
it needs a design pass of the node walk (`longitudinal.py:_pass`) that A does not.

**Assessed, not fixed here: C-1 walk time (quadratic, memory-safe).** Two exact directions exist:
(i) a Cox-factorised evaluation, since `CoxHazard.hazard_factors` (`cox.py:484-511`) already
returns per-row scales and one baseline per time, so a block's cumulative hazards are a rank-one
product, but the targeting step tilts each (unit, time) cell, so the plug-in after a step is not
rank one and the walk's score integrates over t; whether a finite set of per-unit scalars carries
the targeted state needs a derivation; (ii) a compiled fused kernel, which needs a new dependency
and the review procedure's native-code case. This plan records the assessment and recommends a
separate design note (open question Q1); it is not deferred work being dropped, it is a design
that needs theory before code.

**Out of scope:** C-7 and C-8 (discrete-time hazard routes, `SurvivalCTMLE`) belong to X137 and
X140. No new refusal is added.

## 2. Theory

No estimand, influence curve or remainder changes. The claim for every part is numerical
equivalence of the fitted nuisance models and therefore of every downstream result, at rounding.

**A1 identity.** With risks `r_i = exp(z_i^T beta - shift)`, event times `t_e`, ties `d_e`,
`S0_e = sum_{i in R_e} r_i`, `S1_e = sum_{i in R_e} r_i z_i`, `zbar_e = S1_e / S0_e`:

```text
sum_e d_e S2_e / S0_e = sum_i r_i z_i z_i^T * H_i,   H_i = sum_{e : i in R_e} d_e / S0_e
I = Z^T diag(r H) Z  -  Zbar^T diag(d) Zbar
```

Without entry, `i in R_e` iff `t_e <= time_i`: `H` is a prefix sum of `d_e/S0_e` in time order
(position k of the sorted rows is at risk at e iff `start_e <= k`, `start` as `_risk_sets`
defines it, so `H_sorted = cumsum(bincount(start, d/S0, minlength=n+1))[:n]`). With entry, the
risk set also needs `entry_i < t_e`: subtract the same prefix sum read through `entry_start` in
entry order. Ties keep Breslow's `d_e` and the same `start` (searchsorted left), so tied rows are
in every risk set they were in before. Exactly equal in real arithmetic to `_loglik_parts`
(`cox.py:180-215`); only summation order differs. Prototype (this thread, 2026-12-03, single
thread): relative max difference in the information 1.2e-15 to 1.2e-14 over n 2,000 to 20,000,
q 5 to 301, with and without entry and ties; gradient bitwise equal; 60x at (20,000, 101), 108x
at (5,000, 301).

Cost: two gemms, `O(n q^2)` flops in BLAS and `O(n q + M q)` memory, against `O(n q^2)`
elementwise work and `(n, b, q)` temporaries now.

**Cancellation.** `A - B` subtracts two positive semidefinite matrices, as the current
`s2/s0 - zbar zbar^T` does per event time. Summing `A` and `B` before subtracting can lose more
digits than per-event subtraction when risk-set means are far from zero relative to within-set
spread. The design is centred on the fitting rows, so `zbar_e` is near zero early and drifts in late
risk sets. The witness in 4.2 (a covariate strongly associated with time, so late risk sets have
`|zbar| >> sd`) bounds the difference; the acceptance tolerance is relative `1e-10` on the
information and `1e-10` on converged coefficients. If the witness fails that, the fallback is to
centre each event-time block (accumulate `A` in row blocks ordered by time and subtract `B` per
the same blocks), which keeps the gemm cost.

## 3. Code

### A1, A2: `src/cleverly/survival/cox.py`

- `CoxHazard.fit` (`cox.py:291-449`): build the design once in time order and standardise it in
  place: `order = argsort(time, stable)`; `Zt = _design(X[order])` copied once (for
  `terms="main"` `_design` returns `X` itself, so the sort is the copy); centre and scale in place.
  `center_` and `scale_` are column means and standard deviations, invariant to the row order up to
  summation order. The risk sets are built on sorted inputs, so `order` is the identity and
  `zs = Z[sets.order]` disappears. `entry` is permuted with the rows.
- `_loglik_parts` (`cox.py:180-215`) is replaced by the A1 form. `S1` at the event times is taken
  by a reverse block scan: blocks of rows of `_BLOCK_BYTES` (fixed constant, never budget-derived),
  running sum carried from the end, so memory is one block plus `(M, q)`. `A` accumulates
  `(Zt[blk] * v[blk, None]).T @ Zt[blk]` over the same fixed blocks. `B = (Zbar * d[:, None]).T @
  Zbar`. The block size is a constant so results never depend on the memory budget.
- `_loglik_terms`, `_loglik`, `partial_log_likelihood`, the baseline at the end of `fit`
  (`cox.py:443-448`) keep their formulas on the sorted design; `_at_risk` and `_tail` stay for
  `partial_log_likelihood` on unsorted inputs.
- The final infinite-coefficient test reads `info` and `grad` as before.
- `select_hazard` (`cox.py:315-410`): `fitted` and `likelihood` currently copy `X[rows]` per
  member and fold. Compute the full-data sort order once and pass member fits the training rows'
  positions, so each fold's sorted design is one copy. Memory per fit at most two `n x q` arrays
  plus one block; time per fit dominated by the gemm.

### A3: `src/cleverly/survival/_memory.py`

- `COX_FIT = 3 * F8` times `train_size * design_width**2` (`_memory.py:64-68, 452-456`) models
  arrays that have not existed since the blocked Hessian. Replace it with a linear term:
  `COX_WORK * train_size * design_width + COX_BLOCK`, where `COX_WORK` counts the arrays of the A2
  fit (the caller's training copy, the sorted design, the `(M, q)` running sums and `Zbar`, the
  per-row vectors) and `COX_BLOCK` the fixed block budget. The constant is set from the arrays the
  code allocates (an allocation count written next to it), then checked by measurement: a
  `tracemalloc` peak of a Cox fit at (n, q) in {(2,000, 51), (4,000, 201), (2,000, 401)} must be
  at or below the prediction and above half of it.
- The `TREATMENT_FIT` term (`_memory.py:72`) is checked the same way at p 200 (the default
  logistic selection), since a stale term there would refuse equally early.
- `tests/unit/test_continuous_survival_memory.py`: a wide-p fixture that pins (i) the guard
  admits the default library at (n 20,000, p 100) and (n 5,000, p 300) under a 13 GiB budget, which
  it refuses today; (ii) the prediction stays an upper bound of the measured nuisance peak at the
  three cells above; (iii) a mutation control: the old quadratic term would fail (i).

### A4: `src/cleverly/survival/engine.py` nuisance phase (`engine.py:1508-1545`)

- Today each outer fold draws its inner labels (`_stratified_folds(..., rng)`) then fits J + 1
  hazard selections and the propensity selection, serially. Split into: (1) draw every fold's inner
  labels in the current order (same RNG consumption, bitwise the same labels); (2) build the list
  of independent jobs (fold x {cause j, censoring, propensity}); (3) run them with the existing
  `map_parallel` (`utils/parallel.py:130`) in threads, `n_jobs = self._threads()`; (4) consume
  results in the original order (`sources[j].add`, records). Each job is a pure function of its
  inputs (Cox has no randomness; the propensity candidates are seeded by `seed`), so results are
  bitwise independent of `n_jobs` except through BLAS's own threading, which already varies.
- Threads, not processes: the work is BLAS gemm and NumPy reductions, which release the GIL; no
  copy of `X` per worker. Peak memory scales with the concurrent fits: the guard's nuisance term is
  multiplied by `min(n_jobs, jobs)` (A3).
- A user learner that is not thread-safe: user learners are cloned per job (`_clone`, sklearn
  `clone`), so no shared state; documented in the `n_jobs` parameter text.
- The same applies to `continuous_truncation_curve` and the bootstrap (m-3), which call the same
  nuisance function.

### A5: engine copies

- `engine.py:1394` `column_stack([A, L])` and `X[train]` per call (`engine.py:1524-1531`): `X` is
  built once (unchanged); the training subset is materialised once per fold and shared by the J + 1
  selections, rather than once per call. `HazardSource.add` (`_chunked.py:1308`) copies are
  transient (survival.md "Checked and fine"); unchanged.

### A6: `src/cleverly/survival/_longitudinal_data.py:268-277`

Per-unit max minus min by `np.maximum.reduceat` and `np.minimum.reduceat` over the unit heads;
the error names the first offending (column, unit) in the same order as the loop.

### A7: `_memory.longitudinal_peak_bytes` (`_memory.py:640-697`)

Add the continuation input `F8 * c * U * covariates` (the repeated design) and
`F8 * J * c * U * B` (the output, already counted) and the per-node design copies; pin with a
fixture at n 4,000, p 2 (the measured `ArrayMemoryError`) that a 1 GiB budget now refuses, and one
at n 1,000 that it admits. After PR B the terms shrink to the blocked form.

## 4. Tests

4.1 Exactness of A1 (unit, `tests/unit/test_survival_cox*.py`): for random designs with q in
{1, 5, 60}, with and without delayed entry, with tied event times, compare the new
`_loglik_parts` with a reference copy of the current `(n, b, q)` implementation kept in the test
module: gradient bitwise, information relative `<= 1e-12`.

4.2 Cancellation witness: a design whose first covariate is `log(time)` plus noise (late risk sets
have `|zbar| / sd > 5`), and a near-collinear pair: information relative `<= 1e-10`, converged
coefficients relative `<= 1e-10` against the reference.

4.3 Nonzero witnesses for the entry term: a fixture where the entry subtraction changes the
information by more than 10% (so a dropped entry correction fails 4.1), and a mutation control
that replaces `entry_start` by zeros and must fail.

4.4 Boundary behaviour: the existing monotone-likelihood, penalty, separation and
non-convergence tests (`tests/unit/` cox tests) pass unchanged; the infinite-coefficient flags and
warnings match on each.

4.5 End-to-end equivalence: `ContinuousSurvivalTMLE` on the existing small fixtures (one cause,
two causes, entry, stratified learner, restricted mean): psi, standard errors and influence curves
relative `<= 1e-9` against the base revision's committed outputs (computed in the test from a
pinned reference run saved at the base commit in the evidence directory, not committed as a test
artifact), and selection decisions identical.

4.6 `n_jobs` invariance (A4): the same fit with `n_jobs=1` and `n_jobs=3` gives identical psi,
influence curves, records and inner labels; with BLAS threads pinned to 1, bitwise.

4.7 Guard fixtures (A3, A7) as listed in 3.

4.8 A6: the error case (a baseline covariate changing within the third unit) names the same
column and unit as before; a fixture with constant columns passes.

## 5. Studies

**No study regenerates.** Each part is an equivalent implementation: A1 changes summation order in
the Newton information only. The Newton fixed point is set by the score, which is bitwise
unchanged (4.1); the information changes only the path, at relative 1e-14, so converged
coefficients move at the score tolerance's scale (`_SCORE_TOL = 1e-10`), and every downstream
estimate at that scale. That is below every registered study's reported precision and cannot move
a verdict. A2 to A7 change memory, threads or guards. Under CLAUDE.md "regenerate only the studies
whose results a result-determining change can move", none qualifies. If the fast suite's
recomputed verdicts or any committed-artifact refit test moves, that test is read, not the study
rerun; a refit tolerance tighter than 1e-9 against a Cox fit is a test-design issue noted in the
PR.

**Performance acceptance (not a scientific study; no runner).** Run in this thread's cloud session
(4 cores, 16 GB), BLAS threads 1 and 4 recorded, evidence under `rows/X139/evidence/2026-12-xx/`:

| cell | public call | baseline | candidate | acceptance |
| --- | --- | --- | --- | --- |
| K1 | `CoxHazard("main").fit` at (20,000, 101), (5,000, 301), (100,000, 201), (300,000, 501) | `628f4134` | PR A | time per fit at least 10x lower at q >= 101; peak RSS at most half; coefficients relative 1e-10 |
| K2 | `CoxHazard("treatment").fit` at (100,000, 1) and small control (1,000, 5) | same | same | no slower than 1.2x baseline, absolute floor 5 ms |
| K3 | `ContinuousSurvivalTMLE` default library, n 2,000, p 50 | same | same | nuisance phase at least 5x faster; psi relative 1e-9 |
| K4 | default fit at (20,000, 100) and (5,000, 300), 13 GiB budget | refuses (guard) | completes | completes; measured peak at or below prediction |
| K5 | nuisance phase n 10,000, p 50, `n_jobs` 1 vs 4 | PR A n_jobs 1 | PR A n_jobs 4 | at least 2.5x; identical results |
| K6 | `ContinuousLongitudinalTMLE` n 4,000, p 2, budget 1 GiB | `ArrayMemoryError` | refused by guard | guard refusal |

Paired alternating runs, 5 repetitions per cell (3 at the two largest K1 cells), median and range
reported; cells that cannot run at baseline keep their source bound. The 1e6 x 500 projection is
stated as an extrapolation from K1's largest measured cell.

## 6. Plots and assessment

No new estimator, engine, target, option or support key. `n_jobs` already exists and now also
covers the nuisance phase; plots, refuters, sensitivity and validation read results that do not
change (beyond rounding). No KINDS or plot-matrix entries change.

## 7. Docs

- `ContinuousSurvivalTMLE` and `ContinuousLongitudinalTMLE` docstrings: the `n_jobs` text (now the
  nuisance fits too) and the memory guard text.
- The continuous survival user-guide page's memory/performance paragraph and
  `docs/technical-reference` page for the continuous engine where they state the guard's scaling.
- `docs/roadmap.md`: no row (X139 is a plans row from the scaling review, not a roadmap item); the
  scaling section of the roadmap, if it lists the Cox Hessian, is updated.
- `docs_impact` run before the PR.

## 8. Order of work

1. PR A: A1+A2 with 4.1-4.4, then A3 with 4.7, then A4-A7. Performance acceptance K1-K6. One PR.
2. Plan rev 2 with PR B's design (node-walk blocking), its review, then PR B.
3. Q1's design note for the walk (C-1), if Eric agrees.

No dependency on other open rows. X136 (point routes) and X137 (longitudinal history) touch other
files; `_memory.py` is shared with no open branch.

## 9. Open questions

- Q1. Walk time C-1: start a design note for a Cox-factorised walk now, or after PR A and B?
  Recommended: after PR A merges, in this row, by Opus high (it is the genuinely difficult design
  in this row); the compiled-kernel route only if the derivation fails.
- Q2. Default `n_jobs` stays 1 (existing contract). Recommended: keep it; the docs say how to use
  more threads.
