from pathlib import Path

root = Path("C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x20/src/cleverly")


def edit(rel: str, pairs: list[tuple[str, str]]) -> None:
    p = root / rel
    s = p.read_text(encoding="utf-8")
    for old, new in pairs:
        assert s.count(old) == 1, (rel, old[:80], s.count(old))
        s = s.replace(old, new)
    p.write_text(s, encoding="utf-8", newline="\n")


# ------------------------------------------------------------ results.py
edit(
    "inference/results.py",
    [
        (
            '''__all__ = [
    "attach_bootstrap",''',
            '''__all__ = [
    "attach_bootstrap",
    "derived_bootstrap",''',
        ),
        (
            '''    if kind not in ("rr", "or"):
        raise ValueError(f"kind must be 'rr' or 'or'; got {kind!r}")
    influence = log_ratio_influence if kind == "rr" else log_odds_ratio_influence
    log_psi, curve = influence(psi_a, ic_a, psi_b, ic_b)
''',
            '''    if kind not in ("rr", "or"):
        raise ValueError(f"kind must be 'rr' or 'or'; got {kind!r}")
    influence = log_ratio_influence if kind == "rr" else log_odds_ratio_influence
    try:
        log_psi, curve = influence(psi_a, ic_a, psi_b, ic_b)
    except ValueError:
        # The helpers name EY1 and EY0, which is wrong for a regimen level or a survival
        # view, so the refusal is restated with the caller's own inputs.
        view = "1 - " if complement else ""
        domain = "strictly positive" if kind == "rr" else "strictly inside (0, 1)"
        raise ValueError(
            f"the {'risk' if kind == 'rr' else 'odds'} ratio needs both inputs {domain}; got "
            f"{view}{numerator}={psi_a:.6g} and {view}{denominator}={psi_b:.6g}"
        ) from None
''',
        ),
        (
            '''def linear_functional(''',
            '''def derived_bootstrap(
    estimates: Mapping[str, ParameterEstimate],
    bootstrap: BootstrapResult | None,
    names: Sequence[str],
    function: Callable[[FloatArray], float],
    *,
    alpha: float,
) -> BootstrapSummary | None:
    """The bootstrap summary of a derived estimate, from its inputs' replicate draws.

    Each bootstrap replicate already holds a point estimate of every reported parameter, in
    aligned rows of :attr:`BootstrapResult.draws`.  Applying ``function`` to each row gives
    the replicate value of the derived estimate, so its percentile interval is the one the
    full refit implies.  A replicate with a missing input gives a missing value.  The summary
    is licensed as inference only when every input's summary is.

    Parameters
    ----------
    estimates : Mapping of str to ParameterEstimate
        The estimates of the fit.
    bootstrap : BootstrapResult or None
        The fit's replicate draws.
    names : sequence of str
        The inputs, in the order ``function`` reads them.
    function : callable
        The derived value as a function of the inputs.
    alpha : float
        Significance level of the percentile interval.

    Returns
    -------
    BootstrapSummary or None
        ``None`` when the fit carries no bootstrap, or an input has no draws.
    """
    if bootstrap is None or any(name not in bootstrap.draws for name in names):
        return None
    summaries = [estimates[name].bootstrap for name in names]
    if any(summary is None for summary in summaries):
        return None
    matrix = np.column_stack([np.asarray(bootstrap.draws[name], dtype=float) for name in names])
    values = np.array(
        [float(function(row)) if np.all(np.isfinite(row)) else np.nan for row in matrix]
    )
    derived = BootstrapResult(
        draws={"derived": values},
        n_requested=bootstrap.n_requested,
        n_failed=bootstrap.n_failed,
        resampling=bootstrap.resampling,
    ).summary("derived", alpha)
    licensed = all(summary.inferential for summary in summaries if summary is not None)
    return replace(derived, inferential=licensed)


def with_derived_bootstrap(
    derived: ParameterEstimate,
    estimates: Mapping[str, ParameterEstimate],
    bootstrap: BootstrapResult | None,
    names: Sequence[str],
    function: Callable[[FloatArray], float],
) -> ParameterEstimate:
    """``derived`` with the bootstrap summary :func:`derived_bootstrap` gives, if any."""
    summary = derived_bootstrap(estimates, bootstrap, names, function, alpha=derived.alpha)
    return derived if summary is None else derived.with_bootstrap(summary)


def ratio_function(kind: RatioKind, complement: bool) -> Callable[[FloatArray], float]:
    """The ratio of two levels as a function of the pair, for replicate draws."""

    def value(pair: FloatArray) -> float:
        a, b = float(pair[0]), float(pair[1])
        if complement:
            a, b = 1.0 - a, 1.0 - b
        if kind == "rr":
            return a / b
        return (a / (1.0 - a)) / (b / (1.0 - b))

    return value


def linear_function(
    weights: Sequence[float], constant: float = 0.0
) -> Callable[[FloatArray], float]:
    """``constant + weights . values``, for replicate draws."""
    vector = np.asarray(weights, dtype=float)

    def value(values: FloatArray) -> float:
        return float(constant + vector @ np.asarray(values, dtype=float))

    return value


def linear_functional(''',
        ),
        (
            '''from .influence import (
    _SECOND_MOMENT_CLUSTER_REFUSAL,
    CovarianceRule,''',
            '''from .influence import (
    _SECOND_MOMENT_CLUSTER_REFUSAL,
    BootstrapSummary,
    CovarianceRule,''',
        ),
    ],
)

# ------------------------------------------------------------ base.py (TMLEResult)
edit(
    "estimators/base.py",
    [
        (
            '''    ratio_contrast,
    refuse_odds_ratio,''',
            '''    ratio_contrast,
    ratio_function,
    refuse_odds_ratio,
    with_derived_bootstrap,''',
        ),
        (
            '''        return smooth_contrast(
            self.estimates,
            function,
            names,
            n=self.n,
            cluster=self.data.cluster,
            alpha=self.config.alpha_sig,
            name=name,
            scale=scale,
            gradient=gradient,
            transform=transform,
        )

    def ratio(''',
            '''        derived = smooth_contrast(
            self.estimates,
            function,
            names,
            n=self.n,
            cluster=self.data.cluster,
            alpha=self.config.alpha_sig,
            name=name,
            scale=scale,
            gradient=gradient,
            transform=transform,
        )
        return with_derived_bootstrap(derived, self.estimates, self.bootstrap, names, function)

    def ratio(''',
        ),
        (
            '''        return ratio_contrast(
            self.estimates,
            numerator,
            denominator,
            kind=kind,
            n=self.n,
            cluster=self.data.cluster,
            alpha=self.config.alpha_sig,
            name=name or self._ratio_name(numerator, denominator, kind),
        )''',
            '''        derived = ratio_contrast(
            self.estimates,
            numerator,
            denominator,
            kind=kind,
            n=self.n,
            cluster=self.data.cluster,
            alpha=self.config.alpha_sig,
            name=name or self._ratio_name(numerator, denominator, kind),
        )
        return with_derived_bootstrap(
            derived,
            self.estimates,
            self.bootstrap,
            (numerator, denominator),
            ratio_function(kind, complement=False),
        )''',
        ),
    ],
)

# ------------------------------------------------------------ estimator.py (LTMLE)
edit(
    "longitudinal/estimator.py",
    [
        (
            '''    ratio_contrast,
    refuse_odds_ratio,''',
            '''    linear_function,
    ratio_contrast,
    ratio_function,
    refuse_odds_ratio,
    with_derived_bootstrap,''',
        ),
        (
            '''#: Whether a registered study licenses the longitudinal full-refit bootstrap's percentile
#: interval as inference.  Read by :meth:`LTMLE.fit` into every
#: :class:`~cleverly.inference.BootstrapSummary` it attaches.  The registered study
#: ``full-refit-bootstrap-and-derived-contrasts`` measures it; its evidence page states
#: the scope.
LONGITUDINAL_BOOTSTRAP_INFERENTIAL = True
''',
            '''#: The design kinds whose full-refit bootstrap percentile interval a registered study
#: licenses as inference.  :func:`bootstrap_design_kind` names a fit's kind, and
#: :meth:`LTMLE.fit` stamps ``inferential`` on every bootstrap summary from this set.  A
#: kind enters only after its cells in ``full-refit-bootstrap-and-derived-contrasts`` are
#: green, and a red cell removes only its own kind.  Until then every longitudinal bootstrap
#: is a diagnostic: ``bootstrap sd`` and ``percentile range``.
LICENSED_BOOTSTRAP_DESIGNS: frozenset[str] = frozenset()
''',
        ),
        (
            '''            result = attach_bootstrap(
                result, bootstrap, inferential=LONGITUDINAL_BOOTSTRAP_INFERENTIAL
            )''',
            '''            kind = bootstrap_design_kind(prepared, folds, regimens, model)
            result = attach_bootstrap(
                result, bootstrap, inferential=kind in LICENSED_BOOTSTRAP_DESIGNS
            )''',
        ),
        (
            '''def _refit_bound(''',
            '''def bootstrap_design_kind(
    data: LongitudinalData,
    folds: Folds,
    regimens: Sequence[RegimenSpec],
    msm: Any,
) -> str | None:
    """The design kind a registered bootstrap study could license, or ``None``.

    A kind is ``"<outcome>/<fit>"``: the outcome ``end_of_study`` or ``survival``, and the fit
    ``in_sample``, ``cross_fit`` or ``cluster``.  Only a binary outcome, static regimens, one
    event and no weights or working model have a kind; every other fit returns ``None``, which
    no study licenses.

    Parameters
    ----------
    data : LongitudinalData
        The prepared data of the fit.
    folds : Folds
        The outer fold assignment of the fit.
    regimens : sequence of RegimenSpec
        The resolved regimens.
    msm : object or None
        The evaluated working model, or ``None``.

    Returns
    -------
    str or None
        The kind, or ``None`` for a design no study measures.
    """
    if (
        msm is not None
        or data.is_competing
        or data.is_weighted
        or data.family != "binomial"
        or not all(isinstance(regimen, Regimen) for regimen in regimens)
    ):
        return None
    outcome = "survival" if data.is_survival else "end_of_study"
    if data.cluster is not None:
        fit = "cluster"
    elif folds.n_folds > 1:
        fit = "cross_fit"
    else:
        fit = "in_sample"
    return f"{outcome}/{fit}"


def _refit_bound(''',
        ),
        (
            '''from .regimen import (
    DynamicRegimen,
    Plan,''',
            '''from .regimen import (
    DynamicRegimen,
    Plan,
    Regimen,''',
        ),
        (
            '''        view: str = "risk",
        name: str | None = None,
    ) -> ParameterEstimate:
        """The risk ratio or odds ratio of two regimen levels, with log-scale inference.''',
            '''        view: Literal["risk", "survival"] = "risk",
        name: str | None = None,
    ) -> ParameterEstimate:
        """The risk ratio or odds ratio of two regimen levels, with log-scale inference.''',
        ),
        (
            '''        return ratio_contrast(
            self.estimates,
            numerator,
            denominator,
            kind=kind,
            complement=view == "survival",
            n=self.n,
            cluster=self.data.cluster,
            alpha=self.config.alpha_sig,
            name=name or self._ratio_name(numerator, denominator, kind, view),
        )''',
            '''        derived = ratio_contrast(
            self.estimates,
            numerator,
            denominator,
            kind=kind,
            complement=view == "survival",
            n=self.n,
            cluster=self.data.cluster,
            alpha=self.config.alpha_sig,
            name=name or self._ratio_name(numerator, denominator, kind, view),
        )
        return with_derived_bootstrap(
            derived,
            self.estimates,
            self.bootstrap,
            (numerator, denominator),
            ratio_function(kind, complement=view == "survival"),
        )''',
        ),
        (
            '''        return smooth_contrast(
            self.estimates,
            function,
            names,
            n=self.n,
            cluster=self.data.cluster,
            alpha=self.config.alpha_sig,
            name=name,
            scale=scale,
            gradient=gradient,
            transform=transform,
        )''',
            '''        derived = smooth_contrast(
            self.estimates,
            function,
            names,
            n=self.n,
            cluster=self.data.cluster,
            alpha=self.config.alpha_sig,
            name=name,
            scale=scale,
            gradient=gradient,
            transform=transform,
        )
        return with_derived_bootstrap(derived, self.estimates, self.bootstrap, names, function)''',
        ),
        (
            '''        return linear_functional(
            self.estimates,
            weights,
            constant=constant,
            n=self.n,
            cluster=self.data.cluster,
            alpha=self.config.alpha_sig,
            name=name
            or parameter_name("rmst_regimen", arm=_index(label, None, int(horizon), True)),
            scale=scale,
        )''',
            '''        derived = linear_functional(
            self.estimates,
            weights,
            constant=constant,
            n=self.n,
            cluster=self.data.cluster,
            alpha=self.config.alpha_sig,
            name=name
            or parameter_name("rmst_regimen", arm=_index(label, None, int(horizon), True)),
            scale=scale,
        )
        return with_derived_bootstrap(
            derived,
            self.estimates,
            self.bootstrap,
            tuple(weights),
            linear_function(tuple(weights.values()), constant),
        )''',
        ),
        (
            '''        return linear_functional(
            self.estimates,
            weights,
            n=self.n,
            cluster=self.data.cluster,
            alpha=self.config.alpha_sig,
            name=name
            or parameter_name("rmtl_regimen", arm=_index(label, chosen, int(horizon), True)),
            scale=scale,
        )''',
            '''        derived = linear_functional(
            self.estimates,
            weights,
            n=self.n,
            cluster=self.data.cluster,
            alpha=self.config.alpha_sig,
            name=name
            or parameter_name("rmtl_regimen", arm=_index(label, chosen, int(horizon), True)),
            scale=scale,
        )
        return with_derived_bootstrap(
            derived,
            self.estimates,
            self.bootstrap,
            tuple(weights),
            linear_function(tuple(weights.values())),
        )''',
        ),
    ],
)

# ------------------------------------------------------------ tmle.py (rule 4)
edit(
    "estimators/tmle.py",
    [
        (
            "            result = attach_bootstrap(result, bootstrap)\n",
            "            result = attach_bootstrap(\n"
            "                result, bootstrap, inferential=POINT_BOOTSTRAP_INFERENTIAL\n"
            "            )\n",
        ),
    ],
)
p = root / "estimators/tmle.py"
s = p.read_text(encoding="utf-8")
anchor = "\n\nclass TMLE"
assert s.count(anchor) >= 1
i = s.index(anchor)
s = (
    s[:i]
    + '''

#: Whether the point-treatment full-refit bootstrap's percentile interval is published as
#: inference.  It shipped as inference before the registered study
#: ``full-refit-bootstrap-and-derived-contrasts`` measured it.  A red ``boot_ate_point_tmle``
#: cell sets this to ``False``, so the interval then publishes as a diagnostic.
POINT_BOOTSTRAP_INFERENTIAL = True'''
    + s[i:]
)
p.write_text(s, encoding="utf-8", newline="\n")
print("ok")
