# X385 replay, first run: return

BASE edd7cb45c590c772503660c31868caca9dd77a6e, driver (plans) 1baf1cba7aa0bccdb9c39e4e2f12371bd446e046, CPython 3.13.7.
Packages: numpy 2.5.5, scipy 1.18.1, pandas 3.1.2, scikit-learn 1.10.0, pyarrow 27.0.0, joblib 1.6.0, threadpoolctl 3.8.0, narwhals 2.31.0, cloudpickle 3.1.3, pytest 9.2.0.

Charged CPU seconds: 561457 (155.96 hours). Cap in force at the end: 180 CPU-hours.
Exit codes: extension parts [0, 0, 0, 0], extend reading 0, final 1 (stopped studies have no verdict). No STOP file.

Shards: 102 of 114 finished. Extension draws saved: 174200.

## Hashes
- extension.sqlite 8320c606fea74a62e88511b340eef50cc15f876efa330c238ac39a9eb6369322
- extended.jsonl 453274f205e6821d5d1280ca04ffcc24aa198ea9a6dfd20dddfa65b7af9558cc
- assessment.jsonl 76b83c93e6e272d0c030281ef60e34ceb4ac4752fd8c9eb5a66037896802bbd4
- queue.json 73066451137342417c8165472ec3f2b0ae9cf0d38889b2f097222a1310d8424f
- reduction.json 888393777bb17c0778a2b73b6a73171686370010ab0999a19bbd713ff1f1a05f
- changed.txt b262a0c7b1e5958eb4484db56e64b142c0b2177252cef532258db297fdf04a94
- replay_room1.py 0d5874ec57d8e1e8bfd98e656bc7ae1a671292de303ece80f8d71d8c920fac05
- replay_extend1.py 57e18083385c994588f2d2d01db728e244ebb1df69b64b94068cb4290f4ec926
- replay_room1_cap180.py 4fc58eaec7095ed3714c972fdaf50a9c0354a7439a90c6b33520046128a8c229
- replay_extend1_cap180.py 02eb224ba1424a972287295395c00bc575a6443b3e8614d33844c7a6f3cd4399

replay_extend1_cap180.py was not run: the extension finished under 160. replay_room1_cap180.py ran the extend reading and final.

## Stops
- few-cluster-arm-means-cross-fitted-ltmle (few-cluster-arm-means-cross-fitted-ltmle-0 pair): ('["few-cluster-arm-means-cross-fitted-ltmle", true, 94, [["arm_means_equal40_j10", "ey_regimen[treat then continue if l2 positive]"]]]', 'AssertionError Class A rows differ')
- few-cluster-cross-fitted-ltmle (few-cluster-cross-fitted-ltmle-400 pair): ('["few-cluster-cross-fitted-ltmle", true, 667, [["few_equal_j20", "ey_regimen[treat then continue if l2 positive]"]]]', 'AssertionError Class A rows differ')
- few-cluster-floor-cross-fitted-ltmle (few-cluster-floor-cross-fitted-ltmle-0 pair): ('["few-cluster-floor-cross-fitted-ltmle", true, 14, [["floor_equal40_j10", "ey_regimen[treat then continue if l2 positive]"]]]', 'AssertionError Class A rows differ')
- learned-rule-ep-declared (review): moved to the second run by the reviewer for its price
- learned-rule-ep (review): moved to the second run by the reviewer for its price
- learned-rule-fold-covariance (learned-rule-fold-covariance-0 screen): ('["learned-rule-fold-covariance", true, 350, [["exceptional", "ey_learned_rule[learned rule]"]]]', 'RuntimeError a non-finite estimate or standard error (rule L4): ParameterEstimate(ey_learned_rule[l...
- learned-rule-in-sample (exact): RuntimeError("exact gate could turn {'study': 'learned-rule-in-sample', 'gate': 'property', 'family': 'interval_calibration', 'cell': 'non_exceptional__declared', 'role': 'positive', 'class': 'B', 're...
- learned-rule-optimal-regret (learned-rule-optimal-regret-0 screen): ('["learned-rule-optimal-regret", false, 195, [["regret_limits", "small_constant_effect__all"], ["regret_limits", "small_constant_effect__none"], ["regret_limits", "small_constant_effect__value"]]]', ...
- learned-rule-strata (exact): RuntimeError("exact gate could turn {'study': 'learned-rule-strata', 'gate': 'property', 'family': 'interval_calibration', 'cell': 'binary_steep_weighted_s2__declared', 'role': 'positive', 'class': 'B...
- thin-node-supplement (reduce): RuntimeError("known gates need review [('thin-node-supplement', 'thin_node_supplement', 'light__t3__rule'), ('thin-node-supplement', 'thin_node_supplement', 'light__t3__rule'), ('thin-node-supplement'...

## Gate states, reduce (assessment.jsonl): 1497 rows
closed 648, fixed rows 434, report only 213, step 2 111, unresolved 65, red 14, paired control 12

## Gate states, final (extended.jsonl): 1390 rows
closed 664, fixed rows 434, report only 201, unresolved 65, red 14, paired control 12

## Red rows in extended.jsonl (study, gate, cell, price in CPU-hours)
- canonical-stratified-incremental-msm, property, v0_ate_x2__correctly_specified, None
- learned-rule-cvtmle-boundary, performance, ey_learned_rule[learned rule], None
- learned-rule-cvtmle-boundary, performance, ey_learned_rule[learned rule], None
- learned-regimen-fold-covariance, se ratio, U10, None
- learned-regimen-fold-covariance, missing, R1, None
- learned-rule-arms, property, missing_quadratic__declared, None
- projection-thin-cells, property, rows_hazard__V__corrected, None
- projection-thin-cells, property, rows_hazard__a_V__corrected, None
- projection-thin-cells, property, rows_competing__V_1__corrected, None
- projection-thin-cells, property, rows_competing__a_V_1__corrected, None
- projection-thin-cells, property, rows_competing__V_2__corrected, None
- projection-thin-cells, property, rows_competing__a_V_2__corrected, None
- longitudinal-incremental-dropout, property, competing_contrast_x2_h3__correctly_specified, None
- sequential-baselines, property, ice_x_contrast__main_terms, None

## Unresolved rows in extended.jsonl (study, gate, cell, price in CPU-hours)
- learned-regimen-fold-covariance, se ratio, P1, 10.95669174472167
- learned-regimen-fold-covariance, se ratio, P2, 73.47366064327676
- learned-regimen-fold-covariance, missing, U1, 5.46747493282472
- learned-regimen-fold-covariance, coverage, U1, 5.46747493282472
- learned-regimen-fold-covariance, se ratio, U1, 5.46747493282472
- learned-regimen-fold-covariance, missing, U2, 5.6891394610677795
- learned-regimen-fold-covariance, se ratio, U2, 5.6891394610677795
- learned-regimen-fold-covariance, missing, U3, 5.479857090440754
- learned-regimen-fold-covariance, coverage, U3, 5.479857090440754
- learned-regimen-fold-covariance, se ratio, U3, 5.479857090440754
- learned-regimen-fold-covariance, se ratio, U4, 10.875140410669392
- learned-regimen-fold-covariance, se ratio, U5, 11.380885468127621
- learned-regimen-fold-covariance, missing, U6, 37.49770424823879
- learned-regimen-fold-covariance, coverage, U6, 37.49770424823879
- learned-regimen-fold-covariance, se ratio, U6, 37.49770424823879
- learned-regimen-fold-covariance, se ratio, U7, 4.766666666666667
- learned-regimen-fold-covariance, missing, U8, 2.3222222222222224
- learned-regimen-fold-covariance, coverage, U8, 2.3222222222222224
- learned-regimen-fold-covariance, se ratio, U9, 53.36912003363541
- learned-regimen-fold-covariance, coverage, R1, 49.24941304294601
- learned-regimen-fold-covariance, se ratio, R1, 49.24941304294601
- learned-regimen-fold-covariance, se ratio, O1, 5.742090545783208
- learned-regimen-fold-covariance, missing, O2, 6.171532092460945
- learned-regimen-fold-covariance, coverage, O2, 6.171532092460945
- learned-regimen-fold-covariance, se ratio, O2, 6.171532092460945
- learned-regimen-fold-covariance, coverage, O3, 6.538784144087154
- learned-regimen-fold-covariance, se ratio, O3, 6.538784144087154
- learned-regimen-fold-covariance, missing, N2, 0.9898964444344405
- projection-thin-cells, property, rows_ltmle__V__corrected, 18.211111111111112
- projection-thin-cells, property, rows_ltmle__d_V__corrected, 18.211111111111112
- projection-thin-cells, property, packed_ltmle__V__corrected, 60.988888888888894
- projection-thin-cells, property, packed_ltmle__d_V__corrected, 60.988888888888894
- projection-thin-cells, property, dense50_ltmle__one__corrected, 48.766666666666666
- projection-thin-cells, property, dense50_ltmle__d__corrected, 48.766666666666666
- projection-thin-cells, property, dense50_ltmle__V__corrected, 48.766666666666666
- projection-thin-cells, property, dense50_ltmle__d_V__corrected, 48.766666666666666
- projection-thin-cells, property, dense100_ltmle__one__corrected, 12.1
- projection-thin-cells, property, dense100_ltmle__d__corrected, 12.1
- projection-thin-cells, property, dense100_ltmle__V__corrected, 12.1
- projection-thin-cells, property, dense100_ltmle__d_V__corrected, 12.1
- projection-thin-cells, property, dense_hazard__one__corrected, 5.988888888888889
- projection-thin-cells, property, dense_hazard__a__corrected, 5.988888888888889
- projection-thin-cells, property, dense_hazard__t__corrected, 5.988888888888889
- projection-thin-cells, property, dense_hazard__V__corrected, 5.988888888888889
- projection-thin-cells, property, dense_hazard__a_V__corrected, 5.988888888888889
- replicate-thin-projections, property, ltmle_jkn__V__corrected, 48.766666666666666
- replicate-thin-projections, property, ltmle_jkn__d_V__corrected, 48.766666666666666
- working-model-few-events, property, ltmle_group__V__kept, 2.933333333333333
- working-model-few-events, property, ltmle_dose__V__kept, 2.933333333333333
- working-model-few-events, property, ltmle_large_dose__V__kept, 2.933333333333333
- working-model-few-events, property, sdr_dose__V__kept, 2.933333333333333
- working-model-few-events, property, ipsi_dose__V__kept, 4.766666666666667
- working-model-few-events, property, survival_dose__V__kept, 2.933333333333333
- working-model-few-events, property, survival_late__V__kept, 2.933333333333333
- working-model-few-events, property, survival_early__V__kept, 1.2527777777777778
- working-model-few-events, property, hazard_dose__V__kept, 2.933333333333333
- working-model-few-events, property, hazard_causes__V_apart__kept, 1.2527777777777778
- working-model-few-events, property, loss_confounded__d__kept, 0.48888888888888893
- working-model-few-events, property, loss_confounded__V__kept, 0.48888888888888893
- working-model-few-events, property, hazard_140__V__corrected, 18.211111111111112
- working-model-few-events, property, hazard_140__a_V__corrected, 18.211111111111112
- working-model-few-events, property, competing_200__V_1__corrected, 18.211111111111112
- working-model-few-events, property, competing_200__a_V_1__corrected, 18.211111111111112
- working-model-few-events, property, competing_200__V_2__corrected, 18.211111111111112
- working-model-few-events, property, competing_200__a_V_2__corrected, 18.211111111111112

## Changed list (changed.txt)
default-simultaneous-bands
learned-regimen-fold-covariance
learned-regimen-ltmle
learned-rule-compositions
learned-rule-cvtmle
learned-rule-cvtmle-boundary
learned-rule-in-sample
learned-rule-optimal-compositions
learned-rule-optimal-value
learned-rule-ovb-limits
learned-rule-strata
longitudinal-repeated-outcome
projection-thin-cells

Flags by cell, withheld names, statuses and draw IDs, sample seeds, off completion, band diagnostics and report-only rows are in the shard .json/.jsonl.gz files, assessment.jsonl and extended.jsonl. queue.json and reduction.json hold the queue and the seal.

## Interruptions
Cloud machine reboots killed running processes twice during the extension (about 21:23 UTC on 1 January and 01:50 UTC on 2 January), and once on 31 December. Each time the same command was restarted on the same directory and saved draws were skipped.
