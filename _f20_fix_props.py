p = "tests/studies/mar_attributable_properties.py"
s = open(p, encoding="utf-8", newline="").read()


def swap(old: str, new: str) -> None:
    global s
    assert s.count(old) == 1, old[:80]
    s = s.replace(old, new)


swap(
    """    BINARY,
    BINARY_CV,
    EFFICIENCY_SD,
    NAMES,
    STUDY,
    THREE_ARM,
    TRUTHS,""",
    """    BINARY,
    BINARY_CV,
    CLUSTERED,
    EFFICIENCY_SD,
    NAMES,
    STUDY,
    THREE_ARM,
    TRUTHS,
    WEIGHTED,""",
)
swap(
    """BAND_SCENARIOS = {
    "attributable_binary": BINARY,
    "attributable_three_arm": THREE_ARM,
    "attributable_binary_cvtmle": BINARY_CV,
}""",
    """BAND_SCENARIOS = {
    "attributable_binary": BINARY,
    "attributable_three_arm": THREE_ARM,
    "attributable_binary_cvtmle": BINARY_CV,
    "attributable_weighted": WEIGHTED,
    "attributable_clustered": CLUSTERED,
}""",
)
start = s.index("def declared_cells() -> tuple[PropertyCell, ...]:")
end = s.index("def generate_property_rows(")
s = (
    s[:start]
    + '''@dataclasses.dataclass(frozen=True)
class DeclaredLaw:
    """The law a declared cell reads: its name, and its exact truth for every estimand.

    Every non-band family samples L1 in sample, so each one reads the binary scenario's
    truths.  The name carries the nuisance configuration, so two families never share a
    ``(name, seed)`` stream in the collision gate.

    Parameters
    ----------
    name : str
        The law and configuration, such as ``"L1:both_correct"``.
    """

    name: str

    def truth(self) -> dict[str, float]:
        """The exact value of every name the binary scenario reports."""
        return dict(TRUTHS[BINARY])


#: The published cells of each non-band family that one replication spec emits, with the
#: estimand each one reports and its role.  The spec's own cell name is the stream key.
_EMITTED: dict[str, tuple[tuple[str, str, str], ...]] = {
    "interval_calibration": (
        ("par__correctly_specified", "par", "positive"),
        ("paf__correctly_specified", "paf", "positive"),
        ("par__inflated_se_control", "par", "control"),
        ("paf__inflated_se_control", "paf", "control"),
        ("par__shrunken_se_control", "par", "control"),
        ("par__noise_control", "par", "control"),
    ),
    "targeting_necessity": (
        ("par__targeted", "par", "positive"),
        ("par__untargeted", "par", "control"),
    ),
    "missingness_necessity": (
        ("par__declared", "par", "positive"),
        ("par__complete_case_control", "par", "control"),
        ("paf__complete_case_control", "paf", "control"),
    ),
}


def declared_cells() -> tuple[PropertyCell, ...]:
    """Every published cell, with its law, its estimand and the root of its stream."""
    out: list[PropertyCell] = []
    for spec in _specs():
        seed = replication_payloads(STUDY, [dataclasses.replace(spec, replicates=1)])[0][0][5]
        if spec.property == "simultaneous_coverage":
            out.extend(
                joint_property_cells(spec.cell, n=spec.n, replicates=spec.replicates, seed=seed)
            )
            continue
        role = property_role(
            spec.configuration,
            controls=CONTROLS,
            property_name=spec.property,
            n=spec.n,
            rate_sizes=RATE_SIZES,
        )
        emitted = _EMITTED.get(spec.property, ((spec.cell, TARGET, role),))
        for cell, estimand, kind in emitted:
            out.append(
                PropertyCell(
                    property=spec.property,
                    cell=cell,
                    dgp=DeclaredLaw(f"L1:{spec.configuration}"),
                    outcome_learner=lambda: None,
                    treatment_learner=lambda: None,
                    n=spec.n,
                    replicates=spec.replicates,
                    seed=seed,
                    role=kind,
                    estimand=estimand,
                )
            )
    return tuple(out)


'''
    + s[end:]
)
s = s.replace("from types import SimpleNamespace\n", "")
s = s.replace(
    "from tests.studies.evidence.simultaneous import joint_coverage_rows",
    "from tests.studies.evidence.simultaneous import joint_coverage_rows, joint_property_cells",
)
open(p, "w", encoding="utf-8", newline="").write(s)

p = "tests/studies/canonical_mar_attributable.py"
s = open(p, encoding="utf-8", newline="").read()
old = '''            "attributable_binary_cvtmle__simultaneous_band",
            "attributable_binary_cvtmle__pointwise_joint_control",
        ),'''
new = '''            "attributable_binary_cvtmle__simultaneous_band",
            "attributable_binary_cvtmle__pointwise_joint_control",
            "attributable_weighted__simultaneous_band",
            "attributable_weighted__pointwise_joint_control",
            "attributable_clustered__simultaneous_band",
            "attributable_clustered__pointwise_joint_control",
        ),'''
assert s.count(old) == 1
s = s.replace(old, new)
open(p, "w", encoding="utf-8", newline="").write(s)
