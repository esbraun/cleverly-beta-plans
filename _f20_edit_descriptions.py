p = "tests/studies/evidence/descriptions.py"
s = open(p, encoding="utf-8", newline="").read()


def replace_once(old: str, new: str) -> None:
    global s
    assert s.count(old) == 1, old
    s = s.replace(old, new)


# Cell prefixes: the two attributable labels and the three band labels.
replace_once(
    '''    "ey_obs": "observed outcome mean under the natural course",
    "third_arm": "third-arm static plan",''',
    '''    "ey_obs": "observed outcome mean under the natural course",
    "par": "population attributable risk",
    "paf": "population attributable fraction",
    "attributable_binary": (
        "L1: ey_obs, ey0, par and paf with MAR outcomes, in sample with the law's nuisances"
    ),
    "attributable_three_arm": (
        "L3: ey_obs, the three arm means, par[low] and paf[low] with MAR outcomes, in sample"
    ),
    "attributable_binary_cvtmle": (
        "L1: ey_obs, ey0, par and paf with MAR outcomes, stacked CV-TMLE with depth-five trees"
    ),
    "third_arm": "third-arm static plan",''',
)

replace_once(
    '''    "cleverly-mar-natural-course-tmle": "`cleverly` missing-outcome natural-course TMLE",''',
    '''    "cleverly-mar-natural-course-tmle": "`cleverly` missing-outcome natural-course TMLE",
    "cleverly-mar-attributable-tmle": "`cleverly` missing-outcome attributable-effect TMLE",''',
)
replace_once(
    '''    "tmle-r-population-mean": "R `tmle` population-mean path",''',
    '''    "tmle-r-population-mean": "R `tmle` population-mean path",
    "tmle-r-composed-attributable": (
        "R `tmle` population-mean fits for the natural course and each arm, composed by the "
        "delta method from R's own influence curves"
    ),''',
)

replace_once(
    '''    "continuous_mar_natural_course": (
        "bounded continuous-outcome observational natural-course law with MAR outcomes"
    ),''',
    '''    "continuous_mar_natural_course": (
        "bounded continuous-outcome observational natural-course law with MAR outcomes"
    ),
    "binary_mar_attributable": "L1: two-arm binary-outcome law with MAR outcomes, in sample",
    "continuous_mar_attributable": (
        "L1 tables with a bounded continuous Beta outcome and MAR outcomes, in sample"
    ),
    "three_arm_mar_attributable": (
        "L3: three-arm binary-outcome law with MAR outcomes, in sample, reference arm low"
    ),
    "binary_mar_attributable_cvtmle": (
        "L1: two-arm binary-outcome law with MAR outcomes, stacked CV-TMLE with depth-five trees"
    ),
    "three_arm_mar_attributable_cvtmle": (
        "L3: three-arm binary-outcome law with MAR outcomes, stacked CV-TMLE with depth-five "
        "trees, reference arm low"
    ),
    "binary_mar_attributable_weighted": (
        "L1 with fixed analysis weights 0.6, 1.0 and 1.8 by level of W, in sample"
    ),
    "binary_mar_attributable_clustered": (
        "L1 rows in 100 clusters of 20 that share W, in sample with id="
    ),''',
)

# Parameterised attributable estimands: par[low] and paf[low].
replace_once(
    '''    if name == "ey":
        return f"counterfactual mean under treatment arm {argument!r}"''',
    '''    if name == "ey":
        return f"counterfactual mean under treatment arm {argument!r}"
    if name in {"par", "paf"}:
        return f"{ESTIMANDS[name]}, natural course versus reference arm {argument!r}"''',
)

replace_once(
    '''    ("mar_robustness", "outcome_and_response_wrong"): (''',
    '''    ("mar_robustness", "product_only"): (
        "the outcome regression and observation mechanism are wrong, and the product of the "
        "treatment and observation mechanisms is correct at the reference arm",
        "bias interval must fall entirely outside the margin",
    ),
    ("mar_robustness", "outcome_and_response_wrong"): (''',
)

replace_once(
    '''ARM_CELLS.update(
    {
        ("corrected_mar_inference", arm, "both_wrong"): (''',
    '''ARM_CELLS.update(
    {
        ("interval_calibration", arm, "inflated_se_control"): (
            "the cross-covariance of the two parent curves is dropped: the standard error "
            "adds the natural-course and reference-arm variances as if independent",
            "the SE-ratio interval must fall above the calibration band",
        )
        for arm in ("par", "paf")
    }
)
ARM_CELLS[("interval_calibration", "par", "correctly_specified")] = (
    "the outcome regression, treatment mechanism and observation mechanism are correct",
    "SE ratio and coverage intervals both inside their calibration bands",
)
ARM_CELLS[("interval_calibration", "paf", "correctly_specified")] = ARM_CELLS[
    ("interval_calibration", "par", "correctly_specified")
]
ARM_CELLS[("missingness_necessity", "par", "declared")] = (
    "the observation indicator is declared and every nuisance is correct",
    "bias interval inside the equivalence margin",
)
ARM_CELLS[("targeting_necessity", "par", "targeted")] = (
    "both fluctuations are solved; the outcome regression is wrong and both mechanisms are "
    "correct",
    "bias interval inside the equivalence margin",
)
ARM_CELLS[("targeting_necessity", "par", "untargeted")] = (
    "the identical wrong outcome regression is read without either fluctuation",
    "bias interval must fall entirely outside the margin",
)
ARM_CELLS.update(
    {
        ("corrected_mar_inference", arm, "both_wrong"): (''',
)
open(p, "w", encoding="utf-8", newline="").write(s)
