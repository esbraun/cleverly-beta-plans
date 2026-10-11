def edit(p, pairs):
    s = open(p, encoding="utf-8", newline="").read()
    for old, new in pairs:
        assert s.count(old) == 1, (p, old[:70])
        s = s.replace(old, new)
    open(p, "w", encoding="utf-8", newline="").write(s)


p = "docs/roadmap.md"
s = open(p, encoding="utf-8", newline="").read()
row_start = s.index("| 1.3 | Missing-outcome attributable effects |")
row_end = s.index("\n", row_start) + 1
s = s[:row_start] + s[row_end:]
sec_start = s.index("### F20. Missing-outcome attributable effects")
sec_end = s.index("### X8. Stratified incremental and MSM targeting")
s = s[:sec_start] + s[sec_end:]
open(p, "w", encoding="utf-8", newline="").write(s)

edit(p, [
    (
        "On the composite, `evaluation=` and `reduced_crossfit=\"nested\"` stay refused | named pre-fit refusals.",
        "On the composite, `evaluation=` and `reduced_crossfit=\"nested\"` stay refused | named pre-fit refusals. `DRTMLE` refuses `NaturalCourseMean`, PAR and PAF with missing outcomes, because no DR-TMLE natural-course mean ships.",
    ),
    (
        """PAR and PAF also need the joint observed-mean curve and covariance. Complete simulated-confounding
replay receives its own audit only after the estimator can fit the target.
""",
        """PAR and PAF also need the joint observed-mean curve and covariance. Complete simulated-confounding
replay receives its own audit only after the estimator can fit the target.

`DRTMLE` refuses `NaturalCourseMean`, PAR and PAF with missing outcomes. The stack that ordinary
TMLE ships ([PAR and PAF with missing outcomes](technical-reference/point-treatment-tmle.md#par-and-paf-with-missing-outcomes))
needs a DR-TMLE natural-course mean, and none exists. The composite construction is per arm: it
evaluates the regression and the mechanism with the arm set on every row. The natural-course mean
needs them at the realised arm. Benkeser et al. (2017), Theorem 1, applied with $\\Delta$ as the
treatment and $(A, W)$ as the covariates, supplies the parent. The work has four steps.

| step | work |
| --- | --- |
| 1 | a realised-arm composite view in `estimators/composite.py`, with the indicator $\\Delta$ and the covariates $(A, W)$, and reduced regressions over $\\bar m(A, W)$ and $\\pi(A, W)$ |
| 2 | the DR-TMLE natural-course mean `ey_obs` at each guard and reduction, with Gateaux and remainder witnesses for the corrected curve $D^*-D^*_Q-D^*_g$, and its post-fit readers (correction check, truncation, retarget, nuisance diagnostics) |
| 3 | PAR and PAF through the shipped `TargetContext.natural_course` hook, with no second spelling |
| 4 | a registered study with one-wrong and both-wrong coverage cells, paired with `drtmle` 1.1.2 through the constant-treatment form (`A = rep(1, n)`, `W = cbind(A, W)`, `DeltaY = !is.na(Y)`), after a probe confirms that `drtmle` accepts a one-level `A` |
""",
    ),
])

edit("docs/technical-reference/natural-extension-verdicts.md", [(
    "| (e) PAR and PAF with a missing outcome | [F20](../roadmap.md#f20-missing-outcome-attributable-effects) | Díaz, Carone and van der Laan (2016) for the natural-course mean, and the shipped missing-outcome arm mean | a fixed-dimension stack, linearity for PAR, and the delta method for PAF | the F20 sentence was a policy sentence and not a recorded objection | qualifies for implementation | [F20](../roadmap.md#f20-missing-outcome-attributable-effects) |",
    "| (e) PAR and PAF with a missing outcome | none; the refusal is removed for ordinary TMLE. `DRTMLE` and `CTMLE` keep theirs ([F5](../roadmap.md#f5-other-refused-c-tmle-and-dr-tmle-compositions)) | Díaz, Carone and van der Laan (2016) for the natural-course mean, and the shipped missing-outcome arm mean | a fixed-dimension stack, linearity for PAR, and the delta method for PAF | the earlier roadmap sentence was a policy sentence and not a recorded objection | shipped | [PAR and PAF with missing outcomes](point-treatment-tmle.md#par-and-paf-with-missing-outcomes) |",
)])
