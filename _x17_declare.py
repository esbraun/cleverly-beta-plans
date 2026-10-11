WT = "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x17/"


def edit(path, pairs):
    p = WT + path
    s = open(p, encoding="utf-8").read()
    for old, new in pairs:
        assert s.count(old) == 1, (path, old[:70])
        s = s.replace(old, new)
    open(p, "w", encoding="utf-8", newline="\n").write(s)


edit(
    "tests/studies/canonical_ctmle_oat_per_arm.py",
    [
        (
            """per-arm mechanism sits at either declared bound.  The laws keep the projection inside the
bounds, so the expected count is zero, and a nonzero count is reported, not dropped.
\"\"\"
""",
            """per-arm mechanism sits at either declared bound.  The laws keep the projection inside the
bounds, so the expected count is zero, and a nonzero count is reported, not dropped.

**The applied revert.**  The first declaration published under ``gated``, with
:data:`REVERT_CELLS` as the cells that the flag
:data:`~cleverly.estimators.ctmle.OAT_PER_ARM_INFERENTIAL` reads.  The gated run at
``ad722652`` read them red: standard errors 8 to 24 percent too small, flat in ``n``, while the
oracle-design cells were calibrated and R ``drtmle`` agreed to ``1e-8``.  The diagnosis found no
defect in the code.  Condition (v) of Theorem 1 (preprint Appendix F, the remainder ``R24``)
fails for an estimated outcome regression, so the curve omits a first-order generated-design
term (``tests/diagnostics/x17_generated_design/``).  The flag is now ``False``, and every per-arm
fit withholds its interval.  Each cell still reads ``plugin_std_error`` and
``plugin_interval`` through :func:`~tests.studies.evidence.schema.reported_inference`, so it
measures the withheld diagnostic with the same arithmetic.

**This declaration** publishes under ``reporting``, and :data:`RED_CELL_OWNER`, F19, owns every
red cell.  Three things changed, and no seed, budget, law or margin did:

* the policy, from ``gated`` to ``reporting``;
* the joint cell.  The withheld status builds no band, so
  :func:`~tests.studies.ctmle_oat_per_arm_properties.fit_joint` sets the flag inside the study
  only, for that one fit.  The cell then measures the band the per-arm design would build from
  its stacked curves, which is what it measured before;
* ``calibration_efficiency_ratio=False``.  The estimator is superefficient by design, so the
  calibration cells claim no ratio against the efficient bound.  The first declaration left the
  default, and the shared claims reader then asked for an efficiency band that the study never
  declared.  The noise control still scales by :data:`~tests.studies.ctmle_oat_per_arm_properties.CURVE_SD`.

**The declared reading** of the re-run.  The primary and R phases reuse the gated run's cache;
replicates 0, 1, 399 and 799 of both scenarios refit at this declaration to the cached rows bit
for bit, and the R runner is unchanged.  So :data:`EXPECTED_RED` is the gated run's red set.
None of its rows is a finite-sample red in the sense of the red-row rule: the 99% interval of
each red SE ratio excludes 1.  Each is the measured deficit of the term that F19 holds, and the
interval it would have supported is withheld, so no unfixed defect ends as an owner row.  A
re-run whose red set differs from :data:`EXPECTED_RED` is a defect suspect, and it is diagnosed
before anything is published.
\"\"\"
""",
        ),
        (
            """#: The revert flag's cells, declared before the run.  If one of them is red and no defect is
#: found, the post-run commit sets ``OAT_PER_ARM_INFERENTIAL`` to ``False`` and the study
#: publishes under ``reporting``.  The primary coverage of every estimand of both scenarios
#: belongs to the list as well; :data:`REVERT_PRIMARY` names it.""",
            """#: The revert flag's cells, declared before the first run.  They were red with no defect, so
#: ``OAT_PER_ARM_INFERENTIAL`` is ``False`` and the study publishes under ``reporting``.  The
#: primary coverage of every estimand of both scenarios belongs to the list as well;
#: :data:`REVERT_PRIMARY` names it.""",
        ),
        (
            """#: The owner of a red cell that reveals no defect, declared before the run.  The orchestrator
#: assigns its roadmap ID.
RED_CELL_OWNER = (
    "finite-sample limits of the per-arm outcome-adaptive C-TMLE: the listed red cells of "
    "ctmle-oat-per-arm"
)
""",
            """#: The owner of every red cell, by its ``id`` in the roadmap's "Red-cell owners" table: F19, the
#: generated-design term of the per-arm design.
RED_CELL_OWNER = "F19"

#: The red rows this declaration expects, the gated run's red set.  Truth rows are
#: ``implementation/scenario/estimand``; property rows are ``family/cell``.  Every other row is
#: expected green, including all 16 paired rows.
EXPECTED_RED_TRUTH: tuple[str, ...] = tuple(
    f"{implementation}/{scenario}/{estimand}"
    for implementation in (IMPLEMENTATION, REFERENCE)
    for scenario, estimands in (
        ("binary_active", BINARY_ESTIMANDS),
        ("three_arm_active", THREE_ARM_ESTIMANDS),
    )
    for estimand in estimands
    if estimand != "ey[0]"
)
EXPECTED_RED_PROPERTIES: tuple[str, ...] = (
    "interval_calibration/binary_active__correctly_specified",
    "interval_calibration/three_arm_active__correctly_specified",
    "interval_calibration/binary_weighted__correctly_specified",
    "interval_calibration/binary_repeats__correctly_specified",
    "generated_design/binary_active__estimated",
    "generated_design/three_arm_active__estimated",
    "root_n_and_efficiency/n_500",
    "root_n_and_efficiency/n_2000",
    "root_n_and_efficiency/n_8000",
    "type_i_error/sharp_null",
    "simultaneous_coverage/three_arm_active__simultaneous_band",
)
EXPECTED_RED = EXPECTED_RED_TRUTH + EXPECTED_RED_PROPERTIES
""",
        ),
        (
            """    property_cells=PROPERTY_CELLS,
    publication_policy="gated",
)""",
            """    property_cells=PROPERTY_CELLS,
    publication_policy="reporting",
    calibration_efficiency_ratio=False,
)""",
        ),
        (
            """    "revert_cells": [f"{family}/{cell}" for family, cell in REVERT_CELLS] + [REVERT_PRIMARY],
}""",
            """    "revert_cells": [f"{family}/{cell}" for family, cell in REVERT_CELLS] + [REVERT_PRIMARY],
    "revert_applied": (
        "the gated run at ad722652 read the revert cells red with no code defect: condition (v) "
        "of Theorem 1 fails for an estimated outcome regression. OAT_PER_ARM_INFERENTIAL is "
        "False, and this declaration publishes under reporting with F19 as the owner"
    ),
    "expected_red": list(EXPECTED_RED),
}""",
        ),
        (
            """    "simultaneous_intervals": False,
    "g_bounds": list(laws.G_BOUNDS),""",
            """    "simultaneous_intervals": False,
    "joint_cell": (
        "fitted with OAT_PER_ARM_INFERENTIAL set inside the study only, for that one fit, so it "
        "measures the band the per-arm design would build from its stacked curves; the shipped "
        "fit withholds the band"
    ),
    "calibration_efficiency_ratio": (
        "False: the estimator is superefficient, so no calibration cell claims a ratio against "
        "the efficient bound"
    ),
    "cache": (
        "the primary Python and R phases reuse the gated run's phase; replicates 0, 1, 399 and "
        "799 of both scenarios refit at this declaration to the cached rows bit for bit"
    ),
    "g_bounds": list(laws.G_BOUNDS),""",
        ),
    ],
)

edit(
    "tests/studies/ctmle_oat_per_arm_properties.py",
    [
        (
            """``simultaneous_coverage``  the default band over the three arm means and two contrasts of
                           the three-arm law, and its pointwise control""",
            """``simultaneous_coverage``  the default band over the three arm means and two contrasts of
                           the three-arm law, and its pointwise control.  The shipped fit
                           withholds the band, so :func:`fit_joint` sets the revert flag
                           for that one fit, inside the study only""",
        ),
        (
            """def fit_joint(frame: pd.DataFrame) -> Any:
    \"\"\"The joint cell's fit: the three-arm law, cross-fitted, with the default band on.\"\"\"
    return (
        CTMLE(""",
            """@contextmanager
def _revert_undone() -> Iterator[None]:
    \"\"\"Set :data:`~cleverly.estimators.ctmle.OAT_PER_ARM_INFERENTIAL` for one fit, then restore it.\"\"\"
    saved = ctmle_module.OAT_PER_ARM_INFERENTIAL
    ctmle_module.OAT_PER_ARM_INFERENTIAL = True  # type: ignore[misc]
    try:
        yield
    finally:
        ctmle_module.OAT_PER_ARM_INFERENTIAL = saved  # type: ignore[misc]


def fit_joint(frame: pd.DataFrame) -> Any:
    \"\"\"The joint cell's fit: the three-arm law, cross-fitted, with the default band on.

    The shipped per-arm fit withholds its interval and builds no band, because the revert flag
    is ``False``.  This fit sets the flag for its own duration only, so the cell measures the
    band the per-arm design would build from its stacked curves.  The point estimates and the
    curves do not read the flag.
    \"\"\"
    with _revert_undone():
        return _fit_joint(frame)


def _fit_joint(frame: pd.DataFrame) -> Any:
    return (
        CTMLE(""",
        ),
        (
            """from collections.abc import Callable
from typing import Any
""",
            """from collections.abc import Callable, Iterator
from contextlib import contextmanager
from typing import Any
""",
        ),
        (
            """from cleverly.estimators import CTMLE
""",
            """from cleverly.estimators import CTMLE
from cleverly.estimators import ctmle as ctmle_module
""",
        ),
    ],
)

edit(
    "tests/unit/test_ctmle_oat_per_arm_study_design.py",
    [
        (
            """    assert record.publication_policy == "gated"
""",
            """    assert record.publication_policy == "reporting"
    assert record.calibration_efficiency_ratio is False
    assert study.RED_CELL_OWNER == "F19"
""",
        ),
        (
            """    # The study's revert cells were red, so the declared revert is applied.
    assert ctmle_module.OAT_PER_ARM_INFERENTIAL is False
""",
            """    # The study's revert cells were red, so the declared revert is applied.
    assert ctmle_module.OAT_PER_ARM_INFERENTIAL is False


def test_the_expected_red_rows_are_declared_rows() -> None:
    \"\"\"Each expected red row is a row the run publishes, and no oracle-design cell is in it.\"\"\"
    declared = {f"{cell.property}/{cell.cell}" for cell in properties.declared_cells()}
    assert set(study.EXPECTED_RED_PROPERTIES) <= declared
    assert not any("oracle_design" in row for row in study.EXPECTED_RED_PROPERTIES)
    assert all(cell.role == "positive" for cell in properties.declared_cells()
               if f"{cell.property}/{cell.cell}" in study.EXPECTED_RED_PROPERTIES)
    truth = {
        f"{implementation}/{scenario}/{estimand}"
        for implementation in (study.IMPLEMENTATION, study.REFERENCE)
        for scenario, estimands in study.STUDY.scenarios.items()
        for estimand in estimands
    }
    assert set(study.EXPECTED_RED_TRUTH) <= truth
    assert len(study.EXPECTED_RED_TRUTH) == len(truth) - 2


def test_the_joint_fit_builds_the_band_and_leaves_the_flag_unset() -> None:
    \"\"\"Option (A): the joint cell sets the flag for its own fit and restores it.\"\"\"
    frame, _ = laws.THREE_ARM_ACTIVE.sample(400, 5)
    result = properties.fit_joint(frame)
    assert result.inference_status == "influence_curve"
    assert result.simultaneous is not None
    assert ctmle_module.OAT_PER_ARM_INFERENTIAL is False
    # The control: the same fit without the context withholds and builds no band.
    withheld = properties._fit_joint(frame)
    assert withheld.inference_status == "generated_design_plugin"
    assert withheld.simultaneous is None
    assert withheld["ey[1]"].psi == result["ey[1]"].psi
""",
        ),
    ],
)
print("ok")
