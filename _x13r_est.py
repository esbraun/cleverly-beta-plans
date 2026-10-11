from pathlib import Path

ROOT = Path(r"C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x13")


def edit(rel: str, old: str, new: str, count: int = 1) -> None:
    p = ROOT / rel
    s = p.read_text(encoding="utf-8")
    assert s.count(old) == count, (rel, old[:70], s.count(old))
    p.write_bytes(s.replace(old, new).encode("utf-8"))


S = "src/cleverly/_inference_status.py"
edit(
    S,
    """    "NO_T_REFERENCE_BANDS",
    "PARAMETER_STATUSES",
""",
    """    "CONSTANT_NODE_STATUS",
    "NO_T_REFERENCE_BANDS",
    "PARAMETER_STATUSES",
""",
)
edit(
    S,
    """#: The statuses one parameter takes beside the status of its fit. Every other status holds
#: for the whole fit. ``"constant_node_plugin"`` marks a longitudinal parameter whose recursion
#: read a constant node regression, and the other parameters of that fit keep their status.
#: A derived estimate that reads such a parameter takes it too.
PARAMETER_STATUSES: Final[frozenset[str]] = frozenset({"constant_node_plugin"})""",
    """#: The status of a longitudinal parameter whose recursion read a node regression as a
#: constant 0 or 1. The estimator stamps it by name, so the name lives here once.
CONSTANT_NODE_STATUS: Final = "constant_node_plugin"

#: The statuses one parameter takes beside the status of its fit. Every other status holds
#: for the whole fit. :data:`CONSTANT_NODE_STATUS` marks a longitudinal parameter whose
#: recursion read a constant node regression, and the other parameters of that fit keep their
#: status. A derived estimate that reads such a parameter takes it too. A reader therefore
#: asks each estimate's ``supplies_inference``, and never the fit's status alone.
PARAMETER_STATUSES: Final[frozenset[str]] = frozenset({CONSTANT_NODE_STATUS})""",
)
edit(
    S,
    """reason the package supplies none, and :data:`NON_INFERENTIAL` holds that reason with every
text a report prints for it. A consumer reads the table and never branches on a status
name, so a new status is one new entry here and one new member of the Literal.""",
    """reason the package supplies none, and :data:`NON_INFERENTIAL` holds that reason with every
text a report prints for it. A consumer reads the table and never branches on a status
name, so a new status is one new entry here and one new member of the Literal. The one
exception is the estimator that stamps a parameter status
(:data:`PARAMETER_STATUSES`), which names it through :data:`CONSTANT_NODE_STATUS`.""",
)

E = "src/cleverly/longitudinal/estimator.py"
edit(
    E,
    """    InferenceStatus,
    precedent_status,""",
    """    CONSTANT_NODE_STATUS,
    PARAMETER_STATUSES,
    InferenceStatus,
    precedent_status,""",
)
edit(
    E,
    """    \"\"\"The status of a parameter that reads ``read``: the fit's, or the constant-node one.

    A fit with a node regression read as a constant 0 or 1 (:func:`constant_nodes`) has an
    identically zero curve term at that node, so its plug-in standard error leaves that
    node's variance out.  The parameter, and a contrast that reads it, take
    ``"constant_node_plugin"``.  A fit status that withholds inference already, such as
    ``"few_cluster_plugin"``, comes first in the table and so stays.
    \"\"\"
    if any(constant_nodes(fit) for fit in read):
        return precedent_status((inference, "constant_node_plugin"))
    return inference


def _warn_constant_nodes(estimates: Mapping[str, ParameterEstimate]) -> None:
    \"\"\"Warn once per fit, naming every parameter that takes the constant-node status.\"\"\"
    names = [
        name for name, estimate in estimates.items() if estimate.inference == "constant_node_plugin"
    ]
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


def constant_node_parameters(result: LongitudinalResult) -> tuple[str, ...]:
    \"\"\"The reported parameters that take the ``"constant_node_plugin"`` status.
""",
    """    \"\"\"The status of a parameter that reads ``read``: the fit's, or the constant-node one.

    A fit with a node regression read as a constant 0 or 1 (:func:`constant_nodes`) has an
    identically zero curve term at that node, so its plug-in standard error leaves that
    node's variance out.  The parameter, and a contrast that reads it, take
    :data:`~cleverly._inference_status.CONSTANT_NODE_STATUS`.  A fit status that withholds
    inference already, such as ``"few_cluster_plugin"``, comes first in the table and so
    stays.  This is the one fitted quantity a status reads.
    \"\"\"
    if any(constant_nodes(fit) for fit in read):
        return precedent_status((inference, CONSTANT_NODE_STATUS))
    return inference


#: The most parameter names a constant-node warning lists.  A default day-level grid can flag
#: thousands; :func:`constant_node_parameters` returns every one.
_WARNED_NAMES = 10


def _warn_parameter_statuses(estimates: Mapping[str, ParameterEstimate]) -> None:
    \"\"\"Warn once per parameter status of the fit, with a count and the first names.

    The text after the names is the status record's reason, as ``summary()`` prints it.
    \"\"\"
    for status in sorted(PARAMETER_STATUSES):
        names = [name for name, estimate in estimates.items() if estimate.inference == status]
        if not names:
            continue
        shown = ", ".join(names[:_WARNED_NAMES])
        more = f", and {len(names) - _WARNED_NAMES} more" if len(names) > _WARNED_NAMES else ""
        warnings.warn(
            f"{len(names)} reported parameter(s) take the {status!r} status: {shown}{more} "
            "(constant_node_parameters(result) lists them). "
            + status_record(status).reason
            + " Report horizons at which every regimen's followers at risk have an event, or "
            "declare a coarser grid, for intervals there",
            DataWarning,
            stacklevel=3,
        )


def constant_node_parameters(result: LongitudinalResult) -> tuple[str, ...]:
    \"\"\"The reported parameters that take the constant-node status.

    The status is :data:`~cleverly._inference_status.CONSTANT_NODE_STATUS`: the parameter's
    recursion read a node regression as a constant 0 or 1, so it reports no interval.
""",
)
edit(
    E,
    """    return tuple(
        name
        for name, estimate in result.estimates.items()
        if estimate.inference == "constant_node_plugin"
    )""",
    """    return tuple(
        name
        for name, estimate in result.estimates.items()
        if estimate.inference == CONSTANT_NODE_STATUS
    )""",
)
edit(E, "        _warn_constant_nodes(estimates)\n", "        _warn_parameter_statuses(estimates)\n")
