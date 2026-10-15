# X39 band pilot stop: diagnosis

Status: diagnosis of the plan section 5.3 stop. Code at cleverly-tmle `1aa9c4a5` (worktree
`/home/claude/x39-head-wt`). Nothing is committed. Scripts, raw rows and logs are in
`_x39/banddiag/`. About 7.3 CPU-h on this box.

## Summary

| question | answer |
| --- | --- |
| which S2 estimands under-cover | the heavy-tailed K = 5 three-level means and their contrasts: `ey_regimen[high]` (pointwise 0.921, upper tail beyond the band critical value 0.020 against a nominal 0.0033), `ey_regimen[switch]` (0.921, 0.0125), `ey_regimen[respond]` (0.938, 0.0088), `ate_regimen[high vs low]`, `ate_regimen[respond vs low]` |
| cause | the standard error, not the band. With each estimate studentized by its true SD, the S2 band covers 0.945. With the reported IC standard error it covers 0.921 at the oracle critical value. The package's own critical value takes off 0.005 more (0.916) |
| a `cleverly` bug | no. The band construction, the estimated correlation and the IC standard error behave as specified (evidence below) |
| does the plan's n rule move the band | no. 64,000 is already 63,602 rounded up to 4,000, the only declared margin. $D_\infty$ is lighter (exact $\kappa$ 3,091 against 3,976 for $D^*$) |
| feasible n | none. At $N_{\max}$ = 128,000 the band covers 0.931 [0.910, 0.948] (R 1,200), and no ladder rung then reaches 0.99 (16,000 gives 0.986). Six means alone, the plan's declared set, read 0.918 at 64,000 and 0.931 at 128,000. A K = 4 three-level band on its rule law reads 0.898 |
| proposed fix | a named refusal of the S2 band (`simultaneous_coverage`, `k5__simultaneous_band` and `k5__pointwise_joint_control`), with the reason below. S1 keeps its band at 76,000 and R 4,000 |
| S1 | the same tail-boundary placement, but no extra loss. `ey_regimen[always]` at 75,504 against 76,000 reads pointwise 0.950 and SE ratio 1.02. The band reads 0.9425 in the pilot. It is marginal only in R: one binomial error lower (0.938), R would be 6,000 |
| other families | the same exposure in the K = 5 three-level truth rows on the fallback laws (truth pilot: S2 `categorical_k5_high` `high` 0.9075, S3 0.9275; `categorical_k5_switch` S3 `switch_vs_low` 0.9075; `categorical_k5_static` S2 `switch` 0.915). The S2 and S3 truth readings will stop too. Diagnose them before the declaration |

## 1. What was run

Every sample fit uses the band pilot's own path, `long_horizon_properties._call(arm, drawn, plans,
simultaneous=True, reference=None)`, with the pilot's seeds read from the stored parts. On the 64,000
and 76,000 samples, the recomputed max-t statistic equals the stored pilot statistic to 4.4e-16 on
every replicate. So these rows are the pilot's rows, with the per-estimand detail added.

| run | n | R | seeds | script | output |
| --- | ---: | ---: | --- | --- | --- |
| S2 band, per estimand | 64,000 | 1,600 | pilot stream, replicates 0 to 1,599 | `fitdiag.py` | `analysis_S2_64000.txt` |
| S2 band, per estimand | 128,000 | 1,200 | `stream_seed("banddiag\|S2\|n128000", r)` | `fitdiag.py` | `analysis_S2_128000.txt` |
| S1 band, per estimand | 76,000 | 800 | pilot stream, replicates 0 to 799 | `fitdiag.py` | `analysis_S1_76000.txt` |
| `ey_regimen[high]` alone: declared GLM against a zero-parameter oracle regression, paired | 64,000 | 301 | pilot stream | `fitoracle.py` | `analysis_oracleQ.txt` |
| three-level band at K = 4 on (0.75, 0.1, 3.5) | 108,000 | 400 | `stream_seed("banddiag\|S2:band_k4\|n108000", r)` | `fitk4.py` | `analysis_k4.txt` |
| oracle: $\sigma$, skew, $\kappa$, $n_\kappa$, correlation, oracle critical value (2,000,000 Gaussian draws), ideal linear estimator (20,000 multinomial draws over the exact support, studentized by its own sample SD) | 64,000; 76,000; 128,000 | 20,000 | fixed | `oracle.py` | `log_oracle.py_*.log` |
| exact GLM limit: $\sigma_\infty$, $\sigma_{\text{curve}}$, $\kappa$ | | | | `exact.py` | `exact_S2.log` |
| two-sided Edgeworth term (Hall 1992, eq. 2.55) at 1.96 and at the band critical value | | | | `edgeworth.py`, `lawscan.py` | `edgeworth_S*.log`, `lawscan_m3.log` |
| node-K followers per plan; grid scans of tail and follower requirements | | | | `followscan.py`, `followrows.py` | `followscan_m*.log`, `followrows.log` |
| truth-pilot reading of the gated rows | | 400 | stored truth parts | `truthread.py`, `truthse.py` | `truthread.log`, `truthse.csv` |

## 2. Decomposition of the S2 joint coverage

The oracle critical value of the 11-estimand band is 2.7178 (S2) and 2.7162 (S1).

| reading | S2, 64,000 (R 1,600) | S2, 128,000 (R 1,200) | S1, 76,000 (R 800) |
| --- | --- | --- | --- |
| package band (reported SE, package critical value) | **0.9156** [0.8961, 0.9326] | **0.9308** [0.9098, 0.9484] | 0.9513 [0.9282, 0.9688] |
| reported SE, oracle critical value | 0.9206 [0.9016, 0.9371] | 0.9333 [0.9126, 0.9505] | 0.9513 |
| oracle SE ($\sigma/\sqrt n$), oracle critical value | 0.9450 [0.9286, 0.9586] | 0.9417 [0.9220, 0.9577] | 0.9525 |
| ideal linear estimator, studentized (20,000 draws) | 0.9417 | 0.9427 | 0.9408 |
| ideal linear estimator, oracle SE | 0.9494 | 0.9467 | 0.9465 |
| package critical value minus oracle: mean (rmse) | -0.0154 (0.0377) | -0.0075 (0.0360) | -0.0112 (0.0359) |
| Gaussian critical value at the estimated correlation minus oracle | +0.0007 | +0.0007 | -0.0007 |
| largest error of the mean estimated correlation | 0.010 | 0.0035 | 0.0078 |
| six-mean band, Gaussian critical value (`means6.py`) | 0.9181 | 0.9308 | 0.9437 |

Brackets are 99 percent exact intervals. The pilot read 0.9200 for S2 over 3,200 replicates and 0.9425
for S1. The 64,000 subset here agrees with the S2 pilot.

How the 0.034 loss at 64,000 splits:

| component | joint coverage cost | evidence |
| --- | ---: | --- |
| estimated correlation in the sup-t critical value | about 0 | the Gaussian critical value at the estimated correlation is within 0.0007 of the oracle value |
| the multiplier draws (`rademacher`, 1,000 draws, `random_state=0`) | 0.005 | the package critical value is 0.015 low on average, with SD 0.034. Rademacher weights have kurtosis 1, so the bootstrap max over heavy-tailed curves has lighter tails than the Gaussian |
| the standard error: the linear term (studentization under skew) | 0.008 | the ideal linear estimator loses 0.0494 - 0.0417 = 0.008. The EIF of `high` has skew -47.6, so the studentized mean has a heavy upper tail. This is the Hall $n^{-1}$ term, which is about 2.4 times larger at 2.72 than at 1.96 relative to its nominal tail |
| the standard error: estimation of the node regressions | 0.016 | the fit loses 0.024 between oracle SE and reported SE, three times the linear loss. Paired on the same 301 samples, the declared GLM against a zero-parameter oracle regression for `high`: the GLM's SE is 0.36 percent lower (SE 0.19 percent), but its estimate's SD is 3.6 percent higher (correlation 0.967). The IC standard error does not carry this variance |

Per estimand at 64,000 (oracle-SE columns use the EIF $\sigma$; the GLM limit $\sigma_\infty$ is 0.4 to
1.1 percent larger, `exact_S2.log`):

| estimand | $n_\kappa$ | EIF skew | pointwise coverage | SE ratio | SE / $\sigma$ | SD / $\sigma$ | upper tail beyond c | lower tail beyond c |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `ey_regimen[high]` | 63,602 | -47.6 | 0.9206 | 0.941 | 0.977 | 1.038 | 0.0200 | 0.0025 |
| `ey_regimen[switch]` | 40,227 | -36.4 | 0.9213 | 0.948 | 0.980 | 1.034 | 0.0125 | 0.0019 |
| `ey_regimen[respond]` | 12,133 | -13.8 | 0.9375 | 0.974 | 0.993 | 1.020 | 0.0088 | 0.0037 |
| `ate_regimen[high vs low]` | 20,134 | -18.1 | 0.9425 | 0.974 | 0.987 | 1.013 | 0.0063 | 0.0044 |
| `ate_regimen[respond vs low]` | 5,320 | -3.9 | 0.9406 | 0.962 | 0.993 | 1.033 | 0.0050 | 0.0037 |
| `ey_regimen[mix]` | 729 | -3.5 | 0.9369 | 0.969 | 1.005 | 1.037 | 0.0050 | 0.0050 |
| the five others | 1,265 to 13,382 | | 0.940 to 0.955 | 0.982 to 1.009 | | | 0.0019 to 0.0050 | |

The nominal tail beyond c = 2.718 is 0.0033 on each side. Most of the 135 joint misses are on `high`
(34), `switch` (22), `respond` (18) and `mix` (14). Without `high` the band covers 0.932. The ideal
linear estimator gives `high` an upper tail of 0.0117, so about 0.008 of its 0.020 is the fit.

At 128,000 the heavy means recover: `high` reads 0.946 and SE ratio 1.005. `switch` (SE ratio
0.946) and `switch vs low` (0.943) do not. The joint reads 0.931 [0.910, 0.948].

Why S1 does not show the fit-specific loss: its deterministic plans keep 1,203 to 7,070 node-K
followers at 76,000 (`followers.log`). The four S2 deterministic plans keep 191 to 279. The GLM at
node K for `high` fits about 220 rows, and those rows carry the largest weights in the curve.

## 3. Not a `cleverly` defect

| check | result |
| --- | --- |
| band construction (`src/cleverly/inference/multiplier.py:491-526`) | with the true SE and the oracle critical value, the fit's own estimates give 0.945 (64,000) and 0.942 (128,000). The pointwise ingredients set the joint coverage, and the band adds no loss |
| estimated correlation | within 0.010 of the oracle correlation; the critical value moves 0.0007 |
| IC standard error | equals the sample SD of the reported curve. The exact GLM limit has $\sigma_{\text{curve}} = \sigma$ (ratio 1.0000 on all 11 estimands, `exact_S2.log`), so the SE is consistent. The 3 to 6 percent shortfall is finite-sample: node-regression variance on a few hundred followers, plus studentization under skew. Both shrink with n (`high`: SE ratio 0.941 at 64,000, 1.005 at 128,000) |
| bounds | `g_bounds = (1e-8, 1)` (`tests/studies/long_horizon_common.py:45`); no truncation binds; standardized bias is within 0.03 everywhere |
| fit path | the stored pilot statistic is reproduced exactly; mechanism `known` makes `mechanism_frame` the identity, so `_band_fit` passing the raw draw is correct |

The multiplier finding is a property, not a defect. `simultaneous_bands` uses `kind="rademacher"`
and `n_replicates=self.n_multiplier` (`src/cleverly/longitudinal/estimator.py:4453-4460`). On curves
with kurtosis near 4,000 at n = 64,000 the Rademacher max runs 0.015 low. It is worth one line in the
band page ("the multiplier critical value runs 0.008 to 0.015 below the Gaussian one on these
curves"). It does not need a code change. The band test measures the shipped default.

## 4. Why no rule-preserving n or law exists

1. **The plan's n rule is already applied.** Section 5.1 sets each n at $n_\kappa$ rounded up to a
   multiple of 4,000. The band's largest member is `high` at 63,602 on $D^*$, and $D_\infty$ is
   lighter. So 64,000 is the rule's value. No margin remains to apply.
2. **Section 5.3 forbids raising n to reach a floor.** In any case, 128,000 does not reach it:
   0.931 [0.910, 0.948]. `band_pass(0.9308, R)` is 0.986 at 16,000 and lower at every smaller rung,
   so the reader would print `none -> stop` again.
3. **A different law at its own $n_\kappa$ does not help.** The Hall excess at the band critical
   value, summed over the 11 members at the law's rule n, is 0.009 to 0.013 on every one of the
   36 grid laws (`lawscan_m3.log`). The criterion fixes $(\kappa - 1)/n$, and the skew term scales
   with it, so every law at its $n_\kappa$ carries about the same linear-term loss. The
   fit-specific loss then comes on top. Separately, no grid law gives the four deterministic K = 5
   three-level plans 1,000 node-K followers while all members also meet the tail criterion at
   n ≤ 128,000 (`followscan_m3.log`). The laws with followers ((1, 0.05, 5.5) at 116,000) put `high`
   at $n_\kappa$ 1.76 million.
4. **A different estimand set does not help.**
   - The six means alone, which is the plan's declared set (section 5.2 table, "the band over every
     K = 5 plan mean"), read 0.918 and 0.931.
   - The cell carries 11 estimands because `cleverly` bands every reported parameter. That is a
     deviation from the plan text, which the step-4b review accepted.
   - A K = 4 three-level band on its rule law (0.75, 0.1, 3.5) at 108,000 ($n_\kappa$ 106,415,
     followers 1,157) reads 0.898 [0.852, 0.933] (R 400). Its SE ratios are 0.93 to 0.99.
   - The plan declares no K step for the band, and this reading would not support one.

So the K = 5 three-level band cannot be covered at a feasible n under the plan's rules.

## 5. Proposed fix: a named refusal of the S2 band

Refuse the S2 `simultaneous_coverage` pair (`k5__simultaneous_band`, `k5__pointwise_joint_control`)
before the declaration. Record it in the refused table beside the S2 third-arm control and the S2
rule controls at K = 4 and 5. S1 keeps the band at $L_R$, 76,000, with R 4,000 from its pilot.

**Reason text** (page, plan section 5.3 refused table, `long_horizon_categorical_ltmle_properties`
docstring red-cell table):

> The K = 5 three-level band needs all six plan means on one law. The only laws that admit the
> `high` mean at n ≤ 128,000 are near-randomized, and on them each static plan keeps a few hundred
> followers at node 5. There the IC standard error of the heavy-tailed means (`high`, `switch`,
> `respond`) runs 3 to 6 percent short of the sampling SD. The sup-t interval at the band critical
> value 2.72 amplifies that shortfall. With the true SD, the band covers 0.945. With the reported SE,
> it covers 0.916 at 64,000 and 0.931 at 128,000 (`X39-band-diagnosis.md`). No declared R reaches a
> 0.99 pass at either n. The band claim rests on the binary band (S1).

**Code changes** (cleverly-tmle, on top of `1aa9c4a5`):

| file:line | change |
| --- | --- |
| `tests/long_horizon_design.py:1171-1177` | `BAND = {2: (law_.L_R, 76_000, (...))}` (drop key 3); `BAND_STUDIES = ("S1",)`; add `REFUSED_BANDS: dict[str, str] = {"S2": "<reason text>"}` with a comment pointing to this file |
| `tests/long_horizon_design.py:1202-1206` `band_config` | unchanged (S1 only); raise `KeyError` for S2 as the dict now does |
| `tests/long_horizon_design.py:1755-1757` `streams()` | unchanged code; the S2 band stream leaves the stream list. **Index shift:** the S2 band parts (`pilots_new.log` [3320] to [3351]) leave, and the rung and witness parts after them move up 32 indices. File names are content-keyed (`band-<hash>.csv`), so stored parts keep matching. `test_the_rev_41_parts_keep_their_idents_order_and_seeds` hashes the first 3,288 only, so it still passes. Update `test_the_new_families_are_the_declared_pilots` |
| `tests/studies/long_horizon_properties.py:324-329` `_band` | `if tag not in D.BAND_STUDIES: return []` instead of `if tag == "S3"` |
| `tests/unit/test_long_horizon_pilots.py:172-173` | drop `("S2:band_k5", 64_000, 3_200)` |
| the S2 study record and page | drop the two joint cells from the S2 property cells and declared count; list the refusal with its reason. A test asserts that `REFUSED_BANDS` keys and `BAND_STUDIES` are disjoint and that each S2 page names the refusal |
| `tests/long_horizon_pilots.py:1357-1391` `read_band` | unchanged; it reads S1 only |

**Plan changes** (rev 4.3): section 5.1 lines 656-660 (band law paragraph: m = 3 refused, reason);
section 5.2 table row 745 (S2 column "refused"); section 5.3 lines 1181-1195 (band paragraph: the S2
stop, this diagnosis, the refusal) and the refused-cells table; section 5.6 budget; section 6
claims table (the band claim is binary only). The change follows a sampled reading. The plan's
post-reading disclosure table needs a row: "S2 band refused after the band pilot read 0.920; the
diagnosis found no defect and no feasible n". No margin, floor, law, or n of any other cell moves.

**Cost.** No new pilot. The S2 band leaves the property phase: at the provisional R 2,000 that saves
2,000 × 10.1 s ≈ 5.6 cloud CPU-h by the cost model (`D.fit_cost(5, 3, plans, 64_000)`; this box
measures 3.5 s per fit). The S1 band property run is R 4,000 × 5.3 s ≈ 5.9 cloud CPU-h (3.75 s per
fit here). For comparison only: a 128,000 S2 pilot would cost 3,200 × 20.2 s ≈ 17.9 cloud CPU-h
(7.3 s per fit here), and the measured coverage says it would stop again.

## 6. S1 and the other families

**S1 band.** `ey_regimen[always]` at 75,504 against 76,000 sits on the tail boundary like `high` in
S2. In the fit it is not marginal: pointwise 0.950, SE ratio 1.022, upper tail beyond c 0.0037
(R 800). `ey_regimen[switch]` is the weakest member (0.9425, SE ratio 0.965, upper tail 0.0100). The
ideal linear band predicts 0.9408, and the pilot measured 0.9425 [0.9311, 0.9526]. So the S1 band
carries the linear-term loss only. The section 5.3 rule picks R from the measured coverage, which
gives 4,000. One binomial error lower (0.938), the pick would be 6,000. Keep 4,000 as the rule
gives it.

**Truth rows on the K = 5 three-level fallback laws** (truth pilot, R 400, `truthread.log`):

| study | scenario | row | n | node-K followers | coverage | SE ratio | pass at R 1,200 / 3,000 |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- |
| S2 | `categorical_k5_high` | `ey_regimen[high]` | 64,000 | 219 | 0.9075 | 0.909 | 0.047 / 0.123 |
| S3 | `sdr_categorical_k5_switch` | `ate_regimen[switch vs low]` | 72,000 | 309 | 0.9075 | 0.893 | 0.047 / 0.123 |
| S2 | `categorical_k5_static` | `ey_regimen[switch]` | 124,000 | 511 | 0.9150 | 0.964 | 0.238 / 0.644 |
| S2 | `categorical_k5_switch` | `ate_regimen[switch vs low]` | 72,000 | 309 | 0.9225 | 0.938 | 0.633 / 0.979 |
| S3 | `sdr_categorical_k5_high` | `ey_regimen[high]` | 64,000 | 219 | 0.9275 | 0.922 | 0.864 / 0.999 |

These are the same mechanism on the same laws. The S2 and S3 truth-row products fall below 0.95 at
every R up to 3,000, so `read_truth` will print `none -> stop` for both. Over all 120 gated rows,
the 23 within 10 percent of their $n_\kappa$ read mean coverage 0.937 and mean SE ratio 0.978. The
rows far inside their regime read 0.945 to 0.953 and about 1.0 (`truthse.py`). The follower count
alone does not separate the rows: S1 `binary_k3` `switch` at 4,000 has 177 followers and covers
0.9475, because its $\kappa$ is small. The loss needs both few followers and a curve dominated by
the followers' weighted residuals. Diagnose the truth rows as their own stop. The band refusal does
not settle them.

## 7. Notes

- An oracle-only band criterion (the summed Hall excess at the band critical value against the
  excess $C_\kappa$ admits at 1.96) would predict the linear-term loss only. It misses the
  node-regression loss, which here is twice as large. That is why this note proposes no new
  criterion.
- Run discipline: three short side jobs (`exact.py`, `lawscan.py`, `fitoracle.py`) ran as a fifth
  process for part of their time. The pause signal hit a worker's shell wrapper, not its Python
  process.
