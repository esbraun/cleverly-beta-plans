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
            """A clustered `TMLE`, `DRTMLE` or in-sample `LTMLE` fit reports a Student $t$ interval with $J-2$
degrees of freedom when it reads 10 to 39 clusters with positive weight mass
([clusters](technical-reference/inference.md#clusters)). Below 10 such clusters, in the fit or
in one reported baseline stratum, the fit takes the `"few_cluster_plugin"` status. 10 is the
smallest count the registered few-cluster study measures. F28 owns 4 to 9 clusters, and below 4
the reference would have fewer than 2 degrees of freedom.""",
            """A clustered `TMLE` or `DRTMLE` fit reports a Student $t$ interval with $J-2$ degrees of freedom
when it reads 10 to 39 clusters with positive weight mass, and an in-sample `LTMLE` fit when it
reads 20 to 39 ([clusters](technical-reference/inference.md#clusters)). Below that floor, in the
fit or in one reported baseline stratum, the fit takes the `"few_cluster_plugin"` status. Each
floor is the smallest count the registered few-cluster study measures for that fit. F28 owns 4
to 9 clusters, and 4 to 19 for `LTMLE`. Below 4 the reference would have fewer than 2 degrees of
freedom.""",
        ),
        (
            """| an interval at 4 to 9 clusters | a registered measurement, which would reopen these fits. The registered few-cluster study starts at 10 clusters. At 4 clusters a pre-run probe found 0.25% to 9% of draws on which a fit cannot run, because the outcome does not vary among one plan's followers or a training fold lacks an outcome class |""",
            """| an interval at 4 to 9 clusters, or at 4 to 19 for `LTMLE` | a registered measurement, which would reopen these fits. The registered few-cluster study starts at 10 clusters, and its in-sample `LTMLE` cells at 20. At 4 clusters a pre-run probe found 0.25% to 9% of draws on which a fit cannot run, because the outcome does not vary among one plan's followers or a training fold lacks an outcome class. At 10 clusters the first full run lost 1 `LTMLE` fit in 4,000 in each size law the same way |""",
        ),
        (
            """| the fold-evaluated variance at few clusters per fold | a calibration result for the centered fold cluster variance.""",
            """| a fold-evaluated interval at 40 clusters or more | a fold-evaluated degrees-of-freedom rule $t(\\min(J-2, J-V))$ at 40 clusters or more, with its own registered study that passes. The unequal-size study's fold-evaluated pair at 40 clusters in 10 folds reads coverage 0.9325, with lower endpoint 0.918 against the 0.92 floor, on the normal reference that the rule keeps there |
| the fold-evaluated variance at few clusters per fold | a calibration result for the centered fold cluster variance.""",
        ),
        (
            "`few_cluster_plugin` below 10 positive-mass clusters, the smallest count the registered study measures. $t_{J-2}$ from 10 to 39.",
            "`few_cluster_plugin` below 10 positive-mass clusters, and below 20 for `LTMLE`, the smallest counts the registered study measures. $t_{J-2}$ from 10 (20 for `LTMLE`) to 39.",
        ),
        (
            "An interval at 4 to 9 clusters, which no registered study measures |",
            "An interval at 4 to 9 clusters (4 to 19 for `LTMLE`), which no registered study measures, and a fold-evaluated degrees-of-freedom rule at 40 clusters or more |",
        ),
    ],
)
p = Path("docs/roadmap.md")
s = p.read_text(encoding="utf-8")
lines = s.split("\n")
i = next(k for k, line in enumerate(lines) if line.startswith("| `F28` |"))
lines[i] = (
    "| `F28` | finite-sample limits of clustered intervals: the listed few-cluster, unequal-size or "
    "fold-evaluated cells of `clustered-few-cluster-tmle` and `clustered-unequal-cvtmle` | a "
    "published small-sample correction or reference for the cluster-summed TMLE curve, and a "
    "registered study whose listed cells pass their existing margins at their existing budgets. "
    "For the fold-evaluated pair of `clustered-unequal-cvtmle` at 40 clusters in 10 folds: a "
    "fold-evaluated degrees-of-freedom rule $t(\\min(J-2, J-V))$ at 40 clusters or more, with its "
    "own registered study that passes ([F28](#f28-finite-sample-limits-of-clustered-intervals)) |"
)
p.write_text("\n".join(lines), encoding="utf-8", newline="\n")

edit(
    "docs/technical-reference/inference.md",
    [
        (
            "| `\"few_cluster_plugin\"` | a `TMLE`, `DRTMLE`, or `LTMLE` fit with `id=` and fewer than 10 clusters with positive weight mass in the fit or one reported baseline stratum. `LTMLE` takes `id=` in sample only.",
            "| `\"few_cluster_plugin\"` | a `TMLE` or `DRTMLE` fit with `id=` and fewer than 10 clusters with positive weight mass in the fit or one reported baseline stratum, or an `LTMLE` fit with fewer than 20. `LTMLE` takes `id=` in sample only.",
        ),
        (
            "A clustered fit that reads $J$ clusters with positive weight mass, with $10 \\le J < 40$, reports",
            "A clustered fit that reads $J$ clusters with positive weight mass, with $10 \\le J < 40$ ($20 \\le J < 40$ for `LTMLE`), reports",
        ),
        (
            """Below 10 clusters with positive weight mass, in the fit or in one reported baseline stratum, the
fit takes `"few_cluster_plugin"`. 10 is the smallest count that the registered few-cluster study
measures, and [F28](../roadmap.md#f28-finite-sample-limits-of-clustered-intervals) owns 4 to 9
clusters. The status is""",
            """Below 10 clusters with positive weight mass, in the fit or in one reported baseline stratum, the
fit takes `"few_cluster_plugin"`. An `LTMLE` fit takes it below 20. Each floor is the smallest
count that the registered few-cluster study measures for that fit
(`MINIMUM_INTERVAL_CLUSTERS` and `MINIMUM_LONGITUDINAL_INTERVAL_CLUSTERS`), and
[F28](../roadmap.md#f28-finite-sample-limits-of-clustered-intervals) owns the counts below. The
status is""",
        ),
    ],
)
edit(
    "docs/technical-reference/longitudinal-tmle.md",
    [
        (
            "Below 40 clusters with positive weight mass it reports Student $t$ intervals, and below 10 it takes",
            "Below 40 clusters with positive weight mass it reports Student $t$ intervals, and below 20 it takes",
        )
    ],
)
edit(
    "docs/technical-reference/scope-and-refusals.md",
    [
        (
            "| a confidence interval, a p-value, or a standard error on a `TMLE`, `DRTMLE`, or in-sample `LTMLE` fit with `id=` and fewer than 10 positive-mass clusters in the fit or one reported baseline stratum |",
            "| a confidence interval, a p-value, or a standard error on a `TMLE` or `DRTMLE` fit with `id=` and fewer than 10 positive-mass clusters in the fit or one reported baseline stratum, or an in-sample `LTMLE` fit with fewer than 20 |",
        ),
        (
            "From 10 to 39 such clusters the fit reports intervals on a Student $t$ reference with $J - 2$ degrees of freedom, as Nugent et al. (2024), Section 2.2, recommend. 10 is the smallest count that the registered few-cluster study measures.",
            "From that floor to 39 such clusters the fit reports intervals on a Student $t$ reference with $J - 2$ degrees of freedom, as Nugent et al. (2024), Section 2.2, recommend. Each floor is the smallest count that the registered few-cluster study measures for that fit.",
        ),
        (
            "[F28](../roadmap.md#f28-finite-sample-limits-of-clustered-intervals) owns 4 to 9 clusters |",
            "[F28](../roadmap.md#f28-finite-sample-limits-of-clustered-intervals) owns the counts below each floor |",
        ),
    ],
)
edit(
    "docs/user-guide/data-design.md",
    [
        (
            "  degrees of freedom. Below 10 such clusters it reports no interval. For TMLE and DR-TMLE, both",
            "  degrees of freedom. Below 10 such clusters, or 20 for longitudinal TMLE, it reports no\n  interval. For TMLE and DR-TMLE, both",
        )
    ],
)
edit(
    "docs/user-guide/results-assessment.md",
    [
        (
            "A clustered fit refuses them below 10 clusters",
            "A clustered fit refuses them below 10 clusters, or 20 for longitudinal TMLE,",
        ),
        (
            "the summary prints a `df` column. Below 10 such clusters it reports no interval.",
            "the summary prints a `df` column. Below 10 such clusters, or 20 for longitudinal TMLE, it\nreports no interval.",
        ),
    ],
)
edit(
    "docs/technical-reference/method-evidence/clustered-few-cluster-tmle.md",
    [
        (
            "Below 10 clusters a fit reports no interval, because no registered study measures one there.",
            "Below 10 clusters a fit reports no interval, and an `LTMLE` fit below 20, because no registered\nstudy measures one there.",
        ),
        (
            "| 10 to 30 clusters | 4 to 9 clusters are unmeasured, and a fit there reports no interval. At 4 clusters a pre-run probe found 0.25% to 9% of draws on which a fit cannot run |",
            "| 10 to 30 clusters | 4 to 9 clusters are unmeasured, and a fit there reports no interval. At 4 clusters a pre-run probe found 0.25% to 9% of draws on which a fit cannot run. In-sample `LTMLE` starts at 20 clusters: the first full run lost 1 `LTMLE` fit in 4,000 at 10 clusters in each size law, so those cells left the grid before any verdict was read, and the package floor for `LTMLE` is 20 |",
        ),
    ],
)
print("ok")
