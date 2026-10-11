from pathlib import Path

p = Path("tests/unit/test_clustered_cross_fitted_ltmle.py")
s = p.read_text(encoding="utf-8")


def rep(o, n):
    global s
    assert s.count(o) == 1, o[:70]
    s = s.replace(o, n)


rep('''        if result.data.is_competing:
            total = result.incidence_total()
            assert "std_err" in total.columns
''', '''        if result.data.is_competing:
            assert_incidence_total_clustered(result)
''')

rep('''def positive_mass_clusters(result: Any) -> int:''', '''def assert_incidence_total_clustered(result: Any) -> None:
    """Each ``incidence_total()`` standard error is the cluster-sum SE of the summed curve."""
    total = result.incidence_total()
    assert len(total) > 0
    for row in total.itertuples(index=False):
        names = [
            f"cif_regimen[{row.regimen}, {cause} @ t={row.time}]" for cause in result.config.causes
        ]
        summed = np.sum(np.column_stack([result[name].influence_curve for name in names]), axis=1)
        expected = float(np.sqrt(cluster_variance(summed, result.data.cluster)))
        assert row.std_err == pytest.approx(expected, rel=1e-12), (row.regimen, row.time)


def positive_mass_clusters(result: Any) -> int:''')

rep('''class TestTheWorkingModelStaysRefused:''', '''class TestTheIncidenceTotalIsClustered:
    def test_the_total_reads_the_cluster_sums(self) -> None:
        assert_incidence_total_clustered(_competing(FEW_CLUSTER_THRESHOLD))

    def test_a_total_without_the_clusters_fails(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """Mutation: ``incidence_total`` drops ``cluster=`` from its covariance."""
        original = longitudinal_estimator.influence_covariance

        def unclustered(curves: Any, cluster: Any = None, **kwargs: Any) -> Any:
            del cluster
            return original(curves, **kwargs)

        monkeypatch.setattr(longitudinal_estimator, "influence_covariance", unclustered)
        with pytest.raises(AssertionError):
            assert_incidence_total_clustered(_competing(FEW_CLUSTER_THRESHOLD))


class TestTheWorkingModelStaysRefused:''')

rep('''        replay = longitudinal_estimator._refit_bound(
            unequal, unequal.replay_recipe, (0.3, subject_study.G_BOUNDS[1])
        )
        assert_cluster_summed(replay.estimates, unequal.data.cluster)''', '''        seen: list[Any] = []
        original = longitudinal_estimator._run_recursion

        def spy(*args: Any, **kwargs: Any) -> Any:
            seen.append(kwargs["folds"])
            return original(*args, **kwargs)

        with pytest.MonkeyPatch.context() as patch:
            patch.setattr(longitudinal_estimator, "_run_recursion", spy)
            replay = longitudinal_estimator._refit_bound(
                unequal, unequal.replay_recipe, (0.3, subject_study.G_BOUNDS[1])
            )
        # The replay holds the fit's grouped folds rather than drawing a new split.
        assert seen
        for folds in seen:
            assert np.array_equal(folds.assignment, unequal.folds.assignment)
            assert folds.origin.scheme == "grouped"
        assert_cluster_summed(replay.estimates, unequal.data.cluster)''')

rep('''    @pytest.mark.parametrize("mutation", ["J - 1", "label count"])''', '''    def test_a_zero_mass_cluster_does_not_count_toward_the_cross_fitted_floor(self) -> None:
        """20 labels, one with zero weight mass: 19 count, so the fit withholds its interval."""
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            result = _weighted(MINIMUM_CROSS_FITTED_LONGITUDINAL_CLUSTERS)
        assert result.data.n_clusters == MINIMUM_CROSS_FITTED_LONGITUDINAL_CLUSTERS
        assert positive_mass_clusters(result) == MINIMUM_CROSS_FITTED_LONGITUDINAL_CLUSTERS - 1
        assert result.inference_status == "few_cluster_plugin"

    def test_a_status_that_counts_labels_fails_the_zero_mass_witness(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """Mutation: the cross-fitted status counts every label, not positive mass."""
        original = cluster_module.cluster_inference_status
        monkeypatch.setattr(
            longitudinal_estimator,
            "cluster_inference_status",
            lambda cluster, **kwargs: original(cluster, **{**kwargs, "weights": None}),
        )
        with pytest.raises(AssertionError):
            self.test_a_zero_mass_cluster_does_not_count_toward_the_cross_fitted_floor()

    @pytest.mark.parametrize("mutation", ["J - 1", "label count"])''')
p.write_text(s, encoding="utf-8", newline="\n")
print("ok")
