from pathlib import Path
p = Path(r"C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x13/tests/e2e/test_ltmle.py")
s = p.read_text(encoding="utf-8")
edits = [
("""        ``horizons=(2,)`` because the horizon-1 risk of a sample with no events at the
        first node is not estimable, and is refused as such -- which is itself the right
        answer and is checked below.
""",
"""        ``horizons=(2,)`` because the horizon-1 risk of a sample with no events at the
        first node is zero by the regression that node reads, which is checked below.
"""),
("""    def test_a_horizon_with_no_events_is_refused_by_name(self) -> None:
        \"\"\"Rather than handed to a classifier with one class in it.

        Reachable on any real survival data -- a late node with a thin risk set, a rare
        event, a small fold -- where the learner's own failure would be a
        ``RuntimeError`` from the Super Learner naming no cause.
        \"\"\"
        frame, _ = make_longitudinal(n=1200, seed=4)
        survival = frame.copy()
        survival["Y1"] = np.where(frame["C1"] == 1, 0.0, np.nan)
        survival = survival.rename(columns={"Y": "Y2"})
        with pytest.raises(LongitudinalError, match="is not estimable from"):
            LTMLE({"always": 1}, **FAST).fit(survival, **self.SURVIVAL_COLUMNS)
""",
"""    def test_a_horizon_with_no_events_reads_risk_zero(self) -> None:
        \"\"\"The regression of a node with no event is zero, and no classifier is handed one class.

        Reachable on any real survival data: a late node with a thin risk set, a rare
        event, a small fold.  Zero is the maximum-likelihood hazard there, and survtmle
        reads it the same way.  The horizon-2 fit is the ``horizons=(2,)`` fit bit for bit,
        so the zero at the first horizon does not leak into the second.
        \"\"\"
        frame, _ = make_longitudinal(n=1200, seed=4)
        survival = frame.copy()
        survival["Y1"] = np.where(frame["C1"] == 1, 0.0, np.nan)
        survival = survival.rename(columns={"Y": "Y2"})
        settings = {**FAST, "simultaneous": False}
        both = LTMLE({"always": 1}, **settings).fit(survival, **self.SURVIVAL_COLUMNS)
        late = LTMLE({"always": 1}, horizons=(2,), **settings).fit(
            survival, **self.SURVIVAL_COLUMNS
        )

        first = both.fits["always @ t=1"]
        assert first.psi_scaled == 0.0
        np.testing.assert_array_equal(first.influence_curve_scaled, 0.0)
        assert both.fits["always @ t=2"].psi_scaled == late.fits["always @ t=2"].psi_scaled
        omissions = both.diagnostics.nuisance_models().omissions
        assert [(row.role, row.time, row.horizon) for row in omissions if row.regimen] == [
            ("outcome", 1, 1)
        ]
"""),
("""    def test_a_cause_with_no_events_is_refused_by_name(self) -> None:
""",
"""    def test_a_cause_with_no_events_has_incidence_zero(self) -> None:
        \"\"\"A cause no follower left through has zero incidence, and the other cause fits.\"\"\"
"""),
("""        with pytest.raises(LongitudinalError, match="is not estimable from"):
            LTMLE({"always": 1}, reference="always", **FAST).fit(
                empty,
                outcome={"relapse": ["R1", "R2"], "death": ["D1", "D2"]},
                **self.COMPETING_COLUMNS,
            )
""",
"""        result = LTMLE({"always": 1}, reference="always", **FAST).fit(
            empty,
            outcome={"relapse": ["R1", "R2"], "death": ["D1", "D2"]},
            **self.COMPETING_COLUMNS,
        )
        for horizon in (1, 2):
            death = result.fits[f"always @ t={horizon} [death]"]
            assert death.psi_scaled == 0.0
            np.testing.assert_array_equal(death.influence_curve_scaled, 0.0)
            assert result.fits[f"always @ t={horizon} [relapse]"].psi_scaled > 0.0
"""),
]
for old, new in edits:
    assert s.count(old) == 1, old[:80]
    s = s.replace(old, new)
p.write_bytes(s.encode("utf-8"))
