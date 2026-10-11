from pathlib import Path


def edit(path: str, pairs: list[tuple[str, str]]) -> None:
    p = Path(path)
    s = p.read_text(encoding="utf-8")
    for old, new in pairs:
        assert s.count(old) == 1, (path, old[:100])
        s = s.replace(old, new)
    p.write_text(s, encoding="utf-8", newline="\n")


edit(
    "docs/technical-reference/validation-methods.md",
    [
        (
            "statuses. A cluster count that straddles 40 gives that mix.",
            "statuses. A cluster count that straddles 4 gives that mix.",
        ),
    ],
)
edit(
    "docs/technical-reference/point-treatment-tmle.md",
    [
        (
            """`cluster=` changes the independent unit for covariance and fold construction, and it does not
change the estimand.
""",
            r"""`cluster=` changes the independent unit for covariance and fold construction, and it does not
change the estimand. The estimand is the row-weighted mean $\mu_I$ of Wang, Park, Small and Li
(2024), Section 2, at equal or unequal cluster sizes. Pass `weights` equal to one over the
cluster size to estimate the cluster-average mean $\mu_C$. Below 40 clusters with positive weight
mass the interval uses a Student $t$ reference, and below 4 the fit withholds it
([clusters](inference.md#clusters)).
""",
        ),
    ],
)
edit(
    "docs/user-guide/data-design.md",
    [
        (
            """  A TMLE, DR-TMLE, or longitudinal TMLE fit reports no interval when it has fewer than 40
  clusters with positive weight mass. For TMLE and DR-TMLE, this also applies to one reported
  stratum. A cross-fitted fit reports none when its clusters differ in rows or, on a weighted
  fit, weight mass, overall or within a reported stratum
  ([clusters](../technical-reference/inference.md#clusters)).""",
            """  Clusters may differ in size. A TMLE, DR-TMLE, or longitudinal TMLE fit with fewer than 40
  clusters with positive weight mass reports a Student t interval with the cluster count minus 2
  degrees of freedom. Below 4 such clusters it reports no interval. For TMLE and DR-TMLE, both
  rules also apply to one reported stratum
  ([clusters](../technical-reference/inference.md#clusters)).""",
        ),
    ],
)
edit(
    "docs/user-guide/results-assessment.md",
    [
        (
            """(`weights_estimated=True`) refuses them too. A clustered fit refuses them below 40 clusters
with positive weight mass. A cross-fitted clustered fit also refuses them at unequal cluster sizes
or weight masses. The property""",
            """(`weights_estimated=True`) refuses them too. A clustered fit refuses them below 4 clusters
with positive weight mass. The property""",
        ),
        (
            """Use cluster roles in the study design for cluster-robust variance. A TMLE, DR-TMLE, or
longitudinal TMLE fit reports no interval when it has fewer than 40 clusters with positive weight
mass. For TMLE and DR-TMLE, this also applies to one reported stratum. A cross-fitted fit at
unequal row counts or weight masses, overall or within a reported stratum, reports none either.
[Clusters](../technical-reference/inference.md#clusters) gives both reasons.""",
            """Use cluster roles in the study design for cluster-robust variance. Below 40 clusters with
positive weight mass, a TMLE, DR-TMLE, or longitudinal TMLE fit reports Student t intervals, and
the summary prints a `df` column. Below 4 such clusters it reports no interval. For TMLE and
DR-TMLE, both rules also apply to one reported stratum.
[Clusters](../technical-reference/inference.md#clusters) gives the rules.""",
        ),
    ],
)
edit(
    "docs/workflow.md",
    [
        (
            """version or commit. A clustered fit can withhold its interval. This page's fit is weighted and
cross-fitted by household. It reports no interval when the households differ in rows or in weight
mass, or when there are fewer than 40 households. `result.inference_status` names the status.
Then report the point estimate and the reason of the status in place of the interval. An
in-sample fit keeps the interval when it has 40 or more clusters, in the fit and in each reported
stratum ([clusters](technical-reference/inference.md#clusters)).""",
            """version or commit. This page's fit is weighted and cross-fitted by household, and the
households differ in size. Below 40 households the interval uses a Student t reference. Below 4
households the fit reports no interval, and `result.inference_status` names the status. Then
report the point estimate and the reason of the status in place of the interval
([clusters](technical-reference/inference.md#clusters)).""",
        ),
    ],
)
print("ok")
