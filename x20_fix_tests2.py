from pathlib import Path

root = Path("C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x20/tests/unit")

# ---------------------------------------------------------------- logistic plugin tests
p = root / "test_ctmle_logistic_plugin.py"
s = p.read_text(encoding="utf-8")
old = "        np.testing.assert_allclose(fresh.to_numpy(), committed.to_numpy(), atol=1e-12, rtol=0)"
assert s.count(old) == 1
s = s.replace(
    old,
    "        # A stated tolerance: the committed inputs come from an lbfgs fit on another\n"
    "        # platform, and a refit can move the last bits.\n"
    "        np.testing.assert_allclose(fresh.to_numpy(), committed.to_numpy(), rtol=1e-8, atol=1e-10)",
)
anchor = "class TestTheRWitness:"
assert s.count(anchor) == 1
s = s.replace(
    anchor,
    '''class TestTheOutcomeScale:
    """The ``(b - a)`` factor, which a binary outcome cannot see."""

    def test_a_continuous_outcome_is_the_unit_scale_formula_times_the_range(self) -> None:
        from sklearn.linear_model import LinearRegression

        from cleverly.datasets import make_linear_ate

        class ConstantMean(LinearRegression):
            def fit(self, X: Any, y: Any, sample_weight: Any = None) -> ConstantMean:
                self.mean_ = float(np.mean(y))
                return self

            def predict(self, X: Any) -> np.ndarray:
                return np.full(np.asarray(X).shape[0], self.mean_)

        frame, _ = make_linear_ate(n=400, seed=3)
        covariates = [c for c in frame.columns if c.startswith("W")]
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            result = (
                CTMLE(
                    outcome_learner=ConstantMean(),
                    treatment_learner=LogisticRegression(C=1e6, max_iter=2000),
                    strategy="discrete",
                    candidates=(tuple(covariates[:2]),),
                    cross_fit=False,
                    estimands=("ate",),
                    simultaneous=False,
                    g_bounds=(0.01, 0.99),
                )
                .fit(frame, outcome="Y", treatment="A", covariates=covariates)
                .single()
            )
        scaler = result.nuisance.scaler
        assert scaler.range > 2.0
        frame_unit = inputs_of(result).assign(Y=scaler.scale(result.data.outcome))
        _, var_ic = calc_varic(frame_unit)
        diagnostic = logistic_plugin(result)["ate"]
        assert diagnostic.correction_applied
        assert diagnostic.plugin_logistic_std_error == pytest.approx(
            scaler.range * np.sqrt(var_ic / result.data.n), rel=1e-10
        )


class TestTheRWitness:''',
)
anchor2 = "    def test_a_multi_arm_fit(self) -> None:"
assert s.count(anchor2) == 1
s = s.replace(
    anchor2,
    '''    def test_a_missing_outcome_fit(self) -> None:
        frame, _ = make_binary_outcome(n=300, seed=1)
        missing = np.random.default_rng(0).random(len(frame)) < 0.2
        frame = frame.assign(Y=frame["Y"].mask(missing), Delta=(~missing).astype(float))
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            result = (
                CTMLE(
                    outcome_learner=LogisticRegression(max_iter=1000),
                    treatment_learner=LogisticRegression(max_iter=1000),
                    strategy="discrete",
                    candidates=(("W1",),),
                    cross_fit=False,
                    estimands=("ate",),
                    simultaneous=False,
                )
                .fit(frame, outcome="Y", treatment="A", covariates=COVARIATES, delta="Delta")
                .single()
            )
        self._refused(result, "has missing outcomes")

    def test_an_intermediate_fit(self, correct: Any) -> None:
        """``CTMLE`` refuses ``intermediate=`` at fit, so the branch is reached by a copy."""
        from dataclasses import replace

        self._refused(
            replace(correct, intermediate_value=1.0),
            "targets a level of an intermediate variable",
        )

    def test_a_multi_arm_fit(self) -> None:''',
)
if "from typing import Any" not in s:
    raise AssertionError
p.write_text(s, encoding="utf-8", newline="\n")

# ---------------------------------------------------------------- contrast tests
p = root / "test_contrast_conveniences.py"
s = p.read_text(encoding="utf-8")
anchor = "    def test_a_mixed_status_selection_is_refused(self) -> None:"
assert s.count(anchor) == 1
s = s.replace(
    anchor,
    '''    def test_a_drtmle_ratio_keeps_its_status(self) -> None:
        from cleverly.datasets import make_binary_outcome
        from cleverly.estimators import DRTMLE

        frame, _ = make_binary_outcome(n=300, seed=4)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            result = (
                DRTMLE(
                    outcome_learner=LogisticRegression(max_iter=1000),
                    treatment_learner=LogisticRegression(max_iter=1000),
                    cross_fit=False,
                    estimands=("ey1", "ey0"),
                    simultaneous=False,
                )
                .fit(frame, outcome="Y", treatment="A", covariates=["W1", "W2"])
                .single()
            )
        ratio = result.ratio("ey1", "ey0")
        assert ratio.inference == result["ey1"].inference
        assert ratio.covariance_rule == result["ey1"].covariance_rule
        np.testing.assert_allclose(
            ratio.influence_curve,
            result["ey1"].influence_curve / result["ey1"].psi
            - result["ey0"].influence_curve / result["ey0"].psi,
            **EXACT,
        )

'''
    + anchor,
)
anchor = "def test_the_ratio_helpers_keep_their_domain_refusals() -> None:"
assert s.count(anchor) == 1
i = s.index(anchor)
s = s[:i] + '''def test_the_ratio_refusals_name_the_inputs() -> None:
    curve = np.array([0.1, -0.1, 0.2, -0.2])
    estimates = {
        "risk[a]": make_estimate("risk[a]", 1.0, curve, n=4, scale="level"),
        "risk[b]": make_estimate("risk[b]", 0.5, curve, n=4, scale="level"),
    }
    with pytest.raises(
        ValueError,
        match=re.escape(
            "the risk ratio needs both inputs strictly positive; got 1 - risk[a]=0 and "
            "1 - risk[b]=0.5"
        ),
    ):
        ratio_contrast(estimates, "risk[a]", "risk[b]", complement=True, n=4, name="r")


'''.replace("1 - risk[a]=0 and", "1 - risk[a]=0 and") + s[i:]
s = s.replace(
    '''    with pytest.raises(ValueError, match="strictly positive"):
        ratio_contrast(estimates, "a", "b", n=4, name="rr")
    with pytest.raises(ValueError, match=r"strictly inside \\(0, 1\\)"):''',
    '''    with pytest.raises(ValueError, match="strictly positive; got a=0"):
        ratio_contrast(estimates, "a", "b", n=4, name="rr")
    with pytest.raises(ValueError, match=r"strictly inside \\(0, 1\\); got c=1"):''',
)
anchor = "    def test_a_missing_horizon_is_named(self) -> None:"
assert s.count(anchor) == 1
s = s.replace(
    anchor,
    '''    def test_a_versus_regimen_missing_a_horizon_is_named(self, survival_fit: Any) -> None:
        """``versus=`` checks its own regimen's horizons, with the same message."""
        from dataclasses import replace

        with pytest.raises(KeyError, match="unknown regimen 'absent'"):
            survival_fit.rmst("always", 3, versus="absent")
        dropped = "risk_regimen[never @ t=1]"
        narrowed = replace(
            survival_fit,
            estimates={k: v for k, v in survival_fit.estimates.items() if k != dropped},
            parameter_index={
                k: v for k, v in survival_fit.parameter_index.items() if k != dropped
            },
        )
        narrowed.rmst("always", 3)
        with pytest.raises(
            ValueError,
            match=re.escape(
                "RMST up to t=3 needs the risk at every horizon 1 to 2, and this fit reports "
                "[2]. Refit with horizons=None or include [1]"
            ),
        ):
            narrowed.rmst("always", 3, versus="never")

'''
    + anchor,
)
p.write_text(s, encoding="utf-8", newline="\n")
print("ok")
