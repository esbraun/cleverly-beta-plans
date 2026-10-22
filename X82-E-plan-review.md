# X82 part E plan rev 1: review (Opus medium)

Reviewed: `X82-E-plan.md` at 57d65c7 (branch `claude/project-thread-uzyn34`), against
`X82-plan.md` rev 5 (4.2.1, 5.5, 5.6, 6, 7.1 row E) and cleverly-tmle main d3b76a06.

**Verdict: approve. E1 can proceed as written.** Two items are required before E2 merges, and one is required before E4 merges. The rest are nits.

## Answers to section 9

| question | answer |
| --- | --- |
| 1. Identity-link Bernoulli | Ship it. Its arm contrast is constant in `W`, so the held design gets an exact SE and coverage reference on a binary outcome. The `[0, 1]` guard before any refit is the right refusal. |
| 2. Beta precision | A declared `phi` (default 20) is enough. The bands judge the estimator on a law with exact truth. Matching the fit's residual variance adds a data-dependent step and no validity. Print `phi` in the report. |
| 3. DR-TMLE witness fallback | Accept the bias-interval-only fallback at a smaller `R`. A bias interval is valid at any `R`. Keep the known-`g` control. Record the probe's predicted term and the chosen `n` in the test docstring, so the witness size is auditable. |

## Checked and correct

- **Covariate-part rule from the law (defect 2).** It reads constancy of `m(v, W_i) - m(r, W_i)`. That vector is the covariate part of the ATE, ATT and ATC curves. Under constancy, the ATT term `1{A=v}/p (tau(W) - psi)` vanishes, so the rule holds for all three.
- **Ratio scale (defect 1).** The readings use `log psi`, the log-scale SE and `log T`, and a natural-scale mutation control is included. This is correct, and levels and ratios are bias only.
- **Bounded process.** A Beta law with mean `m` keeps the truth a finite sum. This lifts the commonest refusal: a cross-fitted continuous fit with `q_bounds`.
- **Multi-arm plasmode g.** Floor, renormalize, print the minimum. The ATT/ATC truth weights by the frozen `g(v | W)`, and the 200,000-draw check tests the simulator.
- **E2 missing outcome (held).** `Y'` reads `(W, A)` and fresh noise, so `Delta ⊥ Y' | (W, A)` for any original `Delta`.
- **E2 CDE.** Additive `gamma Z` with no `A x Z` term. The contrast `c(v) - c(r)` is constant, so the CDE reads all three on the held design. State the no-interaction restriction in the process docstring.
- **E3.** The MTP held-design truth is exact given the held natural `A`. A shift contrast under a linear `m` has covariate part 0. IPSI and the rr tilt are refused on the held design, because the truth reads the true `g`. The MSM truth uses an independent IRLS.
- **E4 registry.** The plasmode rows are unrestricted on `nodes`, and the plasmode draws i.i.d. units, so "live from merge" (plan 6) is consistent. The held-design rows stay at `nodes={None}`.

## Required

**R1 (E2): ATT and ATC with a missing treatment, held design.** The held-design truth sums over the rows with `A_i = v`. On a row whose treatment is unrecorded, the true `A_i` is unknown. Its identified share is `g(v | W_i)`, which the held design does not know. Refuse `att` and `atc` on a missing-treatment fit in the held design before any refit, with roadmap X82. The plasmode can read them, because it draws the treatment from a frozen `g`.

**R2 (E2): "the generated `Y'` of an unrecorded row is never read."** `Y'` on such a row needs `m(A_i, W_i)` with `A_i` unknown. The claim is safe only if every admitted estimator ignores `Y` on rows with an unrecorded treatment. Add a mutation witness for each admitted method: replace `Y` on those rows with large garbage, and the estimate must be bitwise unchanged. If any method reads them, refuse that method.

**R3 (E4): the longitudinal plasmode's Monte Carlo truth.** `SD` comes from a pilot of the fit's own SE, so the sizing of `N_truth` depends on a quantity the run estimates. Fix `N_truth` in the declaration from the pilot, record it, and include `Var_MC(T)` in the bias denominator (m10). Do not resize `N_truth` inside the run.

## Nits

1. **Clustered plasmode (E2).** With i.i.d. noise inside each cluster, a cluster-robust SE is tested only weakly. Add an optional declared cluster random intercept, `b_c ~ N(0, tau^2)`, to the process. Its mean is 0, so the truth is unchanged, and coverage then exercises the cluster SE. Default `tau = 0`.
2. **Registry scope (E1).** The claim that "the six exact rows cover every new reading" is true only while those rows carry no estimand-kind axis. Add a test that an `rr` reading and an `ey1` reading resolve to the same rows as `ate`. Then a later scope narrowing will fail loudly.
3. **Ratio failures.** `psi_r <= 0` counts as a retained failure. Also count a refit whose log-scale SE is not finite, and name both cases in the report.
4. **E3 MTP truth.** For a continuous `A`, a declared `d` can leave the support of the frozen Gaussian model. Print the share of support points whose shifted value lies outside the observed range, as the shipped MTP does.
5. **E5.** Perturbing a node covariate also changes the variables that later nodes adjust for. Say in the report that the perturbation acts on every node where the column appears.
