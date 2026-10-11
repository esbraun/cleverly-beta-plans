WT = "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x17/"


def edit(path, pairs):
    p = WT + path
    s = open(p, encoding="utf-8").read()
    for old, new in pairs:
        assert s.count(old) == 1, (path, old[:70])
        s = s.replace(old, new)
    open(p, "w", encoding="utf-8", newline="\n").write(s)


edit(
    "tests/studies/ctmle_oat_per_arm_properties.py",
    [
        (
            """CALIBRATION_N = 2_000
CALIBRATION_REPLICATES = 1_000
REPEATS_REPLICATES = 800
""",
            """CALIBRATION_N = 2_000
#: Every positive calibration cell's budget.  The SE-ratio rule needs the 99% bootstrap interval
#: inside (0.93, 1.07), and a perfectly calibrated cell passes it with probability 0.39 at
#: R = 1,000 and 0.14 at R = 800.  At R = 2,000 it passes with probability 0.935, above the 0.90
#: floor of the sizing rule, so the weighted and repeated-split cells take it too.
CALIBRATION_REPLICATES = 2_000
REPEATS_REPLICATES = 2_000
""",
        )
    ],
)

edit(
    "tests/studies/canonical_ctmle_oat_per_arm.py",
    [
        (
            """        "single-process timing of a 20-replicate smoke: about 1.8 CPU-hours for the property "
        "study (0.94 for the four generated-design cells), 0.06 for the primary Python \"""",
            """        "single-process timing of a 20-replicate smoke: about 2.2 CPU-hours for the property "
        "study (0.94 for the four generated-design cells, 0.75 for the four calibration cells "
        "at R = 2,000), 0.06 for the primary Python \"""",
        )
    ],
)

edit(
    "tests/unit/test_ctmle_oat_per_arm_study_design.py",
    [
        (
            """    ) == (
        2_000,
        1_000,
        800,
        1_000,""",
            """    ) == (
        2_000,
        2_000,
        2_000,
        1_000,""",
        ),
        (
            '''def test_the_robustness_control_can_fail() -> None:''',
            '''@pytest.mark.parametrize(
    "cell",
    [
        cell
        for cell in properties.cells()
        if cell.role == "positive"
        and cell.property in ("interval_calibration", "generated_design")
    ],
    ids=lambda cell: cell.cell,
)
def test_each_calibration_cell_is_sized_for_its_pass_probability(cell: Any) -> None:
    """A perfectly calibrated cell passes the calibration rule with probability at least 0.90.

    The rule needs the 99% bootstrap interval of the SE ratio inside (0.93, 1.07) and the
    coverage interval inside (0.92, 0.98).  The generated-design pair answers to the same rule.
    """
    margins = Margins()
    probability = calibration_pass_probability(
        cell.replicates,
        true_se_ratio=1.0,
        confidence_level=margins.confidence_level,
        se_band=margins.calibration_se_ratio,
        coverage_band=margins.calibration_coverage,
    )
    assert probability >= 0.90, (cell.cell, cell.replicates, probability)


def test_the_robustness_control_can_fail() -> None:''',
        ),
        (
            """from tests.studies import canonical_ctmle_oat_per_arm as study
""",
            """from tests.studies import canonical_ctmle_oat_per_arm as study
from tests.studies.canonical_full_refit_bootstrap import calibration_pass_probability
""",
        ),
        (
            """import math
""",
            """import math
from typing import Any
""",
        ),
    ],
)
print("ok")
