WT = "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x17/"


def edit(path, pairs):
    p = WT + path
    s = open(p, encoding="utf-8").read()
    for old, new in pairs:
        assert s.count(old) == 1, (path, old[:70])
        s = s.replace(old, new)
    open(p, "w", encoding="utf-8", newline="\n").write(s)


edit(
    "docs/technical-reference/collaborative-tmle.md",
    [
        (
            """so the rows are not a distribution over the arms | the ordinary TMLE status on complete data without baseline strata. Otherwise `"generated_design_plugin"` |""",
            """so the rows are not a distribution over the arms | `"generated_design_plugin"` on every fit. See [the applied revert](#the-applied-revert) |""",
        ),
        (
            """Appendix F, and the Remark cites "Appendix F" for the direct ATE estimator, which is in
Appendix D.
""",
            """Appendix F, and the Remark cites "Appendix F" for the direct ATE estimator, which is in
Appendix D.

The table states the construction of the per-arm curve. `plugin_std_error` and
`plugin_interval` report it as a diagnostic. No fit reports it as an interval, because condition
(v) fails for an estimated outcome regression.
""",
        ),
        (
            """| the reported curve | $D(O \\mid \\bar Q_0, Q_{0,W}, G_0(\\cdot \\mid \\bar Q_0))$, the influence function of Theorem 1, with $G_0(a \\mid \\bar Q_0) = P(A = a \\mid \\bar Q_0(a, W))$. It is not the efficient influence function. Its variance is at most the efficient variance, because the estimator is superefficient |
| why no generated-design term | the proof writes the remainder as $R_{21} + R_{22} + R_{23} + R_{24}$ (pp. 30-31). $R_{24}$ is the effect of the generated regressor. Lemma 1 and condition (v) bound it by $\\lVert \\bar Q_n - \\bar Q_0 \\rVert$, and condition (ii) makes the product second order. $R_{22}$ is condition (vi) and $R_{23}$ is condition (iii) |""",
            """| the diagnostic curve | $D(O \\mid \\bar Q_0, Q_{0,W}, G_0(\\cdot \\mid \\bar Q_0))$, the influence function of Theorem 1, with $G_0(a \\mid \\bar Q_0) = P(A = a \\mid \\bar Q_0(a, W))$. It is not the efficient influence function. Its variance is at most the efficient variance |
| the generated-design term | the proof writes the remainder as $R_{21} + R_{22} + R_{23} + R_{24}$ (pp. 30-31). $R_{24}$ is the effect of the generated regressor. Lemma 1 and condition (v) bound it by $\\lVert \\bar Q_n - \\bar Q_0 \\rVert$, and condition (ii) makes the product second order. $R_{22}$ is condition (vi) and $R_{23}$ is condition (iii). Condition (v) fails for an estimated outcome regression, so $R_{24}$ is first order. See [the applied revert](#the-applied-revert) |""",
        ),
        (
            """(v) $G_0(\\cdot \\mid \\bar Q_n, \\bar Q_0)$ is differentiable in $\\bar Q_0$ with a bounded derivative.""",
            """(v) $G_0(\\cdot \\mid \\bar Q_n, \\bar Q_0)$ is differentiable in $\\bar Q_0$ with a bounded derivative. This condition fails for a root-$n$ outcome regression on a continuous $W$, as the next section states.""",
        ),
        (
            """| admitted | `strategy="oat"`, `oat_design="per_arm"`, complete outcomes and treatment, no `strata=`, no weights or fixed weights, and `repeats >= 1`. In sample and cross-fitted, at any arm count. Estimands `ey`, `ey1`, `ey0`, `ate`, `rr`, `or`, `ey_obs`, `par` and `paf`. Outputs: the pointwise interval, the p-value, the default band at one split, the derived contrasts, the E-value with its interval, and `variable_importance` |
| withheld | every `oat_design="shared"` fit, which [F19](../roadmap.md#f19-outcome-adaptive-c-tmle-generated-design-inference) holds, and a per-arm fit with `delta=` or `strata=`, which [X29](../roadmap.md#x29-per-arm-outcome-adaptive-c-tmle-with-baseline-strata-and-missing-data) holds |""",
            """| the key's cases | `strategy="oat"`, `oat_design="per_arm"`, complete outcomes and treatment, no `strata=`, no weights or fixed weights, and `repeats >= 1`. In sample and cross-fitted, at any arm count. Estimands `ey`, `ey1`, `ey0`, `ate`, `rr`, `or`, `ey_obs`, `par` and `paf`. These fits withhold their interval while the revert flag is `False` |
| withheld | every `strategy="oat"` fit, of either design. [F19](../roadmap.md#f19-outcome-adaptive-c-tmle-generated-design-inference) holds the generated-design term of both designs. A per-arm fit with `delta=` or `strata=` also has no construction, and [X29](../roadmap.md#x29-per-arm-outcome-adaptive-c-tmle-with-baseline-strata-and-missing-data) holds it |""",
        ),
        (
            """**The revert flag.** `OAT_PER_ARM_INFERENTIAL` in `cleverly.estimators.ctmle` is `True` while the
registered study `ctmle-oat-per-arm` supports the admitted fits. Its declaration lists the
positive coverage and calibration cells that the flag reads. If one of them is red and no defect
is found, the flag becomes `False`. Every per-arm fit then takes `"generated_design_plugin"`, and
the reason names the red cells.
""",
            """### The applied revert

`OAT_PER_ARM_INFERENTIAL` in `cleverly.estimators.ctmle` is `False`. Every per-arm fit takes
`"generated_design_plugin"`, and the reason names condition (v) and the registered study.

The study `ctmle-oat-per-arm` declared its positive coverage and calibration cells as the cells
that the flag reads. Before the run, it declared that a red cell with no defect sets the flag to
`False`. The table gives the run at the declared budgets.

| cells | standard-error ratio | coverage |
| --- | --- | --- |
| primary, binary law, seven estimands | 0.78 to 0.85 | 0.888 to 0.916 |
| primary, three-arm law, eight estimands | 0.76 to 0.92 | 0.859 to 0.936 |
| calibration, binary, three-arm, weighted and repeated fits | 0.84 to 0.89 | 0.900 to 0.911 |
| generated design, estimated $\\bar Q_n$ | 0.84 and 0.89 | 0.901 and 0.919 |
| generated design, $\\bar Q_n$ pinned to the truth | 0.997 and 1.009 | 0.946 and 0.950 |
| the $n$ ladder, $n$ = 500, 2,000 and 8,000 | 0.83, 0.86 and 0.86 | 0.90 to 0.92 |

The deficit does not shrink with $n$. R `drtmle` 1.1.2, with `adapt_g = TRUE`, agrees with
`cleverly` to `1e-8` in each estimate and standard error. The bias is equivalent to zero in each
cell. So the code computes the curve that the paper states, and that curve omits a term.

The cause is condition (v). For a root-$n$ outcome regression on a continuous $W$, the
derivative in that condition grows like $n^{1/2}$, so $R_{24}$ is first order. The remainder is
linear in $\\bar Q_n - \\bar Q_0$, with the factor $1 - g_0 / G$. For a parametric outcome
model, the omitted term is $c^\\top \\mathrm{IF}_\\beta$, with
$c = E[(1 - g_0 / G)\\, \\partial \\bar Q / \\partial \\beta]$. The paper reports the same
symptom: its Section 4.1 (p. 12) and its Discussion (pp. 17-18) state that the standard errors
underestimate the variability.

`tests/diagnostics/x17_generated_design/run.py` adds $c^\\top \\mathrm{IF}_\\beta$ to the
reported curve, with the true $g_0$, on the binary law. Its `reading.txt` gives the result over
400 draws.

| fit | $n$ = 1,500: ratio, coverage | $n$ = 6,000: ratio, coverage |
| --- | --- | --- |
| per-arm, estimated $\\bar Q_n$ | 0.876, 0.900 | 0.831, 0.905 |
| the same curve with $c^\\top \\mathrm{IF}_\\beta$ | 1.034, 0.960 | 0.983, 0.950 |
| per-arm, $\\bar Q_n$ pinned to the truth | 0.997, 0.938 | 0.988, 0.950 |

The term needs the full mechanism $g_0$ and the influence function of the outcome learner. The
per-arm design exists to avoid the first, and no source read here gives it for a flexible
learner. [F19](../roadmap.md#f19-outcome-adaptive-c-tmle-generated-design-inference) holds it.
The point estimate stands, so the per-arm design stays the default.
""",
        ),
        (
            """multi-arm pair resolves no deficit. Neither measurement identifies a first-order term.
[F19](../roadmap.md#f19-outcome-adaptive-c-tmle-generated-design-inference) records the shared
design and uniformity for both designs.""",
            """multi-arm pair resolves no deficit. Neither measurement identifies a first-order term. The
per-arm measurement does, because its study pins the design to the truth in a paired cell.
[F19](../roadmap.md#f19-outcome-adaptive-c-tmle-generated-design-inference) records the shared
design, the generated-design term and uniformity for both designs.""",
        ),
        (
            """| the registered study `ctmle-oat-per-arm` | the per-arm design against R `drtmle` 1.1.2 with `adapt_g = TRUE`, by a binary recode per arm, on two laws with an arm-specific outcome index and an instrument. Declared, and not yet run |""",
            """| the registered study `ctmle-oat-per-arm` | the per-arm design against R `drtmle` 1.1.2 with `adapt_g = TRUE`, by a binary recode per arm, on two laws with an arm-specific outcome index and an instrument. Its declared revert cells are red, so every per-arm fit withholds its interval. [The applied revert](#the-applied-revert) gives the cells |
| `tests/diagnostics/x17_generated_design/` | the generated-design term $c^\\top \\mathrm{IF}_\\beta$ restores the standard-error ratio on the binary law |""",
        ),
    ],
)
print("ok")
