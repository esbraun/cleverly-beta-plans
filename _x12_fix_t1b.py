from pathlib import Path

p = Path("tests/unit/test_policy_point_exact.py")
t = p.read_text(encoding="utf-8")


def sub(old, new):
    global t
    assert old in t, old[:80]
    t = t.replace(old, new, 1)


sub(
    """    Row 0 sits where ``a + delta > cap`` and ``a > cap - delta`` disagree by one rounding:
    ``0.1 + 0.2 > 0.3`` holds and ``0.1 > 0.3 - 0.2`` does not.""",
    """    Row 0 sits where ``a + delta > cap`` and ``a > cap - delta`` disagree by one rounding:
    ``0.1 + 0.6 > 0.7`` fails and ``0.1 > 0.7 - 0.6`` holds.""",
)
sub("    delta = 0.2\n    edge_cap = 0.3 if cap is not None else None\n", "    delta = 0.6\n    edge_cap = 0.7 if cap is not None else None\n")
sub(
    """            assert np.max(np.abs(ratios - 1.0)) > 0.5, (grid_name, label)""",
    """            # A randomized policy moves one unit in four, so its ratio moves less.
            floor = 0.3 if label == "randomized" else 0.5
            assert np.max(np.abs(ratios - 1.0)) > floor, (grid_name, label)""",
)
sub(
    """            cap = float(self.scale.cap)
            return covariate * (a <= cap) + (a * factor > cap)""",
    """            if self.scale.cap is None:
                return covariate
            cap = float(self.scale.cap)
            return covariate * (a <= cap) + (a * factor > cap)""",
)
start = t.index("    def test_m3_dropping_a_piece_indicator_fails")
end = t.index("    def test_m12_dropping_the_absolute_value_of_a_decreasing_piece_fails")
t = (
    t[:start]
    + '''    def test_m3_dropping_a_piece_indicator_fails(self, monkeypatch: pytest.MonkeyPatch) -> None:
        def no_indicator(self: Any, values: Any, frame: Any, density: Any) -> Any:
            # Equation (3) with the shift piece's membership indicator dropped.
            b = np.asarray(values, dtype=float)
            denominator = density(b)
            numerator = np.zeros(b.size)
            for low, high, m in self.policy.pieces:
                if policy_module._is_identity_map(m):
                    continue
                if isinstance(m, Shift):
                    source, jacobian = b - m.delta, 1.0
                    inside = np.isfinite(source)
                else:
                    source, jacobian = b / m.factor, 1.0 / m.factor
                    inside = policy_module._member(source, low, high, self.policy.closed)
                numerator = numerator + np.where(inside, density(source) * jacobian, 0.0)
            safe = np.where(denominator > 0.0, denominator, 1.0)
            covariate = np.where(denominator > 0.0, numerator / safe, 0.0)
            for low, high, m in self.policy.pieces:
                if policy_module._is_identity_map(m):
                    covariate = covariate + policy_module._member(b, low, high, self.policy.closed)
            return covariate

        assert _gateaux_gap("piecewise", "piecewise") < 1e-10
        monkeypatch.setattr(policy_module._PiecewiseBranch, "ratio", no_indicator)
        assert _gateaux_gap("piecewise", "piecewise") > 1e-4

'''
    + t[end:]
)
p.write_text(t, encoding="utf-8")
print("ok")
