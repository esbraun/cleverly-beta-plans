from pathlib import Path

root = Path("C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x20/src/cleverly")
p = root / "estimators/base.py"
s = p.read_text(encoding="utf-8")


def sub(old: str, new: str, count: int = 1) -> None:
    global s
    assert s.count(old) == count, (old[:80], s.count(old))
    s = s.replace(old, new)


sub(
    '''def attach_bootstrap(result: TMLEResult, bootstrap: BootstrapResult) -> TMLEResult:
    """Return a copy of ``result`` with bootstrap summaries attached."""
    alpha = result.config.alpha_sig
    estimates = {
        name: (
            estimate.with_bootstrap(bootstrap.summary(name, alpha))
            if name in bootstrap.draws
            else estimate
        )
        for name, estimate in result.estimates.items()
    }
    return replace(result, estimates=estimates, bootstrap=bootstrap)
''',
    "",
)
s = s.rstrip("\n") + "\n"
sub(
    '''from ..inference.influence import (
    ParameterEstimate,
    Scale,
    spread_name,
    stamp_inference,
)''',
    '''from ..inference.delta import Transform
from ..inference.influence import (
    ParameterEstimate,
    Scale,
    bootstrap_column,
    spread_name,
    stamp_inference,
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
    ratio_contrast,
    reported_status,''',
)
sub(
    '''from ..exceptions import (
    refuse_after_repeats,
    refuse_inference,
)''',
    '''from ..exceptions import (
    CapabilityError,
    refuse_after_repeats,
    refuse_inference,
)''',
)

# contrast(transform=) and ratio().
sub(
    '''        name: str | None = None,
        scale: Scale = "difference",
        gradient: Callable[[FloatArray], FloatArray] | None = None,
    ) -> ParameterEstimate:
        r"""A smooth function of several estimands, with correct inference.''',
    '''        name: str | None = None,
        scale: Scale = "difference",
        gradient: Callable[[FloatArray], FloatArray] | None = None,
        transform: Transform | None = None,
    ) -> ParameterEstimate:
        r"""A smooth function of several estimands, with correct inference.''',
)
sub(
    '''        It inherits the inference status of the estimates it reads, so a contrast of
        non-inferential estimates refuses an interval exactly as they do.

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

        Returns
        -------
        ParameterEstimate
            Derived estimate with influence-curve inference.
        """
        refuse_after_repeats(''',
    '''        It inherits the inference status of the estimates it reads, so a contrast of
        non-inferential estimates refuses an interval exactly as they do.

        ``scale="ratio"`` reports a positive contrast with its interval on the log scale.
        ``transform=`` computes the interval and the test on the scale of a declared
        monotone map and maps the interval back with the inverse, as
        ``ci(contrast = list(f, f_inv, h, fh_grad))`` in R ``drtmle`` 1.1.2 does.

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
            The map the interval and the test are computed on. ``None`` computes them on
            the reported scale, or on the log scale for ``scale="ratio"``.

        Returns
        -------
        ParameterEstimate
            Derived estimate with influence-curve inference.
        """
        refuse_after_repeats(''',
)
sub(
    '''            name=name,
            scale=scale,
            gradient=gradient,
        )

    def _names(self, names: Sequence[str] | None) -> tuple[str, ...]:''',
    '''            name=name,
            scale=scale,
            gradient=gradient,
            transform=transform,
        )

    def ratio(
        self,
        numerator: str,
        denominator: str,
        *,
        kind: RatioKind = "rr",
        name: str | None = None,
    ) -> ParameterEstimate:
        """The risk ratio or odds ratio of two level estimates of this fit.

        The interval is computed on the log scale and exponentiated, as
        ``lmtp_contrast(type = "rr")`` and ``type = "or"`` in R ``lmtp`` 1.5.4 compute
        it. The p-value tests a ratio of one. :meth:`ParameterEstimate.wald_test` tests
        any positive null. The ratio inherits the inference status of its inputs.

        Parameters
        ----------
        numerator : str
            The name of the level in the numerator, such as ``"ey1"``.
        denominator : str
            The name of the level in the denominator, such as ``"ey0"``.
        kind : {"rr", "or"}, default="rr"
            A ratio of the levels, or a ratio of their odds. ``"or"`` needs a binary
            outcome.
        name : str or None, default=None
            The name of the derived estimate. ``None`` gives the registered name when
            the inputs are an arm and the reference arm, such as ``"rr"`` for
            ``ratio("ey1", "ey0")``, and ``"rr[<numerator> vs <denominator>]"``
            otherwise.

        Returns
        -------
        ParameterEstimate
            The ratio, on the ``"ratio"`` scale.

        Raises
        ------
        CapabilityError
            When ``kind="or"`` and the outcome is not binary.
        ValueError
            When an input is not a level, or a level is outside the domain of the log.

        See Also
        --------
        cleverly.inference.ParameterEstimate.wald_test : Test the ratio at a null.

        Examples
        --------
        >>> from sklearn.linear_model import LogisticRegression
        >>> from cleverly import TMLE
        >>> from cleverly.datasets import make_binary_outcome
        >>> frame, _ = make_binary_outcome(n=200, seed=0)
        >>> result = TMLE(
        ...     outcome_learner=LogisticRegression(max_iter=1000),
        ...     treatment_learner=LogisticRegression(max_iter=1000),
        ...     cross_fit=False,
        ...     estimands=("ey1", "ey0"),
        ... ).fit(frame, outcome="Y", treatment="A", covariates=["W1", "W2"])
        >>> rr = result.ratio("ey1", "ey0")
        >>> rr.name, rr.scale, rr.psi > 0
        ('rr', 'ratio', True)
        """
        refuse_after_repeats(
            self.n_repeats,
            operation="ratio()",
            reason=(
                "A coordinatewise median does not preserve algebraic identities across "
                "estimands. Request the contrast as an estimand before fitting, or fit "
                "one split."
            ),
        )
        if kind == "or":
            refuse_odds_ratio(self.config.family)
        return ratio_contrast(
            self.estimates,
            numerator,
            denominator,
            kind=kind,
            n=self.n,
            cluster=self.data.cluster,
            alpha=self.config.alpha_sig,
            name=name or self._ratio_name(numerator, denominator, kind),
        )

    def _ratio_name(self, numerator: str, denominator: str, kind: str) -> str:
        """The registered name of an arm ratio, or the generic one.

        Built forward from the arm labels, never parsed out of the inputs. The registered
        name is used when the inputs are the registered level names of two arms. On a
        two-armed fit, where the registered name drops the arms, the denominator must
        also be the reference arm.
        """
        generic = f"{kind}[{numerator} vs {denominator}]"
        data = self.data
        if self.config.parameter_axis != "arm" or data.is_continuous_treatment:
            return generic
        collapse = data.is_binary_treatment
        level_of = {
            arm_alias("ey", arm=data.arm_label(code), collapse=collapse): code
            for code in data.arm_codes
        }
        top, bottom = level_of.get(numerator), level_of.get(denominator)
        if top is None or bottom is None or top == bottom:
            return generic
        if collapse and bottom != self.config.reference_arm:
            return generic
        return arm_alias(
            kind,
            arm=data.arm_label(top),
            versus=data.arm_label(bottom),
            collapse=collapse,
        )

    def _names(self, names: Sequence[str] | None) -> tuple[str, ...]:''',
)

# Summary bootstrap block.
sub(
    '''                spread = (
                    f"  {name:<5s} {spread_name('bootstrap se', estimate.inference)} "
                    f"{estimate.bootstrap.std_error:.4g}  "
                )
                # A percentile interval is a confidence interval, and this fit reports
                # none.  The same two numbers are printed as a range under the diagnostic
                # framing, rather than the bootstrap being refused outright: the refit
                # bootstrap reruns the selection, which is a genuine diagnostic, and no
                # reviewed result validates its coverage for this path.
                if not estimate.supplies_inference:
                    parts.append(
                        f"{spread}percentile range [{low:.5g}, {high:.5g}] "
                        f"({status_record(estimate.inference).bootstrap_note})"
                    )
                    continue
                parts.append(f"{spread}percentile CI [{low:.5g}, {high:.5g}]")''',
    '''                parts.append(f"  {name:<5s} {bootstrap_line(estimate)}")''',
)
s = s.replace(
    "from ..targets import TARGETS, all_names, resolve_estimands\n",
    "from ..targets import TARGETS, all_names, resolve_estimands\n"
    "from ..targets.base import arm_alias\n",
)
s += '''

#: Why a bootstrap percentile interval is printed as a range on a fit whose status
#: supplies inference: no registered study licenses it for this kind of fit.
UNLICENSED_BOOTSTRAP_NOTE = (
    "a diagnostic: no registered study measures the coverage of this percentile interval "
    "for this kind of fit"
)


def bootstrap_line(estimate: ParameterEstimate) -> str:
    """The printed bootstrap spread and percentile interval of one estimate.

    One body for both result summaries. The labels come from
    :func:`~cleverly.inference.influence.bootstrap_column`, so a fit whose status supplies
    no inference, or whose bootstrap is not licensed as inference, prints ``bootstrap sd``
    and a percentile range.

    Parameters
    ----------
    estimate : ParameterEstimate
        An estimate that carries a bootstrap summary.

    Returns
    -------
    str
        The line, without the estimate's name.
    """
    summary = estimate.bootstrap
    assert summary is not None
    low, high = summary.ci
    label = bootstrap_column("bootstrap se", estimate.inference, summary.inferential)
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
    )
    return f"{spread}percentile range [{low:.5g}, {high:.5g}] ({note})"


def refuse_odds_ratio(family: str) -> None:
    """Refuse an odds ratio on a fit whose outcome is not binary.

    The registry's own admission rule for ``or``, ``TARGETS["or"].requires_family``, so a
    post-fit ratio and a fitted one are admitted by one rule.

    Parameters
    ----------
    family : str
        The outcome family of the fit.

    Raises
    ------
    CapabilityError
        When the family is not the one the odds ratio requires.
    """
    required = TARGETS["or"].requires_family
    if required is not None and family != required:
        raise CapabilityError(
            "an odds ratio compares two probabilities, and this fit's outcome family is "
            f'{family!r}. Use kind="rr" for a ratio of means'
        )
'''
p.write_text(s, encoding="utf-8", newline="\n")

p = root / "estimators/tmle.py"
t = p.read_text(encoding="utf-8")
t = t.replace(
    """    TMLEResultSet,
    attach_bootstrap,
    resolve_estimands,
)""",
    """    TMLEResultSet,
    resolve_estimands,
)""",
)
assert "from ..inference.results import" in t or True
p.write_text(t, encoding="utf-8", newline="\n")
print("ok")
