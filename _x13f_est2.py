from pathlib import Path

ROOT = Path(r"C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x13")


def edit(rel: str, old: str, new: str, count: int = 1) -> None:
    p = ROOT / rel
    s = p.read_text(encoding="utf-8")
    assert s.count(old) == count, (rel, old[:70], s.count(old))
    p.write_bytes(s.replace(old, new).encode("utf-8"))


E = "src/cleverly/longitudinal/estimator.py"
edit(
    E,
    """    InferenceStatus,
    status_record,
    supplies_inference,
)""",
    """    InferenceStatus,
    precedent_status,
    status_record,
    supplies_inference,
)""",
)
edit(
    E,
    "from ..exceptions import CapabilityError, LongitudinalError, PositivityWarning\n",
    "from ..exceptions import CapabilityError, DataWarning, LongitudinalError, PositivityWarning\n",
)
edit(
    E,
    """    RegimenFit,
    fit_mechanism,
    fit_regimen,""",
    """    RegimenFit,
    constant_nodes,
    fit_mechanism,
    fit_regimen,""",
)
edit(
    E,
    """__all__ = ["LTMLE", "LongitudinalConfig", "LongitudinalResult", "ltmle"]""",
    """__all__ = [
    "LTMLE",
    "LongitudinalConfig",
    "LongitudinalResult",
    "constant_node_parameters",
    "ltmle",
]""",
)

# -- warn at fit time
edit(
    E,
    """        estimates = reported.estimates
        with phase("inference"):
            bands = self._bands(estimates, prepared, status)""",
    """        estimates = reported.estimates
        _warn_constant_nodes(estimates)
        with phase("inference"):
            bands = self._bands(estimates, prepared, status)""",
)
edit(
    E,
    """def constant_node_parameters(result: LongitudinalResult) -> tuple[str, ...]:""",
    """def _warn_constant_nodes(estimates: Mapping[str, ParameterEstimate]) -> None:
    \"\"\"Warn once per fit, naming every parameter that takes the constant-node status.\"\"\"
    names = [name for name, estimate in estimates.items() if estimate.inference == "constant_node_plugin"]
    if not names:
        return
    warnings.warn(
        f"{len(names)} reported parameter(s) read a node regression as a constant 0 or 1, "
        f"such as a grid node with no event among a regimen's followers: {names}. Their "
        "point estimates stand, but each node's term of the influence curve is zero, so "
        "they report no interval or p-value (status 'constant_node_plugin'), and the "
        "band leaves them out. Report horizons at which every regimen's followers have an "
        "event, or declare a coarser grid, for intervals there",
        DataWarning,
        stacklevel=3,
    )


def constant_node_parameters(result: LongitudinalResult) -> tuple[str, ...]:""",
)

# -- summary: per-row
edit(
    E,
    """        else:
            for name, estimate in self.estimates.items():
                low, high = estimate.ci
                rows.append(
                    [
                        name,
                        f"{estimate.psi:.4f}",
                        f"{estimate.std_error:.4f}",
                        f"[{low:.4f}, {high:.4f}]",
                        format_pvalue(estimate.pvalue),
                        *([reference_label(estimate)] if t_reference else []),
                    ]
                )""",
    """        else:
            for name, estimate in self.estimates.items():
                if not estimate.supplies_inference:
                    # A parameter with its own status, such as a constant-node risk: the
                    # plug-in spread is marked, and no interval or p-value is printed.
                    marked[estimate.inference] = status_record(estimate.inference)
                    rows.append(
                        [
                            name,
                            f"{estimate.psi:.4f}",
                            f"{estimate.plugin_std_error:.4f}*",
                            "not reported",
                            "not reported",
                            *([""] if t_reference else []),
                        ]
                    )
                    continue
                low, high = estimate.ci
                rows.append(
                    [
                        name,
                        f"{estimate.psi:.4f}",
                        f"{estimate.std_error:.4f}",
                        f"[{low:.4f}, {high:.4f}]",
                        format_pvalue(estimate.pvalue),
                        *([reference_label(estimate)] if t_reference else []),
                    ]
                )""",
)
edit(
    E,
    """        t_reference = has_t_reference(self.estimates)
        rows = []
        if record is not None:""",
    """        t_reference = has_t_reference(self.estimates)
        rows = []
        marked: dict[str, Any] = {}
        if record is not None:""",
)
edit(
    E,
    """            # The refusal's own reason, as ``TMLEResult.summary`` prints it.
            *(["", record.summary_note()] if record is not None else []),""",
    """            # The refusal's own reason, as ``TMLEResult.summary`` prints it.
            *(["", record.summary_note()] if record is not None else []),
            *(
                line
                for marked_record in marked.values()
                for line in (
                    "",
                    "* "
                    + marked_record.reason
                    + f" A starred spread above is the {marked_record.summary_label}, a "
                    "diagnostic and not a standard error.",
                )
            ),""",
)
