# X380 third confirmation results

Run signature `07c8af868515a93c20c1a6007bf585a70b7a503e966924487a6d995e2baad292`. See [declaration](confirmation-3.md).

## 1. `k3_l2_none_end`, unequal40, 10, `ltmle_cross_fitted_estimated_identity`

fit 4000. 0.380 CPU-hours. Weight below one on 55 fits.

Term order `msm_regimen[1]`, `msm_regimen[s]`, `msm_regimen[r]`, `msm_regimen[q]`, `msm_regimen[W1_s]`.

| Rule | Shown | Over 5 / 10 / 30 | Max | Coverage by term | Min change | RMS/SD range |
| --- | --- | --- | --- | --- | --- | --- |
| main | 19064 | 6 / 2 / 0 | 16.178 | 0.95841 0.96169 0.96195 0.95732 0.95068 | +0.000000 | 1.091–1.147 |
| first | 19064 | 0 / 0 / 0 | 4.563 | 0.95919 0.95680 0.95817 0.95247 0.94227 | -0.008413 | 1.011–1.060 |
| oracle | 19064 | 2 / 0 / 0 | 5.884 | 0.95711 0.95732 0.95892 0.95298 0.94111 | -0.009574 | 1.064–1.106 |
| guard | 19063 | 2 / 0 / 0 | 5.857 | 0.95893 0.96169 0.96195 0.95758 0.95067 | -0.000014 | 1.096–1.123 |

Lost 1/19064 (0.0052%). Largest coverage loss at term 5 (minimum signed change -0.000014).
Changes +0.000520 +0.000000 +0.000000 +0.000256 -0.000014. Count for clause 3 is 0. Clauses pass / pass / pass / pass.

## 2. `k3_l3_none_end`, unequal40, 12, `ltmle_cross_fitted_estimated_log`

CapabilityError 69, fit 3931. 0.750 CPU-hours. Weight below one on 958 fits.

Term order `msm_regimen[1]`, `msm_regimen[s]`, `msm_regimen[r]`, `msm_regimen[q]`, `msm_regimen[W1_s]`.

| Rule | Shown | Over 5 / 10 / 30 | Max | Coverage by term | Min change | RMS/SD range |
| --- | --- | --- | --- | --- | --- | --- |
| main | 16555 | 233 / 82 / 32 | 784.480 | 0.92874 0.94571 0.96896 0.94216 0.96849 | +0.000000 | 2.562–13.632 |
| first | 16555 | 54 / 5 / 0 | 14.476 | 0.91153 0.92839 0.95951 0.91820 0.95458 | -0.023960 | 0.928–1.004 |
| oracle | 16555 | 93 / 20 / 2 | 227.507 | 0.90942 0.93127 0.96032 0.91545 0.94476 | -0.026714 | 1.060–3.794 |
| guard | 16546 | 79 / 4 / 0 | 15.278 | 0.93297 0.94831 0.97247 0.94437 0.97043 | +0.001937 | 1.200–1.291 |

Lost 9/16555 (0.0544%). Largest coverage loss at term 5 (minimum signed change +0.001937).
Changes +0.004227 +0.002599 +0.003509 +0.002203 +0.001937. Clauses pass / pass / pass / pass.

## 3. `k3_l3_censored_survival`, unequal40, 32, `ltmle_cross_fitted_estimated_identity`

CapabilityError 919, LongitudinalError 2, QuasiBinomialConvergenceError 1, fit 3078. 1.227 CPU-hours. Weight below one on 699 fits.

Term order `msm_regimen[1]`, `msm_regimen[s]`, `msm_regimen[r]`, `msm_regimen[q]`, `msm_regimen[W1_s]`, `msm_regimen[t]`.

| Rule | Shown | Over 5 / 10 / 30 | Max | Coverage by term | Min change | RMS/SD range |
| --- | --- | --- | --- | --- | --- | --- |
| main | 17825 | 394 / 247 / 105 | 835.213 | 0.96768 0.95942 0.96167 0.96179 0.96414 0.97710 | +0.000000 | 6.113–19.095 |
| first | 17825 | 0 / 0 / 0 | 2.473 | 0.95825 0.95282 0.95393 0.95455 0.94198 0.95758 | -0.022152 | 0.969–1.013 |
| oracle | 17825 | 53 / 32 / 8 | 82.140 | 0.96128 0.95216 0.95225 0.95553 0.94655 0.96061 | -0.017581 | 1.189–2.499 |
| guard | 17820 | 0 / 0 / 0 | 3.610 | 0.97037 0.96569 0.96537 0.96607 0.96689 0.97778 | +0.000673 | 1.225–1.296 |

Lost 5/17825 (0.0281%). Largest coverage loss at term 6 (minimum signed change +0.000673).
Changes +0.002694 +0.006269 +0.003699 +0.004282 +0.002755 +0.000673. Count for clause 3 is 0. Clauses pass / pass / pass / pass.

## 4. `k3_l2_censored_competing`, unequal40, 30, `ltmle_cross_fitted_known_identity`

CapabilityError 866, QuasiBinomialConvergenceError 1, fit 3133. 1.509 CPU-hours. Weight below one on 223 fits.

Term order `msm_regimen[1, relapse]`, `msm_regimen[s, relapse]`, `msm_regimen[r, relapse]`, `msm_regimen[q, relapse]`, `msm_regimen[W1_s, relapse]`, `msm_regimen[t, relapse]`, `msm_regimen[1, death]`, `msm_regimen[s, death]`, `msm_regimen[r, death]`, `msm_regimen[q, death]`, `msm_regimen[W1_s, death]`, `msm_regimen[t, death]`.

| Rule | Shown | Over 5 / 10 / 30 | Max | Coverage by term | Min change | RMS/SD range |
| --- | --- | --- | --- | --- | --- | --- |
| main | 37457 | 155 / 78 / 23 | 216.502 | 0.94489 0.94476 0.94647 0.94604 0.95296 0.96185 0.94860 0.95305 0.95176 0.94826 0.95414 0.95911 | +0.000000 | 1.188–4.674 |
| first | 37457 | 0 / 0 / 0 | 2.046 | 0.94329 0.94381 0.94647 0.94508 0.94969 0.95255 0.94923 0.95177 0.95016 0.94666 0.94869 0.95240 | -0.009298 | 0.976–1.046 |
| oracle | 37457 | 22 / 16 / 5 | 64.001 | 0.94329 0.94349 0.94391 0.94508 0.95067 0.95415 0.94955 0.94986 0.94952 0.94507 0.94997 0.95016 | -0.008946 | 0.999–1.596 |
| guard | 37457 | 0 / 0 / 0 | 3.422 | 0.94553 0.94540 0.94712 0.94732 0.95361 0.96153 0.94891 0.95497 0.95272 0.95018 0.95510 0.95879 | -0.000321 | 1.015–1.100 |

Lost 0/37457 (0.0000%). Largest coverage loss at term 6 (minimum signed change -0.000321).
Changes +0.000641 +0.000639 +0.000641 +0.001277 +0.000653 -0.000321 +0.000319 +0.001916 +0.000958 +0.001916 +0.000962 -0.000319. Count for clause 3 is 0. Clauses pass / pass / pass / pass.

## 5. `k3_l3_none_competing`, equal40, 64, `ltmle_cross_fitted_known_logit`

CapabilityError 912, QuasiBinomialConvergenceError 1, fit 3087. 2.217 CPU-hours. Weight below one on 434 fits.

Term order `msm_regimen[1, relapse]`, `msm_regimen[s, relapse]`, `msm_regimen[r, relapse]`, `msm_regimen[q, relapse]`, `msm_regimen[W1_s, relapse]`, `msm_regimen[t, relapse]`, `msm_regimen[1, death]`, `msm_regimen[s, death]`, `msm_regimen[r, death]`, `msm_regimen[q, death]`, `msm_regimen[W1_s, death]`, `msm_regimen[t, death]`.

| Rule | Shown | Over 5 / 10 / 30 | Max | Coverage by term | Min change | RMS/SD range |
| --- | --- | --- | --- | --- | --- | --- |
| main | 36266 | 292 / 140 / 29 | 149.152 | 0.95145 0.95328 0.95176 0.95286 0.94915 0.96241 0.95000 0.95347 0.95160 0.94756 0.95753 0.96009 | +0.000000 | 1.331–4.171 |
| first | 36266 | 0 / 0 / 0 | 3.827 | 0.94656 0.94806 0.94687 0.94828 0.94203 0.95176 0.94608 0.94790 0.94833 0.94231 0.95046 0.94746 | -0.012637 | 0.963–1.001 |
| oracle | 36266 | 18 / 0 / 0 | 8.580 | 0.94754 0.95100 0.94817 0.95057 0.94168 0.95176 0.94673 0.95052 0.94866 0.94559 0.95281 0.95012 | -0.010645 | 0.998–1.080 |
| guard | 36265 | 2 / 0 / 0 | 5.306 | 0.95275 0.95361 0.95241 0.95385 0.95128 0.96241 0.95065 0.95478 0.95291 0.94854 0.95887 0.96009 | +0.000000 | 1.062–1.119 |

Lost 1/36266 (0.0028%). Largest coverage loss at term 6 (minimum signed change +0.000000).
Changes +0.001303 +0.000327 +0.000652 +0.000982 +0.002134 +0.000000 +0.000654 +0.001311 +0.001308 +0.000983 +0.001334 +0.000000. Clauses pass / pass / pass / pass.

## 6. `k2_l3_censored_competing`, unequal40, 24, `ltmle_cross_fitted_estimated_identity`

CapabilityError 920, fit 3080. 1.057 CPU-hours. Weight below one on 415 fits.

Term order `msm_regimen[1, relapse]`, `msm_regimen[s, relapse]`, `msm_regimen[r, relapse]`, `msm_regimen[q, relapse]`, `msm_regimen[W1_s, relapse]`, `msm_regimen[t, relapse]`, `msm_regimen[1, death]`, `msm_regimen[s, death]`, `msm_regimen[r, death]`, `msm_regimen[q, death]`, `msm_regimen[W1_s, death]`, `msm_regimen[t, death]`.

| Rule | Shown | Over 5 / 10 / 30 | Max | Coverage by term | Min change | RMS/SD range |
| --- | --- | --- | --- | --- | --- | --- |
| main | 36361 | 225 / 102 / 28 | 290.444 | 0.95703 0.95193 0.95443 0.95128 0.95984 0.96149 0.94898 0.95257 0.94963 0.94509 0.95936 0.95926 | +0.000000 | 1.314–5.595 |
| first | 36361 | 0 / 0 / 0 | 3.793 | 0.95378 0.94933 0.95085 0.94836 0.95400 0.94964 0.94638 0.95127 0.94833 0.94314 0.95628 0.95302 | -0.011850 | 0.990–1.054 |
| oracle | 36361 | 3 / 0 / 0 | 7.021 | 0.95280 0.94836 0.94922 0.94771 0.95473 0.94799 0.94670 0.94964 0.94638 0.94314 0.95628 0.94481 | -0.014455 | 0.985–1.087 |
| guard | 36360 | 4 / 0 / 0 | 5.614 | 0.95801 0.95453 0.95638 0.95323 0.96019 0.96149 0.95028 0.95354 0.95060 0.94639 0.96175 0.95861 | -0.000657 | 1.064–1.187 |

Lost 1/36361 (0.0028%). Largest coverage loss at term 12 (minimum signed change -0.000657).
Changes +0.000977 +0.002598 +0.001953 +0.001949 +0.000351 +0.000000 +0.001300 +0.000975 +0.000975 +0.001300 +0.002391 -0.000657. Count for clause 3 is 0. Clauses pass / pass / pass / pass.

## 7. `equal10_share`, cl, 10, `point:tmle_stacked_known:msm_identity`

fit 4000. 0.088 CPU-hours. Weight below one on 22 fits.

Term order `msm[(intercept)]`, `msm[a]`, `msm[W1]`, `msm[a:W1]`.

| Rule | Shown | Over 5 / 10 / 30 | Max | Coverage by term | Min change | RMS/SD range |
| --- | --- | --- | --- | --- | --- | --- |
| main | 15720 | 0 / 0 / 0 | 4.719 | 0.94773 0.95572 0.93043 0.92454 | +0.000000 | 0.975–1.050 |
| first | 15720 | 0 / 0 / 0 | 3.535 | 0.94245 0.95121 0.92042 0.90225 | -0.022284 | 0.841–0.994 |
| oracle | 15720 | 2 / 0 / 0 | 5.590 | 0.90576 0.90618 0.89802 0.88098 | -0.049537 | 0.816–0.893 |
| guard | 15720 | 0 / 0 / 0 | 4.715 | 0.94773 0.95572 0.93070 0.92454 | +0.000000 | 0.974–1.052 |

Lost 0/15720 (0.0000%). Largest coverage loss at term 1 (minimum signed change +0.000000).
Changes +0.000000 +0.000000 +0.000264 +0.000000. Count for clause 3 is 0. Clauses pass / pass / pass / pass.

## 8. `unequal_informative`, cl, 10, `point:tmle_stacked_estimated:msm_logit`

fit 4000. 0.096 CPU-hours. Weight below one on 14 fits.

Term order `msm[(intercept)]`, `msm[a]`, `msm[W1]`, `msm[a:W1]`.

| Rule | Shown | Over 5 / 10 / 30 | Max | Coverage by term | Min change | RMS/SD range |
| --- | --- | --- | --- | --- | --- | --- |
| main | 15676 | 1 / 0 / 0 | 5.422 | 0.97342 0.97273 0.96951 0.96913 | +0.000000 | 1.067–1.147 |
| first | 15676 | 0 / 0 / 0 | 3.909 | 0.97066 0.96798 0.96416 0.96255 | -0.006579 | 0.980–1.038 |
| oracle | 15676 | 1 / 0 / 0 | 5.646 | 0.97116 0.96973 0.96710 0.96812 | -0.003002 | 1.028–1.130 |
| guard | 15676 | 0 / 0 / 0 | 4.732 | 0.97367 0.97273 0.96951 0.96913 | +0.000000 | 1.068–1.145 |

Lost 0/15676 (0.0000%). Largest coverage loss at term 2 (minimum signed change +0.000000).
Changes +0.000251 +0.000000 +0.000000 +0.000000. Clauses pass / pass / pass / pass.

**Verdict** pass. Total 7.324 CPU-hours excluding imports and checkpoint writes.
