from pathlib import Path

p = Path("tests/studies/multi_arm_mar_drtmle_properties.py")
s = p.read_text(encoding="utf-8")


def rep(old, new):
    global s
    assert s.count(old) == 1, old
    s = s.replace(old, new)


rep(
    "from tests.studies.evidence.properties import control_row, replicate_row\n",
    "from tests.studies.evidence.properties import PropertyCell, control_row, replicate_row\n",
)
rep(
    "from tests.studies.evidence.simultaneous import joint_coverage_rows\n",
    "from tests.studies.evidence.simultaneous import joint_coverage_rows, joint_property_cells\n",
)
rep(
    '''def generate_property_rows(*, n_jobs: int = STUDY_JOBS) -> pd.DataFrame:''',
    '''@dataclasses.dataclass(frozen=True)
class CellLaw:
    """The law a declared cell samples from, read back by the truth-binding check.

    Parameters
    ----------
    name : str
        The law's name, unique per sampling law.
    values : dict of str to float
        The truth of each estimand a cell of this law publishes.
    """

    name: str
    values: dict[str, float]

    def truth(self) -> dict[str, float]:
        """The truth of each estimand, on the scale the rows publish."""
        return dict(self.values)


#: The statistic a correction-necessity row publishes, against the zero of a solved score.
NECESSITY_ESTIMAND = "max_extra_score"
_L3 = CellLaw(LAW.scenario, {**TRUTHS, NECESSITY_ESTIMAND: 0.0})
_NULL = CellLaw(NULL_LAW.scenario, dict(NULL_TRUTHS))


def _no_learner() -> None:
    return None


def _cell(
    property_name: str,
    cell: str,
    law: CellLaw,
    n: int,
    replicates: int,
    seed: int,
    role: str,
    estimand: str,
) -> PropertyCell:
    return PropertyCell(
        property=property_name,
        cell=cell,
        dgp=law,
        outcome_learner=_no_learner,
        treatment_learner=_no_learner,
        n=n,
        replicates=replicates,
        seed=seed,
        role=role,
        estimand=estimand,
    )


def declared_cells() -> tuple[PropertyCell, ...]:
    """Every ``(property, cell)`` pair the replication rows publish, with the law it samples.

    ``tests/unit/test_method_evidence.py`` reads every committed truth back against these
    laws. The derived calibration controls and the joint pair are here too, because they
    reach the replication file. The ``root_n_rate`` rows do not: the summary derives them.
    ``tests/unit/test_drtmle_missing_multi_arm_study.py`` checks, before any run, that this
    tuple is exactly what :func:`_fit_replication` and :func:`calibration_controls` publish.

    Returns
    -------
    tuple of PropertyCell
        One entry per published pair, with its role, estimand and stream root.
    """
    out: list[PropertyCell] = []
    for property_name, cell, n, replicates, configuration in _specs():
        seed = stream_seed(STUDY, "property_sample", property_name, cell, 0)
        if property_name == "corrected_mar_inference":
            role = "control" if configuration == "both_wrong" else "positive"
            out += [
                _cell(property_name, f"{prefix}__{cell}", _L3, n, replicates, seed, role, name)
                for prefix, name in CONTRASTS.items()
            ]
        elif property_name == "interval_calibration":
            out += [
                _cell(property_name, cell, _L3, n, replicates, seed, "positive", TARGET),
                *(
                    _cell(property_name, f"ate__{kind}", _L3, n, replicates, seed, "control", TARGET)
                    for kind in ("shrunken_se_control", "noise_control")
                ),
                *joint_property_cells(JOINT_LABEL, n=n, replicates=replicates, seed=seed),
            ]
        elif property_name == "correction_necessity":
            out += [
                _cell(
                    property_name,
                    f"{cell}__{kind}",
                    _L3,
                    n,
                    replicates,
                    seed,
                    role,
                    NECESSITY_ESTIMAND,
                )
                for kind, role in (("closed_score", "positive"), ("initial_score_control", "control"))
            ]
        elif property_name == "type_i_error":
            out.append(
                _cell(property_name, cell, _NULL, n, replicates, seed, "positive", TEST_TARGET)
            )
        else:
            target = TEST_TARGET if property_name == "power" else TARGET
            role = "control" if n == min(RATE_SIZES) and property_name != "power" else "positive"
            out.append(_cell(property_name, cell, _L3, n, replicates, seed, role, target))
    return tuple(out)


def generate_property_rows(*, n_jobs: int = STUDY_JOBS) -> pd.DataFrame:''',
)
p.write_text(s, encoding="utf-8", newline="\n")

Path("tests/unit/test_drtmle_missing_multi_arm_study.py").write_text(
    '''"""Before any run: the multi-arm missing-outcome study publishes exactly what it declares.

``test_method_evidence.py`` binds every committed property truth to the law of the declared
cell that names it, and it fails when the two cell sets differ. That check can only run on
committed artifacts. This module runs it before the run, on one replication per declared
spec at a small size, so a mismatch costs seconds rather than a regeneration.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from tests.studies import multi_arm_mar_drtmle_properties as props


def _published() -> pd.DataFrame:
    rows = []
    for (payload,) in props._payloads(budget=1):
        property_name, cell, replicate, n, _, seed, configuration = payload
        # Cell names do not depend on n; the ladder's smallest rung keeps its size, because
        # its role is read off it.
        small = n if n == min(props.RATE_SIZES) else 300
        rows += props._fit_replication(
            (property_name, cell, replicate, small, 1, seed, configuration)
        )
    frame = pd.DataFrame(rows)
    controls = props.calibration_controls(
        frame,
        props.STUDY,
        labels=("ate",),
        efficiency_bounds={"ate": props.EFFICIENCY_SD},
        calibration_n=props.CALIBRATION_N,
        shrunken_se_factor=props.SHRUNKEN_SE_FACTOR,
        critical=props.CRITICAL,
    )
    return pd.concat([frame, controls], ignore_index=True)


def test_the_declared_cells_are_exactly_the_published_ones() -> None:
    published = _published()
    declared = {(cell.property, cell.cell): cell for cell in props.declared_cells()}
    pairs = set(zip(published["property"], published["cell"], strict=True))
    assert pairs == set(declared), sorted(pairs ^ set(declared))
    for (family, name), cell in declared.items():
        rows = published.loc[(published["property"] == family) & (published["cell"] == name)]
        assert set(rows["role"]) == {cell.role}, (family, name)
        np.testing.assert_allclose(
            rows["truth"].to_numpy(dtype=float),
            float(cell.dgp.truth()[cell.estimand]),
            rtol=1e-12,
            atol=0.0,
            err_msg=f"{family}/{name}",
        )


def test_the_declared_cells_cover_every_registered_summary_cell() -> None:
    """Every summary cell but the two derived rate rows comes from a declared cell."""
    declared = {(cell.property, cell.cell) for cell in props.declared_cells()}
    registered = {
        (family, cell)
        for family, cells in props.STUDY.property_cells.items()
        for cell in cells
        if family != "root_n_rate"
    }
    assert registered == declared


def test_no_two_families_share_a_law_and_a_seed() -> None:
    by_stream: dict[tuple[str, int], set[str]] = {}
    for cell in props.declared_cells():
        by_stream.setdefault((cell.dgp.name, cell.seed), set()).add(cell.property)
    assert all(len(families) == 1 for families in by_stream.values()), by_stream
''',
    encoding="utf-8",
    newline="\n",
)

p = Path("tests/studies/default_bands.py")
s = p.read_text(encoding="utf-8")
rep(
    """measures it across baseline strata.  This study measures the band of every other shipped
shape that publishes one.""",
    """measures it across baseline strata.  The multi-arm missing-outcome DR-TMLE study measures
its own three-arm band in the same way.  This study measures the band of every other shipped
shape that publishes one.""",
)
p.write_text(s, encoding="utf-8", newline="\n")
