# X385: what the probes of X345 rev 6 showed

Library at cleverly-tmle `3447345d`. Every script runs from a cleverly-tmle checkout with
`PYTHONPATH=<checkout>:<checkout>/src:<this folder>` and one thread for the linear algebra.
No study was run, and no committed artifact was changed. Percentages of draws come from the
studies' own registered seeds where a table says "registered draws".

| script | question |
| --- | --- |
| `today.py` (in `rows/X345/probes/rev6/` at `8fef39ef`) | which routes still show an interval for a constant arm or level on that commit |
| `level_rule.py` | prototype of section 2.2a: reads finished fits, changes nothing |
| `levels_sim.py LAW EST SEED0 DRAWS` | coverage of the plug-in and of the supplement on draws with a constant level |
| `count_sdr.py`, `count_ltmle.py` | the rule on the flagged draws of the two repeated-outcome studies |
| `exact.py KEY SHARD SHARDS` | the rule on every registered draw of the two-node studies with a dynamic rule |
| `expected.py KEY`, `expected_point.py KEY` (in `rows/X345/probes/rev6/` at `8fef39ef`) | expected number of draws with a constant level or arm, per fit set |
| `floors_replay.py FAMILY DESIGN DRAWS SECONDS` | intervals newly withheld at and above the few-cluster floors |

## 1. Today's main

An arm or a whole regimen constant at 5 (a cost):

| route | today |
| --- | --- |
| `ate`, `att`, direct effect, regimes, strata, three arms, clusters, missing outcomes, truncation curve | shown |
| external-control ATMLE, `assess_score`, Riesz ATE | shown |
| a yes/no outcome whose arm is constant only at the fixed level of a direct effect, `att` | shown |
| a static regimen of `LTMLE`, constant at 5 / constant at 0 | shown / withheld |
| a regimen with one constant level, any outcome | shown |
| `LTMLE(msm=)`, two and four regimens, one constant | X343 withholds 77 of 78 coefficients; the other is shown and does not cover |

## 2. The level rule on simulated laws

One node, n = 400, a rule that treats a share of the rows. 1,500 draws a law; only draws with a
constant level count. `LTMLE` and `SDR` give the same shares. Coverage of the plug-in interval.

| law | draws | mean | contrast | rule, mean | rule, contrast | supplement: mean, contrast |
| --- | --- | --- | --- | --- | --- | --- |
| yn50rare | 215 | .605 | .856 | all over .10 | all over .10 | 1.000, .991 |
| yn50 | 254 | .843 | .933 | all | all | .965, .992 |
| yn30 | 244 | .869 | .906 | all | all | .963, .992 |
| yn10b | 567 | .947 | .935 | 119 over .10, 448 between | all | .963, .986 |
| yn10 | 438 | .941 | .895 | 431, 7 | all | .972, .995 |
| yn4b | 255 | .933 | .447 | 13, 242 (these cover .94) | 253 | 243 draws hold under six units |
| yn4 | 701 | .953 | .932 | 162, 539 | 700 | too few units |
| huge50 (cost) | 930 | .000 | | withheld | | X343's sizing would show all |
| huge10 (cost) | 1,023 | .000 | | withheld | | the full-variance share would show 762, X343's sizing all |
| zero10 (cost) | 438 | .966 | | withheld: a cost of the rule | | |
| zero30 (cost) | 244 | .95 | | withheld: a cost of the rule | | |
| gauss1, one row in the level | 297 | .94 | | kept by the exception | | |

The rule withholds intervals that cover in `zero10`, `zero30` and most yes/no laws at .10. In the
first two the data cannot tell them from `huge10`.

## 3. The two repeated-outcome studies, registered draws

`longitudinal-repeated-sdr`, `correction_necessity`: 26 of 1,000 draws hold a constant level at
visit 2 or 3. Under the rule 3 lose an interval (always the visit-3 mean, share up to .118) and 23
are labelled. No contrast exceeds .059. Its other streams with a dynamic rule:

| property | draws | with a constant level | withheld | largest share, mean and contrast |
| --- | --- | --- | --- | --- |
| double_robustness, both_wrong | 1,000 | 29 | 1 | .101, .032 |
| double_robustness, mechanism_correct | 1,000 | 25 | 6 | .147, .062 |
| double_robustness, outcome_correct | 1,000 | 26 | 3 | .129, .040 |
| rule_necessity, paired | 1,000 | 23 | 12 | .225, .088 |
| outcome_history_necessity, paired | 1,000 | 25 | 14 | .223, .096 |
| small_sample_calibration, in_sample | 2,000 | 56 | 27 | .279, .119 |

`longitudinal-repeated-outcome` (`LTMLE`, so each constant level gets the supplement; no
estimate has $s_2$ above 0, so none is withheld). "Wider" counts the draws of any visit.

| property | draws | wider | widest standard error ratio, mean and contrast |
| --- | --- | --- | --- |
| double_robustness, mechanism_correct | 1,400 | 43 | 1.074, 1.036 |
| double_robustness, outcome_correct | 1,400 | 40 | 1.063, 1.019 |
| double_robustness, both_wrong | 1,400 | 38 | 1.070, 1.020 |
| targeting_necessity, targeted | 1,600 | 28 | 1.086, 1.037 |
| small_sample_calibration, estimated_mechanisms | 2,000 | 47 | 1.102, 1.047 |
| rule_necessity, paired | 2,000 | 59 | 1.112, 1.060 |
| outcome_history_necessity, paired | 1,200 | 32 | 1.146, 1.059 |

## 4. Every registered draw of the two-node studies with a dynamic rule

`exact.py` makes every registered draw and fits those with a constant level.

| study, stream | draws | with a constant level | withheld | largest $s_1$ | largest $s_2$ | widest ratio |
| --- | --- | --- | --- | --- | --- | --- |
| `canonical-ltmle-survival`, primary | 1,600 | 4 | 0 | .119 | 0 | 1.072 |
| the same, rate stream at n = 1,000 | 800 | 3 | 0 | .222 | 0 | 1.131 |
| `canonical-ltmle-survival-crossfit`, primary | 1,600 | 2 | 0 | .133 | 0 | 1.081 |
| the same, rate stream at n = 1,000 | 800 | 3 | 0 | .087 | .065 (a level of 4 units) | 1.049 |
| `canonical-ltmle-competing-crossfit`, primary | 1,600 | 2 | 0 | .066 | 0 | 1.035 |
| the same, robustness, both correct and both wrong | 2,400 | 3 | 0 | .125 | 0 | 1.058 |
| the same, null | 1,600 | 9 | 0 | .065 | 0 | 1.028 |
| `longitudinal-sdr`, survival primary | 1,000 | 2 | 2 | .126 | .126 | none: `SDR` has no supplement |
| the same, competing-risk calibration at n = 2,000 | 4,000 | 91 | 25 | .491 | .491 (a level of 6 units) | none |

All other streams of these four studies have none. The 10,000 draws of `longitudinal-sdr` with a
modified or stochastic policy have other columns, and `expected.py` finds less than .001 there.

## 5. The few-cluster floors

The tables of `floors_replay.py` and `floors_cover.py` are in [studies.md](../studies.md), section 3.

## 6. The screens

`expected.py` ran on 66 longitudinal registrations and `expected_point.py` on 59 point-treatment ones.
A fit set's expected count is its number of draws times the chance that every row of a level (or arm)
has one value, at the outcome frequencies pooled over three fitted draws (30 frames for the point
studies). The screens read rows, not clusters, so they are low for clustered laws; those studies were
refitted or are read in section 5. Where both exist, the refit gives 2 against 8 to 20 expected
(`canonical-ltmle-survival`), 91 against 13 (`longitudinal-sdr`, competing), and 18 to 32 against 7 to
153 (`longitudinal-repeated-outcome`). So a count from the screen is an order of magnitude, and
`studies.md` calls a stream clear only when it is far below 1 or was refitted.

Some of the longest studies were stopped at four minutes. Every set that they had reached had an
expected count below .001: `cumulative_bound_rate`, `full_refit_bootstrap`, `inverse_weight_calibration_longitudinal`, `learner_assessment_longitudinal`, `long_horizon_categorical_ltmle`, `long_horizon_ltmle`, `long_horizon_sdr`, `longitudinal_calibration`, `longitudinal_incremental_dropout`, `longitudinal_mtp`, `longitudinal_repeated_crossfit`, `mtp_boundaries`, `mtp_policy_variance`, `mtp_pricing`, `npcausal_longitudinal_incremental`, `separable_effects`, `sequential_baselines_study`, `vector_mtp`.
Three reached almost nothing: `mtp_policy_variance` (no set; a continuous dose, which has no levels),
`few_cluster_point_estimands` (one set) and `learned_rule_optimal_compositions` (none); both have a
yes/no outcome and arms of hundreds of rows. `adaptive_tmle_trial`: the first build counted 0 in its
47,600 primary draws.
