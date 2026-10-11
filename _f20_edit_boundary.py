p = "tests/unit/test_natural_course_boundary.py"
s = open(p, encoding="utf-8", newline="").read()
s = s.replace(
    '"""The deliberately narrow first implementation boundary for missing ``ey_obs``."""',
    '''"""The implementation boundary for ``ey_obs``, PAR and PAF with missing outcomes.

The scalar natural-course mean and the joint fit that stacks it with arm targets share
one resolver, so every refusal here runs for both.  ``REQUESTS`` holds the scalar request
and two joint ones.
"""''',
)
a = s.index('@pytest.mark.parametrize(\n    ("overrides", "message"),')
b = s.index("def test_cross_fitting_with_stratified_folds")
s = (
    s[:a]
    + '''#: The scalar natural-course request and two joint requests. Every refusal below runs for
#: each, because one resolver spells all three.
REQUESTS = [
    pytest.param(("ey_obs",), id="ey_obs"),
    pytest.param(("par",), id="par"),
    pytest.param(("ey_obs", "ey0", "paf"), id="joint"),
]

#: The subject every natural-course contract refusal opens with.
SUBJECT = (
    "NaturalCourseMean, PAR and PAF with missing outcomes currently support ordinary TMLE "
    "under their audited implementation contracts; "
)


@pytest.mark.parametrize("estimands", REQUESTS)
@pytest.mark.parametrize(
    ("overrides", "message"),
    [
        ({"fluctuation": "linear"}, "set fluctuation='logistic'"),
        ({"targeting": "one_step"}, "set targeting='iterative'"),
        ({"target_weights": True}, "set target_weights=False"),
        (
            {"n_bootstrap": 2},
            "set n_bootstrap=0; no audited bootstrap result covers this fit "
            "(F2 in docs/roadmap.md)",
        ),
    ],
)
def test_unsupported_method_settings_refuse_before_fitting(
    estimands: tuple[str, ...], overrides: dict[str, Any], message: str
) -> None:
    with pytest.raises(CapabilityError) as caught:
        _fit(_frame(), **never_fit_learners(), **{"estimands": estimands, **overrides})
    assert str(caught.value) == SUBJECT + message
    assert NeverFit.calls == 0


'''
    + s[b:]
)
a = s.index('@pytest.mark.parametrize(\n    "build",\n    [\n        pytest.param(\n            lambda: CTMLE(')
b = s.index("#: The in-sample TMLE and the stacked CV-TMLE share")
s = (
    s[:a]
    + '''#: The estimator-variant refusal, after the subject.
VARIANT_REASON = (
    "use ordinary TMLE; collaborative and doubly robust estimator variants need separate "
    "targeting and inference results"
)


@pytest.mark.parametrize("estimands", REQUESTS)
@pytest.mark.parametrize(
    ("build", "tail"),
    [
        pytest.param(
            lambda estimands: CTMLE(
                strategy="oat", estimands=estimands, cross_fit=False, **never_fit_learners()
            ),
            "",
            id="ctmle",
        ),
        pytest.param(
            lambda estimands: DRTMLE(estimands=estimands, cross_fit=False, **never_fit_learners()),
            "",
            id="drtmle-guarded",
        ),
        pytest.param(
            lambda estimands: DRTMLE(
                estimands=estimands, guard=(), cross_fit=False, **never_fit_learners()
            ),
            ". guard=() is the ordinary TMLE; use TMLE",
            id="drtmle-unguarded",
        ),
    ],
)
def test_estimator_variants_refuse_before_nuisance_fitting(
    estimands: tuple[str, ...], build: Any, tail: str
) -> None:
    estimator = build(estimands)
    with pytest.raises(CapabilityError) as caught:
        estimator.fit(
            _frame(),
            outcome="Y",
            treatment="A",
            covariates=("W",),
            delta="Delta",
        )
    assert str(caught.value) == SUBJECT + VARIANT_REASON + tail
    assert NeverFit.calls == 0


'''
    + s[b:]
)
a = s.index(
    '@pytest.mark.parametrize("build", ESTIMATORS)\n@pytest.mark.parametrize(\n    ("fit_roles", "message"),'
)
b = s.index(
    '@pytest.mark.parametrize(\n    ("build", "message"),\n    [\n        pytest.param(in_sample_tmle, "analyst-declared q_bounds"'
)
s = (
    s[:a]
    + '''@pytest.mark.parametrize("estimands", REQUESTS)
@pytest.mark.parametrize("build", ESTIMATORS)
@pytest.mark.parametrize(
    ("fit_roles", "message"),
    [
        (
            {"strata": ("stratum",)},
            "baseline strata need a stratum-indexed natural-course fluctuation "
            "(X8 in docs/roadmap.md)",
        ),
        ({"intermediate": "Z"}, "intermediate= is not implemented"),
    ],
    ids=("strata", "intermediate"),
)
def test_unsupported_data_compositions_refuse_before_fitting(
    estimands: tuple[str, ...], build: Any, fit_roles: dict[str, Any], message: str
) -> None:
    estimator = build(**never_fit_learners(), estimands=estimands)
    covariates = ("W", "stratum") if "strata" in fit_roles else ("W",)
    with pytest.raises(CapabilityError) as caught:
        estimator.fit(
            _frame(),
            outcome="Y",
            treatment="A",
            covariates=covariates,
            delta="Delta",
            **fit_roles,
        )
    assert str(caught.value) == SUBJECT + message
    assert NeverFit.calls == 0


@pytest.mark.parametrize("estimands", REQUESTS)
@pytest.mark.parametrize(
    ("fit_roles", "message"),
    [
        (
            {"weights": "weight"},
            "the stacked contract covers unweighted iid rows. Drop weights= from fit, "
            "or fit in sample",
        ),
        (
            {"id": "id"},
            "the stacked contract covers unweighted iid rows. Drop id= from fit, "
            "or fit in sample",
        ),
    ],
    ids=("weighted", "clustered"),
)
def test_stacked_weights_and_clusters_refuse_before_fitting(
    estimands: tuple[str, ...], fit_roles: dict[str, Any], message: str
) -> None:
    estimator = stacked_tmle(**never_fit_learners(), estimands=estimands)
    with pytest.raises(CapabilityError) as caught:
        estimator.fit(
            _frame(), outcome="Y", treatment="A", covariates=("W",), delta="Delta", **fit_roles
        )
    assert str(caught.value) == SUBJECT + message
    assert NeverFit.calls == 0


@pytest.mark.parametrize("estimands", REQUESTS)
@pytest.mark.parametrize(
    "fit_roles", [{"weights": "weight"}, {"id": "id"}], ids=("weighted", "clustered")
)
def test_in_sample_weights_and_clusters_are_admitted(
    estimands: tuple[str, ...], fit_roles: dict[str, Any]
) -> None:
    """A fixed weight defines a tilted law, and a cluster is the unit of the same curve."""
    frame = _frame()
    result = (
        in_sample_tmle(estimands=estimands)
        .fit(frame, outcome="Y", treatment="A", covariates=("W",), delta="Delta", **fit_roles)
        .single()
    )
    for name in estimands:
        assert np.isfinite(result.psi(name))
        assert np.isfinite(result.std_error(name))


@pytest.mark.parametrize("estimands", REQUESTS)
@pytest.mark.parametrize("cross_fit", [False, True], ids=("in-sample", "stacked"))
def test_a_multi_arm_treatment_is_admitted(estimands: tuple[str, ...], cross_fit: bool) -> None:
    """The natural-course covariate is (A, W), so A may have three arms (decision D3)."""
    result = (
        fast_tmle(
            estimands=estimands,
            cross_fit=cross_fit,
            n_folds=2,
            stratify_folds="none",
            reference=0,
        )
        .fit(_frame(multi_arm=True), outcome="Y", treatment="A", covariates=("W",), delta="Delta")
        .single()
    )
    for estimate in result.estimates.values():
        assert np.isfinite(estimate.psi)
    if "par" in estimands:
        assert "par[0]" in result.estimates


'''
    + s[b:]
)
open(p, "w", encoding="utf-8", newline="").write(s)
