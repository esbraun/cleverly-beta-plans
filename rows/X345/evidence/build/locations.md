| Rev 8 place | Checkout place before editing | Difference |
|---|---|---|
| 1–3 TMLE 11840–11962, TargetContext 578, builtin 1078 | _estimates_for 11657, checks_cells 11840, guard 11878, _modifier_cells 11962, reads 585, _conditional 1078 | targeted_rows at direct_effect 365 needs the level at the call site |
| reads consumers | _unsolved_codes 12655, _with_arm_components 12702, _arms_read_by_code 12755, _carry_cell_status 13000, CTMLE 2463 | Keep reads separate |
| 4–5 influence 1871, TMLE 12925/12966 | constant_outcome_cells, distinct_rows call, _pattern_has_constant_cell | Same |
| 6–7 score verdict 1507, reason 4997, separation 1580, floor 134 | Same, validation/score 685–842 and 1160, targeting 2988 | Separation delegates the family check to constant_arm_rows |
| 8–11 IPTW, mediation, ATMLE, score | _targets 1998, _assemble 2015, blocks 1396/1445, trial 1203 and refit 1337, constant_arm/calibration 3020/3026 | Trial refit copies the original |
| 12–14 sequential 5257, estimator 7116/7471, baselines 666, gformula 2606 | constant_nodes, _parameter_status at 6433/6490/6506/6758/6806, _msm_estimates, IPW constant terms, _constant_nodes | Same |
| 16 targeting curves | WITHHELD, targeting_fit 1334, _TargetingRows 1591, study 7945, _curve_assessment 1178 | Same |
| 17–18 statuses and warning | _inference_status 1186/1979/2198, estimator 7325/7448 | Line offsets only |
| §4 and §6 | test_outcome_floor_witnesses.py 175, test_plotting_result_matrix.py, effect_curves 308/877/925, marginal 597, assessment 5510 | T1–T20 new |
| §7 status and support tables | inference 274/1796/1802, architecture 317–363, point-treatment-tmle 989/1228/1570 | Support row at 1228 on the point page |
| §7 other rows | roadmap 211/220, scope-and-refusals 68/164/170, sequential-baselines 110, parametric-gformula 204–211, hard-stop-review 130, validation-methods 4041, longitudinal-tmle 1597/1666 | ATMLE page is adaptive-tmle |
