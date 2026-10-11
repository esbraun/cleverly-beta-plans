r"""Apply the X18 edits that cite X23 to X26 (run after _x18_roadmap_apply.py).

Run from the worktree root. Each replacement asserts its anchor text.
"""

from __future__ import annotations

X23 = "x23-composite-indicator-missing-data-dr-tmle"
X24 = "x24-clustered-intervals-at-unequal-cluster-sizes-and-at-few-clusters"
X25 = "x25-cross-fitted-clustered-longitudinal-tmle"
F4 = "f4-multi-arm-missing-outcome-dr-tmle"


def edit(path: str, pairs: list[tuple[str, str]]) -> None:
    s = open(path, encoding="utf-8").read()
    for old, new in pairs:
        count = s.count(old)
        assert count >= 1, (path, old[:100])
        s = s.replace(old, new)
    open(path, "w", encoding="utf-8", newline="\n").write(s)


edit(
    "docs/technical-reference/scope-and-refusals.md",
    [
        (
            "[X18](../roadmap.md#x18-natural-extension-reviews) part (b) reviews a missing treatment |",
            f"[X23](../roadmap.md#{X23}) holds an observational missing outcome and a missing treatment, both through a composite indicator |",
        ),
    ],
)

edit(
    "docs/technical-reference/dr-tmle/supported-estimands.md",
    [
        (
            "| observational treatment with `delta=` | Díaz & van der Laan (2017) derives the construction for randomized trials; the canonical package accepting observational treatment is implementation provenance, not a theorem for that composition |",
            "| observational treatment with `delta=` | not written yet. Díaz & van der Laan (2017) derive their construction for randomized trials. Benkeser, Carone, van der Laan and Gilbert (2017), Theorem 1, applies to the composite indicator $\\Delta \\cdot 1\\{A = a\\}$, which `drtmle` 1.1.2 also uses. [X23](../../roadmap.md#" + X23 + ") holds the work |\n"
            "| `delta=` with three or more arms | not written yet. Díaz & van der Laan (2017), Theorem 2, applies to each arm through $1\\{A = a\\}$, and the arms stack on the same rows. [F4](../../roadmap.md#" + F4 + ") holds the work |",
        ),
        (
            "[X18](../../roadmap.md#x18-natural-extension-reviews) part (b) reviews the indicator reduction to $\\Delta_A \\cdot \\Delta_Y \\cdot 1\\{A = a\\}$ |",
            "Not written yet. [X23](../../roadmap.md#" + X23 + ") holds the indicator reduction to $\\Delta_A \\cdot \\Delta_Y \\cdot 1\\{A = a\\}$ |",
        ),
    ],
)

edit(
    "docs/technical-reference/cv-tmle.md",
    [
        (
            "No source covers treatment-stratified grouped folds for an observational estimator. No source\n"
            "covers cross-fitted longitudinal TMLE with whole-cluster folds. The package refuses both.\n",
            "No source covers treatment-stratified grouped folds for an observational estimator, and the\n"
            "package refuses them. Cross-fitted longitudinal TMLE with whole-cluster folds qualifies as a\n"
            "natural extension, with the cluster as the unit. The package refuses it until\n"
            f"[X25](../roadmap.md#{X25}) ships it.\n",
        ),
        (
            "`plugin_interval` keep the diagnostic.\n\nNo source read here supports a normal reference interval",
            "`plugin_interval` keep the diagnostic.\n\n"
            f"[X24](../roadmap.md#{X24}) holds the ratio-of-cluster-sums curve that relaxes the\n"
            "equal-size condition.\n\nNo source read here supports a normal reference interval",
        ),
        (
            "both statuses, and [F22](../roadmap.md#f22-grouped-cross-fitting-beyond-point-treatment-tmle)\n"
            "holds the routes that reopen them.\n",
            f"both statuses, and [X24](../roadmap.md#{X24}) holds the routes that reopen them.\n",
        ),
    ],
)

edit(
    "docs/technical-reference/inference.md",
    [
        (
            "[Clusters](#clusters) gives the reason | raise `CapabilityError` with the reason of the status | `cluster-robust plug-in se` | [F22](../roadmap.md#f22-grouped-cross-fitting-beyond-point-treatment-tmle) |",
            f"[Clusters](#clusters) gives the reason | raise `CapabilityError` with the reason of the status | `cluster-robust plug-in se` | [X24](../roadmap.md#{X24}) |",
        ),
        (
            "[Clusters](#clusters) gives the reason | raise `CapabilityError` with the reason of the status | `normal-reference se` | [F22](../roadmap.md#f22-grouped-cross-fitting-beyond-point-treatment-tmle) |",
            f"[Clusters](#clusters) gives the reason | raise `CapabilityError` with the reason of the status | `normal-reference se` | [X24](../roadmap.md#{X24}) |",
        ),
        (
            "sources. [F22](../roadmap.md#f22-grouped-cross-fitting-beyond-point-treatment-tmle) holds the\n"
            "route that reopens each setting.\n",
            f"sources. [X24](../roadmap.md#{X24}) holds the route that reopens each\nsetting.\n",
        ),
    ],
)

edit(
    "src/cleverly/_inference_status.py",
    [
        (
            "# interval below this count; F22 in docs/roadmap.md holds the reopen route.",
            "# interval below this count; X24 in docs/roadmap.md holds the reopen route.",
        ),
        (
            '"but no result for this cross-fitted construction. F22 in "\n'
            '                "docs/roadmap.md reopens this when a result covers unequal cluster sizes."',
            '"but no result for this cross-fitted construction. X24 in "\n'
            '                "docs/roadmap.md holds the work that reopens this."',
        ),
        ('"or p-value is available for this fit, and F22 in the roadmap is the "', '"or p-value is available for this fit, and X24 in the roadmap is the "'),
        ('"plugin_std_error and plugin_interval. F22 in docs/roadmap.md reopens this "', '"plugin_std_error and plugin_interval. X24 in docs/roadmap.md reopens this "'),
        ('"p-value is available for this fit, and F22 in the roadmap is the condition "', '"p-value is available for this fit, and X24 in the roadmap is the condition "'),
        ('reopened_by="F22",', 'reopened_by="X24",'),
    ],
)

edit(
    "src/cleverly/inference/cluster.py",
    [("``docs/technical-reference/inference.md`` states, and F22 holds the route", "``docs/technical-reference/inference.md`` states, and X24 holds the route")],
)

edit(
    "src/cleverly/estimators/drtmle.py",
    [
        (
            '"missing-outcome DRTMLE currently supports a binary randomized treatment; "\n'
            '                    "the per-arm multi-level assembly has not been certified against the "\n'
            '                    "published missing-data theorem"',
            '"missing-outcome DRTMLE supports two treatment arms. The armwise assembly "\n'
            '                    "for three or more arms applies Theorem 2 of Diaz and van der Laan "\n'
            '                    "(2017) to each arm, and it is not written yet; docs/roadmap.md F4 "\n'
            '                    "tracks this work"',
        ),
        (
            '"adjustment, or pass treatment_probabilities= to fit(). Observational "\n'
            '                    "treatment remains unsupported by the published theorem."',
            '"adjustment, or pass treatment_probabilities= to fit(). An observational "\n'
            '                    "treatment needs the composite-indicator construction, which is not "\n'
            '                    "written yet; docs/roadmap.md X23 tracks this work."',
        ),
    ],
)

edit(
    "src/cleverly/longitudinal/estimator.py",
    [
        (
            '"cross-fitted longitudinal TMLE has no clustered result. A grouped draw "\n'
            '                "keeps each cluster whole, and what has not been established for the "\n'
            '                "sequential recursion is the cluster-robust variance of its targeted "\n'
            '                "estimate under one; docs/roadmap.md F22 tracks this stop. "',
            '"cross-fitted longitudinal TMLE has no clustered result. A grouped draw "\n'
            '                "keeps each cluster whole, and the package has not written the "\n'
            '                "cluster-summed variance of the targeted recursion under one; "\n'
            '                "docs/roadmap.md X25 tracks this work. "',
        ),
    ],
)

edit(
    "src/cleverly/sensitivity/omitted_variable.py",
    [
        (
            '"bounds, rv, max_bias, benchmark() and contour() remain available. docs/roadmap.md F26 "\n'
            '    "tracks this stop"',
            '"bounds, rv, max_bias, benchmark() and contour() remain available. docs/roadmap.md F26 "\n'
            '    "tracks this stop, and docs/roadmap.md X26 tracks the limits for a fit whose own "\n'
            '    "treatment learner is a declared unpenalized logistic or multinomial model"',
        ),
    ],
)
edit(
    "tests/unit/test_cluster_status.py",
    [("``TMLE`` and ``DRTMLE``, and F22 holds the route that reopens each one.", "``TMLE`` and ``DRTMLE``, and X24 holds the route that reopens each one.")],
)
edit(
    "tests/unit/test_longitudinal_cluster_status.py",
    [
        (
            "coefficient, and F22 holds the route that reopens it. ``LTMLE`` refuses ``id=`` above one\nfold, so the in-sample fit is the whole surface.",
            "coefficient, and X24 holds the route that reopens it. ``LTMLE`` refuses ``id=`` above one\nfold until X25 ships, so the in-sample fit is the whole surface.",
        )
    ],
)
edit(
    "tests/unit/test_documentation_links.py",
    [('    assert cited == ["F26"]\n', '    assert cited == ["F26", "X26"]\n')],
)
edit(
    "tests/unit/test_refusals_before_the_nuisance_fit.py",
    [
        (
            '"missing-outcome DRTMLE currently supports a binary randomized treatment",',
            '"missing-outcome DRTMLE supports two treatment arms",',
        )
    ],
)

X26 = "x26-plug-in-omitted-variable-limits-with-a-declared-parametric-mechanism"
edit(
    "docs/technical-reference/natural-extension-verdicts.md",
    [
        ("| X23 |\n", f"| [X23](../roadmap.md#{X23}) |\n"),
        ("| X24 |\n", f"| [X24](../roadmap.md#{X24}) |\n"),
        ("| X25 |\n", f"| [X25](../roadmap.md#{X25}) |\n"),
        ("| X26 |\n", f"| [X26](../roadmap.md#{X26}) |\n"),
    ],
)
print("applied")
