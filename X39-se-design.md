# X39 standard-error fix: design (for plan rev 4.3)

Status: **rev 2** (2026-10-15). Rev 1 was the design and scratch pilot. Rev 2 answers every
finding of `X39-se-design-review.md` (here "RV": 7 majors, 9 minors, 4 nits), records Eric's
decisions, and records the package implementation of steps S1 to S6 on `cleverly-tmle` branch
`claude/project-thread-qy2g99` (section 10). Rev 1 code locators are at commit `1aa9c4a5`
(worktree `/home/claude/x39-head-wt`). Rev 2 locators name files on the branch head.
Research locators cite `X39-variance-research.md` (here "VR") by its section and the source locator
it records. Diagnosis locators cite `X39-band-diagnosis.md` (here "BD").

## Rev 2: review remediation

| RV item | severity | rev 2 change | section |
| --- | --- | --- | --- |
| T-c (M1) fast-path exactness | major | the six cases are named and handled in code: presence reads $c > 0$, every learner starts cold from its own initial value, counts are frequencies and the SE uses counts, a declared `frequency_exact` protocol, the outcome scaler recomputed on $c > 0$ with categorical nodes only, and the counts are the `bincount` of the `run_bootstrap` index draw. T1 has a witness or a mutation for each case | 4.2, 7 |
| G-a (M2) defaults move studies | major | **decided**: `bootstrap_interval="percentile"` stays the default and keeps `np.quantile`. BCa is an explicit opt-in. No committed study moves | 4.1 |
| R-a, R-b (M3) post-reading Wald rule and plan 5.3 collision | major | the amendment of plan section 5.3, the post-reading rows and the lock are written. The choice stays with Eric (Q-E3, Q-E6) | 5.3 |
| G-c (M4) band construction | major | **decided**: studentized sup-t, fixed now. The argument is written, and a band-pilot stop leads to diagnosis, never to a switch of construction | 4.5 |
| P-d (M5) jackknife-t | major | the rejection is written with its three reasons | 4.6 |
| G-b (M6) licensing matrix, cross-fitted rows | major | the matrix is written and implemented through support rows (rev 2.1: the kinds `bootstrap_bca` and `bootstrap_band`, listed by no row until S7). The `SDR` band carries the label `experimental`. The six cross-fitted rows get a post-reading row and their own warning text | 4.7, 5.1 |
| S-b, S-c (M7) cost | major | re-costed at the measured R, with ranges. A failed $\varphi$ gate means stop and re-plan, never a cut of B or R. Measured $\varphi$ is in section 10 | 5.5, 10 |
| T-b | minor | Wald and BCa are both first-order valid here; theory does not rank them. Cramér's condition fails on a finite-support law, so Hall's second-order result and the $q_2$ term are working approximations. The interval conditions are listed | 4.4, 6 |
| P-a | minor | the paired comparisons are printed | 2.7 |
| P-c | minor | the light-row over-coverage caution is on the page draft | 2.7, 6 |
| P-e (Q-E1) | minor | **decided**: B = 399, and the claim names it. The warning text names `n_bootstrap=399` | 4.1 |
| W-b | minor | 0.125 is disclosed as post-reading and tied to the gate. Cross-fitted and unmeasured fits get a text that does not advise the bootstrap. A "warning fired" reporting column is added to the primary study (S7) | 4.3 |
| G-d | minor | T1 to T4 gain the listed witnesses and mutations. The pilots record per-replicate failure and separation counts | 7 |
| G-e | minor | S3 runs first in `truth_bootstrap`. A stop leads to diagnosis | 5.4 |
| G-f | minor | point `TMLE` returns the plug-in SE through the same contract. A derived contrast takes BCa with the acceleration of its own derived curve, and a mix of intervals is refused | 4.1 |
| G-g | minor | the tail misses are reporting columns, not gated | 5.2 |
| G-h | minor | covered by the licensing matrix: no `SDR` band row | 4.7 |
| N1 | nit | `SparseInfluenceWarning` subclasses `UserWarning` | 4.1 |
| N2 | nit | sign and kurtosis conventions defined: `edgeworth_loss` is positive for a shortfall and uses excess kurtosis; Kish uses raw $\hat\kappa$ | 2.5, 4.1 |
| N3 | nit | S1 count corrected to 8; `binary_k5_msm` holds no row below $2n_\kappa$ | 5.1 |
| N4 | nit | "three heavy means" corrected | 0 |

## 0. Decision summary

| question | recommendation | evidence |
| --- | --- | --- |
| Q1 band critical value | Do not use the exact Gaussian critical value as the X39 fix. It moves joint coverage by +0.002 (0.928 to 0.930). Keep the package default (`"rademacher"`) unchanged in X39, so no committed study moves. The X39 band becomes a refit-bootstrap studentized sup-t band | pilot table 2.3; BD section 3 row "band construction" |
| Q2 interval for sparse followers | Opt-in refit bootstrap on `LTMLE` and `SDR`, in sample: `n_bootstrap=B` with a new `bootstrap_interval` keyword. Its default stays `"percentile"` (rev 2, M2); `"bca"` is the opt-in pointwise interval. A studentized bootstrap sup-t band is built when `simultaneous=True`. It runs on an exact frequency-weighted fast path. The Wald interval stays the default. A new `SparseInfluenceWarning` names the bootstrap when the influence-curve diagnostics flag the estimand. No refusal | pilot tables 2.1 to 2.4; VR Part 1 ranked item 2 |
| Q2 diagnostics | `result.diagnostics.influence()`: Kish $(\sum D^2)^2/\sum D^4$, $\hat\gamma$, $\hat\kappa$, the relative SD of the variance estimate $\sqrt{(\hat\kappa-1)/n}$, the Edgeworth-predicted two-sided loss $-\phi(z)\,q_2/n$ (positive for a shortfall; $\phi(1.96) = 0.0584$), and with a bootstrap the BCa $z_0$ and $\hat a$ | VR Part 1 item 5; pilot table 2.5 |
| Q3 pilot | The bootstrap fixes the pointwise and the joint shortfall on the S2 band law. BCa reads 0.945 to 0.962 on the two heavy means and the contrast `respond vs low`. Wald reads 0.917 to 0.925. The studentized sup-t band reads 0.965; the Wald-curve band reads 0.928. Cross-fitting and the stacked sandwich do not fix it | section 2 |
| Q4 study claims | Every single-fold truth row gates the BCa interval. The Wald interval stays gated only where $n \ge 2 n_\kappa$, and is a reporting row below that. The band gates the studentized bootstrap sup-t band. The Wald calibration family moves its cells to $n \ge 2 n_\kappa$ (option C1, section 5.3) | truth-row bins, table 5.1 |
| cost | Bootstrap phases add about $925\varphi + 317$ cloud CPU-h at B = 399, where $\varphi$ is the package fast path's cost over the scratch engine. At $\varphi = 1$ the plan total rises from about 554 to about 1,800 CPU-h | section 5.5 |

## 1. What the pilot answers, and what it cannot

| item | value |
| --- | --- |
| engine | `_x39/sefix/eng.py`: the rev-4 numpy `LTMLE` (`_x39/rev4/engine.py`) on a sample collapsed to distinct rows with weights $c_i/n$. A bootstrap resample is a multinomial count vector over the distinct rows, which gives the resampled data set's estimate exactly. Each node regression is warm-started and solved to $10^{-12}$ |
| check against `cleverly` | `_x39/sefix/check.py` on stored band-pilot fits: the estimate differs by at most $9.7 \times 10^{-13}$, and the SE by a relative $7.8 \times 10^{-6}$, which is the ddof factor |
| arm "band" | the S2 band law `band\|S2:band_k5\|n64000\|LTMLE\|K5\|m3\|(0.25, 0, 3.5)\|low`, seeds of `_x39/banddiag/fit_S2_64000_*.jsonl`, 6 plans, 11 estimands, R = 600, B = 199 |
| arm "switch" | the truth row `categorical_k5_switch` on (0.5, 0.1, 3.5), n = 72,000, plans `low` and `switch`, seeds `stream_seed("sefix\|S2:categorical_k5_switch\|n72000", r)`, R = 600, B = 399 |
| arm "cf" | `cleverly` `LTMLE` five-fold, `SDR` five-fold and `SDR` in sample, plans `low` and `high`, on the band seeds, R = 600 (`_x39/sefix/cf.py`) |
| run discipline | four processes, `OMP_NUM_THREADS=1`, `X39_PILOT_SCRATCH` unset, about 10 CPU-h in total |
| not covered | `SDR` bootstrap (the engine is `LTMLE` only); the S3 rows; the policy-plan bootstrap outside the band law; any K = 3 or K = 4 row. VR "Caveat" says no published source tests this regime, so these numbers are the only evidence |

## 2. Pilot results

Coverage is at 0.95. The bracket is the 99 percent Clopper-Pearson interval at R = 600, which is
about ±0.025 wide. "below" is the share of replicates whose interval lies above the truth (the
estimate is too high); "above" is the converse. Width is the mean width over the Wald width.

### 2.1 Pointwise, S2 band law, the heavy means (`_x39/sefix/final.txt`)

| estimand | method | coverage [99% CI] | below | above | width / Wald |
| --- | --- | --- | ---: | ---: | ---: |
| `ey_regimen[high]` | Wald (IC SE) | 0.922 [0.889, 0.947] | 0.048 | 0.030 | 1.000 |
| | stacked sandwich | 0.942 [0.912, 0.964] | 0.040 | 0.018 | 1.024 |
| | grouped jackknife, $t_{49}$ | 0.952 [0.924, 0.971] | 0.038 | 0.010 | 1.100 |
| | bootstrap SE, Wald | 0.945 [0.916, 0.966] | 0.038 | 0.017 | 1.048 |
| | percentile | 0.948 [0.920, 0.969] | 0.033 | 0.018 | 1.069 |
| | basic | 0.933 [0.903, 0.957] | 0.055 | 0.012 | 1.069 |
| | bootstrap-t, equal-tailed | 0.975 [0.954, 0.988] | 0.012 | 0.013 | 1.192 |
| | bootstrap-t, symmetric | 0.968 [0.945, 0.984] | 0.027 | 0.005 | 1.177 |
| | **BCa** | **0.962 [0.937, 0.979]** | 0.018 | 0.020 | 1.121 |
| `ey_regimen[switch]` | Wald | 0.925 [0.893, 0.950] | 0.048 | 0.027 | 1.000 |
| | sandwich | 0.927 | 0.053 | 0.020 | 1.028 |
| | jackknife | 0.943 | 0.045 | 0.012 | 1.093 |
| | percentile | 0.942 | 0.040 | 0.018 | 1.077 |
| | bootstrap-t, symmetric | 0.953 | 0.035 | 0.012 | 1.147 |
| | **BCa** | **0.955 [0.929, 0.974]** | 0.028 | 0.017 | 1.117 |
| `ate_regimen[respond vs low]` | Wald | 0.933 [0.903, 0.957] | 0.040 | 0.027 | 1.000 |
| | **BCa** | **0.945** | 0.033 | 0.022 | 1.068 |
| `ey_regimen[low]` (light tail) | Wald | 0.950 | 0.028 | 0.022 | 1.000 |
| | **BCa** | **0.962** | 0.022 | 0.017 | 1.076 |
| `ey_regimen[mix]` (Kish 1,536) | Wald | 0.930 [0.899, 0.954] | 0.033 | 0.037 | 1.000 |
| | **BCa** | **0.940** | 0.027 | 0.033 | 1.050 |

The `mix` mean reads low under every method, including the jackknife. Its tail is light (Kish
1,536). Its 99 percent interval contains 0.95, so the pilot reads it as Monte Carlo spread, not as
a sparse-follower effect.

### 2.2 Pointwise, the `categorical_k5_switch` truth row

| estimand | Wald | sandwich | jackknife | percentile | bootstrap-t sym. | BCa | BCa width / Wald |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `ey_regimen[low]` | 0.937 | 0.943 | 0.945 | 0.947 | 0.943 | 0.943 | 1.039 |
| `ey_regimen[switch]` | 0.912 [0.878, 0.939] | 0.930 | 0.940 | 0.953 | 0.963 | **0.952 [0.924, 0.971]** | 1.062 |
| `ate_regimen[switch vs low]` | 0.942 | 0.948 | 0.957 | 0.948 | 0.963 | **0.950 [0.922, 0.970]** | 1.051 |

Wald misses on both sides for `switch` (0.047 below, 0.042 above). BCa misses 0.017 below and
0.032 above. The truth pilot read 0.9225 for the contrast (BD section 6). This stream reads 0.942,
inside the binomial spread of R = 400 against R = 600.

### 2.3 Joint coverage

| band | S2 band law, 11 estimands | `switch` row, 3 estimands | critical value, mean (SD) |
| --- | --- | --- | --- |
| package Rademacher, 2,000 draws, IC SE (today) | 0.928 [0.897, 0.953] | 0.925 | 2.701 (0.033) |
| exact Gaussian $N(0, \hat R)$, $10^5$ draws, order statistic, IC SE | 0.930 [0.899, 0.954] | 0.927 | 2.719 (0.005) |
| Gaussian critical value, jackknife SE | 0.915 | 0.928 | 2.719 |
| bootstrap sup-t, bootstrap SE (non-studentized) | 0.945 [0.916, 0.966] | 0.935 [0.905, 0.958] | 2.736 (0.094) |
| **bootstrap sup-t, studentized** $\max_j \lvert\psi^*_j-\hat\psi_j\rvert/SE^*_j$ | **0.965 [0.941, 0.981]** | **0.957 [0.931, 0.975]** | 3.090 (0.237) |
| pointwise Wald read jointly (control) | 0.635 | 0.840 | 1.960 |

Rademacher minus Gaussian critical value: mean −0.018, SD 0.034 (band law). The oracle critical
value is 2.7178 (BD section 2), so the exact Gaussian value is right and the Rademacher value runs
low. That accounts for +0.002 of joint coverage here. The standard error carries the shortfall.

### 2.4 Cross-fitting (`cleverly`, band seeds, R = 600)

| arm | `ey_regimen[high]` coverage | SE ratio | CPU per fit, 2 plans |
| --- | --- | ---: | ---: |
| `LTMLE`, five folds, package SE | 0.928 [0.897, 0.953] | 1.028 | 1.11 s |
| `LTMLE`, five folds, fold-honest SE $\sum_v (n_v/n)\,\mathrm{var}_v(D)$ | 0.928 (identical) | 1.028 | |
| `SDR`, five folds | 0.935 [0.905, 0.958] | 1.031 | 1.48 s |
| `SDR`, in sample | 0.922 [0.889, 0.947] | 0.984 | 0.85 s |

The package's cross-fit SE already equals the fold-honest form to the printed digits. Cross-fitting
raises the SE ratio above 1 but leaves the lower-side miss at 0.043 to 0.048. It does not fix the
skew term (VR Part 1 item 3 predicts this).

### 2.5 Influence-curve diagnostics per replicate (median [10 %, 90 %])

| estimand | $\hat\gamma$ | Kish | Edgeworth coverage term $\phi(z) q_2/n$ (negative = shortfall) | BCa $\hat a$ | Wald coverage |
| --- | --- | --- | --- | ---: | ---: |
| band `high` | −35.9 [−52.7, −20.9] | 22 [13, 32] | −0.0042 [−0.0095, −0.0011] | −0.024 | 0.922 |
| band `switch` | −28.5 [−41.3, −17.3] | 31 [20, 45] | −0.0026 | −0.019 | 0.925 |
| switch row `switch` | −31.6 [−57.3, −8.9] | 17 [9, 26] | −0.0025 | −0.020 | 0.912 |
| switch row `switch vs low` | −16.6 | 34 [18, 58] | −0.0005 | −0.010 | 0.942 |
| band `high vs low` | −12.9 | 67 [47, 99] | −0.0004 | −0.009 | 0.958 |
| band `low` | −3.6 | 199 [173, 222] | 0.0000 | −0.002 | 0.950 |

Rev 2 convention (N2): `diagnostics.influence()` reports `edgeworth_loss` $= -\phi(z) q_2/n$, so a
shortfall is positive; the column above is its negative. $q_2$ uses the excess kurtosis
$\hat\kappa - 3$; Kish and $n_\kappa$ use the raw $\hat\kappa$. The exact-law Edgeworth loss for `high` at 64,000 is 0.0078 (`_x39/banddiag/edgeworth_S2.log`).
The per-replicate estimate runs low by about half, because $\hat\kappa$ underestimates a heavy
tail. The sample Kish count also runs high: the exact value at $n_\kappa$ is 16 by construction
(section 5.1 of the plan, $n_\kappa = (\kappa - 1)/C_\kappa^2$), and the median reads 22.

### 2.6 CPU per replicate, this machine (about 2.9 times the cloud model's speed)

| method | band law, 6 plans, 64,000 rows (26,069 distinct) | `switch` row, 2 plans, 72,000 rows |
| --- | ---: | ---: |
| point fit (engine, collapsed, cold) | 0.90 s | 0.60 s |
| stacked sandwich, numerical Jacobian | 2.58 s (4 plans) | 1.24 s |
| grouped jackknife, G = 50 | 7.58 s | 0.91 s |
| refit bootstrap | 31.25 s at B = 199 (0.157 s per resample) | 8.09 s at B = 399 (0.020 s per resample) |
| Rademacher critical value, 2,000 draws (package) | 0.45 s | 0.39 s |
| exact Gaussian critical value, $10^5$ draws | 0.03 s | 0.01 s |
| `cleverly` in-sample `SDR`, 2 plans, one full fit | | 0.85 s |

A bootstrap through the package's full refit (`_bootstrap_estimates`,
`longitudinal/estimator.py:4220-4237`) costs about 0.85 s per resample for 2 plans, which is
about 40 times the engine. At B = 399 and R = 1,200 one scenario would cost about 113 CPU-h here.
The fast path of section 4.2 is therefore a precondition, not an optimization.

### 2.7 Paired comparisons (RV P-a, `_x39/sefix/review/paired.log`)

| comparison, same replicates | discordant pairs (first covers only, second covers only) | exact McNemar p |
| --- | --- | --- |
| BCa against Wald, band `high` | 26, 2 | < 0.001 |
| BCa against Wald, band `switch` | 20, 2 | < 0.001 |
| BCa against Wald, `switch` row `switch` | 30, 6 | < 0.001 |
| BCa against jackknife-t, heavy rows | | 0.21 to 0.29 |
| BCa against percentile, band `high` | | 0.10 |
| equal-tailed bootstrap-t against BCa, band `high` | 10, 2 | 0.039 |

R = 600 supports one reading: BCa repairs the heavy rows relative to Wald. The ranking among BCa,
percentile, jackknife-t and symmetric bootstrap-t rests on the reasons of sections 4.5 and 4.6, not
on these readings. Caution for the pages: BCa reads 0.962 to 0.967 on the light rows (`low`,
`mix vs low`, `mixlast vs low`), above Wald's 0.943 to 0.950. That is within R = 600 noise, but
every such row errs in the same direction.

## 3. Q1: the band critical value

### 3.1 Answer

| option | joint coverage, S2 band law | committed studies it moves | verdict |
| --- | --- | ---: | --- |
| keep Rademacher, 2,000 draws (today) | 0.928 | 0 | kept as the package default in X39 |
| make `kind="normal"` use the order statistic and $10^5$ draws | 0.930 | 0 (only `tests/unit/test_inference.py:867-960` uses it, at approximate tolerances) | optional numerical cleanup. It does not fix X39. Not in the X39 order of work unless Eric asks (Q-E2) |
| make the exact Gaussian the default, package-wide | 0.930 | 20 artifact directories (table 3.2) | out of X39 scope. It is a separate roadmap row if Eric wants it (Q-E2) |
| replace the IC SE by the refit bootstrap, studentized sup-t | 0.965 | 0 (opt-in) | **the X39 band** |

`kind="normal"` already draws exactly from $N(0, \hat C/n^2)$ through an eigendecomposition
(`inference/multiplier.py:370-405`). It takes `np.quantile` of the draws (`:329`), not the
$\lceil(1-\alpha)(B+1)\rceil$ order statistic of CCKK (arXiv 1912.10529, eq. 4, PDF pp. 2-5, VR
Part 1 cause (iii)). The module docstring keeps Rademacher as the default and reports an
unregistered simulation where `"normal"` is conservative under weak overlap
(`multiplier.py:85-121`). The pilot agrees in direction: the Gaussian value is 0.018 higher.

### 3.2 Committed studies a package-wide default change would move

All of these hold band cells (`simultaneous=True`) under the default kind. None uses
`kind="normal"`.

| engine | artifact directories under `tests/canonical/` |
| --- | --- |
| sequential (`LTMLE`, one `SDR`) | `lmtp_clustered_ltmle`, `lmtp_ltmle_competing`, `lmtp_ltmle_msm`, `longitudinal_mtp`, `longitudinal_sdr` (SDR), `ltmle`, `ltmle_repeated`, `ltmle_survival`, `stochastic_categorical_ltmle`, `point_survival`, `point_survival_crossfit` |
| point | `drtmle_composite`, `drtmle_mar_multi_arm`, `drtmle_oat_per_arm`, `multi_arm_tmle3`, `npcausal_stratified_incremental`, `tmle3_stratified`, `tmle_mar_arm_indexed_cvtmle`, `tmle_mar_attributable` |
| both | `default_bands` (25 shapes; about 8 sequential: `ltmle_crossfit`, `survival_crossfit`, `competing_crossfit`, `weighted_ltmle`, `weighted_ltmle_crossfit`, `categorical_ltmle`, `categorical_ltmle_crossfit`, `longitudinal_msm`). Its three red cells owned by `band-finite-sample` (`categorical_ltmle` 0.925, `categorical_ltmle_crossfit` 0.932, `cde_z0` 0.917) would move up by about the same +0.002 to +0.005 |

A sequential-only default change would still move the 11 sequential directories and the
sequential shapes of `default_bands`. The X39 design moves none of the 20.

## 4. Q2: the interval for sparse followers

### 4.1 API

| element | design | locator today |
| --- | --- | --- |
| switch | opt-in. `n_bootstrap=B` with a new keyword `bootstrap_interval` in {`"percentile"`, `"bca"`}, default `"percentile"` (rev 2, M2: `np.quantile` stays, so `full_refit_bootstrap` and `known_mechanism` do not move). `"bca"` without `n_bootstrap` is a `ValueError`. No automatic switch: a data-driven switch makes the interval type a function of a noisy statistic (Kish 10-90 % range 13 to 32 for one law, table 2.5) | `LTMLE(..., n_bootstrap=0, bootstrap_resampling="auto")`, `longitudinal/estimator.py:3578-3579`, `:3634-3636` |
| pointwise interval | BCa: $z_0 = \Phi^{-1}(\#\{\psi^* < \hat\psi\}/B)$, $\hat a = \sum D^3 / (6(\sum D^2)^{3/2})$ from the fit's own curve (VR Part 1 item 2, Coyle thesis pp. 11-13), endpoints at the $\Phi(z_0 + (z_0+z_q)/(1-\hat a(z_0+z_q)))$ quantiles, read as order statistics: upper $\lceil q(B+1)\rceil$, lower $\lfloor q(B+1)\rfloor$ | percentile only: `BootstrapResult.summary`, `inference/bootstrap.py:135-166`; `BootstrapSummary`, `inference/influence.py:995-1034` |
| band | with `simultaneous=True` and `n_bootstrap > 0`: the studentized sup-t band $\hat\psi_j \pm c^*\,\widehat{SE}_j$ with $c^*$ the $\lceil 0.95(B+1)\rceil$-th order statistic of $\max_j\lvert\psi^*_{bj}-\hat\psi_j\rvert/SE^*_{bj}$ (VR Part 1 item 2). $SE^*_{bj}$ is the IC SE of the replicate fit | multiplier band only: `simultaneous_bands`, `multiplier.py:407+` |
| refit contract | `RefitFn` returns `(estimate, IC SE)` per name; a bare estimate is a `TypeError` naming the contract (rev 2, G-f). Point `TMLE` returns its plug-in SE through the same contract. A derived contrast (`result.contrast()`) takes BCa with the acceleration of its own derived curve; deriving from inputs with different intervals is a `ValueError` | `RefitFn = Callable[[Any], Mapping[str, float]]`, `bootstrap.py:73`; point estimates only, `estimator.py:4236-4237` |
| fast path | exact frequency-weighted replicate on distinct rows (section 4.2) | none |
| licensing | superseded by RM42b (section 4.7, rev 2.1): the support rows decide, through the kinds `bootstrap`, `bootstrap_bca` and `bootstrap_band`. Rev 1 text: `bootstrap_design_kind` gains `"rule"` and `"policy"` plan kinds and the `SDR` estimator; cross-fitted fits stay diagnostic (X20-bootstrap over-coverage, SE ratio about 1.25, `estimator.py:655-660`) | `estimator.py:661-663`, `:5888-5940`; SDR is never inferential, `:4196-4200` |
| warning | `SparseInfluenceWarning(UserWarning)` (rev 2, N1), raised by an unclustered `LTMLE` or `SDR` Wald fit (no bootstrap, no working model) when an estimand's $\sqrt{(\hat\kappa-1)/n} > 0.125$ (Kish below about 64). The text names the estimand, the Kish count and the Edgeworth estimate. An in-sample fit is told `n_bootstrap=399, bootstrap_interval='bca'`. A cross-fitted fit is told that no validated interval exists for it (X20), and a hazard or projected fit that no study measures its bootstrap. Neither is told to bootstrap (rev 2, W-b) | warning classes, `exceptions.py:172-220`; `PositivityWarning` precedent at `estimator.py:~4405` |
| diagnostics | `result.diagnostics.influence()`: one row per estimand with `kish` ($n/\hat\kappa$, raw kurtosis), `skewness`, `kurtosis` (raw), `variance_rel_sd`, `edgeworth_loss` (positive = shortfall, excess kurtosis), and for a bootstrap fit `bca_z0`, `bca_acceleration`. A capability row for both result families; `run_all()` reports it as a warning when an estimand is sparse | `diagnostics.support()` rows, `validation/longitudinal.py:109-127` |

### 4.2 The fast path

| condition | why |
| --- | --- |
| in sample (`n_folds=1`) | a resample can put one row's copies in a training and a validation fold (roadmap F2 row; X20) |
| every learner finite-dimensional and weight-aware (GLM, quasibinomial GLM, linear regression on the transform) | a frequency weight $c_i$ then gives the same estimating equations as $c_i$ copies of the row. The theory base is the bootstrap of a smooth M-estimator: Tang and Westling (2024), arXiv:2404.03064v2, Theorem 3.4 (roadmap X55 part (a)); Shook-Sa arXiv 2404.16166 §2.3.3, PDF p. 5; Tran arXiv 1810.03030 §3.2, PDF p. 7 (VR Part 1 item 2) |
| mechanism passed as probability columns, or a weight-aware parametric mechanism learner refitted per replicate | known mechanism: the columns are row properties and move with the row |
| no user `weights`, no cluster | the X39 rows need neither. A weighted or clustered fit takes the materialized resample path |

Rev 2 (M1) replaces the rev 1 text. The replicate reads the row index that `run_bootstrap` draws
for the same seed (`run_index_bootstrap`), and its counts are the `bincount` of that index through
the distinct-row map. So both paths see the same replicate. It reruns the node recursion (every
node regression and every fluctuation) on the present rows with the integer counts as weights.
It reuses the count-independent arrays (designs, masks, clever covariates, SDR partial weights).
Each regression starts cold from the learner's own initial value; nothing is warm-started. Rows
whose design and target are equal are merged with summed counts, which is exact for a
frequency-exact learner. Any other fit takes the materialized resample (`run_bootstrap`). The
equality of the two paths is a unit witness (section 7, T1).

| RV 1.1 case | handling (`src/cleverly/longitudinal/frequency.py`) | T1 witness or mutation |
| --- | --- | --- |
| row presence | every presence test reads $c > 0$: the follower check, the policy-arm check, the constant-target test, the fluctuation rows and the curve. The "for all rows" preflights (declared probabilities, bounds) pass on any subset when they pass on the sample. The "exists" checks run per node with the presence mask | a resample with a constant final node equals the materialized refit; the mutation that reads presence from the full-sample followers fails. A seed whose resample loses a node's followers fails on both paths, with equal `n_failed` |
| solver path and separation | cold start, same iterates in exact arithmetic. The package `GLM` raises at separation on both paths, so both drop the replicate. A learner that keeps a diverging last iterate (the study `QuasiBinomialGLM`) agrees only to its tolerance: on the band law at n = 4,000 the two paths differed by up to $5 \times 10^{-7}$, and only on resamples with a separated node | a crafted separated resample raises the same exception type on both paths |
| frequency, not sampling, weights | the counts reach the learners and the fluctuation as weights. The SE is $\sqrt{\sum_i c_i (D_i-\bar D)^2/(n-1)/n}$, the ddof-1 IC variance of the materialized curve. The observation-weight channel is not used, and a weighted fit is ineligible | every T1 comparison checks the SE to $10^{-10}$; the mutation that caps counts at one fails |
| learner eligibility | a learner qualifies only when its class sets `frequency_exact = True` (package `GLM`, study `QuasiBinomialGLM`) or it is plain `LinearRegression`, and it accepts `sample_weight`. Mechanisms must be declared known at every node | a penalized `LogisticRegression` and a cross-fitted fit take the materialized path |
| data-dependent transforms | the outcome scaler is recomputed on $c > 0$; every treatment node must be categorical (no quantile bins) | covered by the eligibility checks |
| RNG stream | `run_index_bootstrap` draws `rng.integers(0, n, n)` from the same spawned `SeedSequence` as `run_bootstrap` | a test asserts that the index read equals the rows `run_bootstrap` subsets |

The targeting-only mutation (node regressions frozen at the full-sample fit) breaks T1, so T1 sees
cause (i).

### 4.3 Why warn and not refuse

| test | reading |
| --- | --- |
| is the composition unsupported | no. Under a known mechanism the remainder is zero (VR Part 1 "Key fact", Rotnitzky et al. arXiv 1705.08582, Lemma 2, eq. (34), PDF pp. 34-35). The Wald interval is asymptotically valid. The shortfall is finite-sample (BD section 3: SE ratio for `high` 0.941 at 64,000 and 1.005 at 128,000) |
| is the trigger a declared, exact property | no. It is a noisy sample statistic (table 2.5). A refusal on it would refuse fits at random near the threshold |
| precedent | `few_cluster_plugin` below `MINIMUM_INTERVAL_CLUSTERS` (`_inference_status.py`) is a count the user controls exactly. Kish is not |

The warning threshold 0.125 is a design choice, not theory, and it is **disclosed as
post-reading**: it was set after the pilot was read, so that it flags the heavy estimands at their
median and passes `low` and `high vs low`. Rev 2 ties it to the Wald gate (RV W-b): the gate's
$C_\kappa = 0.177$ ($n \ge 2 n_\kappa$) tightened to 0.125 for the downward bias of $\hat\kappa$ under
a heavy tail (median sample Kish 22 against the exact 16, table 2.5). $0.125^2 = 1/64$, so the
warning fires when $(\hat\kappa - 1)/n > 1/64$, which is a Kish count below 64 to within $1/n$
(T4 asserts this). The primary study adds a "warning fired" reporting column per truth row (S7),
so the page shows the hit rate below and above $2n_\kappa$. Eric's decision: warn, never refuse.

### 4.4 What the BCa claim rests on

| claim | source | status |
| --- | --- | --- |
| first-order validity of the percentile and BCa intervals with refitted finite-dimensional nuisances | Tang and Westling (2024), Theorem 3.4; Shook-Sa §2.3.3; Tran §3.2 | read sources (VR, roadmap X55) |
| second-order accuracy of BCa (Hall's smooth-function model) | Coyle thesis pp. 11-13, which cites Hall (1992) | Hall not read (VR Part 1 item 2). X39 does not claim second-order accuracy. The tail balance in table 2.1 is a measured property of these laws only |
| the sup-t band | VR Part 1 item 2 | first-order, by the same smooth M-estimator argument applied jointly. Its coverage is measured |

Rev 2 (RV T-b). Wald is first-order valid here too: under a known g the IC SE is consistent (VR
"Key fact"; BD section 3, SE ratio 1.0000 at the GLM limit). Theory therefore does not rank BCa
above Wald. The ranking rests on the pilot and on the registered rows, and the pages say so. Every
law here has finite support, so Cramér's condition fails. Hall's second-order accuracy is formally
unavailable, and the $q_2$ Edgeworth term of `diagnostics.influence()` is a working approximation.
The regime is pre-asymptotic for the bootstrap too: a resample's Kish count is 13 to 32 for
`high` (table 2.5), and no theorem bounds the bootstrap's error there (VR "Caveat").

### 4.5 The band construction (RV M4, decided)

The X39 band is the studentized bootstrap sup-t band, fixed before the `band_bootstrap` pilot.

| construction | pilot joint coverage, band law | why it is or is not the X39 band |
| --- | --- | --- |
| studentized sup-t, $c^*$ the $\lceil (1-\alpha)(B+1) \rceil$-th order statistic of $\max_j \lvert\psi^*_{bj}-\hat\psi_j\rvert/SE^*_{bj}$ | 0.965 [0.941, 0.981] | **chosen**. It is the construction VR item 2 names. It is the only joint construction at B = 399 that corrects the skew: each estimand is pivoted by its own replicate SE, so a skewed estimand widens its own band |
| bootstrap-SD sup-t (non-studentized) | 0.945 | reads like the percentile interval; it keeps the skew shortfall |
| Wald-curve band with the exact Gaussian critical value | 0.930 | the IC SE carries the shortfall (section 3) |
| quantile-calibrated BCa band | 0.925 at B = 199 (`review/calband.log`) | needs per-estimand levels near 0.005, which B = 399 resolves badly; not in VR |

The risk is over-coverage. The band verdict is two-sided (plan lines 1181-1193). The noisy
$SE^*$ at a Kish count near 20 raises $c^*$ (3.09, SD 0.237), so the pilot reading 0.965 sits near
the window's top, and its 99 percent interval reaches 0.981. Rev 2 accepts that risk. **If the
`band_bootstrap` pilot stops, the consequence is a diagnosis, not a switch of construction.** A
switch after a reading would choose the band by its coverage.

### 4.6 Why not jackknife-t (RV M5)

| reason | evidence |
| --- | --- |
| the jackknife SE cannot serve the band: the jackknife-SE band reads 0.915, below the IC-SE band's 0.930 | `final.txt:138` |
| the symmetric $t_{49}$ interval keeps the skew's tail imbalance: lower and upper miss 0.038 and 0.010 on `high`, 0.045 and 0.012 on band `switch`. The verdict reads the two misses (section 5.2) | `final.txt:21, 45` |
| the group count G and the degrees of freedom are free choices, and VR names no source for a grouped jackknife in this setting. A free tuning choice read off a pilot would be a further post-reading rule | VR Part 1 |
| cost is not the reason: at B = 399, G = 50 costs about one eighth of the bootstrap | SD 2.6 |

### 4.7 Licensing matrix (RV M6, G-b, G-h; rev 2.1 after RM42b)

RM42b (#344) replaced the design-kind constants with support rows. Rev 2.1 follows it: the code
holds no licensing constant. Each bootstrap summary and the band carry a `Support` from
`support_for(classification, status, reference_df, kind=...)`, and a row licenses an interval only
when its `kinds` list that interval's kind. X39 adds two members to `_support.Kind`:

| interval | kind | rows that list it now |
| --- | --- | --- |
| percentile | `bootstrap` (RM42b) | `T01.binary`, `T31`, `G01`, `G11.nodes4` |
| BCa | `bootstrap_bca` (X39) | none |
| studentized sup-t band | `bootstrap_band` (X39), through `band_support(..., kind="bootstrap_band")` | none |

`bootstrap_design_kind`, `LICENSED_BOOTSTRAP_INTERVALS`, `PENDING_BOOTSTRAP_LICENSES` and
`bootstrap_licensed` are deleted. Rule and policy plans need no kind string: the support key's
`family` carries the regimen kinds (`regimen_kinds`), and no row has a rule or policy family with
a bootstrap kind. An unstudied interval never raises and never prints as a range: it prints
`BCa CI` or the band with the marker `[experimental]`, and its `Support.reason` names the missing
row or kind ("Row G01 licenses no BCa bootstrap interval for this estimate.").

| estimator | plan kind | fit | percentile | BCa | sup-t band |
| --- | --- | --- | --- | --- | --- |
| `LTMLE` | static | in sample, row `G01` | **supported** (`G01`) | experimental until S7 adds `bootstrap_bca` to the row | experimental until S7 adds `bootstrap_band` |
| `LTMLE` | rule, policy | in sample | experimental (no row) | experimental (no row) | experimental (no row) |
| `SDR` | static, rule, policy | in sample | experimental (no `SDR` row lists a bootstrap kind) | experimental | experimental; X39 has no `SDR` band row |
| `LTMLE` or `SDR` | any | cross-fitted | experimental, with the X20 limits of `G02` | experimental | experimental |
| `LTMLE` | static | clustered | experimental (no row lists `bootstrap`) | experimental | experimental |
| `LTMLE` | static | survival, in sample, row `G11.nodes4` | **supported** | experimental; no X39 row | experimental; no X39 row |
| any | any | fewer than 20 clusters, or a status that withholds the interval | diagnostic range (`below_floor`, status) | diagnostic range | not built |

S7 and S8 add the rows (or the kinds on existing rows) with the studies, plus cases in
`tests/studies/support_cases.py`. No row is added before its study is measured. The coordinator
asked that cross-fitted bootstraps "stay diagnostic"; the code follows RM42b's mechanism, which
labels them `experimental` with the X20 limits and keeps the `diagnostic` flag for the
collaborative fit and the cluster floor only.

**`SparseInfluenceWarning` stays outside `.support`.** A `Support` is a static property of the
configuration, decided from the key before any learner runs, so two fits of one configuration
carry one label. The Kish count is a noisy sample statistic (table 2.5): a label driven by it
would flip between seeds near the threshold, and a supported row would read experimental at
random. The warning and `diagnostics.influence()` report it per fit instead. S7 adds the
"warning fired" reporting column, so the study page can state the hit rate as a row limit if the
reading supports one.

## 5. Q4: what the X39 studies claim

### 5.1 Which property uses which interval

The rule that assigns the Wald gate: a row or cell gates the Wald interval only when its n is at
least $2 n_\kappa$ for every member. That is $C_\kappa = 0.25/\sqrt 2 \approx 0.177$ in place of
0.25. The rule is outcome-blind at the row level. It was chosen after the truth pilots were read,
so rev 4.3 discloses it (section 6, disclosure row). The truth pilots grouped by $n/n_\kappa$
(`_x39/banddiag/truthse.csv`, 120 gated rows, R = 400):

| $n / n_\kappa$ | rows | mean Wald coverage | mean SE ratio | lowest coverage |
| --- | ---: | ---: | ---: | ---: |
| [1, 1.1) | 23 | 0.9367 | 0.978 | 0.9075 |
| [1.1, 1.5) | 17 | 0.9415 | 0.982 | 0.9175 |
| [1.5, 2) | 6 | 0.9425 | 0.997 | 0.9250 |
| [2, 4) | 24 | 0.9479 | 1.010 | 0.9325 |
| 4 and above | 48 | 0.9494 | 1.001 | 0.9175 |

46 rows fall below $2 n_\kappa$: 8 in S1, 17 in S2, 21 in S3 (some rows sit in more than one
scenario). Every primary scenario except `binary_k5_msm` holds at least one, because each scenario
runs at its binding row's $n_\kappa$ (plan section 5.4). `binary_k5_msm` holds none and is never
bootstrapped.

Post-reading row (RV M6): the six cross-fitted rows below $2n_\kappa$ (`categorical_k5_crossfit` and
`sdr_categorical_k5_crossfit`: `respond`, `mixlast`, `mix vs mixlast`) lose every gated interval.
That narrowing was chosen after the truth pilots were read and is disclosed as such. The page
states that no interval is claimed for those rows, and the package warning for a cross-fitted fit
says that no validated interval exists in this regime.

| family or row | interval gated | interval reported | configuration |
| --- | --- | --- | --- |
| primary truth rows, single fold, every scenario | BCa, B = 399, every row | Wald on every row; gated also where $n \ge 2 n_\kappa$ | the same fit; the bootstrap adds the replicates |
| primary truth rows, cross-fitted scenarios (`categorical_k5_crossfit`, `sdr_categorical_k5_crossfit`) | Wald where $n \ge 2 n_\kappa$; no gated interval below it | Wald | the bootstrap of a cross-fitted fit is diagnostic (X20). The page states that no interval is claimed for those rows |
| `simultaneous_coverage` `k5__simultaneous_band` (S1 and S2) | studentized bootstrap sup-t band, B = 399 | the Wald-curve Rademacher band (today's band) as `k5__ic_band` | the S1 band also sits at $n/n_\kappa \approx 1.007$, so the rule applies to both |
| `k5__pointwise_joint_control` | unchanged (must fail) | | reads 0.635 in the pilot |
| `interval_calibration` positives and controls | Wald (IC SE), at $n \ge 2 n_\kappa$ (option C1, section 5.3) | | |
| `root_n_rate`, `type_i_error`, `power`, `crossfit_overfitting`, bias families, necessity families | unchanged | | none of these reads a bootstrap interval |
| `support_loss`, `learned_mechanism` | reporting as today | | |

### 5.2 How the calibration (SE-ratio) family reads a non-Wald interval

| reading | value |
| --- | --- |
| SE ratio of a bootstrap row | the bootstrap SD of the replicate estimates over the sampling SD. This follows the precedent study `full-refit-bootstrap-and-derived-contrasts` (B = 200, R = 4,000, n = 1,000), which records the bootstrap SD as `std_error` |
| coverage of a bootstrap row | the BCa interval's coverage. The verdict reads coverage, the lower and the upper miss separately (VR Part 1 item 5) |
| where it applies | the primary truth rows (coverage and bias verdicts) and the band. The `interval_calibration` family stays a Wald family, so its SE ratio stays the IC SE |
| tail misses (rev 2, G-g) | reporting columns, not gated. The verdict gates two-sided coverage only. This is fixed before the `truth_bootstrap` pilot |

### 5.3 The calibration family: two options

The F2 calibration pilot stopped S2 (`_x39/impl/merged-report.txt:124`, "k 17 F2 R none"). The K = 5
cells read SE ratio 0.958 (`policy_vs_ref__k5`, coverage 0.934) and 0.964 (`static_contrast__k5`,
coverage 0.933) (`merged-report.txt:86`, `:88`).

| option | what changes | cost | reading |
| --- | --- | --- | --- |
| **C1 (recommended)** | each calibration cell runs at $n \ge 2 n_\kappa$ on its law. A cell whose $2 n_\kappa$ exceeds $N_{\max}$ = 128,000 takes the section 5.1 fallback law scan at $C_\kappa = 0.177$. F2 re-pilots the moved cells | about +207 CPU-h at R = 6,000 (upper bound: every cell doubles), F2 re-pilot about +110 | the Wald family claims the IC SE in the regime where the truth pilots show it calibrated (table 5.1). It is a stricter regime, not a weaker test |
| C2 | the cells keep their n and read the bootstrap SD and BCa | about 1,550 $\varphi$ CPU-h for S2 alone at R = 6,000 (51.7 s per replicate cloud, resample cost 4.5 % of a package fit, B = 399) | infeasible |

**Rev 2 (RV M3).** C1 is written as a family-wide change of the plan section 5.1 n rule:
$C_\kappa$ 0.25 → 0.177 for every Wald-gated cell and row. It comes with three texts.

| text | content |
| --- | --- |
| amendment of plan section 5.3 | "It never raises n, changes a law or moves a margin to reach a floor" gains: "except the rev 4.3 family-wide n rule $n \ge 2n_\kappa$, fixed once, before the final run". |
| post-reading row | the factor 2, C1 and the fallback scan at 0.177 were chosen after the truth pilots (`truthse.csv`) and the F2 pilot (`merged-report.txt:86, 88, 124`) were read. These are the first plan steps that read a sampled estimate. |
| lock | the factor is not revisited after the `truth_bootstrap` pilot or the F2 re-pilot. A Wald-gated failure in the final run is a red cell, not a reason to move the factor. |

Rationale for 2 (RV R-e): under a studentization model the $\kappa$-driven coverage error is about
$\phi(z) z (1+z^2) v/4 \approx 0.14\,v$ with $v = (\kappa - 1)/n$: 0.0087 at $n_\kappa$ and 0.0043 at
$2n_\kappa$. BD measured the total loss at about three times the linear term, so $2n_\kappa$ is the
first power-of-two multiple whose predicted total fits inside the gate's 0.0135 tolerance. The
factor 3 is itself a reading and is disclosed. The choice between C1 and the other options stays
with Eric (Q-E3, Q-E6).

C1 has a residual risk. On the band law at 128,000 ($2.01 n_\kappa$ for `high`), the `switch` mean
still reads SE ratio 0.946 (BD section 2). The $n_\kappa$ rule measures the tail, not the follower
count. If the F2 re-pilot stops a moved cell, the cell goes to diagnosis under the red-cell rule.

### 5.4 Module changes

| module | change |
| --- | --- |
| `tests/long_horizon_design.py` | `WALD_REGIME_FACTOR = 2` and the per-row interval assignment (`interval_of(row) -> {"wald", "bca"}`), printed by the design test. `B_GATE = 399`. `BAND_INTERVAL = "supt_studentized"`. The calibration cell n becomes $\max(n, 2 n_\kappa)$ rounded up to `STEP`, with the fallback law scan at $C_\kappa = 0.177$. The truth-row sizing reads the BCa pilot for BCa-gated rows |
| `tests/studies/long_horizon_common.py` | `fit()` passes `n_bootstrap` and `bootstrap_interval` through (`:455`) |
| `tests/studies/long_horizon_primary.py` | each single-fold scenario fits with `n_bootstrap=B_GATE`; `results.csv` gets `interval` ("wald" or "bca") per row, and both rows are written |
| `tests/studies/long_horizon_properties.py` | `_band` (about `:324`) reads the bootstrap band and adds `k5__ic_band` as a reporting row. `Fitted` gains the bootstrap interval columns beside the Wald ones |
| `tests/long_horizon_pilots.py` | new streams `truth_bootstrap` (400 replicates per single-fold scenario, B = 399; the S3 scenarios run first so that an `SDR` stop surfaces early, and a stop leads to diagnosis, never to a switch of interval) and `band_bootstrap` (3,200 per band, B = 399). Every bootstrap stream records per replicate `n_failed` and the separation count (rev 2, G-d); seeds `stream_seed("<stream>\|<cell>", r)` as today (`long_horizon_design.py:1666`). The F2 stream re-runs the moved calibration cells |
| `tests/test_long_horizon_design.py` | asserts the interval assignment, the Wald rule, and that no BCa row sits in a cross-fitted scenario |

### 5.5 Cost (cloud CPU-h)

Engine resample time per scenario on this machine (`_x39/sefix/timing_S1.log`, `timing_S2.log`),
times 2.9 for the cloud model, times $\varphi$ for the package fast path over the engine. `SDR`
scenarios use 1.3 times the `LTMLE` rate (`cf.py`: five-fold `SDR` 1.48 s against `LTMLE` 1.11 s).
S3 is estimated from its S2 companions; the engine did not run `SDR`.

| scenario group | engine resample, summed over scenarios | per bootstrap replicate at B = 399, cloud |
| --- | ---: | ---: |
| S1 single fold (`binary_k3` to `_k5`) | 0.035 s | 40 s |
| S2 single fold (9 scenarios) | 0.277 s (largest `categorical_k5` 0.118 s, `categorical_k5_mix` 0.059 s) | 320 s |
| S3 single fold (estimate) | about 0.65 s | about 750 s |
| S2 band law (6 plans) | 0.157 s | 182 s |
| S1 band law (6 plans) | 0.029 s | 34 s |

| phase | CPU-h at $\varphi = 1$ | at $\varphi = 3$ |
| --- | ---: | ---: |
| `truth_bootstrap` pilot, 400 per scenario | 124 | 371 |
| `band_bootstrap` pilot, 3,200 per band | 191 | 574 |
| primary phase bootstrap, R = 1,200 | 371 | 1,113 |
| band property bootstrap at R = 4,000 | 239 | 718 |
| calibration move C1, upper bound | 207 | 207 |
| F2 re-pilot of moved cells, upper bound | 110 | 110 |
| **added** | **about 1,240** | **about 3,090** |
| plan rev 4.2 total | about 554 | about 554 |
| **rev 4.3 total** | **about 1,800** | **about 3,650** |

| lever | effect | allowed under the project rule |
| --- | --- | --- |
| B = 199 in place of 399 | halves every bootstrap line (about −460 $\varphi$) | yes, if the gated claim names B = 199. The pilot's band arm used 199. Users with a larger B reduce the Monte Carlo error. Q-E1 |
| bootstrap only the plans that a BCa-gated row reads | small: every single-fold scenario has a BCa-gated row on most of its plans | yes |
| a fixed-nuisance (targeting-only) bootstrap | omits cause (i) (VR Part 2 "targeting-only bootstraps") | no: a different procedure |
| warp-speed or pooled-draw coverage estimation | measures a different interval from the shipped one | no: it would game the gate |
| drop rows or lower R | | no |

The fast-path factor $\varphi$ is an acceptance gate of step S4 (section 7). It is measured in the
step-6 cloud smoke and replaces this table's rates, as the plan already does for fits.

**Rev 2 re-cost (RV M7, S-b, S-c).** The table above is low. At the F2-measured R (S1 10,000,
S2 at the 16,000 ceiling, S3 15,200) the C1 doubling adds about 526 CPU-h, not 207, and the
rev 4.2 base calibration line rises by about 318.

| line, cloud CPU-h | at $\varphi = 1$ | at $\varphi = 3$ |
| --- | ---: | ---: |
| `truth_bootstrap` pilot | 124 | 371 |
| `band_bootstrap` pilot | 191 | 574 |
| primary phase bootstrap, R = 1,200 (up to 928 at R = 3,000) | 371 | 1,113 |
| band property bootstrap, R = 4,000 (up to 478 at R = 8,000) | 239 | 718 |
| calibration move C1 at the measured R | 526 | 526 |
| F2 re-pilot of moved cells | 110 | 110 |
| **added** | **about 1,560** (up to about 2,360) | **about 3,410** |
| rev 4.2 base at the measured R | about 872 | about 872 |
| **rev 4.3 total** | **about 2,430** | **about 4,280** |

The $\varphi$ gate is $\varphi \le 2$ against the scratch engine. If it fails, the only response is to
stop and re-plan. B, R and the scope are not cut to fit a budget. Section 10 records the measured
$\varphi$.

## 6. Plan rev 4.3: section drafts

**Review remediation (rev 4.3).** New first table, with one row per change:

| item | change | section |
| --- | --- | --- |
| SE fix (Eric, 2026-10-15, "Fix SE in X39") | refit bootstrap BCa and sup-t band ship in X39, opt-in, for in-sample `LTMLE` and `SDR` | 1.1, 2.5, 3.3, 4.2 |
| post-reading disclosure | the Wald regime factor 2, the BCa assignment, the band interval and the calibration move were chosen after the truth, F2 and band pilots were read (BD; `merged-report.txt`). They tighten the Wald regime and add a gated interval. They lower no floor, margin or R | 5.1 to 5.6 |

**1.1 What ships.** Add a row: "`LTMLE` and `SDR`, in sample: `n_bootstrap` with
`bootstrap_interval="bca"` and the bootstrap sup-t band. Exact frequency-weighted fast path.
`diagnostics.influence()` and `SparseInfluenceWarning`." **1.2 Refusals.** Add: "a cross-fitted
bootstrap interval prints as a diagnostic (X20); `bootstrap_interval` without `n_bootstrap` is a
`ValueError`."

**2.5 Interval conditions.** Add a column "valid bootstrap interval":

| estimator, configuration | valid bootstrap interval |
| --- | --- |
| `LTMLE` or `SDR`, in sample, known or parametric mechanism, finite-dimensional outcome learners | first-order: the smooth M-estimator bootstrap (Tang and Westling 2024, Theorem 3.4; Shook-Sa §2.3.3). Conditions (rev 2, T-b): iid rows, no weights or clusters, binomial outcome, positivity with no binding bound, full-rank node designs at the limit, in sample. BCa's second-order accuracy is not claimed: Cramér's condition fails on a finite-support law. Wald is first-order valid under the same conditions, so the ranking of BCa above Wald rests on the registered rows |
| cross-fitted | none (X20, F2) |
| data-adaptive learners | none (F2) |

**3.3 New modules.** Add `inference/bootstrap.py` intervals (`bca`, `supt`), the fast path in
`longitudinal/`, `diagnostics.influence()`, the warning class.

**4.2 Witness and mutation table.** Add rows T1 to T6 of section 7.

**5.2 Families.** Replace the `simultaneous_coverage` row's configuration by "the studentized
bootstrap sup-t band (B = 399); `k5__ic_band` reports the IC-curve Rademacher band". Add to every
calibration row: "at $n \ge 2 n_\kappa$ (rev 4.3)".

**5.3 Sizing.** Band: the `band_bootstrap` pilot (3,200 per band) sets R on the same ladder and
the same two-sided rule. At the pilot's 0.965 the first rung to reach 0.99 is 4,000 ([0.940, 0.968]).
Truth rows: the `truth_bootstrap` pilot predicts the BCa rows; the Wald rows at
$n \ge 2 n_\kappa$ keep the rev 4.2 prediction. The product rule is unchanged.

**5.4 Primary scenarios.** Add: "Each single-fold scenario fits with `n_bootstrap=399`,
`bootstrap_interval="bca"`. `results.csv` writes a Wald row and a BCa row per estimand. The design
test prints each row's gated interval."

**5.6 Budgets.** Replace the total with the section 5.5 table, and add the $\varphi$ gate.

**6. Docs.** Each evidence page carries a table "interval, regime, coverage": Wald gated at
$n \ge 2 n_\kappa$, BCa gated on every single-fold row, with the lower and upper miss columns. The
pages label the bootstrap evidence as the only evidence for this regime (VR "Caveat").

**7. Order of work.** Insert steps S1 to S8 (section 7) before plan step 3 (pilots).

**8. Open questions.** Add Q-E1 to Q-E5 (section 8).

## 7. Implementation steps, in order, with tests

| step | change | tests (witness and mutation) |
| --- | --- | --- |
| S1 | `RefitFn` returns estimate and SE per name; `BootstrapResult` stores both draws | unit: a refit that returns no SE is a `TypeError` naming the contract |
| S2 | BCa as order statistics in `bootstrap.py` (the percentile interval keeps `np.quantile`, rev 2 M2); `BootstrapSummary` gains `interval`, `z0`, `acceleration` | **T2** nonzero witness: a skewed fixture (an exponential mean, n = 40, fixed draws). $\hat a$ and $z_0$ are nonzero, and the endpoints equal a hand-computed reference to $10^{-12}$. **Mutation controls:** forcing $\hat a = 0$ and $z_0 = 0$ moves the endpoints by more than $10^{-3}$; so does each of the sign of $\hat a$, the sign of $z_0$, and a floor and ceiling swap (rev 2, G-d) |
| S3 | studentized sup-t band from bootstrap draws | **T3** witness: on fixed draws the critical value equals the $\lceil 0.95(B+1)\rceil$-th order statistic by hand. **Mutation:** replacing $SE^*_b$ by the full-sample SE changes the value, and the test fails |
| S4 | the fast path for in-sample `LTMLE` and `SDR` with frequency-exact learners; fallback to materialized resamples | **T1** witness: on K = 3 fixtures, binary (m = 2) and categorical (m = 3), with declared censoring and a resample that holds duplicates, the fast-path estimate and SE equal the materialized refit to $10^{-10}$, for static, per-node, rule and policy plans, `LTMLE` and `SDR`. Rev 2 adds the RV 1.1 cases: a constant-node resample, a failing resample with equal `n_failed`, a separated resample, and the same index draw. **Mutations:** a targeting-only replicate, presence read from the full-sample followers, and counts capped at one each break the equality. Gate: $\varphi \le 2$ against `_x39/sefix/eng.py` on the S2 band law (section 10) |
| S5 | support (rev 2.1): BCa and the bootstrap band get their own `Kind`; a row lists them only after the X39 rows are green | unit: on the `G01` fit the percentile interval is supported and BCa and the band are experimental; a mutation that adds each kind to `G01` makes it supported; rule, policy, `SDR` and cross-fitted BCa fits are experimental |
| S6 | `diagnostics.influence()` and `SparseInfluenceWarning` | **T4** witness: a fixture curve with a known Kish, $\gamma$ and $\kappa$; the row reproduces them to $10^{-12}$ and the Edgeworth value to the formula of VR Part 1 cause (ii). **Mutation:** a fixture with Kish above 64 raises no warning, one below raises it. Rev 2: the test asserts $0.125^2 = 1/64$ and the Kish relation, and that the cross-fitted and unmeasured texts do not advise the bootstrap |
| S7 | study modules (section 5.4) and the design test | **T5**: the design test fails if a BCa row sits in a cross-fitted scenario, or if a Wald-gated row has $n < 2 n_\kappa$ |
| S8 | pilots (`truth_bootstrap`, `band_bootstrap`, moved F2 cells), then plan step 3 onward | **T6** study control: `k5__pointwise_joint_control` must fail (pilot 0.635). The `k5__ic_band` reporting row publishes the measured Wald-curve shortfall beside the gated band |

T1 is the guard on the correction itself. A bootstrap that does not refit the node regressions
omits cause (i) (VR Part 1, causes table), and T1 fails on it.

Run order for checks: `pytest -q -n auto --dist loadgroup` (fast suite), `nox -s docs`,
`python -m tests.prose` for the evidence pages (CLAUDE.md).

## 8. Questions only Eric can answer

Rev 2 status. Decided by Eric (2026-10-15): Q-E1 (a) B = 399 with the $\varphi \le 2$ gate, stop
and re-plan if it fails; Q-E2 (a); Q-E4 (a) warn only, 0.125 disclosed as post-reading; Q-E7 (a)
studentized sup-t, a stop leads to diagnosis; Q-E8 (a) default `"percentile"`, BCa opt-in. Open:
Q-E3 and Q-E6 (section 5.3, RV M3) and Q-E5 (RV G-e recommends (a) with S3 first). The rev 1
table follows; the RV section 8 table adds Q-E6 to Q-E8.

| id | question | options | recommendation |
| --- | --- | --- | --- |
| Q-E1 | budget: accept about +1,240 CPU-h at $\varphi = 1$ (about +3,090 at $\varphi = 3$), B = 399? | (a) yes; (b) B = 199, claim names B = 199 (about −460 $\varphi$); (c) narrow the X39 scope | (a), with $\varphi \le 2$ as a gate |
| Q-E2 | exact Gaussian critical value as the package default, in a separate row? | (a) no; (b) a new row that moves the 20 studies of table 3.2 | (a). The pilot shows +0.002 joint coverage |
| Q-E3 | calibration family: option C1 (move to $n \ge 2 n_\kappa$) or C2? | C1 or C2 | C1 |
| Q-E4 | `SparseInfluenceWarning` threshold $\sqrt{(\hat\kappa-1)/n} > 0.125$, warn only | as proposed; another threshold; refuse | as proposed |
| Q-E5 | the S3 (`SDR`) BCa claim has no scratch evidence. Accept that the `truth_bootstrap` pilot is its first evidence, with a stop on failure? | yes; or run an `SDR` scratch pilot first (about 3 CPU-h after S4) | yes, with the stop |

## 9. Scratch files

| file | content |
| --- | --- |
| `_x39/sefix/eng.py`, `check.py` | the weighted engine and its check against `cleverly` |
| `_x39/sefix/pilot.py`, `cf.py`, `run.sh`, `analyze.py` | the pilot, the cross-fit arm, the runner and the analysis |
| `_x39/sefix/draws/band_{a,b,c}.jsonl`, `switch.jsonl`, `cf.jsonl` | per-replicate rows (600 per arm) |
| `_x39/sefix/final.txt` | the full analysis output |
| `_x39/sefix/timing.py`, `timing_S1.log`, `timing_S2.log` | resample cost per primary scenario |

## 10. Implementation record (rev 2)

Steps S1 to S6 are implemented on `cleverly-tmle` branch `claude/project-thread-qy2g99`. Steps S7
(study modules) and S8 (pilots) are the next step.

| step | where | tests |
| --- | --- | --- |
| S1 refit contract | `inference/bootstrap.py` (`RefitFn`, `REFIT_CONTRACT`, `BootstrapResult.std_errors`); point `TMLE` and sequential refits return `(psi, plugin_std_error)` | `tests/unit/test_bootstrap_intervals.py::TestRefitContract` |
| S2 BCa | `bca_acceleration`, `bca_interval`, `BootstrapResult.summary(interval=...)`, `attach_bootstrap(interval=...)`, derived contrasts | `TestBCa` (T2 and its mutations) |
| S3 band | `studentized_critical_value`, `bootstrap_band`, `LongitudinalResult.bootstrap_band` | `TestStudentizedBand` (T3), `TestTheBootstrapBand` |
| S4 fast path | `longitudinal/frequency.py` (`FrequencyReplicate`, `distinct_rows`, `merge_equal_rows`, `frequency_exact`), `run_index_bootstrap` | `tests/unit/test_bootstrap_fast_path.py` (T1, 19 tests) |
| S5 support (rev 2.1) | `_support.Kind` gains `bootstrap_bca` and `bootstrap_band`; `attach_bootstrap(classification=, interval=)`; `band_support(kind=)`; `BootstrapBand.support` | `TestSupport` (with mutation controls that add each kind to `G01`), `TestTheBootstrapBand` |
| S6 diagnostics, warning | `inference/sparse.py`, `SparseInfluenceWarning`, `diagnostics.influence()` capability for both families | `tests/unit/test_sparse_influence.py` (T4) |

**Measured $\varphi$** (this machine, `OMP_NUM_THREADS=1`, CPU time, B = 50 replicates, S2 band
law, n = 64,000, 26,069 distinct rows, 6 plans and 11 estimands):

| path | CPU per replicate |
| --- | ---: |
| scratch engine `_x39/sefix/eng.py` (warm-started) | 0.135 s |
| package fast path, `LTMLE` | 0.230 s |
| package fast path, `SDR` | 0.176 s |
| $\varphi$ (`LTMLE` over the engine) | **1.70** |

A rerun after the RM42b merge (branch head `956f962d`, a restarted container) read 0.141 s for the engine, 0.234 s for `LTMLE` and 0.189 s for `SDR`: $\varphi = 1.66$. The gate $\varphi \le 2$ passes on both runs. At $\varphi = 1.7$ the section 5.5 rev 2 estimate is about
1,560 + 0.7 × 925 ≈ 2,210 added cloud CPU-h. The engine draws its counts from a multinomial and
the package from the `run_bootstrap` index; both are resamples of the same law, so the timing
comparison is like for like. Exactness against the materialized refit on the band law: estimates
within $3.3 \times 10^{-16}$ and SEs within a relative $2.2 \times 10^{-16}$ (`LTMLE` and `SDR`). At
n = 4,000 the study `QuasiBinomialGLM` separates on some resamples, and the two paths then agree
to $5 \times 10^{-7}$ only (section 4.2, "solver path and separation").

No committed study moves: the percentile default keeps `np.quantile`, the multiplier band is
unchanged, and no support row changes. `frequency_exact = True` was added to the
study `QuasiBinomialGLM` (`tests/studies/fractional_glm.py`), which is result-neutral.
