from pathlib import Path

p = Path("C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x20/src/cleverly/inference/influence.py")
s = p.read_text(encoding="utf-8")


def sub(old: str, new: str, count: int = 1) -> None:
    global s
    assert s.count(old) == count, (old[:80], s.count(old))
    s = s.replace(old, new)


sub(
    "from .delta import log_odds_ratio_influence, log_ratio_influence, normal_ci, two_sided_pvalue\n",
    "from .delta import (\n"
    "    Transform,\n"
    "    log_odds_ratio_influence,\n"
    "    log_ratio_influence,\n"
    "    normal_ci,\n"
    "    wald_statistic,\n"
    ")\n",
)
sub(
    '    "Scale",\n    "atc_estimate",',
    '    "Scale",\n    "WaldTest",\n    "atc_estimate",',
)
sub(
    '    "ratio_estimates",\n    "reduced_correction_parts",',
    '    "ratio_estimates",\n    "bootstrap_column",\n    "reduced_correction_parts",',
)

# bootstrap_column helper, after spread_name.
sub(
    '''    if supplies_inference(status):
        return name
    return _DIAGNOSTIC_NAMES[name]


def stamp_inference(''',
    '''    if supplies_inference(status):
        return name
    return _DIAGNOSTIC_NAMES[name]


def bootstrap_column(name: str, status: InferenceStatus, inferential: bool) -> str:
    """The name a bootstrap column is published under.

    A bootstrap column keeps its inferential name only when the estimate's status supplies
    inference *and* a registered study licenses the percentile interval for the fit that
    produced it (:attr:`BootstrapSummary.inferential`). Otherwise it takes the diagnostic
    name of :data:`_DIAGNOSTIC_NAMES`. :func:`spread_name` keeps its one key, the status.

    Parameters
    ----------
    name : str
        The inferential name, such as ``"bootstrap_ci_lower"`` or ``"bootstrap se"``.
    status : str
        The inference status of the estimate. One of :data:`InferenceStatus`.
    inferential : bool
        Whether the bootstrap summary licenses its interval as inference.

    Returns
    -------
    str
        ``name``, or its diagnostic name.
    """
    if supplies_inference(status) and inferential:
        return name
    return _DIAGNOSTIC_NAMES[name]


@dataclass(frozen=True)
class WaldTest:
    """A two-sided Wald test of one estimate against a declared null value.

    The statistic is ``(inference_value - null_inference_value) / std_error``, with both
    values on the estimate's inference scale. That is the log scale for a ratio and the
    scale of the transform for a transformed contrast. This is the statistic of
    ``wald_test(null = )`` in R ``drtmle`` 1.1.2 (``R/test.R``, lines 85 to 183).

    Parameters
    ----------
    name : str
        The name of the tested estimate.
    null : float
        The null value on the reported scale, as the caller wrote it.
    null_inference_value : float
        The null value on the inference scale.
    statistic : float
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


def stamp_inference(''',
)

# ParameterEstimate docstring: the transform parameter and the wald_test See Also.
sub(
    '''        :attr:`plugin_interval` report the retained diagnostic.

    Attributes
    ----------
    std_error : float''',
    '''        :attr:`plugin_interval` report the retained diagnostic.
    transform : Transform or None
        A monotone map that the interval and the test are computed on, set by
        ``contrast(..., transform=)``. ``None`` for every estimate a fit reports.

    Attributes
    ----------
    std_error : float''',
)
sub(
    '''    cleverly.inference.simultaneous_bands : Joint bands over several of these.

    Examples''',
    '''    cleverly.inference.simultaneous_bands : Joint bands over several of these.
    cleverly.inference.WaldTest : What :meth:`wald_test` returns at a declared null.

    Examples''',
)
sub(
    '''    >>> estimate.ci[0] < estimate.ci[1]
    True
    """

    name: str''',
    '''    >>> estimate.ci[0] < estimate.ci[1]
    True

    Test the estimate against a declared null value:

    >>> test = estimate.wald_test(null=1.0)
    >>> test.null, test.pvalue < 1.0
    (1.0, True)
    """

    name: str''',
)
sub(
    '''    inference: InferenceStatus = "influence_curve"

    def _plugin_std_error(self) -> float:''',
    '''    inference: InferenceStatus = "influence_curve"
    transform: Transform | None = None

    def _plugin_std_error(self) -> float:''',
)
sub(
    '''        center = self.inference_value
        if self.scale == "ratio":
            low, high = normal_ci(center, self._plugin_std_error(), self.alpha)
            return (float(np.exp(low)), float(np.exp(high)))
        return normal_ci(center, self._plugin_std_error(), self.alpha)

    def _plugin_pvalue(self) -> float:
        """The two-sided p-value of the plug-in curve, under any inference status.

        One body for :attr:`pvalue` and for the rejection rate
        :class:`~cleverly.validation.CoverageStudy` measures, so a study that measures the
        diagnostic evaluates the refused property's arithmetic rather than a second rule.
        """
        return two_sided_pvalue(self.inference_value, self._plugin_std_error())
''',
    '''        center = self.inference_value
        if self.transform is not None:
            low, high = normal_ci(center, self._plugin_std_error(), self.alpha)
            if not (np.isfinite(low) and np.isfinite(high)):
                return (float("nan"), float("nan"))
            # Sorted, so a decreasing transform still gives an ordered interval.
            mapped = sorted((float(self.transform.inverse(low)), float(self.transform.inverse(high))))
            return (mapped[0], mapped[1])
        if self.scale == "ratio":
            low, high = normal_ci(center, self._plugin_std_error(), self.alpha)
            return (float(np.exp(low)), float(np.exp(high)))
        return normal_ci(center, self._plugin_std_error(), self.alpha)

    def _null_inference_value(self, null: float | None) -> tuple[float, float]:
        """The null on the reported scale and on the inference scale."""
        if null is None:
            null = 1.0 if self.scale == "ratio" else 0.0
            if self.transform is not None:
                mapped = float(self.transform.forward(null))
                if not np.isfinite(mapped):
                    raise ValueError(
                        f"the default null {null:g} has no value under the transform "
                        f"{self.transform.name!r}. Call wald_test(null=...) with a null "
                        "inside the transform's domain"
                    )
                return float(null), mapped
            return float(null), 0.0
        null = float(null)
        if self.transform is not None:
            mapped = float(self.transform.forward(null))
            if not np.isfinite(mapped):
                raise ValueError(
                    f"the null {null:g} has no value under the transform "
                    f"{self.transform.name!r}; pass a null inside the transform's domain"
                )
            return null, mapped
        if self.scale == "ratio":
            if not null > 0.0:
                raise ValueError(f"a ratio-scale null must be positive; got {null:g}")
            return null, float(np.log(null))
        return null, null

    def _plugin_wald_test(self, null: float | None) -> WaldTest:
        """The Wald test of the plug-in curve, under any inference status.

        One body for :meth:`wald_test`, :attr:`pvalue` and the rejection rate
        :class:`~cleverly.validation.CoverageStudy` measures, so a study that measures the
        diagnostic evaluates the refused property's arithmetic rather than a second rule.
        """
        reported, mapped = self._null_inference_value(null)
        statistic, pvalue = wald_statistic(
            self.inference_value, mapped, self._plugin_std_error()
        )
        return WaldTest(
            name=self.name,
            null=reported,
            null_inference_value=mapped,
            statistic=statistic,
            pvalue=pvalue,
            scale=self.scale,
        )

    def _plugin_pvalue(self) -> float:
        """The two-sided p-value at the scale's default null, under any inference status."""
        return self._plugin_wald_test(None).pvalue
''',
)
sub(
    '''        if self.scale == "ratio":
            if self.log_psi is None:
                raise ValueError("a ratio-scale estimate requires log_psi for inference")
            return float(self.log_psi)
        return float(self.psi)''',
    '''        if self.transform is not None:
            return float(self.transform.forward(self.psi))
        if self.scale == "ratio":
            if self.log_psi is None:
                raise ValueError("a ratio-scale estimate requires log_psi for inference")
            return float(self.log_psi)
        return float(self.psi)''',
)
sub(
    '''        The null is zero for a level, difference or fraction and one for a ratio
        (i.e. zero on the log scale).

        Raises
        ------
        CapabilityError
            When :attr:`supplies_inference` is ``False``. This fit reports no
            p-value.
        """
        refuse_inference(self.inference, operation=".pvalue")
        return self._plugin_pvalue()
''',
    '''        The null is zero for a level, difference or fraction and one for a ratio
        (i.e. zero on the log scale). A transformed estimate maps that null through its
        transform. The value is ``wald_test().pvalue``, from the same body.

        Raises
        ------
        CapabilityError
            When :attr:`supplies_inference` is ``False``. This fit reports no
            p-value.
        """
        refuse_inference(self.inference, operation=".pvalue")
        return self._plugin_pvalue()

    def wald_test(self, null: float | None = None) -> WaldTest:
        """Test the estimate against a declared null value.

        The statistic is computed on the inference scale. A ratio's null is mapped to the
        log scale, and a transformed estimate's null is mapped through its transform.

        Parameters
        ----------
        null : float or None, default=None
            The null value on the reported scale. ``None`` takes the scale's default:
            zero for a level, difference or fraction, and one for a ratio.

        Returns
        -------
        WaldTest
            The statistic and its two-sided p-value. At ``null=None`` its p-value is
            :attr:`pvalue`.

        Raises
        ------
        CapabilityError
            When :attr:`supplies_inference` is ``False``. The fit reports no test.
        ValueError
            When a ratio-scale null is not positive, or a transformed estimate's null has
            no value under its transform.

        Examples
        --------
        >>> import numpy as np
        >>> from cleverly.inference import make_estimate
        >>> estimate = make_estimate("ey1", 0.4, np.array([0.1, -0.1, 0.2, -0.2]), n=4)
        >>> test = estimate.wald_test(null=0.4)
        >>> test.statistic, test.pvalue
        (0.0, 1.0)
        """
        refuse_inference(self.inference, operation=".wald_test()")
        return self._plugin_wald_test(null)
''',
)
sub(
    '''        row["scale"] = self.scale
        if self.log_psi is not None:
            row["log_psi"] = self.log_psi
        if self.bootstrap is not None:
            row[spread_name("bootstrap_std_err", self.inference)] = self.bootstrap.std_error
            row[spread_name("bootstrap_ci_lower", self.inference)] = self.bootstrap.ci[0]
            row[spread_name("bootstrap_ci_upper", self.inference)] = self.bootstrap.ci[1]
        return row''',
    '''        row["scale"] = self.scale
        if self.log_psi is not None:
            row["log_psi"] = self.log_psi
        if self.transform is not None:
            row["transform"] = self.transform.name
            row["transform_psi"] = self.inference_value
        if self.bootstrap is not None:
            licensed = self.bootstrap.inferential
            for key, value in (
                ("bootstrap_std_err", self.bootstrap.std_error),
                ("bootstrap_ci_lower", self.bootstrap.ci[0]),
                ("bootstrap_ci_upper", self.bootstrap.ci[1]),
            ):
                row[bootstrap_column(key, self.inference, licensed)] = value
        return row''',
)
sub(
    '''        ``bootstrap_ci_lower`` and ``bootstrap_ci_upper``. Exactly one of ``std_err`` and''',
    '''        ``bootstrap_ci_lower`` and ``bootstrap_ci_upper``. The bootstrap columns take the
        same diagnostic names when :attr:`BootstrapSummary.inferential` is ``False``. A
        transformed estimate adds ``transform`` and ``transform_psi``, the estimate on the
        transform's scale. Exactly one of ``std_err`` and''',
)
sub(
    '''    draws : ndarray
        The finite replicate estimates.
    """

    std_error: float
    ci: tuple[float, float]
    ci_one_sided_lower: float
    ci_one_sided_upper: float
    n_replicates: int
    n_failed: int
    draws: FloatArray
''',
    '''    draws : ndarray
        The finite replicate estimates.
    inferential : bool, default=True
        Whether a registered study licenses the percentile interval as inference for the
        fit that produced it. ``False`` publishes the columns under their diagnostic
        names, through :func:`bootstrap_column`, at every status.
    """

    std_error: float
    ci: tuple[float, float]
    ci_one_sided_lower: float
    ci_one_sided_upper: float
    n_replicates: int
    n_failed: int
    draws: FloatArray
    inferential: bool = True
''',
)
p.write_text(s, encoding="utf-8", newline="\n")
print("ok")
