from pathlib import Path


def edit(path: str, pairs: list[tuple[str, str]]) -> None:
    p = Path(path)
    s = p.read_text(encoding="utf-8")
    for old, new in pairs:
        assert s.count(old) >= 1, (path, old[:90])
        s = s.replace(old, new)
    p.write_text(s, encoding="utf-8", newline="\n")


p = Path("tests/unit/test_longitudinal_cluster_status.py")
s = p.read_text(encoding="utf-8")
s = s.replace("MINIMUM_INTERVAL_CLUSTERS", "MINIMUM_LONGITUDINAL_INTERVAL_CLUSTERS")
s = s.replace(
    'monkeypatch.setattr(cluster_module, "MINIMUM_LONGITUDINAL_INTERVAL_CLUSTERS", 0)',
    'monkeypatch.setattr(longitudinal_estimator, "MINIMUM_LONGITUDINAL_INTERVAL_CLUSTERS", 0)',
)
for old, new in (
    ('"""An in-sample clustered ``LTMLE`` fit withholds its interval below 10 clusters.', '"""An in-sample clustered ``LTMLE`` fit withholds its interval below 20 clusters.'),
    ("coefficient, and F28 owns those fits. From 10 to 39 such clusters every estimate keeps", "coefficient, and F28 owns those fits. From 20 to 39 such clusters every estimate keeps"),
    ("the witness at 9\nclusters and the control at 10,", "the witness at 19\nclusters and the control at 20,"),
    ('"""The first witness: 9 clusters withhold every interval, on every kind of fit."""', '"""The first witness: 19 clusters withhold every interval, on every kind of fit."""'),
    ('"""The second witness: the same rows in 10 clusters keep every interval, with t(8)."""', '"""The second witness: the same rows in 20 clusters keep every interval, with t(18)."""'),
    ("        assert {e.reference_df for e in control_result.estimates.values()} == {8}", "        assert {e.reference_df for e in control_result.estimates.values()} == {18}"),
    ("        # The forced status reaches the t reference, which refuses 9 clusters.", "        # The forced status reaches the t reference, which refuses fewer than 10 clusters."),
    ("class TestTenClustersKeepTheLongitudinalInterval:", "class TestTwentyClustersKeepTheLongitudinalInterval:"),
    ('        """The longitudinal path reads the floor in the rule\'s own module."""', '        """The longitudinal path reads its own floor in its own module."""'),
):
    assert s.count(old) == 1, old[:80]
    s = s.replace(old, new)
p.write_text(s, encoding="utf-8", newline="\n")

edit(
    "tests/unit/_inference_status_support.py",
    [
        (
            '''    status = cluster_inference_status(cluster, **settings)
    at_threshold = np.unique(cluster).size == MINIMUM_INTERVAL_CLUSTERS''',
            '''    status = cluster_inference_status(cluster, **settings)
    floor = settings.get("minimum") or MINIMUM_INTERVAL_CLUSTERS
    at_threshold = np.unique(cluster).size == floor''',
        )
    ],
)
edit(
    "tests/unit/test_inference_status_registry.py",
    [
        (
            '''        assert f"From {floor} to {threshold - 1} such clusters" in reason
        assert "no registered study measures an interval below that count" in reason''',
            '''        longitudinal = _inference_status.MINIMUM_LONGITUDINAL_INTERVAL_CLUSTERS
        assert f"fewer than {longitudinal} on a longitudinal fit" in reason
        assert f"From that floor to {threshold - 1} such clusters" in reason
        assert "no registered study measures an interval below those counts" in reason''',
        ),
        (
            '''        assert _inference_status.MINIMUM_INTERVAL_CLUSTERS == min(CLUSTER_COUNTS) == 10''',
            '''        assert _inference_status.MINIMUM_INTERVAL_CLUSTERS == min(CLUSTER_COUNTS) == 10

    def test_the_longitudinal_floor_is_the_smallest_measured_ltmle_count(self) -> None:
        from tests.studies.clustered_few_cluster_tmle import fits_at

        measured = [count for count in (10, 20, 30) if "ltmle_in_sample" in fits_at(count)]
        assert _inference_status.MINIMUM_LONGITUDINAL_INTERVAL_CLUSTERS == min(measured) == 20''',
        ),
    ],
)
edit(
    "tests/unit/test_few_cluster_reference.py",
    [
        (
            """        result = SWEEP[kind](12)
        assert result.inference_status == "influence_curve"
        assert result.estimates
        assert set(reference_dfs(result).values()) == {10}, reference_dfs(result)""",
            """        # An LTMLE fit needs 20 clusters for an interval, so its kinds read 22 clusters.
        clusters = 22 if kind.startswith("LTMLE") else 12
        result = SWEEP[kind](clusters)
        assert result.inference_status == "influence_curve"
        assert result.estimates
        assert set(reference_dfs(result).values()) == {clusters - 2}, reference_dfs(result)""",
        ),
        (
            """    def test_a_longitudinal_replay_keeps_the_reference(self) -> None:
        result = _ltmle_end_of_study(12)""",
            """    def test_a_longitudinal_replay_keeps_the_reference(self) -> None:
        result = _ltmle_end_of_study(22)""",
        ),
        (
            """class TestTheLongitudinalDerivedEstimates:
    def test_rmst_contrast_and_ratio_take_ten(self) -> None:""",
            """class TestTheLongitudinalDerivedEstimates:
    def test_rmst_contrast_and_ratio_take_twenty(self) -> None:""",
        ),
        ("        frame = frame.assign(cluster=labels(LONGITUDINAL_N, 12))\n        result = LTMLE(", "        frame = frame.assign(cluster=labels(LONGITUDINAL_N, 22))\n        result = LTMLE("),
        (
            """        assert set(reference_dfs(result).values()) == {10}
        assert result.rmst("always", 2).reference_df == 10
        assert result.rmst("always", 2, versus="never").reference_df == 10
        names = [name for name in result.estimates if name.startswith("risk_regimen[")][:2]
        assert result.contrast(lambda p: p[0] - p[1], names).reference_df == 10
        risks = sorted(n for n in result.estimates if n.startswith("risk_regimen[") and "t=2" in n)
        assert result.ratio(risks[0], risks[1]).reference_df == 10""",
            """        assert set(reference_dfs(result).values()) == {20}
        assert result.rmst("always", 2).reference_df == 20
        assert result.rmst("always", 2, versus="never").reference_df == 20
        names = [name for name in result.estimates if name.startswith("risk_regimen[")][:2]
        assert result.contrast(lambda p: p[0] - p[1], names).reference_df == 20
        risks = sorted(n for n in result.estimates if n.startswith("risk_regimen[") and "t=2" in n)
        assert result.ratio(risks[0], risks[1]).reference_df == 20

    @pytest.mark.parametrize(("clusters", "status"), [(19, "few_cluster_plugin"), (20, "influence_curve")])
    def test_the_longitudinal_floor_is_twenty(self, clusters: int, status: str) -> None:
        result = _ltmle_end_of_study(clusters)
        assert result.inference_status == status
        expected = {None} if status == "few_cluster_plugin" else {clusters - 2}
        assert set(reference_dfs(result).values()) == expected""",
        ),
    ],
)
print("ok")
