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
    """    "estimated_weight_plugin",
    "few_cluster_plugin",
]""",
    """    "estimated_weight_plugin",
    "few_cluster_plugin",
    "constant_node_plugin",
]""",
)
edit(
    S,
    """            diagnostic_noun="few-cluster plug-in diagnostic",
            reopened_by="F28",
        ),
    }
)""",
    """            diagnostic_noun="few-cluster plug-in diagnostic",
            reopened_by="F28",
        ),
        "constant_node_plugin": StatusRecord(
            reason=(
                "A longitudinal parameter reports no confidence interval, no p-value and no "
                "standard error when a node regression of its recursion read a constant "
                "target, such as a grid node at which no follower of the regimen had the "
                "event. That regression is its maximum-likelihood value, 0 or 1, so the "
                "point estimate stands. The node's term of the influence curve is then "
                "identically zero, although the true hazard there can be positive, so the "
                "plug-in standard error leaves that node's variance out. A contrast, a "
                "restricted mean or a band that reads such a parameter takes this status "
                "too. The plug-in standard error remains as a diagnostic under "
                "plugin_std_error and plugin_interval. F29 in docs/roadmap.md reopens this "
                "when a result supplies an interval at a boundary node estimate."
            ),
            assessment_note=(
                "the reported curve is a constant-node diagnostic: no confidence interval or "
                "p-value is available for a parameter whose recursion read a constant node "
                "regression, and F29 in the roadmap is the condition that reopens it"
            ),
            summary_label="constant-node se",
            bootstrap_note=(
                "a diagnostic; a resample can hold an event at the node that the sample "
                "lacks, and no result validates the bootstrap coverage at a boundary node"
            ),
            diagnostic_noun="constant-node plug-in diagnostic",
            reopened_by="F29",
        ),
    }
)""",
)
