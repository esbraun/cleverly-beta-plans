def _warn_outside_support(shift: Shift, shifted: FloatArray, observed: FloatArray) -> None:
    """Warn when assigned doses leave either end of the observed range."""
    smallest, largest = float(np.min(observed)), float(np.max(observed))
    excursions = (
        ("below", smallest, float(np.mean(shifted < smallest))),
        ("above", largest, float(np.mean(shifted > largest))),
    )
    for direction, boundary, fraction in excursions:
        if not fraction:
            continue
        if direction == "below":
            description = (
                f"assigns {fraction:.1%} of rows a dose below the smallest one observed "
                f"({boundary:.3g}). An upper cap cannot prevent lower-support excursions. "
            )
        elif shift.cap is not None:
            description = (
                f"has cap={float(shift.cap):g}, which lies above the largest dose "
                f"observed ({boundary:.3g}), and {fraction:.1%} of rows are assigned "
                "a dose above it. "
            )
        else:
            description = (
                f"has cap=None, and {fraction:.1%} of rows are assigned a dose above "
                f"the largest one observed ({boundary:.3g}). "
            )
        warnings.warn(
            f"shift {shift.name!r} {description}"
            "The outcome regression is extrapolating there. Identification requires the policy "
            "to preserve conditional treatment support; a cap alone does not establish this.",
            PositivityWarning,
            stacklevel=4,
        )


# ------------------------------------------------------------------ diagnostics


@dataclass(frozen=True)
class PolicySupport:
    """Overlap for one shift: how hard the density ratio is working, and where it fails.

    Parameters
    ----------
    name : str
        Report label of the shift.
    delta : float
        The dose shift this row describes.
    cap : float or None
        The declared cap, or ``None`` for an uncapped policy.
    min_density : float
        Smallest estimated density at an observed dose, the denominator of the
        density ratio evaluated at the observed dose.
    ratio_quantiles : dict of float to float
        Quantiles of the density ratio at the observed dose.
    max_ratio : float
        The largest such ratio: how much one row can move the estimate.
    effective_sample_size : float
        Kish effective sample size of those ratios.
    ess_ratio : float
        That size as a share of ``n``.
    capped_fraction : float
        Share of rows the cap held back, which is how much of the population the
        policy leaves at its own dose.
    unsupported : int
        Rows whose shifted dose falls where the estimated density is exactly zero.
        Estimated zeros flag model support failures, not proof of nonidentification.
    mean_ratio : float
        Mean density ratio at the observed dose over every row.  The ratio is the
        density of the supported part of the shifted law relative to the observed law.
        Under the true density its expectation is
        ``P(d(A, W) in the conditional support of g(. | W))``, for capped and uncapped
        policies. It equals 1 when the policy preserves conditional support. An upper
        cap alone does not ensure this for negative shifts or support gaps.
    fold_mean_ratio : tuple of float
        The same mean over the rows each cross-fitting fold holds out, in fold order.
        An in-sample fit has one fold, so the tuple holds :attr:`mean_ratio` alone.  A
        fold mean far from that reference value can signal density estimation error,
        but sampling variation also affects it. The standard error reads that ratio.
        The mean is of the ratio alone, before any mechanism divides it.
    min_mechanism : float or None
        Smallest product of the further mechanisms that divide the covariate beside
        the ratio, or ``None`` when the fit declared neither. When it is not ``None``
        the quantiles and the effective sample size above are of the whole weight.
    score_load : _InterventionLoadRow or None
        Concentration of the exact absolute score weights retained for this shift's
        equation, and the cross-fitting draw it describes. ``None`` means the fitted artifact
        did not supply a usable column. The twelve keys are ``equation``, ``n_total``,
        ``n_targeted``, ``effective``, ``targeted_ratio``, ``total_ratio``, ``top_1pct``,
        ``top_5pct``, ``max_load``, ``zero_load``, ``reported_repeat`` and ``n_repeats``.
    score_load_omission : str or None
        Machine-readable reason why :attr:`score_load` is unavailable.
    """

    name: str
    delta: float
    cap: float | None
    min_density: float
    ratio_quantiles: dict[float, float]
    max_ratio: float
    effective_sample_size: float
    ess_ratio: float
    capped_fraction: float
    unsupported: int
    mean_ratio: float
    fold_mean_ratio: tuple[float, ...]
    #: Smallest :math:`\pi(A, W)\,q_z(A, W)` among the mechanisms that divide the
    #: covariate alongside the ratio, or ``None`` when the fit declared neither.  The
    #: quantiles and ESS above are of the *whole* weight when this is not ``None``.
    min_mechanism: float | None = None
    score_load: _InterventionLoadRow | None = None
    score_load_omission: str | None = None

    def summary(self) -> str:
        """Return a printable summary.

        Returns
        -------
        str
            A printable table, one line per row of the report.
        """
        quantiles = ", ".join(f"{q:.0%}: {v:.3g}" for q, v in sorted(self.ratio_quantiles.items()))
        mechanism = (
            "" if self.min_mechanism is None else f", min mechanism={self.min_mechanism:.3g}"
        )
        label = "ratio" if self.min_mechanism is None else "weight"
        score = format_score_load(self.score_load, style="inline")
        folds = ", ".join(f"{value:.3g}" for value in self.fold_mean_ratio)
        return (
            f"{self.name}: min g(A|W)={self.min_density:.3g}, max {label}={self.max_ratio:.3g}"
            f"{mechanism}, "
            f"ESS={self.effective_sample_size:.0f} ({self.ess_ratio:.1%} of n), "
            f"capped={self.capped_fraction:.1%}, unsupported={self.unsupported}, {score}\n"
            f"    {label} quantiles -- {quantiles}\n"
            f"    mean ratio -- {self.mean_ratio:.3g} overall, per fold {folds} "
            "(under the true density: P(d(A, W) in the conditional support), "
            "equal to 1 when the policy preserves support, for capped and uncapped shifts; "
            "finite-sample means also vary with sampling and density estimation). "
            "Unsupported counts refer to estimated zero density at assigned doses; "
            "these diagnostics do not establish true support or identification."
        )


def check_policy_support(
    policies: PolicySet,
    density: ConditionalDensity,
    treatment: FloatArray,
    *,
    mechanisms: Sequence[FloatArray] = (),
    absolute_score_weights: FloatArray | None = None,
    equations: tuple[str, ...] = (),
    n_repeats: int = 1,
    folds: Folds | None = None,
) -> dict[str, PolicySupport]:
    """Per-shift overlap, in the vocabulary :mod:`cleverly.interventions.support` uses.

    The quantity a shift's positivity rests on is not a propensity but the *ratio*
    :math:`g(a - \\delta \\mid w) / g(a \\mid w)`: it is what multiplies each residual, so
    its tail is where one row starts to dominate the estimating equation.

    ``mechanisms`` are the further ``(n, S + 1)`` denominators a fit declared -- the
    missingness mechanism under ``delta=``, the intermediate density under
    ``intermediate=`` -- of which only column ``0``, the value at the row's own dose, is
    read here.  The weight the estimating equation forms is
    :math:`h_r(A, W) / \\{\\pi(A, W) q_z(A, W)\\}`, so the two reweightings *multiply* and
    an effective sample size taken of the ratio alone understates the strain --
    :mod:`cleverly.sensitivity.positivity` makes the same argument about ``1 / g`` and a
    population weight.  Passing nothing reports the ratio by itself, which is what a fit
    with no such mechanism means.

    Parameters
    ----------
    policies : PolicySet
        The evaluated policies to report on.
    density : ConditionalDensity
        The estimated density the ratios were built from.
    treatment : ndarray
        ``(n,)`` observed dose.
    mechanisms : sequence of ndarray
        Further ``(n, S + 1)`` denominators the fit declared. Only column ``0``,
        the value at the row's own dose, is read.
    absolute_score_weights : ndarray or None
        Fitted ``abs(w_i * H_ij)`` columns, in shift order. ``None`` records an omission.
    equations : tuple of str
        Fitted score-equation names, in shift order.
    n_repeats : int
        Number of stored cross-fitting draws. The retained weights and the fold means
        describe draw 1.
    folds : Folds or None
        The partition the density was cross-fitted over, which sets the rows of each
        :attr:`PolicySupport.fold_mean_ratio` entry. ``None`` reads every row as one fold.

    Returns
    -------
    dict of str to PolicySupport
        One record per shift, keyed by its report label.
    """
    a = np.asarray(treatment, dtype=float).reshape(-1)
    observed_density = density.density_at(a)
    at_observed = [np.asarray(m, dtype=float)[:, 0] for m in mechanisms]
    denominator = np.ones(a.size)
    for values in at_observed:
        denominator = denominator * values
    labels = tuple(policies.names)
    score_loads, load_omission = _intervention_loads(
        labels, absolute_score_weights, equations, a.size, n_repeats
    )
    held_out = [np.arange(a.size)] if folds is None else [test for _, test in folds]
    out: dict[str, PolicySupport] = {}
    for index, name in enumerate(policies.names):
        ratio = np.asarray(policies.ratio[:, index], dtype=float)
        weight = ratio / denominator
        finite = weight[np.isfinite(weight)]
        ess = effective_sample_size(finite, on_degenerate=0.0)
        out[name] = PolicySupport(
            name=name,
            delta=policies.deltas[index],
            cap=policies.caps[index],
            min_density=float(observed_density.min()),
            ratio_quantiles={q: float(np.quantile(finite, q)) for q in _QUANTILES},
            max_ratio=float(finite.max()) if finite.size else 0.0,
            effective_sample_size=ess,
            ess_ratio=ess / a.size if a.size else 0.0,
            capped_fraction=float(np.mean(policies.capped[:, index])),
            unsupported=int(np.sum(density.density_at(policies.shifted[:, index]) <= 0.0)),
            mean_ratio=float(np.mean(ratio)),
            fold_mean_ratio=tuple(float(np.mean(ratio[rows])) for rows in held_out),
            min_mechanism=float(denominator.min()) if at_observed else None,
            score_load=score_loads.get(name),
            score_load_omission=load_omission,
        )
    return out
