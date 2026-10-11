from pathlib import Path

root = Path("C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x20/src/cleverly")
p = root / "longitudinal/estimator.py"
s = p.read_text(encoding="utf-8")


def sub(old: str, new: str, count: int = 1) -> None:
    global s
    assert s.count(old) == count, (old[:80], s.count(old))
    s = s.replace(old, new)


sub(
    '''from ..inference.influence import (
    ParameterEstimate,
    Scale,
    make_estimate,
    spread_name,
)''',
    '''from ..inference.bootstrap import BootstrapResult
from ..inference.delta import Transform
from ..inference.influence import (
    ParameterEstimate,
    Scale,
    bootstrap_line,
    make_estimate,
    spread_name,
)''',
)
sub(
    '''from ..inference.results import (
    estimate_covariance,
    estimate_curves,
    reported_status,''',
    '''from ..inference.results import (
    RatioKind,
    estimate_covariance,
    estimate_curves,
    linear_functional,
    ratio_contrast,
    refuse_odds_ratio,
    reported_status,''',
)

# One constant for the multi-cause survival-view refusal.
sub(
    '''#: The head name of a *contrast* between two regimens, whatever the outcome is.''',
    '''#: Why a fit with two or more causes has no survival view.  One text for
#: :meth:`LongitudinalResult.curve` and :meth:`LongitudinalResult.ratio`.
SURVIVAL_VIEW_COMPETING_REFUSAL = (
    "a competing-risk fit reports one cumulative incidence per cause, and 1 - one cause's "
    "incidence is not all-cause survival. Event-free survival is 1 - the sum of the "
    "cause-specific incidences; use incidence_total() to inspect that sum"
)

#: The head name of a *contrast* between two regimens, whatever the outcome is.''',
)
sub(
    '''        if scale == "survival" and len(self.config.causes) > 1:
            raise ValueError(
                "a competing-risk fit reports one cumulative incidence per cause, and "
                "1 - one cause's incidence is not all-cause survival. Event-free survival "
                "is 1 - the sum of the cause-specific incidences; use incidence_total() to "
                "inspect that sum"
            )''',
    '''        if scale == "survival" and len(self.config.causes) > 1:
            raise ValueError(SURVIVAL_VIEW_COMPETING_REFUSAL)''',
)

# bootstrap field.
sub(
    '''    #: Unfitted state for a complete bound-dependent recursion.
    replay_recipe: _LongitudinalReplayRecipe = field(kw_only=True)''',
    '''    #: The full-refit bootstrap draws, ``None`` unless ``n_bootstrap > 0``.  A replayed
    #: fit never reruns the bootstrap.
    bootstrap: BootstrapResult | None = None
    #: Unfitted state for a complete bound-dependent recursion.
    replay_recipe: _LongitudinalReplayRecipe = field(kw_only=True)''',
)
sub(
    '''    fitted_method : str
        Method identity stamped by the estimator.
    replay_recipe : object''',
    '''    fitted_method : str
        Method identity stamped by the estimator.
    bootstrap : BootstrapResult or None
        The full-refit bootstrap draws, when ``n_bootstrap > 0`` was requested.
    replay_recipe : object''',
)
sub(
    '''    cleverly.LongitudinalTreatment : The design that names these nodes.

    Examples''',
    '''    cleverly.LongitudinalTreatment : The design that names these nodes.
    LongitudinalResult.ratio : The risk ratio or odds ratio of two regimens.
    LongitudinalResult.rmst : The restricted mean survival time of a regimen.

    Examples''',
)

# contrast(transform=) plus the new methods.
sub(
    '''        name: str | None = None,
        scale: Scale = "difference",
        gradient: Callable[[FloatArray], FloatArray] | None = None,
    ) -> ParameterEstimate:
        """Return a smooth contrast with joint delta-method inference.

        Parameters
        ----------
        function : callable
            Smooth scalar function of the selected estimates.
        names : sequence of str
            Aliases passed to ``function`` in order.
        name : str or None
            Alias for the derived estimate.
        scale : str
            Reported scale of the derived estimate.
        gradient : callable or None
            Analytic gradient. ``None`` uses central differences.
''',
    '''        name: str | None = None,
        scale: Scale = "difference",
        gradient: Callable[[FloatArray], FloatArray] | None = None,
        transform: Transform | None = None,
    ) -> ParameterEstimate:
        """Return a smooth contrast with joint delta-method inference.

        Parameters
        ----------
        function : callable
            Smooth scalar function of the selected estimates.
        names : sequence of str
            Aliases passed to ``function`` in order.
        name : str or None
            Alias for the derived estimate.
        scale : str
            Reported scale of the derived estimate. With ``transform=`` it must be
            ``"level"`` or ``"difference"``.
        gradient : callable or None
            Analytic gradient. ``None`` uses central differences.
        transform : Transform or None
            The map the interval and the test are computed on, as for
            :meth:`cleverly.estimators.TMLEResult.contrast`.
''',
)
sub(
    '''            name=name,
            scale=scale,
            gradient=gradient,
        )

    def _names(self, names: Sequence[str] | None) -> tuple[str, ...]:
        return select_estimates(self.estimates, names)
''',
    '''            name=name,
            scale=scale,
            gradient=gradient,
            transform=transform,
        )

    def _levels(self) -> dict[tuple[str, str | None, int], str]:
        """``(regimen, cause, horizon) -> name`` of every reported level.

        Read from the index composed when each name was built, never parsed.
        """
        index = self.parameter_index or {}
        return {
            key: name
            for name, key in index.items()
            if name in self.estimates and self.estimates[name].scale == "level"
        }

    def _refuse_curve_functional(self, what: str) -> None:
        """Refuse a functional of the survival curve on a fit that reports no curve."""
        if self.msm is not None:
            reported = "the coefficients of a working model"
        elif not self.data.is_survival:
            reported = f"one end-of-study mean of {self.data.outcome_name!r}"
        else:
            return
        raise ValueError(
            f"{what} sums a survival curve, and this fit reports {reported}. Declare an "
            "outcome sequence to estimate a curve"
        )

    def ratio(
        self,
        numerator: str,
        denominator: str,
        *,
        kind: RatioKind = "rr",
        view: str = "risk",
        name: str | None = None,
    ) -> ParameterEstimate:
        """The risk ratio or odds ratio of two regimen levels, with log-scale inference.

        The ratio of two ``ey_regimen`` means, of two ``risk_regimen`` risks at one
        horizon, or of two ``cif_regimen`` incidences at one cause and horizon. The
        interval is computed on the log scale and exponentiated, as
        ``lmtp_contrast(type = "rr")`` and ``type = "or"`` in R ``lmtp`` 1.5.4 compute
        it. ``view="survival"`` takes the ratio of :math:`1 - F` instead of :math:`F`.
        The ratio inherits the inference status of its inputs.

        Parameters
        ----------
        numerator : str
            The name of the level in the numerator.
        denominator : str
            The name of the level in the denominator.
        kind : {"rr", "or"}, default="rr"
            A ratio of the levels, or a ratio of their odds. On an end-of-study fit
            ``"or"`` needs a binary outcome.
        view : {"risk", "survival"}, default="risk"
            Whether to take the ratio of the risks or of the survival probabilities.
        name : str or None, default=None
            The name of the derived estimate. ``None`` composes
            ``rr_regimen[a vs b @ t=h]`` from the parameter index when both inputs are
            levels at one cause and horizon, and ``rr[<numerator> vs <denominator>]``
            otherwise.

        Returns
        -------
        ParameterEstimate
            The ratio, on the ``"ratio"`` scale.

        Raises
        ------
        CapabilityError
            When ``kind="or"`` and an end-of-study outcome is not binary.
        ValueError
            When an input is not a level, when ``view="survival"`` is requested of an
            end-of-study fit or of a fit with two or more causes, or when this fit
            reports the coefficients of a working model.

        See Also
        --------
        cleverly.inference.ParameterEstimate.wald_test : Test the ratio at a null.

        Examples
        --------
        >>> from sklearn.linear_model import LogisticRegression
        >>> from cleverly.datasets import make_longitudinal
        >>> from cleverly.longitudinal import LTMLE
        >>> frame, _ = make_longitudinal(n=200, seed=0, binary_outcome=True)
        >>> result = LTMLE(
        ...     {"always": 1, "never": 0},
        ...     n_folds=1,
        ...     outcome_learner=LogisticRegression(max_iter=1000),
        ...     treatment_learner=LogisticRegression(max_iter=1000),
        ...     censoring_learner=LogisticRegression(max_iter=1000),
        ... ).fit(
        ...     frame,
        ...     outcome="Y",
        ...     treatment=["A1", "A2"],
        ...     baseline=["W1", "W2"],
        ...     time_varying=[[], ["L2"]],
        ...     censoring=["C1", "C2"],
        ... )
        >>> rr = result.ratio("ey_regimen[always]", "ey_regimen[never]")
        >>> rr.name, rr.scale
        ('rr_regimen[always vs never]', 'ratio')
        """
        if view not in ("risk", "survival"):
            raise ValueError(f"view must be 'risk' or 'survival'; got {view!r}")
        if self.msm is not None:
            raise ValueError(
                "this fit reports the coefficients of a working model, and a ratio of two "
                "coefficients is not a ratio of two regimen means. Use result.contrast() "
                "for a function of the coefficients"
            )
        survival = self.data.is_survival
        if view == "survival":
            if not survival:
                raise ValueError(
                    "an end-of-study fit reports means, not a survival curve. Drop view="
                )
            if len(self.config.causes) > 1:
                raise ValueError(SURVIVAL_VIEW_COMPETING_REFUSAL)
        if kind == "or" and not survival:
            refuse_odds_ratio(self.config.family)
        return ratio_contrast(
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

    def _ratio_name(self, numerator: str, denominator: str, kind: str, view: str) -> str:
        """The structured name of a regimen ratio, composed forward from the index."""
        prefix = "survival_" if view == "survival" else ""
        index = self.parameter_index or {}
        top, bottom = index.get(numerator), index.get(denominator)
        levels = set(self._levels().values())
        if (
            top is not None
            and bottom is not None
            and numerator in levels
            and denominator in levels
            and top[1:] == bottom[1:]
        ):
            label = f"{top[0]} vs {bottom[0]}"
            arm = _index(label, top[1], top[2], self.data.is_survival)
            return parameter_name(f"{prefix}{kind}_regimen", arm=arm)
        return f"{prefix}{kind}[{numerator} vs {denominator}]"

    def _risk_names(
        self, regimen: str, horizon: int, causes: Sequence[str | None], what: str
    ) -> list[str]:
        """The names of the levels at horizons ``1`` to ``horizon - 1``, one per cause."""
        n_times = self.data.n_times
        if (
            isinstance(horizon, bool)
            or not isinstance(horizon, (int, np.integer))
            or not 2 <= horizon <= n_times + 1
        ):
            raise ValueError(
                f"horizon must be an integer from 2 to {n_times + 1}; {what} up to t=1 is "
                "the constant 1"
            )
        levels = self._levels()
        regimens = sorted({key[0] for key in levels})
        if regimen not in regimens:
            raise KeyError(f"unknown regimen {regimen!r}; this fit reports {regimens}")
        reported = sorted({key[2] for key in levels if key[0] == regimen})
        missing = [t for t in range(1, int(horizon)) if t not in reported]
        if missing:
            raise ValueError(
                f"{what} up to t={horizon} needs the risk at every horizon 1 to "
                f"{horizon - 1}, and this fit reports {reported}. Refit with horizons=None "
                f"or include {missing}"
            )
        return [
            levels[(regimen, cause, t)] for t in range(1, int(horizon)) for cause in causes
        ]

    def rmst(
        self,
        regimen: str,
        horizon: int,
        *,
        versus: str | None = None,
        name: str | None = None,
    ) -> ParameterEstimate:
        r"""The restricted mean survival time of a regimen up to a horizon.

        With :math:`T` the node of the first event and :math:`F(t)` the reported risk,

        .. math::

            \\mathrm{RMST}(\\tau) = E[\\min(T, \\tau)]
            = \\tau - \\sum_{t=1}^{\\tau - 1} F(t),

        with the curve :math:`-\\sum_{t=1}^{\\tau-1} IC_{F(t)}`. The unit is the node
        index. For nodes spaced :math:`\\Delta` apart, the RMST in calendar time is
        :math:`\\Delta \\times \\mathrm{RMST}`. On a competing-risk fit, :math:`F` is the
        sum of the cause-specific incidences. The estimate inherits the inference status
        of the risks it sums.

        Parameters
        ----------
        regimen : str
            The regimen label.
        horizon : int
            The restriction time :math:`\\tau`, an integer from 2 to ``n_times + 1``.
        versus : str or None, default=None
            A second regimen. The result is then the difference of the two RMSTs.
        name : str or None, default=None
            The name of the derived estimate. ``None`` gives
            ``rmst_regimen[a @ t=tau]`` or ``rmst_regimen[a vs b @ t=tau]``.

        Returns
        -------
        ParameterEstimate
            A ``"level"`` estimate, or a ``"difference"`` estimate with ``versus=``.

        Raises
        ------
        ValueError
            When the fit reports no survival curve, when the horizon is outside the
            range, or when the fit omits a horizon below it.

        Examples
        --------
        >>> from sklearn.linear_model import LogisticRegression
        >>> from cleverly.datasets import make_longitudinal_survival
        >>> from cleverly.longitudinal import LTMLE
        >>> frame, _ = make_longitudinal_survival(n=300, seed=0)
        >>> result = LTMLE(
        ...     {"always": 1, "never": 0},
        ...     n_folds=1,
        ...     outcome_learner=LogisticRegression(max_iter=1000),
        ...     treatment_learner=LogisticRegression(max_iter=1000),
        ...     censoring_learner=LogisticRegression(max_iter=1000),
        ... ).fit(
        ...     frame,
        ...     outcome=["Y1", "Y2"],
        ...     treatment=["A1", "A2"],
        ...     baseline=["W1", "W2"],
        ...     time_varying=[[], ["L2"]],
        ...     censoring=["C1", "C2"],
        ... )
        >>> rmst = result.rmst("always", 3, versus="never")
        >>> rmst.name, rmst.scale
        ('rmst_regimen[always vs never @ t=3]', 'difference')
        """
        self._refuse_curve_functional("RMST")
        causes: tuple[str | None, ...] = self.data.cause_labels or (None,)
        names = self._risk_names(regimen, horizon, causes, "RMST")
        weights = dict.fromkeys(names, -1.0)
        constant = float(horizon)
        label = regimen
        scale: Scale = "level"
        if versus is not None:
            for other in self._risk_names(versus, horizon, causes, "RMST"):
                weights[other] = weights.get(other, 0.0) + 1.0
            constant = 0.0
            label = f"{regimen} vs {versus}"
            scale = "difference"
        return linear_functional(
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

    def rmtl(
        self,
        regimen: str,
        horizon: int,
        cause: str | None = None,
        *,
        versus: str | None = None,
        name: str | None = None,
    ) -> ParameterEstimate:
        r"""The restricted mean time lost to one cause, up to a horizon.

        With :math:`J` the cause of the first event and :math:`F_j(t)` its reported
        cumulative incidence,

        .. math::

            \\mathrm{RMTL}_j(\\tau) = E[(\\tau - \\min(T, \\tau)) 1\\{J = j\\}]
            = \\sum_{t=1}^{\\tau - 1} F_j(t),

        with the curve :math:`\\sum_{t=1}^{\\tau-1} IC_{F_j(t)}`. On a one-event fit it
        is :math:`\\tau - \\mathrm{RMST}(\\tau)`. The unit is the node index.

        Parameters
        ----------
        regimen : str
            The regimen label.
        horizon : int
            The restriction time :math:`\\tau`, an integer from 2 to ``n_times + 1``.
        cause : str or None, default=None
            The cause. Required on a fit with two or more causes.
        versus : str or None, default=None
            A second regimen. The result is then the difference of the two RMTLs.
        name : str or None, default=None
            The name of the derived estimate. ``None`` gives
            ``rmtl_regimen[a, cause @ t=tau]``, or ``rmtl_regimen[a @ t=tau]`` on a
            one-event fit.

        Returns
        -------
        ParameterEstimate
            A ``"level"`` estimate, or a ``"difference"`` estimate with ``versus=``.

        Raises
        ------
        ValueError
            When the fit reports no survival curve, when the horizon is outside the
            range, when the fit omits a horizon below it, or when the cause is missing
            or unknown.

        Examples
        --------
        >>> from sklearn.linear_model import LogisticRegression
        >>> from cleverly.datasets import make_longitudinal_survival
        >>> from cleverly.longitudinal import LTMLE
        >>> frame, _ = make_longitudinal_survival(n=300, seed=0)
        >>> result = LTMLE(
        ...     {"always": 1, "never": 0},
        ...     n_folds=1,
        ...     outcome_learner=LogisticRegression(max_iter=1000),
        ...     treatment_learner=LogisticRegression(max_iter=1000),
        ...     censoring_learner=LogisticRegression(max_iter=1000),
        ... ).fit(
        ...     frame,
        ...     outcome=["Y1", "Y2"],
        ...     treatment=["A1", "A2"],
        ...     baseline=["W1", "W2"],
        ...     time_varying=[[], ["L2"]],
        ...     censoring=["C1", "C2"],
        ... )
        >>> lost = result.rmtl("always", 3)
        >>> rmst = result.rmst("always", 3)
        >>> round(lost.psi + rmst.psi, 12)
        3.0
        """
        self._refuse_curve_functional("RMTL")
        declared = self.data.cause_labels
        if cause is None:
            if len(declared) > 1:
                raise ValueError(
                    f"this fit declares the causes {list(declared)}; name one with cause="
                )
            chosen: str | None = declared[0] if declared else None
        else:
            if cause not in declared:
                raise ValueError(
                    f"unknown cause {cause!r}; this fit declares {list(declared)}"
                    if declared
                    else "this fit declares no causes; leave cause=None for its one event"
                )
            chosen = cause
        names = self._risk_names(regimen, horizon, (chosen,), "RMTL")
        weights = dict.fromkeys(names, 1.0)
        label = regimen
        scale: Scale = "level"
        if versus is not None:
            for other in self._risk_names(versus, horizon, (chosen,), "RMTL"):
                weights[other] = weights.get(other, 0.0) - 1.0
            label = f"{regimen} vs {versus}"
            scale = "difference"
        return linear_functional(
            self.estimates,
            weights,
            n=self.n,
            cluster=self.data.cluster,
            alpha=self.config.alpha_sig,
            name=name
            or parameter_name("rmtl_regimen", arm=_index(label, chosen, int(horizon), True)),
            scale=scale,
        )

    def _names(self, names: Sequence[str] | None) -> tuple[str, ...]:
        return select_estimates(self.estimates, names)
''',
)

# summary: bootstrap block after simultaneous bands.
sub(
    '''            for name, (low, high) in self.simultaneous.bands.items():
                lines.append(f"    {name}  [{low:.4f}, {high:.4f}]")
        if not self.converged:''',
    '''            for name, (low, high) in self.simultaneous.bands.items():
                lines.append(f"    {name}  [{low:.4f}, {high:.4f}]")
        if self.bootstrap is not None:
            lines.append("")
            lines.append(
                f"  full-refit bootstrap ({self.bootstrap.resampling} resampling, "
                f"{self.bootstrap.n_requested - self.bootstrap.n_failed} usable replicates, "
                f"{self.bootstrap.n_failed} failed):"
            )
            for name, estimate in self.estimates.items():
                if estimate.bootstrap is not None:
                    lines.append(f"    {name}  {bootstrap_line(estimate)}")
        if not self.converged:''',
)

# Replay: strip the bootstrap on both sides.
sub(
    '''    return (
        _exact_replay_equal(result.estimates, replay.estimates)
        and _exact_replay_equal(result.fits, replay.fits)''',
    '''    # A replay never reruns the bootstrap, so the summaries are stripped on both sides.
    # ``_exact_replay_equal`` recurses into every dataclass field and would otherwise
    # refuse every bootstrapped fit.
    fitted = {name: replace(e, bootstrap=None) for name, e in result.estimates.items()}
    replayed = {name: replace(e, bootstrap=None) for name, e in replay.estimates.items()}
    return (
        _exact_replay_equal(fitted, replayed)
        and _exact_replay_equal(result.fits, replay.fits)''',
)
p.write_text(s, encoding="utf-8", newline="\n")
print("ok")
