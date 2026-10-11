from pathlib import Path

ROOT = Path("C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x12")
DIAG = "https://github.com/esbraun/cleverly-tmle/tree/main/tests/diagnostics/longitudinal_mtp_categorical_efficiency"
READING = "https://github.com/esbraun/cleverly-tmle/blob/main/tests/unit/test_longitudinal_mtp_reading.py"


def edit(path, pairs):
    p = ROOT / path
    s = p.read_bytes().decode("utf-8")
    for old, new in pairs:
        assert old in s, (path, old[:70])
        s = s.replace(old, new, 1)
    p.write_bytes(s.encode("utf-8"))


def replace_line(path, prefix, new):
    p = ROOT / path
    s = p.read_bytes().decode("utf-8")
    i = s.index(prefix)
    j = s.index("\n", i)
    p.write_bytes((s[:i] + new + s[j:]).encode("utf-8"))


edit("tests/studies/evidence/red_cells.py", [(
'''            "interval_calibration/categorical_mtp__correctly_specified",
            "crossfit_overfitting/cross_fitted_mtp_ltmle",
            "crossfit_overfitting/in_sample_control",
        ),''',
'''            "interval_calibration/categorical_mtp__correctly_specified",
        ),''')])

CELL_READING = (
    "The in-sample fit reads a reported efficiency ratio of 1.103 at n = 2,000 and 1.023 at "
    "n = 8,000, and the five-fold fit 1.389 and 1.048, on 300 fresh draws per size. The excess "
    "falls about four times as n grows four times, which is the order of the cost of estimating "
    "sparse cell probabilities. A wrong bound or an inefficient curve would keep its excess"
)

edit("docs/roadmap.md", [(
"""The `mtp-longitudinal-limits` owner holds two cells of the longitudinal modified-treatment-policy
study whose diagnosis finds no defect: a finite-sample calibration cell and a control whose
interval reaches its ceiling.""",
"""The `mtp-longitudinal-limits` owner holds one cell of the longitudinal modified-treatment-policy
study whose diagnosis finds no defect: a finite-sample calibration cell.""")])
replace_line("docs/roadmap.md", "| `mtp-longitudinal-limits` |",
    "| `mtp-longitudinal-limits` | the `interval_calibration/categorical_mtp__correctly_specified` cell of `longitudinal-mtp` | "
    "reading `finite-sample, sparse cells`: the efficiency ratios read 1.120 and 1.098 against a band of 0.9 to 1.1, and coverage 0.9435 and the SE ratio pass. "
    "The cell fits saturated cell probabilities for the six-level mechanism. A diagnostic refitted it on fresh draws. "
    + CELL_READING +
    f" ([`tests/diagnostics/longitudinal_mtp_categorical_efficiency/`]({DIAG}), [`tests/unit/test_longitudinal_mtp_reading.py`]({READING})). "
    "The cell read the same in runs 2 and 3. The owner closes when a re-declared cell, with its size declared before its run, passes. "
    "Until then the cell stays published red under `reporting` |")

PAGE = "docs/technical-reference/method-evidence/longitudinal-modified-treatment-policies.md"
edit(PAGE, [
("""Two property cells fail their own rule. The diagnosis finds no defect in the estimator. The
cross-fitted tree arm passes its own rule, but its family's joint clause fails with the control,
so the ledger counts three red cells. The table gives each reading. The owner row
`mtp-longitudinal-limits` holds all three.

| cell | measured | reading |
| --- | --- | --- |
| `interval_calibration/categorical_mtp__correctly_specified` | efficiency ratios 1.12 and 1.10 against a band of 0.9 to 1.1; coverage 0.9435 | finite-sample: with saturated learners the ratio falls from 1.07 at n = 2,000 to 1.02 at n = 8,000 |
| `crossfit_overfitting/in_sample_control` | SE ratio 0.741, 99% interval ending at 0.754 against a ceiling of 0.75; paired coverage gain 0.116 to 0.136 against a floor of 0.15 | control underpowered by design: the gain misses its floor at its point estimate, 0.126, so no budget passes it. The in-sample trees fit every outcome exactly, so the control's standard error is the spread of the plug-in at the shifted dose |

The categorical cell's outcome regression is a logistic GLM, and the six-level law has a linear
probability, so the outcome regression is not exactly specified. The mechanism is the law's own,
so the fit is consistent through the mechanism.

A fully grown tree cannot learn the dose hazard of the overfitting pair. A probe on one draw gave
infinite ratios in the cross-fitted arm. The in-sample control's standard error was 0.0211 with
the learned hazard and with the oracle, because the control multiplies the ratio by zero
residuals.

The study was declared `gated`. By the red-cell rule it moved to `reporting` before a repeat run
with no other change, and the repeat reproduced every artifact. The routing commit before the
repeat named the control alone. The cross-fitted arm joined the owner after the repeat, because
the routing read `passed` and not `property_passed`.""",
f"""One property cell fails its own rule, and the diagnosis finds no defect. The owner row
`mtp-longitudinal-limits` holds it.

| cell | measured | reading |
| --- | --- | --- |
| `interval_calibration/categorical_mtp__correctly_specified` | efficiency ratios 1.120 and 1.098 against a band of 0.9 to 1.1; coverage 0.9435; SE ratio 0.980 | finite-sample, sparse cells |

The cell fits saturated cell probabilities for the six-level mechanism. Its outcome regression
is a logistic GLM, and the law has a linear probability, so the outcome regression is not exactly
specified. A diagnostic refitted the cell on fresh draws
([`tests/diagnostics/longitudinal_mtp_categorical_efficiency/`]({DIAG})).

| fit | reported efficiency ratio, n = 2,000 | the same, n = 8,000 |
| --- | ---: | ---: |
| in sample, as declared | 1.103 | 1.023 |
| five folds | 1.389 | 1.048 |

The excess falls about four times as $n$ grows four times. That is the order of the cost of
estimating sparse cell probabilities. A wrong bound or an inefficient curve would keep its excess
as $n$ grows. The cell read the same in runs 2 and 3.

**The overfitting pair.** Run 2 published the pair red. A single fully grown tree returns one
training outcome at a shifted dose, so the in-sample curve kept the outcome noise, and the
control could not reach its margins. Run 3 fits an interpolating extra-trees ensemble in both
arms, with the margins unchanged. The control reads an SE ratio of 0.675 and the cross-fitted arm
1.166, and the pair passes. The pre-run probe and the design screen are in
`tests/diagnostics/longitudinal_mtp_overfit_design/`.

The study was declared `gated`. By the red-cell rule it moved to `reporting` before a repeat run
of run 2. Run 3 kept the categorical cell's declared route."""),
("""| three property cells are red under `reporting` | a finite-sample categorical calibration cell, and the cross-fit tree pair whose control sits near its ceiling. The `mtp-longitudinal-limits` owner holds them |""",
"""| one property cell is red under `reporting` | a finite-sample categorical calibration cell with sparse cells. The `mtp-longitudinal-limits` owner holds it |"""),
])

edit("docs/technical-reference/method-evidence/validation-grid.md", [(
"""[37/40 cells pass: double robustness, the root-n ladder, exact-EIF efficiency and calibration of continuous, classifier-route, vector, randomized, survival and working-model cells, null, power, targeting, the declared inverse and a simultaneous band; the categorical calibration cell is red as a finite-sample limit and the cross-fit tree pair is red because its control reaches its ceiling, both under `reporting`]""",
"""[39/40 cells pass: double robustness, the root-n ladder, exact-EIF efficiency and calibration of continuous, classifier-route, vector, randomized, survival and working-model cells, null, power, targeting, the declared inverse, the cross-fit overfitting pair and a simultaneous band; the categorical calibration cell is red as a finite-sample limit under `reporting`]""")])

edit("tests/studies/canonical_longitudinal_mtp.py", [(
'''keeps its declared route: ``reporting``, owner ``mtp-longitudinal-limits``.  Nothing from run 2
of the pair is reused.
"""''',
'''keeps its declared route: ``reporting``, owner ``mtp-longitudinal-limits``.  Nothing from run 2
of the pair is reused.

**Run 3.**  The run (HEAD ``64076439``) passed 44 of 44 truth and 22 of 22 paired tests, and 39
of 40 property cells.  The pair passes: the control reads 0.675 (99% interval to 0.688), the
cross-fitted arm 1.166 (to 1.188), and the coverage gain 0.316 to 0.341.  Every other artifact
reproduced run 2 byte for byte.  The red cell is the categorical calibration cell, as in run 2,
on its efficiency ratios.  The diagnostic ``tests/diagnostics/
longitudinal_mtp_categorical_efficiency`` refitted it on 300 fresh draws per size.  The reported
efficiency ratio falls from 1.103 at n = 2,000 to 1.023 at n = 8,000 in sample, and from 1.389
to 1.048 at five folds.  So the excess is a finite-sample cost of the sparse saturated cells, and
the cell stays under ``reporting`` with its declared owner.
"""''')])
