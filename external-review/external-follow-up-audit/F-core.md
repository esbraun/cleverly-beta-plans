# F core estimator equations

Auditor Codex, 2026-12-19. Source `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`, version 0.2.11. Paths below start at `src/cleverly/`. The paper links identify the full texts and versions read, including unnumbered displays. [Original point check and machine](F.md) · [Study evidence](F-continuation.md) · [Fixed probe](probes/F/core_check.py) · [Run brief](briefs/F-core.md).

## Summary

The signs, masks and normalizations in the branches below follow the displayed influence functions. The cluster variance has an additional finite-sample correction. Algebra alone cannot establish convergence or interval coverage. The initial [point run](runs/F/point.txt) exercised both residuals and the baseline term. The additional probe requires a nonzero starting score, inspects individual rows, and checks both the held-out recursion and a survival walk that must reconstruct discarded blocks.

## Point ATE and risk ratio with given weights and clusters

[Díaz, Williams, Hoffman and Schenck, §4, Eq. (4), Theorem 2 and its single-visit specialization, p. 15](https://arxiv.org/pdf/2006.01366#page=15) give the arm equation for a discrete treatment by setting the intervention to a constant arm. [Benitez et al., §3.2.1, Eq. (19) and the two influence functions following it, pp. 18–19](https://arxiv.org/pdf/2110.09633#page=18) give the individual-level logistic update and cluster aggregation in a cluster trial. [Kennedy, §3.4.3, product and chain rules and Example 2, p. 15](https://arxiv.org/pdf/2203.06469#page=15) provides a separate derivation of the arm expression.

For fixed weight function w, define dPʷ = w dP / E[w]. Along a path with score b under P the score under Pʷ is b − Eʷ[b], by differentiating the normalizer. The second term vanishes when integrated against the centered gradient under Pʷ. Writing its derivative as an expectation under P therefore multiplies the **whole** gradient by w/E[w]. This is a derivation for the library's declared tilt (`data/weighting.py:13–33`). It does not supply design-based inference for an arbitrary survey or propagate estimated-weight error.

With Q and g evaluated under that tilt, write u = w / mean(w). For each arm a the equations at the targeted fit are

```text
H_a = I(A=a)/g_a(W)                         m_a = mean(u Q_a*)
D_a = u [H_a (Y − Q_a*) + Q_a* − m_a]
D_ATE = D_1 − D_0                           D_log RR = D_1/m_1 − D_0/m_0
```

Exponentiating log(m_1) − log(m_0) gives the risk ratio. Its stored curve remains on the log scale. The two score columns are in `fluctuation/submodel.py:524–547`, the weighted arm construction in `inference/influence.py:4221–4232`, subtraction in `targets/builtin.py:690–706,732–734` and log-ratio dispatch and differentiation in `targets/builtin.py:991–1018`, `inference/delta.py:725–739`. The default relative criterion is `abs(sum(u H_a (Y−Q_a*))) / sum(abs(u H_a)) <= 1e−10` on these nonempty arms (`estimators/tmle.py:1833–1834`, `fluctuation/_score.py:133–178`). The probe omits an interaction in the starting regression. Checking the arm scores separately prevents cancellation in the ATE.

There is also an independent point target here. Each declared propensity equals the observed arm fraction within each stratum. The score equation thus equates the weighted average fitted risk to the weighted average of the observed stratum risks, even with the interaction omitted. Stratum masses are 2/7 and 5/7. The control risks (.30, .50) average to 31/70 and the treatment risks (.70, .40) to 34/70. Expect ATE 3/70 and RR 34/31 within solver error. Omitting the weights instead gives ATE .15 and RR 1.375.

For J independent clusters and n individuals, Benitez et al. scale each within-cluster sum B_j of individual influences by J/n. In the equal-mass case the estimated variance is J times the sample variance of B divided by n². The checked code uses a delete-one adjustment when weight shares s_j differ. Let B = sum(B_j). Holding the row contributions fixed, deletion changes B/n to (B−B_j)/[n(1−s_j)], hence the change is −(B_j−s_j B)/[n(1−s_j)]. Combine squared changes with factor (J−1)/J as in [MacKinnon, Nielsen and Webb, §2.2, Eq. (12), p. 11](https://arxiv.org/pdf/2205.03288#page=11). Their equation is for regression. The ratio calculation here applies that convention to the **linearized** statistic. This explains the code's use of weight shares in `inference/influence.py:753–767,795–810,849–870` and `inference/cluster.py:245–256`. It makes no claim that refitting all nuisance models after deletion gives the same variance, or that a cluster trial and arbitrary observational clusters have identical efficiency bounds.

## Longitudinal TMLE and discrete survival

[Díaz et al., §4, Eq. (4) and Theorem 2](https://arxiv.org/pdf/2006.01366#page=15) give the sum of successive regressions' differences multiplied by **prefix** density ratios. [§5.2, steps 1–4, pp. 19–21](https://arxiv.org/pdf/2006.01366#page=19) specify one pooled weighted intercept update per visit. Include remaining observed as a second intervention component with value one, as in [§3, p. 12](https://arxiv.org/pdf/2006.01366#page=12). For two visits, C_t = 1 means retained, g_t is the conditional probability of the assigned arm and r_t the probability of retention conditional on history and treatment. With a fixed regimen d, no active clipping and no observation weights, the formula becomes

```text
H_1 = I(A_1=d_1) C_1 / (g_1 r_1)
H_2 = H_1 I(A_2=d_2) C_2 / (g_2 r_2)
D_d = Q_1* − mean(Q_1*) + H_1 (Q_2* − Q_1*) + H_2 (Y − Q_2*)
```

A unit deviating at visit two can still contribute the first residual. A censored terminal response cannot contribute the second. A treatment deviation at visit one kills both residuals. The baseline contribution survives all three cases. The probe recomputes the two H vectors from raw indicators and declared probabilities. It uses the recorded targeted regressions to check the plug-in, both node errors relative to their own sum of weights, and each unit's influence. The same 1e−10 tolerance applies (`longitudinal/estimator.py:11627–11630,11908–11920`).

In `longitudinal/sequential.py:520–540,6364–6383,6694–6715,4547–4564` the cumulative denominator is read at the current visit and the follower mask restricts the clever covariate. Lines 6491–6547 pass the counterfactual weight and follower mask into a backward update with an intercept at lines 4687–4729. Lines 5263–5271 center the first prediction, add the signed increments, then weight the full curve. The fold recursion at lines 6049–6068,6185–6205,6248 uses only the fold's training complement for fitting. Training predictions can legitimately enter **that fold's** earlier regressions. Only held-out initial predictions enter the pooled update. This is why changing held-out outcomes should leave their own initial regressions invariant, while the final pooled update can move.

For the held baseline design the later treatment factors equal one (`longitudinal/sequential.py:1871–1882`). For cumulative incidence by a fixed visit, seed the later prediction at zero and replace each next response by the indicator of the target cause by that visit plus the indicator of **no event of any cause** times the continuation. This is conditional expectation over the absorbing outcomes. A competing death contributes zero even if the predicted continuation is positive. The seed and composition in lines 3629–3630 and 5042–5052 implement those two conditions. This last comparison is by inspection. The separate [evidence replay](F-continuation.md#coverage) checks study targets, not individual survival residuals.

## Survival jumps and competing risks

[Rytgaard and van der Laan, §3.1, displayed D* and h equations, p. 4](https://arxiv.org/pdf/2107.01537#page=4) give separate integrands for the target and other causes. [Westling et al., §3.1, Theorem 2, p. 9](https://arxiv.org/pdf/2106.06602#page=9) explicitly handle jumps for single-event survival and distinguish left-continuous censor retention from right-continuous event survival. For the finite jump grid with events counted before censoring at a tie, the following derives the discrete extension independently.

Let λ_l(u) be the conditional jump probability for cause l given entry to u. Form S(u) by multiplying one minus the all-cause jump at each time through u, and F_j(t) by summing S(u−) λ_j(u) through t. Conditional on survival through u, the remaining risk to t is R_j(u,t) = [F_j(t)−F_j(u)]/S(u). At u the conditional response is 1 for cause j, 0 for other causes, and R_j for survival. Subtract its conditional mean. Writing the resulting categorical residual as a sum over causes gives the coefficient **I(l=j) − R_j** for each cause, including a negative term for a competing event. Consequently for arm a and horizon t,

```text
D = F_j(t | a,W) − mean(F_j(t | a,W))
    + Σ_{u≤t,l} I(A=a) [I(l=j)−R_j(u,t)] [dN_l(u)−I(observed time ≥ u) λ_l(u)]
                 / [g_a(W) G(u− | a,W)] .
```

Here G(u−) means retention before the jump, or P(C≥u). With one cause, 1−R = S(t)/S(u). Complementing the risk reverses the sign as in Westling's survival formula. This argument needs positive denominators on contributing rows.

`survival/engine.py:2575–2586` lags censoring retention before multiplying by propensity and flooring that product. Lines 2619–2626 include units in the risk set at their exit time. `survival/_targeting.py:203–206,430–472,519–526` forms product limits and computes the same residual by interchanging sums. The cumulative residual ratio stops **strictly before** each future incidence increment. Lines 549–562 build the direction for every arm, sharing the tail subtraction across causes. The empirical score uses the factual mask. The probe supplies fixed inverse weights and jumps to the walk, so it exercises this calculation independently of fitting the hazards. The standardized maximum divides each absolute score by its uncentered root mean squared influence. The default cutoff is 1/(√n log n) (`survival/_targeting.py:340–343,657–671,729–742`, [Rytgaard and van der Laan, §5.2, Table 4 caption](https://arxiv.org/pdf/2107.01537#page=13)). Compare one resident block to three unequal blocks retaining one, which forces accepted updates to replay from the initial jumps (`survival/_chunked.py:619–629,893–898,1003–1011,1030–1049`).

## Coverage

The fixed checks concern the empirical score and curve conditional on fitted regressions, including wrong-term controls. They do not prove asymptotic rates, robustness to unmeasured confounding or calibration at small effective sample sizes. The survival comparison tests the internal block engine. It bypasses the public memory planner, hazard fitting, extreme survival underflow, and interval construction. See [B5](B5.md) and [H2](H2.md) for distinct user-facing checks.
