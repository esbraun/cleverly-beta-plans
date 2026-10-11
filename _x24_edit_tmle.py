from pathlib import Path

p = Path("src/cleverly/estimators/tmle.py")
s = p.read_text(encoding="utf-8")


def sub(old: str, new: str) -> None:
    global s
    assert s.count(old) == 1, old[:80]
    s = s.replace(old, new)


sub(
    """            :func:`~cleverly.inference.cluster.cluster_inference_status` reads the cluster
            labels. It gives ``"influence_curve"`` on an unclustered fit, and a clustered
            status on a cross-fitted fit at unequal cluster sizes, in rows or in weight
            mass, or on a fit with few clusters in total or in one baseline stratum.
        \"\"\"
        return cluster_inference_status(
            data.cluster,
            cross_fit=self.cross_fit,
            strata=data.strata,
            weights=data.weights if data.is_weighted else None,
        )""",
    """            :func:`~cleverly.inference.cluster.cluster_inference_status` reads the cluster
            labels. It gives ``"influence_curve"`` on an unclustered fit, and
            ``"few_cluster_plugin"`` on a fit with fewer than four clusters with positive
            weight mass in total or in one baseline stratum. The cluster sizes do not
            enter, in sample or cross-fitted.
        \"\"\"
        return cluster_inference_status(
            data.cluster,
            strata=data.strata,
            weights=data.weights if data.is_weighted else None,
        )""",
)
sub(
    """from ..inference.influence import (
    ArmMean,
    CorrectionParts,
    ParameterEstimate,""",
    """from ..inference.influence import (
    ArmMean,
    ClusterReference,
    CorrectionParts,
    ParameterEstimate,
    has_t_reference,""",
)
sub(
    """        fold_epsilon: dict[str, tuple[tuple[float, ...], ...]] = {}
        indices: list[IntArray] = []
        validation_indices = (""",
    """        fold_epsilon: dict[str, tuple[tuple[float, ...], ...]] = {}
        # The stratum code of every stratum estimate, which the stamp reads for the
        # Student t reference of a clustered fit. Every other estimate reads every row.
        stratum_of: dict[str, int] = {}
        indices: list[IntArray] = []
        validation_indices = (""",
)
sub(
    """                stratified = self._stratum_estimates(
                    data,
                    targeted,
                    group,
                    submodel,
                    targeting_submodel,
                    fluctuation,
                    requested,
                    level,
                    reference,
                    natural_course=natural_course_strata if group == "mean" else None,
                )
                pooled.update(stratified)""",
    """                stratified, codes = self._stratum_estimates(
                    data,
                    targeted,
                    group,
                    submodel,
                    targeting_submodel,
                    fluctuation,
                    requested,
                    level,
                    reference,
                    natural_course=natural_course_strata if group == "mean" else None,
                )
                stratum_of.update(codes)
                pooled.update(stratified)""",
)
sub(
    """        # The two fold-level reports are stamped here too, because ``CVTargeting``
        # publishes their standard errors and reads its status off them.
        status = self._inference_status(prepared)
        ordered = stamp_inference(_in_report_order(estimates, requested), status)""",
    """        # The two fold-level reports are stamped here too, because ``CVTargeting``
        # publishes their standard errors and reads its status off them. A clustered fit
        # that supplies inference also takes its Student t reference here, from the rows
        # each estimate reads, so no builder sets degrees of freedom of its own.
        status = self._inference_status(prepared)
        cluster_reference = (
            None
            if prepared.cluster is None
            else ClusterReference(
                prepared.cluster,
                weights=prepared.weights if prepared.is_weighted else None,
                strata=prepared.strata,
                stratum_of=stratum_of,
            )
        )
        ordered = stamp_inference(
            _in_report_order(estimates, requested), status, cluster_reference
        )""",
)
sub(
    """                backend=data.backend,
            ).stamped(status)
            if indices""",
    """                backend=data.backend,
            ).stamped(status, cluster_reference)
            if indices""",
)
sub(
    """        natural_course: Mapping[int, ArmMean] | None = None,
    ) -> dict[str, ParameterEstimate]:
        \"\"\"Conditional plug-ins and full-sample influence curves for every stratum.

        ``natural_course`` holds the joint route's natural-course mean of each stratum,
        keyed by stratum code (:meth:`_stratum_natural_course`).
""",
    """        natural_course: Mapping[int, ArmMean] | None = None,
    ) -> tuple[dict[str, ParameterEstimate], dict[str, int]]:
        \"\"\"Conditional plug-ins and full-sample influence curves for every stratum.

        ``natural_course`` holds the joint route's natural-course mean of each stratum,
        keyed by stratum code (:meth:`_stratum_natural_course`).

        The second mapping gives the stratum code of each estimate, which is the row set
        it reads. :meth:`_retarget_detailed` passes it to the stamp, which sets the Student
        t reference of a clustered stratum estimate from the stratum's own cluster count.
""",
)
sub(
    """        out: dict[str, ParameterEstimate] = {}
        for code, probability in enumerate(stratum_probabilities(data)):
            index = np.flatnonzero(data.strata == code).astype(np.int64)
            block = slice(code * width, (code + 1) * width)
            # Undo I_s / p_s""",
    """        out: dict[str, ParameterEstimate] = {}
        codes: dict[str, int] = {}
        for code, probability in enumerate(stratum_probabilities(data)):
            index = np.flatnonzero(data.strata == code).astype(np.int64)
            block = slice(code * width, (code + 1) * width)
            # Undo I_s / p_s""",
)
sub(
    """                    log_psi=estimate.log_psi,
                    covariance_rule=estimate.covariance_rule,
                )
        return out
""",
    """                    log_psi=estimate.log_psi,
                    covariance_rule=estimate.covariance_rule,
                )
                codes[name] = code
        return out, codes
""",
)
sub(
    """        if self.simultaneous and len(estimates) > 1 and supplies_inference(result.inference_status):""",
    """        # A band over an estimate with a Student t reference is skipped for the same
        # reason: no source gives a t-calibrated joint band, and ``summary()`` says so.
        if (
            self.simultaneous
            and len(estimates) > 1
            and supplies_inference(result.inference_status)
            and not has_t_reference(estimates)
        ):""",
)
p.write_text(s, encoding="utf-8", newline="\n")
print("ok")
