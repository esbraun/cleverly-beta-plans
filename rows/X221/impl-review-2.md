Verdict: merge after fixes

Diff reviewed: `2d731b44...1518e838` (the fixes for `impl-review.md`).

| severity | count |
| --- | --- |
| blocker | 0 |
| major | 0 |
| minor | 4 |
| nit | 1 |

No label and no declaration is wrong. All findings are about what the inventory test guards, and about the sentences that describe it.

## Verified, no finding

- **Prior findings.** 2, 3, 6 and 7 are fixed. 5 is fixed as asked. 1 is fixed for the four red cells and for the three calibration families. 1 and 4 each leave a gap (findings 1 and 4 below).
- **Placement.** I listed every positive cell of the three families with its true value, its row and its estimand. Each `REPEATED` and `CELLS` estimand is right, by equal true values in the same study or a sibling study, or by the study module. Where a row's `cells` name single cells, they agree, except `stacked_declared` (finding 2).
- **ELSEWHERE.** Every matched cell is an end-of-study, working-model or restricted-mean cell, or a fit that matches no row. I fitted `crossfit_glm`, `crossfit_boosted` and `continuous_gaussian` of `longitudinal-repeated-outcome`: no row, differing from `G27` on splitting or outcome. `crossfit_boosted` of the SDR study does reach `G38.cross_fitted`.
- **Mutations that fail as they should.** Removing the `REPEATED` entry of the `G68` risks (2 tests fail); emptying the limits of `G17.three_arm` (red check); moving the `G44.law_s` cell to visit 1 (true-value check); turning the mapped primary `both_16k` red (red check).
- **Section "Which estimates a support row covers".** For every row of the first two groups I compared each regimen, visit and cause with the declarations. Group 1 has one gap, the `G49` death difference at visit 1, as the text says. Every row of group 2 lacks its early visits only. The nine visit-1 rows are exactly those that declare a rule from visit 2 and level 1 at visit 1. The `G49` and `G11.nodes4` exceptions are true. The one inexact sentence is in finding 1.
- **Descriptor test.** With the tuned branch removed, or the risk-ratio check off, the new test fails.
- **Rewrapping.** With whitespace collapsed, no word changed in six of the seven docs pages. `longitudinal-tmle.md` changed only in the section above.
- **Tests run.** Measured targets and inventory: 278 passed.

## Findings

### 1. Minor: five primary scenarios of declaring rows are still not read

`tests/unit/test_measured_target_inventory.py:45` (`PRIMARIES`). The claims are in the module docstring, in `docs/technical-reference/longitudinal-tmle.md` ("reads the primary scenarios and every calibration cell") and in the first Evidence bullet of `pr-body.md`.

The placement test covers property cells only. No test requires each primary scenario to be mapped, and these are not:

| row | unread scenario |
| --- | --- |
| `G50.in_sample` | `s2_or10_qcorrect`, `or15_qcorrect_n2000` |
| `G51.estimated` | `both_4k` |
| `G51.declared` | `known_4k` |
| `G65.iterative.in_sample` | `LH` |

The first four are named in the `cells` of their own row. All five pass today.

Input that fails: I set `passed` to false on `both_4k`, then on the two `G50` scenarios, in memory. All 189 inventory tests still passed. The same change on `both_16k` fails.

Smallest fix: add the five to `PRIMARIES` (`LH` with interval `point`), and assert that every cleverly scenario of `performance-tests.csv` in a listed study is mapped or named in `ELSEWHERE` with its reason.

### 2. Minor: the declared-mechanism cells of `deep-ltmle-stack` are placed on a row their fit does not reach

`REPEATED`, the two `deep-ltmle-stack` patterns, which end in `__.*`.

They place the 12 `*__stacked_declared` cells on `G68`. That arm passes `treatment_probabilities` and `censoring_probabilities` (`tests/studies/deep_ltmle_stack.py`, arm `KS`), so its key holds `known_treatment@t` and `known_censoring@t`. `G68` declares no qualifier. I compared the keys: the declared fit is covered by no row and differs on `qualifiers`. `G68`'s own `cells` name `stacked_initial` only. (PyTorch is absent here, so this is a key check, not a fit.)

No declaration rests on these cells, since the `stacked_initial` cells and the primaries score the same targets. But the module says each cell is mapped to the row its fit reaches, and a trailing `.*` accepts any future arm of the study the same way.

Smallest fix: end the two patterns in `__stacked_initial`, and add an `ELSEWHERE` entry for `.*__stacked_declared` ("the mechanisms are declared, which matches no support row").

### 3. Minor: two calibration families are skipped by name, and some `ELSEWHERE` patterns can hide a curve cell

`CALIBRATION_FAMILIES` and `ELSEWHERE`.

- `clustered_calibration` and `weighted_calibration` of `longitudinal-sdr` hold four positive calibration cells. The test never sees them, so "every calibration cell" is not exact. They are end-of-study cells of `G25` and `G26`, so nothing is wrong today.
- The `ELSEWHERE` stems `weighted_`, `dropout_`, `static_`, `dynamic_`, `policy_`, `mtp_`, `boot_(ate|ey)_` and `[cdim]_` end in `.*`. Input that fails: I added a red positive cell `interval_calibration/weighted_survival_x2_h3__correctly_specified` to `longitudinal-incremental-dropout` in memory. It was filed under "end-of-study rows" and all 189 tests passed.

Smallest fix: add the two families, with an `ELSEWHERE` entry for their cells, and write the `ELSEWHERE` patterns as the exact cell stems.

### 4. Minor: a swap of sibling rows still passes, the case finding 4 of the first review named

`test_a_study_fit_reaches_the_row_its_primary_is_mapped_to`, and `test_a_repeated_cell_scores_the_estimand_it_is_placed_on`.

The first test compares a scenario only when the support case is named after it, which holds for 36 of 48 mapped rows. The second compares true values, which are equal in sample and cross-fitted. Inputs that pass:

- `PRIMARIES` of `G34.survival.in_sample` and `G34.survival.cross_fitted` exchanged (new test only);
- `known_16k` listed under `G51.estimated` in place of `both_16k` (new test only);
- the two `G34.survival` entries of `REPEATED` exchanged (whole module);
- the `dynamic` cells of `canonical-ltmle-survival` placed on always against never at visit 1 (whole module). The docstring states that this study is not compared.

The map is right today. `G37` and `G38` have the same gap as `G34`.

Smallest fix: where `row.cells` names a primary scenario of the study, require that `PRIMARIES[row]` lists exactly those scenarios. That covers `G34`, `G50` and `G51`, and catches four of the five in finding 1. For `G37` and `G38`, assert that `folds_1` goes with in-sample splitting and `folds_5` with cross-fitted splitting in the row's key. Also correct the docstring "so a wrong pattern cannot place it": it proves the estimand, not the row.

### 5. Nit: two other `unrecognized` branches have no witness

`src/cleverly/longitudinal/_target_descriptors.py`, `_node_descriptor`. With the `FittedPolicy` check or the continuous-node check removed, all of `TestPlans` passes. The first review's fix did not ask for them, and the support key separates both kinds of fit. Optional: two more lines in the new test.

## PR body

Accurate for the fixes, except "reads the primary scenarios and every calibration cell" (findings 1 and 3). With those two fixed it is true as written.

## Remediation

Fixed at `16e88466`; the change is in `test_measured_target_inventory.py` alone.

| finding | change |
| --- | --- |
| 1 minor | the five scenarios are mapped, and `test_every_primary_scenario_of_a_study_is_placed_once` fails on an unplaced one |
| 2 minor | the `G68` patterns end in `stacked_initial`; the `stacked_declared` cells are in `ELSEWHERE` |
| 3 minor | the two families are read, and the `ELSEWHERE` patterns name their cells |
| 4 minor | two tests tie primaries and repeated cells to the rows whose `cells` cite them, and `folds_1`/`folds_5` to the row's splitting. The canonical survival `dynamic` cells stay uncompared, as the docstring says |
| 5 nit | not changed: the support key separates both kinds of fit |

Mutations now caught: the `G34` and `G38` primaries swapped, `known_16k` under `G51.estimated`, an unmapped `G50` scenario, the `G34` repeated cells swapped, and a new red `weighted_survival_x2_h3` cell. The module passes (270 tests).

No blocker or major remains, so the review is complete.
