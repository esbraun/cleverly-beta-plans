from pathlib import Path


def edit(path: str, pairs: list[tuple[str, str]]) -> None:
    p = Path(path)
    s = p.read_text(encoding="utf-8")
    for old, new in pairs:
        assert s.count(old) == 1, (path, s.count(old), old[:90])
        s = s.replace(old, new)
    p.write_text(s, encoding="utf-8", newline="\n")


# finding 1 ------------------------------------------------------------------------------
p = Path("tests/unit/test_fold_evaluated_cluster_variance.py")
s = p.read_text(encoding="utf-8")
start = s.index("class TestTheRowBranchIsUnchanged:")
end = s.index("def clustered_frame(")
s = (
    s[:start]
    + '''class TestTheRowBranchIsUnchanged:
    """``cluster=None`` keeps the pre-fix arithmetic, bit for bit.

    The reference is an inline copy of the pre-fix row branch, evaluated on the same machine,
    so the check does not depend on how a platform's SIMD reduction rounds the last bits.
    """

    @staticmethod
    def pre_fix(curve: Any, indices: Any) -> float:
        """The row branch of ``cross_validated_variance`` as it stood before the fix."""
        return float(
            sum(float(np.sum(curve[index] ** 2)) / index.size**2 for index in indices)
            / len(indices) ** 2
        )

    @pytest.mark.parametrize(
        ("seed", "n", "n_folds"), [(101, 30, 3), (102, 47, 4), (103, 100, 10)]
    )
    def test_the_row_variance_is_bit_identical(self, seed: int, n: int, n_folds: int) -> None:
        curve = np.random.default_rng(seed).normal(size=n) + 0.2
        indices = [np.arange(n)[k::n_folds] for k in range(n_folds)]
        assert cross_validated_variance(curve, indices) == self.pre_fix(curve, indices)


'''
    + s[end:]
)
p.write_text(s, encoding="utf-8", newline="\n")

# finding 2 ------------------------------------------------------------------------------
edit(
    "tests/unit/test_fold_evaluated_cluster_variance.py",
    [
        (
            """    def test_two_clusters_per_fold_fit(self) -> None:""",
            """    @pytest.mark.parametrize(("n_clusters", "n_folds"), [(12, 10), (5, 5)])
    def test_fold_targeting_is_refused_before_any_learner(
        self, n_clusters: int, n_folds: int
    ) -> None:
        \"\"\"Fold targeting builds each fold's clustered variance, so it needs 2 clusters too.\"\"\"
        frame = clustered_frame(n_clusters)
        learners = never_fit_learners()
        with pytest.raises(CapabilityError) as caught:
            fold_evaluated(
                cv_evaluation=False, targeting_scheme="fold", n_folds=n_folds, **learners
            ).fit(frame, outcome="Y", treatment="A", id="cluster")
        assert NeverFit.calls == 0
        message = str(caught.value)
        assert message.startswith('targeting_scheme="fold" needs at least 2 clusters')
        assert f"Request at most {n_clusters // 2} folds" in message
        assert 'targeting_scheme="pooled"' in message

    def test_two_clusters_per_fold_fit(self) -> None:""",
        ),
        (
            """* drop the fit's fold check: :class:`TestOneClusterFoldsAreRefused` reads a bare ``ValueError``.""",
            """* drop the fit's fold check: :class:`TestOneClusterFoldsAreRefused` reads a bare ``ValueError``,
  under ``cv_evaluation=True`` and under ``targeting_scheme="fold"``.""",
        ),
    ],
)

# findings 3, 4, 9 -----------------------------------------------------------------------
edit(
    "tests/unit/test_few_cluster_reference.py",
    [
        (
            """    "cv_evaluation": _cv_evaluation,
""",
            "",
        ),
        (
            """class TestBandsRefuseTheTReference:""",
            """class TestTheFoldEvaluatedReference:
    \"\"\"A fold-evaluated estimate over V folds takes min(J - 2, J - V).

    The fold-evaluated variance centres the cluster totals inside each fold, so it estimates
    one mean per fold and has J - V degrees of freedom, the pooled within-group count. The
    stacked report beside it keeps J - 2.
    \"\"\"

    @pytest.mark.parametrize(
        ("clusters", "folds", "expected"), [(10, 5, 5), (12, 3, 9), (20, 4, 16), (30, 10, 20)]
    )
    def test_the_fold_evaluated_report_reads_j_minus_v(
        self, clusters: int, folds: int, expected: int
    ) -> None:
        result = _binary(
            clusters, cross_fit=True, n_folds=folds, cv_evaluation=True, estimands=("ey1", "ate")
        )
        assert set(reference_dfs(result).values()) == {expected}
        report = result.cv_targeting
        assert {e.reference_df for e in report.fold_evaluated.values()} == {expected}
        assert {e.reference_df for e in report.pooled.values()} == {clusters - 2}

    def test_two_folds_keep_j_minus_2(self) -> None:
        result = _binary(12, cross_fit=True, n_folds=2, cv_evaluation=True, estimands=("ate",))
        assert result["ate"].reference_df == 10

    def test_fold_targeting_keeps_j_minus_2_on_its_headline(self) -> None:
        result = _binary(
            12, cross_fit=True, n_folds=3, targeting_scheme="fold", estimands=("ey1", "ate")
        )
        assert set(reference_dfs(result).values()) == {10}
        assert {e.reference_df for e in result.cv_targeting.fold_evaluated.values()} == {9}

    def test_forty_clusters_keep_the_normal_reference(self) -> None:
        result = _binary(40, cross_fit=True, n_folds=5, cv_evaluation=True, estimands=("ate",))
        assert result["ate"].reference_df is None

    def test_dropping_the_fold_rule_fails(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setattr(
            influence_module.ClusterReference,
            "with_fold_evaluated",
            lambda self, names, folds: self,
        )
        with pytest.raises(AssertionError):
            self.test_the_fold_evaluated_report_reads_j_minus_v(10, 5, 5)


class TestTheSummaryNamesEachCount:
    def test_a_small_stratum_inside_a_large_fit(self) -> None:
        \"\"\"44 clusters, 12 in one stratum: the note names both counts.\"\"\"
        result = fit_strata(stratified(44, small=12))
        text = result.summary()
        assert T_REFERENCE_NOTE.format(clusters=44, fewest=12) in text
        assert NO_T_REFERENCE_BANDS in text
        assert "the fit reads 44 clusters with positive weight mass, fewer than" not in text


class TestTheLongitudinalDerivedEstimates:
    def test_rmst_contrast_and_ratio_take_ten(self) -> None:
        from cleverly.datasets import make_longitudinal_survival

        frame, _ = make_longitudinal_survival(n=LONGITUDINAL_N, seed=2)
        frame = frame.assign(cluster=labels(LONGITUDINAL_N, 12))
        result = LTMLE(
            {"always": 1, "never": 0}, reference="never", **longitudinal_learners()
        ).fit(frame, outcome=["Y1", "Y2"], **LONGITUDINAL_NODES, id="cluster")
        assert set(reference_dfs(result).values()) == {10}
        assert result.rmst("always", 2).reference_df == 10
        assert result.rmst("always", 2, versus="never").reference_df == 10
        names = [name for name in result.estimates if name.startswith("risk_regimen[")][:2]
        assert result.contrast(lambda p: p[0] - p[1], names).reference_df == 10
        risks = sorted(n for n in result.estimates if n.startswith("risk_regimen[") and "t=2" in n)
        assert result.ratio(risks[0], risks[1]).reference_df == 10


class TestBandsRefuseTheTReference:""",
        ),
    ],
)
edit(
    "tests/unit/test_cluster_status.py",
    [("    def test_four_clusters_keep_the_interval(", "    def test_ten_clusters_keep_the_interval(")],
)
edit(
    "tests/unit/test_longitudinal_cluster_status.py",
    [("class TestFourClustersKeepTheLongitudinalInterval:", "class TestTenClustersKeepTheLongitudinalInterval:")],
)
print("ok")
