from pathlib import Path

ROOT = Path("C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x12")


def edit(path, pairs):
    p = ROOT / path
    s = p.read_bytes().decode("utf-8")
    for old, new in pairs:
        assert old in s, (path, old[:70])
        s = s.replace(old, new, 1)
    p.write_bytes(s.encode("utf-8"))


edit("docs/technical-reference/method-evidence/longitudinal-modified-treatment-policies.md", [
("""Two property cells fail their own rule, and the diagnosis finds no defect in either. The
cross-fitted tree arm passes its own rule, but its family's joint clause fails with the control,
so the ledger counts three red cells. The table gives each reading. The owner row
`mtp-longitudinal-limits` holds all three.""",
"""Two property cells fail their own rule. The diagnosis finds no defect in the estimator. The
cross-fitted tree arm passes its own rule, but its family's joint clause fails with the control,
so the ledger counts three red cells. The table gives each reading. The owner row
`mtp-longitudinal-limits` holds all three."""),
("""| `crossfit_overfitting/in_sample_control` | SE ratio 0.741, 99% interval ending at 0.754 against a ceiling of 0.75 | the control is anti-conservative as designed, far from the cross-fitted arm (1.167), but its interval reaches its ceiling at this law and budget |""",
"""| `crossfit_overfitting/in_sample_control` | SE ratio 0.741, 99% interval ending at 0.754 against a ceiling of 0.75; paired coverage gain 0.116 to 0.136 against a floor of 0.15 | control underpowered by design: the gain misses its floor at its point estimate, 0.126, so no budget passes it. The in-sample trees fit every outcome exactly, so the control's standard error is the spread of the plug-in at the shifted dose |"""),
("""The study was declared `gated`. By the red-cell rule it moved to `reporting` before a repeat run
with no other change, and the repeat reproduced every artifact.""",
"""The categorical cell's outcome regression is a logistic GLM, and the six-level law has a linear
probability. The saturated mechanism makes the declared fit equal the saturated fit. Their
difference, multiplied by the square root of n, is below 2e-9 in a review probe. So the misfit
does not move the estimate.

A fully grown tree cannot learn the dose hazard of the overfitting pair. A probe on one draw gave
infinite ratios in the cross-fitted arm. The in-sample control's standard error was 0.0211 with
the learned hazard and with the oracle, because the control multiplies the ratio by zero
residuals.

The study was declared `gated`. By the red-cell rule it moved to `reporting` before a repeat run
with no other change, and the repeat reproduced every artifact. The routing commit before the
repeat named the control alone. The cross-fitted arm joined the owner after the repeat, because
the routing read `passed` and not `property_passed`."""),
])

edit("tests/studies/canonical_longitudinal_mtp.py", [(
"""- ``crossfit_overfitting/in_sample_control``: the in-sample trees report standard errors 26%
  below the spread (SE ratio 0.741, 99% interval ending at 0.754) against a ceiling of 0.75.  The
  control shows the overfitting it exists to show, far from the cross-fitted arm (1.167), but its
  interval reaches past the declared ceiling at this law and budget.""",
"""- ``crossfit_overfitting/in_sample_control``: the in-sample trees report standard errors 26%
  below the spread (SE ratio 0.741, 99% interval ending at 0.754) against a ceiling of 0.75, and
  the paired coverage gain reads 0.116 to 0.136 against a floor of 0.15.  The gain misses at its
  point estimate, 0.126, so the control is underpowered by design, not by budget.  The in-sample
  trees fit every outcome exactly, so the control's standard error is the spread of the plug-in
  at the shifted dose, and the dose model does not enter it.""")])

edit("docs/roadmap.md", [(
"""Reading `control near its ceiling` for the in-sample trees: the SE ratio is 0.741, with a 99% interval ending at 0.754 against a ceiling of 0.75, while the cross-fitted arm reads 1.167 ([`tests/unit/test_longitudinal_mtp_reading.py`](https://github.com/esbraun/cleverly-tmle/blob/main/tests/unit/test_longitudinal_mtp_reading.py)). The owner closes when re-declared cells, with their sizes or control laws declared before their run, pass |""",
"""Reading `control underpowered by design` for the overfitting pair: the in-sample SE ratio is 0.741, with a 99% interval ending at 0.754 against a ceiling of 0.75, and the paired coverage gain is 0.116 to 0.136 against a floor of 0.15. The gain misses at its point estimate, 0.126, so no budget passes it. The in-sample trees fit every outcome exactly, so the control's standard error is the spread of the plug-in at the shifted dose, and the dose model does not enter it. The cross-fitted arm reads 1.167 and passes its own rule ([`tests/unit/test_longitudinal_mtp_reading.py`](https://github.com/esbraun/cleverly-tmle/blob/main/tests/unit/test_longitudinal_mtp_reading.py)). Re-declare the pair's control design before any regeneration of the study. The owner closes when re-declared cells, with their sizes or control designs declared before their run, pass |""")])

edit("tests/unit/test_longitudinal_mtp_reading.py", [
('''def test_the_in_sample_control_sits_at_its_ceiling() -> None:
    """The control is anti-conservative, as it must be, but its interval reaches the ceiling."""
    summary = _summary()
    control = summary.loc[("crossfit_overfitting", "in_sample_control")]
    positive = summary.loc[("crossfit_overfitting", "cross_fitted_mtp_ltmle")]
    assert float(control["se_ratio"]) < OVERFIT_SE_CONTROL_CEILING
    assert float(control["se_ratio_ci_upper"]) > OVERFIT_SE_CONTROL_CEILING
''',
'''def test_the_in_sample_control_is_underpowered_by_design() -> None:
    """The control's interval reaches its ceiling, and the coverage gain misses at its point.

    A gain whose whole interval sits below its floor fails at any budget, so the reading is a
    design that cannot discriminate and not a budget that is too small.
    """
    summary = _summary()
    control = summary.loc[("crossfit_overfitting", "in_sample_control")]
    positive = summary.loc[("crossfit_overfitting", "cross_fitted_mtp_ltmle")]
    assert float(control["se_ratio"]) < OVERFIT_SE_CONTROL_CEILING
    assert float(control["se_ratio_ci_upper"]) > OVERFIT_SE_CONTROL_CEILING
    assert float(control["coverage_gain_ci_upper"]) < OVERFIT_COVERAGE_GAIN
    assert float(positive["coverage"]) - float(control["coverage"]) < OVERFIT_COVERAGE_GAIN
'''),
("from tests.studies.evidence.property_verdicts import OVERFIT_SE_CONTROL_CEILING",
 "from tests.studies.evidence.property_verdicts import (\n    OVERFIT_COVERAGE_GAIN,\n    OVERFIT_SE_CONTROL_CEILING,\n)"),
])
