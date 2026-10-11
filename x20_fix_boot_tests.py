from pathlib import Path

p = Path("C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x20/tests/unit/test_ltmle_bootstrap.py")
s = p.read_text(encoding="utf-8")
a = s.index("class TestReporting:")
b = s.index("    def test_a_replay_ignores_the_bootstrap(")
new = '''class TestReporting:
    def test_an_unlicensed_kind_is_a_diagnostic(self, bootstrapped: Any) -> None:
        """No kind is licensed before its registered cells are green."""
        assert estimator_module.LICENSED_BOOTSTRAP_DESIGNS == frozenset()
        text = bootstrapped.summary()
        assert "full-refit bootstrap (iid resampling, 4 usable replicates, 0 failed)" in text
        assert "bootstrap sd" in text and "percentile range" in text
        assert "percentile CI" not in text
        row = next(iter(bootstrapped.estimates.values())).to_dict()
        assert {"bootstrap_sd", "bootstrap_range_lower", "bootstrap_range_upper"} <= set(row)
        assert "bootstrap_ci_lower" not in row
        # The analytic columns keep their names: the status still supplies inference.
        assert "std_err" in row

    def test_a_licensed_kind_publishes_the_interval(
        self, survival_frame: pd.DataFrame, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setattr(
            estimator_module, "LICENSED_BOOTSTRAP_DESIGNS", frozenset({"survival/in_sample"})
        )
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            result = _estimator(n_bootstrap=3).fit(survival_frame, **COLUMNS)
        assert "percentile CI" in result.summary()
        columns = set(result.to_frame().columns)
        assert {"bootstrap_std_err", "bootstrap_ci_lower", "bootstrap_ci_upper"} <= columns
        # Rule 3 per kind: licensing one kind does not license another.
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            crossfit = _estimator(n_bootstrap=3, n_folds=2).fit(survival_frame, **COLUMNS)
        assert "percentile range" in crossfit.summary()

    def test_the_design_kinds(self, survival_frame: pd.DataFrame) -> None:
        from cleverly.learners.crossfit import Folds
        from cleverly.longitudinal.estimator import bootstrap_design_kind
        from cleverly.longitudinal.regimen import resolve_regimens

        data = LongitudinalData.from_frame(survival_frame, **COLUMNS)
        static = resolve_regimens({"always": 1, "never": 0}, data.n_times)
        single = Folds.single(data.n)
        assert bootstrap_design_kind(data, single, static, None) == "survival/in_sample"
        assert bootstrap_design_kind(data, single, static, object()) is None
        frame, _ = make_longitudinal(n=200, seed=1, cluster_size=10)
        clustered = LongitudinalData.from_frame(frame, id="id", **_end_columns())
        assert bootstrap_design_kind(clustered, single, static, None) == "end_of_study/cluster"
        weighted = LongitudinalData.from_frame(
            frame.assign(w=np.linspace(0.5, 1.5, len(frame))), weights="w", **_end_columns()
        )
        assert bootstrap_design_kind(weighted, single, static, None) is None

    def test_an_unmeasured_composition_stays_a_diagnostic(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """A competing-risk fit has no kind, so licensing every kind leaves it a diagnostic."""
        from tests import discrete_law_competing as law

        every = frozenset(
            f"{outcome}/{fit}"
            for outcome in ("end_of_study", "survival")
            for fit in ("in_sample", "cross_fit", "cluster")
        )
        monkeypatch.setattr(estimator_module, "LICENSED_BOOTSTRAP_DESIGNS", every)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            result = LTMLE(
                {"always": 1, "never": 0},
                n_folds=1,
                random_state=0,
                outcome_learner=LinearRegression(),
                treatment_learner=LogisticRegression(max_iter=1000),
                censoring_learner=LogisticRegression(max_iter=1000),
                n_bootstrap=2,
                simultaneous=False,
            ).fit(
                law.frame(),
                outcome=law.outcome_columns(),
                treatment=["A1", "A2"],
                baseline=["W"],
                time_varying=[[], ["L2"]],
                censoring=["C1", "C2"],
            )
        assert "percentile range" in result.summary()

    def test_the_point_rule_reads_its_constant(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """Rule 4 on the estimator path: the constant decides the published names."""
        import cleverly.estimators.tmle as tmle_module
        from cleverly.datasets import make_binary_outcome
        from cleverly.estimators import TMLE

        frame, _ = make_binary_outcome(n=200, seed=1)

        def fit() -> Any:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                return (
                    TMLE(
                        outcome_learner=LogisticRegression(max_iter=1000),
                        treatment_learner=LogisticRegression(max_iter=1000),
                        cross_fit=False,
                        estimands=("ate",),
                        n_bootstrap=3,
                        random_state=0,
                    )
                    .fit(frame, outcome="Y", treatment="A", covariates=["W1", "W2"])
                    .single()
                )

        assert "percentile CI" in fit().summary()
        monkeypatch.setattr(tmle_module, "POINT_BOOTSTRAP_INFERENTIAL", False)
        demoted = fit()
        assert "percentile range" in demoted.summary()
        assert "bootstrap_sd" in demoted["ate"].to_dict()


class TestDerivedBootstrap:
    """``rmst``, ``ratio`` and ``contrast`` carry the bootstrap the replicates imply."""

    def test_rmst_reads_the_replicate_risks(self, bootstrapped: Any) -> None:
        derived = bootstrapped.rmst("always", 3)
        draws = bootstrapped.bootstrap.draws
        expected = 3.0 - draws["risk_regimen[always @ t=1]"] - draws["risk_regimen[always @ t=2]"]
        np.testing.assert_allclose(derived.bootstrap.draws, expected, atol=1e-12, rtol=0)
        low, high = np.quantile(expected, [0.025, 0.975])
        assert derived.bootstrap.ci == pytest.approx((low, high), abs=1e-12)
        assert derived.bootstrap.std_error == pytest.approx(np.std(expected, ddof=1), abs=1e-12)

    def test_ratio_and_contrast_read_the_replicates(self, bootstrapped: Any) -> None:
        a, b = "risk_regimen[always @ t=2]", "risk_regimen[never @ t=2]"
        draws = bootstrapped.bootstrap.draws
        ratio = bootstrapped.ratio(a, b, view="survival")
        np.testing.assert_allclose(
            ratio.bootstrap.draws, (1 - draws[a]) / (1 - draws[b]), atol=1e-12, rtol=0
        )
        difference = bootstrapped.contrast(lambda p: p[0] - p[1], [a, b])
        np.testing.assert_allclose(
            difference.bootstrap.draws, draws[a] - draws[b], atol=1e-12, rtol=0
        )

    def test_the_licence_is_inherited(self, bootstrapped: Any) -> None:
        derived = bootstrapped.rmst("always", 3)
        assert derived.bootstrap.inferential is False
        assert "bootstrap_sd" in derived.to_dict()

    def test_a_fit_without_a_bootstrap_attaches_none(self, plain: Any) -> None:
        assert plain.rmst("always", 3).bootstrap is None


'''
s = s[:a] + new + s[b:]
old = '''        for row in rows.itertuples():
            assert fitted[row.estimand].psi == row.estimate
            assert boot[row.estimand].psi == row.estimate
            assert boot[row.estimand].variance == fitted[row.estimand].variance'''
new2 = '''        for row in rows.itertuples():
            # Against the committed artifact at a stated tolerance, because a refit on another
            # platform can move the last bits.  Within one process the check is exact.
            assert fitted[row.estimand].psi == pytest.approx(row.estimate, rel=1e-10, abs=0)
            assert boot[row.estimand].psi == fitted[row.estimand].psi
            assert boot[row.estimand].variance == fitted[row.estimand].variance'''
assert s.count(old) == 1
s = s.replace(old, new2)
p.write_text(s, encoding="utf-8", newline="\n")
print("ok")
