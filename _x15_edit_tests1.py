from pathlib import Path

root = Path("C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x15/tests/unit")


def edit(rel, pairs):
    p = root / rel
    s = p.read_text(encoding="utf-8")
    for old, new in pairs:
        assert s.count(old) == 1, (rel, old[:80], s.count(old))
        s = s.replace(old, new)
    p.write_text(s, encoding="utf-8", newline="\n")


def block(s, start, end):
    i = s.index(start)
    j = s.index(end, i)
    return s[i:j]


p = root / "test_drtmle_missing.py"
s = p.read_text(encoding="utf-8")
old = block(s, "@ARMS\ndef test_bootstrapping_known_probabilities_is_refused(arms: int)", "def test_known_probabilities_configure_an_unguarded_plain_tmle")
new = '''@pytest.mark.parametrize("guard", [("Q", "g"), ()], ids=["guarded", "unguarded"])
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
    result = _estimator(
        guard=guard, n_bootstrap=5, estimands=("ate",), treatment_learner=_FailIfFit()
    ).fit(
        frame,
        outcome="Y",
        treatment="A",
        covariates=["W1", "W2"],
        delta="Delta",
        treatment_probabilities=_uniform(100, arms),
    ).single()
    assert result.bootstrap is not None
    assert result.bootstrap.n_failed == 0
    assert result.config.treatment_mechanism == "known"


'''
s = s.replace(old, new)
old = block(s, "@ARMS\ndef test_known_probabilities_without_delta_are_still_refused", "def _labelled_trial")
new = '''@ARMS
def test_known_probabilities_without_delta_fit_the_complete_data_dr_tmle(arms: int) -> None:
    """Complete data with a known mechanism is Theorem 1 at ``g_n = g0``, and it fits.

    The refusal that stood here claimed that no complete-data construction reads a known
    mechanism.  Benkeser et al. (2017), Theorem 1, holds at the degenerate estimator
    ``g_n = g0``, so the refusal is lifted.  The treatment learner never runs.
    """
    frame = _trial(n=120, seed=3).assign(Y=lambda f: f["Y"].fillna(0.0)).drop(columns=["Delta"])
    frame = _with_arms(frame, arms)
    result = _estimator(estimands=("ate",), treatment_learner=_FailIfFit()).fit(
        frame,
        outcome="Y",
        treatment="A",
        covariates=["W1", "W2"],
        treatment_probabilities=_uniform(len(frame), arms),
    ).single()
    assert result.extra["missing_data"] == "complete"
    assert result.nuisance.treatment_mechanism == "known"


'''
s = s.replace(old, new)
p.write_text(s, encoding="utf-8", newline="\n")

edit("test_refusals_before_the_nuisance_fit.py", [
    ('''    "DRTMLE treatment_probabilities= without delta=": (
        lambda: _plain_fit(
            DRTMLE(estimands=("ate",), **drtmle_spies()),
            treatment_probabilities=np.full(200, 0.5),
        ),
        "treatment_probabilities= is currently only used with delta=",
    ),
''', '''    "DRTMLE treatment_probabilities= with treatment_delta=": (
        lambda: _fit_missing_treatment(
            _never_drtmle(estimands=("ate",)), treatment_probabilities=np.full(200, 0.5)
        ),
        "treatment_probabilities= and treatment_delta= are not combined",
    ),
'''),
    ('''    "treatment_probabilities": (
        lambda: _fit_missing_treatment(
            _never_drtmle(estimands=("ate",)), treatment_probabilities=np.full(200, 0.5)
        ),
        ("observes the treatment on every row",),
    ),''', '''    "treatment_probabilities": (
        lambda: _fit_missing_treatment(
            _never_drtmle(estimands=("ate",)), treatment_probabilities=np.full(200, 0.5)
        ),
        ("treatment_probabilities= and treatment_delta= are not combined",),
    ),'''),
])
print("ok")
