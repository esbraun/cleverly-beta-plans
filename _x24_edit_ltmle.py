from pathlib import Path

p = Path("src/cleverly/longitudinal/estimator.py")
s = p.read_text(encoding="utf-8")


def sub(old: str, new: str, count: int = 1) -> None:
    global s
    assert s.count(old) == count, (s.count(old), old[:80])
    s = s.replace(old, new)


sub(
    """    so the count is the number of clusters with positive weight mass in the whole fit, and
    :data:`~cleverly._inference_status.FEW_CLUSTER_THRESHOLD` is the threshold.

    ``LTMLE._refuse_cross_fitted_design`` refuses ``id=`` above one fold before this runs,
    so a fit can take ``"few_cluster_plugin"`` only. ``LTMLE.fit`` and the
    truncation-curve replay ``_refit_bound`` pass the status to :func:`_estimates` or
    :func:`_msm_estimates`.""",
    """    so the count is the number of clusters with positive weight mass in the whole fit, and
    :data:`~cleverly._inference_status.MINIMUM_INTERVAL_CLUSTERS` is the threshold.

    ``LTMLE._refuse_cross_fitted_design`` refuses ``id=`` above one fold before this runs,
    so a fit can take ``"few_cluster_plugin"`` only. ``LTMLE.fit`` and the
    truncation-curve replay ``_refit_bound`` pass the status to :func:`_estimates` or
    :func:`_msm_estimates`, which also set the Student t reference of an inferential fit
    with fewer than :data:`~cleverly._inference_status.FEW_CLUSTER_THRESHOLD` clusters.""",
)
sub(
    """    return cluster_inference_status(
        data.cluster,
        cross_fit=folds.n_folds > 1,
        weights=data.weights if data.is_weighted else None,
    )
""",
    """    del folds  # The status reads no fold: the cluster sizes do not enter.
    return cluster_inference_status(
        data.cluster,
        weights=data.weights if data.is_weighted else None,
    )


def _reference_df(data: LongitudinalData, inference: InferenceStatus) -> int | None:
    \"\"\"The Student t degrees of freedom of every estimate of a longitudinal fit.

    ``LongitudinalData`` carries no baseline strata, so every estimate reads every unit.
    ``None`` on an unclustered fit, on a fit whose status supplies no inference, and at
    :data:`~cleverly._inference_status.FEW_CLUSTER_THRESHOLD` clusters or more.

    Parameters
    ----------
    data : LongitudinalData
        The prepared data of the fit.
    inference : str
        The status the fit stamps on its estimates.

    Returns
    -------
    int or None
        :func:`~cleverly.inference.cluster.cluster_reference_df` of the fit, or ``None``.
    \"\"\"
    if data.cluster is None or not supplies_inference(inference):
        return None
    return cluster_reference_df(data.cluster, data.weights if data.is_weighted else None)
""",
)
sub(
    """            n=data.n,
            cluster=data.cluster,
            scale="level",
            alpha=alpha_sig,
            inference=inference,
        )
    for fit in fits.values():""",
    """            n=data.n,
            cluster=data.cluster,
            scale="level",
            alpha=alpha_sig,
            inference=inference,
            reference_df=reference_df,
        )
    for fit in fits.values():""",
)
sub(
    """            n=data.n,
            cluster=data.cluster,
            scale="difference",
            alpha=alpha_sig,
            inference=inference,
        )
    return _Reported(estimates=estimates, index=index, contributors=contributors)""",
    """            n=data.n,
            cluster=data.cluster,
            scale="difference",
            alpha=alpha_sig,
            inference=inference,
            reference_df=reference_df,
        )
    return _Reported(estimates=estimates, index=index, contributors=contributors)""",
)
sub(
    """    head = _level_head(survival=survival, competing=data.is_competing, complement=False)
    estimates: dict[str, ParameterEstimate] = {}""",
    """    head = _level_head(survival=survival, competing=data.is_competing, complement=False)
    reference_df = _reference_df(data, inference)
    estimates: dict[str, ParameterEstimate] = {}""",
)
sub(
    """    estimates: dict[str, ParameterEstimate] = {}
    contributors: dict[str, tuple[RegimenFit, ...]] = {}
    for msm_fit in msm_fits:""",
    """    estimates: dict[str, ParameterEstimate] = {}
    contributors: dict[str, tuple[RegimenFit, ...]] = {}
    reference_df = _reference_df(data, inference)
    for msm_fit in msm_fits:""",
)
sub(
    """                n=data.n,
                cluster=data.cluster,
                scale="level",
                alpha=alpha_sig,
                inference=inference,
            )
    return _Reported(estimates=estimates, index=None, contributors=contributors)""",
    """                n=data.n,
                cluster=data.cluster,
                scale="level",
                alpha=alpha_sig,
                inference=inference,
                reference_df=reference_df,
            )
    return _Reported(estimates=estimates, index=None, contributors=contributors)""",
)
# summary
sub(
    """        status = self.inference_status
        record = None if supplies_inference(status) else status_record(status)
        rows = []
        if record is not None:""",
    """        status = self.inference_status
        record = None if supplies_inference(status) else status_record(status)
        t_reference = has_t_reference(self.estimates)
        rows = []
        if record is not None:""",
)
sub(
    """                        f"[{low:.4f}, {high:.4f}]",
                        format_pvalue(estimate.pvalue),
                    ]
                )
            table = format_table(
                ["parameter", "estimate", "std. error", f"{level} CI", "p-value"], rows
            )""",
    """                        f"[{low:.4f}, {high:.4f}]",
                        format_pvalue(estimate.pvalue),
                        *([reference_label(estimate)] if t_reference else []),
                    ]
                )
            table = format_table(
                [
                    "parameter",
                    "estimate",
                    "std. error",
                    f"{level} CI",
                    "p-value",
                    *(["df"] if t_reference else []),
                ],
                rows,
            )""",
)
sub(
    """            # The refusal's own reason, as ``TMLEResult.summary`` prints it.
            *(["", record.summary_note()] if record is not None else []),""",
    """            # The refusal's own reason, as ``TMLEResult.summary`` prints it.
            *(["", record.summary_note()] if record is not None else []),
            *(
                [
                    "",
                    T_REFERENCE_NOTE.format(
                        clusters=fewest_clusters(
                            self.data.cluster,
                            weights=self.data.weights if self.data.is_weighted else None,
                        )
                    ),
                ]
                if t_reference and self.data.cluster is not None
                else []
            ),""",
)
sub(
    """            lines.append("")
            lines.append(f"  {NO_SIMULTANEOUS_BANDS}")
        if self.simultaneous is not None:""",
    """            lines.append("")
            lines.append(f"  {NO_SIMULTANEOUS_BANDS}")
        elif self.simultaneous is None and t_reference and len(self.estimates) > 1:
            lines.append("")
            lines.append(f"  {NO_T_REFERENCE_BANDS}")
        if self.simultaneous is not None:""",
)
sub(
    """        if not supplies_inference(status):
            return None
        return simultaneous_bands(""",
    """        if not supplies_inference(status):
            return None
        # No source gives a t-calibrated joint band, so a fit whose estimates carry a
        # Student t reference builds none either, and the summary says so.
        if has_t_reference(estimates):
            return None
        return simultaneous_bands(""",
)
p.write_text(s, encoding="utf-8", newline="\n")
print("ok")
