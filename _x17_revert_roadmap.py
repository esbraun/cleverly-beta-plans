WT = "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x17/"


def edit(path, pairs):
    p = WT + path
    s = open(p, encoding="utf-8").read()
    for old, new in pairs:
        assert s.count(old) == 1, (path, old[:70])
        s = s.replace(old, new)
    open(p, "w", encoding="utf-8", newline="\n").write(s)


CONTRACT = "technical-reference/collaborative-tmle.md#the-applied-revert"

edit(
    "docs/roadmap.md",
    [
        # The future-investigations grid row.
        (
            """| Outcome-adaptive C-TMLE generated-design inference | a vector result for the shared multinomial design, and uniformity for both designs | point estimates only. Every `oat_design="shared"` fit, and every per-arm fit with missing outcomes or strata, refuses `ci`, `pvalue`, and `std_error` under the `generated_design_plugin` status, and reports a named generated-design plug-in diagnostic. The per-arm design ships with the `influence_curve` status; [collaborative TMLE](technical-reference/collaborative-tmle.md#the-per-arm-outcome-adaptive-design) states its contract. X29 builds strata and missing data for it |""",
            f"""| Outcome-adaptive C-TMLE generated-design inference | the generated-design term $c^\\top \\mathrm{{IF}}_\\beta$ of the per-arm design, a vector result for the shared multinomial design, and uniformity for both designs | point estimates only. Every `strategy="oat"` fit, of either design, refuses `ci`, `pvalue`, and `std_error` under the `generated_design_plugin` status, and reports a named generated-design plug-in diagnostic. The per-arm study measured that diagnostic 8 to 24 percent too small ([the applied revert]({CONTRACT})) |""",
        ),
        # The red-cell owner row.
        (
            """| `F19` | an inference result for the generated design | a published result, or an Eligibility-qualifying natural extension, that establishes whether the ordinary adaptive-propensity curve suffices for the cross-fitted shared-multinomial joint target. Implement any contribution the result requires, then register covariance and coverage evidence at declared budgets. The `generated_design` pair stays a reporting diagnostic, and acceptance does not require a negative standard-error deficit |""",
            """| `F19` | an inference result for the generated design, and the red cells of `ctmle-oat-per-arm` | a published result, or an Eligibility-qualifying natural extension, that establishes whether the ordinary adaptive-propensity curve suffices for the cross-fitted shared-multinomial joint target. For the per-arm design, a curve that adds the generated-design term $c^\\top \\mathrm{IF}_\\beta$, with $c = E[(1 - g_0 / G)\\, \\partial \\bar Q / \\partial \\beta]$, or a source that removes it. Implement any contribution the result requires, then register covariance and coverage evidence at declared budgets. The per-arm revert cells must pass their declared bands under a fresh declaration. The `generated_design` pair stays a reporting diagnostic, and acceptance does not require a negative standard-error deficit |""",
        ),
        # X29's opening.
        (
            """The per-arm design of `CTMLE(strategy="oat")` ships with the `influence_curve` status on complete
data without baseline strata. [Collaborative TMLE](technical-reference/collaborative-tmle.md#the-per-arm-outcome-adaptive-design) states its contract:
Benkeser, Cai and van der Laan (2020), Theorem 1, for each arm, and a fixed-dimension stack. A
per-arm fit with `strata=` or `delta=` takes `generated_design_plugin` today, and every
`CTMLE` fit refuses `treatment_delta=`.""",
            f"""The per-arm design of `CTMLE(strategy="oat")` ships its point estimate on complete data without
baseline strata. [Collaborative TMLE](technical-reference/collaborative-tmle.md#the-per-arm-outcome-adaptive-design) states its construction:
Benkeser, Cai and van der Laan (2020), Theorem 1, for each arm, and a fixed-dimension stack.
Every `oat` fit withholds its interval, because condition (v) of that theorem fails
([the applied revert]({CONTRACT})). A per-arm fit with `strata=` or `delta=` has no construction
today, and every `CTMLE` fit refuses `treatment_delta=`. This row builds the point estimate.
[F19](#f19-outcome-adaptive-c-tmle-generated-design-inference) holds the interval.""",
        ),
        # F19's opening.
        (
            """Outcome-adaptive C-TMLE selects no candidate. Its shared design, `oat_design="shared"`, fits one
categorical treatment mechanism on the estimated vector of arm-specific outcome predictions. Every
shared fit takes the `generated_design_plugin` status, including a fit with `delta=` and an
`ey1`-only request. `ci`, `pvalue` and `std_error` refuse, and `plugin_std_error` and
`plugin_interval` keep the ordinary adaptive-propensity diagnostic. The per-arm design ships with
the `influence_curve` status; [collaborative TMLE](technical-reference/collaborative-tmle.md#the-per-arm-outcome-adaptive-design) states its contract.""",
            f"""Outcome-adaptive C-TMLE selects no candidate. Its shared design, `oat_design="shared"`, fits one
categorical treatment mechanism on the estimated vector of arm-specific outcome predictions. Its
per-arm design, the default, fits one binary mechanism per arm on that arm's own prediction.
Every `oat` fit takes the `generated_design_plugin` status, including a fit with `delta=` and an
`ey1`-only request. `ci`, `pvalue` and `std_error` refuse, and `plugin_std_error` and
`plugin_interval` keep the ordinary adaptive-propensity diagnostic.""",
        ),
        (
            """labels them Appendix F. The [references](references.md) entry records the mismatch.
The per-arm design ships with the `influence_curve` status;
[collaborative TMLE](technical-reference/collaborative-tmle.md#the-per-arm-outcome-adaptive-design) states its contract.
""",
            f"""labels them Appendix F. The [references](references.md) entry records the mismatch.

**The per-arm design's generated-design term.** The per-arm design is Theorem 1's construction
for each arm. Theorem 1 needs its condition (v), which bounds the derivative of
$P(A = a \\mid \\bar Q_n, \\bar Q_0)$ in $\\bar Q_0$. For a root-$n$ outcome regression on a
continuous $W$, that derivative grows like $n^{{1/2}}$, so the remainder $R_{{24}}$ is first
order. For a parametric outcome model, the term is $c^\\top \\mathrm{{IF}}_\\beta$, with
$c = E[(1 - g_0 / G)\\, \\partial \\bar Q / \\partial \\beta]$. The registered study
`ctmle-oat-per-arm` measured standard errors 8 to 24 percent too small, flat in $n$, and its
cells with the design pinned to the truth were calibrated.
`tests/diagnostics/x17_generated_design/run.py` adds the term with the true $g_0$ and restores the
ratio to 1.03 at $n$ = 1,500 and 0.98 at $n$ = 6,000. [The applied revert]({CONTRACT}) gives the
cells. The term needs $g_0$, which the design exists to avoid, and the influence function of the
outcome learner. No source read here gives either for a flexible learner with the targeting
step.
""",
        ),
        # The open-items table.
        (
            """| open item | what a result must settle |
| --- | --- |
| one shared multinomial |""",
            """| open item | what a result must settle |
| --- | --- |
| the per-arm generated-design term | an estimator of $c^\\top \\mathrm{IF}_\\beta$, or of its analogue for a flexible outcome learner, that does not need a consistent full mechanism, or a source that shows the term vanishes under a stated condition |
| one shared multinomial |""",
        ),
        (
            """- A result covers the exact cross-fitted multi-arm construction, and it separates a fixed target
  from a target conditional on the learned design.""",
            """- A result covers the exact cross-fitted multi-arm construction, and it separates a fixed target
  from a target conditional on the learned design.
- For the per-arm design, the revert cells of `ctmle-oat-per-arm` pass their declared bands under
  a fresh declaration, and the flag `OAT_PER_ARM_INFERENTIAL` returns to `True`.""",
        ),
        # F5 back to DR-TMLE only.
        (
            """A `DRTMLE` fit with a non-empty `guard`, and a per-arm outcome-adaptive `CTMLE` fit, with varying
weights declared estimated (`weights_estimated=True`) report their point estimates under the
`estimated_weight_plugin` status, and `ci`, `pvalue` and `std_error` refuse.""",
            """A `DRTMLE` fit with a non-empty `guard` and varying weights declared estimated
(`weights_estimated=True`) reports its point estimate under the `estimated_weight_plugin` status,
and `ci`, `pvalue` and `std_error` refuse.""",
        ),
        (
            """reopens with the influence contribution of the weight estimate to the reduced regressions, and to
the per-arm curve of Benkeser, Cai and van der Laan (2020), Theorem 1. This
gap is separate from F11""",
            """reopens with the influence contribution of the weight estimate to the reduced regressions. This
gap is separate from F11""",
        ),
    ],
)
print("ok")
