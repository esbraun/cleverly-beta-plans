def edit(p, pairs):
    s = open(p, encoding="utf-8", newline="").read()
    for old, new in pairs:
        assert s.count(old) == 1, (p, old[:70])
        s = s.replace(old, new)
    open(p, "w", encoding="utf-8", newline="").write(s)


edit(
    "tests/unit/test_attributable_mar_capabilities.py",
    [
        (
            '''    def test_a_fit_with_no_arm_mean_reports_the_tilt_unavailable(self) -> None:
        result = _fit(("par", "paf"))
        row = next(row for row in result.sensitivity.capabilities if row.operation == "missingness")
        assert not row.available
        assert "re-mixes the arm-indexed means" in str(row.reason)

    def test_a_bare_tipping_gamma_does_not_substitute_the_arm_mean(self, joint: Any) -> None:
        with pytest.raises(CapabilityError) as caught:
            joint.sensitivity.tipping_gamma()
        assert str(caught.value) == natural_course_tilt_refusal(["ey_obs", "paf", "par"])
''',
            '''    @pytest.mark.parametrize("operation", ["missingness", "tipping_gamma"])
    def test_a_fit_with_no_arm_mean_names_the_natural_course(self, operation: str) -> None:
        """Rule 7, with the natural-course sentence, on the row and on the call."""
        result = _fit(("par", "paf"))
        row = result.sensitivity.capability(operation)
        assert not row.available
        assert "re-mixes the arm-indexed means" in str(row.reason)
        assert str(row.reason).endswith(natural_course_tilt_refusal(["paf", "par"]))
        call = getattr(result.sensitivity, operation)
        with pytest.raises(CapabilityError) as caught:
            call() if operation == "missingness" else call("par")
        assert str(row.reason) in str(caught.value)

    @pytest.mark.parametrize("estimands", [JOINT, ("ey0", "par")], ids=["joint", "par_and_ey0"])
    def test_the_tipping_row_declares_what_the_bare_call_does(
        self, estimands: tuple[str, ...]
    ) -> None:
        """The row defers on the estimand, and the bare call raises the row's own reason."""
        result = _fit(estimands)
        row = result.sensitivity.capability("tipping_gamma")
        assert not row.available
        assert row.status.value == "deferred"
        assert "estimand" in row.requires_arguments
        assert "read the natural-course mean" in str(row.reason)
        assert str(row.reason).endswith("Choose an explicit estimand from ['ey0']")
        with pytest.raises(CapabilityError) as caught:
            result.sensitivity.tipping_gamma()
        assert str(caught.value) == row.reason
        lifted = result.sensitivity.capability("tipping_gamma", estimand="ey0")
        assert lifted.available
''',
        ),
        (
            '''    def test_the_e_value_sentence_is_the_same_on_complete_data(self) -> None:''',
            '''    def test_the_e_value_names_the_natural_course_mean(self, joint: Any) -> None:
        with pytest.raises(CapabilityError) as caught:
            joint.sensitivity.evalue("ey_obs")
        assert str(caught.value) == (
            "an E-value is defined for a two-arm risk ratio or contrast, and ey_obs is the "
            "natural-course mean, not a two-arm contrast"
        )

    def test_the_e_value_sentence_is_the_same_on_complete_data(self) -> None:''',
        ),
    ],
)

edit(
    "tests/unit/test_attributable_mar_stack.py",
    [
        (
            '''    @pytest.mark.parametrize("cross_fit", ROUTES)
    def test_the_joint_ey_obs_is_the_scalar_fit(self, cross_fit: bool) -> None:
        joint = _fit(("ey_obs", "ey0", "par"), cross_fit=cross_fit)
        scalar = _fit(("ey_obs",), cross_fit=cross_fit)
        _same(joint["ey_obs"], scalar["ey_obs"])
''',
            '''    @pytest.mark.parametrize("cross_fit", ROUTES)
    def test_the_joint_ey_obs_is_the_scalar_fit(self, cross_fit: bool) -> None:
        joint = _fit(("ey_obs", "ey0", "par"), cross_fit=cross_fit)
        scalar = _fit(("ey_obs",), cross_fit=cross_fit)
        _same(joint["ey_obs"], scalar["ey_obs"])

    @pytest.mark.parametrize("role", ["weights", "id"])
    def test_the_joint_ey_obs_is_the_scalar_fit_with_weights_or_clusters(self, role: str) -> None:
        """The scalar weighted and clustered ey_obs read their evidence through this identity."""
        frame = _frame().assign(
            weight=np.linspace(0.5, 1.5, 400), cluster=np.arange(400) // 8
        )
        roles = {"weights": "weight"} if role == "weights" else {"id": "cluster"}

        def fit(estimands: tuple[str, ...]) -> Any:
            return (
                _estimator(estimands, cross_fit=False)
                .fit(frame, outcome="Y", treatment="A", covariates=("W1", "W2"), delta="Delta", **roles)
                .single()
            )

        joint, scalar = fit(("ey_obs", "ey0", "par")), fit(("ey_obs",))
        _same(joint["ey_obs"], scalar["ey_obs"])
        assert joint["ey_obs"].variance == scalar["ey_obs"].variance
''',
        ),
    ],
)

edit(
    "tests/unit/test_population_intervention.py",
    [
        (
            '''@pytest.mark.parametrize("cross_fit", [False, True], ids=["in-sample", "stacked"])''',
            '''def test_a_stacked_continuous_att_refusal_offers_no_natural_course_name() -> None:
    """The stacked natural course needs a binary outcome, so its names are not offered."""
    frame = _missing_frame()
    frame["Y"] = frame["Y"] * 0.5 + 0.25
    learners = never_fit_learners()
    estimator = fast_tmle(
        estimands=("ate", "att"), stratify_folds="none", q_bounds=(0.0, 1.0), **learners
    )
    with pytest.raises(CapabilityError) as caught:
        estimator.fit(frame, outcome="Y", treatment="A", covariates=("W",), delta="Delta")
    message = str(caught.value)
    assert "Request estimands from ['ate', 'ey', 'ey1', 'ey0']" in message
    assert "ey_obs" not in message
    assert NeverFit.calls == 0


@pytest.mark.parametrize("cross_fit", [False, True], ids=["in-sample", "stacked"])''',
        ),
    ],
)

edit(
    "tests/unit/test_causal_study.py",
    [
        (
            '''@pytest.mark.parametrize(
    "design",
    [{}, {"weights": "weight"}, {"cluster": "cluster"}],''',
            '''def test_the_attributable_dr_condition_names_the_design_columns() -> None:
    frame = discrete_law_mar.frame().rename(columns={"A": "exposed", "Y": "event"})
    effect = CausalStudy(
        frame,
        design=PointTreatment(
            outcome="event", treatment="exposed", adjustment=("W",), missingness="Delta"
        ),
    ).identify(PopulationAttributableFraction())
    condition = effect.identification.dr_condition
    assert condition.startswith(
        "consistent if m(exposed, W) = E(event | Delta = 1, exposed, W) is consistent"
    )
    assert "P(exposed = 0.0 | W) P(Delta = 1 | exposed = 0.0, W)" in condition
    assert "m(A, W)" not in condition


@pytest.mark.parametrize(
    "design",
    [{}, {"weights": "weight"}, {"cluster": "cluster"}],''',
        ),
    ],
)
