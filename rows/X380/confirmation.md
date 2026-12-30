# X380: the test of the cap on fresh designs

Written on 2026-12-30 before any of these draws was read. The rule under test is the new root with a cap of
`d = .04` ([proto.py](probes/proto.py)). It was chosen on six designs ([sweep.sh](probes/sweep.sh)).

**Designs** ([confirm.sh](probes/confirm.sh)): six that the choice did not use, 2,000 draws each, draw numbers from 20,000.

**Clauses**, each read in every design against the fits of today's `main`:

1. The coverage of each coefficient falls by at most .005.
2. At most 1% of the intervals shown today are withheld by the new rule.
3. In the identity-link designs no standard error passes 10 times its median.
4. In every design, no more standard errors pass 30 times their median than on `main`.

## Result

**The rule failed.** Read once, on 2026-12-30, with the clauses as declared above. Clauses 1 and 2 fail, so by section 2a.4 of the
draft plan the row stops with this rule. No clause, draw or design was changed after the reading.

| clause | verdict | worst design |
| --- | --- | --- |
| 1, coverage falls by at most .005 | **fails** in 1 of 6 | `k2_l3_censored_survival`, 10 clusters: -.0058 |
| 2, at most 1% newly withheld | **fails** in 3 of 6 | the same: 4.93%; `k3_l2_none_survival`, 14: 2.18%; `k2_l2_censored_competing`, 12: 1.97% |
| 3, no error over 10 times the median, identity link | passes in all 4 | 0 |
| 4, no more over 30 times than on main | passes in all 6 | 0, against 22, 18, 27 and 3 on main |

A cap of 10 was run beside it and was not the declared rule. It would pass clause 1 (-.0045) and still fail clause 2 (2.18%).

All coefficients together, over the intervals that main shows. Columns: design, clusters, fit; draws that fitted; rule; standard errors over
5, 10 and 30 times the median; coverage over the coefficients; largest fall of a coefficient's coverage; root mean square standard error over the standard
deviation of the estimates; share newly withheld; largest relative change of one standard error.

| design | draws | rule | jumps | coverage | change | ratio | withheld | largest change |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `k2_l2_censored_competing`, 12, cross_fitted_estimated_identity | 1486 | main | 104 / 54 / 18 | 0.938 to 0.971 | +0.0000 | 1.08 to 4.25 | 0.00% | 0.000 |
| `k2_l2_censored_competing`, 12, cross_fitted_estimated_identity | 1486 | none | 0 / 0 / 0 | 0.927 to 0.959 | -0.0225 | 0.93 to 1.06 | 0.00% | 0.995 |
| `k2_l2_censored_competing`, 12, cross_fitted_estimated_identity | 1486 | cap 10 | 2 / 0 / 0 | 0.937 to 0.972 | -0.0028 | 1.00 to 1.20 | 0.99% | 0.984 |
| `k2_l2_censored_competing`, 12, cross_fitted_estimated_identity | 1486 | **cap 5** | 1 / 0 / 0 | 0.936 to 0.972 | -0.0034 | 0.99 to 1.19 | 1.97% | 0.991 |
| `k2_l2_censored_competing`, 12, cross_fitted_estimated_identity | 1486 | cap 3.2 | 1 / 0 / 0 | 0.937 to 0.971 | -0.0039 | 0.99 to 1.18 | 3.39% | 0.993 |
| `k3_l2_none_survival`, 14, cross_fitted_estimated_identity | 1841 | main | 62 / 38 / 22 | 0.954 to 0.975 | +0.0000 | 3.48 to 12.91 | 0.00% | 0.000 |
| `k3_l2_none_survival`, 14, cross_fitted_estimated_identity | 1841 | none | 0 / 0 / 0 | 0.941 to 0.958 | -0.0192 | 0.95 to 1.02 | 0.00% | 0.999 |
| `k3_l2_none_survival`, 14, cross_fitted_estimated_identity | 1841 | cap 10 | 2 / 0 / 0 | 0.952 to 0.972 | -0.0037 | 1.02 to 1.21 | 0.86% | 0.998 |
| `k3_l2_none_survival`, 14, cross_fitted_estimated_identity | 1841 | **cap 5** | 0 / 0 / 0 | 0.952 to 0.972 | -0.0026 | 1.01 to 1.16 | 2.18% | 0.998 |
| `k3_l2_none_survival`, 14, cross_fitted_estimated_identity | 1841 | cap 3.2 | 0 / 0 / 0 | 0.952 to 0.971 | -0.0035 | 1.01 to 1.15 | 4.75% | 0.999 |
| `k2_l2_censored_end`, 13, cross_fitted_estimated_log | 2000 | main | 0 / 0 / 0 | 0.944 to 0.965 | +0.0000 | 1.05 to 1.07 | 0.00% | 0.000 |
| `k2_l2_censored_end`, 13, cross_fitted_estimated_log | 2000 | none | 0 / 0 / 0 | 0.934 to 0.954 | -0.0146 | 0.97 to 0.99 | 0.00% | 0.485 |
| `k2_l2_censored_end`, 13, cross_fitted_estimated_log | 2000 | cap 10 | 0 / 0 / 0 | 0.944 to 0.965 | +0.0000 | 1.05 to 1.07 | 0.00% | 0.298 |
| `k2_l2_censored_end`, 13, cross_fitted_estimated_log | 2000 | **cap 5** | 0 / 0 / 0 | 0.944 to 0.965 | +0.0000 | 1.05 to 1.07 | 0.00% | 0.298 |
| `k2_l2_censored_end`, 13, cross_fitted_estimated_log | 2000 | cap 3.2 | 0 / 0 / 0 | 0.944 to 0.965 | +0.0000 | 1.05 to 1.07 | 0.00% | 0.298 |
| `k2_l2_none_survival`, 11, cross_fitted_estimated_logit | 1983 | main | 14 / 3 / 3 | 0.959 to 0.971 | +0.0000 | 1.07 to 2.69 | 0.00% | 0.000 |
| `k2_l2_none_survival`, 11, cross_fitted_estimated_logit | 1983 | none | 0 / 0 / 0 | 0.946 to 0.960 | -0.0132 | 0.96 to 1.02 | 0.00% | 0.992 |
| `k2_l2_none_survival`, 11, cross_fitted_estimated_logit | 1983 | cap 10 | 2 / 0 / 0 | 0.958 to 0.972 | -0.0006 | 1.04 to 1.14 | 0.12% | 0.992 |
| `k2_l2_none_survival`, 11, cross_fitted_estimated_logit | 1983 | **cap 5** | 1 / 0 / 0 | 0.958 to 0.972 | -0.0007 | 1.03 to 1.13 | 0.28% | 0.992 |
| `k2_l2_none_survival`, 11, cross_fitted_estimated_logit | 1983 | cap 3.2 | 0 / 0 / 0 | 0.958 to 0.972 | -0.0009 | 1.04 to 1.13 | 0.52% | 0.992 |
| `k2_l3_censored_survival`, 10, cross_fitted_known_identity | 1645 | main | 178 / 90 / 27 | 0.949 to 0.976 | +0.0000 | 3.97 to 11.57 | 0.00% | 0.000 |
| `k2_l3_censored_survival`, 10, cross_fitted_known_identity | 1645 | none | 0 / 0 / 0 | 0.927 to 0.950 | -0.0264 | 0.92 to 1.00 | 0.00% | 0.998 |
| `k2_l3_censored_survival`, 10, cross_fitted_known_identity | 1645 | cap 10 | 6 / 0 / 0 | 0.945 to 0.972 | -0.0045 | 1.05 to 1.30 | 2.18% | 2.378 |
| `k2_l3_censored_survival`, 10, cross_fitted_known_identity | 1645 | **cap 5** | 1 / 0 / 0 | 0.944 to 0.971 | -0.0058 | 1.01 to 1.23 | 4.93% | 2.378 |
| `k2_l3_censored_survival`, 10, cross_fitted_known_identity | 1645 | cap 3.2 | 0 / 0 / 0 | 0.941 to 0.971 | -0.0083 | 1.00 to 1.19 | 9.19% | 2.348 |
| `k2_l3_none_survival`, 12, in_sample_estimated_log | 1842 | main | 0 / 0 / 0 | 0.942 to 0.960 | +0.0000 | 0.98 to 1.01 | 0.00% | 0.000 |
| `k2_l3_none_survival`, 12, in_sample_estimated_log | 1842 | none | 0 / 0 / 0 | 0.929 to 0.950 | -0.0131 | 0.91 to 0.95 | 0.00% | 0.494 |
| `k2_l3_none_survival`, 12, in_sample_estimated_log | 1842 | cap 10 | 0 / 0 / 0 | 0.942 to 0.960 | -0.0000 | 0.98 to 1.01 | 0.03% | 0.451 |
| `k2_l3_none_survival`, 12, in_sample_estimated_log | 1842 | **cap 5** | 0 / 0 / 0 | 0.942 to 0.960 | -0.0000 | 0.98 to 1.01 | 0.04% | 0.451 |
| `k2_l3_none_survival`, 12, in_sample_estimated_log | 1842 | cap 3.2 | 0 / 0 / 0 | 0.942 to 0.961 | -0.0002 | 0.98 to 1.01 | 0.27% | 0.451 |
