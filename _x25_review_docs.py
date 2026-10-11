from pathlib import Path


def edit(path, pairs):
    p = Path(path)
    s = p.read_text(encoding="utf-8")
    for o, n in pairs:
        assert s.count(o) == 1, (path, o[:80])
        s = s.replace(o, n)
    p.write_text(s, encoding="utf-8", newline="\n")


edit("docs/roadmap.md", [
    ("An interval at 4 to 9 clusters, which no registered study measures | `few_cluster_plugin` below 10 positive-mass clusters, the smallest count the registered study measures.",
     "An interval at 4 to 9 clusters, and at 4 to 19 for a cross-fitted `LTMLE` fit, which no registered study measures | `few_cluster_plugin` below 10 positive-mass clusters, the smallest count the registered study measures, and below 20 for a cross-fitted `LTMLE` fit, whose floor is 20."),
    ("| Cross-fitted longitudinal MSM targeting | published support; fixed-dimension stack | none |",
     "| Cross-fitted longitudinal MSM targeting | [published support; fixed-dimension stack](technical-reference/natural-extension-verdicts.md) | none |"),
])
edit("docs/technical-reference/scope-and-refusals.md", [
    ("| a confidence interval, a p-value, or a standard error on a `TMLE`, `DRTMLE`, or `LTMLE` fit with `id=` and fewer than 10 positive-mass clusters in the fit or one reported baseline stratum |",
     "| a confidence interval, a p-value, or a standard error on a `TMLE`, `DRTMLE`, or `LTMLE` fit with `id=` and fewer than 10 positive-mass clusters in the fit or one reported baseline stratum, or a cross-fitted `LTMLE` fit with fewer than 20 |"),
    ("[F28](../roadmap.md#f28-finite-sample-limits-of-clustered-intervals) owns 4 to 9 clusters |",
     "[F28](../roadmap.md#f28-finite-sample-limits-of-clustered-intervals) owns 4 to 9 clusters, and 4 to 19 for a cross-fitted `LTMLE` fit, whose floor is 20 |"),
])
edit("src/cleverly/_inference_status.py", [
    ('''                "A clustered fit reports no confidence interval, no p-value and no standard "
                f"error when it reads fewer than {MINIMUM_INTERVAL_CLUSTERS} clusters with "
                "positive weight mass, in the fit or in one reported baseline stratum. From "''',
     '''                "A clustered fit reports no confidence interval, no p-value and no standard "
                "error when it reads fewer clusters with positive weight mass, in the fit or in "
                "one reported baseline stratum, than the smallest count its registered study "
                f"measures: {MINIMUM_INTERVAL_CLUSTERS} for TMLE, DR-TMLE and in-sample LTMLE, "
                f"and {MINIMUM_CROSS_FITTED_LONGITUDINAL_CLUSTERS} for cross-fitted LTMLE. From "'''),
    ('''                "package uses a Student t reference with J - 2 degrees of freedom, as Nugent "
                "et al. (2024), Section 2.2, last paragraph, recommend. The registered "
                f"few-cluster study starts at {MINIMUM_INTERVAL_CLUSTERS} clusters, and no "
                "registered study measures an interval below that count. A cross-fitted "
                "clustered LTMLE fit needs "
                f"{MINIMUM_CROSS_FITTED_LONGITUDINAL_CLUSTERS} such clusters, the smallest "
                "count its registered study measures; no cross-fitted study measures 4 to "
                f"{MINIMUM_CROSS_FITTED_LONGITUDINAL_CLUSTERS - 1} clusters. The point estimate "''',
     '''                "package uses a Student t reference with J - 2 degrees of freedom, as Nugent "
                "et al. (2024), Section 2.2, last paragraph, recommend. No registered study "
                "measures an interval below the floor of its fit. The point estimate "'''),
    ('''                "reference. F28 in docs/roadmap.md owns fits with fewer clusters and the open "
                "small-sample work."''',
     '''                "reference. F28 in docs/roadmap.md owns fits below their floor and the open "
                "small-sample work."'''),
    ('''                f"p-value is available for a fit with fewer than {MINIMUM_INTERVAL_CLUSTERS} "
                "clusters, or a cross-fitted LTMLE fit with fewer than "
                f"{MINIMUM_CROSS_FITTED_LONGITUDINAL_CLUSTERS}, and F28 in the roadmap is the "
                "condition that reopens it"''',
     '''                "p-value is available for a fit with fewer clusters than its registered study "
                "measures, and F28 in the roadmap is the condition that reopens it"'''),
])
print("ok")
