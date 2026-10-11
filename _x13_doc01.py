from pathlib import Path

ROOT = Path(r"C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x13")


def edit(rel: str, old: str, new: str) -> None:
    p = ROOT / rel
    s = p.read_text(encoding="utf-8")
    assert s.count(old) == 1, (rel, old[:70])
    p.write_bytes(s.replace(old, new).encode("utf-8"))


L = "docs/technical-reference/longitudinal-tmle.md"
edit(
    L,
    """A node regression whose fitted rows all hold one target value is that value, and no learner runs
there. A grid node at which no follower of a regimen had the event has this shape, with hazard
zero.""",
    """A node regression whose fitted rows all hold 0, or all hold 1, is that value, and no learner runs
there. A grid node at which no follower of a regimen had the event has this shape, with hazard
zero.""",
)
edit(
    L,
    """| the followers of one outer training fold hold one value | that fold's regression is the value. The pooled fluctuation then bounds its predictions as it does any prediction |
| `msm=` with a cell whose followers hold 0 or 1 | `CapabilityError`. The pooled logistic fluctuation would move the value into its bounds |
| `msm=` with a cell whose followers hold one value inside $(0, 1)$ | fitted. The value fluctuates as any prediction does |
""",
    """| the followers of one outer training fold all hold 0, or all hold 1 | that fold's regression is the value. The pooled fluctuation then bounds its predictions as it does any prediction |
| `msm=` with a cell whose followers all hold 0, or all hold 1 | `CapabilityError`. The pooled logistic fluctuation would move the value into its bounds |
| a pseudo-outcome that holds one value inside $(0, 1)$, such as an intercept-only regression carried back | not read by this rule. The learner fits it and the fluctuation moves it, so a fit that ran before the rule keeps its numbers |
""",
)
edit(
    L,
    """At few clusters a training fold can lack a first-node
level, or hold one outcome value among a regimen's followers. The fit then raises
`LongitudinalError` after the draw, and the message names the in-sample fit.""",
    """At few clusters a training fold can lack a first-node
level. The fit then raises `LongitudinalError` after the draw, and the message names the
in-sample fit. A training fold whose followers all hold one outcome value reads that value, as
[a node with no event](#a-node-with-no-event) states.""",
)
edit(
    "docs/technical-reference/validation-methods.md",
    "every follower held one target value, such as no event at the node, so the regression is that value and no learner ran |",
    "every follower held 0, such as no event at the node, or every follower held 1. The regression is that value and no learner ran |",
)
edit(
    "docs/user-guide/results-assessment.md",
    """A node regression whose followers hold one value, such as a node
with no event, records `LONGITUDINAL_CONSTANT_TARGET`.""",
    """A node regression whose followers all hold 0, such as a node
with no event, or all hold 1, records `LONGITUDINAL_CONSTANT_TARGET`.""",
)
