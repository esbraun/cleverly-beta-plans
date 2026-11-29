# X81 PR 2 design review 3: S1 and S2 of review-pr2-2

Scope: study `adaptive-iptw-regime-missing-crossfit`, `git diff 67c4b98df b3505bc4e`, plan 5.2
and `pr-body-2.md`. Only S1 and S2 and what they touched; everything earlier is accepted.

**Verdict: queue after fixes.** 0 blocker, 1 should-fix, 3 nits. No finding moves R, n, the
floor or a cell. The design test passes (22 passed).

## S1: the sizing rule

- **The rule reads the measured displacement with the paired variance: no finding.**
  `displacement_probability()` now calls `displacement_pass_probability(MEASURED_DISPLACEMENT,
  necessity()["model_variance"], R, floor=NECESSITY_THRESHOLD)`, and `passes()` gates on it at
  0.95. Recomputed: 0.9781 at 800 and 0.9230 at 400. The family is 1.000 at 800 and 0.9231 at 400
  (each row 0.9841), so `sized_replicates()` returns 800 for both reasons, as asserted.
  Mutation control: putting 1.110 back in the rule (with the same variance) fails
  `test_the_displacement_and_the_control_reach_their_floors` and
  `test_one_step_less_fails_the_displacement_floor`. The independence variance and its "(a
  floor)" docstring are gone. The module, plan 5.2 and the PR body say what the rule reads.
- **Nit: 1.110 still reaches the sizing rule through the control row.** `necessity()["control_b"]`
  is `displacement / ratio` = 1.110 / 1.235 = 0.899, and `predicted_b()` feeds it to
  `row_probability()` for the control reader, inside `passes()`. So "kept only where the design test
  reproduces this plan's reading" (plan 5.2) is not literally true. The effect is nil: the control
  fails with probability 1.000 at 400 and 800 both at 0.899 and at the consistent bound
  1.073 / 1.235 = 0.869. Also, 0.899 is not a clean lower bound, because 1.110 overstates D. The
  bound that follows from the measured D and the model's upper-bound ratio is 0.869. Either compute
  `control_b` from `MEASURED_DISPLACEMENT`, or say that the control row reads the first-order
  value and why that is harmless.
- The `row["displacement"] > MEASURED_DISPLACEMENT` assertion replaces the vacuous comparison as
  asked. It reads 1.110, and only as a check, which is fine.

## S2: the uncertainty and the strict reading

- **The numbers: no finding.** The delta-method test rebuilds 0.9475 × 1.132 = 1.073, with an SE
  of hypot(0.9475 × 0.0282, 1.132 × 0.0038) = 0.027 and a lower bound of 1.028. The predictive
  P(red | no defect) = 0.0277, and 0.003 at the point value. A red's 99% upper end is 1.065,
  between 1.028 and 1.073. The defect at 0.9 D = 0.966 is excused with probability 0.42 (asserted
  0.41 ± 0.01). Each number was recomputed. Control: with `MEASURED_DISPLACEMENT_SE = 0.010`, the
  predictive test fails.
- **The strict reading is sound and declared before the run: no finding on the choice.**
  `guide/studies.md` "Red cells" makes any red row other than a calibration row a defect suspect,
  and says an unfixed defect never ends as an owner row. The necessity row is not a calibration
  row, so the strict reading is the guide's default, not an extra. It sits in `RED_READING`, and
  the study is not yet registered (`test_the_study_is_declared_and_not_yet_registered`). The
  merit argument holds: a clause would excuse a tenth-displacement defect with probability 0.42,
  to save a false-suspect rate of at most 0.028.
- **Should-fix: say what the "design red" rerun may change.** The module, `RED_READING` and plan
  5.2 say that a suspect with no defect found is "rerun under a fresh declaration that records the
  corrected prediction". "Red cells" allows a rerun under a fresh declaration only for a genuine
  problem ("a test or design bug that makes the cell measure the wrong thing"). Its last bullet
  allows a rerun only when the diagnosis points at a code defect, and the "Never game" bullet
  forbids moving margins or buying replications. As written, the rerun could be a reroll of the
  same design on fresh seeds, a lower floor, or a larger R, and none of those is allowed. Add one
  clause, for example: "the rerun changes the law's perturbation so that the corrected prediction
  clears the 1.0 floor with the declared probability; the floor and R stay fixed, and the same
  declaration is never reread on fresh seeds". Pin that clause in the test.
- **Nit: the wording pin is partial.** `test_a_red_displacement_stays_a_defect_suspect` asserts
  "never a finite-sample red", "about 0.03" and "1.073 +/- 0.027". The test fails when the strict
  reading is flipped. It still passes when "never an owner row" and the paired-arms/fresh-seeds
  sentence are deleted from `RED_READING["necessity"]` (checked in process). Assert those
  substrings too.
- **Nit: the clause saves about 0.025, not 0.028.** Under the predictive N(1.073, 0.037), a share
  of 0.0019 of the reds fall below 0.966, so the clause would not excuse them. "Some fifteen times
  the 0.028 false-suspect rate it saves" would read better as "the at most 0.028 rate it saves",
  in the module, the test docstring and plan 5.2. The conclusion is unchanged.
