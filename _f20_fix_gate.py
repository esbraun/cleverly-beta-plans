p = "tests/unit/test_simultaneous_cell_design.py"
s = open(p, encoding="utf-8", newline="").read()
old = '''    "mar-attributable-tmle/attributable_three_arm": (
        _from_covariance(mar_attributable.stack_covariance(mar_attributable.L3)),
        mar_attributable_properties.BAND_REPLICATES,
        (0.8148, 2.515),
    ),
}'''
new = '''    "mar-attributable-tmle/attributable_three_arm": (
        _from_covariance(mar_attributable.stack_covariance(mar_attributable.L3)),
        mar_attributable_properties.BAND_REPLICATES,
        (0.8148, 2.515),
    ),
    # Fixed weights by W: the tilted functional's curves, second moments under the sampling law.
    "mar-attributable-tmle/attributable_weighted": (
        _from_covariance(mar_attributable.weighted_covariance()),
        mar_attributable_properties.BAND_REPLICATES,
        (0.8829, 2.328),
    ),
    # 100 clusters of 20 rows that share W: the covariance of the cluster sums.
    "mar-attributable-tmle/attributable_clustered": (
        _from_covariance(mar_attributable.clustered_covariance()),
        mar_attributable_properties.BAND_REPLICATES,
        (0.8855, 2.319),
    ),
}

#: Default-band shapes a study creates without a cell of their own, each with the measured
#: cell that covers it and the reason.  The gate below requires every target to be measured.
MAPPED: dict[str, tuple[str, str]] = {
    "mar-attributable-tmle/stacked_three_arm": (
        "mar-attributable-tmle/attributable_three_arm",
        "the stacked three-arm fit has the in-sample three-arm limit, so it reads the L3 "
        "design; its stacked construction and centered rule are measured by "
        "mar-attributable-tmle/attributable_binary_cvtmle",
    ),
}


@pytest.mark.parametrize("shape", sorted(MAPPED))
def test_each_mapped_shape_names_a_measured_cell(shape: str) -> None:
    target, reason = MAPPED[shape]
    assert target in EXACT, shape
    assert reason
    assert "mar-attributable-tmle/attributable_binary_cvtmle" in EXACT


def test_the_stacked_three_arm_shape_has_the_in_sample_limit() -> None:
    """The mapping's premise: the stacked estimator's limit is the in-sample one."""
    np.testing.assert_allclose(
        EXACT[MAPPED["mar-attributable-tmle/stacked_three_arm"][0]][0],
        _from_covariance(mar_attributable.stack_covariance(mar_attributable.L3)),
        rtol=0,
        atol=1e-15,
    )'''
assert s.count(old) == 1
s = s.replace(old, new)
old_comment = '''    # The missing-outcome attributable stack: ey_obs, the arm means, PAR and PAF, from the
    # exact efficient influence covariance of each law (PAF on its identity scale).  The L1
    # matrix has rank two.  The stacked cell has the in-sample cell's limit, so it reads the
    # same correlation; the stacked three-arm shape maps to the stacked binary cell, which
    # has the same construction and covariance rule.'''
new_comment = '''    # The missing-outcome attributable stack: ey_obs, the arm means, PAR and PAF, from the
    # exact efficient influence covariance of each law (PAF on its identity scale).  The L1
    # matrix has rank two.  The stacked cell has the in-sample cell's limit, so it reads the
    # same correlation.  MAPPED below records the stacked three-arm shape.'''
assert s.count(old_comment) == 1
s = s.replace(old_comment, new_comment)
open(p, "w", encoding="utf-8", newline="").write(s)
