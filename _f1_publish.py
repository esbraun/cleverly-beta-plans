from pathlib import Path


def edit(path, pairs):
    p = Path(path)
    s = p.read_text(encoding="utf-8")
    for old, new in pairs:
        assert s.count(old) == 1, (path, old[:70])
        s = s.replace(old, new)
    p.write_text(s, encoding="utf-8", newline="\n")


PAGE = "method-evidence/stochastic-categorical-longitudinal-tmle.md"

edit(
    "docs/technical-reference/method-evidence/index.md",
    [("ordinary-categorical-longitudinal-tmle\n", "ordinary-categorical-longitudinal-tmle\nstochastic-categorical-longitudinal-tmle\n")],
)
row = (
    "| stochastic categorical longitudinal TMLE | R `lmtp` 1.5.4 at commit `f04a2b4`, through a policy adapter that copies each unit four times, with exact policy ratios and one all-row fold "
    "| two regimen means and their contrasts against `low` under known stochastic policies, plus the `low` mean, across three labelled levels at two nodes; ordinary pointwise 95% Wald intervals "
    "| [10/10 implementation-estimand tests against known truth pass using 99% confidence bounds](stochastic-categorical-longitudinal-tmle.md#accuracy-against-known-truth) "
    "| [5/5 paired similarity and non-inferiority tests pass using 99% confidence bounds; the policy mean pairs to 4.9e-11, and the `low` and contrast rows to about 9e-3 per sample](stochastic-categorical-longitudinal-tmle.md#agreement-with-the-canonical-implementation) "
    "| [29/30 cells pass: double robustness, three-size and root-n checks, exact-EIF calibration of the policy contrast, a survival policy and a working model over policy cells, null, targeting, policy and randomizer-projection controls, a fully grown tree pair and a simultaneous band; the power cell is red by design under `reporting`](stochastic-categorical-longitudinal-tmle.md#theory-properties) "
    "| 2,000 replications x n=2,000 on one law; worst standardized bias 0.0603, lowest coverage 0.9355 "
    "| [eight declared limits; one law with policies on a quarter grid; no study cell for weights, clusters, competing risks, a continuous outcome or fold repeats](stochastic-categorical-longitudinal-tmle.md#limits) |\n"
)
p = Path("docs/technical-reference/method-evidence/validation-grid.md")
s = p.read_text(encoding="utf-8")
i = s.index("| ordinary categorical longitudinal TMLE | R `lmtp` 1.5.4")
j = s.index("\n", i) + 1
s = s[:j] + row + s[j:]
p.write_text(s, encoding="utf-8", newline="\n")

edit(
    "docs/technical-reference/evidence.md",
    [
        (
            "which replicates each unit four times; its run is pending |",
            f"which replicates each unit four times. [The study](method-evidence/stochastic-categorical-longitudinal-tmle.md) passes 10/10 truth tests, 5/5 paired tests and 29/30 cells; the power cell is red by design |",
        )
    ],
)
edit(
    "docs/technical-reference/longitudinal-tmle.md",
    [
        (
            "The `simultaneous_coverage` cell of the registered study measures the band, and its run is pending |",
            "The `simultaneous_coverage` cells of the [registered study](method-evidence/stochastic-categorical-longitudinal-tmle.md) measure the band and its pointwise control |",
        ),
        (
            "smoke run, which is not committed, must pair the policy mean to within the declared gate of\n$10^{-6}$. The study's committed primary rows will carry the measured pairs.",
            "smoke run required the policy mean to pair within $10^{-6}$. Over the 2,000 committed\nreplications it pairs to $4.9 \\times 10^{-11}$. The `low` mean and the two contrasts pair to about\n$9 \\times 10^{-3}$ per sample only, because `lmtp` pools label nodes over every arm. The\n[study page](method-evidence/stochastic-categorical-longitudinal-tmle.md) gives every verdict.",
        ),
    ],
)
edit(
    "docs/technical-reference/natural-extension-verdicts.md",
    [
        (
            "| implemented, for a known policy density that does not read the natural value $A_t$. Its registered study is declared and not yet run |",
            "| shipped, for a known policy density that does not read the natural value $A_t$ |",
        )
    ],
)
edit(
    "docs/technical-reference/scope-and-refusals.md",
    [
        (
            "Exact-law tests cover it, and its registered study is declared and not yet run |",
            "Exact-law tests and the [registered study](method-evidence/stochastic-categorical-longitudinal-tmle.md) cover it |",
        )
    ],
)
print("ok")
