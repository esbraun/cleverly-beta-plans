from pathlib import Path

root = Path("C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x15/src/cleverly")


def edit(rel, pairs):
    p = root / rel
    s = p.read_text(encoding="utf-8")
    for old, new in pairs:
        assert s.count(old) == 1, (rel, old, s.count(old))
        s = s.replace(old, new)
    p.write_text(s, encoding="utf-8", newline="\n")


edit("methods.py", [
    ('''    randomized : bool, default=False
        Whether treatment was randomized, for a fit with missing outcomes.  ``False`` fits an
        observational missing outcome with the composite indicator.
    treatment_probabilities : array-like or mapping, default=None
        Known treatment probabilities for randomized treatment.
''', '''    randomized : bool, default=False
        Whether treatment was randomized, for a fit with missing outcomes.  ``False`` fits an
        observational missing outcome with the composite indicator.  Known treatment
        probabilities belong to the design:
        ``PointTreatment(treatment_probabilities=...)``.
'''),
    ('''    randomized: bool = False
    treatment_probabilities: Any = None
    name: str = "drtmle"''', '''    randomized: bool = False
    name: str = "drtmle"'''),
])

edit("study.py", [
    ('''    treatment_missingness : str or None
        Treatment-observation indicator. One means the treatment is recorded. It declares
        a treatment missing at random. The composite indicator identifies the arm means and
        their contrasts on in-sample TMLE and DRTMLE fits, and regime means and arm MSMs on
        in-sample TMLE fits.

    See Also''', '''    treatment_missingness : str or None
        Treatment-observation indicator. One means the treatment is recorded. It declares
        a treatment missing at random. The composite indicator identifies the arm means and
        their contrasts on in-sample TMLE and DRTMLE fits, and regime means and arm MSMs on
        in-sample TMLE fits.
    treatment_probabilities : mapping of level to str, or None
        The known treatment mechanism of a randomized design: each treatment level mapped to
        the column that holds ``P(A = level | W)``.  Every method then divides by these
        probabilities in place of an estimate, and the columns are not adjustment
        covariates.  A design names columns, so the array forms of
        :meth:`cleverly.TMLE.fit` are refused here.  ``CollaborativeTMLEMethod`` is
        unavailable on such a design, because there is no mechanism to select.

    See Also'''),
    ('''    A randomized trial declares that its empty adjustment set is deliberate:

    >>> PointTreatment(outcome="Y", treatment="A", randomized=True).adjustment
    ()
    """''', '''    A randomized trial declares that its empty adjustment set is deliberate:

    >>> PointTreatment(outcome="Y", treatment="A", randomized=True).adjustment
    ()

    A trial that knows its allocation probabilities names their columns:

    >>> PointTreatment(
    ...     outcome="Y",
    ...     treatment="A",
    ...     adjustment=("age",),
    ...     treatment_probabilities={0: "p_control", 1: "p_treated"},
    ... ).treatment_probabilities
    ((0, 'p_control'), (1, 'p_treated'))
    """'''),
    ('''    outcome_family: Family = "auto"
    treatment_missingness: str | None = None

    def __post_init__(self) -> None:
        object.__setattr__(self, "adjustment", tuple(self.adjustment))
        object.__setattr__(self, "strata", tuple(self.strata))''', '''    outcome_family: Family = "auto"
    treatment_missingness: str | None = None
    treatment_probabilities: Any = None

    def __post_init__(self) -> None:
        object.__setattr__(self, "adjustment", tuple(self.adjustment))
        object.__setattr__(self, "strata", tuple(self.strata))
        if self.treatment_probabilities is not None:
            columns = probability_columns(self.treatment_probabilities)
            if columns is None:
                raise DataError(
                    "PointTreatment(treatment_probabilities=) maps each treatment level to "
                    "the column that holds its probability, as every other design field "
                    "names columns. Put the probabilities in the frame, or pass the arrays "
                    "to TMLE.fit(treatment_probabilities=)."
                )
            object.__setattr__(self, "treatment_probabilities", columns)'''),
    ('''            treatment_kind=self.treatment_kind,
            treatment_delta=self.treatment_missingness,
        )

    def _check_prepared(self, data: CausalData) -> None:''', '''            treatment_kind=self.treatment_kind,
            treatment_delta=self.treatment_missingness,
            treatment_probabilities=(
                None
                if self.treatment_probabilities is None
                else dict(self.treatment_probabilities)
            ),
        )

    def _check_prepared(self, data: CausalData) -> None:'''),
    ('''        for role, declared, held in expected:
            if declared != held:
                raise DataError(
                    f"the supplied CausalData was built with {role}={held!r}, but this design "
                    f"declares {role}={declared!r}; build the data from this design, or "
                    "correct the design"
                )
        # ``outcome_family`` is inferred''', '''        for role, declared, held in expected:
            if declared != held:
                raise DataError(
                    f"the supplied CausalData was built with {role}={held!r}, but this design "
                    f"declares {role}={declared!r}; build the data from this design, or "
                    "correct the design"
                )
        held_columns = None if data.known_treatment is None else data.known_treatment.columns
        if (self.treatment_probabilities is None) != (data.known_treatment is None) or (
            self.treatment_probabilities is not None
            and dict(self.treatment_probabilities) != dict(held_columns or ())
        ):
            raise DataError(
                "the supplied CausalData declares treatment_probabilities="
                f"{None if held_columns is None else dict(held_columns)!r}, but this design "
                "declares treatment_probabilities="
                f"{None if self.treatment_probabilities is None else dict(self.treatment_probabilities)!r}; "
                "build the data from this design, or correct the design"
            )
        # ``outcome_family`` is inferred'''),
    ('''        clustered = getattr(design, "cluster", None) is not None
        collaborative_blocker = (
            "C-TMLE has no clustered result: the search draws selection and nested folds "
            "of its own, and no reviewed result covers a grouped draw of them"
            if clustered
            else blocker or "no collaborative score is evidenced for this functional"
        )
        return (
            MethodAvailability("tmle", True),
            MethodAvailability(
                "collaborative_tmle",
                variants and not clustered,
                None if variants and not clustered else collaborative_blocker,
            ),''', '''        clustered = getattr(design, "cluster", None) is not None
        # A design that declares its mechanism leaves C-TMLE nothing to select.
        known = getattr(design, "treatment_probabilities", None) is not None
        collaborative_blocker = (
            KNOWN_CTMLE_REFUSAL
            if known
            else "C-TMLE has no clustered result: the search draws selection and nested folds "
            "of its own, and no reviewed result covers a grouped draw of them"
            if clustered
            else blocker or "no collaborative score is evidenced for this functional"
        )
        collaborative = variants and not clustered and not known
        return (
            MethodAvailability("tmle", True),
            MethodAvailability(
                "collaborative_tmle",
                collaborative,
                None if collaborative else collaborative_blocker,
            ),'''),
    ('''        fit_kwargs: dict[str, Any] = {}
        if isinstance(method, DRTMLEMethod) and method.treatment_probabilities is not None:
            fit_kwargs["treatment_probabilities"] = method.treatment_probabilities
        result_set = estimator.fit(self._study.data, **fit_kwargs)''', '''        result_set = estimator.fit(self._study.data)'''),
])
print("ok")
