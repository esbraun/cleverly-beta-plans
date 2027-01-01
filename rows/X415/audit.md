# Need at ab7b9df6
Read tests/unit/test_sweep_coverage.py:116 and ran universe(). Its 26 method pairs plus two survival classes (tests/unit/_capability_sweep_support.py:198,208) are below. Strategies are options. Includes AdaptiveIPTW despite the shorter family list. Tests/unit below, prefix test_, suffix .py before line. U units, B binary or category, S shuffle, W deletion or scale, A arm rename including reversal. Dot means no paired fit found, never proof of absence. Count partial checks generously.

Estimator | U | B | S | W | A
---|---|---|---|---|---
Point TMLE | projection_units:198 | . | . | weighted_estimand:140,167,409 | invariants:133,150
Point DR | drtmle_projection_coding:94 | . | . | . | .
Point collaborative, AdaptiveIPTW | . | . | . | . | .
Point Riesz | . | . | . | . | riesz_direct:1133
LTMLE | longitudinal_projection_units:113,279 | . | . | weighted_estimand_longitudinal:251,293 positive_weight_nodes:183,610 | .
SDR | longitudinal_projection_units:279 | . | . | positive_weight_nodes:183 | .
IPSI | longitudinal_projection_units:279 | . | . | . | .
Sequential GComputation, IPW | . | . | . | positive_weight_nodes:183 | .
ParametricGFormula, longitudinal Riesz | . | . | . | . | .
Survival DR, collaborative | . | . | . | . | .
StructuralNestedMean | structural_nested_mean:2418 | structural_nested_mean:2470 | . | . | .
BlipProjection | longitudinal_projection_units:21 | . | . | . | blip_projection_exact:450
Adaptive trial, mediation, dose | . | . | . | . | .
Continuous survival | . | . | . | . | .
Continuous longitudinal | . | . | . | . | continuous_longitudinal:975
Conditional curves TMLE, DR, collaborative, EP | . | . | . | . | .
Ranking TMLE, DR, collaborative | . | . | . | . | .

Searched tests/unit for invariant, rescal, recod, relabel, permut, zero_weight, shuffl, change_of_unit, scale, units, swap, affine, order and rename plus repair test files. Two focused pytest selections passed 107 and 40 cases. The direct Riesz case passed separately. Counted neither helper algebra (projection_leverage:215), single guards (positive_weight_nodes:338,370) nor assessment-only score_silent_cells:586,673 as general estimator coverage. Even crediting all 28 for U leaves a large majority empty. Continue. Lean omissions prevent study-row counts only.
