def edit(p: str, pairs: list[tuple[str, str]]) -> None:
    s = open(p, encoding="utf-8", newline="").read()
    for old, new in pairs:
        assert s.count(old) == 1, (p, old[:80])
        s = s.replace(old, new)
    open(p, "w", encoding="utf-8", newline="").write(s)


edit(
    "docs/technical-reference/cv-tmle.md",
    [
        (
            """The registered
[stacked missing-outcome natural-course CV-TMLE study](method-evidence/stacked-missing-outcome-natural-course-cvtmle.md)
records the repeated-sampling evidence. It also compares the pooled target against the R `tmle`
2.1.1 population-mean path with the same stitched out-of-fold nuisance predictions.
""",
            """The registered
[stacked missing-outcome natural-course CV-TMLE study](method-evidence/stacked-missing-outcome-natural-course-cvtmle.md)
records the repeated-sampling evidence. It also compares the pooled target against the R `tmle`
2.1.1 population-mean path with the same stitched out-of-fold nuisance predictions.

A stacked fit can report `ey_obs`, PAR or PAF beside the arm means and contrasts. It solves the
natural-course fluctuation and the arm-mean fluctuation of this section and the next, on the same
folds and the same stacked rows. It meets both contracts, so the outcome is binary and the request
names no ATT or ATC. Every estimate of that fit declares the centered covariance rule, so a
covariance, a contrast and the default band read one rule.

The same `ey_obs` therefore reports a second-moment variance alone and a centered variance in a
joint fit. The point and the curve are the same to the last bit. The two variances satisfy
$v_{\\mathrm{centered}}=v_{\\mathrm{second}}\\,n/(n-1)-\\bar D^2/(n-1)$, so their standard errors
differ by the factor $\\sqrt{n/(n-1)}$ to targeting tolerance.
`tests/unit/test_attributable_mar_stack.py::TestTheStackedCovarianceRule` checks the relation to a
relative tolerance of $10^{-12}$.
""",
        ),
    ],
)

edit(
    "docs/technical-reference/inference.md",
    [
        (
            """| `"second_moment"` | the stacked cross-fitted missing-outcome `NaturalCourseMean` | $n^{-2}\\sum_i D_{ij}D_{ik}$, the raw second moment | the same raw second moment |""",
            """| `"second_moment"` | the stacked cross-fitted missing-outcome `NaturalCourseMean`, requested alone | $n^{-2}\\sum_i D_{ij}D_{ik}$, the raw second moment | the same raw second moment |""",
        ),
        (
            """checks the zero mean and the factor at two and three folds.
""",
            """checks the zero mean and the factor at two and three folds. A stacked fit that reports
`ey_obs` beside arm targets declares the centered rule for every estimate, so one fit never mixes
the two rules ([CV-TMLE](cv-tmle.md#missing-outcome-natural-course-mean)).
""",
        ),
    ],
)
