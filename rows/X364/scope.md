# X364: point support rows whose label is wider than their evidence

Opened on 2026-12-28 from the review of [X348](../X348/independent-review.md), at cleverly-tmle `ed5ff4fb402` (main `6c3037ae`).

**What is wrong.** A support row without declared targets gives `supported` to every estimate of its target family. In 18 point rows, a study measured only some of these estimates. The other estimates read `supported` and cite the study, but no passing calibration cell and no passing primary scenario measured them under that configuration. There are 80 such labels. No calibration failure is known for any of them. The claim is too wide, and the numbers are not known to be wrong.

**How to see it.** Fit the study's own estimator on a draw of the study's own law. Ask for every estimand of the row's family. Read `support.label` and `support.row` of each estimate. Compare the names with the passing `interval_calibration` rows of `properties.csv` and the passing rows of `performance-tests.csv`. `supported()` and `EXCEPTIONS` in `tests/point_targets.py` do this for the first four rows marked "pinned" below. The other 14 rows are not in any test.

**Scope of the search.** The 64 rows that a point cell with a declared estimand reaches. All other point rows still need the same check, and 242 of the 251 point rows declare no targets.

## The labels

All differences, arm means and policy means are on the outcome scale. `paf` is a fraction of the outcome mean. `V` is the baseline stratum.

| row | labels that are too wide | number | cells that support the row, and what they measured |
| --- | --- | --- | --- |
| `T13` (pinned), stratified, in sample, binary | pooled `ate`, `att`, `atc`, `par`, `ey[0]`, `ey[1]`; `ey_obs` and `paf`, pooled and in V = 0, 1, 2 | 14 | `canonical-stratified-tmle`: `v0`, `v1` and `v2` with `ate`, `att`, `atc`, `ey0`, `ey1`, `par`; primary `stratified_binary` for `ate` and arm means in each stratum |
| `T14` (pinned), stratified, cross-fitted, binary | pooled `ate`; `ey[0]` and `ey[1]`, pooled and in V = 0, 1, 2 | 9 | `canonical-stratified-tmle`: `v0_ate_crossfit`, `v1_ate_crossfit`, `v2_ate_crossfit`, only the stratum differences |
| `T35.strata` (pinned), categorical odds tilt with strata | `ey_ipsi` of the natural course, `T_a` and `T_b`, pooled and in V = 0, 1; `ate_ipsi[T_b vs natural course]`, pooled and in V = 0, 1; `ate_ipsi[T_a vs natural course]`, pooled and in V = 0 | 14 | `categorical-incremental`: `point_stratified_t_a_v1`, only `T_a` against the natural course in V = 1 |
| `T52.scaled_var.one_step.binary` (pinned) | `ey0` | 1 | `option-stopping-point`: `binary_sv_one_step__widened` for `ate`; primary `binary` for `ate` and `ey1` |
| `T52.scaled_var.newton.binary` | `ey0`, `ey1` | 2 | `binary_sv_newton__widened`, `ate` only |
| `T52.sample_size.one_step.binary` | `ey0`, `ey1` | 2 | `binary_ss_one_step__widened`, `ate` only |
| `T52.sample_size.newton.binary` | `ey0`, `ey1` | 2 | `binary_ss_newton__widened`, `ate` only |
| `AI.known_stratified` | `ey0` and `ey1`, pooled and in V = 0, 1, 2 | 8 | `adaptive-iptw`: `ate`, `ate_v0`, `ate_v1`, `ate_v2` with `known_stratified`, only differences |
| `T35.known`, categorical odds tilt, known mechanism | `ate_ipsi[T_b vs natural course]`; `ey_ipsi` of the natural course, `T_a` and `T_b` | 4 | `categorical-incremental`: `point_known_t_a`, only `T_a` against the natural course |
| `T33.classifier`, vector policy with a classifier ratio | `ey_policy[natural course]`, `ey_policy[flag scaled]` | 2 | `vector-mtp`: `point_vector_classifier`, only the difference |
| `C03.stacked`, stacked outcome-adaptive C-TMLE | `ey0`, `ey1` | 2 | `canonical-ctmle-oat`: `correctly_specified` and `crossfit_overfitting`, `ate` only. The arm means were scored in the binary primary, which is another row |
| `D03`, stratified DR-TMLE | pooled `ey[0]`, `ey[1]` | 2 | `canonical-stratified-drtmle`: `marginal_ate`, `v0_ate`, `v1_ate`; primary `stratified_both_correct` for `ate` and arm means in each stratum |
| `T-point-mtp-tuning` | `ey_policy[natural course]`, `ate_policy[natural course vs tuned]` | 2 | `point-mtp-tuning`: `population_quantile_tau2`, only the tuned policy mean |
| `T-point-mtp-tuning.atoms` | the same two | 2 | `population_quantile_atoms_tau2`, only the tuned policy mean |
| `T-point-mtp-tuning.missing` | the same two | 2 | `population_quantile_missing_tau2`, only the tuned policy mean |
| `T-point-mtp-tuning.intermediate` | the same two, at each intermediate level | 2 | `population_quantile_level0_tau2` and `level1`, only the tuned policy mean |
| `T-point-mtp-tuning.fitted` | `ey_policy[natural course]`, `ate_policy[natural course vs fitted, fold average]` | 2 | `fold_average_fitted_tau2`, only the fitted policy mean |
| `T-point-mtp-tuning.strata` | the same natural course mean and difference, pooled and in S = 0, 1, 2 | 8 | `population_quantile_stratum0`, `1`, `2` and `strata_marginal`, only the tuned policy means |

## Points to decide for single rows

- **Stopping rules.** The limits of the `T52` rows say that the study measured "the ATE and the arm means". This is wrong for `ey0` in every row, and for `ey1` in every row except the two one-step `scaled_var` rows. The text must change even if the labels stay. For the two Newton rows, the limits also say that the fit cannot be told apart from the default fit. The study `canonical-tmle` measured both arm means for that default fit, so a stated argument may be enough there. No such argument exists for the one-step rows.
- **The four continuous `T52` rows.** They have the same gap for the arm means, but every estimate of them reads experimental now, because no outcome bounds are declared. They need the correct text and targets, and no label is too wide today.
- **Bands.** The pooled `ate`, `att`, `atc`, `par` and arm means of `T13`, and the pooled `ate` and arm means of `T14`, belong to bands whose joint coverage was measured. This does not measure the single interval. `ey_obs` and `paf` of `T13` have no record of any kind.
- **`T14` cites the wrong scenario.** Its only cell is `stratified_binary`, which is an in-sample run. It should cite the three `ate_crossfit` calibration cells.
- **`T04` in the inventory.** `POINT_SCORED` names the calibration cell of `fold-targeted-cvtmle` as a source of `T04`. That cell draws a bounded outcome, and its fit reaches no row. The label stays valid through the binary primary scenario.

## The work

1. Give each of the 18 rows declared targets (`SupportRow.targets`), so that an unmeasured estimate reads experimental. Today only arm-indexed names can be declared on a point row. ATT, ATC, population, policy, odds-tilt and stratum names need an extension of the declaration, or a restriction of another kind. This affects `T13`, `T14`, `D03` and `AI.known_stratified` for the strata, and all `T35`, `T33` and `T-point-mtp-tuning` rows.
2. For a label that users need, a new calibration cell is the alternative. Decide this for each row. The pooled `ate` of `T13` and `T14` is the most likely one.
3. Correct the `T52` limits and the `T14` citation.
4. Check the other point rows in the same way.
5. Remove each entry from `EXCEPTIONS` when its row is fixed. The test fails on a stale entry.

**Not too wide.** These rows were checked and need no change: `T02.continuous`, `T03.continuous`, `T05.continuous`, `T08`, `T25`, `D09`, all `C10` rows, `T15`, `T16.natural_course`, `T22`, `T33.density`, `T35.cross_fitted`, `T53.in_sample.binary`, `T54.in_sample`, `T55.stacked`, `T56`, the rows that already declare targets, and the other known-mechanism rows of `adaptive-iptw` and its repeats.

**Also in this registry, from [X275](../X275/scope.md).** The three `T11` rows (in-sample, stacked, fold-evaluated) in `src/cleverly/_support_families/_tmle.py` cite only `clustered-few-cluster-tmle`, which scores the ATE. Add `few-cluster-arm-means` and `few-cluster-point-estimands` as auxiliary evidence for the arm means. No row or label changes.

## Outdated figures in the same rows

`D01`, `D02`, `D03`, `D09`, `C02.greedy` and `C10.in_sample` also state 18 figures that differ from the registered records ([table](outdated-figures.md)). For example, `D03` says two truth failures where the record has one. Correct them in the same change. This takes in the support-row edits of [X258](../X258/scope.md) and [X259](../X259/scope.md), and the citation entries that [X275](../X275/scope.md) leaves open. Close X258 and X259 with this row.
