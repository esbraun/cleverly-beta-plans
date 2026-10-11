r"""Apply the X18 roadmap restructure to docs/roadmap.md.

Run from the worktree root, on main's merged roadmap:
    .venv/Scripts/python.exe C:/Users/erics/Documents/Projects/cleverly-beta-plans/_x18_roadmap_apply.py STRATA_LINK

STRATA_LINK is the markdown link to the strata study that RM36 registers, as main has it after
the RM36 merge (for example "[the stratified-target study](technical-reference/method-evidence/...md)").
Each replacement asserts that its anchor text is present, so a drifted roadmap fails loudly.
"""

from __future__ import annotations

import re
import sys

PATH = "docs/roadmap.md"
VERDICTS = "technical-reference/natural-extension-verdicts.md"
X18_COMMIT = "6a55f0388b703765eab79c78efec82474e67ab8e"

strata_link = sys.argv[1] if len(sys.argv) > 1 else None
if not strata_link:
    raise SystemExit("pass the RM36 strata-study link as the first argument")

s = open(PATH, encoding="utf-8").read()


def replace_once(old: str, new: str) -> None:
    global s
    count = s.count(old)
    assert count == 1, (count, old[:120])
    s = s.replace(old, new)


def section(heading: str) -> str:
    """The text of one ### section, heading included, up to the next ## or ### heading."""
    start = s.index(f"\n### {heading}\n") + 1
    match = re.compile(r"\n##+ ").search(s, start + 4)
    assert match is not None
    return s[start : match.start() + 1]


def cut(heading: str) -> str:
    global s
    text = section(heading)
    s = s.replace(text, "", 1)
    return text


def row(prefix: str) -> str:
    """The full table line that starts with ``prefix``."""
    start = s.index("\n" + prefix) + 1
    end = s.index("\n", start)
    return s[start:end]


def label(text: str) -> str:
    return f"[{text}]({VERDICTS})"


# 1. The record sentence of the intro.
replace_once(
    "[The roadmap at commit `4ce96cda`](https://github.com/esbraun/cleverly-tmle/blob/4ce96cda2bda93ba9233026977e3ff63ea3e0003/docs/roadmap.md)\nholds the record of each one.",
    "[The roadmap at commit `4ce96cda`](https://github.com/esbraun/cleverly-tmle/blob/4ce96cda2bda93ba9233026977e3ff63ea3e0003/docs/roadmap.md)\n"
    "holds the record of each one. The natural-extension review left the file when it was\n"
    f"complete. [The roadmap at commit `{X18_COMMIT[:8]}`](https://github.com/esbraun/cleverly-tmle/blob/{X18_COMMIT}/docs/roadmap.md#x18-natural-extension-reviews)\n"
    f"holds its questions, and the [natural-extension verdicts]({VERDICTS}) hold its answers.",
)

# 2. The main grid, priority 1.
old_rows = [
    row("| 1.2 | Natural-extension reviews"),
    row("| 1.3 | Modified treatment policies"),
    row("| 1.4 | Point-treatment survival"),
    row("| 1.5 | Known treatment mechanism"),
    row("| 1.6 | Outcome-adaptive C-TMLE intervals"),
    row("| 1.7 | C-TMLE candidate sequences"),
    row("| 1.8 | Sequential doubly robust"),
    row("| 1.9 | Hazard-based"),
    row("| 1.10 | Incremental interventions over time"),
    row("| 1.11 | Targeting and fitting options"),
    row("| 1.12 | Adaptive-propensity IPTW"),
]
x8_row = row("| 3.4 | Stratified incremental and MSM targeting")
renumbered = []
for number, line in zip(range(8, 18), old_rows[1:], strict=True):
    renumbered.append(re.sub(r"^\| 1\.\d+ \|", f"| 1.{number} |", line))
new_rows = [
    f"| 1.1 | Multi-arm missing-outcome DR-TMLE | {label('published support; armwise extension')} | none | [F4](#f4-multi-arm-missing-outcome-dr-tmle) |",
    f"| 1.2 | Composite-indicator missing-data DR-TMLE | {label('published support; indicator-reduction extension')} | F4 for the multi-arm missing-outcome path | [X23](#x23-composite-indicator-missing-data-dr-tmle) |",
    f"| 1.3 | Missing-outcome attributable effects | {label('published support; stack extension')} | the shipped missing-outcome natural-course and arm means | [F20](#f20-missing-outcome-attributable-effects) |",
    f"| 1.4 | Stratified incremental and MSM targeting | {label('published support; finite-partition extension')} | implemented pooled stratified fluctuation, and marginal incremental and MSM targeting; {strata_link} | [X8](#x8-stratified-incremental-and-msm-targeting) |",
    f"| 1.5 | Clustered intervals at unequal cluster sizes and at few clusters | {label('published support; cluster-as-unit extension')} | the shipped grouped point-treatment split | [X24](#x24-clustered-intervals-at-unequal-cluster-sizes-and-at-few-clusters) |",
    f"| 1.6 | Cross-fitted clustered longitudinal TMLE | {label('published support; cluster-as-unit extension')} | X24 | [X25](#x25-cross-fitted-clustered-longitudinal-tmle) |",
    f"| 1.7 | Known stochastic categorical policies at a longitudinal node | {label('published support; known-weight extension')} | shipped categorical longitudinal nodes | [F1](#f1-stochastic-categorical-policies-at-a-longitudinal-node) |",
    *renumbered,
    f"| 1.18 | Plug-in omitted-variable limits with a declared parametric mechanism | {label('published support; stacked-equation extension')} | the shipped plug-in bound | [X26](#x26-plug-in-omitted-variable-limits-with-a-declared-parametric-mechanism) |",
]
replace_once("\n".join(old_rows), "\n".join(new_rows))
replace_once(x8_row + "\n", "")
for old_number, new_number in ((5, 4), (6, 5), (7, 6)):
    line = row(f"| 3.{old_number} |")
    replace_once(line, line.replace(f"| 3.{old_number} |", f"| 3.{new_number} |", 1))

# 3. The future investigations grid.
for prefix in (
    "| Stochastic categorical policies at a longitudinal node |",
    "| Multi-arm missing-outcome DR-TMLE |",
    "| Missing-outcome attributable effects |",
):
    replace_once(row(prefix) + "\n", "")
replace_once(
    " The one-sided limits and `rva` refuse. X18 part (h) reviews a natural extension |",
    " The one-sided limits and `rva` refuse for every mechanism learner except the declared parametric model that [X26](#x26-plug-in-omitted-variable-limits-with-a-declared-parametric-mechanism) implements |",
)
replace_once(
    " X18 parts (a) and (b) check observational missing outcomes and missing treatment |",
    " An observational missing outcome and a missing treatment on `DRTMLE` moved to [X23](#x23-composite-indicator-missing-data-dr-tmle) |",
)
replace_once(
    " Neither reports an interval. X18 parts (f) and (g) reviews a natural extension |",
    " Neither reports an interval. The point-treatment boundaries moved to [X24](#x24-clustered-intervals-at-unequal-cluster-sizes-and-at-few-clusters), and the longitudinal row to [X25](#x25-cross-fitted-clustered-longitudinal-tmle) |",
)
replace_once(
    "The greedy, ordered, and discrete paths refuse `ci`, `pvalue`, and `std_error`,",
    "The greedy, ordered, and discrete paths refuse `ci`, `pvalue`, and `std_error`, except a `discrete` fit whose one declared candidate is the full adjustment set,",
)

# 4. The detailed contracts.
cut("X18. Natural-extension reviews")
cut("X8. Stratified incremental and MSM targeting")
cut("F1. Stochastic categorical policies at a longitudinal node")
cut("F4. Multi-arm missing-outcome DR-TMLE")
cut("F20. Missing-outcome attributable effects")

new_sections = open(
    "C:/Users/erics/Documents/Projects/cleverly-beta-plans/_x18_roadmap_sections.md", encoding="utf-8"
).read()
before_main, after_main = new_sections.split("<!-- X26 -->\n")
before_main = before_main.replace("STRATA_LINK", strata_link)
replace_once("### X12. Modified treatment policies", before_main + "### X12. Modified treatment policies")
replace_once("### X2. Replicate-weight designs", after_main + "### X2. Replicate-weight designs")

# 5. X17 part (d).
replace_once(
    "| (d) the cross-fitted form | fold-local outcome and propensity fits, with one pooled coefficient per arm | Theorem 1 with cross-fitted nuisances. Appendix D outlines this form. [X18](#x18-natural-extension-reviews) records the verdict before this part ships |",
    "| (d) the cross-fitted form | fold-local outcome and propensity fits, with one pooled coefficient per arm | Theorem 1 with cross-fitted nuisances. The author preprint (arXiv:1901.05056), Appendix D, \"Cross-validated CTMLE\", printed page 26, states this step: fold-trained nuisances, one $\\epsilon_n$ \"found by pooling over the validation samples\", and sample splitting in place of the Donsker condition (iv). Its pooled coefficient matches this part. The [natural-extension verdicts](technical-reference/natural-extension-verdicts.md) record it as part (k). Take the final page numbers from the published Supplement A |",
)

# 6. F26, F22 and F5 narrow.
replace_once(
    "[X18](#x18-natural-extension-reviews) part (h) reviews the stacked estimating equation for a declared parametric\nmechanism.\n",
    "The stacked estimating equation for a declared unpenalized logistic or multinomial mechanism moved\n"
    "to [X26](#x26-plug-in-omitted-variable-limits-with-a-declared-parametric-mechanism). This item keeps\n"
    "every other mechanism learner, a Super Learner that contains that model included. The bound reads\n"
    "the fit's own $\\hat g$, so only the fit's own learner can supply the stacked score.\n",
)
f22_old = section("F22. Grouped cross-fitting beyond point-treatment TMLE")
assert "No read source gives it" in f22_old and "Two boundaries of the shipped grouped split" in f22_old
replace_once(
    f22_old,
    open(
        "C:/Users/erics/Documents/Projects/cleverly-beta-plans/_x18_roadmap_f22.md", encoding="utf-8"
    ).read(),
)
replace_once(
    "| Grouped cross-fitting beyond point-treatment TMLE | a split law and a cluster-robust variance for the C-TMLE selection folds, a cluster-robust variance for the cross-fitted longitudinal recursion under a grouped draw, and for the point-treatment fits an interval result at unequal cluster sizes and a $t$-reference claim at few clusters |",
    "| Grouped cross-fitting beyond point-treatment TMLE | a split law and a cluster-robust variance for the C-TMLE selection folds and the candidate the search stops at |",
)
replace_once(
    "These items are hard stops. Move one into the main roadmap only after a published paper supplies\n"
    "the missing result.",
    "These items are hard stops. Move one into the main roadmap only after a published paper supplies\n"
    "the missing result, or after the [Eligibility](#eligibility) rule qualifies it as a natural\n"
    "extension.",
)
replace_once(
    "mediation, and missing treatment where each variant lacks evidence. Ordinary-TMLE implementations do\n"
    "not establish collaborative or doubly robust inference for these compositions.\n"
    "[X18](#x18-natural-extension-reviews) parts (a) and (b) check whether the\n"
    "DR-TMLE theorem extends to an observational missing outcome and to a missing treatment.\n",
    "mediation, and a missing treatment on `CTMLE`, where each variant lacks evidence. Ordinary-TMLE\n"
    "implementations do not establish collaborative or doubly robust inference for these compositions.\n"
    "An observational missing outcome and a missing treatment on `DRTMLE` moved to\n"
    "[X23](#x23-composite-indicator-missing-data-dr-tmle), which reduces each to a composite indicator.\n",
)

assert "X18](" not in s and "#x18-" not in s.replace(f"{X18_COMMIT}/docs/roadmap.md#x18-natural-extension-reviews", "")
open(PATH, "w", encoding="utf-8", newline="\n").write(s)
print("applied")
