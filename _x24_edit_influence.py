from pathlib import Path

p = Path("src/cleverly/inference/influence.py")
s = p.read_text(encoding="utf-8")


def sub(old: str, new: str) -> None:
    global s
    assert s.count(old) == 1, old[:80]
    s = s.replace(old, new)


sub(
    """from .._inference_status import (
    InferenceStatus,
    status_record,
    supplies_inference,
)""",
    """from .._inference_status import (
    T_REFERENCE_BOOTSTRAP_NOTE,
    InferenceStatus,
    status_record,
    supplies_inference,
)""",
)
sub(
    "from .cluster import influence_variance, stacked_second_moment_variance\n",
    "from .cluster import (\n    cluster_reference_df,\n    influence_variance,\n"
    "    stacked_second_moment_variance,\n)\n",
)
sub(
    """    log_ratio_influence,
    normal_ci,
    wald_statistic,
)""",
    """    log_ratio_influence,
    wald_ci,
    wald_statistic,
)""",
)
sub(
    """    "CorrectionParts",
    "CovarianceRule",""",
    """    "ClusterReference",
    "CorrectionParts",
    "CovarianceRule",""",
)
sub(
    """    "bootstrap_column",
    "bootstrap_line",""",
    """    "bootstrap_column",
    "bootstrap_is_diagnostic",
    "bootstrap_line",""",
)
sub(
    """    "make_estimate",
    "median_estimates",""",
    """    "make_estimate",
    "median_estimates",
    "minimum_reference_df",""",
)

# --- bootstrap label --------------------------------------------------------------------
sub(
    '''def bootstrap_line(estimate: ParameterEstimate) -> str:
    """The printed bootstrap spread and percentile interval of one estimate.

    One body for both result summaries. The labels come from
    :func:`~cleverly.inference.influence.bootstrap_column`, so a fit whose status supplies
    no inference, or whose bootstrap is not licensed as inference, prints ``bootstrap sd``
    and a percentile range.
''',
    '''def bootstrap_is_diagnostic(estimate: ParameterEstimate) -> bool:
    """Whether the bootstrap of an estimate is published as a diagnostic.

    The one rule. A bootstrap is a diagnostic when the estimate's status supplies no
    inference, when the estimate carries a Student t reference
    (:attr:`ParameterEstimate.reference_df`), or when no registered study licenses its
    percentile interval (:attr:`BootstrapSummary.inferential`). No result validates the
    cluster bootstrap below 40 clusters, which is where a t reference applies.

    Parameters
    ----------
    estimate : ParameterEstimate
        An estimate that carries a bootstrap summary.

    Returns
    -------
    bool
        ``True`` when the summary prints a percentile range and ``to_dict`` publishes the
        diagnostic names.
    """
    summary = estimate.bootstrap
    licensed = summary is not None and summary.inferential
    return not (estimate.supplies_inference and estimate.reference_df is None and licensed)


def bootstrap_line(estimate: ParameterEstimate) -> str:
    """The printed bootstrap spread and percentile interval of one estimate.

    One body for both result summaries. The labels come from
    :func:`~cleverly.inference.influence.bootstrap_column` under
    :func:`bootstrap_is_diagnostic`, so a fit whose status supplies no inference, an
    estimate with a t reference, or a bootstrap not licensed as inference prints
    ``bootstrap sd`` and a percentile range.
''',
)
sub(
    '''    label = bootstrap_column("bootstrap se", estimate.inference, summary.inferential)
    spread = f"{label} {summary.std_error:.4g}  "
    if label == "bootstrap se":
        return f"{spread}percentile CI [{low:.5g}, {high:.5g}]"
    # A percentile interval is a confidence interval, and this estimate reports none. The
    # same two numbers are printed as a range under the diagnostic framing, rather than
    # the bootstrap being refused outright.
    note = (
        status_record(estimate.inference).bootstrap_note
        if not estimate.supplies_inference
        else UNLICENSED_BOOTSTRAP_NOTE
    )''',
    '''    label = bootstrap_column(
        "bootstrap se", estimate.inference, not bootstrap_is_diagnostic(estimate)
    )
    spread = f"{label} {summary.std_error:.4g}  "
    if label == "bootstrap se":
        return f"{spread}percentile CI [{low:.5g}, {high:.5g}]"
    # A percentile interval is a confidence interval, and this estimate reports none. The
    # same two numbers are printed as a range under the diagnostic framing, rather than
    # the bootstrap being refused outright.
    if not estimate.supplies_inference:
        note = status_record(estimate.inference).bootstrap_note
    elif estimate.reference_df is not None:
        note = T_REFERENCE_BOOTSTRAP_NOTE
    else:
        note = UNLICENSED_BOOTSTRAP_NOTE''',
)

# --- WaldTest ---------------------------------------------------------------------------
sub(
    '''    statistic : float
        The Wald statistic.
    pvalue : float
        The two-sided normal p-value.
    scale : {"level", "difference", "ratio", "fraction"}
        The reported scale of the estimate.
    """

    name: str
    null: float
    null_inference_value: float
    statistic: float
    pvalue: float
    scale: Scale
''',
    '''    statistic : float
        The Wald statistic.
    pvalue : float
        The two-sided p-value, on the normal reference or on the Student t reference of
        the estimate.
    scale : {"level", "difference", "ratio", "fraction"}
        The reported scale of the estimate.
    reference_df : int or None, default=None
        The degrees of freedom of the t reference, as
        :attr:`ParameterEstimate.reference_df` gives them. ``None`` for the normal
        reference.
    """

    name: str
    null: float
    null_inference_value: float
    statistic: float
    pvalue: float
    scale: Scale
    reference_df: int | None = None
''',
)

# --- stamp ------------------------------------------------------------------------------
sub(
    '''def stamp_inference(
    estimates: Mapping[str, ParameterEstimate], status: InferenceStatus
) -> dict[str, ParameterEstimate]:
    """Give each estimate of a report the status its configuration gives.

    The one stamp. Under a non-inferential ``status`` every estimate declares ``status``.
    Under ``"influence_curve"`` every estimate keeps the status it was built with.
    ``TMLE._retarget_detailed`` applies it to the fit's estimates, and
    :meth:`~cleverly.estimators.CVTargeting.stamped` to both fold-level reports.

    Parameters
    ----------
    estimates : mapping of str to ParameterEstimate
        The report, keyed by estimand.
    status : str
        One of :data:`InferenceStatus`.

    Returns
    -------
    dict of str to ParameterEstimate
        ``estimates`` in the same order. Under ``"influence_curve"`` each estimate is
        returned as it was given. Under any other status each estimate is a copy that
        declares ``status``. Every array and number is unchanged.
    """
    if supplies_inference(status):
        return dict(estimates)
    return {name: replace(estimate, inference=status) for name, estimate in estimates.items()}
''',
    '''@dataclass(frozen=True)
class ClusterReference:
    """The rows each estimate of a clustered report reads, for its Student t reference.

    A builder records which rows an estimate reads, and the stamp turns that record into
    degrees of freedom. An estimate named in :attr:`stratum_of` reads the rows of its
    baseline stratum. Every other estimate reads every row.

    Parameters
    ----------
    cluster : ndarray of int
        The cluster label of each row.
    weights : ndarray of float or None, default=None
        The observation weight of each row, or ``None`` for an unweighted fit.
    strata : ndarray of int or None, default=None
        The baseline stratum code of each row, or ``None`` for a fit without strata.
    stratum_of : mapping of str to int, default={}
        The stratum code of each stratum estimate, keyed by estimate name.
    """

    cluster: IntArray
    weights: FloatArray | None = None
    strata: IntArray | None = None
    stratum_of: Mapping[str, int] = MappingProxyType({})

    def reference_df(self, name: str) -> int | None:
        """The degrees of freedom of the estimate called ``name``.

        Parameters
        ----------
        name : str
            The estimate name.

        Returns
        -------
        int or None
            :func:`~cleverly.inference.cluster.cluster_reference_df` over the rows the
            estimate reads.
        """
        code = self.stratum_of.get(name)
        if code is None:
            return cluster_reference_df(self.cluster, self.weights)
        assert self.strata is not None
        return cluster_reference_df(self.cluster, self.weights, rows=self.strata == code)


def stamp_inference(
    estimates: Mapping[str, ParameterEstimate],
    status: InferenceStatus,
    reference: ClusterReference | None = None,
) -> dict[str, ParameterEstimate]:
    """Give each estimate of a report the status and the reference its configuration gives.

    The one stamp. Under a non-inferential ``status`` every estimate declares ``status``
    and keeps the normal reference of its diagnostic. Under ``"influence_curve"`` every
    estimate keeps the status it was built with, and, when ``reference`` is given, takes
    the degrees of freedom of the rows it reads. ``TMLE._retarget_detailed`` applies it to
    the fit's estimates, and :meth:`~cleverly.estimators.CVTargeting.stamped` to both
    fold-level reports.

    Parameters
    ----------
    estimates : mapping of str to ParameterEstimate
        The report, keyed by estimand.
    status : str
        One of :data:`InferenceStatus`.
    reference : ClusterReference or None, default=None
        The rows each estimate reads, on a clustered fit. ``None`` keeps every
        :attr:`ParameterEstimate.reference_df` as built.

    Returns
    -------
    dict of str to ParameterEstimate
        ``estimates`` in the same order. Under any other status each estimate is a copy
        that declares ``status``. Every array and number is unchanged.
    """
    if not supplies_inference(status):
        return {
            name: replace(estimate, inference=status, reference_df=None)
            for name, estimate in estimates.items()
        }
    if reference is None:
        return dict(estimates)
    return {
        name: replace(estimate, reference_df=reference.reference_df(name))
        for name, estimate in estimates.items()
    }


def minimum_reference_df(estimates: Sequence[ParameterEstimate]) -> int | None:
    """The degrees of freedom of an estimate derived from ``estimates``.

    The smallest of the inputs' degrees of freedom, with the normal reference counting as
    infinite. The Welch-Satterthwaite degrees of freedom of a combination is never below
    the smallest input's, so the minimum is conservative. A contrast within one fit reads
    the same cluster totals as its inputs, and the minimum equals their common value.

    Parameters
    ----------
    estimates : sequence of ParameterEstimate
        The inputs of the derived estimate.

    Returns
    -------
    int or None
        The smallest :attr:`ParameterEstimate.reference_df`, or ``None`` when every input
        uses the normal reference.
    """
    values = [estimate.reference_df for estimate in estimates if estimate.reference_df is not None]
    return min(values) if values else None
''',
)

# --- ParameterEstimate ------------------------------------------------------------------
sub(
    '''    transform : Transform or None
        A monotone map that the interval and the test are computed on, set by
        ``contrast(..., transform=)``. ``None`` for every estimate a fit reports.

    Attributes''',
    '''    transform : Transform or None
        A monotone map that the interval and the test are computed on, set by
        ``contrast(..., transform=)``. ``None`` for every estimate a fit reports.
    reference_df : int or None
        Degrees of freedom of the Student t reference of :attr:`ci`, :attr:`pvalue` and
        :attr:`plugin_interval`, or ``None`` for the normal reference. A clustered fit
        with fewer than 40 clusters with positive weight mass sets it to the cluster
        count minus 2, per estimate.

    Attributes''',
)
sub(
    """    inference: InferenceStatus = "influence_curve"
    transform: Transform | None = None

    def _plugin_std_error(self) -> float:""",
    """    inference: InferenceStatus = "influence_curve"
    transform: Transform | None = None
    reference_df: int | None = None

    def _plugin_std_error(self) -> float:""",
)
sub(
    """        center = self.inference_value
        if self.transform is not None:
            low, high = normal_ci(center, self._plugin_std_error(), self.alpha)""",
    """        center = self.inference_value
        df = self.reference_df
        if self.transform is not None:
            low, high = wald_ci(center, self._plugin_std_error(), self.alpha, df=df)""",
)
sub(
    """        if self.scale == "ratio":
            low, high = normal_ci(center, self._plugin_std_error(), self.alpha)
            return (float(np.exp(low)), float(np.exp(high)))
        return normal_ci(center, self._plugin_std_error(), self.alpha)""",
    """        if self.scale == "ratio":
            low, high = wald_ci(center, self._plugin_std_error(), self.alpha, df=df)
            return (float(np.exp(low)), float(np.exp(high)))
        return wald_ci(center, self._plugin_std_error(), self.alpha, df=df)""",
)
sub(
    """        statistic, pvalue = wald_statistic(self.inference_value, mapped, self._plugin_std_error())
        return WaldTest(
            name=self.name,
            null=reported,
            null_inference_value=mapped,
            statistic=statistic,
            pvalue=pvalue,
            scale=self.scale,
        )""",
    """        statistic, pvalue = wald_statistic(
            self.inference_value, mapped, self._plugin_std_error(), df=self.reference_df
        )
        return WaldTest(
            name=self.name,
            null=reported,
            null_inference_value=mapped,
            statistic=statistic,
            pvalue=pvalue,
            scale=self.scale,
            reference_df=self.reference_df,
        )""",
)
sub(
    """        transform's scale. Exactly one of ``std_err`` and
        ``inference`` is always present, so a programmatic consumer has a total test.
""",
    """        transform's scale. An estimate with a Student t reference adds ``reference_df``,
        and its bootstrap columns take the diagnostic names. Exactly one of ``std_err`` and
        ``inference`` is always present, so a programmatic consumer has a total test.
""",
)
sub(
    """        row.update(self.spread_columns())
        row["scale"] = self.scale""",
    """        row.update(self.spread_columns())
        if self.reference_df is not None:
            row["reference_df"] = self.reference_df
        row["scale"] = self.scale""",
)
sub(
    """        if self.bootstrap is not None:
            licensed = self.bootstrap.inferential
            for key""",
    """        if self.bootstrap is not None:
            licensed = not bootstrap_is_diagnostic(self)
            for key""",
)
sub(
    """        low, high = self.ci
        return (
            f"{self.name}: {self.psi:.5g} (se {self.std_error:.4g}, "
            f"{(1 - self.alpha) * 100:g}% CI [{low:.5g}, {high:.5g}], p={self.pvalue:.3g})"
        )""",
    """        low, high = self.ci
        reference = "" if self.reference_df is None else f"t({self.reference_df}) "
        return (
            f"{self.name}: {self.psi:.5g} (se {self.std_error:.4g}, "
            f"{reference}{(1 - self.alpha) * 100:g}% CI [{low:.5g}, {high:.5g}], "
            f"p={self.pvalue:.3g})"
        )""",
)

# --- make_estimate ----------------------------------------------------------------------
sub(
    """    covariance_rule: CovarianceRule = "centered",
    inference: InferenceStatus = "influence_curve",
) -> ParameterEstimate:
    \"\"\"Assemble a :class:`ParameterEstimate`, computing its variance under its rule.""",
    """    covariance_rule: CovarianceRule = "centered",
    inference: InferenceStatus = "influence_curve",
    reference_df: int | None = None,
) -> ParameterEstimate:
    \"\"\"Assemble a :class:`ParameterEstimate`, computing its variance under its rule.""",
)
sub(
    """        is the ordinary case, so a caller that does not pass it builds an inferential
        estimate.

    Returns
    -------
    ParameterEstimate
        The estimate, declaring ``covariance_rule`` and ``inference``.""",
    """        is the ordinary case, so a caller that does not pass it builds an inferential
        estimate.
    reference_df : int or None, default=None
        Degrees of freedom of a Student t reference, which a derived estimate computes
        with :func:`minimum_reference_df`. ``None`` takes the normal reference. A fitted
        report's own estimates take theirs from :func:`stamp_inference`.

    Returns
    -------
    ParameterEstimate
        The estimate, declaring ``covariance_rule``, ``inference`` and ``reference_df``.""",
)
sub(
    """        covariance_rule=covariance_rule,
        inference=inference,
    )


def median_estimates(""",
    """        covariance_rule=covariance_rule,
        inference=inference,
        reference_df=reference_df if supplies_inference(inference) else None,
    )


def median_estimates(""",
)
sub(
    """            covariance_rule=parts[0].covariance_rule,
            inference=parts[0].inference,
        )
    return out""",
    """            covariance_rule=parts[0].covariance_rule,
            inference=parts[0].inference,
            reference_df=minimum_reference_df(parts),
        )
    return out""",
)
p.write_text(s, encoding="utf-8", newline="\n")
print("ok")
