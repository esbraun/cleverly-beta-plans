# Group D verdict (X183, probes p80-p89)

| generator / option | keys checked | max abs(gap)/SE | verdict |
|---|---|---|---|
| make_randomized_pilot (p80) | ey1 ey0 ate att atc; law, chance columns, design IPW, identities, reproducibility | 1.99 | pass |
| make_population_impact (p81) | all 22 keys (ey_obs, ey1/0, ate/att/atc, rr, or, offered_share, response_rate, par/paf x2, cde_* x8); IPW incl. CDE | 1.29 (IPW 1.51) | pass |
| make_discharge_practices (p82, p83) | all 16 keys (share, adjusted, total x5, stayed_home_rate); doc's chance ranges reproduced exactly | 2.23 (IPW rechecked at 2 more seeds: <0.9) | pass |
| make_home_support (p84) | all 32 keys (group/direct/untreated/RR, 4 projections, age_slope); OLS on per-row CATE; IPW | 2.09 (projection gaps <2.2e-4) | pass |
| make_contact_schedules + tilts (p85) | ey[3 levels], ey_ipsi/ate_ipsi for 4 tilts, reference= option; IPW and tilt IPW | 1.96 | pass |
| make_navigation_doses + DOSE_PLANS (p86, p87) | 4 ey_policy + 3 ate_policy; plug-in on frame; own quadrature confirms the "<1e-9" claim (diff <=1.3e-12) | 2.10 | pass |
| navigation_data (= make_nonlinear_bounded) (p88) | rename equality, ey1 ey0 ate att atc, sample_* on frame (exact) | 2.60 | pass |
| make_biased_sample, heterogeneity 1.2/0/2.5 (p89) | ey1 ey0 ate att atc, ate_selected, n_*, sampling_prob/weight, weighted IPW | 1.19 (IPW 1.4) | pass (doc notes below) |

No confirmed truth discrepancies.

Doc-vs-code notes (not truth errors), shown in out/p89_biased_sample.txt:
1. make_biased_sample: `ate_selected` is the mean over the returned rows, so it changes with seed and n (about 1.47 to 1.52 across seeds at the default n_population=4000). The population selected-ATE is about 1.4864. The docstring calls it "the estimand an unweighted analysis targets" without saying it is an in-sample value.
2. make_biased_sample: the `sample_*` keys are computed on the full population draw, which is not returned. The docstring does not mention them. On the returned frame, sample_ate (1.000) does not match the in-sample ATE (1.488).
Not covered: make_shift_dose (it is in synthetic.py, not schedules.py). The library's internal claims about its own quadrature (40 vs 60 nodes) were not checked, except for doses (p87).
