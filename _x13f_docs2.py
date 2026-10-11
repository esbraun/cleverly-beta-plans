from pathlib import Path

ROOT = Path(r"C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x13")


def edit(rel: str, old: str, new: str, count: int = 1) -> None:
    p = ROOT / rel
    s = p.read_text(encoding="utf-8")
    assert s.count(old) == count, (rel, old[:70], s.count(old))
    p.write_bytes(s.replace(old, new).encode("utf-8"))


edit(
    "src/cleverly/longitudinal/data.py",
    """        A grid time before which no follower of a regimen had the event is not refused.
        The regression of such a node is zero, its maximum-likelihood hazard, so the risk
        there is zero with an interval of width zero.  Declare ``horizons=`` at grid times
        where each arm has events, or a coarser grid, to report only informative times.""",
    """        A grid time before which no follower of a regimen had the event is not refused.
        The regression of such a node is zero, its maximum-likelihood hazard, so the risk
        there is zero.  That risk, and every contrast that reads it, takes the
        ``"constant_node_plugin"`` status: it reports no interval or p-value, the fit warns,
        and ``summary()`` marks the row.  Declare ``horizons=`` at grid times where each
        arm has events, or a coarser grid, for intervals at every reported time.""",
)
edit(
    "src/cleverly/study.py",
    """    times, as for a survival :class:`LongitudinalTreatment`.  At a grid time before which
    no follower of a regimen had the event, the risk is zero with an interval of width zero.""",
    """    times, as for a survival :class:`LongitudinalTreatment`.  At a grid time before which
    no follower of a regimen had the event, the risk is zero and reports no interval
    (status ``"constant_node_plugin"``).""",
)
L = "docs/technical-reference/longitudinal-tmle.md"
edit(
    L,
    """| no follower had the event at every node through the horizon | risk zero, a zero influence curve, and an interval of width zero |""",
    """| no follower had the event at every node through the horizon | risk zero and a zero influence curve. The parameter takes the `constant_node_plugin` status, so it reports no interval or p-value |
| a node of the recursion read a constant, at a horizon with events at other nodes | the point estimate stands. The node's term of the influence curve is zero, so the parameter takes the `constant_node_plugin` status too |""",
)
edit(
    L,
    """The nuisance report shows `LONGITUDINAL_CONSTANT_TARGET` in place of the node's row, with the
regimen, the cause and the horizon. `tests/unit/test_event_free_node.py` checks the zero risk, the
omission rows and the absent learner fits. Its mutation removes the rule and sees the bounded
fluctuation move the risk off zero.""",
    """A node's term of the influence curve is identically zero when the node reads a constant. The
true hazard there can still be positive, so the plug-in standard error leaves that node's variance
out. A risk of zero would report a standard error of zero, and a contrast against it would carry
the other arm's variance only. Each parameter whose recursion reads such a node therefore takes
the `constant_node_plugin` status
([inference status](inference.md#inference-status)). The other parameters of the fit keep
theirs.

| output | what it shows |
| --- | --- |
| the fit | one `DataWarning` that names every such parameter |
| `summary()` | the estimate and a starred plug-in spread, with "not reported" for the interval and the p-value, and the reason under the table |
| `curve()` and `to_frame()` | the status in the `inference` column, and no interval |
| a contrast, `rmst()` and `rmtl()` | the status, when they read such a parameter |
| the simultaneous band | the other parameters only |

[F29](../roadmap.md#f29-inference-at-a-boundary-node-estimate) owns an interval at such a node.
The nuisance report shows `LONGITUDINAL_CONSTANT_TARGET` in place of the node's row, with the
regimen, the cause and the horizon. A cross-fitted training fold that reads a constant while the
sample does not adds `LONGITUDINAL_CONSTANT_TARGET_IN_FOLD`, which names the folds, and the node's
row stays.

`tests/unit/test_event_free_node.py` checks the zero risk, the status of each flagged parameter,
the omission rows and the absent learner fits. One mutation removes the rule and sees the bounded
fluctuation move the risk off zero. Another removes the status and sees the interval $[0, 0]$
return. `tests/e2e/test_ltmle.py` checks the fold-level omission, and its mutation removes the
in-fold reading and sees the omission go.""",
)
edit(
    "docs/user-guide/longitudinal.md",
    """| Expect a risk of zero, with an interval of width zero, at a grid time before any follower of an arm had the event | the regression of a node with no event is zero, its maximum-likelihood hazard. `msm=` refuses such a cell |""",
    """| Expect a risk of zero with no interval at a grid time before any follower of an arm had the event | the regression of a node with no event is zero, its maximum-likelihood hazard. That node adds no variance to the curve, so the risk and its contrasts report no interval, and the fit warns. `msm=` refuses such a cell |""",
)
VM = "docs/technical-reference/validation-methods.md"
edit(
    VM,
    """| `LONGITUDINAL_CONSTANT_TARGET` | `outcome` or `pseudo_outcome` at one node | every follower held 0, such as no event at the node, or every follower held 1. The regression is that value and no learner ran |""",
    """| `LONGITUDINAL_CONSTANT_TARGET` | `outcome` or `pseudo_outcome` at one node | every follower held 0, such as no event at the node, or every follower held 1. The regression is that value and no learner ran |
| `LONGITUDINAL_CONSTANT_TARGET_IN_FOLD` | `outcome` or `pseudo_outcome` at one node | one or more training folds held 0, or held 1, while the sample did not. Those folds fitted no learner, and `folds` names them. The node's model row stays |""",
)
edit(
    VM,
    """record names `role`, `time`, and `reason`. An outcome or pseudo-outcome record also names
`regimen`, `cause`, and `horizon`. The reasons are in the table.""",
    """record names `role`, `time`, and `reason`. An outcome or pseudo-outcome record also names
`regimen`, `cause`, and `horizon`, and a fold-level record names its `folds`. The reasons are in
the table.""",
)
