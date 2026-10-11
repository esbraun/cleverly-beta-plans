from pathlib import Path

ROOT = Path(r"C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x13")


def edit(rel: str, old: str, new: str) -> None:
    p = ROOT / rel
    s = p.read_text(encoding="utf-8")
    assert s.count(old) == 1, (rel, old[:70])
    p.write_bytes(s.replace(old, new).encode("utf-8"))


edit(
    "docs/technical-reference/scope-and-refusals.md",
    """where the problem arises. Examples are a horizon at which no event was observed among a regimen's
followers, a cause with no events, a regimen nobody followed, and two absorbing causes firing at
one node. A known policy""",
    """where the problem arises. Examples are a regimen nobody followed and two absorbing causes firing
at one node. A known policy""",
)
edit(
    "docs/technical-reference/scope-and-refusals.md",
    """Cross-fitting narrows what the sample supports. Each outer fold fits its regressions and its
mechanism on its training rows alone, so every fold must carry enough events for each declared
cause. A rare cause therefore needs more data under cross-fitting than under one fold. The split
reads no treatment and no outcome, so it cannot protect a rare level. The package checks the
realized draw instead, before the first learner, and the refusal names no redraw. The
[fold and outcome-scale rules](cv-tmle.md#fold-and-outcome-scale-rules) give every such message.

`make_longitudinal_competing(n=220, seed=41)` shows that boundary. It fits at `n_folds=1` and is
refused at `n_folds=2`, because one fold's training rows carry no event of one cause among the
regimen's followers. The message names the in-sample fit, or an estimand this fold count
supports.
""",
    """A horizon at which no follower of a regimen had the event is not refused. Its regression is
zero, the maximum-likelihood hazard, and
[a node with no event](longitudinal-tmle.md#a-node-with-no-event) gives the rule.

Cross-fitting narrows what the sample supports. Each outer fold fits its regressions and its
mechanism on its training rows alone, so every fold must carry the followers and treatment levels
that each node needs. The split reads no treatment and no outcome, so it cannot protect a rare
level. The package checks the realized draw instead, before the first learner, and the refusal
names no redraw. The [fold and outcome-scale rules](cv-tmle.md#fold-and-outcome-scale-rules) give
every such message.
""",
)
edit(
    "docs/technical-reference/longitudinal-tmle.md",
    """`survtmle` sets `G_dC = 1` at `t = 1` and has a `noCens` branch for the same case. Before this rule a
standard classifier raised on the constant target. `tests/unit/test_no_censoring_node.py` removes
the rule and sees that error return.
""",
    """`survtmle` sets `G_dC = 1` at `t = 1` and has a `noCens` branch for the same case. Before this rule a
standard classifier raised on the constant target. `tests/unit/test_no_censoring_node.py` removes
the rule and sees that error return.

### A node with no event

A node regression whose fitted rows all hold one target value is that value, and no learner runs
there. A grid node at which no follower of a regimen had the event has this shape, with hazard
zero. Zero is the maximum-likelihood hazard, and `survtmle` reads such a node the same way. The
fluctuation at the node is skipped, because the score is exactly zero at the initial fit. The rule
applies to every outcome and pseudo-outcome node, on both layouts.

| case | result |
| --- | --- |
| no follower had the event at every node through the horizon | risk zero, a zero influence curve, and an interval of width zero |
| the followers of one outer training fold hold one value | that fold's regression is the value. The pooled fluctuation then bounds its predictions as it does any prediction |
| `msm=` with a cell whose followers hold 0 or 1 | `CapabilityError`. The pooled logistic fluctuation would move the value into its bounds |
| `msm=` with a cell whose followers hold one value inside $(0, 1)$ | fitted. The value fluctuates as any prediction does |

The nuisance report shows `LONGITUDINAL_CONSTANT_TARGET` in place of the node's row, with the
regimen, the cause and the horizon. `tests/unit/test_event_free_node.py` checks the zero risk, the
omission rows and the absent learner fits. Its mutation removes the rule and sees the bounded
fluctuation move the risk off zero.
""",
)
edit(
    "docs/technical-reference/validation-methods.md",
    """`LongitudinalNuisanceDiagnostics.omissions` holds typed `LongitudinalNuisanceOmission` records. Each
record names `role`, `time`, and `reason`. The reasons are in the table.
""",
    """`LongitudinalNuisanceDiagnostics.omissions` holds typed `LongitudinalNuisanceOmission` records. Each
record names `role`, `time`, and `reason`. An outcome or pseudo-outcome record also names
`regimen`, `cause`, and `horizon`. The reasons are in the table.
""",
)
edit(
    "docs/technical-reference/validation-methods.md",
    """| `LONGITUDINAL_CLASSIFIER_RATIO` | `treatment` at a continuous node | the classifier ratio route fits no density |
""",
    """| `LONGITUDINAL_CLASSIFIER_RATIO` | `treatment` at a continuous node | the classifier ratio route fits no density |
| `LONGITUDINAL_CONSTANT_TARGET` | `outcome` or `pseudo_outcome` at one node | every follower held one target value, such as no event at the node, so the regression is that value and no learner ran |
""",
)
edit(
    "docs/user-guide/results-assessment.md",
    """`LONGITUDINAL_NO_CENSORING`, and each later node of a held baseline treatment records
`LONGITUDINAL_HELD_DECISION`. [Validation methods]""",
    """`LONGITUDINAL_NO_CENSORING`, and each later node of a held baseline treatment records
`LONGITUDINAL_HELD_DECISION`. A node regression whose followers hold one value, such as a node
with no event, records `LONGITUDINAL_CONSTANT_TARGET`. [Validation methods]""",
)
edit(
    "docs/user-guide/longitudinal.md",
    """| Expect $K(K+1)/2$ regressions per regimen and cause for $K$ grid times | a default grid on day-level times can hold thousands of nodes |
""",
    """| Expect $K(K+1)/2$ regressions per regimen and cause for $K$ grid times | a default grid on day-level times can hold thousands of nodes |
| Expect a risk of zero, with an interval of width zero, at a grid time before any follower of an arm had the event | the regression of a node with no event is zero, its maximum-likelihood hazard. `msm=` refuses such a cell |
""",
)
