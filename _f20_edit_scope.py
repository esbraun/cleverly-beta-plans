p = "docs/technical-reference/scope-and-refusals.md"
s = open(p, encoding="utf-8", newline="").read()


def swap(old: str, new: str) -> None:
    global s
    assert s.count(old) == 1, old[:90]
    s = s.replace(old, new)


swap(
    "| missing-outcome `NaturalCourseMean` outside its two scalar TMLE contracts | [missing-outcome natural-course contracts](#missing-outcome-natural-course-contracts) lists every refusal. [Observed-data extensions](point-treatment-tmle.md#missing-outcomes-and-controlled-direct-effects) defines both estimators |",
    "| missing-outcome `NaturalCourseMean`, PAR or PAF outside their two TMLE contracts | [missing-outcome natural-course contracts](#missing-outcome-natural-course-contracts) lists every refusal. [Observed-data extensions](point-treatment-tmle.md#missing-outcomes-and-controlled-direct-effects) defines both estimators, and [PAR and PAF with missing outcomes](point-treatment-tmle.md#par-and-paf-with-missing-outcomes) defines the stack |",
)
swap(
    "| the MNAR tilt, `missingness_tilt()` and `tipping_gamma()`, on a shift, incremental, regime, MSM, or ratio-only fit with missing outcomes |",
    "| the MNAR tilt, `missingness_tilt()` and `tipping_gamma()`, on a shift, incremental, regime, MSM, ratio-only, or PAR-and-PAF-only fit with missing outcomes |",
)
swap(
    "| omitted-variable sensitivity on a fit with a response mechanism | [validation and sensitivity methods](validation-methods.md#omitted-variable-bounds-robustness-value-benchmark-and-contours). The bound is well posed, and the implementation is missing. The implemented representer omits the response indicator, and $\\sigma^2$ averages the respondents only. Use the missingness tilt for response |",
    "| omitted-variable sensitivity on a fit with a response mechanism | [validation and sensitivity methods](validation-methods.md#omitted-variable-bounds-robustness-value-benchmark-and-contours). The bound is well posed, and the implementation is missing. The implemented representer omits the response indicator, and $\\sigma^2$ averages the respondents only. Use the missingness tilt for response on the arm means. The tilt does not cover `ey_obs`, PAR or PAF. An explicit tilt request that names one of them, and a bare `tipping_gamma()` on a fit that reports one, raise a sentence that names them. The default tilt sweep skips them |",
)
swap(
    """natural-course mean with ordinary fitting or one generated split of stacked CV-TMLE.
[Missing-outcome natural-course contracts](#missing-outcome-natural-course-contracts) gives the
boundaries of each path.""",
    """natural-course mean, and PAR and PAF, with ordinary fitting or one generated split of stacked
CV-TMLE. [Missing-outcome natural-course contracts](#missing-outcome-natural-course-contracts) gives
the boundaries of each path.""",
)
swap(
    """`NaturalCourseMean()` with `missingness=` and at least one missing outcome has two TMLE contracts.
`CrossFitting(enabled=...)` selects the contract. The table gives each requirement and the
compositions that each contract refuses.""",
    """`NaturalCourseMean()`, `PopulationAttributableRisk()` and `PopulationAttributableFraction()` with
`missingness=` and at least one missing outcome have two TMLE contracts. A request that reads the
natural course beside arm targets meets the same contracts.
`CrossFitting(enabled=...)` selects the contract. The table gives each requirement and the
compositions that each contract refuses.""",
)
swap(
    "| target | `ey_obs` alone. A joint request is refused | `ey_obs` alone. A joint request is refused |\n| estimator | `TMLE`. `CTMLE` and `DRTMLE` are refused | `TMLE`. `CTMLE` and `DRTMLE` are refused |\n| treatment | two arms. A multi-valued treatment is refused | two arms. A multi-valued treatment is refused |",
    "| target | `ey_obs`, `par`, `paf`, or `ey_obs` beside arm means, contrasts, ATT and ATC. `estimands=\"all\"` keeps its arm-only list | the same, without ATT and ATC, which the arm-indexed contract refuses |\n| estimator | `TMLE`. `CTMLE` and `DRTMLE` are refused. `DRTMLE(guard=())` is the ordinary TMLE, and the message names `TMLE` | the same |\n| treatment | two or more arms | two or more arms. With three or more, the scalar `ey_obs` also needs two respondents in each arm |",
)
swap(
    "| inference | influence-curve Wald interval. `n_bootstrap > 0` is refused | influence-curve Wald interval. `n_bootstrap > 0` is refused |\n| rows | observation weights, clusters, baseline strata, and `intermediate=` are refused | observation weights, clusters, baseline strata, and `intermediate=` are refused |",
    "| inference | influence-curve Wald interval. `n_bootstrap > 0` is refused ([F2](../roadmap.md#f2-targeted-bootstrap-inference)) | the same |\n| rows | fixed `weights=` and `id=` are admitted. Baseline strata ([X8](../roadmap.md#x8-stratified-incremental-and-msm-targeting)) and `intermediate=` are refused | unweighted iid rows. Weights, clusters, baseline strata, and `intermediate=` are refused |",
)
swap(
    """C-TMLE fit under three conditions. The parameters are indexed by the arms of a discrete treatment.
The design declares no intermediate. The request contains no `NaturalCourseMean`, PAR, or PAF.""",
    """C-TMLE fit under three conditions. The parameters are indexed by the arms of a discrete treatment.
The design declares no intermediate. The request is not the scalar `NaturalCourseMean`. A request
that reports `ey_obs`, PAR or PAF beside arm targets meets this contract and the natural-course
contract, and its admitted list includes `ey_obs`, `par` and `paf`.""",
)
open(p, "w", encoding="utf-8", newline="").write(s)
