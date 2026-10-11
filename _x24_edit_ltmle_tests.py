from pathlib import Path

p = Path("tests/unit/test_longitudinal_cluster_status.py")
s = p.read_text(encoding="utf-8")


def sub(old: str, new: str, count: int = 1) -> None:
    global s
    assert s.count(old) == count, (s.count(old), old[:90])
    s = s.replace(old, new)


sub(
    '''"""An in-sample clustered ``LTMLE`` fit withholds its interval below 40 clusters.

The point-treatment few-cluster status applies to the longitudinal path too. A fit
with fewer than :data:`~cleverly._inference_status.FEW_CLUSTER_THRESHOLD` clusters with
positive weight mass stamps ``"few_cluster_plugin"`` on every mean, contrast and MSM
coefficient, and X24 holds the route that reopens it. ``LTMLE`` refuses ``id=`` above one
fold until X25 ships, so the in-sample fit is the whole surface.

Each kind of fit draws 400 rows from its law and passes the labels
``np.arange(400) * k // 400`` as ``id=``. Only the labels differ between the witness at 39
clusters and the control at 40, so the point estimates are the same numbers, and only the
status moves. Each mutation in :class:`TestTheMutationsFailTheWitness` must fail the check
its surface passes.
"""''',
    '''"""An in-sample clustered ``LTMLE`` fit withholds its interval below 4 clusters.

The point-treatment few-cluster status applies to the longitudinal path too. A fit
with fewer than :data:`~cleverly._inference_status.MINIMUM_INTERVAL_CLUSTERS` clusters with
positive weight mass stamps ``"few_cluster_plugin"`` on every mean, contrast and MSM
coefficient, and F28 records that floor. From 4 to 39 such clusters every estimate keeps
its interval on a Student t reference with ``J - 2`` degrees of freedom. ``LTMLE`` refuses
``id=`` above one fold until X25 ships, so the in-sample fit is the whole surface.

Each kind of fit draws 400 rows from its law and passes the labels
``np.arange(400) * k // 400`` as ``id=``. Only the labels differ between the witness at 3
clusters and the control at 4, so the point estimates are the same numbers, and only the
status moves. Each mutation in :class:`TestTheMutationsFailTheWitness` must fail the check
its surface passes.
"""''',
)
sub(
    """from cleverly._inference_status import (
    FEW_CLUSTER_THRESHOLD,
    NO_SIMULTANEOUS_BANDS,
    NON_INFERENTIAL,
)""",
    """from cleverly._inference_status import (
    FEW_CLUSTER_THRESHOLD,
    MINIMUM_INTERVAL_CLUSTERS,
    NO_SIMULTANEOUS_BANDS,
    NO_T_REFERENCE_BANDS,
    NON_INFERENTIAL,
)""",
)
sub("    return FITS[kind](FEW_CLUSTER_THRESHOLD - 1)\n", "    return FITS[kind](MINIMUM_INTERVAL_CLUSTERS - 1)\n")
sub("    return FITS[kind](FEW_CLUSTER_THRESHOLD)\n", "    return FITS[kind](MINIMUM_INTERVAL_CLUSTERS)\n")
sub(
    '''    """The row's first witness: 39 clusters withhold every interval, on every kind of fit."""''',
    '''    """The first witness: 3 clusters withhold every interval, on every kind of fit."""''',
)
s = s.replace(
    "fit_end_of_study(FEW_CLUSTER_THRESHOLD - 1", "fit_end_of_study(MINIMUM_INTERVAL_CLUSTERS - 1"
)
s = s.replace(
    "FITS[kind](FEW_CLUSTER_THRESHOLD - 1)", "FITS[kind](MINIMUM_INTERVAL_CLUSTERS - 1)"
)
sub(
    """        result = fit_end_of_study(FEW_CLUSTER_THRESHOLD, **ONE_ZERO_MASS_CLUSTER)
        # The witness that the labels alone would keep the interval.
        assert result.data.n_clusters == FEW_CLUSTER_THRESHOLD
        assert_withholds(result, FEW)
        assert f"positive weight mass in {FEW_CLUSTER_THRESHOLD - 1}" in result.summary()""",
    """        result = fit_end_of_study(MINIMUM_INTERVAL_CLUSTERS, **ONE_ZERO_MASS_CLUSTER)
        # The witness that the labels alone would keep the interval.
        assert result.data.n_clusters == MINIMUM_INTERVAL_CLUSTERS
        assert_withholds(result, FEW)
        assert f"positive weight mass in {MINIMUM_INTERVAL_CLUSTERS - 1}" in result.summary()""",
)
sub(
    """    def test_the_study_workflow_withholds(self) -> None:
        frame, _ = make_longitudinal(n=390, seed=0, cluster_size=10)""",
    """    def test_the_study_workflow_reads_a_t_reference(self) -> None:
        \"\"\"39 clusters through ``CausalStudy``: a t interval with 37 df, and no default band.\"\"\"
        frame, _ = make_longitudinal(n=390, seed=0, cluster_size=10)""",
)
sub(
    """        assert result.data.n_clusters == FEW_CLUSTER_THRESHOLD - 1
        assert result.inference_status == FEW
        assert result.simultaneous is None
""",
    """        assert result.data.n_clusters == FEW_CLUSTER_THRESHOLD - 1
        assert_keeps_inference(result)
        assert {estimate.reference_df for estimate in result.estimates.values()} == {37}
        assert result.simultaneous is None
        assert NO_T_REFERENCE_BANDS in result.summary()
""",
)
sub(
    '''class TestFortyClustersKeepTheLongitudinalInterval:
    """The row's second witness: the same rows in 40 clusters keep every interval."""''',
    '''class TestFourClustersKeepTheLongitudinalInterval:
    """The second witness: the same rows in 4 clusters keep every interval, with t(2)."""''',
)
sub(
    """        assert NON_INFERENTIAL[FEW].reason not in control_result.summary()

    def test_the_default_bands_are_built(self) -> None:
        result = fit_end_of_study(FEW_CLUSTER_THRESHOLD, simultaneous=True)
        assert result.simultaneous is not None
        assert NO_SIMULTANEOUS_BANDS not in result.summary()""",
    """        assert NON_INFERENTIAL[FEW].reason not in control_result.summary()
        assert {e.reference_df for e in control_result.estimates.values()} == {2}

    def test_the_default_bands_are_built_at_forty_clusters(self) -> None:
        result = fit_end_of_study(FEW_CLUSTER_THRESHOLD, simultaneous=True)
        assert result.simultaneous is not None
        assert {e.reference_df for e in result.estimates.values()} == {None}
        assert NO_SIMULTANEOUS_BANDS not in result.summary()
        assert NO_T_REFERENCE_BANDS not in result.summary()

    def test_a_t_reference_skips_the_default_band(self) -> None:
        result = fit_end_of_study(FEW_CLUSTER_THRESHOLD - 1, simultaneous=True)
        assert_keeps_inference(result)
        assert result.simultaneous is None
        assert NO_T_REFERENCE_BANDS in result.summary()
        assert {e.reference_df for e in result.estimates.values()} == {37}""",
)
sub(
    """        result = fit_end_of_study(
            FEW_CLUSTER_THRESHOLD, weights=lambda cluster: np.ones(cluster.size)
        )""",
    """        result = fit_end_of_study(
            MINIMUM_INTERVAL_CLUSTERS, weights=lambda cluster: np.ones(cluster.size)
        )""",
)
sub(
    '''        """The longitudinal path reads RM20's threshold in the rule's own module."""
        monkeypatch.setattr(cluster_module, "FEW_CLUSTER_THRESHOLD", 0)''',
    '''        """The longitudinal path reads the floor in the rule's own module."""
        monkeypatch.setattr(cluster_module, "MINIMUM_INTERVAL_CLUSTERS", 0)''',
)
sub(
    """            assert_keeps_inference(fit_end_of_study(FEW_CLUSTER_THRESHOLD))""",
    """            assert_keeps_inference(fit_end_of_study(MINIMUM_INTERVAL_CLUSTERS))""",
)
sub(
    """            lambda data, folds: cluster_inference_status(data.cluster, cross_fit=folds.n_folds > 1),
        )
        with pytest.raises(AssertionError):
            assert_withholds(fit_end_of_study(FEW_CLUSTER_THRESHOLD, **ONE_ZERO_MASS_CLUSTER), FEW)""",
    """            lambda data, folds: cluster_inference_status(data.cluster),
        )
        with pytest.raises(AssertionError):
            assert_withholds(
                fit_end_of_study(MINIMUM_INTERVAL_CLUSTERS, **ONE_ZERO_MASS_CLUSTER), FEW
            )""",
)
p.write_text(s, encoding="utf-8", newline="\n")
print("ok")
