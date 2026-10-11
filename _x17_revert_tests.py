WT = "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x17/"


def edit(path, pairs):
    p = WT + path
    s = open(p, encoding="utf-8").read()
    for old, new in pairs:
        assert s.count(old) == 1, (path, old[:70])
        s = s.replace(old, new)
    open(p, "w", encoding="utf-8", newline="\n").write(s)


edit(
    "tests/unit/test_outcome_adaptive_per_arm.py",
    [
        (
            """It is not the efficient influence function.
""",
            """It is not the efficient influence function.  Condition (v) of that theorem fails for an
estimated outcome regression, so the registered study found the reported standard error too
small, and every ``oat`` fit withholds its interval
(:data:`~cleverly.estimators.ctmle.OAT_PER_ARM_INFERENTIAL` is ``False``).  The checks below
read the retained diagnostic, ``plugin_std_error`` and ``plugin_interval``: it is the curve the
paper states, computed as the paper computes it, and the study's calibration cells measure it.
""",
        ),
        (
            """        assert estimate.std_error == pytest.approx(np.sqrt(np.var(curve, ddof=1) / n), abs=1e-8)
    reference = _reference(result)""",
            """        assert estimate.plugin_std_error == pytest.approx(
            np.sqrt(np.var(curve, ddof=1) / n), abs=1e-8
        )
    reference = _reference(result)""",
        ),
        (
            """        assert estimate.std_error == pytest.approx(se, abs=1e-8)
        assert estimate.ci == pytest.approx((psi - Z * se, psi + Z * se), abs=1e-8)""",
            """        assert estimate.plugin_std_error == pytest.approx(se, abs=1e-8)
        assert estimate.plugin_interval == pytest.approx((psi - Z * se, psi + Z * se), abs=1e-8)""",
        ),
        (
            """    assert result["ate"].std_error == pytest.approx(np.sqrt(np.var(d1 - d0, ddof=1) / n), rel=1e-12)""",
            """    assert result["ate"].plugin_std_error == pytest.approx(
        np.sqrt(np.var(d1 - d0, ddof=1) / n), rel=1e-12
    )""",
        ),
        (
            """    assert weighted.inference_status == "influence_curve"
""",
            """    assert weighted.inference_status == "generated_design_plugin"
""",
        ),
        (
            """        assert ratio.std_error == pytest.approx(np.sqrt(np.var(curve, ddof=1) / n), rel=1e-10)

    banded = glm_fit(three_arm_frame(), estimands=("ey", "ate"), simultaneous=True)""",
            """        assert ratio.plugin_std_error == pytest.approx(
            np.sqrt(np.var(curve, ddof=1) / n), rel=1e-10
        )


def test_the_band_reads_the_stacked_curves_when_the_flag_is_set(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    \"\"\"The withheld fit builds no band; with the revert undone it builds it from the stack.\"\"\"
    withheld = glm_fit(three_arm_frame(), estimands=("ey", "ate"), simultaneous=True)
    assert withheld.inference_status == "generated_design_plugin"
    assert withheld.simultaneous is None
    monkeypatch.setattr(ctmle_module, "OAT_PER_ARM_INFERENTIAL", True)
    banded = glm_fit(three_arm_frame(), estimands=("ey", "ate"), simultaneous=True)
    n = banded.data.n""",
        ),
        (
            """def test_the_bootstrap_stays_a_diagnostic_on_an_admitted_fit() -> None:
    \"\"\"Theorem 1 does not cover the bootstrap of this superefficient estimator.\"\"\"
    result = glm_fit(binary_frame(300, 21), estimands=("ate",), n_bootstrap=20)
    assert result.inference_status == "influence_curve\"""",
            """def test_the_bootstrap_stays_a_diagnostic_when_the_flag_is_set(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    \"\"\"Theorem 1 does not cover the bootstrap of this superefficient estimator.\"\"\"
    monkeypatch.setattr(ctmle_module, "OAT_PER_ARM_INFERENTIAL", True)
    result = glm_fit(binary_frame(300, 21), estimands=("ate",), n_bootstrap=20)
    assert result.inference_status == "influence_curve\"""",
        ),
        (
            """    result = glm_fit(frame.assign(wt=0.5 + (frame["W1"] > 0).astype(float)), weights="wt")
    assert result.inference_status == "influence_curve\"""",
            """    result = glm_fit(frame.assign(wt=0.5 + (frame["W1"] > 0).astype(float)), weights="wt")
    assert result.inference_status == "generated_design_plugin\"""",
        ),
        (
            """def test_the_revert_flag_is_declared_true() -> None:
    \"\"\"The flag ships ``True``; the registered study's declaration names its revert cells.\"\"\"
    assert ctmle_module.OAT_PER_ARM_INFERENTIAL is True""",
            """def test_the_revert_flag_is_applied() -> None:
    \"\"\"The registered study's revert cells were red, so the declared revert is applied.\"\"\"
    assert ctmle_module.OAT_PER_ARM_INFERENTIAL is False""",
        ),
    ],
)
print("ok")
