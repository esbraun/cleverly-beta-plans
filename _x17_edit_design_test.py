P = "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x17/tests/unit/test_ctmle_oat_per_arm_study_design.py"
s = open(P, encoding="utf-8").read()


def rep(old, new):
    global s
    assert s.count(old) == 1, old[:60]
    s = s.replace(old, new)


rep(
    """        properties.NULL_N,
        properties.NULL_REPLICATES,
        properties.LADDER,""",
    """        properties.NULL_N,
        properties.POWER_N,
        properties.NULL_REPLICATES,
        properties.LADDER,""",
)
rep(
    """    ) == (2_000, 1_000, 800, 1_000, 800, (500, 2_000, 8_000), 700, 2_000, 1_000, 2_000, 2_400)""",
    """    ) == (
        2_000,
        1_000,
        800,
        1_000,
        2_000,
        800,
        (500, 2_000, 8_000),
        700,
        2_000,
        1_000,
        2_000,
        2_400,
    )""",
)
rep(
    '''def test_the_power_cell_is_sized_from_the_exact_law() -> None:
    contrast = laws.BINARY_ACTIVE.truth()["ate"]
    power = design_power(contrast, properties.POWER_CURVE_SD, properties.NULL_N)
    assert power >= MINIMUM_POWER
    assert power_cell_pass_probability(power, properties.NULL_REPLICATES) >= 0.95''',
    '''@pytest.mark.parametrize("sd", ["POWER_CURVE_SD", "EIF_CURVE_SD"])
def test_the_power_cell_is_sized_from_the_exact_law(sd: str) -> None:
    """The cell clears the floor whether or not the superefficiency is realized at its size."""
    contrast = laws.BINARY_ACTIVE.truth()["ate"]
    power = design_power(contrast, getattr(properties, sd), properties.POWER_N)
    assert power >= MINIMUM_POWER
    assert power_cell_pass_probability(power, properties.NULL_REPLICATES) >= 0.95


def test_the_efficient_sd_is_the_per_arm_sd_over_the_root_efficiency_ratio() -> None:
    """The declared efficiency ratio of the binary ``ate`` at ``10^6`` draws is 0.4279."""
    ratio = (properties.POWER_CURVE_SD / properties.EIF_CURVE_SD) ** 2
    assert ratio == pytest.approx(0.4279, abs=5e-4)''',
)
rep(
    '''def test_the_projection_stays_inside_the_bounds() -> None:
    """A quick recomputation of the law-level design numbers, at ``2,000`` draws."""
    for law in (laws.BINARY_ACTIVE, laws.THREE_ARM_ACTIVE):
        numbers = laws.design_numbers(law, 2_000, 20261006)
        for low, high in numbers["range"]:
            assert laws.G_BOUNDS[0] < low < high < laws.G_BOUNDS[1]
        assert min(numbers["gap"]) > 0.02
        # 0.792 at the declared 10^6 draws; 2,000 draws move it by a few hundredths.
        assert max(numbers["ratio"]) <= 0.85
        assert max(numbers["learner"]) < 0.01''',
    '''def test_the_law_reproduces_the_declared_design_numbers() -> None:
    """A recomputation of the law-level numbers at ``5,000`` draws.

    The declared constants come from ``10^6`` draws.  At ``5,000`` draws a curve standard
    deviation moves by about one percent, so three percent is the Monte Carlo tolerance.
    """
    declared = {
        "binary_active": (properties.CURVE_SD["binary_active"], properties.EIF_CURVE_SD),
        "three_arm_active": (properties.CURVE_SD["three_arm_active"], None),
    }
    assert properties.POWER_CURVE_SD == properties.CURVE_SD["binary_active"]
    for law in (laws.BINARY_ACTIVE, laws.THREE_ARM_ACTIVE):
        numbers = laws.design_numbers(law, 5_000, 20261006)
        for low, high in numbers["range"]:
            assert laws.G_BOUNDS[0] < low < high < laws.G_BOUNDS[1]
        assert min(numbers["gap"]) > 0.02
        # 0.792 at the declared 10^6 draws; 5,000 draws move it by a few hundredths.
        assert max(numbers["ratio"]) <= 0.85
        assert max(numbers["learner"]) < 0.01
        curve_sd, eif_sd = declared[law.name]
        assert numbers["ate_sd"][0] == pytest.approx(curve_sd, rel=0.03)
        if eif_sd is not None:
            assert numbers["ate_eif_sd"][0] == pytest.approx(eif_sd, rel=0.03)''',
)
open(P, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
