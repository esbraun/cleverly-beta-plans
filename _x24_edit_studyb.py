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
            "#: The property grid: five fits, four cluster counts, two size laws, three arms per fit.",
            "#: The property grid: five fits, three cluster counts, two size laws, and the arms of\n#: :func:`arms`.",
        ),
        (
            """#: Each arm and its role. ``normal_reference`` is reported only.
ARMS = (
    ("t_reference", "positive"),
    ("iid_t_control", "control"),
    ("normal_reference", "diagnostic"),
)
FAMILY = "few_cluster_reference"
""",
            """#: Each arm and its role. ``normal_reference`` is reported only.
ARMS = (
    ("t_reference", "positive"),
    ("iid_t_control", "control"),
    ("normal_reference", "diagnostic"),
)
#: The reported arm of the fold-evaluated fit that keeps t with J - 2 degrees of freedom,
#: beside the min(J - 2, J - V) the fit reports, so the run measures what the fold rule buys.
FOLD_ARM = ("t_j_minus_2_reference", "diagnostic")
FAMILY = "few_cluster_reference"
#: The validation folds of every cross-fitted fit; each grid count holds 2 clusters per fold.
N_FOLDS = 5


def arms(fit: str) -> tuple[tuple[str, str], ...]:
    \"\"\"The arms one fit publishes, each with its role.\"\"\"
    return (*ARMS, FOLD_ARM) if fit == "tmle_cv_evaluation" else ARMS


def expected_reference_df(fit: str, clusters: int) -> int:
    \"\"\"The df a fit must report: J - 2, or min(J - 2, J - V) for the fold-evaluated fit.\"\"\"
    if fit == "tmle_cv_evaluation":
        return min(clusters - 2, clusters - N_FOLDS)
    return clusters - 2
""",
        ),
        (
            """    for clusters in CLUSTER_COUNTS
    for arm, _ in ARMS
)""",
            """    for clusters in CLUSTER_COUNTS
    for arm, _ in arms(fit)
)""",
        ),
    ],
)
edit(
    "tests/studies/clustered_few_cluster_properties.py",
    [
        (
            """over-coverage ceiling, because at ``t_2`` excess width is as likely as under-coverage.""",
            """over-coverage ceiling, because at ``t_8`` excess width is as likely as under-coverage.

The fold-evaluated fit reports t with ``min(J - 2, J - V)`` degrees of freedom: its variance
centres the cluster totals in each of the ``V = 5`` folds, so it has ``J - V``. Its
``t_reference`` cells measure that rule, and a fourth, reported arm,
``t_j_minus_2_reference``, keeps ``J - 2`` on the same fits, so the run shows what the rule buys
at 2, 4 and 6 clusters per fold.""",
        ),
        ("    ARMS,\n", "    ARMS,\n    N_FOLDS,\n    arms,\n    expected_reference_df,\n"),
        (
            """        for clusters in CLUSTER_COUNTS
        for arm, role in ARMS
    )""",
            """        for clusters in CLUSTER_COUNTS
        for arm, role in arms(fit)
    )""",
        ),
        (
            '''def t_critical(clusters: int) -> float:
    """The two-sided t quantile with ``clusters - 2`` degrees of freedom."""
    return float(t.ppf(1.0 - STUDY.margins.alpha / 2.0, clusters - 2))''',
            '''def t_critical(df: int) -> float:
    """The two-sided t quantile with ``df`` degrees of freedom."""
    return float(t.ppf(1.0 - STUDY.margins.alpha / 2.0, df))''',
        ),
        (
            '''    """Five folds, which every grid count of at least 10 clusters supports."""
    del fit, clusters
    return 5''',
            '''    """Five folds, which every grid count of at least 10 clusters supports."""
    del fit, clusters
    return N_FOLDS''',
        ),
        (
            """        if estimate.reference_df != clusters - 2:
            raise AssertionError(""",
            """        if estimate.reference_df != expected_reference_df(fit, clusters):
            raise AssertionError(""",
        ),
        (
            """                critical=t_critical(clusters),
                **common,
            )
        )""",
            """                critical=t_critical(estimate.reference_df),
                **common,
            )
        )""",
        ),
        (
            """                critical=NORMAL_CRITICAL,
                role=DIAGNOSTIC_ROLE,
                **common,
            )
        )
    return rows, failures""",
            """                critical=NORMAL_CRITICAL,
                role=DIAGNOSTIC_ROLE,
                **common,
            )
        )
        if fit == "tmle_cv_evaluation":
            rows.append(
                control_row(
                    cell=cell_name(fit, sizes, clusters, "t_j_minus_2_reference"),
                    n=n,
                    truth=truth,
                    estimate=float(estimate.psi),
                    standard_error=float(standard_error),
                    critical=t_critical(clusters - 2),
                    role=DIAGNOSTIC_ROLE,
                    **common,
                )
            )
    return rows, failures""",
        ),
        (
            """    for (fit, sizes, clusters), count in failed.items():
        for arm, _ in ARMS:""",
            """    for (fit, sizes, clusters), count in failed.items():
        for arm, _ in arms(fit):""",
        ),
    ],
)
edit(
    "tests/studies/evidence/descriptions.py",
    [
        (
            """        "below 40 clusters a t reference with J - 2 degrees of freedom keeps coverage, measured "
        "with parametric nuisance learners and reported rather than gated"
    ),""",
            """        "measures the coverage of the t reference that clustered fits take below 40 clusters, "
        "with parametric nuisance learners, reported rather than gated"
    ),""",
        ),
        (
            """    "t_reference": (
        "the reported interval, t with J - 2 degrees of freedom",""",
            """    "t_reference": (
        "the reported interval, t with J - 2 degrees of freedom, or min(J - 2, J - V) for the "
        "fold-evaluated fit",""",
        ),
        (
            """    "normal_reference": (
        "the cluster-robust standard error with the normal quantile",
        "reported only",
    ),
}""",
            """    "normal_reference": (
        "the cluster-robust standard error with the normal quantile",
        "reported only",
    ),
    "t_j_minus_2_reference": (
        "the fold-evaluated standard error with t at J - 2 degrees of freedom",
        "reported only",
    ),
}""",
        ),
        (
            """        for clusters in (10, 20, 30)
        for arm, (arm_text, required) in _FEW_CLUSTER_ARMS.items()
    }""",
            """        for clusters in _FEW_CLUSTER_COUNTS
        for arm, (arm_text, required) in _FEW_CLUSTER_ARMS.items()
        if arm != "t_j_minus_2_reference" or fit == "tmle_cv_evaluation"
    }""",
        ),
        (
            """_FEW_CLUSTER_FITS = {""",
            """#: Mirrored from ``tests.studies.clustered_few_cluster_tmle.CLUSTER_COUNTS``, which this module
#: cannot import (descriptions stay out of every study's hashed module list).
#: ``tests/unit/test_clustered_unequal_study.py`` pins the two equal.
_FEW_CLUSTER_COUNTS = (10, 20, 30)
_FEW_CLUSTER_FITS = {""",
        ),
    ],
)
edit(
    "tests/unit/test_clustered_unequal_study.py",
    [
        (
            """        frame = few_properties.draw("unequal_informative", 10, 11)
        for fit in few_study.FITS:
            estimate = few_properties.fit_estimate(fit, frame, 10)
            assert estimate.reference_df == 8, fit""",
            """        frame = few_properties.draw("unequal_informative", 10, 11)
        for fit in few_study.FITS:
            estimate = few_properties.fit_estimate(fit, frame, 10)
            expected = 5 if fit == "tmle_cv_evaluation" else 8
            assert estimate.reference_df == expected == few_study.expected_reference_df(fit, 10)

    def test_the_descriptions_mirror_the_grid(self) -> None:
        from tests.studies.evidence import descriptions

        assert descriptions._FEW_CLUSTER_COUNTS == few_study.CLUSTER_COUNTS""",
        ),
    ],
)
print("ok")
