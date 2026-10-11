from pathlib import Path


def edit(path: str, pairs: list[tuple[str, str]], count: int = 1) -> None:
    p = Path(path)
    s = p.read_text(encoding="utf-8")
    for old, new in pairs:
        assert s.count(old) == count, (path, s.count(old), old[:90])
        s = s.replace(old, new)
    p.write_text(s, encoding="utf-8", newline="\n")


edit(
    "tests/unit/test_inference_status_registry.py",
    [
        (
            """    def test_the_floor_gives_two_degrees_of_freedom(self) -> None:
        assert _inference_status.MINIMUM_INTERVAL_CLUSTERS - 2 == 2""",
            """    def test_the_floor_is_the_smallest_measured_count(self) -> None:
        # clustered-few-cluster-tmle measures 10, 20 and 30 clusters.
        from tests.studies.clustered_few_cluster_tmle import CLUSTER_COUNTS

        assert _inference_status.MINIMUM_INTERVAL_CLUSTERS == min(CLUSTER_COUNTS) == 10""",
        ),
        (
            """        assert f"Below {threshold} such clusters" in reason""",
            """        assert f"From {floor} to {threshold - 1} such clusters" in reason
        assert "no registered study measures an interval below that count" in reason""",
        ),
        (
            """            ("4", "MINIMUM_INTERVAL_CLUSTERS: Final[int] = 4"),""",
            """            ("10", "MINIMUM_INTERVAL_CLUSTERS: Final[int] = 10"),""",
        ),
    ],
)
edit(
    "tests/unit/test_fold_policy_rules.py",
    [('assert "fewer than 4 clusters" in str(raised.value)', 'assert "fewer than 10 clusters" in str(raised.value)')],
)
edit(
    "tests/unit/test_simulation_summary.py",
    [
        (
            '''    """A clustered law whose cluster count is drawn from 2 to 5, around the floor of 4."""
    j = int(np.random.default_rng(seed).integers(2, 6))''',
            '''    """A clustered law whose cluster count is drawn from 8 to 12, around the floor of 10."""
    j = int(np.random.default_rng(seed).integers(8, 13))''',
        ),
        (
            '''    """Eight in-sample clustered fits, on both sides of the floor of 4 clusters."""''',
            '''    """Eight in-sample clustered fits, on both sides of the floor of 10 clusters."""''',
        ),
    ],
)
edit(
    "tests/unit/test_cluster_status.py",
    [
        ('"""Clustered fits withhold their interval below 4 clusters, and only there.', '"""Clustered fits withhold their interval below 10 clusters, and only there.'),
        (
            """    contributing clusters, in sample or cross-fitted, overall or in a stratum. From 4 to 39
    such clusters every estimate keeps its interval on a Student t reference with ``J - 2``
    degrees of freedom, which ``tests/unit/test_few_cluster_reference.py`` checks.""",
            """    contributing clusters, in sample or cross-fitted, overall or in a stratum. 10 is the
    smallest count a registered study measures. From 10 to 39 such clusters every estimate
    keeps its interval on a Student t reference with ``J - 2`` degrees of freedom, which
    ``tests/unit/test_few_cluster_reference.py`` checks.""",
        ),
        (
            '''    """3 clusters of 40 rows, one below the floor."""
    frame = make_clustered(n=120, cluster_size=40, seed=7)[0]''',
            '''    """9 clusters of 40 rows, one below the floor."""
    frame = make_clustered(n=360, cluster_size=40, seed=7)[0]''',
        ),
        (
            '''    """4 clusters of 40 rows, at the floor."""
    frame = make_clustered(n=160, cluster_size=40, seed=7)[0]''',
            '''    """10 clusters of 40 rows, at the floor."""
    frame = make_clustered(n=400, cluster_size=40, seed=7)[0]''',
        ),
        (
            """        with contextlib.nullcontext() if settings is IN_SAMPLE else _capped():
            result = fit(floor_frame, **settings)
        assert_keeps_inference(result)
        assert {e.reference_df for e in result.estimates.values()} == {2}""",
            """        result = fit(floor_frame, **settings)
        assert_keeps_inference(result)
        assert {e.reference_df for e in result.estimates.values()} == {8}""",
        ),
        (
            '''def _capped() -> Any:
    """Five folds over four clusters warn that the fold count is capped at four."""
    return pytest.warns(UserWarning, match="fold")


''',
            "",
        ),
        (
            """        with contextlib.nullcontext() if settings is IN_SAMPLE else _capped():
            result = fit(few_frame, estimator=estimator, **settings)""",
            """        result = fit(few_frame, estimator=estimator, **settings)""",
        ),
        (
            '''        """The control: 50 clusters split 4 and 46, the small stratum at the floor."""''',
            '''        """The control: 50 clusters split 10 and 40, the small stratum at the floor."""''',
        ),
        ("""        assert result["ate[S='small']"].reference_df == 2""", """        assert result["ate[S='small']"].reference_df == 8"""),
        ("        assert {e.reference_df for e in restored.estimates.values()} == {2}\n" if False else "            assert estimate.reference_df == result[name].reference_df == 2", "            assert estimate.reference_df == result[name].reference_df == 8"),
        ("import contextlib\n", ""),
    ],
)
edit(
    "tests/unit/test_longitudinal_cluster_status.py",
    [
        ('"""An in-sample clustered ``LTMLE`` fit withholds its interval below 4 clusters.', '"""An in-sample clustered ``LTMLE`` fit withholds its interval below 10 clusters.'),
        (
            """coefficient, and F28 records that floor. From 4 to 39 such clusters every estimate keeps""",
            """coefficient, and F28 owns those fits. From 10 to 39 such clusters every estimate keeps""",
        ),
        ("``np.arange(400) * k // 400`` as ``id=``. Only the labels differ between the witness at 3\nclusters and the control at 4,", "``np.arange(400) * k // 400`` as ``id=``. Only the labels differ between the witness at 9\nclusters and the control at 10,"),
        ('''    """The first witness: 3 clusters withhold every interval, on every kind of fit."""''', '''    """The first witness: 9 clusters withhold every interval, on every kind of fit."""'''),
        ('''    """The second witness: the same rows in 4 clusters keep every interval, with t(2)."""''', '''    """The second witness: the same rows in 10 clusters keep every interval, with t(8)."""'''),
        ("        assert {e.reference_df for e in control_result.estimates.values()} == {2}", "        assert {e.reference_df for e in control_result.estimates.values()} == {8}"),
        ("        # The forced status reaches the t reference, which refuses 3 clusters.", "        # The forced status reaches the t reference, which refuses 9 clusters."),
    ],
)
edit(
    "tests/unit/test_few_cluster_reference.py",
    [
        ("reference stays, bit for bit. Below 4 the fit takes", "reference stays, bit for bit. Below 10, the smallest count a registered study measures, the fit takes"),
        (
            """    def test_four_clusters_give_two(self) -> None:
        result = fit_k(4)
        assert result.inference_status == "influence_curve"
        assert set(reference_dfs(result).values()) == {2}

    def test_three_clusters_take_the_status(self) -> None:
        result = fit_k(3)""",
            """    def test_ten_clusters_give_eight(self) -> None:
        result = fit_k(10)
        assert result.inference_status == "influence_curve"
        assert set(reference_dfs(result).values()) == {8}

    def test_nine_clusters_take_the_status(self) -> None:
        result = fit_k(9)""",
        ),
        (
            """        result = fit_strata(stratified(44, small=8))
        assert reference_dfs(result) == {"ate": None, "ate[S='small']": 6, "ate[S='big']": 34}""",
            """        result = fit_strata(stratified(44, small=12))
        assert reference_dfs(result) == {"ate": None, "ate[S='small']": 10, "ate[S='big']": 30}""",
        ),
    ],
)
edit(
    "tests/unit/test_few_cluster_reference.py",
    [("def test_a_three_cluster_stratum_gives_the_status_and_normal_diagnostics", "def test_a_three_cluster_stratum_gives_the_status_and_normal_diagnostics")],
)
print("ok")
