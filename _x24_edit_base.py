from pathlib import Path

p = Path("src/cleverly/estimators/base.py")
s = p.read_text(encoding="utf-8")


def sub(old: str, new: str) -> None:
    global s
    assert s.count(old) == 1, old[:80]
    s = s.replace(old, new)


sub(
    """from .._inference_status import (
    NO_SIMULTANEOUS_BANDS,
    InferenceStatus,""",
    """from .._inference_status import (
    NO_SIMULTANEOUS_BANDS,
    NO_T_REFERENCE_BANDS,
    T_REFERENCE_NOTE,
    InferenceStatus,""",
)
sub(
    '''    def stamped(self, status: InferenceStatus) -> CVTargeting:
        """This report with both fold-level reports declaring ``status``.

        The one stamp for the fold-level reports. ``TMLE._retarget_detailed`` applies it
        when it builds the report.

        Parameters
        ----------
        status : str
            One of :data:`~cleverly.inference.influence.InferenceStatus`.

        Returns
        -------
        CVTargeting
            A copy whose :attr:`pooled` and :attr:`fold_evaluated` estimates are stamped by
            :func:`~cleverly.inference.influence.stamp_inference`, with every number
            unchanged.
        """
        return replace(
            self,
            pooled=stamp_inference(self.pooled, status),
            fold_evaluated=stamp_inference(self.fold_evaluated, status),
        )''',
    '''    def stamped(
        self, status: InferenceStatus, reference: ClusterReference | None = None
    ) -> CVTargeting:
        """This report with both fold-level reports declaring ``status``.

        The one stamp for the fold-level reports. ``TMLE._retarget_detailed`` applies it
        when it builds the report.

        Parameters
        ----------
        status : str
            One of :data:`~cleverly.inference.influence.InferenceStatus`.
        reference : ClusterReference or None, default=None
            The rows each estimate reads on a clustered fit, which set the Student t
            reference of an inferential estimate.

        Returns
        -------
        CVTargeting
            A copy whose :attr:`pooled` and :attr:`fold_evaluated` estimates are stamped by
            :func:`~cleverly.inference.influence.stamp_inference`, with every number
            unchanged.
        """
        return replace(
            self,
            pooled=stamp_inference(self.pooled, status, reference),
            fold_evaluated=stamp_inference(self.fold_evaluated, status, reference),
        )''',
)
sub(
    """        else:
            for name, estimate in self.estimates.items():
                low, high = estimate.ci
                rows.append(
                    [
                        name,
                        f"{estimate.psi:.5g}",
                        f"{estimate.std_error:.4g}",
                        f"[{low:.5g}, {high:.5g}]",
                        format_pvalue(estimate.pvalue),
                    ]
                )
            table = format_table(["estimand", "psi", "std_err", f"{level} CI", "p_value"], rows)

        parts = [*header, *facts, "", table]
        if record is not None:""",
    """        else:
            for name, estimate in self.estimates.items():
                low, high = estimate.ci
                rows.append(
                    [
                        name,
                        f"{estimate.psi:.5g}",
                        f"{estimate.std_error:.4g}",
                        f"[{low:.5g}, {high:.5g}]",
                        format_pvalue(estimate.pvalue),
                        *([reference_label(estimate)] if t_reference else []),
                    ]
                )
            table = format_table(
                [
                    "estimand",
                    "psi",
                    "std_err",
                    f"{level} CI",
                    "p_value",
                    *(["df"] if t_reference else []),
                ],
                rows,
            )

        parts = [*header, *facts, "", table]
        if t_reference:
            parts.append("")
            parts.append(T_REFERENCE_NOTE.format(clusters=positive_mass_clusters(data)))
        if record is not None:""",
)
sub(
    """        status = self.inference_status
        diagnostic = not supplies_inference(status)
        rows = []
        record = status_record(status) if diagnostic else None""",
    """        status = self.inference_status
        diagnostic = not supplies_inference(status)
        t_reference = has_t_reference(self.estimates)
        rows = []
        record = status_record(status) if diagnostic else None""",
)
sub(
    """        if self.simultaneous is None and diagnostic and len(self.estimates) > 1:
            # Stated rather than left blank: a reader who asked for bands, or who knows
            # they are the default, would otherwise have to guess why none are here.
            parts.append("")
            parts.append(NO_SIMULTANEOUS_BANDS)""",
    """        if self.simultaneous is None and diagnostic and len(self.estimates) > 1:
            # Stated rather than left blank: a reader who asked for bands, or who knows
            # they are the default, would otherwise have to guess why none are here.
            parts.append("")
            parts.append(NO_SIMULTANEOUS_BANDS)
        elif self.simultaneous is None and t_reference and len(self.estimates) > 1:
            parts.append("")
            parts.append(NO_T_REFERENCE_BANDS)""",
)
p.write_text(s, encoding="utf-8", newline="\n")
print("ok")
