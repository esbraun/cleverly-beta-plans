from pathlib import Path

ROOT = Path(r"C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x13")


def edit(rel: str, old: str, new: str, count: int = 1) -> None:
    p = ROOT / rel
    s = p.read_text(encoding="utf-8")
    assert s.count(old) == count, (rel, old[:70], s.count(old))
    p.write_bytes(s.replace(old, new).encode("utf-8"))


edit(
    "tests/unit/test_inference_status_registry.py",
    """    "few_cluster_plugin",
)
""",
    """    "few_cluster_plugin",
    "constant_node_plugin",
)
""",
)
edit(
    "docs/technical-reference/inference.md",
    """| `normal-reference se` | [F28](../roadmap.md#f28-finite-sample-limits-of-clustered-intervals) |
""",
    """| `normal-reference se` | [F28](../roadmap.md#f28-finite-sample-limits-of-clustered-intervals) |
| `"constant_node_plugin"` | an `LTMLE` parameter whose recursion read a node regression as a constant 0 or 1, such as a horizon at or after a grid node with no event among the regimen's followers, and every contrast, restricted mean or band that reads it. The other parameters of the fit keep their status. [A node with no event](longitudinal-tmle.md#a-node-with-no-event) gives the reason | raise `CapabilityError` with the reason of the status | `constant-node se` | [F29](../roadmap.md#f29-inference-at-a-boundary-node-estimate) |
""",
)
edit(
    "docs/roadmap.md",
    """| Finite-sample limits of clustered intervals | a small-sample correction""",
    """| Inference at a boundary node estimate | an interval for a longitudinal TMLE parameter when a node regression reads a constant 0 or 1, such as a hazard estimated as zero at a grid node with no event, with its coverage | the point estimate stands. The parameter, and every contrast, restricted mean and band that reads it, take the `constant_node_plugin` status and report a plug-in diagnostic only | [F29](#f29-inference-at-a-boundary-node-estimate) |
| Finite-sample limits of clustered intervals | a small-sample correction""",
)
edit(
    "docs/roadmap.md",
    """
## Reading a gap correctly""",
    """
### F29. Inference at a boundary node estimate

A longitudinal fit reads a node regression whose fitted rows all hold 0, or all hold 1, as that
value ([a node with no event](technical-reference/longitudinal-tmle.md#a-node-with-no-event)).
The point estimate is the maximum-likelihood value, and `survtmle` reads such a node the same
way. The node's term of the influence curve is then identically zero, although the true hazard
there can be positive. So the plug-in standard error leaves that node's variance out. A risk of
zero gets a standard error of zero, and a contrast against it carries the other arm's variance
only.

| request | missing published result |
| --- | --- |
| an interval for a parameter whose recursion reads a boundary node | a construction for a TMLE parameter with a boundary node hazard, such as a one-sided exact bound for the node combined with the influence curve of the other nodes, with its coverage. No source read here derives one |
| a band that includes such a parameter | the same construction, extended to a joint statement. The fit builds its band over the other parameters |

"""
    + "## Reading a gap correctly",
)
