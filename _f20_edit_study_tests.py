p = "tests/unit/test_causal_study.py"
s = open(p, encoding="utf-8", newline="").read()

s = s.replace(
    """from cleverly.targets.population_intervention import (
    POPULATION_INTERVENTION_TARGETS,
    population_intervention_refusal,
)
""",
    """from cleverly.targets.population_intervention import POPULATION_INTERVENTION_TARGETS
""",
)

a = s.index('@pytest.mark.parametrize(\n    ("estimand", "roadmap"),\n    [\n        (PopulationAttributableRisk(), "F20"),')
b = s.index("def test_missing_natural_course_identification_names_only_its_two_nuisances")
s = (
    s[:a]
    + '''def _mar_study(**design: Any) -> CausalStudy:
    return CausalStudy(
        discrete_law_mar.frame().assign(
            weight=lambda frame: 0.5 + 0.25 * frame["W"],
            cluster=lambda frame: np.arange(len(frame)) // 10,
        ),
        design=PointTreatment(
            outcome="Y", treatment="A", adjustment=("W",), missingness="Delta", **design
        ),
    )


@pytest.mark.parametrize(
    "estimand",
    [PopulationAttributableRisk(), PopulationAttributableFraction()],
    ids=["par", "paf"],
)
def test_missing_population_interventions_identify_the_mar_stack(estimand: Any) -> None:
    effect = _mar_study().identify(estimand)
    observed = "E_{A,W}[E(Y | Delta=1, A, W)]"
    reference = "E_W[E(Y | A=0, Delta=1, W)]"
    expected = (
        f"{observed} - {reference}"
        if effect.functional.target == "par"
        else f"1 - {reference} / {observed}"
    )
    assert effect.functional.expression == expected
    identification = effect.identification
    assert "missingness_mechanism" in identification.required_nuisances
    assert "outcome_regression" in identification.required_nuisances
    assert "treatment_mechanism" in identification.required_nuisances
    assumptions = " ".join(identification.assumptions)
    assert "missingness at random for Delta" in assumptions
    assert "P(Delta = 1 | A, W) > 0 almost surely, for the natural-course term" in assumptions
    assert "product positivity at the reference arm" in assumptions
    assert identification.dr_condition.startswith(
        "consistent if m(A, W) = E(Y | Delta = 1, A, W) is consistent, or if both"
    )
    assert "does not rescue the natural-course term" in identification.dr_condition
    assert "Díaz, Carone & van der Laan (2016)" in identification.references
    assert "Díaz & van der Laan (2017)" in identification.references


@pytest.mark.parametrize(
    "design",
    [{}, {"weights": "weight"}, {"cluster": "cluster"}],
    ids=["plain", "weighted", "clustered"],
)
def test_missing_population_interventions_estimate_the_exact_law(design: dict[str, Any]) -> None:
    """The study reaches the engine's joint route; the unweighted fit is the exact law."""
    study = _mar_study(**design)
    effect = study.identify(PopulationAttributableRisk())
    result = effect.estimate(**FAST_KWARGS, **IN_SAMPLE)
    assert np.isfinite(result.psi())
    if not design or "cluster" in design:
        assert result.psi() == pytest.approx(discrete_law_mar.TRUTH["par"], abs=0.02)


'''
    + s[b:]
)

s = s.replace(
    '''    """The refusal keys on the outcome being missing, not on the declaration.

    ``TargetContext.observed_mean`` -- the engine guard this refusal fronts -- keys on the
    observation mask, and docs/roadmap.md F20 tracks the stop for missing outcomes.  A response indicator that is identically one leaves no missing outcome,
    so E[Y] is exactly the empirical mean and the estimator fits it.  Keying the refusal
    on ``missingness=`` refused a composition the engine performs.
    """''',
    '''    """The construction keys on the outcome being missing, not on the declaration.

    ``TargetContext.observed_mean`` keys on the observation mask.  A response indicator
    that is identically one leaves no missing outcome, so E[Y] is exactly the empirical
    mean and the estimator fits the complete-data path, with no response mechanism.
    """''',
)

a = s.index('@pytest.mark.parametrize(\n    ("estimand", "roadmap"),\n    [\n        (PopulationAttributableRisk(), "F20"),')
b = s.index("def test_the_sibling_intermediate_refusal_is_a_cleverly_error_too")
s = (
    s[:a]
    + '''def test_the_attributable_set_is_par_and_paf() -> None:
    assert frozenset({"par", "paf"}) == POPULATION_INTERVENTION_TARGETS


'''
    + s[b:]
)
s = s.replace(
    '''    """The fourth site, three lines below the third, and the one type it did not share.

    ``ey_obs``, ``par`` and ``paf`` refuse ``delta=`` and ``intermediate=`` for two
    different reasons, so the two sentences stay separate.  The exception hierarchy is not
    a reason: docs/architecture-invariants.md says a caller never has to catch an
    implementation-language exception beside a library one, and this refusal raised
    ``NotImplementedError`` while its neighbour raised ``CapabilityError``.
    """''',
    '''    """A complete-outcome ``par`` beside ``intermediate=`` raises a library error.

    docs/architecture-invariants.md says a caller never has to catch an
    implementation-language exception beside a library one, and this refusal once raised
    ``NotImplementedError``.
    """''',
)
a = s.index("def test_the_target_context_refusal_is_a_cleverly_error_and_still_a_value_error")
b = s.index("# ------------------------------------------------------------------ no silent fall-through")
s = s[:a] + s[b:]
open(p, "w", encoding="utf-8", newline="").write(s)
