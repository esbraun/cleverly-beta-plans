# Diagnostics, sensitivity, validation, assessment and plotting at 1e6 x 500

Worker report from the 2026-12-03 wide-feature scaling review (cleverly-tmle main `628f4134`).
Scope: `sensitivity/`, `validation/`, `assessment.py`, `_assessment_cache.py`, `study.py` report
construction, `plotting/`. One float64 copy of X at 1e6 x 500 is 4.0 GB, written "X".

Labels: **[measured]** small n and p, cheap explicit learners, one thread, 3.5 GB cap;
**[source]** code arithmetic; **[extrap]** extrapolated exponents. Memory is `VmHWM` reset just
before each operation. Benchmark scripts lived in the review session's scratchpad (`b1.py` to
`b18.py`); they are not kept.

Verified: `refute` holds one draw at a time; `planned_refits` prices a default refute at 60
refits; no file in this scope calls `check_max_memory_bytes` except `_assessment_cache.py:389`, so
none of the chokepoints below has an allocation guard.

## Verdicts

| Family | Verdict |
|---|---|
| Default `assess()` / `validate()` (support, nuisance_models, score_equations, corrections, omitted_confounding, robustness_value, elements, contour, evalue) | CLEAN PASS: p-free, linear in n; about 4 s at 1e6 [extrap from 0.373 s at 100k x 300] |
| `truncation_curve` / `assess(include_retargets=True)` | CLEAN PASS (p-free) |
| `_assessment_cache` | CLEAN PASS |
| `positivity`, `missingness` / `tipping_gamma`, `evalue`, `_tilt_targeting`, `_rule_bound` | CLEAN PASS for p |
| `benchmark()` | PASS: one refit dropping the named set plus one `X[:, keep]` copy |
| `simulated_confounding` grid cells | PASS: one refit per cell, X shared |
| `covariate_balance` (point) | C5 (major) |
| `covariate_balance` over time | C10 (minor) |
| Plots other than `balance` | CLEAN PASS: none reads X |
| `simulated_confounding(benchmark_covariates=...)` | C1 (blocker) |
| `omitted_confounding(nu2_estimator="plugin")` | C2 (blocker, opt-in) |
| `marginal_bounds`, continuous outcome, default learners | C3 (blocker); binary outcome closed form, PASS |
| `learners()` dose density coverage check | C4 (blocker for continuous-dose fits) |
| `refute()` default battery | C6 (major), C7 (minor) |
| plasmode, pre-treatment negative control, policy refuters | C9, C11, C12 (minor) |
| Data fingerprint used by every refit | C8 (minor, cross-cutting) |
| `study.py` report and summary construction | CLEAN PASS |

## Chokepoints

**C1 `simulated_confounding(benchmark_covariates=...)` (blocker).**
`sensitivity/simulated_confounding.py:1504-1760` (`_classes_separate`, `_binary_calibration`,
`_calibration_row`, `_calibrate`). Per named covariate and role: two full X copies
(`data.covariates[recorded]`, `design[recorded]`), a third for a binary target, a Konis separation
LP with a dense `np.zeros((n_k, K, p+1))` block and `vstack` passed to HiGHS as dense `A_ub`, and
an unpenalized `LogisticRegression`. The LP, fit and baseline prediction do not depend on the
covariate; only the final predict does, so k covariates repeat identical work.
[measured] 8000 x 40: 0.96 s, +136 MB; 16000 x 80: 4.25 s, +494 MB; 32000 x 40: 3.98 s, +527 MB;
about 390 B per cell (about 50 X); four covariates 4.5x one. [extrap] about 190 GB for one covariate
at 1e6 x 500. Fixes: hoist LP, fit and baseline out of the loop; skip `[recorded]` copies when all
rows are recorded; a row-generation or active-set separation test (K(p+1) variables).

**C2 `omitted_confounding(nu2_estimator="plugin")` second-order stack (blocker, opt-in).**
`sensitivity/_mechanism_stack.py:400-530`, `sensitivity/_second_order.py:380-593`. With a
logistic treatment learner, P = F(K-1)(p+1)+1 parameters; `rows()` materializes (n, P), complex in
analytic variants; `information()` calls `jvp` once per column; `centred.T @ centred` is O(nP^2);
the eigen loop calls `second_directional` up to P times; `_stacks` builds a design copy and a
`matrix_rank` SVD per fold. [measured] 2000 x 40: 6.7 s; 20000 x 20: 49.5 s, +203 MB (about 68 X).
[source] at F = 5, P = 2506, one (n, P) float64 array is 20 GB. Fixes (exact): stream row blocks
accumulating the (P, P) meat and sums; share one X across folds; replace the per-column `jvp` loop
with the closed-form Gram blocks `LogisticStack.information` already has.

**C3 `marginal_bounds`, continuous outcome: default quantile candidate is a HiGHS LP (blocker).**
`sensitivity/marginal.py:633-647`, `743-844`, `1053-1130`. Per Gamma, arm, side, repeat and fold,
`QuantileRegressor(alpha=0, solver="highs")` on a fancy-indexed X copy, plus boosted quantile,
mean and tail candidates. [measured] 4000 x 160: 14.3 s, +189 MB; roughly n^1.7-2 times p.
[extrap] about 1e8 s per fit at 2e5 training rows x 500. Dropping the candidate is a modelling
choice. Exact options: an interior-point (Frisch-Newton) quantile solver, row indices instead of
copies, one quantile fit shared across Gamma values with the same tau.

**C4 `learners()` density coverage test (blocker for continuous-dose fits at wide p).**
`validation/_density_checks.py:186-440`, invoked from `validation/_learner_assessment.py:1517`.
Spline design n x (4p+1) (linear fallback only when columns > n/20), a full SVD, a full `pinv`,
and 199 null draws. [measured] n 20000, m 81: 1.53 s; peak 5-7x the design. [extrap] m = 2001:
design 16 GB, peak 80-90 GB, hours. Fix (exact): accumulate the Gram in row blocks, eigendecompose
once (m small), apply in row blocks, null draws in blocks.

**C5 `covariate_balance` (point) (major).** `sensitivity/balance.py:284-307`, `575-577`,
`705-742`. A per-column list copy (one X), `np.column_stack` (second X), `matrix[recorded]`
(third, even when all rows recorded), then per covariate four masked `_weighted_moments` calls.
[measured] 100000 x 300: 3.76 s, +458 MB (1.9 X); linear in n and p. [extrap] about 63 s and
+7.6 GB at 1e6 x 500. Fix (exact): blocked group-weighted reductions `w @ X`, `w @ X**2`; a
prototype matched `smd_weighted` to 1e-16 and ran 6x faster at 100k x 300 with half the memory.

**C6 `refute()` default battery: per-draw X copies (major).** `data/causal_data.py:2314-2341`
(`with_extra_covariate` hstack, via `refute.py:5608`), `data/causal_data.py:1669-1709` (`subset`,
via `refute.py:6796`). Placebo shares X; each noise draw hstacks n x (p+1); each subset draw
copies 0.7n rows. [measured] 50000 x 300, peak above entry: placebo +3.9 X, random common cause
+4.9 X, subset +3.4 X (the 3.9 X baseline is the estimator refit). [extrap] about 24 GB per noise
draw at 1e6 x 500 with cheap learners. Fix: add the noise column inside the learner design
concatenation; pass the subset row index into the refit and slice folds from the original X.

**C7 `refute(sample_limit=...)` duplicate check keeps every column's bytes (minor).**
`validation/_sampled_refute.py:324-346`, `431-441`. `dict[bytes, str]` of every column's bytes.
[measured] 100000 x 300: 0.61 s, +218 MB. Fix: blake2b digest keys, verify on collision.

**C8 data fingerprint copies X on every fit and checkpoint (minor, cross-cutting).**
`provenance.py:51-67` (`np.ascontiguousarray(...).tobytes()`), used by `data_fingerprint`,
`_sampled_refute.py:463`, `_refute_checkpoint.py:359`, `_simulated_confounding_fixed.py:119,125`,
`study.py:7221`. [measured] 240 MB array: +229 MB per call, versus +0 MB hashing a `memoryview`.
Fix: `hasher.update(memoryview(values).cast("B"))`; the digest is byte-identical.

**C9 plasmode draws gather X twice per draw (minor, opt-in).** `validation/_point_generated.py:1100-1115`. [source] 400 draws.

**C10 `covariate_balance` over time (minor).** `sensitivity/balance_time.py:617-1050`: full
length masks per exposure x stratum x contrast x covariate; strata grow like 2^t. [measured] about
0.95 ms per output row at n 20000. Fix: sort by stratum once, segment reductions.

**C11 pre-treatment negative-control checks (minor).** `validation/refute.py:1323-1331`,
`5067-5100`: two `LinearRegression` fits on a copied `matrix[rows]`, plus a per-column gather and
`allclose`; run twice. [extrap] about 100 s and 6 GB per check. Fix: blocked normal equations,
digest comparison.

**C12 policy refuters rebuild a dataframe from X (minor).** `validation/refute.py:3326-3330`,
`5550-5554`, `validation/_band_placebo.py:329,576`,
`sensitivity/_simulated_confounding_request.py:965`. Build once, reuse.

**C13 `learners()` refit multipliers.** Default plans 89 refits, `checks="all"` 329
(`validation/_learner_assessment.py:918-1138`, `_subsample_ladder.py`). A multiplier on the
estimator's own refit; not in default `assess()`.

**C14 `plotting.balance` draws every flagged covariate (minor, display).** `plotting/_weights.py:633-657`; at p = 500 with weak weighting the figure is about 135 in tall; `page=` exists.

## Checked and fine

Default `assess()` rows (cache keys hash only caller-supplied n-vectors), `nuisance_models`,
`score_equations`, `support`, `corrections`, the doubly robust omitted-variable family,
`benchmark()` gating and refit, simulated-confounding cells, positivity, e-values, missingness,
tilt targeting, rule bounds, binary `marginal_bounds`, every plot except `balance`, the placebo
refuter, `planned_refits`, `learners(plan_only=True)`, study report construction, exposure-ranking
assessment composition.
