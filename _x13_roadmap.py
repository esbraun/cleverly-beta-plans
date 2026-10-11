from pathlib import Path

ROOT = Path(r"C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x13")
p = ROOT / "docs/roadmap.md"
s = p.read_text(encoding="utf-8")


def edit(old: str, new: str) -> None:
    global s
    assert s.count(old) == 1, old[:80]
    s = s.replace(old, new)


edit(
    "| 1.9 | Point-treatment survival and time-to-event input | published support; pending source read | shipped survival and competing-risk recursion | [X13](#x13-point-treatment-survival-and-time-to-event-input) |\n",
    "",
)
edit(
    "| 1.14 | Hazard-based and monotone survival curves | published support; pending source read | X13 | [X14]",
    "| 1.14 | Hazard-based and monotone survival curves | published support; pending source read | the shipped point-treatment survival design | [X14]",
)
start = s.index("### X13. Point-treatment survival and time-to-event input")
end = s.index("### X15. Known treatment mechanism")
s = s[:start] + s[end:]

held = "technical-reference/longitudinal-tmle.md#one-baseline-treatment-held-over-the-nodes"
edit(
    """Both parts need a pinned commit of their comparator, because `survtmle` and MOSS are archived on
CRAN. Part (b) supplies a one-step band over the whole curve.""",
    f"""Both parts need a pinned commit of their comparator, because `survtmle` and MOSS are archived on
CRAN. Part (b) supplies a one-step band over the whole curve. `tmle3` `tmle_survival` at the
pinned `ed72f8a` is a second part (b) candidate. It takes constrained hazard steps, a binary
treatment, and the grid $1, \\dots, \\max \\tilde T$. A pairing must give it the grid of the
`cleverly` fit.

Both parts start from the
[held point-treatment design]({held}) and from `TimeToEvent`, which carry the per-node
indicators, the masks, the censoring and the grid. The `survtmle` runner of the
`point-treatment-survival` study takes `method=`, so part (a) needs no new image.""",
)
edit(
    """continuous-time interval, so the existing longitudinal rows do not transfer. The point-treatment
design of [X13](#x13-point-treatment-survival-and-time-to-event-input) and the whole-curve
targeting of [X14](#x14-hazard-based-and-monotone-survival-curves) come first.""",
    f"""continuous-time interval, so the existing longitudinal rows do not transfer. The whole-curve
targeting of [X14](#x14-hazard-based-and-monotone-survival-curves) comes first. On a discrete
grid, a `concrete` intervention on the baseline treatment is a
[held point-treatment design]({held}) with a plan at node 1. A stochastic intervention is a
[known stochastic policy](technical-reference/longitudinal-tmle.md#known-stochastic-policies) at
that node.""",
)
edit(
    "| (g) early stop on a C-TMLE path | stop the greedy search after a declared number of steps without a risk improvement | a cheaper path. The fit keeps its `working_mechanism_plugin` status | `ctmle` `patience` |\n",
    "| (g) early stop on a C-TMLE path | stop the greedy search after a declared number of steps without a risk improvement | a cheaper path. The fit keeps its `working_mechanism_plugin` status | `ctmle` `patience` |\n"
    "| (h) hazard and outcome bounds | bound each node's regression into a declared interval before the logistic fluctuation | a fit on a declared range of the hazard or the iterated mean | `survtmle` `bounds` |\n",
)
p.write_bytes(s.encode("utf-8"))
