root = "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-rm40a/docs/technical-reference/method-evidence/"
T = "../dr-tmle/theorem.md#the-conditioning-terms-are-linear-in-one-error"
EXACT = (
    "- The drift cells give the consistent nuisance as its exact law table, so the conditioning "
    "terms of\n  [the theorem](" + T + ") are zero by construction. The cells measure the "
    "targeting, not one-wrong\n  inference with an estimated nuisance.\n"
)
edits = {
    "canonical-dr-tmle.md": [
        (
            """The contraction family fits three points, so it establishes a direction rather than an exponent.""",
            f"""The paper law is H1 in both branches by symmetry: the main-effects GLM limits have no covariate
coefficients, so neither conditioning term of [the theorem]({T}) can arise on it.
`tests/unit/test_drtmle_h1_symmetry.py` pins this. The one-correct cells therefore measure
second-order terms only. Their readings and the contraction slopes near `-1` stand. No cell here
can detect a one-wrong failure with a data-adaptive learner.

The contraction family fits three points, so it establishes a direction rather than an exponent.""",
        ),
    ],
    "stratified-dr-tmle.md": [
        (
            """- The marginal estimate has no paired comparator.
""",
            f"""- The marginal estimate has no paired comparator.
- The law keeps the symmetry of the paper law in each stratum, so it is H1 in both branches and
  the one-correct cells measure second-order terms only. `tests/unit/test_drtmle_h1_symmetry.py`
  pins the symmetry, and [the theorem]({T}) states why it matters.
""",
        ),
    ],
    "multi-arm-dr-tmle.md": [
        (
            """RM18 design SL ran the two outer rungs of each regime at 73,000 replications.""",
            f"""The law is not H1, and in the `treatment_correct` regime the consistent nuisance is a correctly
specified multinomial GLM. [The theorem]({T}) then predicts a conservative interval. The
measured SE ratios of 1.00 to 1.04 do not contradict it. No magnitude was computed for this
law. The coverage rule is a floor and the SE screen is wide, so no verdict here can detect a
conservative interval.

RM18 design SL ran the two outer rungs of each regime at 73,000 replications.""",
        ),
    ],
    "randomized-missing-outcome-dr-tmle.md": [
        (
            """  missing treatment, multinomial treatment, MNAR outcomes, and other DR-TMLE compositions. The [default-band study](default-simultaneous-bands.md) measures the default band of this study's subject fit.
""",
            """  missing treatment, multinomial treatment, MNAR outcomes, and other DR-TMLE compositions. The [default-band study](default-simultaneous-bands.md) measures the default band of this study's subject fit.
"""
            + EXACT,
        ),
    ],
    "randomized-multi-arm-missing-outcome-dr-tmle.md": [
        (
            """- The study excludes observational assignment, weights, clusters, missing treatment, MNAR
  outcomes, cross-fitting, and other DR-TMLE compositions.
""",
            """- The study excludes observational assignment, weights, clusters, missing treatment, MNAR
  outcomes, cross-fitting, and other DR-TMLE compositions.
"""
            + EXACT,
        ),
    ],
    "observational-missing-data-dr-tmle.md": [
        (
            """- No instrument here can detect a violation of the treatment condition, $Y(a)$ independent of
  $\\Delta_A$ given $(A, W)$.
""",
            """- No instrument here can detect a violation of the treatment condition, $Y(a)$ independent of
  $\\Delta_A$ given $(A, W)$.
"""
            + EXACT,
        ),
    ],
    "validation-grid.md": [
        (
            """[three declared limits; reporting, not gated: one law with a complete binary outcome, the univariate reduction at one guard, and no paired comparator for the marginal estimate](stratified-dr-tmle.md#limits)""",
            """[four declared limits; reporting, not gated: one law with a complete binary outcome, the univariate reduction at one guard, no paired comparator for the marginal estimate, and one-correct cells on an H1 law](stratified-dr-tmle.md#limits)""",
        ),
        (
            """[reporting, not gated: binary complete-data GLM evidence only; two robustness cells, one contraction rung, and fit-health audits are red](canonical-dr-tmle.md)""",
            """[reporting, not gated: binary complete-data GLM evidence only, with one-correct cells on an H1 law; two robustness cells, one contraction rung, and fit-health audits are red](canonical-dr-tmle.md)""",
        ),
        (
            """with one law, pooled reduced cross-fitting, pointwise intervals, and no flexible learners, positivity stress, missingness, weights, clusters, fold repeats, or longitudinal treatment](multi-arm-dr-tmle.md#limitations)""",
            """with one law, pooled reduced cross-fitting, pointwise intervals, a correct GLM mechanism in the treatment-correct cells, and no flexible learners, positivity stress, missingness, weights, clusters, fold repeats, or longitudinal treatment](multi-arm-dr-tmle.md#limitations)""",
        ),
        (
            """[five declared limits; binary randomized MAR oracle evidence with pointwise intervals and no type-I, power, or targeting cell; R parity excludes the separate five-reduction cycle, and the study excludes observational assignment, flexible learning, weights, clusters, simultaneous bands, missing treatment, MNAR, and other DR-TMLE compositions](randomized-missing-outcome-dr-tmle.md#limits)""",
            """[six declared limits; binary randomized MAR oracle evidence with pointwise intervals and no type-I, power, or targeting cell; R parity excludes the separate five-reduction cycle, the study excludes observational assignment, flexible learning, weights, clusters, simultaneous bands, missing treatment, MNAR, and other DR-TMLE compositions, and the consistent nuisance is an exact table](randomized-missing-outcome-dr-tmle.md#limits)""",
        ),
        (
            """[five declared limits; reporting, not gated: the source theorem is stated for one arm indicator and this measures the armwise stack; known treatment probabilities only, oracle primaries, one law, and no observational assignment, weights, clusters, missing treatment, MNAR, or cross-fitting](randomized-multi-arm-missing-outcome-dr-tmle.md#limits)""",
            """[six declared limits; reporting, not gated: the source theorem is stated for one arm indicator and this measures the armwise stack; known treatment probabilities only, oracle primaries, one law, no observational assignment, weights, clusters, missing treatment, MNAR, or cross-fitting, and the consistent nuisance an exact table](randomized-multi-arm-missing-outcome-dr-tmle.md#limits)""",
        ),
        (
            """[four declared limits; reporting, not gated: one binary outcome and one discrete covariate with oracle primaries, no coverage cell for partial guards, the bivariate reduction, weights or clusters, and no instrument for the treatment condition](observational-missing-data-dr-tmle.md#limits)""",
            """[five declared limits; reporting, not gated: one binary outcome and one discrete covariate with oracle primaries, no coverage cell for partial guards, the bivariate reduction, weights or clusters, no instrument for the treatment condition, and the consistent nuisance an exact table](observational-missing-data-dr-tmle.md#limits)""",
        ),
    ],
}
for path, reps in edits.items():
    s = open(root + path, encoding="utf8").read()
    for a, b in reps:
        assert s.count(a) == 1, (path, a[:60])
        s = s.replace(a, b)
    open(root + path, "w", encoding="utf8", newline="\n").write(s)
print("ok")
