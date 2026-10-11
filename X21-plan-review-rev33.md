# X21 plan review, rev3.1 to rev3.3 (focused re-review)

Reviewer: opus, 2026-10-07. Scope: the Rev3.1, Rev3.2 and Rev3.3 changes of `X21-plan.md`, the
three "Orchestrator decisions" blocks at its end, and their consistency with the unchanged
sections. The repo was read at `origin/main` `5149315d`: `estimators/composite.py:428-565`,
`estimators/drtmle.py:425-460, 1245-1270`, `estimators/reduced.py` (module docstring, families),
`estimators/_nuisance.py:1130-1295`, `docs/roadmap.md` F21 (l. 1228-1258),
`docs/technical-reference/dr-tmle/targeting.md:158-228`, `tests/discrete_law_composite.py`,
`tests/discrete_law_mar.py`, `tests/studies/evidence/{registry,inference,properties,property_verdicts}.py`
and `tests/unit/_capability_sweep_support.py`. The drtmle source was read in `_x21_src/`
(`adaptive_iptw.R:120-300`, `fluctuate.R:93-131`, `estimate.R:1053-1200`). WP302 was read in
`_x21_src/wp302.txt` (Theorem 1, pp. 5-6).

Review probes (not evidence), both under 4 GB and a few minutes:

- `_x21_rev33_review_probe.py`, log `_x21_rev33_review_probe.log`. Part A: PD truths, curve SDs
  and separations by Gauss-Legendre quadrature split at `W1 = 0` (independent of the planner's
  trapezoid grid). Part B: the PD population remainder under the declared scaled-logit
  perturbation and under a smooth level-set-breaking offset, at n from 2e3 to 2e7. Part C: the
  first-order influence curve of the targeted IPTW when `g` is a fitted parametric GLM. Part D: a
  Monte Carlo check of Part C on PD (n = 2,000, R = 400 per learner). Part E: the cross-fitted
  cluster gaps of design item 5 for MA and CN.
- `_x21_rev33_band_probe.py`, log `_x21_rev33_band_probe.log`: the pass probability of a
  perfectly calibrated positive cell under the shipped calibration rule, at R = 800, 1,600 and
  2,400.

## Verdict

**Not ready for implementation.** Two new blockers, four majors and nine minors.

The rev3.1 remediation is correct for 15 of the 18 rev3 findings, and the other 3 are resolved
in substance with residual text faults. The rev3.3 reduction argument is sound for
AdaptiveIPTW: the product of three out-of-fold factor fits is an out-of-fold estimate of
`P(C_a = 1 | W)` on `O'_a`, which is what S5 takes. The truths, separations and scaled-logit
remainders reproduce.

The two blockers are both in the study and the contract, and neither was visible in the
earlier reviews:

1. At R = 800, a perfectly calibrated positive calibration cell passes the shipped rule with
   probability 0.16. Fourteen planned positive cells use R = 800.
2. When a key's outcome regression is not a function of its mechanism (`Q_k != Qr_k`, which is
   the normal case for regime keys), the Theorem 1 curve is not the influence curve under a
   fitted `g`. With a parametric `g` the reported SE is conservative: the PD stochastic-regime
   key has a predicted SE ratio of 1.24 (Monte Carlo 1.22 to 1.32, coverage 0.99), so its
   positive cell fails by construction. With a level-set-breaking `g` at an `n^(-1/3)` rate,
   the remainder is first order and grows like `n^(1/6)`. The contract's C3 gloss, quoted from
   WP302 p. 6, is false in this case.

## 1. Prior findings (X21-plan-review-rev3.md)

| # | rev3 finding | rev3.1-rev3.3 fix | status |
| --- | --- | --- | --- |
| 1 | blocker: missing-treatment gate | `"adaptive_iptw"` joins the method tuple; rev3.3 exempts it from the `cross_fit` branch; R20 branch for a known mechanism; R17 for cross-fitted regimes; E2 edits F21 | **resolved in mechanism, not in text.** The gate design is right. The F21 edit states wrong reasons (new major N3), R17 cites F21 for a case F21 will not cover (N4), the shared `_message` preamble misdescribes AdaptiveIPTW (n2), and several sections still describe the rev3.1 in-sample limit (N6) |
| 2 | major: CN cubic basis | degree-5 basis on `logit(pi)`, degree 2 for `ey0`; sizing at the declared learner's limit; 3.4 sentence corrected | resolved. Item 5 cluster gap for CN passes at n = 2,000 (gap / 5 SD = 1.34), but see N5 on the definition of "fold-to-fold SD" |
| 3 | major: regime estimand names | `("ey_regime", "ate_regime")`, unfiltered; `rr`, `or` and the regime range rule dropped; cell names fixed | resolved |
| 4 | major: Q15 not folded | recode table, D2a probe, metric, threshold, action on a miss, rebuilt-curve SEs | resolved. Residual minor n6 (no C2 fixture for the S11 and cross-fitted MA pairings; `family` implicit on two rows; no Python-R check in D4) |
| 5 | major: Q16 cell and `par`/`paf` | law RM, CN joint fit, scalar-joint bit-identity test | resolved for missing outcomes. A regime with a missing treatment has no cell (n5) |
| 6 | major: stochastic regime | S11, W16, M17, M18, cell, transformed-outcome pairing | resolved as a design. Its calibration cell fails by construction (N2) |
| 7 | major: W14/W15 blind to a wrong mechanism | (a) round-0 mechanism row by row, (b) independent numpy fixed point, static variant `[Static(0), Static(1)]`, M16 on the joint stack | resolved (section 4) |
| 8 | minor: grid floor | grid {2,000, 3,000} with the stated reason | resolved |
| 9 | minor: undirected number, `Static(0)` bias | 0.530 and 0.504 in `_x21_rev31_design_probe.log`; rev3.2 states the `never` displacement under `rate_scaled` | resolved |
| 10 | minor: complete-data `ey_obs` | S10 key only when `data.has_missing_outcome`; W15 pins the closed form | resolved |
| 11 | minor: route by class name | route by the evaluated density; both edge cases pinned | resolved |
| 12 | minor: R2b and R3 wording | both name arm means, regime means and the natural-course mean | resolved |
| 13 | minor: W15 support | 18 points; the `Q_0 = 0.20` pair excluded (checked against `discrete_law_mar.Q`) | resolved |
| 14 | minor: Q17 pin coverage | every branch and field; S10 bound named | resolved |
| 15 | minor: `KINDS` | four AdaptiveIPTW kinds | partly resolved. Main's `KINDS` lists composite TMLE and DRTMLE kinds separately; the plan adds no composite AdaptiveIPTW kind (n4) |
| 16 | minor: natural-course route | `"missing_outcome"` for the scalar fit; A1 dispositions | resolved |
| 17 | minor: stale text | header, Q1 and row 16 fixed | resolved for those rows. Rev3.3 introduced new stale text (N6) |
| 18 | minor: no missing-`A` cell | law C corrected; law MA with `insample_missing_treatment` | resolved. The cross-fitted MA cell added in rev3.3 fails its own design gate (N5) |

## 2. Confirmed without change

| item | check | result |
| --- | --- | --- |
| rev3.3 reduction | out-of-fold composite on `O'_a = (W, C_a, C_a Y)`, `C_a = Delta_A Delta 1{A = a}` | sound. `fit_nuisances` fits `P(Delta_A = 1 \| W)` with `cross_fit_predictions` on every row, `P(A = a \| Delta_A = 1, W)` on recorded rows, and `pi` on the same rows (`_nuisance.py:1137-1146, 1271-1292`). Each is a fixed function of `W` given the fold complement, so their product (and the `composite_bounds` clip, a fixed map) is an out-of-fold `g_n` for the binary indicator. Term [A] of S5 needs only that. Term [B] and (E) act on the one-scalar reduced regression, not on the primary nuisances ("Composition with a fixed map transports brackets exactly", `targeting.md`). (S) is inherited and stated. A missing treatment adds a factor and changes nothing structural relative to the missing-outcome case |
| Q19 main factorization | `g_{c,a} = P(Delta_A = 1 \| W) P(A = a \| Delta_A = 1, W) pi(a, W) = g(a \| W) pi_A(a, W) pi(a, W)` | correct, and it matches the `discrete_law_composite` docstring. A known `g(a \| W)` replaces the middle factor only if `Delta_A` is independent of `A` given `W`. One sub-claim is wrong (n1) |
| PD truths | quadrature, independent nodes | `E Y(never) = 0.500000`, `E Y(1) = 0.536965`, `E Y(d) = 0.601005`, `E Y(s) = 0.562007` (plan 0.562006, grid rounding). Curve SDs 0.7481, 0.8033, 0.8045, 0.7925 |
| PD separations | MC SE = larger SD / `sqrt(nR)` | reproduced: 159, 101, 99, 39 and 61 at n = 2,000 |
| RM and CN truths | exact sums on `discrete_law_mar` | RM `E Y(d) = 0.390`, `E Y(s) = 0.428`, `ate_regime[s] = 0.038`, composite `g_d = (0.15, 0.36, 0.20)`. CN `0.494`, `0.380`, `0.114`, `0.230769`. RM `d`-`never` separation 14.3 MC SE |
| scaled-logit algebra | `logit g1_n = (1 + eps) logit g1` | for a binary treatment `logit g0_n = (1 + eps) logit g0`, so `logit g_d,n = (1 + eps) logit g_d` for every rule. At the population level each key's perturbed mechanism is a monotone function of its true one, so `Qr_{0,g_n} = Qr_0` |
| scaled-logit remainders | population fixed point, cubic basis | `never` -0.0009, `d` +0.0063, `s` +0.0012 SD at n = 2,000; +0.0064 for `d` at 3,000. "At most 0.006 SD" holds on the grid. The `d` term grows slowly with n (+0.019 at 2e7) because the basis error times the perturbation is first order with a small constant. It is not tuned to pass on that count, but see N2 |
| item 1 values | displacement | consistent with the planner's log (2.08, 1.98, 3.31, 1.03/1.11, 0.47/0.52) |
| budget arithmetic | 20,000 fits x 0.3-1.5 s plus 18,600 calls x 0.5-2 s | 1.7-8.3 plus 2.6-10.3, so "4 to 19 CPU-hours" is right for the plan as written. N1 changes it |
| drtmle recode | `adaptive_iptw.R:161-168, 286-296`; `fluctuateG` response `A == a & DeltaA == 1 & DeltaY == 1`; `estimateQrn` GLM path | the recodes estimate the same quantities. `family = binomial()` must be explicit wherever `Y` holds `NA` (default becomes gaussian, `adaptive_iptw.R:109`). `a_0` and the separate `Static(0)` call are right |
| S11 gaussian pairing | `Y' = g*(a \| W) Y`, `family = gaussian()`, one call per arm | the same quantity. drtmle's arm mean is `mean(1{A = a} DeltaY Y'/gn*)`, its `Qr` is the least-squares GLM of `Y'` on the basis among `A = a, DeltaY = 1`, and `fluctuateG` tilts on `1{A = a}` along `Qr/gn` whatever the family. The sum over arms is `E Y(s)`. drtmle reports per-arm covariances only, so the regime SE must come from the rebuilt stacked curves, as the plan says |
| W14-W17 vs M13-M19 | which assertion fails | every mutation fails at least one assertion with an independent expected value: M13/M14/M17 fail (b) and (c); M15 fails (a), (b) and the `Static(0)` bit-identity; M16 fails (a) and (b) on the joint stack; M18 fails (b), because `s` differs within each tie pair and `Qr'` then differs on every point, not only the tied ones; M19 fails W17 (a) and (b). Each (b) is the test's own numpy fixed point, independent of shipped code |

## 3. Findings

| # | severity | plan location | finding | evidence | remediation |
| --- | --- | --- | --- | --- | --- |
| N1 | **blocker** | 3.5 design item 4 (l. 833-835); cells table (l. 757, 765-770); budget (l. 892-912) | **The R = 800 positive calibration cells cannot pass.** The shipped rule (`calibration_verdicts`, `property_verdicts.py:903-960`) requires the 99% bootstrap-percentile interval of the SE ratio to lie inside [0.93, 1.07] (`Interval.within`, `inference.py:38-40`; `Margins.confidence_level = 0.99`). At R = 800 that interval has a half-width of about 0.064, so the point ratio must fall within ±0.006 of 1.0. Item 4 checks only that the half-width fits inside the band, which is necessary but gives no pass probability. Fourteen positive cells use R = 800: `three_arm`, `composite_l1`, `composite_l3`, `composite_l1_crossfit`, `weighted`, `clustered`, `stratified`, `rate_reduced`, `regime`, `stochastic_regime`, `natural_course`, `insample_regime_missing`, `insample_missing_treatment` and `missing_treatment_crossfit`, plus their one-step twins. No shipped study has an `interval_calibration` cell below R = 1,600 (committed `properties.csv` files) | band probe: a perfectly calibrated cell passes the SE band with probability 0.18 and both bands with **0.16** at R = 800; 0.80 at 1,600; 0.95 at 2,400 | Before D1, replace item 4 with the pass probability of each positive cell at its declared R and at its **predicted** SE ratio and coverage (N2), with a declared floor (for example 0.90). This is the brief's power-cell rule applied to equivalence cells. It sets R, not the margins, and it happens before declaration. At a ratio of 1.0 the floor 0.95 needs R of about 2,400. Re-estimate the budget: the rev3.x cells alone go from about 4,000 fits and 8,800 R calls to about 12,000 and 26,400, roughly 7 to 32 CPU-hours for that share. Raising the rev2 R = 800 cells adds more. The orchestrator decides between the larger R and routing those cells to descriptive reporting before D3 |
| N2 | **blocker** (orchestrator decision) | 1.2 C3 gloss (l. 149) and objection search (l. 150); 3.5 PD law (l. 741), scope text (l. 779-781), flexible reading (l. 787-789), design test (l. 793-873) | **The Theorem 1 curve is not the influence curve when `Q_k != Qr_k` and `g_n - g_0` is not a function of `g_0`.** WP302 defines `Qr_{0,n} = E_0(Y \| A = 1, g_0(W), g_n(W))` and says the second C3 term needs only an `o(n^(-1/4))` rate (p. 6). The plan quotes that gloss. It is false: for any `g_n` whose error has a component that is not `g_0`-measurable, `(g_0, g_n)` resolves more of `W` than `g_0` does, so `Qr_{0,n} - Qr_0` tends to `Q_0 - Qr_0`, not to zero. The remainder is then `P_0[(Q_0 - Qr_0)(g_0 - g_n)/g_n]`, which is first order. Two consequences. (a) A fitted parametric `g` (the PD `correct` GLM, and `rate_scaled`, which scales that fitted GLM): the IC is the Theorem 1 curve minus its projection on the GLM scores, `IC = IC_Th1 - c' I^-1 X (A - g1)`, `c = E[(Q_k - Qr_k) (d g_k/d beta)/g_k]`. The reported SE is conservative. (b) A level-set-breaking `g` at an `n^(-1/3)` rate: a bias that grows like `n^(1/6)`. The scaled-logit claim "each key's perturbed mechanism stays a function of its true one" holds for the population perturbation only; the declared learner applies it to a fitted GLM, whose own sampling error breaks the level sets. The rev3.2 withdrawal of the directed offset (S11 remainder -1.84 SD at 2,000 and -2.03 at 3,000, growing) recorded case (b) as "history of the PD perturbation", not as a property of the estimator | probe Part C (reported/true SD, correct GLM): PD `ey_regime[d]` 1.019, `ey_regime[s]` **1.238**, `ate_regime[s]` **1.262**, `ate_regime[d]` 1.020, `never` 1.000; law P arm keys 1.000 (sanity: `Q_0 = Qr_0` there), law P `d` 1.054, `s` 1.143; the same at Qr-basis degree 9, so not a basis artifact. Part D (Monte Carlo, n = 2,000, R = 400): `correct` `s` mean SE / SD 1.222, coverage 0.990; `rate_scaled` `s` 1.320, coverage 0.988; `rate_scaled` `d` 1.076. Part B (smooth offset `eps (1 + W2)`, `sqrt(n) R / SD`): `d` -0.25, -0.28, -0.44, -0.67, -0.98, -1.43 at n = 2e3, 3e3, 2e4, 2e5, 2e6, 2e7; `s` -0.05 to -0.56 | Orchestrator decision, then a plan revision before D1. (i) Contract: replace the C3 gloss with the condition that holds: the Theorem 1 curve is the influence curve when `Q_k = Qr_k`, or when the part of `g_n - g_0` that is not `g_0`-measurable is `o_P(n^(-1/2))`. Under a correct parametric `g` the reported SE is conservative by the projection above. Record the gloss as a second WP302 defect beside the sign, with this computation, in the objection-search row. The steps S9-S11 still qualify, because the defect is in the base result's gloss, not in the reductions. Drop "no proven `o(n^(-1/4))` rate" as the declared reading of the flexible cell. (ii) Design test: add an item that computes the predicted SE ratio by the Part C formula for every positive cell whose `g` learner is a fitted parametric model (P, M, WT, CL, ST, PD), and feed it into the N1 pass probability. Law M `rate_reduced` and `three_arm` (`Q_0 != Qr_0` by design) must be computed. (iii) Route before D3 every key whose predicted ratio leaves [0.93, 1.07]: the PD `stochastic_regime` cell at least, with the declared reading "the Theorem 1 curve is conservative under a fitted parametric mechanism when `Q_k != Qr_k`". Do not switch the PD learner to an oracle to avoid the effect. (iv) Disclose on the method-evidence page that PD's scaled-logit perturbation cannot exercise case (b). Consider a reporting control cell under the smooth offset, where the predicted bias is known in advance. Paired equivalence is unaffected, because drtmle reports the same curve |
| N3 | major | 2.2 Q21 (l. 342-344), 2.2 (l. 305-307), E2 (l. 1003-1011), Q14 (l. 1039), Q21 row (l. 1046), Rev3.3 table (l. 16) | **The narrowed F21 records wrong reasons, and the plan contradicts itself about DRTMLE.** (a) The S5 argument covers DRTMLE's `gr` families. `targeting.md` states the reductions "have fixed dimension: one scalar for the default construction and two for the bivariate reduced probability", and `reduced.py` lists `qr`, `gr1` and `gr2`. DRTMLE's recorded reason for refusing `delta=` with `cross_fit=True` is different: "the published missing-outcome DR-TMLE theorem uses Donsker conditions and does not establish its cross-validated extension" (`drtmle.py:1259-1264`). Its missing-outcome construction is the Díaz-van der Laan five-regression state (`fit_missing_outcome_reduced`), which S5 does not address. (b) TMLE's cross-fitting is not an S5 matter. TMLE has shipped CV-TMLE missing-outcome contracts (`cv-tmle.md`); a cross-fitted TMLE composite with a missing treatment is refused because no contract is written, not because "its outcome regression lies outside S5". (c) 2.2 l. 305-307 says "the same S3 x S5 argument would lift DRTMLE's refusal", E2's last bullet asks the orchestrator to triage exactly that, and Q21 and E2's first bullet say F21's reason applies to DRTMLE and not to X21 | code and docs read | Rewrite the F21 edit: keep the TMLE and DRTMLE hard stops with their actual reasons (DRTMLE: the missing-outcome theorem has no cross-validated extension, as `drtmle.py` states; TMLE: no CV-TMLE composite contract is written for a missing treatment). State that AdaptiveIPTW is outside the stop because its only reduced regression is the `qr` family on the reduced binary data, under S5. Move the "the reduction may also apply to DRTMLE and TMLE" note into one triage sentence for the orchestrator. Make 2.2, Q14 and Q21 say the same |
| N4 | major (orchestrator decision) | R17 (l. 449), 2.1 (l. 270-271), 2.8 (l. 531-532), 1.1 (l. 128), E2 (l. 1008-1009) | **R17 is inconsistent with F21 as narrowed.** (a) A cross-fitted regime with a missing treatment and complete outcomes: rev3.3 extends R17 to it and cites F21, but E2 removes AdaptiveIPTW from F21's missing-treatment stop, and F21's regime sentence covers only "cross-fitted with missing outcomes". So R17 cites F21 for a case F21 will not state, except through E2's own new sentence, which cites R17 back. (b) The regime keys reduce exactly as the arm keys do. An S9 key is Theorem 1 on `(W, C_r, C_r Y)` with `g_r = sum_a g_c(a \| W) values[:, a, r]`, a fixed map of out-of-fold factor fits. An S11 key is a set of arm keys with a transformed outcome. F21's regime sentence is a TMLE statement ("Each target needs its own source audit and contract"), and 2.8 is that audit for AdaptiveIPTW. The argument the orchestrator accepted for a missing treatment covers cross-fitted regimes with missing data on the same terms | F21 text on main; 2.8 table | Decide. (i) Lift R17 under the Q21 argument, with a cross-fitted RM twin on the RM draws (as MA has), sized by the design test, and extend W17 with a regime key. (ii) Or keep R17 with a reason that does not cite F21 for the missing-treatment case, for example "no registered cell measures a cross-fitted regime with missing data". Either way, remove E2's self-referential sentence |
| N5 | major | 3.5 MA law (l. 744), design item 5 (l. 836-839), sizing table (l. 864), planning values (l. 866) | **The cross-fitted MA cell fails design item 5 at both grid sizes, and item 5 is undefined.** Arm 1 of `TWO` has composites 0.1406 (W = 1) and 0.125 (W = 2): a logit gap of 0.136. With saturated factor fits over 10 folds, the fold-to-fold SD of those cells' fitted logits is about 0.047 at n = 2,000 and 0.039 at 3,000, so the gap is 0.58 and 0.71 of 5 SD. So `N_MA = 2,000` cannot be set by the plan's own rule. The plan's sizing row ("items 2-5 set `N_MA`") has no probe behind it. "Fold-to-fold SD" is not defined: the across-fold SD within one draw (used here) and the across-draw sampling SD differ by about 2.8x, and under the second reading CN fails as well (about 0.5). The cross-fitted learner text says "a saturated logistic on the W cells for each of the three factors", but `TWO.pi` depends on `a` (for example 1/2 and 3/4 at W = 0), so the response factor needs the `(W, A)` cells | probe Part E: MA arm 0 1.35 and 1.69, arm 1 **0.58** and **0.71**; CN `pi` 1.34 and 1.65; CN `ey0` composite 1.93 and 2.48 (n = 2,000 and 3,000) | Define item 5's SD (the within-draw across-fold SD of the out-of-fold fitted logit, averaged over draws). Decide before D1: justify a smaller multiple from the size of the resulting `Qr` error (it enters the remainder only as a product with the `g` error), or change the law, or the size (about n = 6,000 for 5 SD). Do not pick the option after seeing a verdict. Fix the response-factor learner to the `(W, A)` cells |
| N6 | major | 1.1 (l. 130, 135-136), 1.2 S-row end (l. 147), 1.2 verdict list (l. 154-158), 1.3 (l. 175-181), 2.6 R20 (l. 453), 3.4 (l. 615-617, 643-644), E1 (l. 985-987) | **Rev3.3 left normative text that contradicts it.** (a) 1.2: "S3 with a missing treatment, S9 x S3 and S11 x S3 are in sample only". (b) 1.2 verdict rows: "S3 x S5 (missing outcome only)", and "the S3 x S5 row states that F21 keeps the cross-fitted missing-treatment ... forms refused"; E1 repeats "S3 x S5 for a missing outcome". (c) 1.3: "`adaptive_iptw` is in the in-sample path"; the composition list omits `missing_treatment_crossfit`, W17 and M19. (d) 1.1 l. 130 and 3.4 l. 617: "a known mechanism with `treatment_delta=` meets the shipped gate", while 2.6 and 3.4 l. 647 pin R20, an X21 branch with its own text. A test written from l. 617 contradicts the R20 test. (e) R20's message ends "from the data, in sample". (f) 3.4 l. 643-644: "no cross-fitted missing-treatment ... cell, because both are refused (F21)". (g) 1.1 l. 135-136: "the in-sample limit of blocker 1" | text | Sweep the plan once for "in sample", "F21", "missing treatment" and "shipped gate", and make each row match rev3.3. Add `missing_treatment_crossfit`, W17 and M19 to 1.3. Add "S3 x S5 with a missing treatment" to the verdict list and E1 |
| n1 | minor | 2.2 Q19 (l. 326-329), Q19 row (l. 1044) | The Q19 conclusion holds, but one premise is wrong. With a known `g`, `P(Delta_A = 1 \| A = a, W) = P(A = a, Delta_A = 1 \| W)/g(a \| W)` is identified. The point is that the known `g` then cancels: the composite is `P(A = a, Delta_A = 1 \| W) pi(a, W)` with or without it, so it stays fully estimated. S4's premise (`g_n = g_0`) cannot hold, and the known mechanism adds nothing. No new identification result is involved | algebra | Restate 2.2 and Q19: "a known `P(A = a \| W)` is not a factor of the composite and cancels from it, so S4 does not apply". The R20 message is accurate apart from its stale ending (N6 e) |
| n2 | minor | 2.6 "shipped" row (l. 454), 2.2 (l. 316) | `_message` (`composite.py:418-425`) prefixes every missing-treatment refusal with "A missing treatment is supported for arm means ... on in-sample TMLE and DRTMLE fits, and for regime means ... on in-sample TMLE fits". For an AdaptiveIPTW fit that sentence is false: it omits AdaptiveIPTW, and AdaptiveIPTW arm means are also supported cross-fitted. So "X21 adds no text" cannot hold | code read | Make the preamble method-aware (one sentence per method), keep the TMLE and DRTMLE text bit-identical, and pin both |
| n3 | minor | design item 6 (l. 840-846) | The 3-MC-SE gate is in the wrong unit. MC SE is the error of the R-replicate mean, so 3 MC SE is 0.106 per-replicate SD at R = 800, which no cell rule resolves. The calibration rule reads SE ratio and coverage only, with no bias term. The planned gaps pass a meaningful test: the smallest is RM `d`-`never` at 0.50 per-replicate SD, which coverage cannot resolve (about 0.92). The `d` key's necessity row resolves it, because its positive arm uses `bias_equivalent` (±0.25, half-width 0.091). PD `s`-`always` is 1.39 SD (coverage about 0.72) | probe Part A | State item 6 against the rule that resolves each gap: a gap of at least 0.34 per-replicate SD where a necessity row exists, and a coverage shift out of [0.92, 0.98] otherwise |
| n4 | minor | 2.7 (l. 497-500), 3.4 (l. 655-657), B3 | Main's `KINDS` lists composite fits as their own kinds (for example "A composite TMLE at two arms with a missing treatment", "An observational missing-outcome DR-TMLE at two arms: the composite route"). The plan adds no composite AdaptiveIPTW kind, though the route, the `missing_data` record and the readers differ | `_capability_sweep_support.py` | Add AdaptiveIPTW kinds for missing outcome (composite), missing treatment in sample and cross-fitted, and a regime with missing outcomes |
| n5 | minor | 3.5 cells; 1.3 | A regime with a missing treatment (S9 x S3 and S11 x S3 with `Delta_A`, in sample) is supported but has no truth cell. RM has missing outcomes only. The Q16 decision requires study evidence for each supported composition | Q16 decision text | Add a known rule on `TWO`'s three `W` cells to the in-sample MA fit (one law may serve two cells), with its exact truth and the item 5 check. Or record the gap |
| n6 | minor | 3.5 recode table (l. 710, 712), W9 (l. 568), D2a (l. 967-970) | The gate is said to run "in two places", C2 and D2a, but W9 has no fixture for the S11 gaussian call or for the `cvFolds = 10` MA call. `family = binomial()` is implicit ("as the W9 fixture") on the CN `ey0` and MA rows, where `Y` holds `NA`. D4 re-checks no Python-R `Qr` difference after the 20 D2a draws | text | Add the two fixtures. State `family` on every row. Record the Python-R `Qr` metric on every D4 replicate, and declare what a replicate above 1e-8 means |
| n7 | minor | W17 (l. 576) | "The W6 support ... with two fixed folds" is underspecified. With population weights on support points, a fold that lacks a cell leaves a saturated factor fit undefined. The text also does not say whether `composite_bounds` applies to the product | text | Use a realized exact frame (for example `TWO.frame()`, N = 2,048) with a fixed row split in which each fold holds every cell. State the clip |
| n8 | minor | 3.5 l. 771, sizing table | Necessity rows: CN `ey0` passes item 1 (displacement 1.19 at n = 2,000) and PD `never` passes (3.05), but neither gets a row. Rule 1 says only that a failing key gets none. RM S11 has no row, so S11 x S3 has no necessity evidence. That is acceptable, because PD carries S11 necessity, but it is unstated | planner log | State the rule: rows only for the new key kinds; arm keys are covered by the rev2 rows. Name RM S11's gap in the scope text |
| n9 | minor | 3.4, B3, E1 | "R3-R20" spans deleted ids (R5-R7, R18) | 2.6 table | List the ids |

## 4. Answers to the specific questions

**Q19.** The factorization is right, and the refusal is right. The stated reason is not: the
missing quantity is not unidentified once `g` is known. The known `g` cancels from the composite
(n1).

**Q21 and rev3.3.** The reduction is sound for AdaptiveIPTW (section 2). Its standing is S5's
standing: "supported, not shown", with (S) open. The claim that it does not cover DRTMLE
"because of `gr`" is wrong. S5 covers `gr1` and `gr2`, and DRTMLE's real reason is its
missing-outcome theorem. The claim about TMLE is a category error, because TMLE's cross-fitting
rests on CV-TMLE, not S5. The narrowed F21 must state the actual reasons (N3).

**R17 against F21.** It is consistent with F21's current regime sentence for missing outcomes
only. It is inconsistent for a missing treatment after E2. On the substance, the argument
accepted for a missing treatment covers regimes on the same terms (N4).

**Law PD.** The truths and separations reproduce. The scaled-logit remainders are at most
0.0064 SD on the grid, and the algebra holds at the population level. It is a legitimate
calibration and necessity instrument only if N2 is disclosed. The fitted GLM breaks the level
sets at `O(n^(-1/2))`. That makes the S11 SE conservative by about 24%, so the
`stochastic_regime` cell fails. The withdrawn offset showed a genuine first-order failure of the
estimator, not a design defect.

**Sizes.** `N_PD = 2,000`, `N_CN = 2,000` and `N_RM = 3,000` follow from items 1-3 and 6.
`N_MA = 2,000` does not follow from item 5 (N5). Every R = 800 cell is under-sized for its pass
rule (N1).

**Cross-fitted MA cell.** Calibration only is acceptable as evidence for S3 (missing `A`)
x S5. It cannot detect M19, because full-sample and out-of-fold factor fits are asymptotically
equivalent, and W17 carries that. It fails its own item 5 as planned (N5).

**Budget.** The arithmetic is right. N1 roughly triples the rev3.x share.

**Witnesses.** W14-W17 each assert an independently computed expected value. Each of M13-M19
fails at least one of them (section 2).

**R pairing.** The recode table, `a_0`, the `Static(0)` call, the gaussian S11 pairing and
`cvFolds = 10` for MA are right. The S11 pairing estimates the same quantity. The 1e-8 D2a gate
is well defined, with the gaps of n6. Pairing does not detect N2, because drtmle reports the same
Theorem 1 curve.

## 5. Summary for the orchestrator

- N1 (blocker): at R = 800 a perfectly calibrated positive cell passes with probability 0.16.
  Size R by the pass probability (about 2,400), or route those cells to descriptive reporting,
  before D3.
- N2 (blocker, decision): the Theorem 1 curve is conservative under a fitted parametric `g`, and
  biased under a slow level-set-breaking `g`, whenever `Q_k != Qr_k`. The PD S11 cell will fail
  (predicted SE ratio 1.24). Correct the C3 gloss, compute the predicted ratio per cell, and route
  the affected cells before D3.
- N3 and N4 (decisions): rewrite the F21 edit with the actual reasons, and decide whether R17
  stays.
- N5 and N6, and the minors, are plan edits.
