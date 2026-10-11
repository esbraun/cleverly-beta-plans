WT = "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x17/"


def edit(path, pairs):
    p = WT + path
    s = open(p, encoding="utf-8").read()
    for old, new in pairs:
        assert s.count(old) == 1, (path, old[:70])
        s = s.replace(old, new)
    open(p, "w", encoding="utf-8", newline="\n").write(s)


edit(
    "docs/technical-reference/inference.md",
    [
        (
            """| `"generated_design_plugin"` | every `CTMLE` fit with `strategy="oat"` and `oat_design="shared"`, and a per-arm `oat` fit with `delta=` or `strata=`. A per-arm fit on complete data without strata takes the TMLE status instead. [Collaborative TMLE](collaborative-tmle.md#the-per-arm-outcome-adaptive-design) gives the reason |""",
            """| `"generated_design_plugin"` | every `CTMLE` fit with `strategy="oat"`, of either `oat_design=`, including a fit with `delta=` and a fit that requests one arm mean. [Collaborative TMLE](collaborative-tmle.md#the-applied-revert) gives the reason |""",
        ),
        (
            """| `"estimated_weight_plugin"` | a `DRTMLE` fit with a non-empty `guard`, or a per-arm `CTMLE` fit with `strategy="oat"` that the per-arm design admits, with varying weights declared estimated (`weights_estimated=True`). A `DRTMLE` fit with `guard=()` keeps `"influence_curve"`.""",
            """| `"estimated_weight_plugin"` | a `DRTMLE` fit with a non-empty `guard` and varying weights declared estimated (`weights_estimated=True`). A fit with `guard=()` keeps `"influence_curve"`.""",
        ),
        (
            """| the C-TMLE selector paths and the withheld outcome-adaptive fits | their status supplies no inference, so no band is built. A per-arm outcome-adaptive fit on complete data without strata builds the band |""",
            """| the C-TMLE selector and outcome-adaptive paths | their status supplies no inference, so no band is built |""",
        ),
    ],
)

edit(
    "docs/technical-reference/scope-and-refusals.md",
    [
        (
            """| a confidence interval, a p-value, or a standard error on a `CTMLE` fit with `strategy="oat"` and `oat_design="shared"`, and on a per-arm `oat` fit with `delta=` or `strata=` | [collaborative TMLE](collaborative-tmle.md#the-per-arm-outcome-adaptive-design). The fit takes the `"generated_design_plugin"` status. The shared design fits one mechanism on the outcome predictions of every arm, and no result covers it. The per-arm design is not yet built for missing outcomes or strata. The point estimate remains, and `plugin_std_error` and `plugin_interval` report the retained diagnostic. A per-arm fit on complete data without strata reports its interval. [F19](../roadmap.md#f19-outcome-adaptive-c-tmle-generated-design-inference) and [X29](../roadmap.md#x29-per-arm-outcome-adaptive-c-tmle-with-baseline-strata-and-missing-data) track the rest |""",
            """| a confidence interval, a p-value, or a standard error on every `CTMLE` fit with `strategy="oat"`, of either `oat_design=`, including a fit with `delta=` and a fit that requests one arm mean | [collaborative TMLE](collaborative-tmle.md#the-applied-revert). The fit takes the `"generated_design_plugin"` status. No result covers the shared design. The per-arm design applies Theorem 1 of Benkeser, Cai and van der Laan (2020) to each arm. That theorem's condition (v) fails for an estimated outcome regression, and the registered study `ctmle-oat-per-arm` measured standard errors 8 to 24 percent too small. The point estimate remains, and `plugin_std_error` and `plugin_interval` report the retained diagnostic. [F19](../roadmap.md#f19-outcome-adaptive-c-tmle-generated-design-inference) reopens it |""",
        ),
        (
            """| a confidence interval, a p-value, or a standard error on a `DRTMLE` fit with a non-empty `guard`, or on a per-arm `strategy="oat"` `CTMLE` fit, with varying weights declared estimated (`weights_estimated=True`) | [DR-TMLE refusals](dr-tmle/supported-estimands.md#refused-by-name) and [the per-arm design](collaborative-tmle.md#the-per-arm-outcome-adaptive-design). The fit takes the `"estimated_weight_plugin"` status. The argument that an interval conditions on the weights concerns $D^*$, and not the reduced regressions or the per-arm curve of Theorem 1.""",
            """| a confidence interval, a p-value, or a standard error on a `DRTMLE` fit with a non-empty `guard` and varying weights declared estimated (`weights_estimated=True`) | [DR-TMLE refusals](dr-tmle/supported-estimands.md#refused-by-name). The fit takes the `"estimated_weight_plugin"` status. The argument that an interval conditions on the weights concerns $D^*$, and not the reduced regressions.""",
        ),
    ],
)

edit(
    "docs/user-guide/methods-learners.md",
    [
        (
            """`"greedy"` strategy is the default. `"ordered"` and `"discrete"` refuse the same three accessors.
Each estimate keeps `plugin_std_error` and `plugin_interval` as a diagnostic. For an interval, use
`TMLEMethod`, or `strategy="oat"` with its default per-arm design on complete data without strata.
[Collaborative TMLE](../technical-reference/collaborative-tmle.md) gives the reason for each
strategy.""",
            """`"greedy"` strategy is the default. `"ordered"`, `"discrete"`, and `"oat"` refuse the same three
accessors. Each estimate keeps `plugin_std_error` and `plugin_interval` as a diagnostic. For an
interval, use `TMLEMethod`. [Collaborative TMLE](../technical-reference/collaborative-tmle.md)
gives the reason for each strategy.""",
        ),
    ],
)

edit(
    "docs/technical-reference/natural-extension-verdicts.md",
    [
        (
            """| none for complete data without strata; `oat_design="per_arm"` reports its interval | Benkeser, Cai and van der Laan (2020), Theorem 1, and Appendix D, "Cross-validated CTMLE", printed page 26 of the author preprint | an indicator reduction to $1\\{A = a\\}$ for each arm (the Remark, p. 10), a fixed-dimension stack, linearity and the delta method; cross-fitted nuisances with one pooled coefficient for each arm, as Appendix D states; the weight-tilted law; the median over splits | none | shipped | [collaborative TMLE](collaborative-tmle.md#the-per-arm-outcome-adaptive-design) |""",
            """| the `generated_design_plugin` status; `oat_design="per_arm"` is the default design and reports its point estimate | Benkeser, Cai and van der Laan (2020), Theorem 1, and Appendix D, "Cross-validated CTMLE", printed page 26 of the author preprint | an indicator reduction to $1\\{A = a\\}$ for each arm (the Remark, p. 10), a fixed-dimension stack, linearity and the delta method; cross-fitted nuisances with one pooled coefficient for each arm, as Appendix D states; the weight-tilted law; the median over splits | the base result's condition (v) fails for an estimated outcome regression, so its remainder $R_{24}$ is first order. The paper's Section 4.1 and Discussion report standard errors that underestimate the variability, and the registered study `ctmle-oat-per-arm` measured them 8 to 24 percent too small | does not qualify for an interval. The point estimate ships | [the applied revert](collaborative-tmle.md#the-applied-revert); [F19](../roadmap.md#f19-outcome-adaptive-c-tmle-generated-design-inference) |""",
        ),
        (
            """| Appendix C, preprint page 24, leaves general adaptive censoring targets to future work. It does not record this reduction as open: each data structure has Theorem 1's form | qualifies for implementation | [X29]""",
            """| Appendix C, preprint page 24, leaves general adaptive censoring targets to future work. It does not record this reduction as open: each data structure has Theorem 1's form. The objection of part (k) applies to the interval | qualifies for implementation of the point estimate | [X29]""",
        ),
    ],
)

edit(
    "docs/technical-reference/method-evidence/validation-grid.md",
    [
        (
            """reporting point estimates and a generated-design plug-in diagnostic on the identity or log scale. The study fits `oat_design="shared"`. The package publishes no interval and no p-value for that design,""",
            """reporting point estimates and a generated-design plug-in diagnostic on the identity or log scale. The study fits `oat_design="shared"`. The package publishes no interval and no p-value for either design,""",
        ),
        (
            """reporting point estimates and a generated-design plug-in diagnostic. The study fits `oat_design="shared"`. The package publishes no interval and no p-value for that design,""",
            """reporting point estimates and a generated-design plug-in diagnostic. The study fits `oat_design="shared"`. The package publishes no interval and no p-value for either design,""",
        ),
    ],
)

edit(
    "docs/references.md",
    [
        (
            """  $R_{24}$ is the generated-regressor term that conditions (ii), (iii), (v) and (vi) make second
  order.""",
            """  $R_{24}$ is the generated-regressor term that conditions (ii), (iii), (v) and (vi) make second
  order. Condition (v), on page 33, bounds a derivative of $P(A = 1 \\mid \\bar Q_n, \\bar Q_0)$ in
  $\\bar Q_0$. Page 33 calls it "a technical condition" that is sufficient and not necessary. It
  fails for a root-$n$ outcome regression on a continuous $W$, so $R_{24}$ is first order, and the
  per-arm study measured the resulting deficit.""",
        ),
        (
            """  correction described below. The shared design is a finite-dimensional extension whose exact
  scalar expansions are not stated in the paper. The per-arm design, which X17 ships, reduces to
  the paper's scalar construction arm by arm. The contracts carry those separate verdicts.""",
            """  correction described below. The shared design is a finite-dimensional extension whose exact
  scalar expansions are not stated in the paper. The per-arm design reduces to the paper's scalar
  construction arm by arm, and its interval is withheld because condition (v) fails. The
  contracts carry those separate verdicts.""",
        ),
    ],
)
print("ok")
