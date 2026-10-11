class TestOnlyTheDeclaredFullCandidateIsAdmitted:
    """The controls that keep the full-candidate admission to the fit that selects nothing.

    ``TestTheWorkingMechanismDiagnosticMissesTheExactVariance`` is the nonzero witness
    that a single candidate short of the full set must keep refusing: its intercept-only
    diagnostic is 0.6345 of the exact variance. The controls here cover the other ways
    a fit can resemble the admitted one.
    """

    @staticmethod
    def _fit(candidates: Any, **overrides: Any) -> Any:
        frame, _ = make_linear_ate(n=300, seed=21)
        return (
            CTMLE(**{**CTMLE_KWARGS, **overrides, "strategy": "discrete", "candidates": candidates})
            .fit(frame, outcome="Y", treatment="A")
            .single()
        )

    @staticmethod
    def _refuses(result: Any) -> None:
        assert result.inference_status == "working_mechanism_plugin"
        with pytest.raises(CapabilityError) as raised:
            _ = result["ate"].ci
        assert WORKING_MECHANISM.reason in str(raised.value)

    @pytest.fixture(scope="class")
    def stops_at_full(self) -> Any:
        """Two candidates, and the search stops at the full set.

        A constant outcome regression leaves all confounding to the mechanism, so the
        cross-validated risk prefers the full set over ``W1`` alone on this sample.
        """
        return self._fit([("W1",), _W4], outcome_learner=DummyRegressor())

    def test_a_single_partial_candidate_refuses(self) -> None:
        self._refuses(self._fit([("W1", "W2", "W3")]))

    def test_a_path_that_stops_at_the_full_set_refuses(self, stops_at_full: Any) -> None:
        # The control is not vacuous: the search did select the full set.
        assert stops_at_full.extra["ctmle"].selected_covariates == _W4
        self._refuses(stops_at_full)

    def test_a_repeated_full_candidate_counts_as_two(self) -> None:
        self._refuses(self._fit([_W4, _W4]))

    def test_a_repeated_name_is_not_the_full_set(self) -> None:
        assert not ctmle_module.declares_full_adjustment_only(
            "discrete", [("W1", "W1", "W2", "W3")], _W4
        )
        assert not ctmle_module.declares_full_adjustment_only("discrete", [(*_W4, "W4")], _W4)
        assert ctmle_module.declares_full_adjustment_only(
            "discrete", [("W4", "W3", "W2", "W1")], _W4
        )

    @pytest.mark.parametrize("strategy", ["greedy", "ordered", "oat"])
    def test_other_strategies_are_never_admitted(self, strategy: str) -> None:
        assert not ctmle_module.declares_full_adjustment_only(strategy, [_W4], _W4)

    def test_the_status_reads_no_fitted_state(self) -> None:
        """The status an unfitted estimator gives is the status the fit stamps."""
        frame, _ = make_linear_ate(n=300, seed=21)
        for candidates in ([_W4], [("W1",), _W4]):
            estimator = CTMLE(**{**CTMLE_KWARGS, "strategy": "discrete", "candidates": candidates})
            before = estimator._inference_status(_prepared(estimator, frame))
            fitted = estimator.fit(frame, outcome="Y", treatment="A").single()
            assert before == fitted.inference_status

    def test_a_key_on_the_fitted_path_would_admit_the_stopping_control(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """The mutation control of the status-source test above.

        A key that reads the selected candidate admits the two-candidate fit whose path
        stopped at the full set. That is the fit
        :meth:`test_a_path_that_stops_at_the_full_set_refuses` refuses, so that control
        fails under this mutation.
        """
        original = CTMLE._nuisances

        def recording(self: CTMLE, *args: Any, **kwargs: Any) -> Any:
            nuisance, extra = original(self, *args, **kwargs)
            self._selected_for_mutation = extra["ctmle"].selected_covariates  # type: ignore[attr-defined]
            return nuisance, extra

        def path_keyed(self: CTMLE, data: Any) -> Any:
            selected = getattr(self, "_selected_for_mutation", None)
            if selected is not None and sorted(selected) == sorted(data.covariate_names):
                return "influence_curve"
            return "working_mechanism_plugin"

        monkeypatch.setattr(CTMLE, "_nuisances", recording)
        monkeypatch.setattr(CTMLE, "_inference_status", path_keyed)
        mutated = self._fit([("W1",), _W4], outcome_learner=DummyRegressor())
        assert mutated.extra["ctmle"].selected_covariates == _W4
        assert mutated.inference_status == "influence_curve"
        assert np.isfinite(mutated["ate"].ci).all()


def _prepared(estimator: CTMLE, frame: Any) -> Any:
    """The prepared data of a default ``fit(frame, outcome="Y", treatment="A")``."""
    return estimator._prepare(
        frame,
        outcome="Y",
        treatment="A",
        covariates=None,
        delta=None,
        weights=None,
        weights_type="probability",
        weights_estimated=False,
        id=None,
        intermediate=None,
    )


class TestTheFullCandidateRefit:
    """A refit of the admitted fit stays the ordinary TMLE refit, and keeps its status."""

    @pytest.fixture(scope="class")
    def pair(self) -> tuple[Any, Any]:
        frame, _ = make_linear_ate(n=300, seed=21)
        settings = {**TMLE_KWARGS, "random_state": 11}
        collaborative = (
            CTMLE(**settings, selection_folds=3, strategy="discrete", candidates=[_W4])
            .fit(frame, outcome="Y", treatment="A")
            .single()
        )
        plain = TMLE(**settings).fit(frame, outcome="Y", treatment="A").single()
        return collaborative, plain

    def test_an_added_covariate_joins_the_one_candidate(self, pair: tuple[Any, Any]) -> None:
        collaborative, plain = pair
        noise = np.random.default_rng(0).normal(size=collaborative.data.n)
        data = collaborative.data.with_extra_covariate(noise, "_noise_0")
        refit = collaborative.estimator.refit(data, intermediate_value=None, random_state=11)
        reference = plain.estimator.refit(data, intermediate_value=None, random_state=11)
        assert refit.extra["ctmle"].path == ((*_W4, "_noise_0"),)
        assert refit.inference_status == "influence_curve"
        assert refit["ate"].psi == pytest.approx(reference["ate"].psi, abs=1e-12)
        assert refit["ate"].std_error == pytest.approx(reference["ate"].std_error, abs=1e-12)
        # The refit works on a copy, so the estimator the result holds keeps its list.
        assert collaborative.estimator.candidates == [_W4]

    def test_random_common_cause_matches_the_tmle_refutation(self, pair: tuple[Any, Any]) -> None:
        collaborative, plain = pair
        options = {"tests": ("random_common_cause",), "n_replicates": 2, "random_state": 5}
        mine = collaborative.diagnostics.refute(**options).tests[0]
        reference = plain.diagnostics.refute(**options).tests[0]
        np.testing.assert_allclose(mine.values, reference.values, atol=1e-12, rtol=0.0)

    def test_a_refit_without_an_added_covariate_keeps_each_candidate(self) -> None:
        """A covariate the fit had, and no candidate names, is not taken as added."""
        frame, _ = make_linear_ate(n=300, seed=21)
        estimator = CTMLE(**{**CTMLE_KWARGS, "strategy": "discrete", "candidates": [("W1",)]})
        data = _prepared(estimator, frame)
        assert estimator._configured_for_refit(data) is estimator
        assert estimator._configured_for_refit(data.subset(np.arange(200))) is estimator
        extended = estimator._configured_for_refit(
            data.with_extra_covariate(np.zeros(data.n), "_noise_0")
        )
        assert extended.candidates == [("W1", "_noise_0")]

    def test_a_subset_refit_keeps_the_admitted_status(self, pair: tuple[Any, Any]) -> None:
        collaborative, _ = pair
        refit = collaborative.estimator.refit(
            collaborative.data.subset(np.arange(220)), intermediate_value=None
        )
        assert refit.inference_status == "influence_curve"


