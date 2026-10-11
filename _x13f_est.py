from pathlib import Path

ROOT = Path(r"C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x13")


def edit(rel: str, old: str, new: str, count: int = 1) -> None:
    p = ROOT / rel
    s = p.read_text(encoding="utf-8")
    assert s.count(old) == count, (rel, old[:70], s.count(old))
    p.write_bytes(s.replace(old, new).encode("utf-8"))


E = "src/cleverly/longitudinal/estimator.py"

# -- the per-parameter stamp in _estimates
edit(
    E,
    """    for fit in fits.values():
        name = parameter_name(head, arm=_index(fit.regimen.label, fit.cause, fit.horizon, survival))
        index[name] = (fit.regimen.label, fit.cause, fit.horizon)
        contributors[name] = (fit,)
        estimates[name] = make_estimate(
            name,
            scaler.unscale_level(fit.psi_scaled),
            scaler.unscale_influence(fit.influence_curve_scaled),
            n=data.n,
            cluster=data.cluster,
            scale="level",
            alpha=alpha_sig,
            inference=inference,
            reference_df=reference_df,
        )""",
    """    for fit in fits.values():
        name = parameter_name(head, arm=_index(fit.regimen.label, fit.cause, fit.horizon, survival))
        index[name] = (fit.regimen.label, fit.cause, fit.horizon)
        contributors[name] = (fit,)
        estimates[name] = make_estimate(
            name,
            scaler.unscale_level(fit.psi_scaled),
            scaler.unscale_influence(fit.influence_curve_scaled),
            n=data.n,
            cluster=data.cluster,
            scale="level",
            alpha=alpha_sig,
            inference=_parameter_status(inference, fit),
            reference_df=reference_df,
        )""",
)
edit(
    E,
    """        estimates[name] = make_estimate(
            name,
            scaler.unscale_difference(fit.psi_scaled - base.psi_scaled),
            scaler.unscale_influence(fit.influence_curve_scaled - base.influence_curve_scaled),
            n=data.n,
            cluster=data.cluster,
            scale="difference",
            alpha=alpha_sig,
            inference=inference,
            reference_df=reference_df,
        )""",
    """        estimates[name] = make_estimate(
            name,
            scaler.unscale_difference(fit.psi_scaled - base.psi_scaled),
            scaler.unscale_influence(fit.influence_curve_scaled - base.influence_curve_scaled),
            n=data.n,
            cluster=data.cluster,
            scale="difference",
            alpha=alpha_sig,
            inference=_parameter_status(inference, fit, base),
            reference_df=reference_df,
        )""",
)
edit(
    E,
    """def _msm_estimates(
    data: LongitudinalData,""",
    """def _parameter_status(inference: InferenceStatus, *read: RegimenFit) -> InferenceStatus:
    \"\"\"The status of a parameter that reads ``read``: the fit's, or the constant-node one.

    A fit with a node regression read as a constant 0 or 1 (:func:`constant_nodes`) has an
    identically zero curve term at that node, so its plug-in standard error leaves that
    node's variance out.  The parameter, and a contrast that reads it, take
    ``"constant_node_plugin"``.  A fit status that withholds inference already, such as
    ``"few_cluster_plugin"``, comes first in the table and so stays.
    \"\"\"
    if any(constant_nodes(fit) for fit in read):
        return precedent_status((inference, "constant_node_plugin"))
    return inference


def constant_node_parameters(result: LongitudinalResult) -> tuple[str, ...]:
    \"\"\"The reported parameters that take the ``"constant_node_plugin"`` status.

    Parameters
    ----------
    result : LongitudinalResult
        A fitted longitudinal result.

    Returns
    -------
    tuple of str
        The parameter names, in report order.
    \"\"\"
    return tuple(
        name
        for name, estimate in result.estimates.items()
        if estimate.inference == "constant_node_plugin"
    )


def _msm_estimates(
    data: LongitudinalData,""",
)

# -- bands over the parameters that supply inference
edit(
    E,
    """        if not self.simultaneous or len(estimates) < 2:
            return None
        if not supplies_inference(status):
            return None""",
    """        if not supplies_inference(status):
            return None
        # A parameter with its own non-inferential status, such as a constant-node risk,
        # stays out of the band, which is then a joint statement over the others.
        estimates = {
            name: estimate for name, estimate in estimates.items() if estimate.supplies_inference
        }
        if not self.simultaneous or len(estimates) < 2:
            return None""",
)
