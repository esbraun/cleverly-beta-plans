# X81 PR 2 repeat review 2: remediation of impl-review-pr2-1 and design-review-pr2

Narrow repeat review, 2026-11-29. Worktree `/home/user/x81-pr2`, `git diff 61a2c0d 67c4b98df`
(5 files), plus plan 5.2 as edited (uncommitted). Everything both earlier reviews listed as
verified is accepted and was not re-reviewed. Python from `/home/user/cleverly-tmle/.venv`,
`PYTHONPATH=/home/user/x81-pr2/src`. Probes and in-memory controls are in the session scratchpad
(`x81-pr2-rr/m1.py`, `r1.py`, `a1.py`, `f3.py`, `n1.py`). No repository file was mutated, and
`git status` is clean.

Targeted run: `test_adaptive_iptw_regime_missing_crossfit_design.py` plus the `test_planned_fits.py`
regime-missing variants, **20 passed**. Ruff check and format pass on the changed files.

## Implementation

**Verdict: merge.** 0 blocker, 0 major, 0 minor, 1 nit.

- **M1: no finding.** `tests/studies/adaptive_iptw_properties.py` is in `STUDY.modules`, and
  `_required_from(runner, properties) - set(modules)` is now empty. The new
  `test_the_record_lists_every_study_specific_module_before_the_run` passes. Control (in memory,
  `dataclasses.replace` on `STUDY`): with `adaptive_iptw_properties.py` dropped, it **fails** and
  names that module. With `multi_arm_common.py` dropped, it also fails, so the subset check is
  general and not tied to the one name it also asserts. The 12 extra modules (`src/` and
  `evidence/`) are allowed by `<=`, which is correct.
- **m1: no finding.** (am) and (ao) now follow the (ap) precedent, and the label matches the
  `experimental` status of the unregistered study.
- **m2: no finding.** The driver docstring gives 0.5 CPU-hours of work and the declared budget
  of 0.8, which match `BUDGET_CPU_HOURS` and the 0.53 measured.
- **n1: no finding.** `iptw_regime_missing_cross_fit` resolves to `cross_fit` at its default
  (True), `n_folds=3`, two `Static` regimes, and `_missing_frame` with 53 of 240 outcomes
  missing. Both parametrized variant tests run and pass.
- **n1' (nit, new):** `test_adaptive_iptw_regime_missing_crossfit_design.py:19`, a docstring line
  of 162 characters (the `:data:` reference was pasted onto the end of the line). Ruff does not
  flag it. Fix: reflow it to 100 characters.

## Study design

**Verdict: queue after fixes.** 0 blocker, 2 should-fix, 0 nit. Neither fix moves R, n, the
floor or a cell. R = 800 is correct under the right inputs.

- **F2 and F3 tests: no finding.** Both assert true statements, and both can fail.
  - `test_the_model_sd_ratio_and_paired_variance_bound_the_measured_ones` asserts 1.235 > 0.947,
    0.473 > 0.0037 and 0.899 < 1.073/0.947 = 1.133. All are true. Control: with
    `MEASURED_PAIRED_VARIANCE = 0.6`, it fails.
  - `test_the_untargeted_error_has_the_perturbation_s_sign` reads -1.110. Control: negating
    `support.rate_step` (a sign-flipped perturbation) gives +1.275, and the test fails.
- **F4 and F5: no finding.** The comparability sentence and the budget now hold.
- **The measured displacement (1.073): supported, with an SE of about 0.027 that the PR ignores.**
  I reran the 40-draw paired probe, which reproduces -0.020594 and -0.021735. The cross-fitted
  to in-sample ratio is 0.9475 ± 0.0038 (delta method; bootstrap 0.0038; the two differences
  correlate at 0.92), so the probe size is ample for the ratio. The probe's own direct
  displacement is 0.94 ± 0.10, which carries no information. The scale is the gate's committed
  in-sample reading, 1.132, whose SE at R = 800 is sqrt((0.0042 + 1.132²/2)/800) = 0.028. So
  D = 1.073 ± 0.027, with a one-sided 95% lower bound of 1.028. The value is sound, but its
  uncertainty is the same size as the study's own estimation SD.
- **F1 interval argument: arithmetically correct, but the probability statements treat 1.073 as
  exact.** At the floor, 1 + 2.576·sqrt((0.0037 + 0.5)/800) = 1.0646 < 1.073, and the upper end
  rises with the estimate, so no red's 99% interval contains the point prediction. The argument
  holds, and keeping the strict reading is a legitimate choice. However, "P(red, no defect) =
  0.003" and "a red is evidence at the 1% level against the prediction" are conditional on D
  being exactly 1.073. With the 0.027 SE of D included, the predictive P(red | no defect) is
  **0.028** (pass 0.972). Against the lower bound 1.028, the proposed clause *could* fire, so
  "could never fire" holds only for the point value.
- **S1 (should-fix): the sizing rule is not the guide's rule correctly applied, but the cell is
  not under-sized.** For a power cell, `guide/studies.md` "Sizing" asks for the power from the
  declared contrast and the efficiency SD of the statistic actually read.
  `sized_replicates()` → `displacement_probability()` feeds it two inputs:
  - The first-order 1.110, which the PR itself records as an overstatement.
  - The independence variance 1 + 1.235² = 2.525, which is not this paired statistic's variance
    (the arms correlate at 0.9995). It is a loose bound.

  One error is optimistic and the other conservative, and they happen to give 0.960 ≥ 0.95. The
  remediation's 0.88 at (1.073, 2.525) comes from that loose variance, not from a real shortfall.
  The 0.997 check sits in a side assertion that the rule never reads. With the correct inputs,
  the displacement probability at R = 400 / 800 / 1,200 / 1,600 is:

  | inputs | 400 | 800 | 1,200 | 1,600 |
  | --- | --- | --- | --- | --- |
  | measured D 1.073, model paired V 0.473 (an upper bound) | 0.923 | **0.978** | 0.993 | 0.998 |
  | measured D 1.073, measured V 0.0037 | 0.972 | **0.997** | 1.000 | 1.000 |
  | measured D with its 0.027 SE (predictive) | 0.941 | **0.972** | 0.981 | 0.986 |

  Under any correct input, the rule returns **R = 800**: the family already requires 800, since
  R = 400 gives 0.923. So R should not change, and no threshold moves.

  Smallest fix: make `displacement_probability()` read `study.MEASURED_DISPLACEMENT` with the
  model's paired variance, `row["model_variance"]` (0.978 at 800, a bound because V is an upper
  bound). Keep 1.110 only in `test_the_population_reproduces_the_plan_reading`. Drop the
  independence variance and the "under independent arms (a floor)" docstring. Replace the
  module and plan 5.2 sentence "The sizing rule reads the first-order displacement beside the
  independence variance" accordingly. `test_displacement_and_the_control_reach_their_floors`'s
  `model >= displacement_probability(R)` comparison then becomes vacuous; replace it with an
  assertion that 1.110 > `MEASURED_DISPLACEMENT`.
- **S2 (should-fix): state the predictive red probability.** In the module docstring (lines
  65-70), `RED_READING["necessity"]` and plan 5.2 ("its probability with no defect is 0.003"),
  give the measured displacement as 1.073 ± 0.027 (in-sample reading R = 800). Give P(red | no
  defect) as about 0.03 predictive (0.003 at the point value). Say that the interval argument
  excludes the point prediction, not its lower bound 1.03. The strict reading may stay.
  Diagnosing a defect suspect is the declared response, and a 3% false-suspect rate is
  acceptable if it is stated.

## Remediation

| finding | outcome | where | what changed |
| --- | --- | --- | --- |
| n1' (nit) | fixed | b3505bc4e | the design test's module docstring is reflowed to 100 characters |
| S1 | fixed; R = 800 kept by the corrected rule | b3505bc4e, plan 5.2 (uncommitted), pr-body-2 | `displacement_probability()` reads `study.MEASURED_DISPLACEMENT` with `row["model_variance"]` (0.978 at 800, 0.923 at 400, asserted; `test_one_step_less_fails_the_displacement_floor` added). The independence variance and its "(a floor)" docstring are gone. 1.110 is read only in `test_the_population_reproduces_the_plan_reading`; the vacuous comparison is replaced by `row["displacement"] > MEASURED_DISPLACEMENT`. Module docstring, plan 5.2 and the PR body say what the rule reads. `sized_replicates()` still returns 800; n, floor, thresholds and cells unchanged |
| S2 | fixed; strict reading kept, on merit | b3505bc4e, plan 5.2, pr-body-2 | `MEASURED_RATIO` (0.9475 ± 0.0038), `GATE_INSAMPLE_DISPLACEMENT` (1.132), `GATE_INSAMPLE_PAIRED_VARIANCE` and `MEASURED_DISPLACEMENT_SE = 0.027` are recorded; a test rebuilds 1.073 ± 0.027 and the lower bound 1.028 by the delta method. Module docstring, `RED_READING["necessity"]` and plan 5.2 give D = 1.073 ± 0.027 and the predictive P(red, no defect) about 0.03 (0.028; 0.003 at the point), and say the interval argument excludes the point prediction but not its lower bound. Reason for keeping the strict reading: a clause excusing a red whose 99% interval reaches 1.028 would excuse every red reading in about [0.966, 1.0), where a defect that removes a tenth of the displacement (one of ten folds without the perturbation) reads; it would excuse that defect's red with probability 0.41, some 15 times the 0.028 false-suspect rate it saves. A suspect is diagnosed on paired arms with fresh seeds; with no defect found it is a design red rerun under a fresh declaration, never an owner row. `test_a_red_displacement_stays_a_defect_suspect` pins the numbers and the reading's wording; `test_the_predictive_red_probability_is_about_three_percent` and `test_a_red_s_interval_excludes_the_point_prediction_only` pin the rest. Floor unchanged |

Validation: ruff format and check (whole tree) pass; `mypy` passes; the design test 22 passed;
`test_study_provenance` 185 passed; `property_differential -k regime_missing_crossfit` 69 passed;
`docs_impact --worktree --body-file rows/X81/pr-body-2.md` PASS.
