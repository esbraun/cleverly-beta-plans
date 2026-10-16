# Review of X26 plan section 9 (rev 4: second-order bias correction of the plug-in nu^2)

Reviewed: `/home/claude/cleverly-beta-plans/X26-plan.md` section 9, against cleverly-tmle
`claude/project-thread-c3ei6p` (HEAD f6d51972): `src/cleverly/sensitivity/_mechanism_stack.py`,
`src/cleverly/sensitivity/omitted_variable.py:_elements_for`, `tests/diagnostics/x26_crossfit_bias/`.
Read-only; nothing in either repo was edited.

Probes (scratchpad, pure numpy, own Newton logistic, same law as the diagnostic:
W ~ N(0, I_4), g = expit(b0 + 0.3 W1 - 0.2 W2 + 0.1 W3), truncation inactive):

- `probe.py <seed> <n> <R> <b0>`: MC bias of the in-sample and 5-fold cross-fitted plug-in vs
  the plan's B (Firth/model V and RSU/sandwich V), its parts, a share term, curve SE, coverage.
- `varprobe.py`: the same with a second-order correction of the variance estimate.
- `exact.py`: a deterministic exact-law witness (two-cell fixed design, saturated logistic,
  binomial enumeration).

The probe reproduces the package diagnostic. At b0 = 0, n = 1000, cross-fitted ATE, it gives a
bias of 0.0998, an SD of 0.0705, a mean SE of 0.0748 and coverage 0.884. The package gives
0.0999, 0.0694, 0.0748 and 0.8845. So the numbers below transfer.

## 0. Headline

The core expansion is right, and it works. On the diagnostic law the correction leaves bias
-0.0046 (-0.08 SD) cross-fitted and -0.0009 in sample at n = 1000. At n = 4000 both are 0.0000.
The plan's B matches the MC to within the MC error at both n. But five items block the plan as
written:

1. the general M-estimator bias formula in 9.4 has the wrong sign on the third-derivative term;
2. after the correction, the shipped SE overstates the SD (predicted SE ratio 1.23 cross-fitted,
   1.07 in sample, against the declared band [0.93, 1.07]);
3. B is not complete for ATT/ATC: the 1/p_hat^2 share terms are missing, so "known has B = 0"
   is false for ATT/ATC;
4. truncation adds its own O(1/n) term that the smooth expansion cannot see;
5. the default guard (|B_hat| <= 1.0 SE) refuses the motivating case (B_hat/SE = 1.39), where the
   correction works.

## 1. Measured: plan B vs Monte Carlo

R = 3000 at n = 1000, R = 1000 (b0 = 0) or 800 (b0 = -1.5) at n = 4000. Natural units. "corr."
is the mean of nu2_hat - B_hat minus the truth.

| law | n | fit | param | MC bias (+-MCSE) | B_hat mean | D.beta | 1/2 tr(GV) | c | corr. bias | corr. bias / SD |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| b0=0 (p=.5) | 1000 | in | ATE | 0.0253 (.0011) | 0.0262 | 0.0049 | 0.0738 | -0.0525 | -0.0009 | -0.02 |
| b0=0 | 1000 | cf | ATE | 0.0998 (.0013) | 0.1044 | 0.0073 | 0.0971 | 0 | -0.0046 | -0.08 |
| b0=0 | 1000 | cf | ATT | 0.1358 (.0026) | 0.1501 | 0.0109 | 0.1391 | 0 | -0.0143 | -0.12 |
| b0=0 | 4000 | cf | ATE | 0.0242 (.0009) | 0.0243 | 0.0014 | 0.0228 | 0 | 0.0000 | 0.00 |
| b0=0 | 4000 | cf | ATT | 0.0341 (.0019) | 0.0347 | | | | -0.0005 | -0.01 |
| b0=-1.5 (p=.19) | 1000 | in | ATE | 0.1474 (.0096) | 0.1558 | 0.1147 | 0.3576 | -0.3165 | -0.0084 | -0.02 |
| b0=-1.5 | 1000 | cf | ATE | 0.6138 (.0121) | 0.6696 | 0.1642 | 0.5054 | 0 | -0.0559 | -0.11 |
| b0=-1.5 | 4000 | cf | ATE | 0.1321 (.0090) | 0.1423 | 0.0348 | 0.1075 | 0 | -0.0102 | -0.04 |
| b0=+1.5 (p=.81) | 1000 | cf | ATT | 0.7930 (.0152) | 0.9015 | 0.2188 | 0.6827 | 0 | -0.1085 | -0.18 |

Readings:

- The O(1/n) expansion is right. Its sign, its scale (sums with J over the training rows) and
  the in-sample c are all correct. The in-sample c is large and negative: about -2/3 of the
  other terms. Overfitting pulls g_hat toward A and shrinks alpha_hat^2. That is why the
  in-sample bias is a quarter of the cross-fitted one.
- The residual after the correction is an over-correction that scales as n^-2. It is -0.05 to
  -0.11 at n = 1000 on the unbalanced laws, and about 1/16 of that at n = 4000. Its size is close
  to B_hat^2 / nu2_hat in all three cases where it is visible: 0.0026 vs 0.0046, 0.064 vs 0.056,
  and 0.111 vs 0.109. That gives a guard (section 5).
- Model-based (Firth) V and sandwich V agree here, as they should with a correct model and unit
  weights. So this law cannot see M16.
- D.beta is 5 to 7 % of B on the balanced law: 0.007, or 0.1 SD at n = 1000. A fast-suite MC
  cannot see a dropped or sign-flipped beta (section 4).

## 2. Item 1: the expansion and its completeness

### 2.1 Cross-fitted (test independent of train), smooth, unweighted, no share: correct

Write T_k(theta_hat_k) = T_k(theta*) + nabla T_k' delta_k + 1/2 delta_k' nabla^2 T_k delta_k +
O_p(n^-3/2). Here delta_k = theta_hat_k - theta*. The expectation is:

- E nabla T_k' delta = D_k' beta_k + Cov(nabla T_k, delta_k). The covariance is 0 because test
  is independent of train.
- 1/2 E[delta' G delta] = 1/2 tr(G V) + O(n^-2). Cov(G, delta delta') is a third cumulant, so it
  is O(n^-2).

Sum over the folds by linearity of expectation. The overlap of the training sets between folds
adds nothing to the bias; it affects only the variance. The target is nu^2(theta*), where
theta* is the root of the unpenalized population score. That is the right target: the same
functional as the shipped curve, and equal to nu_0^2 under a correct mechanism model. Under
cluster= the folds group by cluster (`_nuisance.py` passes `groups=data.cluster`), so
independence holds there too.

### 2.2 In sample (test = train): correct for row-independent data

The second-order term in 9.2 is right: c = n^-1 sum_i w_i nabla(alpha_i^2)' J^+ w_i s_i, with J
the sum information, a positive sign, and w^2. The probe confirms it, and `exact.py` confirms it
deterministically (section 4).

Under `id=` (clusters), c and the first RSU term need within-cluster cross-products:
c = n^-1 sum_clusters (sum_{i in cl} w_i nabla alpha_i^2)' J^+ (sum_{j in cl} w_j s_j), and
likewise E[(sum_cl nabla s) J^-1 (sum_cl s)]. The plan states cluster sums only for M.

### 2.3 Missing O(1/n) terms

**(a) Share (ATT/ATC).** `representer_g_derivative` divides by `share` = `data.arm_fractions`,
which is p_hat. Write nu2 = N/p^2, with N = E_n[w h(theta)] and h the squared numerator. The
second-order expansion in (N, p, theta) adds these terms:

```
B_share = (1/n) [ 3 nu2 (1 - p) / p                              # 1/2 d2/dp2 (N/p^2) Var(p_hat)
                 - 2 ( Cov_w(h, 1{A=c}) + d_c ) / p^3 ]          # d2/dN dp x Cov(N_hat, p_hat)
```

Here d_c = sum_k (|train_k| / n) E[nabla h]' J_k^{-1} sum_{train_k} x g(1-g) / n is the
Cov(theta_hat_k, p_hat) channel. With an intercept, J_k^{-1} sum_train x g(1-g) = e_1, so d_c is
the intercept component of D_N. (Write the weighted versions with w and w^2.) The term is small
on the balanced law: -0.005 in sample and -0.0014 cross-fitted at n = 1000, because the two parts
nearly cancel at p = .5. At p = .19 it is +0.014 to +0.020, about 0.05 SD, and it grows like
1/p. Adding it moved the in-sample ATT residual from 0.011 to -0.003 (MCSE 0.0064). Treat my
cross-fitted d_c as a sketch; derive it in the stack form (S1).

**Consequence for the known mechanism.** With a known g, D = 0, but the ATT/ATC share terms
remain:

```
B_known = (3 nu2 (1 - p)/p - 2 Cov_w(h, 1{A=c})/p^3)/n
```

At p = .5 and nu2 = 4.29 this is 13.4/n, or 0.11 SD at n = 1000. The statement "the known
mechanism has B = 0" holds for mean and ATE parameters only.

**(b) Weight normalization.** nu2_hat = sum w alpha^2 / sum w (weights rescaled to mean one by
the sample sum, `data/weighting.py:135`). The curve treats the weights as random: psi =
(alpha^2 - nu^2) w. Under that convention the Hajek ratio bias is
-E[w^2 (alpha^2 - nu^2)] / n (raw weights at mean one). For consistency, either include it or
state that B conditions on the weights. For p_hat with weights, the same applies.

**(c) Truncation.** Zeroing b and e on clipped cells gives the smooth expansion of the truncated
functional. But f(clip(g_hat)) has a derivative jump of size f'(c) ~ 2/c^3 at the bound c.
Integrate over units whose g*(X) lies within O(n^-1/2) of c. That adds an O(1/n) term,
approximately f'(c) * density_g(c) * Var(g_hat | g = c) / 2. It is proportional to the density
of g*(X) at the bound and is very large when c = 0.023. A unit with g* exactly at the bound gives
an O(n^-1/2) bias. Section 9 has no term for this, and the study design test (b) excludes it
("no law clips"), so no evidence will cover it. Per CLAUDE.md, refuse the correction (and the
limits) when the truncation binds. Use a key `truncation_active` with the condition "a row is
clipped, or any g_hat_i is within m standard errors of a bound", with m declared (for example
4). Alternatively, declare the condition and leave the clipped case to RM42b's experimental
label. Do not silently correct with the smooth B.

**(d) Not missing:** Cov(G, delta delta'), beta beta' terms, the penalty's effect on J and V
(each O(n^-2)), and theta_hat vs theta* in the plug-in B_hat (O_p(n^-3/2)).

### 2.4 Scaling

T_k uses n^-1 (not n_k^-1) and J_k sums over the training rows only. That is consistent: the
cross-fitted V_k and beta_k scale with 1/n_train automatically. A mutation that uses n in place of
n_train in V or J is a natural M-control (M18 below).

## 3. Item 2: the M-estimator bias

**Sign error (blocking).** Let Q = -(E nabla s)^-1 and h = E[nabla^2 s] (the per-row second
derivative of the score, the third derivative of the log-likelihood). The expansion is
0 = U + A delta + 1/2 H(delta, delta). It gives

```
beta = Q { E[nabla s_i Q s_i] + 1/2 h[Q S Q] } / n          (plus, not minus)
```

Scalar check 1: theta_hat = 1/ybar from s = 1 - theta y. The first term gives sigma^2/(n mu^3),
the known bias. Scalar check 2: theta_hat = log ybar from s = y - e^theta. Here h = -mu, and
+1/2 Q h Q S Q / n = -sigma^2/(2 n mu^2), the known bias; a minus sign gives the wrong sign.

The plan's own Firth reduction (beta = -1/2 J^-1 a) is right, and it follows only with the plus
sign, because h = -dJ/dtheta. Check per cell: logit(p_hat) has bias -(1-2p)/(2 n p(1-p)), which
equals -1/2 J^-1 a. RSU state the result with their own Q and d conventions. The research session
must map the conventions, not copy the sign.

In package sums (J = sum information incl. P/C, V = J^+ M J^+), binary:

```
beta = J^+ [ - sum_i w_i^2 q_i (A_i - g_i) (x_i' J^+ x_i) x_i       # E[nabla s Q s]; 0 in expectation under a correct model
             - 1/2 sum_i w_i q_i (1 - 2 g_i) (x_i' V x_i) x_i ]     # 1/2 h[V]
       - J^+ P theta / C                                             # ridge
```

with q = g(1-g). Unweighted and correct, V = J^-1 and the second line equals -1/2 J^-1 a.

**Sandwich V.** It is correct for 1/2 tr(GV) and inside h[.]. Under weights, Var theta_hat =
J^-1 (sum w^2 s s') J^-1, not J^-1. Under clusters, use cluster sums in M and in the first term
(2.2). The first term vanishes only in expectation under a correct model. Keep the empirical sum
as written; it estimates zero with O_p(n^-1/2) relative noise, which is harmless. Do not drop it:
under misspecification it is the leading part of beta.

**Ridge.** -J^+ P theta / C is the complete O(1/n) penalty term, with theta* the root of the
unpenalized population score. The penalty in J and V moves B by O(n^-2) only. The sign matches
the shipped `penalty_shift` (D J^+ P theta / C is a shrinkage). Under a fixed C and growing n
this is fine. When P/C is not small against J, the linearization fails; the relative guard (5)
catches that.

**Multinomial.** RSU holds as stated. You need d(diag(g) - g g')/d eta_l per row for the
softmax, and the reference-form penalty (I - 11'/K) kron P_slopes (already in
`_penalty_matrix`). W10 covers it.

## 4. Item 3: is the curve unchanged, does B_hat's noise matter, analytic vs resampling

**"The curve is unchanged" holds only to first order, and at n = 1000 it fails the declared
band (blocking).** Subtracting B_hat lowers the SD a lot, because B_hat correlates with nu2_hat
(corr. ~0.9 on the baseline law). The shipped SE does not move:

| law, n = 1000 | fit | SD raw | SD corrected | asymptotic SD | mean SE | SE ratio, corrected | coverage, corrected |
| --- | --- | --- | --- | --- | --- | --- | --- |
| b0 = 0 | in | 0.0582 | 0.0560 | 0.0537 | 0.0601 | 1.074 | 0.951 |
| b0 = 0 | cf | 0.0705 | 0.0606 | 0.0537 | 0.0748 | 1.234 | 0.967 |
| b0 = -1.5 | cf | 0.664 | 0.500 | 0.466 | 0.663 | 1.325 | 0.962 |
| b0 = 0, n = 4000 | cf | 0.0292 | 0.0282 | 0.0269 | 0.0296 | 1.050 | 0.954 |

The cross-fitted raw estimator and its SE are both inflated at second order. The SE estimate
E_n[psi_hat^2] squares the out-of-fold alpha_hat^2, whose fourth moment carries the same
overdispersion, with constants in g^-6. Before the correction the two inflations cancelled
(SE ratio 1.06). After it, only the SE is inflated. Against the band [0.93, 1.07] of 3.5, every
cross-fitted ATE nu2 cell is predicted red. The in-sample ATE nu2 cell sits at the edge.

**Fix (recommended).** Correct the variance estimate at the same order with the same machinery.
Apply B to phi = alpha^4: V_bc = E_n psi_hat^2 - B_hat[alpha^4] + 2 nu2_hat B_hat[alpha^2],
then SE = sqrt(V_bc / n). In `varprobe.py`, ignoring cross terms with the mechanism term, this
brought the cross-fitted SE ratio to 1.023 (b0 = 0) and 0.997 (b0 = -1.5). Coverage became 0.933
and 0.921. The skew of a heavy-tailed estimator now limits coverage at n = 1000. A complete
version needs the derivation of the mechanism cross terms and the in-sample c for alpha^4. That
derivation is the same stack calculation (S1).

The alternative: keep the curve and declare a one-sided SE-ratio band for these cells with its
reason. That is weaker, and it hides a real second-order effect. In either case the design test
must predict the corrected SE ratio before declaration (extend 3.5 (d)).

**B_hat's own noise.** sd(B_hat)/SE is 0.14 (b0 = 0) and 0.27 (b0 = -1.5) at n = 1000, and 0.04
at n = 4000. "O_p(n^-3/2)" is right asymptotically. Reword it to cite the measured ratio, and say
that the noise is positively correlated with nu2_hat, so it lowers the SD.

**Analytic vs jackknife or bootstrap.** Recommend the analytic correction, in the stacked form
(S1):

| | analytic (stacked RSU) | delete-1 / delete-group jackknife | nonparametric bootstrap |
| --- | --- | --- | --- |
| correctness | O(1/n) for smooth functionals; each term checkable by exact law | ill-defined across cross-fit folds (deleting a unit changes the fold design); delete-fold jackknife has 5 groups, so it is very noisy | needs fold assignment by original unit (duplicates must not straddle train and test); smooth only |
| variance | O_p(n^-3/2); correlated with nu2_hat, which helps | high with 5 groups | MC error SD/sqrt(Bt) plus the heavy-tail problem |
| heavy tails | plug-in moments of g^-4; bounded by the guard | sensitive to single units with small g | resamples can near-separate; bootstrap moments of 1/g_hat^2 may not exist |
| truncation kink | not captured, so refuse (2.3 c) | captured in principle, noisily | captured in principle |
| determinism | exact, testable in the fast suite | deterministic but costly (n refits) | seeded; not exact-law testable |

Cost is not the deciding factor; the logistic refits are cheap. The analytic correction wins on
testability and variance. A fold-respecting bootstrap belongs in the study as an independent
comparator of B_hat. Per the theory-and-comparators rule, it does not replace the derivation.

## 5. Items 4 and 5: evidence, scope, guard

**W12 as a fast-suite MC is not sufficient.** A dropped or sign-flipped beta moves B by about
0.1 to 0.2 SD at n = 1000. A tolerance-based MC at fast-suite size cannot see it. The share term
is about 0.05 SD. Replace W12 with a deterministic exact-law witness. `exact.py` demonstrates
one: a two-cell fixed design (x in {0, 1}, n/2 each, g = .3 and .6), a saturated logistic model,
and an exact binomial enumeration of E[nu2_hat]. The enumeration conditions on 1 <= k <= m-1;
the excluded mass is below 1e-12 at m >= 80. It takes milliseconds:

| fit | n | n x exact bias | n x B (plan) | n x B without beta |
| --- | --- | --- | --- | --- |
| in sample | 800 | 13.411 | 13.251 | 8.929 |
| in sample | 3200 | 13.291 | 13.251 | 8.929 |
| 5-fold cf | 800 | 51.010 | 49.692 | 44.289 |
| 5-fold cf | 3200 | 50.013 | 49.692 | 44.289 |

The Richardson limit 2 n e(3200) - n e(1600) is 13.2508 in sample and 49.686 cross-fitted,
against nB of 13.2511 and 49.692. The parts are D.beta = 4.32, 1/2 tr(GV) = 35.43 and c = -26.50
in sample. So every term is O(1) in nB and a mutation of any one of them shows. Extend the
witness as follows:

| witness | what it adds |
| --- | --- |
| W12a | in sample and cross-fitted ATE, the table above (beta, tr(GV), c, n_train scale) |
| W12b | within-cell weight heterogeneity (two weight levels per cell; enumerate (k1, k2)): sandwich vs model V, so M16 bites, plus the Hajek term |
| W12c | ATT/ATC in sample with p_hat (enumerate (k0, k1); p_hat couples the cells): the share term |
| W12d | known mechanism ATT: B_known != 0 |
| W12e | three-arm cell, trinomial enumeration: the multinomial beta and G |
| W12f | ridge: the exact penalized root per (k) configuration; -J^+ P theta / C |
| W12g | a cell with g exactly at the truncation bound: n^1/2 x bias does not vanish, a nonzero witness for the `truncation_active` refusal |

Tolerance: the O(1/n) remainder is visible, so assert |n e(n) - nB| <= C0/n at two n, or use
the Richardson limit to 1e-3 relative.

**Mutations.** Keep M13 to M16, but each must fail W12 (deterministic), not "W12 or the study".
Add these:

| mutation | change |
| --- | --- |
| M17 | flip the sign of the 1/2 h[V] term in beta (the 9.4 error) |
| M18 | V and J over all rows in place of training rows (n vs n_train) |
| M19 | flip the sign of c |
| M20 | drop the share term (W12c/d) |
| M21 | evaluate e and b on clipped cells (W12g or the refusal witness) |

W10 (central differences) and W11 (Cox-Snell per cell) remain. W11 must exercise the general
RSU code path, not a separate Firth path. A second W11 case with misspecification (fit a
one-parameter model to a two-cell law, exact enumeration) covers the E[nabla s Q s] term.

**Scope.**

- Known mechanism: B = 0 for mean and ATE parameters, with no clipping (`known_truncated` already
  refuses clipping) and unit weights. B != 0 for ATT/ATC (share terms) and under the weight-ratio
  convention. Route the known path through the correction too.
- Truncation: refuse when it binds (2.3 c).
- nu2_hat_bc <= 0: refuse, as the doubly robust path does (`CapabilityError`,
  INVALID_DECLARATION or INFERENCE_GAP). The guard below makes this rare, but it must not
  publish a negative second moment.

**Guard (Q-R4b).** |B_hat|/SE <= 1.0 refuses the case the correction exists for. On the
diagnostic law, B_hat/SE = 0.104/0.075 = 1.39, and the corrected bias is -0.08 SD. At b0 = -1.5
the ratio is 1.01; at b0 = +1.5 ATT it is 1.08. B/SE shrinks like n^-1/2, so the guard bites
hardest exactly where the correction matters most. The quantity that should be small is the
next-order remainder. Its relative size is governed by B/nu2, the expansion parameter. In all
three visible cases the remainder was approximately -B^2/nu2. Recommend:

```
refuse ("correction_unstable") when B_hat^2 / nu2_hat > 0.25 * SE(nu2)
```

This means the predicted remainder exceeds the stop rule's tolerance. The three probe cases give
0.0026 vs 0.019, 0.064 vs 0.165 and 0.111 vs 0.21, so all pass, and each corrected bias was
within 0.18 SD. State that the rule is a heuristic proxy, check it in the study on a cell built
to trip it, and fix the constant before the run.

## 6. Item 6: study plan

| cell | why |
| --- | --- |
| binary in, binary cf | the defect and its fix; c vs no c |
| binary_ridge in and cf | ridge term; Q-R4a |
| multinomial in and cf | multinomial is in the admitted scope. Without a cf cell, multinomial cf is a well-posed composition without evidence; use RM42b's label or include the cell. Including it is the best-theory choice |
| binary_known | ATT/ATC share correction != 0 (new claim) |
| binary_unbalanced (b0 = -1.5, p ~ .19, min g ~ .05, no clipping) | heavy tails, the share term at small p, the remainder, and the guard. The probe shows a -0.11 SD cf over-correction and a 1.33 SE ratio without the variance fix |

- **n-ladder.** n = 1000 primary. Add n = 4000 for the cross-fitted cells (and the unbalanced
  cell) at a reduced R. That shows the remainder contracting like n^-2 and the SE ratio moving
  to 1. n = 500 is optional; use it only if the guard is meant to be exercised there.
- **Pilot** (disjoint stream, about 400 reps per cell at n = 1000). Gate on (i) |corrected
  bias| <= 0.25 SD in every nu2 cell, every estimand; (ii) the corrected SE ratio inside its
  declared band, as predicted by the extended design test; (iii) the guard firing rate.
- **Stop rule (replace 9.6 step 3).** Make it two-sided: |corrected bias| < 0.25 SD for ATE, ATT
  and ATC, at n = 1000 and n = 4000, cross-fitted and in sample. Also require the SE ratio with
  the variance correction within [0.93, 1.07]. If either fails, stop and report the options:
  (a) restore the rev 3.2 `cross_fit` refusal for the plug-in; (b) a cross-fit label. Do not
  move the guard constant, the band or the law after seeing the pilot.
- The diagnostic `x26_crossfit_bias` re-read is a good step 3. Add the SE ratio of the
  corrected estimator to its reading, not only the bias.
- The superseded in-sample study: the corrected in-sample ATE SE ratio is predicted at 1.074
  without the variance fix, so the rerun is needed in any case.

## 7. Ranked findings

### Blocking

| id | finding | fix |
| --- | --- | --- |
| B1 | 9.4 general formula: -1/2 H[QSQ] has the wrong sign (scalar checks in section 3); it contradicts the plan's own Firth reduction | beta = Q{E[nabla s Q s] + 1/2 h[QSQ]}/n, h = E nabla^2 s; package-sum form in section 3; M17 |
| B2 | "the curve is unchanged" fails the declared SE band at n = 1000: corrected SE ratio 1.23 (cf), 1.32 (unbalanced cf), 1.074 (in sample) vs [0.93, 1.07] | second-order correct the variance (phi = alpha^4 via the same B; 1.02 / 1.00 in the probe), or declare a one-sided band with the reason; the design test predicts the corrected ratio |
| B3 | B is incomplete for ATT/ATC: the 1/p_hat^2 and Cov(theta_hat, p_hat) terms are missing; the known mechanism does not have B = 0 for ATT/ATC | add B_share (section 2.3 a), route the known path through it, W12c/W12d, M20 |
| B4 | the truncation kink adds an O(1/n) term (and O(n^-1/2) at the bound) that zeroed e cannot see, and no study cell evidences clipping | refuse `truncation_active` when clipped or near the bound; W12g, M21 |
| B5 | the guard default (|B|/SE <= 1) refuses the motivating case (1.39) where the correction works | guard on B_hat^2/nu2_hat <= 0.25 SE (remainder proxy), calibrated in the study |

### Should fix

| id | finding | fix |
| --- | --- | --- |
| S1 | B is assembled from hand-derived pieces (D.beta, tr GV, c, plus the share, weights and clusters still to add) | define B_hat as the RSU second-order bias of the existing stacked estimating equation (theta_k, p, the weight mean, nu^2), row sums with cluster sums. c, the share, the Hajek term and the cluster cross-products then fall out of one formula (by hand: the nu-row of E[nabla psi Q psi] reduces to c; not yet checked numerically). The same code gives the alpha^4 variance correction (B2) |
| S2 | the weight convention is not stated; the curve treats weights as random, so a Hajek bias exists | include it via S1, or state that B conditions on the weights |
| S3 | under clusters, c and E[nabla s Q s] need within-cluster cross-products (only M has cluster sums) | cluster sums in all three |
| S4 | W12 as a fast MC cannot detect M13 or B1 (0.1 to 0.2 SD) | deterministic exact-law W12a to W12g (section 5; `exact.py`), MC only in the diagnostic and the study |
| S5 | "B_hat error O_p(n^-3/2)" understates the n = 1000 reality (sd(B)/SE 0.14 to 0.27) | cite the measured ratio; refuse nu2_hat_bc <= 0 |
| S6 | 9.6 step 3 stop rule is one-sided, ATE-only and ignores the SE ratio | two-sided, every estimand, both n, plus the SE ratio (section 6) |
| S7 | the multinomial cf cell is conditional ("if the design test sizes it") | include it, or label multinomial cf experimental explicitly |
| S8 | research locators | RSU 1996 conventions (their Q and d signs) must be mapped, not copied. For "a smooth function of a cross-fitted M-estimator", the derivation in 2.1 to 2.3 (written as package theory) is simpler than a citation hunt |

### Nits

- 9.3: for the subtracted arm of an ATE contrast, alpha = -1{A=b}/g_b, so e_bb = -2 x 1{A=b}/g_b^3.
  State both signs.
- 9.2: M_k uses the unpenalized s at theta_hat (correct, because sum s = P theta / C is not 0).
  Say so.
- The bounds: B corrects nu2 only. The sqrt in max_bias and sigma2_hat's own O(1/n) bias (and
  its covariance with nu2_hat) are not corrected. That is fine given the bound coverage (0.95
  raw), but say so in the claim.
- 9.1 table: the bias/SD scaling 1.44 -> 0.84 (n x 4) and the natural-unit bias 100/n and 98/n
  confirm O(1/n). Add the natural-unit column; it is the cleaner evidence.
- The `penalty_bias` docstrings and `PENALTY_BIAS_FRACTION` go if Q-R4a is "drop". The
  `OUT_OF_FOLD_REFUSED` module flag and the diagnostic's context manager go with the
  `cross_fit` refusal. Update the diagnostic to run without them.

## 8. Answers to Q-R4a..d

| id | answer |
| --- | --- |
| Q-R4a | Drop `penalty_bias`. The ridge term is in beta. A large shift (P/C not small against J) is caught by the relative guard (B5), which covers penalty and non-penalty instability alike. Delete the constant, its refusal text and design-test item (e) |
| Q-R4b | Yes, a guard, but not |B_hat|/SE <= 1.0 (it refuses the motivating case). Use the remainder proxy B_hat^2/nu2_hat <= 0.25 x SE(nu2), keyed `correction_unstable`, INFERENCE_GAP, no roadmap; plus refusals for nu2_hat_bc <= 0 and `truncation_active` |
| Q-R4c | Yes, correct in sample too. The in-sample bias is 0.43 SD at n = 1000, one estimator is simpler, and the in-sample c makes the mutation controls sharp |
| Q-R4d | Keep `nu2_estimator="plugin"` (no compatibility burden either way; "plug-in with a second-order correction" is still a plug-in). Report `nu2_correction` always: a float on every corrected path, including 0.0 for a known ATE, and None where the learner is not admitted and the raw value is published without limits. The summary labels the value "corrected" or "uncorrected", so one name never silently means two estimators. If B2 is adopted, also report the variance correction |

Files: `/tmp/claude-0/-home-claude/fe46880a-5022-5554-878a-ba37859fd713/scratchpad/probe.py`,
`/tmp/claude-0/-home-claude/fe46880a-5022-5554-878a-ba37859fd713/scratchpad/varprobe.py`,
`/tmp/claude-0/-home-claude/fe46880a-5022-5554-878a-ba37859fd713/scratchpad/exact.py`.
