# X176 audit evidence for X143: sensitivity bounds at scale

Audit row X176 (E-value, marginal sensitivity model bounds, missingness tilt and `tipping_gamma`),
on cleverly-tmle main `4e57880a`, 4 cloud cores, BLAS and OpenMP on one thread. Harness cells
use the X145 harness with route `external-review/library-audit-2026-12-06/evidence/X143/X176-scale/scale/sens_route.py` (the base point TMLE fit
runs in the build stage; each timed stage is one call of the free function, since the facade
caches each call on the result and its warm repeats would time a cache hit). Data: the harness's
`point` family, binary outcome with about 20% missing (`missing_outcome`), p = 100 (355 encoded
columns, design 285 MB at n = 100k), L0 learners; warm medians of 3 repeats after a cold call; no
cell flagged `LOADED`. Ladder rungs come from the single-run probe `external-review/library-audit-2026-12-06/evidence/X143/X176-scale/p02_scale.py`.

## Harness cells (R0: n = 100,000, p = 100, L0)

| cell | status | cold s | warm median s | peak RSS GB | RSS after the build stage GB | fits counted |
| --- | --- | --- | --- | --- | --- | --- |
| X176-R0-fit (point TMLE, missingness learner) | completed | 10.5 | 10.2 | 1.47 | 0.62 | 30 (planned 30) |
| X176-R0-tipping (`tipping_gamma(fit, "ate")`) | completed | 137.5 | 127.7 | 1.47 | 1.25 | 0 |
| X176-R0-tipping after X176-F4 (cleverly-tmle `claude/x176-f4-tipping-speed` 04679b0f), `LOADED` | completed | 7.07 | 6.86 | 1.47 | 1.26 | 0 |
| X176-R0-tilt (`missingness_tilt`, default 11-point grid) | completed | 1.25 | 1.38 | 1.47 | 1.25 | 0 |
| X176-R0-evalue (`evalue(fit)`, derived RR) | completed | 0.07 | 0.00 (memoized on the result) | 1.47 | 1.25 | 0 |

## Ladders (p02, single runs)

| analysis | outcome | n = 10k | n = 30k | n = 100k | fit at each rung |
| --- | --- | --- | --- | --- | --- |
| `tipping_gamma` | binary, 20% missing | 12.8 s | 33.9 s | 143 s | 0.8, 1.8, 10.2 s |
| `missingness` (default grid) | binary, 20% missing | 0.12 s | 0.40 s | 1.34 s | |
| `evalue` | binary | 0.01 s | 0.04 s | 0.06 s | |
| `marginal_bounds` (default grid) | binary | 0.01 s | 0.04 s | 0.08 s | |
| `marginal_bounds(gamma=2.0)` | continuous | 231 s | 1,487 s | not run (extrapolated 3.2 to 4.1 h, exponents 1.7 to 1.9) | 0.5, 2.0 s |

Every analysis cell shares the 1.47 GB peak of its build stage, which fits the base TMLE, so the
harness peak cannot isolate an analysis; its RSS during the timed stages stays at 0.69-0.70 GB.
The per-stage figures come from p02, which resets the peak at each stage: at most 0.03 GB above the
fit for the binary analyses (tilt, tipping, E-value, bounds) and 0.31 GB for the continuous bound
at 30k. The quantile LP itself (p01, one `QuantileRegressor(highs)` fit): 2.7, 8.1, 23.2,
87.5 s at 2k, 4k, 8k, 16k rows x 100 columns; 9.5 s at 2k x 355; 1,133 s and 2.1 GB RSS at
20k x 355 (n exponent 1.7 by least squares over 2k to 16k rows, 1.9 on the top step, 2.1 from
2k to 20k at 355 columns).

## Readings against the plan's thresholds (section 4)

| measure | reading | verdict |
| --- | --- | --- |
| `tipping_gamma`, no refit | 127.7 s against max(60 s, 0.5 x 10.2 s) = 60 s; 6.9 s after the F4 fix | major: X176-F4 (under the 30 min blocker line); passes after the fix |
| `missingness_tilt`, `evalue`, binary `marginal_bounds` | 1.4 s, 0.07 s, 0.08 s | pass |
| continuous `marginal_bounds` default (two non-unit Gammas, 40 quantile and tail learner fits) | extrapolated 6 to 13 h single-threaded at 100k x 100 (from the 10k/30k ladder, exponent 1.7, and from the LP cell at 20k x 355); each LP fit far above 1.3 x the 10 s fit | major: X176-F2, owned here (X143's scoped chokepoint) |
| peak memory above the input | 1.47 GB peak at R0 (the fit's high-water mark); the analyses add at most 0.03 GB (binary) and 0.31 GB (continuous, 30k) per p02; the LP adds 2.1 GB per concurrent fit (`n_jobs`) | pass (3 GB, 8 designs) |
| growth with n of library code | `tipping_gamma` 1.2 between 30k and 100k; tilt grid 1.0 | `tipping_gamma` is linear per probe and its cost is the probe count (F4) |

R1 (CatBoost): not run. The tilt, the tipping search, the E-value and the binary bounds read the
fit's stored nuisances and fit no learner, so their cost does not depend on the fit's learner;
the continuous bounds fit their own default quantile and tail learners whatever the fit used.
The p ladder was not run for the same reason: past the fit, no X176 analysis reads the
covariates except the continuous bounds' learners, whose cost the LP cells above give in p.

## For X143's chokepoints

- **Continuous `marginal_bounds` (X176-F2):** the cost is the default
  `QuantileRegressor(solver="highs")` candidate, an exact LP with 2m + 2p variables fitted per
  fold half, side, arm and Gamma. Candidates for X143's plan: an interior-point or first-order
  quantile solver, row indices in place of copies, and sharing a quantile fit across Gammas only
  where tau is the same. A change of the default learner moves study SH
  (`marginal-bound-limit-coverage`), which ran the default quantile and tail learners. Until the
  fix, X176's minors PR prices the continuous branch `expensive` in the capability row and the
  docs state its cost and the `quantile_learner=` option.
- **`tipping_gamma` (X176-F4):** a new chokepoint outside X143's scope, fixed by X176
  (`external-review/library-audit-2026-12-06/evidence/X143/X176-scale/F4/plan.md`: adaptive probe grid and a point-only tilt).
