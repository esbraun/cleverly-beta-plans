def check_policy_support(
    policies: PolicySet,
    density: ConditionalDensity | None,
    treatment: FloatArray,
    *,
    propensity: FloatArray | None = None,
    mechanisms: Sequence[FloatArray] = (),
    absolute_score_weights: FloatArray | None = None,
    equations: tuple[str, ...] = (),
    n_repeats: int = 1,
    folds: Folds | None = None,
) -> dict[str, PolicySupport]:
    """Per-policy overlap, in the vocabulary :mod:`cleverly.interventions.support` uses.

    The quantity a policy's positivity rests on is not a propensity but the *ratio*
    :math:`g^d(a \\mid w) / g(a \\mid w)`: it is what multiplies each residual, so its tail
    is where one row starts to dominate the estimating equation.  A randomized policy's
    ratio is the weighted mean of its components' ratios.

    ``mechanisms`` are the further ``(n, C + 1)`` denominators a fit declared -- the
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
    density : ConditionalDensity or None
        The estimated density the ratios were built from, on a continuous treatment.
    treatment : ndarray
        ``(n,)`` observed dose, or level code on a categorical treatment.
    propensity : ndarray or None
        ``(n, K)`` fitted probabilities, on a categorical treatment.
    mechanisms : sequence of ndarray
        Further ``(n, C + 1)`` denominators the fit declared. Only column ``0``,
        the value at the row's own dose, is read.
    absolute_score_weights : ndarray or None
        Fitted ``abs(w_i * H_ij)`` columns, in component order. ``None`` records an
        omission.
    equations : tuple of str
        Fitted score-equation names, in component order.
    n_repeats : int
        Number of stored cross-fitting draws. The retained weights and the fold means
        describe draw 1.
    folds : Folds or None
        The partition the mechanism was cross-fitted over, which sets the rows of each
        :attr:`PolicySupport.fold_mean_ratio` entry. ``None`` reads every row as one fold.

    Returns
    -------
    dict of str to PolicySupport
        One record per policy, keyed by its report label.
    """
    a = np.asarray(treatment, dtype=float).reshape(-1)
    rows = np.arange(a.size)
    g: FloatArray | None = None
    if density is not None:
        observed_density = density.density_at(a)
    else:
        if propensity is None:
            raise ValueError("check_policy_support needs a density or a propensity")
        g = np.asarray(propensity, dtype=float)
        observed_density = g[rows, a.astype(np.int64)]
    at_observed = [np.asarray(m, dtype=float)[:, 0] for m in mechanisms]
    denominator = np.ones(a.size)
    for values in at_observed:
        denominator = denominator * values
    labels = tuple(policies.names)
    score_loads: dict[str, _InterventionLoadRow]
    if policies.mixing is None:
        score_loads, load_omission = _intervention_loads(
            labels, absolute_score_weights, equations, a.size, n_repeats
        )
    else:
        score_loads, load_omission = {}, "randomized_policy_components"
    held_out = [rows] if folds is None else [test for _, test in folds]
    weights = policies.weights
    policy_ratio = policies.policy_ratio
    out: dict[str, PolicySupport] = {}
    for index, name in enumerate(policies.names):
        ratio = np.asarray(policy_ratio[:, index], dtype=float)
        weight = ratio / denominator
        finite = weight[np.isfinite(weight)]
        ess = effective_sample_size(finite, on_degenerate=0.0)
        mine = [int(c) for c in np.flatnonzero(weights[index] > 0.0)]
        moved = float(sum(weights[index, c] * np.mean(policies.moved[:, c]) for c in mine))
        if density is not None:
            assigned = [density.density_at(policies.shifted[:, c]) for c in mine]
        else:
            assert g is not None
            assigned = [g[rows, policies.shifted[:, c].astype(np.int64)] for c in mine]
        out[name] = PolicySupport(
            name=name,
            policy=policies.descriptions[index],
            min_density=float(observed_density.min()),
            ratio_quantiles={q: float(np.quantile(finite, q)) for q in _QUANTILES},
            max_ratio=float(finite.max()) if finite.size else 0.0,
            effective_sample_size=ess,
            ess_ratio=ess / a.size if a.size else 0.0,
            moved_fraction=moved,
            unsupported=int(sum(np.sum(values <= 0.0) for values in assigned)),
            mean_ratio=float(np.mean(ratio)),
            fold_mean_ratio=tuple(float(np.mean(ratio[test])) for test in held_out),
            min_mechanism=float(denominator.min()) if at_observed else None,
            score_load=score_loads.get(name),
            score_load_omission=load_omission,
        )
    return out
