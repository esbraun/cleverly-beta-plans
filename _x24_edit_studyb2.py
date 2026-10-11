from pathlib import Path


def edit(path: str, pairs: list[tuple[str, str]]) -> None:
    p = Path(path)
    s = p.read_text(encoding="utf-8")
    for old, new in pairs:
        assert s.count(old) == 1, (path, s.count(old), old[:90])
        s = s.replace(old, new)
    p.write_text(s, encoding="utf-8", newline="\n")


edit(
    "tests/studies/clustered_few_cluster_tmle.py",
    [
        (
            """PUBLISHED_CELLS = tuple(
    cell_name(fit, sizes, clusters, arm)
    for fit in FITS
    for sizes in SIZE_LAWS
    for clusters in CLUSTER_COUNTS
    for arm, _ in arms(fit)
)""",
            """#: The smallest cluster count of the in-sample LTMLE cells. The first full run (2026-10-03)
#: lost one LTMLE fit at 10 clusters in each size law, 2 of 8,000, on a draw where the outcome
#: did not vary among one plan's followers; the framework refuses a cell that lost a
#: replication. By the orchestrator's pre-verdict decision the J = 10 LTMLE cells left the grid,
#: and the package's longitudinal interval floor rose to 20.
LTMLE_MINIMUM_CLUSTERS = 20


def fits_at(clusters: int) -> tuple[str, ...]:
    \"\"\"The fits of the grid at ``clusters``: every fit, less LTMLE below 20 clusters.\"\"\"
    return tuple(
        fit
        for fit in FITS
        if fit != "ltmle_in_sample" or clusters >= LTMLE_MINIMUM_CLUSTERS
    )


PUBLISHED_CELLS = tuple(
    cell_name(fit, sizes, clusters, arm)
    for clusters in CLUSTER_COUNTS
    for fit in fits_at(clusters)
    for sizes in SIZE_LAWS
    for arm, _ in arms(fit)
)""",
        ),
    ],
)
edit(
    "tests/studies/clustered_few_cluster_properties.py",
    [
        (
            """        for fit in FITS
        for sizes in SIZE_LAWS
        for clusters in CLUSTER_COUNTS
        for arm, role in arms(fit)
    )""",
            """        for clusters in CLUSTER_COUNTS
        for fit in fits_at(clusters)
        for sizes in SIZE_LAWS
        for arm, role in arms(fit)
    )""",
        ),
        ("    for fit in FITS:\n", "    for fit in fits_at(clusters):\n"),
        ("    expected_reference_df,\n", "    expected_reference_df,\n    fits_at,\n"),
    ],
)
edit(
    "tests/unit/test_clustered_unequal_study.py",
    [
        (
            """        for fit in few_study.FITS:
            estimate = few_properties.fit_estimate(fit, frame, 10)""",
            """        assert "ltmle_in_sample" not in few_study.fits_at(10)
        for fit in few_study.fits_at(10):
            estimate = few_properties.fit_estimate(fit, frame, 10)""",
        )
    ],
)
edit(
    "tests/studies/evidence/descriptions.py",
    [
        (
            """        if arm != "t_j_minus_2_reference" or fit == "tmle_cv_evaluation"
    }""",
            """        if arm != "t_j_minus_2_reference" or fit == "tmle_cv_evaluation"
        if fit != "ltmle_in_sample" or clusters >= 20
    }""",
        )
    ],
)
print("ok")
