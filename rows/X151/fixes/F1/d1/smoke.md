# X151-F1 D1 smoke record (2026-12-07)

Cloud session, 4 cores (Intel Xeon @ 2.10GHz), cleverly-tmle `7fec4e78` (worktree, `PYTHONPATH`
on its `src`), Python 3.13.14, numpy 2.5.5, pandas 3.1.2, scipy 1.18.1, scikit-learn 1.9.1. Plans
code: sections 1 to 5 ran on `e2225e93` (the first run commit); sections 6 and 7 on the design
review 1 remediation, whose run commit is `13c4b3ea` (smoke runs used the same code with `--smoke`;
section 6 with a disjoint `--seed-prefix`). Section 2's `ltmle_re+_ltmle5` row is the old
Rademacher-latent law, which section 7 replaces. Smoke
outputs were scratch (`/tmp/claude-0/d1-smoke*`, deleted); this file keeps their readings.
Read by `python smoke.py read <dir>` and `python d1_select.py <dir> --allow-partial`.

## 1. `re+` and `ct+` (curve ICC, `python smoke.py icc`)

One-way ANOVA ICC of the library's influence curve (`cand3.icc`), mean (SE) over replicates.

| law | parameters | design | reps | ATE | EY1 | EY0 |
| --- | --- | --- | --- | --- | --- | --- |
| `re` (S1) | intercept SD 0.8 | equal100 | 30 | 0.002 | 0.040 | 0.041 |
| `ct` | `CT_ALPHA` 0.8, `CT_BETA` 0.5, intercept 0.8 | equal100 | 30 | 0.095 | 0.106 | 0.114 |
| `re+`, independent slope | tau0 1, tau1 8 | equal100 | 30 | 0.180 | 0.312 | 0.060 |
| `re+`, independent slope | tau0 2, tau1 6 | equal100 | 30 | 0.170 | 0.294 | 0.140 |
| **`re+` (chosen)** | **tau0 1.8, tau1 3, lam -2** | equal100 | 100 | **0.262 (0.003)** | **0.222 (0.002)** | 0.127 |
| `re+` (chosen) | same | fewlarge | 100 | 0.250 (0.008) | 0.214 (0.004) | 0.121 |
| `re+` (chosen) | same | giant0.3 | 40 | 0.375 | 0.369 | 0.229 |
| **`ct+` (chosen)** | **intercept SD 1.5** | equal100 | 100 | **0.247 (0.007)** | **0.243 (0.008)** | 0.259 |
| `ct+` (chosen) | same | fewlarge | 100 | 0.250 (0.016) | 0.254 (0.019) | 0.253 |
| `ct+` (chosen) | same | lognormal J = 30 | 100 | 0.182 (0.015) | 0.197 (0.015) | 0.227 |
| `ct+` (chosen) | same | giant0.3 | 40 | 0.609 | 0.583 | 0.643 |

Other grid points tried for `re+` (equal100, 30 reps, ATE / EY1): (2, 2, 0) 0.058 / 0.187;
(3, 3, 0) 0.081 / 0.245; (1, 4, 0) 0.133 / 0.244; (0.5, 6, 0) 0.156 / 0.286; (1.5, 0.5, -2)
0.214 / 0.110; (2, 0.5, -2) 0.289 / 0.145; (2, 2.5, -2) 0.285 / 0.209; (1.8, 2.5, -2) 0.260 /
0.204; (2, 3, -2) 0.286 / 0.228; (1.2, 2.5, -2) 0.188 / 0.190. For `ct+` intercept SD 2: 0.348 /
0.328; 2.5: 0.427 / 0.410.

Reading: an independent treatment slope cannot lift the ATE curve's ICC to 0.2 (the intercept
enters the ATE curve with opposite signs in the two arms, so it cancels), so the slope is
`b1 = -2 b0 + N(0, 3^2)`: the treated arm's offset is `-b0 + e`, the control arm's `b0`, and
both arms then push the ATE curve the same way. The law's ICC is read on equal100, where the
ANOVA estimator is reliable; at giant0.3 (one cluster plus singletons) it reads high, and at
lognormal J = 30 it reads low (small-J, unequal-size bias of the estimator), as the table shows.

## 2. All 57 cells, 20 replicates each (`d1.py run --reps 20 --unit 20 --jobs 4 --smoke`)

No errors in 1,140 replicates. Wall 44.1 s on 4 jobs (user CPU 158 s). Identity column: max
relative difference to the library's variance over replicates and the non-ATT estimands of
V0, V1, V2, V3 and V3t (where Ktest does not reject; 0 where it always rejects). It is <= 6.2e-16
in every equal-mass cell: equal100 `iid`, `re`, `cv`, equal201 (201 x 10), floor9, floor10, `cvp`,
and the cluster-assigned equal cells `ct` equal100 and equal40 and every `ctk` cell. "lib floors
ok": the library's `estimand_floor` equals `cells.FLOORS` in every replicate. "today vs library":
today's control (V0, raw J) reads `supported` in every replicate the library labels `supported`.

| cell | reps | errors | curve ICC (ATE, EY1) | lib floors | max rel. identity diff (V0, V1, V2, V3, V3t*) | today vs library label | CPU s/rep | kB/rep |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| iid_giant0.1 | 20 | 0 | 0.058, 0.093 | ok | 3.4e-12, 1.8e-02, 5.4e-02, 1.1e-01, 0.0e+00 | today supported 1.00; where library supported, today supported 1.00 | 0.170 | 0.8 |
| iid_giant0.3 | 20 | 0 | 0.050, 0.072 | ok | 2.0e-11, 1.6e-01, 3.2e-01, 7.7e-01, 0.0e+00 | today supported 1.00; where library supported, today supported 1.00 | 0.178 | 0.9 |
| iid_giant0.5 | 20 | 0 | 0.036, 0.066 | ok | 2.0e-11, 5.7e-01, 7.5e-01, 2.2e+00, 0.0e+00 | today supported 1.00; where library supported, today supported 1.00 | 0.163 | 0.9 |
| iid_giant0.7 | 20 | 0 | 0.023, 0.023 | ok | 2.5e-13, 2.1e+00, 2.0e+00, 8.5e+00, 0.0e+00 | today supported 1.00; where library supported, today supported 1.00 | 0.128 | 0.7 |
| iid_giant0.9 | 20 | 0 | 0.023, 0.033 | ok | 1.7e-09, 1.5e+01, 7.1e+00, 7.8e+01, 0.0e+00 | today supported 1.00; where library supported, today supported 1.00 | 0.125 | 0.6 |
| iid_fewlarge | 20 | 0 | 0.003, 0.006 | ok | 2.7e-12, 1.2e-01, 1.3e-01, 2.9e-01, 2.9e-01 | today supported 1.00; where library supported, today supported 1.00 | 0.125 | 1.0 |
| iid_tenlarge | 20 | 0 | 0.004, 0.003 | ok | 1.9e-12, 2.4e-02, 3.0e-02, 6.1e-02, 6.1e-02 | today supported 1.00; where library supported, today supported 1.00 | 0.128 | 1.0 |
| iid_equal100 | 20 | 0 | 0.003, 0.004 | ok | 4.1e-16, 2.5e-16, 6.2e-16, 5.7e-16, 5.7e-16 | today supported 1.00; where library supported, today supported 1.00 | 0.152 | 0.5 |
| iid_equal201 | 20 | 0 | 0.003, 0.003 | ok | 3.8e-16, 4.2e-16, 4.2e-16, 5.7e-16, 5.7e-16 | today supported 1.00; where library supported, today supported 1.00 | 0.112 | 0.5 |
| iid_slack10 | 20 | 0 | 0.002, 0.002 | ok | 1.9e-12, 5.3e-02, 9.4e-02, 2.0e-01, 2.0e-01 | today supported 0.33; where library supported, today supported 1.00 | 0.130 | 1.0 |
| iid_floor9 | 20 | 0 | 0.029, 0.014 | ok | 0.0e+00, 2.2e-16, 4.3e-16, 4.1e-16, 4.1e-16 | today supported 0.33; where library supported, today supported 1.00 | 0.098 | 0.5 |
| iid_floor10 | 20 | 0 | 0.021, 0.011 | ok | 2.7e-16, 3.5e-16, 4.4e-16, 5.4e-16, 5.4e-16 | today supported 0.33; where library supported, today supported 1.00 | 0.084 | 0.5 |
| iid_geom_J20 | 20 | 0 | 0.001, 0.002 | ok | 7.6e-12, 9.9e-02, 1.3e-01, 2.9e-01, 2.9e-01 | today supported 1.00; where library supported, today supported 1.00 | 0.133 | 1.0 |
| iid_geom_J50 | 20 | 0 | 0.004, 0.003 | ok | 1.5e-12, 3.7e-02, 6.4e-02, 1.3e-01, 1.3e-01 | today supported 1.00; where library supported, today supported 1.00 | 0.136 | 1.1 |
| iid_lnorm1_J20 | 20 | 0 | 0.001, 0.001 | ok | 8.9e-12, 4.4e-01, 3.3e-01, 9.1e-01, 9.1e-01 | today supported 1.00; where library supported, today supported 1.00 | 0.131 | 1.0 |
| iid_lnorm1_J30 | 20 | 0 | 0.002, 0.002 | ok | 2.4e-12, 1.7e-01, 1.2e-01, 2.9e-01, 2.9e-01 | today supported 1.00; where library supported, today supported 1.00 | 0.125 | 1.0 |
| iid_lnorm1_J50 | 20 | 0 | 0.002, 0.002 | ok | 9.0e-13, 6.3e-02, 4.7e-02, 9.9e-02, 9.9e-02 | today supported 1.00; where library supported, today supported 1.00 | 0.113 | 1.1 |
| iid_lnorm1.5_J50 | 20 | 0 | 0.003, 0.003 | ok | 5.4e-12, 3.4e-01, 2.9e-01, 6.9e-01, 6.9e-01 | today supported 1.00; where library supported, today supported 1.00 | 0.120 | 1.0 |
| iid_pois20_J100 | 20 | 0 | 0.002, 0.002 | ok | 8.0e-14, 1.3e-03, 1.4e-03, 2.9e-03, 2.9e-03 | today supported 1.00; where library supported, today supported 1.00 | 0.126 | 0.7 |
| iid_unif2_18_J10 | 20 | 0 | 0.010, 0.014 | ok | 4.0e-11, 1.7e-01, 1.1e-01, 2.4e-01, 2.4e-01 | today supported 0.33; where library supported, today supported 1.00 | 0.099 | 1.0 |
| iid_mix6 | 20 | 0 | 0.004, 0.004 | ok | 3.3e-16, 3.3e-16, 5.9e-16, 7.8e-16, 0.0e+00 | today supported 1.00; where library supported, today supported nan | 0.178 | 0.8 |
| re_giant0.3 | 20 | 0 | 0.048, 0.105 | ok | 2.2e-12, 1.3e-01, 4.1e-01, 1.0e+00, 0.0e+00 | today supported 1.00; where library supported, today supported 1.00 | 0.188 | 0.9 |
| re_giant0.5 | 20 | 0 | 0.108, 0.136 | ok | 1.9e-11, 9.1e-01, 9.8e-01, 2.9e+00, 0.0e+00 | today supported 1.00; where library supported, today supported 1.00 | 0.157 | 0.9 |
| re_fewlarge | 20 | 0 | 0.003, 0.039 | ok | 2.7e-13, 1.5e-01, 1.6e-01, 3.5e-01, 3.5e-01 | today supported 1.00; where library supported, today supported 1.00 | 0.130 | 1.0 |
| re_tenlarge | 20 | 0 | 0.002, 0.042 | ok | 9.3e-13, 2.6e-02, 3.7e-02, 7.6e-02, 7.6e-02 | today supported 1.00; where library supported, today supported 1.00 | 0.143 | 1.0 |
| re_equal100 | 20 | 0 | 0.001, 0.036 | ok | 2.2e-16, 2.3e-16, 4.5e-16, 4.5e-16, 4.5e-16 | today supported 1.00; where library supported, today supported 1.00 | 0.142 | 0.5 |
| re_lnorm1_J30 | 20 | 0 | 0.002, 0.038 | ok | 1.4e-11, 2.1e-01, 4.6e-01, 1.2e+00, 1.2e+00 | today supported 1.00; where library supported, today supported 1.00 | 0.138 | 1.1 |
| re_geom_J50 | 20 | 0 | 0.003, 0.042 | ok | 8.1e-13, 3.0e-02, 7.3e-02, 1.5e-01, 1.5e-01 | today supported 1.00; where library supported, today supported 1.00 | 0.139 | 1.1 |
| re+_fewlarge | 20 | 0 | 0.225, 0.211 | ok | 1.4e-12, 1.1e-01, 1.6e-01, 3.5e-01, 3.5e-01 | today supported 1.00; where library supported, today supported 1.00 | 0.123 | 1.1 |
| re+_giant0.3 | 20 | 0 | 0.356, 0.315 | ok | 5.6e-12, 1.5e-01, 4.2e-01, 1.0e+00, 0.0e+00 | today supported 1.00; where library supported, today supported 1.00 | 0.193 | 0.9 |
| ct_equal100 | 20 | 0 | 0.105, 0.109 | ok | 2.8e-16, 2.1e-16, 6.0e-16, 5.6e-16, 0.0e+00 | today supported 1.00; where library supported, today supported nan | 0.132 | 0.7 |
| ct_equal40 | 20 | 0 | 0.075, 0.105 | ok | 3.7e-16, 2.0e-16, 4.0e-16, 3.7e-16, 0.0e+00 | today supported 1.00; where library supported, today supported nan | 0.138 | 0.8 |
| ct_fewlarge | 20 | 0 | 0.132, 0.140 | ok | 9.2e-13, 2.3e-01, 1.6e-01, 3.6e-01, 0.0e+00 | today supported 1.00; where library supported, today supported nan | 0.140 | 1.4 |
| ct_lnorm1_J30 | 20 | 0 | 0.097, 0.084 | ok | 2.5e-12, 9.8e-01, 2.8e-01, 6.5e-01, 0.0e+00 | today supported 1.00; where library supported, today supported nan | 0.150 | 1.5 |
| ct_geom_J50 | 20 | 0 | 0.098, 0.125 | ok | 6.3e-13, 1.9e-01, 1.3e-01, 2.7e-01, 0.0e+00 | today supported 1.00; where library supported, today supported nan | 0.157 | 1.5 |
| ct+_fewlarge | 20 | 0 | 0.200, 0.278 | ok | 8.2e-11, 2.5e-01, 1.6e-01, 3.5e-01, 0.0e+00 | today supported 1.00; where library supported, today supported nan | 0.154 | 1.4 |
| ct+_giant0.3 | 20 | 0 | 0.664, 0.591 | ok | 2.4e-12, 6.7e-01, 4.2e-01, 1.0e+00, 0.0e+00 | today supported 1.00; where library supported, today supported nan | 0.190 | 1.2 |
| ct+_lnorm1_J30 | 20 | 0 | 0.250, 0.191 | ok | 2.3e-13, 3.9e-01, 8.7e-01, 2.7e+00, 0.0e+00 | today supported 1.00; where library supported, today supported nan | 0.150 | 1.5 |
| cv_equal100 | 20 | 0 | 0.003, 0.019 | ok | 3.1e-16, 3.1e-16, 5.1e-16, 4.9e-16, 0.0e+00 | today supported 1.00; where library supported, today supported 1.00 | 0.138 | 0.5 |
| cv_fewlarge | 20 | 0 | 0.007, 0.019 | ok | 6.5e-12, 2.3e-01, 1.6e-01, 3.4e-01, 0.0e+00 | today supported 1.00; where library supported, today supported 1.00 | 0.138 | 1.0 |
| cvp_equal12x15 | 20 | 0 | 0.017, 0.017 | ok | 2.4e-16, 2.4e-16, 3.8e-16, 4.0e-16, 3.5e-16 | today supported 0.33; where library supported, today supported 1.00 | 0.108 | 0.6 |
| ctk4_equal40 | 20 | 0 | 0.084, 0.084 | ok | 3.4e-16, 3.6e-16, 4.1e-16, 4.9e-16, 0.0e+00 | today supported 1.00; where library supported, today supported nan | 0.171 | 0.8 |
| ctk6_equal40 | 20 | 0 | 0.129, 0.133 | ok | 3.0e-16, 1.8e-16, 4.6e-16, 4.4e-16, 0.0e+00 | today supported 1.00; where library supported, today supported nan | 0.174 | 0.8 |
| ctk20_equal40 | 20 | 0 | 0.102, 0.098 | ok | 2.5e-16, 2.2e-16, 4.5e-16, 4.0e-16, 0.0e+00 | today supported 1.00; where library supported, today supported nan | 0.146 | 0.8 |
| ctk6_equal100 | 20 | 0 | 0.125, 0.126 | ok | 3.8e-16, 1.8e-16, 5.4e-16, 5.4e-16, 0.0e+00 | today supported 1.00; where library supported, today supported nan | 0.140 | 0.8 |
| iid_w10_equal100 | 20 | 0 | 0.013, 0.008 | ok | 1.9e-12, 1.2e-01, 7.9e-02, 1.6e-01, 1.6e-01 | today supported 1.00; where library supported, today supported 1.00 | 0.134 | 0.8 |
| iid_invN_lnorm1.5_J50 | 20 | 0 | 0.458, 0.387 | ok | 2.2e-16, 2.2e-16, 4.0e-16, 5.2e-16, 5.2e-16 | today supported 1.00; where library supported, today supported 1.00 | 0.126 | 0.7 |
| re_w10_equal100 | 20 | 0 | 0.004, 0.040 | ok | 2.9e-12, 1.2e-01, 7.1e-02, 1.5e-01, 1.5e-01 | today supported 1.00; where library supported, today supported 1.00 | 0.146 | 0.8 |
| iid_attc_giant0.3 | 20 | 0 | 0.000, 0.000 | ok | 2.7e-12, 6.9e-01, 3.7e-01, 9.1e-01, 0.0e+00 | today supported 1.00; where library supported, today supported nan | 0.211 | 1.0 |
| ltmle_iid_giant0.5 | 20 | 0 | 0.020, 0.046 | ok | 1.3e-11, 5.0e-01, 7.9e-01, 2.4e+00, 0.0e+00 | today supported 1.00; where library supported, today supported 1.00 | 0.104 | 0.8 |
| ltmle_re_giant0.5 | 20 | 0 | 0.125, 0.149 | ok | 2.9e-11, 5.2e-01, 9.5e-01, 2.9e+00, 0.0e+00 | today supported 1.00; where library supported, today supported 1.00 | 0.103 | 0.8 |
| ltmle_iid_lnorm1_J30 | 20 | 0 | 0.001, 0.002 | ok | 5.2e-12, 1.5e-01, 2.7e-01, 6.4e-01, 6.4e-01 | today supported 1.00; where library supported, today supported 1.00 | 0.105 | 0.9 |
| ltmle_re_lnorm1_J30 | 20 | 0 | 0.035, 0.029 | ok | 4.9e-12, 1.3e-01, 2.4e-01, 5.6e-01, 5.6e-01 | today supported 1.00; where library supported, today supported 1.00 | 0.099 | 1.0 |
| ltmle_iid_ltmle5 | 20 | 0 | 0.000, 0.001 | ok | 4.8e-12, 5.2e-02, 1.0e-01, 2.2e-01, 2.2e-01 | today supported 0.33; where library supported, today supported 1.00 | 0.084 | 0.8 |
| ltmle_re+_ltmle5 | 20 | 0 | 0.060, 0.051 | ok | 1.3e-09, 1.5e-01, 1.1e-01, 2.4e-01, 2.4e-01 | today supported 0.33; where library supported, today supported 1.00 | 0.113 | 0.9 |
| jk1_iid_psu_giant0.5 | 20 | 0 | 0.001, 0.002 | ok | 7.4e-12, 5.7e-01, 7.9e-01, 2.3e+00, 2.3e+00 | today supported 1.00; where library supported, today supported nan | 0.151 | 0.6 |
| jk1_iid_lnorm1_J60 | 20 | 0 | 0.002, 0.002 | ok | 9.4e-13, 5.4e-02, 1.7e-01, 3.7e-01, 3.7e-01 | today supported 1.00; where library supported, today supported nan | 0.169 | 0.7 |

CPU per replicate by kind (fit plus the 111 readouts): point 0.142 s (median 0.135, n 980), LTMLE
0.101 s (0.092, n 120), JK1 0.160 s (0.159, n 40).

## 3. Unit size and storage (`--reps 250`, 8 cells, 2,000 replicates)

Wall 70 s on 4 jobs. Unit files of 250 replicates: 66 to 208 kB (0.27 to 0.83 kB per
replicate); the full run writes about 85 to 140 MB in 672 files.

## 4. Selection dry run (`d1_select.py --allow-partial` on section 3's 2,000 replicates)

The script ran end to end (2.5 s on section 2's files). Not a reading (R is 250, not the
declared R): today's control on `re+` fewlarge covered 0.832 (ATE, SE ratio 0.906), V3tc/Ktest
0.928 (SE ratio 1.050) with EY1 and EY0 at fewlarge correctly not supported (K0 10.9 below 15);
Ktest equals K0 on every rule 1 cell, label agreement 1.000.

## 5. Design-level values on library fits (medians, section 2's replicates)

giant0.5 K0 4.00, I 1.224; fewlarge 10.91, I 1.047; tenlarge 36.36; slack10 8.67, I 1.011;
`ltmle5` 4.55, I 1.016; weighted-10 (B2) K0 3.92; `ctk` 4 of 40 Ktest 4.00 (K0 40); `mix6`
Ktest 10.88 (K0 100); att concentration Ktest 1.68 (withheld); JK1 giant PSU K0 3.90, I 1.212.

## 6. Disjoint-seed pilot of fewlarge `re+` (design review 1, finding 2)

`d1.py run --cells re+_fewlarge --reps 2000 --jobs 4 --smoke --seed-prefix pilot:`, so the seeds
are `SeedSequence([crc32("pilot:re+_fewlarge"), rep])`, disjoint from D1's. Read by
`python smoke.py pilot <dir>`: 2,000 replicates, no errors, 69 s wall on 4 jobs. Coverage over every
replicate (a withheld replicate would count as not covering; none was withheld), SE ratio
`sqrt(mean se^2) / sd(psi)`. V3, V3c and V3t read the same here (Ktest never rejects at fewlarge
`re+`, and `I` = 1.047 passes the condition), so one row stands for all three.

| candidate | estimand | supported share | coverage (99% CP) | SE ratio | median K |
| --- | --- | --- | --- | --- | --- |
| V0/raw | ate | 1.000 | 0.841 (0.819, 0.861) | 0.911 | 100.00 |
| V0/raw | ey1 | 1.000 | 0.822 (0.798, 0.843) | 0.893 | 100.00 |
| V0/raw | ey0 | 1.000 | 0.859 (0.837, 0.878) | 0.946 | 100.00 |
| V3tc/K0_css | ate | 1.000 | 0.914 (0.897, 0.929) | 1.057 | 10.91 |
| V3tc/K0_css | ey1 | 0.000 | 0.892 (0.873, 0.909) | 1.035 | 10.91 |
| V3tc/K0_css | ey0 | 0.000 | 0.926 (0.910, 0.941) | 1.096 | 10.91 |
| V3tc/K0_ik | ate | 1.000 | 0.919 (0.902, 0.934) | 1.057 | 9.87 |
| V3tc/K0_ik | ey1 | 0.000 | 0.897 (0.878, 0.914) | 1.035 | 9.87 |
| V3tc/K0_ik | ey0 | 0.000 | 0.929 (0.913, 0.943) | 1.096 | 9.87 |
| V3tc/Krho_css | ate | 0.000 | 0.992 (0.985, 0.996) | 1.057 | 4.20 |
| V3tc/Krho_css | ey1 | 0.000 | 0.983 (0.974, 0.990) | 1.035 | 4.21 |
| V3tc/Krho_css | ey0 | 0.000 | 0.991 (0.984, 0.996) | 1.096 | 4.28 |
| V3tc/Krho_ik | ate | 0.000 | 0.986 (0.977, 0.991) | 1.057 | 4.48 |
| V3tc/Krho_ik | ey1 | 0.000 | 0.973 (0.962, 0.981) | 1.035 | 4.49 |
| V3tc/Krho_ik | ey0 | 0.000 | 0.986 (0.978, 0.992) | 1.096 | 4.54 |
| V3tc/KA_css | ate | 0.000 | 0.993 (0.987, 0.997) | 1.057 | 4.15 |
| V3tc/KA_css | ey1 | 0.000 | 0.985 (0.976, 0.991) | 1.035 | 4.15 |
| V3tc/KA_css | ey0 | 0.000 | 0.994 (0.987, 0.997) | 1.096 | 4.15 |
| V3tc/KA_ik | ate | 0.000 | 0.986 (0.978, 0.992) | 1.057 | 4.43 |
| V3tc/KA_ik | ey1 | 0.000 | 0.976 (0.965, 0.984) | 1.035 | 4.43 |
| V3tc/KA_ik | ey0 | 0.000 | 0.988 (0.980, 0.993) | 1.096 | 4.43 |
| V3tc/Ktest_css | ate | 1.000 | 0.914 (0.897, 0.929) | 1.057 | 10.91 |
| V3tc/Ktest_css | ey1 | 0.000 | 0.892 (0.873, 0.909) | 1.035 | 10.91 |
| V3tc/Ktest_css | ey0 | 0.000 | 0.926 (0.910, 0.941) | 1.096 | 10.91 |

Reading:

- **The leader's family fails this cell.** Every candidate that supports the fewlarge `re+` ATE
  (the design-only counts: K0, Ktest, Karm, Kcarry, Kclus, with K 10.7 to 10.9 by CSS or 9.9 by IK)
  covers 0.914 to 0.919, with the 99% intervals' upper ends at 0.929 and 0.934. Rule 2(a) needs an
  observed coverage of at least 0.9264 at R = 12,000. The pass probability is 0.000 at a true
  0.914, 0.001 at 0.919, 0.036 at 0.922, 0.285 at 0.925 and 0.868 at 0.929, the interval's upper
  end. The SE is not short (ratio 1.057); the df is, as plan section 8 says.
- **Krho and KA do not support the cell.** Their counts read 4.2 to 4.5, below the ATE floor of
  9, so the cell reads `few_cluster_plugin` on every replicate and the `t(K - 2)` interval covers
  0.986 to 0.993. That is not calibration at the edge: those candidates make no `supported` claim
  there, so rule 2(a) does not read the cell for them and rule 2(b) has no supported replicates.
  Whether they pass rules 1 and 2 elsewhere is open; the oracle pilot scored them lower (section 3).
- **Today's rule** (V0, raw J) covers 0.841 here.
- This is the plan's thinnest margin, reached on library fits at a curve ICC of 0.25 with the
  correlated-slope `re+` law, against the oracle's 0.933 to 0.935. Per the row thread's
  instruction, it is reported before the runners start; no rule, cell or law was changed.

## 7. LTMLE `re+`: a logit-scale cluster random intercept (design review 1, finding 4)

The Rademacher latent of the floor study's law tops out at a curve ICC near 0.06 at `ltmle5`. The
new `ltmle_re+` law draws no latent (delta 0) and adds a cluster offset to the outcome logit:
`b0 + b1 A1`, `b0 ~ N(0, tau0^2)`, `b1 = lam b0 + N(0, tau1^2)`, with `tau0 = 5`, `tau1 = 6`,
`lam = -3` (`cells.LTMLE_RE_PLUS`). Truths (`d1.ltmle_offset_truths`, in `truths.json` as
`ltmle_re+`): Gauss-Hermite over the baseline covariates and the node-2 covariate noise (48
nodes), trapezoid over the offset on [-8, 8] SD; `ey_regimen[always]` 0.550152, `[never]`
0.470494, contrast 0.079658. At SD 0 the routine equals `make_longitudinal`'s truth to 1e-15, and
a Monte Carlo draw of the law agrees (0.55015 and 0.47049).

Curve ICC (`python smoke.py icc --law ltmle_re+ --tau0 5 --tau1 6 --lam -3 --reps 300`, mean and
its SE over replicates):

| design | contrast | `ey[always]` | `ey[never]` |
| --- | --- | --- | --- |
| `ltmle5` | 0.220 (0.005) | 0.169 (0.003) | 0.088 (0.002) |
| equal100 | 0.263 (0.001) | 0.210 (0.001) | 0.109 (0.001) |
| `ltmle5`, `ltmle_iid` (reference) | 0.001 | 0.001 | 0.001 |

- The contrast reaches the 0.2 to 0.3 band at `ltmle5` (0.22) and on equal100 (0.26). The
  regimen means read lower: `always` 0.17 at `ltmle5` and 0.21 on equal100, `never` about 0.1. A
  cluster offset on the outcome logit enters only the rows still followed and uncensored at the
  outcome node; the rest of the curve carries no cluster term, so the regimen-mean ICC flattens
  near 0.2 as the offset grows (the tuning runs, 30 replicates each on equal100, never took
  `always` clearly above 0.2). At `ltmle5` the regimen means have floor 9 against `J = 5`, so they are never `supported`
  there; the contrast (floor 4) is the estimand the cell calibrates.
- **Boundary estimates.** With extreme offsets at `J = 5` the `always` mean can land on 1, where
  the library reports no SE (`CapabilityError` on `.std_error`). 1 of the first 40 smoke
  replicates did; the driver now records such a replicate with the label `boundary`, keeps the
  estimate and reads every candidate from its curve, so it counts like any other replicate (it
  covers only if its interval does). In 200 replicates (`d1.py run --cells ltmle_re+_ltmle5
  --reps 200 --unit 25 --smoke`): 4 boundary replicates (2.0%) for `ey[always]` and the contrast,
  0 errors. `d1_select.py` prints the boundary count per (cell, estimand).
- **Cost.** 0.084 s CPU a replicate for the fit and readouts at 300 replicates; each worker also
  computes the quadrature truth once (about 8 s), so 4,000 replicates in 250-replicate units add
  about 2 core-minutes. The cell adds about 0.1 core-hours over the old law; the cost restatement
  stands.
- **All 57 cells** on the run commit (`d1.py run --reps 4 --unit 4 --jobs 6 --smoke`): 228
  replicates, 0 errors; the run guard recorded `plans_dirty: False`, `cleverly_dirty: False`.

