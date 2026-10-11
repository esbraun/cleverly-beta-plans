from pathlib import Path

p = Path("tests/unit/test_drtmle_missing_multi_arm.py")
s = p.read_text(encoding="utf-8")


def rep(old, new, text=None):
    global s
    assert s.count(old) == 1, old
    s = s.replace(old, new)


rep(
    '''    The correction check cannot: a solved block has mean zero, so its negation does too. Nor
    can a sign mutation of the solver's covariate at K >= 3. One logistic tilt of one column
    solves the same equation with ``-h`` as with ``h``, by the opposite coefficient. So the
    sign is a property of the reported curve alone, and an independent curve is its witness.
    """''',
    '''    The correction check cannot: a solved block has mean zero, so its negation does too. A sign
    flip of the solver's covariate at K >= 3 is a different matter: it is result-neutral,
    because one logistic tilt of one column solves the same equation with ``-h`` as with ``h``,
    by the opposite coefficient. The identity check sees that flip only through the stored
    residual. So the sign that matters is the curve's, and an independent curve is its witness.
    """''',
)

rep(
    '''def test_w8_the_three_blocks_match_an_independent_computation() -> None:''',
    '''#: A treatment bound that binds on the live trial's initial mechanism. The suite's other
#: K = 3 fits keep every ``g`` inside its bounds, so without this fit the column clip of ``g``
#: and the ``g_bounds`` clip of ``gamma_a`` in ``D_Y`` would have no nonzero witness.
_BINDING = (0.30, 0.99)


def _loose_bounds(original: Callable[..., Any]) -> Callable[..., Any]:
    """The reported curve ignores ``g_bounds`` above two arms."""

    def mutated(*args: Any, **kwargs: Any) -> Any:
        if np.asarray(args[5]).ndim == 2:
            kwargs = {**kwargs, "g_bounds": (1e-12, 1.0 - 1e-12)}
        return original(*args, **kwargs)

    return mutated


class TestABindingTreatmentBound:
    def test_the_bound_binds_and_every_check_passes(self) -> None:
        result = _live_fit(g_bounds=_BINDING)
        initial = np.asarray(result.nuisance.propensity.values)
        assert float(np.mean(initial < _BINDING[0])) > 0.1
        assert result.diagnostics.corrections().initial_clip_share > 0.0
        assert result.diagnostics.corrections().passed
        assert result.diagnostics.score_equations().passed

    def test_a_curve_that_ignores_the_bound_is_caught(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setattr(
            tmle_module,
            "missing_outcome_correction_parts",
            _loose_bounds(tmle_module.missing_outcome_correction_parts),
        )
        check = _live_fit(g_bounds=_BINDING).diagnostics.corrections()
        assert check.identity_failures()

    def test_and_at_a_bound_that_does_not_bind_it_is_invisible(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """The control on the control: the suite's ordinary bounds cannot see this mutation."""
        monkeypatch.setattr(
            tmle_module,
            "missing_outcome_correction_parts",
            _loose_bounds(tmle_module.missing_outcome_correction_parts),
        )
        assert _live_fit().diagnostics.corrections().identity_failures() == ()


def test_w8_the_three_blocks_match_an_independent_computation() -> None:''',
)
p.write_text(s, encoding="utf-8", newline="\n")

p = Path("tests/unit/test_drtmle_missing.py")
s = p.read_text(encoding="utf-8")

# F5: four more refusal tests over two and three arms.
rep(
    '''def test_cross_fitted_missing_outcomes_refuse_before_a_fold_draw(monkeypatch) -> None:''',
    '''@ARMS
def test_cross_fitted_missing_outcomes_refuse_before_a_fold_draw(monkeypatch, arms: int) -> None:''',
)
rep(
    '''            estimands=("ate", "ey1", "ey0"),
            **learners,
        ).fit(
            _binary_trial(100), outcome="Y", treatment="A", covariates=["W1", "W2"], delta="Delta"
        )
    assert NeverFit.calls == 0


@pytest.mark.parametrize("stratify_folds", ["treatment", "none"])''',
    '''            estimands=("ate",) if arms == 3 else ("ate", "ey1", "ey0"),
            **learners,
        ).fit(
            _with_arms(_binary_trial(100), arms),
            outcome="Y",
            treatment="A",
            covariates=["W1", "W2"],
            delta="Delta",
        )
    assert NeverFit.calls == 0


@ARMS
@pytest.mark.parametrize("stratify_folds", ["treatment", "none"])''',
)
rep(
    '''def test_an_unguarded_cross_fitted_missing_outcome_fit_is_refused(
    randomized: bool, stratify_folds: str
) -> None:''',
    '''def test_an_unguarded_cross_fitted_missing_outcome_fit_is_refused(
    randomized: bool, stratify_folds: str, arms: int
) -> None:''',
)
rep(
    '''    learners = never_fit_learners()
    if stratify_folds == "treatment":''',
    '''    learners = never_fit_learners()
    estimands = ("ate",) if arms == 3 else ("ate", "ey1", "ey0")
    if stratify_folds == "treatment":''',
)
rep(
    '''                stratify_folds=stratify_folds,
                estimands=("ate", "ey1", "ey0"),
                **learners,
            )
        assert NeverFit.calls == 0
        return''',
    '''                stratify_folds=stratify_folds,
                estimands=estimands,
                **learners,
            )
        assert NeverFit.calls == 0
        return''',
)
rep(
    '''        stratify_folds=stratify_folds,
        estimands=("ate", "ey1", "ey0"),
        **learners,
    )
    with pytest.raises(CapabilityError, match="does not establish its cross-validated"):
        estimator.fit(
            _binary_trial(100), outcome="Y", treatment="A", covariates=["W1", "W2"], delta="Delta"
        )''',
    '''        stratify_folds=stratify_folds,
        estimands=estimands,
        **learners,
    )
    with pytest.raises(CapabilityError, match="does not establish its cross-validated"):
        estimator.fit(
            _with_arms(_binary_trial(100), arms),
            outcome="Y",
            treatment="A",
            covariates=["W1", "W2"],
            delta="Delta",
        )''',
)
rep(
    '''def test_bootstrapping_known_probabilities_is_refused_without_a_guard() -> None:''',
    '''@ARMS
def test_bootstrapping_known_probabilities_is_refused_without_a_guard(arms: int) -> None:''',
)
rep(
    '''    with pytest.raises(CapabilityError, match="n_bootstrap"):
        _estimator(guard=(), n_bootstrap=5).fit(
            _trial(100),
            outcome="Y",
            treatment="A",
            covariates=["W1", "W2"],
            delta="Delta",
            treatment_probabilities=np.full(100, 0.5),
        )''',
    '''    with pytest.raises(CapabilityError, match="n_bootstrap"):
        _estimator(guard=(), n_bootstrap=5, estimands=("ate",)).fit(
            _with_arms(_trial(100), arms),
            outcome="Y",
            treatment="A",
            covariates=["W1", "W2"],
            delta="Delta",
            treatment_probabilities=_uniform(100, arms),
        )''',
)
p.write_text(s, encoding="utf-8", newline="\n")
