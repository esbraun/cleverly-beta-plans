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
""",
    """    "NO_T_REFERENCE_BANDS",
    "PARAMETER_STATUSES",
""",
)
edit(
    S,
    """def supplies_inference(status: str) -> bool:""",
    """#: The statuses one parameter takes beside the status of its fit. Every other status holds
#: for the whole fit. ``"constant_node_plugin"`` marks a longitudinal parameter whose recursion
#: read a constant node regression, and the other parameters of that fit keep their status.
#: A derived estimate that reads such a parameter takes it too.
PARAMETER_STATUSES: Final[frozenset[str]] = frozenset({"constant_node_plugin"})


def supplies_inference(status: str) -> bool:""",
)

R = "src/cleverly/inference/results.py"
edit(
    R,
    "from .._inference_status import InferenceStatus\n",
    "from .._inference_status import PARAMETER_STATUSES, InferenceStatus, precedent_status\n",
)
edit(
    R,
    '''    """The one inference status every selected estimate declares.

    A selection that mixes statuses is refused. A contrast of one inferential estimate
    and one working-mechanism plug-in estimate is not inference, and inheriting the
    inferential status would launder the refused half into an interval.
    """
    statuses = {estimates[name].inference for name in names}
    if len(statuses) != 1:
        raise ValueError(
            f"the selected estimates {list(names)} declare different inference statuses "
            f"{sorted(statuses)}; a contrast is inferential output or it is not"
        )
    return statuses.pop()''',
    '''    """The one inference status every selected estimate declares.

    A selection that mixes fit statuses is refused. A contrast of one inferential estimate
    and one working-mechanism plug-in estimate is not inference, and inheriting the
    inferential status would launder the refused half into an interval.

    A status of :data:`~cleverly._inference_status.PARAMETER_STATUSES` belongs to one
    parameter and sits beside its fit's status. A selection that reads such a parameter
    takes it, through :func:`~cleverly._inference_status.precedent_status`, so a contrast of
    a constant-node risk and an ordinary one is a constant-node diagnostic.
    """
    statuses = {estimates[name].inference for name in names}
    fit_level = statuses - PARAMETER_STATUSES
    if len(fit_level) > 1:
        raise ValueError(
            f"the selected estimates {list(names)} declare different inference statuses "
            f"{sorted(statuses)}; a contrast is inferential output or it is not"
        )
    if statuses & PARAMETER_STATUSES:
        return precedent_status(statuses)
    return statuses.pop()''',
)
edit(
    R,
    '''    """The one inference status of every estimate a report holds.

    A report with no estimate refuses nothing, so its status is ``"influence_curve"``.
    Otherwise this is :func:`inference_status` over every estimate, which refuses a mix.
''',
    '''    """The one inference status of the fit a report holds.

    A report with no estimate refuses nothing, so its status is ``"influence_curve"``.
    Otherwise this is :func:`inference_status` over every estimate, which refuses a mix of
    fit statuses. A parameter status
    (:data:`~cleverly._inference_status.PARAMETER_STATUSES`) is not the fit's, so it is left
    out unless every estimate declares one.
''',
)
edit(
    R,
    """    if not estimates:
        return "influence_curve"
    return inference_status(estimates, tuple(estimates))""",
    """    if not estimates:
        return "influence_curve"
    fitted = tuple(
        name for name, estimate in estimates.items() if estimate.inference not in PARAMETER_STATUSES
    )
    return inference_status(estimates, fitted or tuple(estimates))""",
)
