def edit(p, pairs):
    s = open(p, encoding="utf-8", newline="").read()
    for old, new in pairs:
        assert s.count(old) == 1, (p, old[:70])
        s = s.replace(old, new)
    open(p, "w", encoding="utf-8", newline="").write(s)


# 4: natural-course names are admitted on the stacked surface for a binary outcome only.
edit("src/cleverly/estimators/tmle.py", [(
    '''            admitted = [
                name
                for name in resolve_estimands("all", data.family, data.n_arms)
                if name in _ARM_INDEXED_ADMITTED
            ]''',
    '''            # The stacked natural course needs a binary outcome, so its names are offered
            # only where its contract can run.
            admitted = [
                name
                for name in resolve_estimands("all", data.family, data.n_arms)
                if name in _ARM_INDEXED_ADMITTED
                and (data.family == "binomial" or name not in _NATURAL_COURSE_NAMES)
            ]''',
), (
    '''_ARM_INDEXED_ADMITTED = frozenset({"ey_obs", "par", "paf", "ey", "ey0", "ey1", "ate", "rr", "or"})''',
    '''_ARM_INDEXED_ADMITTED = frozenset({"ey_obs", "par", "paf", "ey", "ey0", "ey1", "ate", "rr", "or"})

#: The names that read the natural-course mean, which the stacked contract admits for a
#: binary outcome only.
_NATURAL_COURSE_NAMES = frozenset({NATURAL_COURSE_TARGET, *POPULATION_INTERVENTION_TARGETS})''',
)])

# 6: an internal invariant, not an undefined value a fold may drop.
edit("src/cleverly/targets/base.py", [(
    '''            raise ValueError(
                "observed_mean needs the natural-course fluctuation's ArmMean when "
                "outcomes are missing"
            )''',
    '''            # RuntimeError, not ValueError: ``drop_undefined`` swallows a ValueError for
            # ``paf``, and a missing input is an invariant breach, not an undefined value.
            raise RuntimeError(
                "observed_mean needs the natural-course fluctuation's ArmMean when "
                "outcomes are missing"
            )''',
)])
edit("tests/unit/test_attributable_mar_stack.py", [(
    '''        with pytest.raises(ValueError, match="observed_mean needs the natural-course"):''',
    '''        with pytest.raises(RuntimeError, match="observed_mean needs the natural-course"):''',
)])

# 7: ey_obs gets the natural-course E-value sentence too.
edit("src/cleverly/sensitivity/evalue.py", [(
    '''    attributable = source.split("[", 1)[0] if key is None else key.estimand
    if attributable in POPULATION_INTERVENTION_TARGETS:
        raise _EValueRefusal(
            AssessmentStatus.NOT_APPLICABLE,
            "an E-value is defined for a two-arm risk ratio or contrast, and "
            f"{attributable} compares the natural course with one reference arm",
        )''',
    '''    attributable = source.split("[", 1)[0] if key is None else key.estimand
    if attributable in POPULATION_INTERVENTION_TARGETS:
        raise _EValueRefusal(
            AssessmentStatus.NOT_APPLICABLE,
            "an E-value is defined for a two-arm risk ratio or contrast, and "
            f"{attributable} compares the natural course with one reference arm",
        )
    if attributable == NATURAL_COURSE_TARGET:
        raise _EValueRefusal(
            AssessmentStatus.NOT_APPLICABLE,
            "an E-value is defined for a two-arm risk ratio or contrast, and ey_obs is the "
            "natural-course mean, not a two-arm contrast",
        )''',
), (
    "from ..targets.population_intervention import POPULATION_INTERVENTION_TARGETS",
    "from ..targets.population_intervention import (\n    NATURAL_COURSE_TARGET,\n    POPULATION_INTERVENTION_TARGETS,\n)",
)])

# 8: the rule-7 sentence names the natural course when the fit reports only PAR or PAF.
edit("src/cleverly/sensitivity/missingness.py", [(
    '''    if reported_arm_parameters(result):
        return None
    return (''',
    '''    if reported_arm_parameters(result):
        return None
    natural = natural_course_names(result.estimates) if reads_natural_course_mean(result) else []
    if natural:
        return (
            "missingness_tilt re-mixes the arm-indexed means and their linear contrasts, "
            f"and this fit reports none of them: {sorted(result.estimates)}. "
            + natural_course_tilt_refusal(natural)
        )
    return (''',
)])

# 9: the DR condition names the design's columns.
edit("src/cleverly/study.py", [(
    '''        return (
            f"consistent if m(A, W) = E(Y | {missingness} = 1, A, W) is consistent, or if "
            f"both P({missingness} = 1 | {design.treatment}, W) and the product "
            f"g(a0 | W) P({missingness} = 1 | a0, W) are consistent; a correct product with "
            "a wrong response mechanism does not rescue the natural-course term"
        )''',
    '''        treatment, reference = design.treatment, functional.reference_arm
        return (
            f"consistent if m({treatment}, W) = E({design.outcome} | {missingness} = 1, "
            f"{treatment}, W) is consistent, or if both P({missingness} = 1 | {treatment}, W) "
            f"and the product P({treatment} = {reference!r} | W) P({missingness} = 1 | "
            f"{treatment} = {reference!r}, W) are consistent; a correct product with a wrong "
            "response mechanism does not rescue the natural-course term"
        )''',
)])

# 5: name in-repo witnesses.
edit("docs/technical-reference/evidence.md", [(
    "ten deliberate mutations, each failing a named test of these files",
    "the cross-covariance witness `test_dropping_the_cross_covariance_moves_the_standard_error`, the response-score witnesses `test_w1_...` and `test_w2_...`, and the path, reference and no-copy witnesses in `tests/unit/test_attributable_mar_stack.py`",
)])

# 11: the observation_wrong cell's displacement.
edit("tests/studies/mar_attributable_properties.py", [(
    '''    ``pi`` wrong) is both-wrong for the natural-course coordinate.''',
    '''    ``pi`` wrong) is both-wrong for the natural-course coordinate, but that coordinate moves
    by only -0.014 at its limit; the cell's displacement is carried by the reference arm.''',
)])
