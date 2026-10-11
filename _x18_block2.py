class TestTheAdmittedFitOnOtherSurfaces:
    """The surfaces that read the fitted method, or the status, on the admitted fit."""

    @pytest.fixture(scope="class")
    def admitted(self) -> Any:
        frame, _ = make_linear_ate(n=300, seed=21)
        return (
            CTMLE(**{**CTMLE_KWARGS, "strategy": "discrete", "candidates": [_W4]})
            .fit(frame, outcome="Y", treatment="A")
            .single()
        )

    def test_the_omitted_variable_bound_still_refuses_and_says_why(self, admitted: Any) -> None:
        """The bound keys on the method, and its sentence fits a fit that selected nothing."""
        reason = fit_wide_bound_refusal(admitted)
        assert reason is not None
        assert "selected" not in reason
        assert "selects nothing" in reason
        with pytest.raises(CapabilityError) as raised:
            sensitivity_elements(admitted, "ate")
        assert str(raised.value) == reason

    def test_a_selecting_fit_keeps_the_selected_mechanism_sentence(self) -> None:
        """The control: the new sentence is not given to a fit that does select."""
        frame, _ = make_linear_ate(n=300, seed=21)
        selecting = (
            CTMLE(**{**CTMLE_KWARGS, "strategy": "discrete", "candidates": [("W1",), _W4]})
            .fit(frame, outcome="Y", treatment="A")
            .single()
        )
        reason = fit_wide_bound_refusal(selecting)
        assert reason is not None
        assert "selected adjustment set" in reason

    def test_variable_importance_runs_when_the_candidate_is_each_adjustment_set(self) -> None:
        """One exposure whose adjustment set is the declared candidate is admitted."""
        frame, _ = make_linear_ate(n=300, seed=21)
        estimator = CTMLE(**{**CTMLE_KWARGS, "strategy": "discrete", "candidates": [_W4]})
        importance = variable_importance(
            frame, outcome="Y", candidates=["A"], covariates=list(_W4), estimator=estimator
        )
        (entry,) = importance.entries
        assert np.isfinite(entry.estimate.pvalue)

    def test_variable_importance_refuses_an_exposure_whose_set_differs(self) -> None:
        """Each exposure's adjustment set differs, so one of them meets the selector status."""
        frame, _ = make_linear_ate(n=300, seed=21)
        estimator = CTMLE(**{**CTMLE_KWARGS, "strategy": "discrete", "candidates": [_W4]})
        with pytest.raises(CapabilityError) as raised:
            variable_importance(
                frame,
                outcome="Y",
                candidates=["A", "W4"],
                covariates=["W1", "W2", "W3"],
                estimator=estimator,
            )
        assert WORKING_MECHANISM.reason in str(raised.value)


