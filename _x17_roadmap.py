"""X17 roadmap edit: remove X17, add X29, narrow F19 (run from the X17 worktree)."""

P = "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x17/docs/roadmap.md"
s = open(P, encoding="utf-8").read()

ANCHOR = "x29-per-arm-outcome-adaptive-c-tmle-with-baseline-strata-and-missing-data"
CONTRACT = "technical-reference/collaborative-tmle.md#the-per-arm-outcome-adaptive-design"


def rep(old, new):
    global s
    assert s.count(old) == 1, old[:80]
    s = s.replace(old, new)


# 1. the priority grid
rep(
    "| 1.11 | Outcome-adaptive C-TMLE intervals from per-arm scalar designs | published support for one mean; natural extension for every arm and contrast | shipped `strategy=\"oat\"` | [X17](#x17-outcome-adaptive-c-tmle-intervals-from-per-arm-scalar-designs) |",
    "| 1.11 | Per-arm outcome-adaptive C-TMLE with baseline strata and missing data | [natural extension of Theorem 1](technical-reference/natural-extension-verdicts.md) | the shipped per-arm `strategy=\"oat\"` design | [X29](#" + ANCHOR + ") |",
)

# 2. the F19 grid row
rep(
    "| Outcome-adaptive C-TMLE generated-design inference | exact scalar expansions for the shipped joint binary fit and a multi-arm vector extension of the paper-backed fold-local construction | point estimates only. Every `strategy=\"oat\"` fit refuses `ci`, `pvalue`, and `std_error` under the `generated_design_plugin` status, and reports a named generated-design plug-in diagnostic. X17 builds the per-arm scalar construction that Theorem 1 proves and its stack |",
    "| Outcome-adaptive C-TMLE generated-design inference | a vector result for the shared multinomial design, and uniformity for both designs | point estimates only. Every `oat_design=\"shared\"` fit, and every per-arm fit with missing outcomes or strata, refuses `ci`, `pvalue`, and `std_error` under the `generated_design_plugin` status, and reports a named generated-design plug-in diagnostic. The per-arm design ships with the `influence_curve` status; [collaborative TMLE](" + CONTRACT + ") states its contract. X29 builds strata and missing data for it |",
)

# 3. the X17 section becomes the X29 section
start = s.index("### X17. Outcome-adaptive C-TMLE intervals from per-arm scalar designs")
end = s.index("### X16. C-TMLE candidate sequences")
X29 = """### X29. Per-arm outcome-adaptive C-TMLE with baseline strata and missing data

The per-arm design of `CTMLE(strategy="oat")` ships with the `influence_curve` status on complete
data without baseline strata. [Collaborative TMLE](""" + CONTRACT + """) states its contract:
Benkeser, Cai and van der Laan (2020), Theorem 1, for each arm, and a fixed-dimension stack. A
per-arm fit with `strata=`, `delta=` or `treatment_delta=` takes `generated_design_plugin` today.
Each part below is a natural extension by the standard steps of the [Eligibility](#eligibility)
rule. The [natural-extension verdicts](technical-reference/natural-extension-verdicts.md) record
it as part (o).

| part | construction | argument |
| --- | --- | --- |
| (a) baseline strata | the per-arm design fitted inside each stratum: `P(A = a \\| Qbar(a, W), S = s)`, with one coefficient per arm and stratum | a finite partition. Theorem 1's projection step needs $1\\{S = s\\}$ to be measurable in the design, which a stratum-local design gives. Stratified DR-TMLE fits its reduced regressions inside each stratum by the same convention |
| (b) missing outcomes | per-arm observation factors on the same scalar design, `P(Delta = 1 \\| A = a, Qbar(a, W))`, whose product with the treatment factor is `P(C_a = 1 \\| Qbar(a, W))` for `C_a = 1{A = a, Delta = 1}` | the composite-indicator reduction. The data `(W, C_a, C_a Y)` have the structure of Theorem 1, with `Qbar = E[Y \\| A = a, Delta = 1, W]` |
| (c) a missing treatment | the same reduction with `C_a = Delta_A Delta 1{A = a}` and a treatment-observation factor, in sample | the X23 composite conditions |

Appendix C (preprint p. 24) leaves "general strategies for selecting adaptive censoring mechanism
target parameters" to future work. Parts (b) and (c) are not such a general strategy: each data
structure has Theorem 1's form, and the target is Theorem 1's own projection.

Work:

- the stratum-local design and the observation factors, in the in-sample and the cross-fitted
  builders, with stratum-by-fold trainability refusals;
- the effect on `pi_a`, `ey_obs`, `missingness_tilt` and the missingness diagnostics;
- a decision on the cross-fitted `delta=` refusal of `oat`, which comes from the stacked
  missing-outcome CV contract ([F21](#f21-cross-fitted-missing-outcome-designs-outside-the-stacked-contracts)).

Acceptance:

- an exact-subset test, in the pattern of `tests/unit/test_stratified_drtmle_exact.py`;
- a composite-design witness, and a mutation control that drops `Delta` from the indicator and fails;
- a registered study with stratum-specific and missing-outcome cells against R `drtmle` by the binary
  recode of [the per-arm study](""" + CONTRACT + """);
- the `generated_design_plugin` reason and the refusal table name what still withholds.

"""
s = s[:start] + X29 + s[end:]

# 4. F19
rep(
    """Outcome-adaptive C-TMLE selects no candidate. It fits the categorical treatment mechanism on the
estimated vector of arm-specific outcome predictions. Every `strategy="oat"` fit takes the
`generated_design_plugin` status, including a fit with `delta=` and an `ey1`-only request. `ci`,
`pvalue` and `std_error` refuse, and `plugin_std_error` and `plugin_interval` keep the ordinary
adaptive-propensity diagnostic.""",
    """Outcome-adaptive C-TMLE selects no candidate. Its shared design, `oat_design="shared"`, fits one
categorical treatment mechanism on the estimated vector of arm-specific outcome predictions. Every
shared fit takes the `generated_design_plugin` status, including a fit with `delta=` and an
`ey1`-only request. `ci`, `pvalue` and `std_error` refuse, and `plugin_std_error` and
`plugin_interval` keep the ordinary adaptive-propensity diagnostic. The per-arm design ships with
the `influence_curve` status; [collaborative TMLE](""" + CONTRACT + """) states its contract.""",
)
rep(
    """[X17](#x17-outcome-adaptive-c-tmle-intervals-from-per-arm-scalar-designs) builds the
per-arm scalar designs that Theorem 1 proves, and their stack.""",
    """The per-arm design ships with the `influence_curve` status;
[collaborative TMLE](""" + CONTRACT + """) states its contract.""",
)
rep(
    "**Why the shipped fit is not a natural extension.** The package fits one shared multinomial",
    "**Why the shared design is not a natural extension.** It fits one shared multinomial",
)
rep(
    "| uniformity | the estimator is superefficient by design, so a pointwise limit law does not give locally uniform coverage |",
    "| uniformity, for both designs | each estimator is superefficient by design, so a pointwise limit law does not give locally uniform coverage. This item covers the per-arm design too |",
)
rep(
    "| transport beyond the source law | missing outcomes need the response-mechanism expansion.",
    "| transport of the shared design beyond the source law | missing outcomes need the response-mechanism expansion.",
)

# 5. F21's sentence on in-sample C-TMLE with missing outcomes
rep(
    """takes the status of its path, which [F18](#f18-selector-path-c-tmle-inference) and
[F19](#f19-outcome-adaptive-c-tmle-generated-design-inference) hold.""",
    """takes the status of its path, which [F18](#f18-selector-path-c-tmle-inference),
[F19](#f19-outcome-adaptive-c-tmle-generated-design-inference) and [X29](#""" + ANCHOR + """)
hold.""",
)
open(P, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
