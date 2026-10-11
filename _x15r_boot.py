"""Restore the declared-data bootstrap refusal on the randomized missing-outcome route."""

from pathlib import Path


def ed(path, pairs):
    p = Path(path)
    s = p.read_bytes().decode("utf-8")
    for a, b in pairs:
        assert s.count(a) == 1, (path, a[:70], s.count(a))
        s = s.replace(a, b)
    p.write_bytes(s.encode("utf-8"))


ed(
    "src/cleverly/data/known_mechanism.py",
    [
        (
            '    "KNOWN_EVALUATION_REFUSAL",\n',
            '    "KNOWN_EVALUATION_REFUSAL",\n    "KNOWN_MISSING_OUTCOME_BOOTSTRAP_REFUSAL",\n',
        ),
        (
            "\n\ndef moved_known_values_refusal(",
            '''
#: A guarded ``DRTMLE`` with ``delta=`` on declared data runs the randomized missing-outcome
#: construction.  Its interval rests on a remainder that is linear in the observation
#: mechanism's error when the outcome regression is wrong, and a full-refit bootstrap
#: resamples the same estimator, so its range carries the same bias.
KNOWN_MISSING_OUTCOME_BOOTSTRAP_REFUSAL = (
    "n_bootstrap= is not combined with delta= on data that declares its treatment mechanism. "
    "The declaration supplies the treatment mechanism only; the observation mechanism is "
    "still estimated, and with a wrong outcome regression the remainder of the randomized "
    "missing-outcome construction is linear in its error (Diaz and van der Laan 2017, the "
    "step at equation (21) of Appendix A.1). A full-refit bootstrap resamples the same "
    "estimator, so its range would carry that bias. Drop n_bootstrap=, or fit guard=() for "
    "the ordinary missing-outcome TMLE, whose remainder is a product."
)


def moved_known_values_refusal(''',
        ),
    ],
)

ed(
    "src/cleverly/estimators/drtmle.py",
    [
        (
            "from ..data.known_mechanism import KNOWN_EVALUATION_REFUSAL\n",
            "from ..data.known_mechanism import (\n    KNOWN_EVALUATION_REFUSAL,\n    KNOWN_MISSING_OUTCOME_BOOTSTRAP_REFUSAL,\n)\n",
        ),
        (
            """        if route == "randomized_missing_outcome" and self.guard:
            if data.is_weighted:""",
            """        if route == "randomized_missing_outcome" and self.guard:
            if data.known_treatment is not None and self.n_bootstrap:
                raise CapabilityError(KNOWN_MISSING_OUTCOME_BOOTSTRAP_REFUSAL)
            if data.is_weighted:""",
        ),
    ],
)

ed(
    "tests/unit/test_drtmle_missing.py",
    [
        (
            '''@pytest.mark.parametrize("guard", [("Q", "g"), ()], ids=["guarded", "unguarded"])
@ARMS
def test_bootstrapping_known_probabilities_reads_each_replicates_rows(
    arms: int, guard: tuple[str, ...]
) -> None:
    """The mechanism is carried on the data, so a replicate reads the rows it drew.

    The bootstrap refusal once kept a row-aligned array from meeting a resample it could
    not follow.  The declaration now lives on :class:`~cleverly.data.CausalData`, and
    ``subset`` indexes it with the rows.  ``_FailIfFit`` is the witness that no replicate
    fell back to the treatment learner: ``run_bootstrap`` keeps a failed replicate as a
    failure, so ``n_failed == 0`` says every replicate divided by the declaration.
    """
    frame = _with_arms(_trial(100), arms)
    result = (
        _estimator(guard=guard, n_bootstrap=5, estimands=("ate",), treatment_learner=_FailIfFit())''',
            '''@ARMS
def test_bootstrapping_known_probabilities_reads_each_replicates_rows(arms: int) -> None:
    """The mechanism is carried on the data, so a replicate reads the rows it drew.

    At ``guard=()`` the fit is the ordinary missing-outcome TMLE, whose remainder is a
    product.  The declaration lives on :class:`~cleverly.data.CausalData`, and ``subset``
    indexes it with the rows.  ``_FailIfFit`` is the witness that no replicate fell back to
    the treatment learner: ``run_bootstrap`` keeps a failed replicate as a failure, so
    ``n_failed == 0`` says every replicate divided by the declaration.
    """
    frame = _with_arms(_trial(100), arms)
    result = (
        _estimator(guard=(), n_bootstrap=5, estimands=("ate",), treatment_learner=_FailIfFit())''',
        ),
        (
            '''    assert result.bootstrap is not None
    assert result.bootstrap.n_failed == 0
    assert result.config.treatment_mechanism == "known"
''',
            '''    assert result.bootstrap is not None
    assert result.bootstrap.n_failed == 0
    assert result.config.treatment_mechanism == "known"


@ARMS
def test_bootstrapping_the_randomized_route_on_declared_data_is_refused(arms: int) -> None:
    """A guarded fit with ``delta=`` on declared data runs the randomized construction.

    The declaration supplies ``g_A`` only.  With a wrong outcome regression the remainder is
    linear in the observation mechanism's error, and a resample refits the same estimator,
    so the refusal names the reason and the two remedies before any learner runs.
    """
    with pytest.raises(CapabilityError, match="n_bootstrap= is not combined with delta="):
        _estimator(
            guard=("Q", "g"), n_bootstrap=5, estimands=("ate",), treatment_learner=_FailIfFit()
        ).fit(
            _with_arms(_trial(100), arms),
            outcome="Y",
            treatment="A",
            covariates=["W1", "W2"],
            delta="Delta",
            treatment_probabilities=_uniform(100, arms),
        )
    # The control: the same call without the bootstrap fits.
    fitted = _estimator(guard=("Q", "g"), estimands=("ate",), treatment_learner=_FailIfFit()).fit(
        _with_arms(_trial(100), arms),
        outcome="Y",
        treatment="A",
        covariates=["W1", "W2"],
        delta="Delta",
        treatment_probabilities=_uniform(100, arms),
    )
    assert fitted.single().config.treatment_mechanism == "known"
''',
        ),
    ],
)
print("ok")
