from pathlib import Path

p = Path("tests/unit/test_drtmle_missing.py")
s = p.read_text(encoding="utf-8")


def rep(old, new):
    global s
    assert s.count(old) == 1, old
    s = s.replace(old, new)


rep(
    '''def _pinched_trial(''',
    '''def _with_arms(frame: pd.DataFrame, arms: int) -> pd.DataFrame:
    """``frame`` at two arms, or with every third row moved to a third arm ``2.0``."""
    if arms == 2:
        return frame
    return frame.assign(A=np.where(np.arange(len(frame)) % 3 == 0, 2.0, frame["A"]))


def _uniform(n: int, arms: int) -> np.ndarray:
    """Known equal allocation, ``(n,)`` at two arms and ``(n, K)`` above."""
    return np.full(n, 0.5) if arms == 2 else np.full((n, arms), 1.0 / arms)


ARMS = pytest.mark.parametrize("arms", [2, 3])


def _pinched_trial(''',
)

rep(
    '''@pytest.mark.parametrize("guard", [("Q",), ("g",)])
def test_partial_guards_are_refused_for_missing_outcomes(guard) -> None:
    with pytest.raises(CapabilityError, match="requires guard"):
        _estimator(guard=guard).fit(
            _trial(100), outcome="Y", treatment="A", covariates=["W1", "W2"], delta="Delta"
        )''',
    '''@ARMS
@pytest.mark.parametrize("guard", [("Q",), ("g",)])
def test_partial_guards_are_refused_for_missing_outcomes(guard, arms: int) -> None:
    with pytest.raises(CapabilityError, match="requires guard"):
        _estimator(guard=guard).fit(
            _with_arms(_trial(100), arms),
            outcome="Y",
            treatment="A",
            covariates=["W1", "W2"],
            delta="Delta",
        )''',
)

rep(
    '''def test_observational_missing_outcomes_are_refused() -> None:
    with pytest.raises(CapabilityError, match="randomized trial"):
        DRTMLE(cross_fit=False, estimands=("ate",)).fit(
            _trial(100), outcome="Y", treatment="A", covariates=["W1", "W2"], delta="Delta"
        )


def test_cross_fitted_missing_outcomes_are_refused() -> None:''',
    '''@ARMS
def test_observational_missing_outcomes_are_refused(arms: int) -> None:
    with pytest.raises(CapabilityError, match="randomized trial"):
        DRTMLE(cross_fit=False, estimands=("ate",)).fit(
            _with_arms(_trial(100), arms),
            outcome="Y",
            treatment="A",
            covariates=["W1", "W2"],
            delta="Delta",
        )


@ARMS
def test_cross_fitted_missing_outcomes_are_refused(arms: int) -> None:''',
)
rep(
    '''        DRTMLE(randomized=True, estimands=("ate",)).fit(
            _binary_trial(100), outcome="Y", treatment="A", covariates=["W1", "W2"], delta="Delta"
        )
    assert str(caught.value).endswith(''',
    '''        DRTMLE(randomized=True, estimands=("ate",)).fit(
            _with_arms(_binary_trial(100), arms),
            outcome="Y",
            treatment="A",
            covariates=["W1", "W2"],
            delta="Delta",
        )
    assert str(caught.value).endswith(''',
)

rep(
    '''def test_bivariate_missing_outcomes_are_refused_as_a_different_construction() -> None:
    with pytest.raises(CapabilityError, match="complete-outcome construction"):
        DRTMLE(
            randomized=True,
            cross_fit=False,
            reduction="bivariate",
            estimands=("ate",),
        ).fit(_trial(100), outcome="Y", treatment="A", covariates=["W1", "W2"], delta="Delta")''',
    '''@ARMS
def test_bivariate_missing_outcomes_are_refused_as_a_different_construction(arms: int) -> None:
    with pytest.raises(CapabilityError, match="complete-outcome construction"):
        DRTMLE(
            randomized=True,
            cross_fit=False,
            reduction="bivariate",
            estimands=("ate",),
        ).fit(
            _with_arms(_trial(100), arms),
            outcome="Y",
            treatment="A",
            covariates=["W1", "W2"],
            delta="Delta",
        )''',
)

rep(
    '''def test_bootstrapping_known_probabilities_is_refused() -> None:''',
    '''@pytest.mark.parametrize(
    "probabilities, message",
    [
        (
            np.full(100, 0.5),
            r"as an \\(n,\\) vector is P\\(A = 1\\.0 \\| W\\) and describes two arms only; A has 3 "
            r"levels \\[0\\.0, 1\\.0, 2\\.0\\]\\. Pass an \\(n, 3\\) array",
        ),
        (np.full(99, 0.5), "describes two arms only"),
        (
            np.full((100, 2), 0.5),
            r"must be \\(n, 3\\) in the level order \\[0\\.0, 1\\.0, 2\\.0\\], or a mapping keyed "
            r"by those levels; got \\(100, 2\\)",
        ),
        (np.full((100, 3), 0.4), "sum to one"),
        ({0.0: np.full(100, 0.5), 1.0: np.full(100, 0.5)}, "must name every arm"),
    ],
)
def test_invalid_three_arm_known_probabilities_are_refused(probabilities, message: str) -> None:
    """A vector is refused before it is stacked: it names one arm of three."""
    with pytest.raises(ValueError, match=message):
        _estimator().fit(
            _with_arms(_trial(100), 3),
            outcome="Y",
            treatment="A",
            covariates=["W1", "W2"],
            delta="Delta",
            treatment_probabilities=probabilities,
        )


@ARMS
def test_bootstrapping_known_probabilities_is_refused(arms: int) -> None:''',
)
rep(
    '''    with pytest.raises(CapabilityError, match="n_bootstrap"):
        _estimator(n_bootstrap=5).fit(
            _trial(100),
            outcome="Y",
            treatment="A",
            covariates=["W1", "W2"],
            delta="Delta",
            treatment_probabilities=np.full(100, 0.5),
        )''',
    '''    with pytest.raises(CapabilityError, match="n_bootstrap"):
        _estimator(n_bootstrap=5).fit(
            _with_arms(_trial(100), arms),
            outcome="Y",
            treatment="A",
            covariates=["W1", "W2"],
            delta="Delta",
            treatment_probabilities=_uniform(100, arms),
        )''',
)
rep(
    '''def test_known_probabilities_without_delta_are_still_refused() -> None:
    """The half of the old refusal that was true, which had no test of its own."""
    frame = _trial(n=120, seed=3).assign(Y=lambda f: f["Y"].fillna(0.0)).drop(columns=["Delta"])
    with pytest.raises(ValueError, match="only used with delta="):
        _estimator(guard=()).fit(
            frame,
            outcome="Y",
            treatment="A",
            covariates=["W1", "W2"],
            treatment_probabilities=np.full(len(frame), 0.5),
        )''',
    '''@ARMS
def test_known_probabilities_without_delta_are_still_refused(arms: int) -> None:
    """The half of the old refusal that was true, which had no test of its own."""
    frame = _trial(n=120, seed=3).assign(Y=lambda f: f["Y"].fillna(0.0)).drop(columns=["Delta"])
    frame = _with_arms(frame, arms)
    with pytest.raises(ValueError, match="only used with delta="):
        _estimator(guard=()).fit(
            frame,
            outcome="Y",
            treatment="A",
            covariates=["W1", "W2"],
            treatment_probabilities=_uniform(len(frame), arms),
        )''',
)

rep(
    '''class TestTheContractSeesTheObservationTruncations:''',
    '''#: The fit of ``mar-drtmle`` replicate 0, recorded on the unmodified tree before the
#: K-arm change (6a55f038), as ``float.hex``. The committed artifact
#: ``tests/canonical/drtmle_mar/replicates.csv.gz`` holds these values exactly on the
#: Windows machine that recorded them (gap 0). The tolerance allows the last-ulp
#: differences of another platform's BLAS, libm or solver path.
_PRE_F4_REPLICATE_0 = {
    "ey0": ("0x1.88ecb051dbd27p-2", "0x1.8b54c269b0d42p-6"),
    "ey1": ("0x1.367af956d4375p-1", "0x1.5c36bc5bf2ef8p-6"),
    "ate": ("0x1.c81284b799386p-3", "0x1.07e4b60970f56p-5"),
}


def test_two_arm_missing_drtmle_matches_the_pre_f4_fit() -> None:
    """At two arms the shipped binary route runs unchanged: one shared tilt of ``g_1``.

    Two pins. The literal pin compares the registered study's replicate 0 with its pre-F4
    values. The structural pin checks the route: the targeted treatment mechanism is the
    ``(n,)`` upper-arm vector of one two-parameter tilt, where the armwise route would
    return ``(n, 2)``.
    """
    from tests.studies import canonical_mar_drtmle as study

    frame, _ = study.draw_scenario(study.SCENARIO, study.PRIMARY_N, 0)
    result = study.fit_cleverly(frame)
    for name, (psi, std_error) in _PRE_F4_REPLICATE_0.items():
        estimate = result[name]
        assert estimate.psi == pytest.approx(float.fromhex(psi), rel=1e-12, abs=0.0)
        assert estimate.std_error == pytest.approx(float.fromhex(std_error), rel=1e-12, abs=0.0)
    mechanism = result.repeats[0].fluctuations["mean"].mechanism
    assert np.asarray(mechanism.propensity).shape == (result.data.n,)
    assert np.asarray(mechanism.score).shape == (2,)


class TestTheContractSeesTheObservationTruncations:''',
)
p.write_text(s, encoding="utf-8", newline="\n")
