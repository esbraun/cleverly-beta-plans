from pathlib import Path


def edit(path, pairs):
    p = Path(path)
    t = p.read_text(encoding="utf-8")
    for old, new in pairs:
        assert old in t, (path, old[:80])
        t = t.replace(old, new, 1)
    p.write_text(t, encoding="utf-8")


edit(
    "tests/unit/test_shift_fit.py",
    [
        (
            """    def test_a_shift_of_an_arm_coded_treatment_is_refused(self) -> None:
        data = binary_frame()
        with pytest.raises(DataError, match="fits it on a continuous treatment only"):""",
            """    def test_a_shift_off_the_levels_of_an_arm_coded_treatment_is_refused(self) -> None:
        # A shift of 0.5 maps the levels 0 and 1 to 0.5 and 1.5, which are not levels: the
        # discrete formula has no support there (Diaz et al. 2023, Assumption 1).
        data = binary_frame()
        with pytest.raises(DataError, match="that are not levels of the node"):""",
        ),
        ('match="indexed by declared shift"', 'match="indexed by declared modified treatment policy"'),
        (
            """        assert restored.nuisance.policies.caps == (None, 5.0)
        assert restored.diagnostics.support()["natural course"].cap is None
        assert restored.diagnostics.support()["+0.5"].cap == 5.0""",
            """        assert restored.nuisance.policies.descriptions == (
            "Shift(delta=0.0, cap=None)",
            "Shift(delta=0.5, cap=5.0)",
        )
        assert restored.diagnostics.support()["natural course"].policy == (
            "Shift(delta=0.0, cap=None)"
        )
        assert restored.diagnostics.support()["+0.5"].policy == "Shift(delta=0.5, cap=5.0)\"""".rstrip(
                '"'
            )
            + '"',
        ),
    ],
)
edit(
    "tests/unit/test_shift_submodel.py",
    [
        ('match="at least one shift"', 'match="at least one policy"'),
        (
            """    assert row.cap == cap
    assert shifts.subset(np.arange(10)).caps == (cap,)""",
            """    assert row.policy == f"Shift(delta={float(delta)!r}, cap={cap!r})"
    assert shifts.subset(np.arange(10)).descriptions == (row.policy,)""",
        ),
    ],
)
edit(
    "tests/unit/test_shift_ratio_mean.py",
    [
        (
            """        delta=1.0,
        cap=None,
        min_density=0.1,""",
            """        policy="Shift(delta=1.0, cap=None)",
        min_density=0.1,""",
        ),
        ("        capped_fraction=0.0,\n", "        moved_fraction=1.0,\n"),
    ],
)
print("ok")
