from pathlib import Path

root = Path("C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x20/docs/technical-reference")


def edit(rel: str, old: str, new: str) -> None:
    p = root / rel
    s = p.read_text(encoding="utf-8")
    assert s.count(old) == 1, (rel, old[:70])
    p.write_text(s.replace(old, new), encoding="utf-8", newline="\n")


edit(
    "scope-and-refusals.md",
    "| the full-refit bootstrap and sample sensitivity-bound estimation for `LTMLE` | [longitudinal diagnostics](../user-guide/longitudinal.md#diagnostics).",
    "| sample sensitivity-bound estimation for `LTMLE` | [longitudinal diagnostics](../user-guide/longitudinal.md#diagnostics).",
)
edit(
    "scope-and-refusals.md",
    """| a non-empty `assess(arguments=...)` block for `score_equations` |""",
    """| `ratio(..., view="survival")` on an end-of-study fit, or on a fit with two or more causes; `rmst` and `rmtl` on an end-of-study fit or a working-model fit; `ratio` on a working-model fit | an end-of-study fit reports means and no survival curve. One minus one cause's incidence is not all-cause survival. A coefficient is not a regimen mean. [Functionals of a fitted result](longitudinal-tmle.md#functionals-of-a-fitted-result) gives each message |
| `logistic_plugin` on a fit that is not a selector `CTMLE` fit, or on an `oat`, multi-arm, cross-fitted, weighted, missing-outcome or `intermediate=` fit | R `ctmle` defines the logistic-estimation term for a binary treatment whose propensity is fitted once on all rows. [Collaborative TMLE](collaborative-tmle.md) gives the term |
| a non-empty `assess(arguments=...)` block for `score_equations` |""",
)
edit(
    "scope-and-refusals.md",
    """| a population-mechanism odds tilt supplied as a `Stochastic` density |""",
    """| `ratio(..., kind="or")` when the outcome family is not binary | the odds of a mean outside $(0, 1)$ is not defined. The refusal applies the rule of the registered `or` target, `TARGETS["or"].requires_family`, and names `kind="rr"` |
| a population-mechanism odds tilt supplied as a `Stochastic` density |""",
)

edit(
    "collaborative-tmle.md",
    """Leeb and Pötscher (2006) supply a nonuniformity warning""",
    """The pinned R `ctmle` computes a binary parametric term for each candidate and uses the selected
candidate's variance, as the paragraph above states. The table separates the two intervals.

| interval | what it is | R `ctmle` 0.1.2 at `18de559` |
| --- | --- | --- |
| `plugin_interval` | the Wald interval of the plug-in variance of $D^*$ at the bounded $g$ | the first value `calc_varIC` returns. `ctmleDiscrete` does not report it |
| `logistic_plugin(result)["ate"].plugin_logistic_interval` | the Wald interval of $D^* + \\text{term1}\\,I^{-1}(A - g)\\tilde W$, with $\\tilde W$ the selected covariates and an intercept | the second value of `calc_varIC(..., ICg = TRUE)`, which `ctmleDiscrete` reports as `var.psi` and `CI` (`R/functions_discrete.R`, lines 200 and 201, and `R/ctmle_discrete.R`, lines 183 to 196) |

`logistic_plugin` covers `ate`, `ey1` and `ey0` of a greedy, ordered or discrete fit of a binary
treatment, fitted in sample without weights, missing outcomes or `intermediate=`. The term is a
parametric-estimation correction only for an unpenalized main-terms logistic treatment learner.
For any other learner it is R's formula at that learner's prediction. Neither interval carries a
coverage claim, and the `working_mechanism_plugin` status does not change. At a correctly specified
outcome regression the term is close to zero.
`tests/unit/test_ctmle_logistic_plugin.py` compares the diagnostic with R's own `calc_varIC` on the
inputs of one fit, and with a misspecified-outcome witness where the term is not zero.

Leeb and Pötscher (2006) supply a nonuniformity warning""",
)

edit(
    "method-evidence/selector-based-point-treatment-c-tmle.md",
    "| cross-fitting | disabled for the comparison | not applicable |\n",
    "| cross-fitting | disabled for the comparison | not applicable |\n"
    "| variance | `plugin_std_error`, the plug-in variance of $D^*$ | `var.psi`, the `calc_varIC(ICg = TRUE)` variance |\n\n"
    "The two variances differ by the term for estimating the selected candidate's logistic "
    "propensity.\nThat term is close to zero at the correctly specified outcome regression of "
    "this study.\nThe committed SE ratios of the discrete selector differ by about 0.001 "
    "(0.9437 against 0.9427,\n`summary.csv`). `logistic_plugin` reports R's variance, as "
    "[collaborative TMLE](../collaborative-tmle.md)\nstates. No study regenerates for it.\n",
)
print("ok")
