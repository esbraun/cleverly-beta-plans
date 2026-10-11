from pathlib import Path

p = Path("tests/unit/test_policy_point_exact.py")
t = p.read_text(encoding="utf-8")


def sub(old, new):
    global t
    assert old in t, old[:80]
    t = t.replace(old, new, 1)


start = t.index("    def test_m1_dropping_the_inverse_fails")
end = t.index("    def test_m2_dropping_the_jacobian_of_a_scale_fails")
t = (
    t[:start]
    + '''    def test_m1_dropping_the_inverse_fails(self, monkeypatch: pytest.MonkeyPatch) -> None:
        assert _gateaux_gap("unit", "decreasing") < 1e-10
        monkeypatch.setattr(policy_module._PieceBranch, "ratio", _mutated_piece_ratio(inverse=False))
        assert _gateaux_gap("unit", "decreasing") > 1e-4

'''
    + t[end:]
)
start = t.index("    def test_m12_dropping_the_absolute_value_of_a_decreasing_piece_fails")
end = t.index("    def test_m13_a_boundary_read_at_one_covariate_value_fails")
t = (
    t[:start]
    + '''    def test_m12_dropping_the_absolute_value_of_a_decreasing_piece_fails(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        assert _gateaux_gap("unit", "decreasing") < 1e-10
        monkeypatch.setattr(policy_module._PieceBranch, "ratio", _mutated_piece_ratio(absolute=False))
        assert _gateaux_gap("unit", "decreasing") > 1e-4

'''
    + t[end:]
)
sub(
    '''class TestMutations:''',
    '''def _mutated_piece_ratio(*, inverse: bool = True, absolute: bool = True) -> Any:
    """``_PieceBranch.ratio`` with the inverse or the absolute value of ``b'`` removed."""

    def ratio(self: Any, values: Any, frame: Any, density: Any) -> Any:
        b = np.asarray(values, dtype=float).reshape(-1)
        denominator = density(b)
        numerator = np.zeros(b.size)
        for piece in self.pieces:
            if piece.map is None:
                continue
            source = policy_module._per_row(policy_module._call(piece.inverse, b, frame()), b.size)
            if not inverse:
                source = b
            slope = policy_module._per_row(
                policy_module._call(piece.derivative, b, frame()), b.size
            )
            inside = policy_module._member(source, *self.bounds(piece, frame, b.size), piece.closed)
            jacobian = np.abs(slope) if absolute else slope
            numerator = numerator + np.where(inside, density(np.where(inside, source, b)) * jacobian, 0.0)
        safe = np.where(denominator > 0.0, denominator, 1.0)
        covariate = np.where(denominator > 0.0, numerator / safe, 0.0)
        for piece in self.pieces:
            if piece.map is None:
                covariate = covariate + policy_module._member(
                    b, *self.bounds(piece, frame, b.size), piece.closed
                )
        return covariate

    return ratio


class TestMutations:''',
)
sub(
    '''    folds = Folds.kfold(data.n, 3, seed=1) if hasattr(Folds, "kfold") else None
    if folds is None:
        from cleverly.learners.crossfit import make_folds

        folds = make_folds(data.n, 3, seed=1)''',
    '''    from cleverly.learners.crossfit import make_folds

    folds = make_folds(data.n, 3, random_state=1)''',
)
p.write_text(t, encoding="utf-8")
print("ok")
