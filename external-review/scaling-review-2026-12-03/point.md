# Point-treatment estimators at 1e6 x 500

Worker report from the 2026-12-03 wide-feature scaling review (cleverly-tmle main `628f4134`).
Scope: `estimators/` (TMLE and its targets, conditional, EP, MSM, C-TMLE, DR-TMLE, AdaptiveIPTW,
adaptive TMLE, dose response, mediation, direct effect, two-phase, composite, reduced), `riesz/`,
`exposure_ranking.py`. X is one float64 n x p copy (4.0 GB at 1e6 x 500); "peak/X" is the
tracemalloc peak of the fit divided by X, excluding the user's frame (one more X). Single thread,
n up to 100k; no 1e6 run. Labels: MEASURED, EXTRAPOLATED, SOURCE. Peak/X was stable from n = 10k
to 80k, so it is extrapolated linearly in n.

## Verdicts

| family | verdict | reason |
| --- | --- | --- |
| Point TMLE: ATE, ATT, ATC, RR, OR, PAR, PAF, counterfactual means, K arms | PASS on time; memory-bound | library overhead linear in np (about 90 s at 1e6 x 500); library peak 3.1 X plus the frame, about 16.4 GB with no-op learners (C1) |
| Conditional / effect-modification TMLE, EP (fixed and CV sieve), MSM, effect curves | CLEAN PASS | peak/X 2.5-4.7 at p 100; cost in basis terms q, not p |
| AdaptiveIPTW | CLEAN PASS | peak/X 3.3, no p loop |
| DR-TMLE | PASS, large multiplier | memory as TMLE; fit cost 5.8x ATT at F 10 (45 leave-two-out pair fits); default-library plan up to 57,060 candidate fits |
| C-TMLE greedy (default strategy) | BLOCKER | p(p+1)/2+1 propensity fits per branch x 6 branches; 2,254,518 planned fits at p 500 (C2, C3) |
| C-TMLE ordered / lasso / discrete / learners / oat | MAJOR (memory) | retained candidates keep 7-35 n-vectors each; full per-arm designs +2.1 X (C3, C4) |
| C-TMLE derivative | CLEAN PASS (search) | 2K columns, one solve; still pays C4 designs |
| Adaptive TMLE | BLOCKER for p above about 30 | dictionary 6p + p(p-1)/2 + 1 columns, about 13 dense copies, Python feature-sign solver about q^2 (C5) |
| Mediation | MAJOR (memory) | peak/X 6.4-7.6; every fold predicts every row (C6) |
| Dose response / MTP / shift density | BLOCKER (clean refusal) | hazard table n(K+1)/2 x (p+K); 453 GiB at default bins (C7) |
| Riesz direct representer | BLOCKER above 3 continuous history columns | 1 + L J^d dictionary, 3,375 columns at d 3 (27 GB) (C8) |
| Exposure ranking / variable importance | BLOCKER at default `keep_fits=True` | one full data and fit retained per candidate (C9) |
| `n_jobs > 1` | MAJOR | designs memmapped to `/dev/shm` (2 X) plus a training copy per worker (C10) |
| Direct effect, composite, reduced, two-phase | source scan only | no p-dependent loop; share C1 |

## Chokepoints

**C1 point TMLE holds 3.1 X (5.5-6.8 X with the library GLM) and has no memory guard (major on
16 GB).** `data/validate.py:640-700` (two n x p boolean arrays; `matrix[:, keep]` copies even when
nothing is dropped); `data/causal_data.py:2855-2915` (two copies in `_encode_covariates`);
`estimators/_nuisance.py:3106` (`treatment_design` hstack, a persistent second X; the counterfactual
arms are `RowDesign`s as X106 left them); `_nuisance.py:1654-1688` (`design[rows]` per fold).
MEASURED with Dummy learners peak/X 3.07-3.21 independent of F; 5.5 (F 3) and 6.8 (F 10) with the
library GLM. EXTRAPOLATED 12.4 GB + 4 GB frame. No byte preflight on point estimators. Fixes
(exact): return the matrix when `keep.all()`, blocked finiteness, skip single-block hstack;
build each training matrix as `[treatment_block[rows], covariates[rows]]`; add
`max_memory_bytes=` and a refusal to `TMLE.fit`.

**C2 greedy C-TMLE: O(p^2) propensity fits per branch, no guard (blocker).**
`estimators/ctmle.py:4971-5011` (`_forward_path`), `:4486-4542`. MEASURED fits per branch exactly
p(p+1)/2+1; 52.7 s at p 16. `planned_fits`: 3,798 at p 20, 90,918 at p 100, 2,254,518 at p 500.
The greedy search is the analysis. Fix directions: a `max_fits=` refusal naming `ordered` or
`lasso`; warm starts from the parent set (same optimum within tolerance); pre-screening is an
analysis change.

**C3 C-TMLE propensity cache and candidate path retain O(n) per candidate (blocker for greedy at
p above about 50; major for ordered).** `ctmle.py:4476-4480` (cache never evicted),
`:1887-1900` (`_Candidate` arrays), `:5229-5236` (all five selection-fold selectors alive).
MEASURED at n 20k: greedy 1.0 MiB per cached set; ordered 5.5 MiB per covariate. EXTRAPOLATED
ordered 137 GB at p 500; greedy 6 TB. Fix (exact): scalar records per candidate, rebuild arrays
only for the accepted one, bounded cache. X106 part J did this for `SurvivalCTMLE` only.

**C4 C-TMLE builds full per-arm counterfactual designs; lasso retains 101 candidates (major).**
`ctmle.py:3934-3935`, `:5289`, `:5315`, `:5336`, `:5345`, `_oat_stack.py:869`. MEASURED +2.1 X over
TMLE for the cheapest strategy; lasso default grid peak 537 MiB at 20k x 20 (27 GB at 1e6,
p-independent). Fix (exact): `counterfactual_rows`; release rejected states.

**C5 adaptive TMLE: dense p^2/2 dictionary, 13 copies, Python active-set solver (blocker for p
above about 30).** `estimators/_working_basis.py:90-165`, `atmle.py:215-258`, `:305-330`,
`:372-470`, `:741-760`. q = 6p + p(p-1)/2 + 1 (311 at p 20, 6,051 at p 100, 128,251 at p 500).
MEASURED about 13 (n, q) copies; time roughly q^2 (83.8 s at q 311, n 3,000); at p 20 the Python
`_feature_sign` is 97% of the fit, which revises X106 part E's p = 4 profile. EXTRAPOLATED 32 GB at
p 20, 160 GB at p 50; at p 500 the Gram alone is 131 GB, so the full default dictionary is
infeasible in any implementation. Fixes: blocked dictionary and Gram from raw covariates; a
compiled path on the precomputed Gram keeping the lambda grid, scaling and KKT acceptance; a size
refusal (R-D4 pattern). Screening interactions is an analysis change.

**C6 mediation: about twice point TMLE's copies (major).** `estimators/_mediation_nuisance.py:214-290`
(`mw`, `observed_design`, full arm designs for q, r, b, predicted on every row of every fold).
MEASURED peak/X 6.4-7.6. EXTRAPOLATED 26-30 GB + frame. Fix (exact): predict held-out rows only
where other views are unused; `RowDesign` blocks; release per fold.

**C7 continuous treatment hazard table grows as n^(5/3) x p (blocker, clean refusal).**
`learners/density.py:184-211`, `:1448-1466` (sparse route needs `records*(p+2) <= 2^31-1`, so off
above p about 22 at 1e6), `:1544-1585`, `estimators/dose_response.py`. SOURCE 453 GiB at default
K 194, 36.5 GiB at K 20, 18.8 GiB at 10 bins. MEASURED at 10 bins, p 80: 3 ms per row; per-node
`covariates[index]` re-copies (`causal_data.py:297-327`). Fixes: streaming IRLS for the library
GLM or sklearn LR; hoist the per-node gather. `ratio="classifier"` is an analysis change.

**C8 Riesz direct representer tensor-cosine dictionary J^d (blocker above 3 continuous history
columns).** `riesz/dictionary.py:98-120`, `riesz/_refusals.py:277-307` (`DICTIONARY_LIMIT = 4096`,
no n term), `riesz/min_distance.py:211`. MEASURED p 4 (625 columns) 5.4 s at n 4,000; p 5 did not
finish in 100 s. SOURCE at 1e6: J 15, d 3 gives 3,375 columns, 27 GB dense, 54 GB with the weighted
temporary. Fixes: blocked Gram with on-the-fly dictionary evaluation; a bytes guard beside the
column guard. An additive sieve is an analysis change.

**C9 exposure ranking retains a full fit and data per candidate (blocker at default).**
`exposure_ranking.py:1035-1050`, `:1105-1140`, `:1145-1230`, `:810-851`. MEASURED retained 18.6 X
at C 10, 30.6 X at C 20. With `keep_fits=False` retained 4.0 X, peak 9.9 X, data prepared twice.
Fixes: release candidate data by default and keep summaries; share one covariate matrix and build
each design as a view or `RowDesign`.

**C10 `n_jobs > 1` replicates designs (major).** `utils/parallel.py`, `_nuisance.py:1458-1497`.
MEASURED at 100k x 400: RSS sum 3.1 / 8.7 / 12.9 X for 1 / 2 / 4 jobs; `/dev/shm` 2.0 X; no wall
time gain with cheap learners. Fixes: a thread backend for GIL-releasing learners, or fold indices
plus one shared memmap.

## Default learner stack (user-visible cost)

`planned_fits`: default TMLE ATE 20 learner fits / 360 candidate fits (120 forests); DR-TMLE up to
3,170 / 57,060; AdaptiveIPTW up to 475 / 8,550. Single fits at 10k x 300: HGB 6.4 s, RF 37.5 s,
L1 LogisticRegressionCV 9.7 s; forest about n^1.3 p^0.4. EXTRAPOLATED one forest fit about 5 CPU-h at
1e6 x 500, so a default ATE is of order 10^2 to 10^3 CPU-hours.

## Checked and fine

Point TMLE counterfactual arms via `counterfactual_rows` (peak/X 4.8 / 5.1 / 5.7 at K 2 / 5 / 10);
shared nuisances across ATT, ATC, RR, OR, PAR, PAF; conditional TMLE, EP and AdaptiveIPTW;
DR-TMLE slabs are n-vectors; derivative C-TMLE; targeting-curve, dose and binned-density guards;
Riesz column refusal; `planned_fits` is cheap (0.01 s at p 500).

Not covered: profiling of direct effect, composite, reduced, two-phase, MSM, effect curves at wide
p (source scan only); bootstrap and cluster-jackknife refits (each copies X via `data.subset`);
C-TMLE `learners` and `oat` at wide p.
