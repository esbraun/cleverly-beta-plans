# X11 source reads (wave 2 inputs)

Read from full text by the laptop research session on 2026-10-30 and relayed to the X11 thread at
15:29Z to 15:31Z. Sources: van der Laan and Luedtke 2015, JCI 3(1):61-95 (PMC4517487); Luedtke and
van der Laan 2016, AoS 44(2) (arXiv:1603.07573); Luedtke and van der Laan 2016, IJB (PMC6056197);
Nordland and Holst 2026, JSS 116(4), cross-checked against arXiv:2212.02335v4; polle 1.6.7 source
(tie handling only). "As printed" marks apparent typos left uncorrected. Not obtained: the AoS
Supplementary Appendix B (multi-time-point online estimator).

## (a) One rule fitted on all rows (JCI Sec 6, Theorem 5)

- Target: the data-adaptive Psi_{d_n}(P0) with d_n = d^(P_n), not Psi_{d0}. Sec 6 does not assume
  the non-exceptional law (5); d_n need only converge to some fixed d1.
- Estimator: the fixed-rule TMLE of App B at d = d_n treated as known; solves
  P_n D*(d_n, Q*_{n d_n}, g_n) = 0.
- Conditions: Y in [0,1]; d_n in D w.p. to 1; strong positivity; D*(d_n, Q*_n, g_n) in a
  P0-Donsker class w.p. to 1 (the condition that limits how adaptive d^ can be); and (12)
  P0{D*_n - D*(d1, Q_{d1}, g0)}^2 = O_P(1) as printed (the proof needs to 0).
- Conclusion: Psi*_n - Psi_0n = (P_n - P0) D*(d1, Q_{d1}, g0) + R1 + o_P(n^-1/2). R1 = 0 with
  known g. Variance: plug-in mean of squared IC; conservative when g is an MLE in a model (Cor 2).

## (b) Two time points (JCI natively two-time-point; IJB sequential learner)

- O = (L(0), A(0), L(1), A(1), Y); A(j) = (treatment, uncensored). IC
  D* = D*_0 + D*_1 + D*_2 (eq 4) with H1 = I(A(0) = d_A(0))/g_A(0) and
  H2 = I(Abar(1) = d)/prod_{j=0}^{1} g_A(j).
- Target rule (JCI Thm 1): backward blips Qbar20(a(0), v(1)) then Qbar10(v(0)), d = I(blip > 0);
  needs V(0) a function of V(1), or eq (3).
- IJB 2.2, 3.2: fit f2 by super learner, then f1 with d_{n,A(1)} as nuisance fitted inside each
  training fold (nested CV); a full-data d_{n,A(1)} in every fold "is not generally advisable".
- CV-TMLE (JCI App B): one pooled epsilon per time point, logistic fluctuations, time 1 then time 0
  (eqs 21 to 24). psi*_n = (1/J) sum_j psi*_nj; each fold depends on its validation rows only
  through eps1n, eps2n.
- Theorem 6: no Donsker condition, no rate for d_nj; needs (13), bounded D*, and
  max_j P0{D*(d_nj, ...) - D*(d1, Q_{d1}, g)}^2 to 0. Corollary 3 adds D_g with estimated g.
- Variance: sigma_n^2 = (1/J) sum_j P^1_{n,j} D*_nj^2, the uncentred mean of squared fold ICs
  (pooled IC mean is exactly 0, fold means need not be); CI uses "1.95" as printed.

## (c) Joint IC with a known regime or arm mean

- No source states a joint result. The session's derivation: both estimators are AL with fixed
  ICs (Thm 6 / Cor 3 for the learned rule), so stacking gives joint normality with covariance
  P0[IC IC^T]; a contrast's IC is the same linear combination.
- Caveats: the contrast's estimand is psi~_0n - psi_static; linearisation needs the fixed limit
  d1; each R1 must be o_P(n^-1/2); with estimated g the uncorrected D* is conservative for each
  variance but not guaranteed for a difference (session's inference); compute both ICs on the same
  fold assignment.
- Software precedent only: polle JSS Sec 5.1 and Sec 6 merge influence curves with
  lava::merge.estimate (with id= clustering in Sec 6).

## (d) More than two arms (polle JSS 2026 Sec 3.1 to 3.3)

- Argmax rule (Thm 3.1) by backward Q-functions; positivity D_{0,k}(H_k) = A a.s.
- Estimation for |A| > 2: DR Q-learning (Alg 3), regress the DR score Z_k for each a_k, then argmax;
  value search (Alg 2) also multi-arm. Blip and weighted classification are binary only.
- Ties: papers silent. polle 1.6.7 code: which.max over sorted actions, so ties go to the first
  sorted action; blip rules use strict "> 0", so zero blip gives the reference action.
- Sec 3.4 IF under a limiting policy d': Z_1(d', g0, Q0^{d'})(O) - theta0^{d'}; no multi-arm or
  exceptional-law discussion. DR score eq 9 quoted in the thread relay.

## (e) polle Algorithm 4 (cross-fitted DR value of a learned policy)

- Per fold m: d_m, g_m, Q^{d_m}_m trained on O \ O_m; scores Z_1 on O_m.
- theta = N^-1 sum over all pooled validation scores (folds weighted n_m/N, not 1/M);
  Sigma = N^-1 sum (Z - theta)^2, centred at the pooled theta; Wald SE sqrt(Sigma/N).

## (f) Value of the optimal rule

- JCI 7.2 last paragraph: with d1 = d0, (5), known g, and (1/J) sum_j R2(Q_nj, Q0) = o_P(n^-1/2),
  the CV-TMLE is CAN for the optimal value; efficient if Q_{d0} = Q_{0 d0}. R2 per fold by Lemma 1
  (moment condition (6), Table 1 rates). No guarantee at exceptional laws.
- AoS 2016 (single time point, binary A): Thm 1, Psi pathwise differentiable iff (3); online
  one-step estimator (Sec 5.1, eq 5) with sigma-weighted average; Thm 2 conditions C1 to C5 give
  Wald CIs valid at exceptional laws; Cor 3 RAL and efficient iff (3); Thm 4 one-sided lower bound
  without C5; Thm 5 covers Psi_{d_n}(P0) under C6, C7; Thm 8 margin condition bounds C5.
- Sec 5.1 warning: averaging two swapped sample-split estimators fails under non-regularity; it
  concerns Psi(P0) at exceptional laws, not the fold-average target.

## (g) Rule learners (IJB 2016 Sec 4.1 to 4.3; DR versions in App A)

- 4.1 blip losses: D2(g) = A2(1)(2A1(1) - 1)/g_A(1) Y (eq 7), L_{2,g} weighted by A2(0)/g_A(0)
  (eq 9); D1(g) (eq 10); L_{1,dA(1),g} (eq 12); squared-error Example 1; Thm 3 risk minimisers.
- 4.2 mean-performance losses (eq 15) and Thm 4 dissimilarities.
- 4.3 weighted classification with K_{2,g}, K_{1,dA(1),g}, Z(x) = I(x >= 0); Thm 5 equivalence to
  4.2 up to rule-free constants when g = g0; convex surrogates (log loss, hinge) valid if
  0 < E|K| < inf (App B Thm 6).

## (j) Learned rule at A with static Z = z

- No named estimand or theorem. Supported: JCI Sec 2's class D contains constant components, and
  Thms 5 and 6 hold for any rule estimator into D with a fixed limit, so the CV-TMLE of the
  (learned, static) pair uses the same H1, H2 with I(A(.) = z); positivity at z.
- IJB Sec 4: first-time-point losses learn the optimal rule under a fixed, possibly suboptimal,
  later rule; the target is the V-optimal A rule given Z = z, not the jointly optimal pair.
- Earlier Z = z: the A rule is I(Qbar20(z, V_z(1)) > 0) (JCI Thm 1), loss IJB eq 9 at a(0) = z.
- polle DR score mixes a static stage action with later rules (Sec 3.3).
