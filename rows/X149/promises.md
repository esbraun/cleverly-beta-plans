# X149 promises (C1)

The promises the inference plumbing makes, one line each, with the check that tests it. Sources:
`docs/technical-reference/inference.md` (TR), `docs/technical-reference/replicate-weights.md`
(RW), `docs/user-guide/inference.md` (UG), `docs/user-guide/data-design.md` (DD), and the
docstrings of `src/cleverly/inference/` at cleverly-tmle `7fec4e78`. Probe files are in
[probes/](probes/); "pNN name" is the check line a probe prints.

## Variance

| # | promise | source | check |
| --- | --- | --- | --- |
| 1 | iid variance is $\frac{1}{n(n-1)}\sum(D_i-\bar D)^2$; the curve is centred, not assumed centred | TR Influence-curve variance | p01 influence_variance iid; p02 "variance = var(IC)/n" |
| 2 | clustered variance is $\frac{m}{n^2}\frac{1}{m-1}\sum(S_c-\bar S)^2$; any labels; singletons collapse to iid | TR Clusters; `cluster.py` docstring | p01 cluster, relabel, singletons; p02 cluster blocks |
| 3 | covariance matrix: the same rule per pair, iid and clustered | TR Covariance rules | p01 influence_covariance; p02 covariance() |
| 4 | CV variance is $V^{-2}\sum_v n_v^{-2}\sum_{i\in v}IC^2$ | `cross_validated_variance` docstring | p01 cross_validated_variance |
| 5 | replicate linearized variance: scale, rscale, centring at $t_0$ under mse; BRR, JK1, Fay constants | TR Replicate weights | p05 linearized variance (BRR, JK1, Fay) |
| 6 | replicate intervals use t on the structural design df, capped by `degf` | TR Replicate weights | p05 t interval on df |
| 7 | replicate refit: the same quadratic form of refitted estimates on weights $m_r w$ | TR Replicate weights | p05 BRR refit by hand |
| 8 | cluster jackknife: $\frac{J-1}{J}\sum_g(\hat\theta^{-g}-\bar\theta)^2$, $t_{J-2}$ reference | TR Cluster jackknife | p06 (in-sample LTMLE, 12 clusters) |
| 9 | jackknife: no band | TR Cluster jackknife | p06 band None |
| 10 | median over repeats: median point, variance $\mathrm{median}_r\{\sigma_r^2+(t_r-\tilde t)^2\}$ | TR Covariance rules; `median_estimates` | p09 repeats |
| 11 | policy-weighted, switched and boundary-node variances: the max (or sum) rule of their records; the interval contains the default on every scale | `policy.py`, `switched.py`, `node_variance.py` docstrings | read (coverage.md); the inner variances belong to X163 and the survival rows |

## Intervals and tests

| # | promise | source | check |
| --- | --- | --- | --- |
| 12 | unclustered binary mean: range-logit interval, normal reference | TR Small-sample scale | p02 range-logit ci |
| 13 | bounded difference with components: correlated MOVER with $r$ from the three variances | TR Small-sample scale | p01 mover_ci; p02 ate MOVER ci |
| 14 | MOVER with symmetric arms equals the difference's Wald interval for every $r$ | TR Small-sample scale | p01 mover_ci symmetric |
| 15 | continuous outcome: skew-widened t at $\max(\nu,5)$, $K=2z^2+1$, $a$ from DiCiccio-Efron (6.6) | TR Small-sample scale | p01 skew_widened_ci, curve_acceleration; p02 cont blocks |
| 16 | Satterthwaite df $2(\sum u^2)^2/\sum(u^2-\overline{u^2})^2$; Kish $(\sum d^2)^2/\sum d^4$ | `satterthwaite_df`, `kish_count` docstrings | p01 kish_count; p02 effective_df |
| 17 | the asymmetric intervals' p-value inverts the interval | TR Small-sample scale | p02 "ate p-value at its lower limit" |
| 18 | clustered $3\le J<40$: $t_{J-2}$ reference, identity interval | TR Few clusters | p02 cluster blocks |
| 19 | ratio interval on the log scale; OR on the log-odds scale | TR Transformed parameters | p02 ratio, odds ratio |
| 20 | `contrast(transform=Transform.log())` and `contrast(scale="ratio")` agree bit for bit | TR Transformed parameters | checked in coverage.md (bit for bit with each other; both match `ratio()` to 1e-11) |
| 21 | `wald_test(null=c)` on the inference scale; ratio null must be positive | TR Transformed parameters | p02 ratio wald_test; p07 ratio null refusals |
| 22 | non-linear contrast: identity interval from the delta-method curve | TR Transformed parameters | p02 nonlinear contrast |
| 23 | Wald, t quantiles, p-values, statistic | `delta.py` docstrings | p01 |
| 24 | `alpha` changes every interval and the band level | UG Change the level | p07 alpha=0.1 lines |

## Bands

| # | promise | source | check |
| --- | --- | --- | --- |
| 25 | multiplier critical value: between 1.96 and Bonferroni; 1.96 for one estimate | `multiplier.py` docstring | p03 Sidak and collinear checks |
| 26 | defaults Mammen, logit, 10,000 draws on every engine | TR Simultaneous bands | p03, p07 (n_multiplier=10 reads experimental) |
| 27 | logit band $f^{-1}(f(\hat\psi)\pm\hat c\,se\,f'(\hat\psi))$ | TR The band scale | p03 logit band |
| 28 | t reference $c_j=F^{-1}_{t,\nu_j}(\Phi(\hat c))$, $\nu_j=\max(K_j,5)$ | TR The t reference | p03 t band |
| 29 | a fixed `random_state` repeats the band; no global RNG change | TR Simultaneous bands | p03 |
| 30 | clustered fits draw one multiplier per cluster | `multiplier_critical_value` docstring; TR Clusters | p03 clustered block: **X149-F1** |
| 31 | refusals: t-reference estimates, second moment, constant arm, out of range under logit, jackknife, known regime, policy-weighted | TR Covariance rules, band sections | read (coverage.md); p07 |
| 32 | band cost: one matrix product per block, affordable at 10,000 draws | `multiplier.py` docstring | p03 timing (n = 100k: 2.2 s at 2 estimates, 4.0 s at 50) |

## Bootstrap

| # | promise | source | check |
| --- | --- | --- | --- |
| 33 | SE = SD of finite draws; percentile = `np.quantile` at $\alpha/2$, $1-\alpha/2$ | TR Bootstrap | p04; p09 BootstrapResult |
| 34 | each replicate refits everything on a resample drawn from `SeedSequence(seed).spawn(B)` | `bootstrap.py` | p04 draw reproduced by hand |
| 35 | repeats bit for bit; `n_jobs` does not change the draws | TR Bootstrap | p04 |
| 36 | cluster resampling draws whole clusters with distinct occurrence codes | TR Bootstrap | p04 (read `_bootstrap_draw`) |
| 37 | BCa: $z_0$ with ties as half, $\hat a$ from the curve, floor/ceil order statistics | TR Bootstrap | p01 bca_interval, bca_acceleration |
| 38 | point fits refuse BCa; `n_bootstrap` 1 or negative refused | TR Bootstrap; UG | p04 |
| 39 | failed replicates dropped and counted, warning | TR Bootstrap | read `_run_draws` |
| 40 | bootstrap label: `supported` only for listed rows (T01.binary in sample, etc.) | UG Change the level | p04 and the study-API check in coverage.md |

## Diagnostics, persistence and the API

| # | promise | source | check |
| --- | --- | --- | --- |
| 41 | `diagnostics.influence()` columns: kish, skewness, kurtosis, variance_rel_sd, edgeworth_loss | UG; `sparse.py` docstring | p08 |
| 42 | `SparseInfluenceWarning` fires when variance_rel_sd > 0.125 and names each flagged row | UG | p08 |
| 43 | save and load keep intervals, bands, bootstrap draws and BCa limits | CLAUDE.md compatibility | p09 save/load |
| 44 | helper errors are documented types with readable text | plan C4 | p07: **X149-F2**, **X149-F4** |
| 45 | replicate-weight support rows as the docs describe | DD, RW Validation | p05 label: **X149-F3** |

## Added after the findings review

| # | promise | source | check |
| --- | --- | --- | --- |
| 46 | few clusters: `few_cluster_plugin` below the floor, `no_cluster_variance_plugin` below 3, df $J-2$, no band | TR Inference status, Few clusters | p11 (review spot check) |
| 47 | `constant_arm_cell_plugin` withholds the interval of every estimate that reads the arm, and the band | TR Small-sample scale | p11 |
| 48 | `out_of_range_plugin` on a bounded estimate on or outside its range | TR Small-sample scale | p07 `make_estimate bounds, psi outside` |
| 49 | `interval_reference` returns the estimate's own limits at its level | TR Small-sample scale | p10 (all 7 estimates of a binary fit) |
| 50 | clusters count by positive weight mass for the df | TR Few clusters | p12; the variance's own rule: X149-F4 |
| 51 | replicate centring: warns when $|t_0| > 1.01\tau$, silent on a converged fit | TR Replicate weights | p12 (silent side only) |
