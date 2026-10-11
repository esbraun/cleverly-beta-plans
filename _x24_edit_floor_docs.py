import json
from pathlib import Path


def edit(path: str, pairs: list[tuple[str, str]]) -> None:
    p = Path(path)
    s = p.read_text(encoding="utf-8")
    for old, new in pairs:
        assert s.count(old) == 1, (path, s.count(old), old[:90])
        s = s.replace(old, new)
    p.write_text(s, encoding="utf-8", newline="\n")


edit(
    "docs/roadmap.md",
    [
        (
            "Fewer than 4 clusters is a declared floor (fewer than 2 degrees of freedom), not a missing theorem | `few_cluster_plugin` below 4 positive-mass clusters. $t_{J-2}$ from 4 to 39.",
            "An interval at 4 to 9 clusters, which no registered study measures | `few_cluster_plugin` below 10 positive-mass clusters, the smallest count the registered study measures. $t_{J-2}$ from 10 to 39.",
        ),
        (
            """A clustered `TMLE`, `DRTMLE` or in-sample `LTMLE` fit reports a Student $t$ interval with $J-2$
degrees of freedom when it reads 4 to 39 clusters with positive weight mass
([clusters](technical-reference/inference.md#clusters)). Below 4 such clusters, in the fit or in
one reported baseline stratum, the fit takes the `"few_cluster_plugin"` status. That count is a
declared floor, because $t_1$ has no finite mean. It is not a missing theorem.""",
            """A clustered `TMLE`, `DRTMLE` or in-sample `LTMLE` fit reports a Student $t$ interval with $J-2$
degrees of freedom when it reads 10 to 39 clusters with positive weight mass
([clusters](technical-reference/inference.md#clusters)). Below 10 such clusters, in the fit or
in one reported baseline stratum, the fit takes the `"few_cluster_plugin"` status. 10 is the
smallest count the registered few-cluster study measures. F28 owns 4 to 9 clusters, and below 4
the reference would have fewer than 2 degrees of freedom.""",
        ),
        (
            "| an interval below 4 clusters | none. The floor is declared, and it stays at 4 |\n",
            "| an interval below 4 clusters | none. $t_1$ has no finite mean, so 4 stays a floor of any future interval |\n",
        ),
        (
            "| an interval at 4 to 9 clusters | a measurement. The registered few-cluster study starts at 10 clusters.",
            "| an interval at 4 to 9 clusters | a registered measurement, which would reopen these fits. The registered few-cluster study starts at 10 clusters.",
        ),
    ],
)
edit(
    "docs/technical-reference/inference.md",
    [
        (
            "| `\"few_cluster_plugin\"` | a `TMLE`, `DRTMLE`, or `LTMLE` fit with `id=` and fewer than 4 clusters",
            "| `\"few_cluster_plugin\"` | a `TMLE`, `DRTMLE`, or `LTMLE` fit with `id=` and fewer than 10 clusters",
        ),
        (
            "A clustered fit that reads $J$ clusters with positive weight mass, with $4 \\le J < 40$, reports",
            "A clustered fit that reads $J$ clusters with positive weight mass, with $10 \\le J < 40$, reports",
        ),
        (
            """Below 4 clusters with positive weight mass, in the fit or in one reported baseline stratum, the fit
takes `"few_cluster_plugin"`. That floor gives 2 degrees of freedom, and
[F28](../roadmap.md#f28-finite-sample-limits-of-clustered-intervals) records it. The status is""",
            """Below 10 clusters with positive weight mass, in the fit or in one reported baseline stratum, the
fit takes `"few_cluster_plugin"`. 10 is the smallest count that the registered few-cluster study
measures, and [F28](../roadmap.md#f28-finite-sample-limits-of-clustered-intervals) owns 4 to 9
clusters. The status is""",
        ),
    ],
)
edit(
    "docs/technical-reference/cv-tmle.md",
    [
        (
            "Below 40 clusters the interval uses a $t$ reference, and below 4 the fit withholds it, as [clusters](inference.md#clusters) states |",
            "Below 40 clusters the interval uses a $t$ reference, and below 10 the fit withholds it, as [clusters](inference.md#clusters) states |",
        ),
        (
            """The package follows Nugent et al. From 4 to 39 positive-mass clusters, in the fit or in the stratum
an estimate reads, each estimate uses $t$ with $J-2$ degrees of freedom. Below 4 such clusters the
fit takes the `"few_cluster_plugin"` status, in sample or cross-fitted.""",
            """The package follows Nugent et al. From 10 to 39 positive-mass clusters, in the fit or in the
stratum an estimate reads, each estimate uses $t$ with $J-2$ degrees of freedom. Below 10 such
clusters the fit takes the `"few_cluster_plugin"` status, in sample or cross-fitted, because no
registered study measures an interval there.""",
        ),
        (
            "[F28](../roadmap.md#f28-finite-sample-limits-of-clustered-intervals) records the floor.",
            "[F28](../roadmap.md#f28-finite-sample-limits-of-clustered-intervals) owns 4 to 9 clusters.",
        ),
    ],
)
edit(
    "docs/technical-reference/scope-and-refusals.md",
    [
        (
            "`LTMLE` fit with `id=` and fewer than 4 positive-mass clusters in the fit or one reported baseline stratum",
            "`LTMLE` fit with `id=` and fewer than 10 positive-mass clusters in the fit or one reported baseline stratum",
        ),
        (
            "interval. From 4 to 39 such clusters the fit reports intervals on a Student $t$ reference with $J - 2$ degrees of freedom, as Nugent et al. (2024), Section 2.2, recommend. Below 4 the reference has fewer than 2 degrees of freedom, and the package declares that floor.",
            "interval. From 10 to 39 such clusters the fit reports intervals on a Student $t$ reference with $J - 2$ degrees of freedom, as Nugent et al. (2024), Section 2.2, recommend. 10 is the smallest count that the registered few-cluster study measures.",
        ),
        (
            "[F28](../roadmap.md#f28-finite-sample-limits-of-clustered-intervals) records the floor |",
            "[F28](../roadmap.md#f28-finite-sample-limits-of-clustered-intervals) owns 4 to 9 clusters |",
        ),
    ],
)
edit(
    "docs/technical-reference/point-treatment-tmle.md",
    [("mass the interval uses a Student $t$ reference, and below 4 the fit withholds it", "mass the interval uses a Student $t$ reference, and below 10 the fit withholds it")],
)
edit(
    "docs/technical-reference/longitudinal-tmle.md",
    [("it reports Student $t$ intervals, and below 4 it takes", "it reports Student $t$ intervals, and below 10 it takes")],
)
edit(
    "docs/user-guide/data-design.md",
    [("  degrees of freedom. Below 4 such clusters it reports no interval.", "  degrees of freedom. Below 10 such clusters it reports no interval.")],
)
edit(
    "docs/user-guide/results-assessment.md",
    [
        ("A clustered fit refuses them below 4 clusters", "A clustered fit refuses them below 10 clusters"),
        ("the summary prints a `df` column. Below 4 such clusters it reports no interval.", "the summary prints a `df` column. Below 10 such clusters it reports no interval."),
    ],
)
edit(
    "docs/workflow.md",
    [("Below 40 households the interval uses a Student t reference. Below 4\nhouseholds", "Below 40 households the interval uses a Student t reference. Below 10\nhouseholds")],
)
edit(
    "docs/technical-reference/natural-extension-verdicts.md",
    [
        (
            "`few_cluster_plugin` applies below 4 clusters only |",
            "`few_cluster_plugin` applies below 10 clusters only |",
        ),
        (
            "The fold-evaluated cluster variance is centered within each fold, and each validation fold needs 2 clusters |",
            "The interval floor is 10 clusters, the smallest count the registered study measures; F28 owns 4 to 9. The fold-evaluated cluster variance is centered within each fold, and each validation fold needs 2 clusters |",
        ),
    ],
)
p = Path("docs/examples/cross-fitting.ipynb")
raw = p.read_text(encoding="utf-8")
nb = json.loads(raw)
src = nb["cells"][22]["source"]
i = src.index("$m/(m-1)$ for $m$ teams. With 40 teams or more the interval uses a normal reference.\n")
src[i + 2 : i + 4] = [
    "With 10 to 39 teams the interval uses a $t$ reference with $m-2$ degrees of freedom. Fewer\n",
    "than 10 teams give a point estimate only. Teams may hold different numbers of patients. A\n",
]
nb["cells"][22]["source"] = src
indent = 1 if '\n "cells"' in raw else 2
p.write_text(json.dumps(nb, ensure_ascii=False, indent=indent) + "\n", encoding="utf-8", newline="\n")
print("ok")
