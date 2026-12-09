# Group B verdict (X183, commit 828bb2c7, v0.2.10)

| generator/option | keys checked | max \|gap\|/SE | verdict |
|---|---|---|---|
| longitudinal_truth / make_longitudinal (incl. cluster, weights) | 4 static plans, rule, both ATEs; law; IPW | 1.52 (IPW 1.37; law <1.4) | OK (p40) |
| longitudinal_rule_truth | 4 rules x splits | 2.39 | OK (p40) |
| survival_truth / competing_truth / competing_rule_truth | all risk/cif regimens, ATEs, 4 rules; law; IPW | 2.11 (IPW 3.05; law 2.41) | OK (p41) |
| repeated_truth / make_repeated | all keys; exact enumeration (1e-17); IPW | 1.63 (IPW 1.30) | OK (p42) |
| point_survival_truth: arms/causes/time_varying/hazard_scale/K | 9 configs, all regimens; law; AJ | 3.40 (gap 5.8e-4 < 1e-3) | OK (p43) |
| point_survival: continuous_event_time / grid / end_of_study / dose / cluster_size | static, natural, rule, stochastic; weights | 2.36 law, 2.14 AJ | OK, see notes (p43) |
| exact_times (all horizons, rmst/rmtl/death_prevented) | 4 horizon sets; GH quadrature 9e-15; IPCW | 2.37 (IPCW 1.47) | OK (p44) |
| heart_failure_truth (first=death/readmission, 9 dose pairs) | 54 separable cells; 27 law cells; 2 order-functional plug-ins | 2.57 (law 3.29; plug-in 2.09) | OK (p45) |

Confirmed discrepancies: none.

Minor notes (p43, survival_point):
- No check of grid length against n_times. Continuous time with a short grid raises a cryptic broadcast ValueError. A discrete short grid raises IndexError. A longer grid is accepted silently, and units with no event are censored at grid[n_times] instead of g_K as documented.
- The `grid` docs say "None uses 1..K", but the continuous default is (0.5, 1, 2, 3) or k/2.
- The module docstring says "no unit drops out at node 1", which is false under end_of_study.
