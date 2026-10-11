# X21 plan: adaptive-propensity IPTW (rev 3.3)

## Rev3.3: cross-fitted missing treatment supported (2026-10-07)

This revision applies "Orchestrator decision (rev3.2 question, 2026-10-07)" at the end of this
file. The Q21 argument of 2.2 covers a missing treatment: each key reduces to binary-treatment
data `O'_a = (W, C_a, C_a Y)` with `C_a = Delta_A Delta 1{A = a}`, and the only reduced
regression is the `qr` family that S5 covers.

| change | where |
| --- | --- |
| a cross-fitted fit with `treatment_delta=` is supported. R18 is deleted (the id is not reused). `missing_treatment_refusal`'s `cross_fit` branch skips `"adaptive_iptw"`; TMLE and DRTMLE still meet it unchanged | 1.1, 1.4, 2.1, 2.2, 2.6, 2.8 |
| R17 now covers a cross-fitted regime with any missing data (outcome or treatment), so regimes stay in sample, as F21's regime listing records | 2.6, 2.8 |
| witness W17 (two-fold composite with a missing `A`: the fold-local composite equals the product of out-of-fold factor fits, and an independent expected value) and mutation M19 (full-sample factor fits in the cross-fitted composite) | 3.2, 3.3 |
| cell `interval_calibration/missing_treatment_crossfit` on law MA, sharing the MA draws, with fitted saturated factor learners, paired with drtmle `cvFolds` under the D2a gate, sized by design items 2-5 | 3.5 |
| E2 narrows F21's missing-treatment hard stop to the estimators the argument does not cover: TMLE and DRTMLE, whose outcome regression (and DRTMLE's `gr` reduced regression) lie outside S5 | E2, Q21 |
| budget: about 20,000 Python fits and 18,600 R calls, an estimated 4 to 19 CPU-hours | 3.5 |

## Rev3.2: rev3.1 questions answered (2026-10-07)

This revision applies "Orchestrator decisions (rev3.1 questions, 2026-10-07)" at the end of this
file. Sizing probe (not evidence): `_x21_rev32_design_probe.py`, log `_x21_rev32_design_probe.log`.

| item | decision | change | where |
| --- | --- | --- | --- |
| Q18 | keep regime and natural-course keys under weights, clusters and strata | supported. The evidence page states "witness-covered, no dedicated cell" for each | Q18, 3.4, E1 |
| Q19 | admit a known mechanism with a missing treatment if no new result is needed | the argument shows that a new identification result **is** needed: the composite mechanism needs `P(A = a \| Delta_A = 1, W)`, and a known `P(A = a \| W)` equals it only if recording is independent of `A` given `W`, which the composite contract does not assume. The refusal stays, now as an explicit `adaptive_iptw` gate branch (R20) that states the missing result | 1.1, 2.2, 2.6, 3.4, Q19 |
| Q20 | pair the stochastic-regime keys by a transformed outcome | one drtmle call per S11 arm key, `Y' = g*(a \| W) Y`, `family = gaussian()`, under the same 1e-8 nuisance gate | 1.4, 3.5, budget, Q20 |
| Q21 | keep cross-fitted missing-outcome arm and natural-course keys unless F21's reason applies | the argument shows that F21's DRTMLE reason does not apply: X21 has no outcome regression and one reduced regression, the `qr` family that S5 covers, and its fold-local composite mechanism is an out-of-fold estimate of `P(C_a = 1 \| W)` on the reduced data. The argument also reaches the missing-treatment case, which stays refused only because F21 records it for every estimator (flagged) | 2.2, Q21 |
| law P blind spot | each regime truth must differ from the static arms and the other regimes by at least 3 Monte Carlo SE | law PD gets an effect-modified outcome, `logit Q(a, W) = -W1 + 2 W1 W2 + a (0.2 + W1)`, and the stochastic regime becomes `s(1 \| W) = expit(W1)`. The separations are 39 to 159 MC SE at n = 2,000. New design item 6 asserts at least 3 for PD and RM | 3.4, 3.5 |
| new finding (probe) | n/a | the rev3.1 directed offset fails design item 2 on PD: targeted remainder -0.28 SD for the `never` key and -1.84 SD for the S11 key, because the offset moves each arm key's mechanism off its own level sets. Rev3.2 replaces it with the scaled-logit perturbation `logit g1_n = (1 + 2 n^(-1/3)) logit g1`, which gives `logit g_k,n = (1 + eps) logit g_k` for every key of a binary treatment. Remainders are at most 0.006 SD, and every necessity key has a displacement of at least 1.98 | 3.5 |
| budget | re-estimate | about 19,200 Python fits and 17,800 R calls, an estimated 4 to 18 CPU-hours | 3.5 |

## Rev3.1: rev3 review remediated (2026-10-07)

This revision applies `X21-plan-review-rev3.md` (1 blocker, 6 majors, 11 minors) under the
"Orchestrator decisions (rev3 review, 2026-10-07)" at the end of this file. Sizing probes (not
evidence): `_x21_rev3_review_probe.py`/`.log` (the review's) and `_x21_rev31_design_probe.py`/`.log`
(new: the undirected PD record, the stochastic regime, the CN `ey0` key, and the RM cell).

| # | severity | finding | fix | where |
| --- | --- | --- | --- | --- |
| 1 | blocker | the missing-treatment gate refuses every `adaptive_iptw` fit, and F21 records cross-fitted missing-treatment fits and cross-fitted regimes with missing outcomes as open | decision: in sample only. `"adaptive_iptw"` joins the method tuple of `missing_treatment_refusal` (`composite.py:465`), so in-sample fits pass and the shipped F21 branch refuses `cross_fit=True` with `treatment_delta=` (R18, which already names `cross_fit=False`). New R17 refuses a cross-fitted regime with missing outcomes, citing F21. W6, W14 and W16 composite variants run in sample. E2 edits F21 to name AdaptiveIPTW and moves the DRTMLE note from F5 to F21 | 1.1, 1.4, 2.2, 2.6, 2.8, 3.2, 3.4, E2, Q14, Q19, Q21 |
| 2 | major | the CN cubic `Qr` basis cannot reach `Qr_0` on six values, so the remainder is first order and item 2 fails at every size | CN uses an unpenalized logistic basis of degree 5 in `logit(pi)` (saturated), and R gets the same `glm_Qr` formula. The `ey0` key uses degree 2 (three values). Sizing uses the curve SD at the declared learner's limit (0.772, equal to the EIF SD because the basis is saturated). The population remainder is exactly zero, so the cell measures calibration and necessity, not C3. The 3.4 blind-spot sentence is corrected | 3.4, 3.5 (law CN, design test), Q7 |
| 3 | major | the regime axis has only `ey_regime` and `ate_regime`; "filtered to the mean group" is empty, and regime `rr`/`or` do not exist | default and `"all"` on the regime axis are `("ey_regime", "ate_regime")`, unfiltered. `rr`, `or` and the per-regime range rule are dropped from S9. Cell estimands, `available_methods` and the B3 doctest scope use the regime names | 2.1, 2.8, 3.5, B3 |
| 4 | major | Q15 not folded into the body, and its 1e-8 check cannot run in the design test | Q15 folded: the regime, natural-course and RM cells pair with `drtmle::adaptive_iptw` by the binary recode, MA by the standard composite call. Full runner details are in 3.5 "Recode pairing". The 1e-8 nuisance check runs in the C2 recode fixtures and in a pre-declaration R probe (new step D2a), not in the design test. Metric, threshold and the action on a miss are fixed. The SEs of `ate_regime`, `par` and `paf` come from curves the runner rebuilds, declared as a runner computation | 1.4, 3.2 W9, 3.5, budget, C2, D2a, Q15 |
| 5 | major | the Q16 cell is unspecified, and `par`/`paf` with `delta=` have no cell | new law RM (l1, `d(W) = 1{W != 0}`, quadratic basis, in sample) with cell `insample_regime_missing`. CN becomes a joint fit (`ey_obs`, `ey0`, `par`, `paf`), so S10 x S2 has a cell. A unit test pins the `ey_obs` key bit-identical between the scalar and joint fits | 1.3, 3.2 W15, 3.5, D1, budget, Q16 |
| 6 | major | R2b states a false reason for a known stochastic regime | decision: supported as new step **S11** (arm keys with outcome `g*(a \| W) Y`). Witness W16, mutations M17 and M18, cell `interval_calibration/stochastic_regime` (shares the PD fits). The stochastic regime is also an entry of the RM fit (S11 x S3, in sample). R2b no longer lists stochastic entries | 1.1, 1.2, 2.1, 2.6, 2.8, 3.2, 3.3, 3.5 |
| 7 | major | the W14/W15 identities hold for any `g`, so they cannot see a wrong mechanism | W14, W15 and W16 assert an independent expected value (the test's own numpy fixed point from its own `g~`/`pi~` and a saturated `Qr`, to 1e-10 on `psi` and round-1 `eps`) and the shipped round-0 mechanism row by row. The static variant is `[Static(0), Static(1)]`. M16 runs on the joint stack. 3.3 names the assertion each mutation fails | 3.2, 3.3 |
| 8 | minor | the sizing rule gives `N_REGIME = 1,000`, not the stated 2,000 | the grid floor is 2,000 (the size of the law M and law C cells; no finite-sample SE-ratio check exists at 1,000 rows over 10 folds, and rev3 cells are not pre-routed). Grid {2,000, 3,000} | 3.5 design test |
| 9 | minor | the undirected displacement was misquoted; the `Static(0)` bias and the PD remainder were undisclosed | corrected to 0.530 (n = 1,000) and 0.504 (n = 3,000), recorded in `_x21_rev31_design_probe.log`. The method-evidence scope states the `Static(0)` untargeted bias (+0.038, +0.028, +0.023) and that PD cannot measure a C3 failure (remainder about 0) | 3.5, E1 |
| 10 | minor | complete-data `ey_obs` must not use the S10 key | the S10 key exists only when `data.has_missing_outcome`. Complete data uses the closed form, pinned bit for bit in W15 | 1.1, 2.3, 2.8, W15 |
| 11 | minor | support defined by class names misses edge cases | support is defined by the evaluated `values` after `refuse_regime_densities`: a regime whose density is 0/1 on every row takes S9, any other known regime takes S11. Both edge cases are pinned | 1.1, 2.1, 2.8, 3.4 |
| 12 | minor | R2b and R3 open with "arm means" only | both reworded to name arm means, regime means and the natural-course mean | 2.6 |
| 13 | minor | W15 support has 18 points, and one candidate tie pair has equal `Q_0` | 18-point support stated. The pair `(W = 1, A = 0)` and `(W = 2, A = 1)` (both `Q_0 = 0.20`) is excluded from the tie choice | W15 |
| 14 | minor | the Q17 pin should cover every branch and field; the S10 bound needs a name | the pin covers binary, three arms, the stratum-major slice, non-constant weights and a bound-binding (`hybr`) case, and compares `propensity`, `epsilon`, `score`, `score_scale`, `converged` and `failure`. The S10 bound is `(missingness_bound, nextafter(1, 0))`, as the shipped observation tilt uses | 2.3, 2.8, 3.4 |
| 15 | minor | the capability sweep invariant needs `KINDS` entries | arm, deterministic-regime, stochastic-regime and natural-course AdaptiveIPTW kinds join `KINDS` (`tests/unit/_capability_sweep_support.py`) | 2.7, 3.4 |
| 16 | minor | the scalar natural-course fit records route `"composite"` | it records `"missing_outcome"`, as TMLE records the same request. A1 adds the case to the reader dispositions | 2.2, A1 |
| 17 | minor | stale header, Q1 and section 6 row 16 | header and Q1 marked confirmed; Q15-Q17 folded into their rows; row 16 marked historical | header, 5, 6 |
| 18 | minor | law C l3 has no missing treatment, so no cell exercises a missing `A` | law C corrected (l1 and l3 miss `Y` only). New law MA (`discrete_law_composite.TWO`, missing `Y` and `A`) with cell `insample_missing_treatment`, paired with the standard drtmle composite call | 3.5, 1.3 |
| consistency | n/a | S9 x S5 and S10 x S5 named only in 2.8; Q7 conflicts with CN; Q14 must name F21 | the E1 verdict list adds S9 x S5, S10 x S5, S11 x S3 and S11 x S5. Q7 excepts the saturated bases. Q14 names F21 | 1.2, E1, 5 |

Rev3.1 budget: about 19,200 Python fits and 14,500 R calls, an estimated 4 to 16 CPU-hours (3.5).

## Rev3: X34 folded in (2026-10-07)

The roadmap consolidation (`ROADMAP-MERGE-map.md`, section 1) folds the planned row X34 (IPTW
indicator reductions) into X21. All five merge criteria hold. X34 never reaches the roadmap.

| change | where |
| --- | --- |
| deterministic regimes `d(W)` (new step **S9**, indicator `1{A = d(W)}`) and the missing-outcome natural course (new step **S10**, indicator `Delta`) are supported | 1.1, 1.2, 1.4, new 2.8 |
| refusal R2 is deleted. R2b keeps stochastic regimes (rev3.1: moved to S11), shifts, incremental, `learned_rule=` and `policies=`. The natural course with `treatment_delta=` meets the shipped `missing_treatment_refusal` | 2.1, 2.6 |
| every key runs through the binary solver with an explicit indicator `I_k` (the loop that `solve_armwise_bounded_mechanism` runs). For a complete-data arm key this is bit-identical to the armwise wrapper | 2.3, 2.8 |
| witnesses W14 and W15 (nonzero tilt at a known law), mutations M13-M16 (M13 and M14 drop the tilt) | 3.2, 3.3 |
| study cells `interval_calibration/regime` and `/natural_course`, each with a `targeting_necessity` pair, sized on the exact law in the design test | 3.5 |
| budget re-estimated: about 17,600 Python fits, an estimated 3 to 13 CPU-hours | 3.5 |
| definition of done, checklist (C1, C3, D1, E1, E2) and open questions (Q1, Q15-Q17) updated. Roadmap edit E2 no longer adds X34 | 1.3, 4, 5 |

Planning probe for the sizing (not evidence): `_x21_x34_design_probe.py`, log
`_x21_x34_design_probe.log`. Orchestrator decision Q1 (2026-10-07) reserved X34 for these two
reductions. The orchestrator confirmed that the consolidation supersedes that part of Q1
(section 5).

Revision 2 (2026-10-07). Revision 1 is saved as `_x21_plan_rev1.md`. This revision adopts all 16
findings of `X21-plan-review.md` and the orchestrator decisions of 2026-10-07. Section 6 records
each disposition.

Row: roadmap priority 1.17 (1.18 after X32 lands), `#x21-adaptive-propensity-iptw`. Worktree
`cleverly-tmle-beta-x21`, branch `agent/beta-x21`, read at `d7727727`. Implementation starts
after X33 merges (step A0). Every file:line is a reading aid at `d7727727`. Step A1 re-reads
each site after the merge, because X12, X13, X15, X16, X17, X22, X29, X30, X32 and X33 land
first.

Sources read first-hand (copies in `_x21_src/`):

| source | file | what it fixes |
| --- | --- | --- |
| van der Laan (2012), *Statistical Inference when using Data Adaptive Estimators of Nuisance Parameters*, U.C. Berkeley Division of Biostatistics Working Paper 302 | `_x21_src/wp302_wb.pdf`, `wp302.txt` (Wayback copy; bepress is behind Cloudflare) | Section 2, pp. 4-6: the IPTW and the super learner as the example `g_n`. Theorem 1, pp. 5-6 (the influence-curve display is on p. 6). Section 2.1, pp. 6-8 (the curve is printed again on p. 7, and p. 7 also gives the reduced-data EIF reading). Appendix, "Proof of Theorem 1": the preamble expansion on p. 26, Lemma 1 on p. 27, Lemma 2 on pp. 27-28 |
| van der Laan (2014), *Int J Biostat* 10(1):29-57, DOI 10.1515/ijb-2012-0038 | not readable (closed; De Gruyter refuses; not in PMC) | the journal version of WP302. The theorem numbering matches: Benkeser et al. (2017), Section 3.1 cites the double-robust recursion as "Theorem 3 of van der Laan (2014)", and WP302's Theorem 3 is that recursion (Section 4, p. 10). The repository already cites the article without a locator for this reason (`docs/references.md:940-945, 1886-1892`) |
| `drtmle` 1.1.2 at `538a3a2` (the pinned comparator) | `_x21_src/drtmle-538a.../` | `R/adaptive_iptw.R` (whole file, including the inline fold draw at l. 129), `R/fluctuate.R:93-131` `fluctuateG`, `R/estimate.R:1053-1200` `estimateQrn` with `Qn=NULL` (the constant-design branches at l. 1110-1121 and 1166-1172), `R/inf_functions.R:118-159`, `R/estimate.R:587-596` (the `tolg` floor), `R/confint.R:247-330`, `vignettes/using_drtmle.Rmd:1296-1354`. The vignette is the source of the one-step form (l. 1317-1324) |

---

## 1. Scope, contract, definition of done, parity

### 1.1 Scope

X21 adds one estimator, `AdaptiveIPTW`, and one study-API method, `AdaptiveIPTWMethod`. For each
arm, it reports the Horvitz-Thompson IPTW mean with a propensity that is targeted along the
reduced regression of the outcome on the fitted propensity. It reports the targets that the
package builds from those arm means.

| path | X21 status |
| --- | --- |
| binary treatment, complete data: `ey0`, `ey1`, `ey`, `ate`, `rr`, `or`, `ey_obs`, `par`, `paf`, and the X20 contrasts and tests | supported. `form="targeted"` (drtmle `iptw_tmle`, the default) and `form="one_step"` (drtmle `iptw_os`). Every fit computes both forms. `form` chooses the reported one, and `extra` records the other |
| several treatment arms, `(n, K)` mechanism | supported (S1 + S2) |
| missing outcome (`delta=`), observational MAR, arm keys, in sample **and** cross-fitted | supported through the composite indicator `Delta * 1{A = a}`, chosen by X21's own route rule (2.2) (S3, S3 x S5) |
| missing treatment (`treatment_delta=`), with or without a missing outcome | supported in sample **and** cross-fitted (rev3.3; S3, S3 x S5, composite `Delta_A * Delta * 1{A = a}`), through the shipped gate `missing_treatment_refusal` with `"adaptive_iptw"` added to its method tuple and exempt from its `cross_fit` branch (2.2) |
| known treatment mechanism (X15 carrier `data.known_treatment`) | supported (S4). With missing outcomes, the composite uses the known `g(a | W)` times the estimated response factor. With a missing treatment, it is refused by R20, because no read source identifies the composite mechanism from a known `P(A = a \| W)` when recording may depend on `A` (Q19, rev3.2) |
| `cross_fit=True` (the default), pooled targeting | supported (S5), with the inherited open condition (S) stated (1.2) |
| `weights=` (fixed, or declared estimated) | supported (S6, a known weight by the chain rule on the weight-tilted law). Declared-estimated weights take `estimated_weight_plugin` through `precedent_status`, as DRTMLE does (`drtmle.py:579-608`) |
| `id=` | supported (S7, a cluster as the unit), with the shipped whole-cluster folds and the `few_cluster_plugin` rules |
| `strata=` | supported (S8, a finite partition): one tilt and one reduced regression per stratum and arm |
| `treatment_adjustment=` (X22) | supported. It is Theorem 1 on `(Wg, A, Y)`. The fit records a `model_restrictions` label (2.1) |
| `screen_treatment=True`, any arm-coded treatment learner, `g_bounds` | supported. They are part of the estimator `g_n`, which Theorem 1 takes as given |
| untargeted IPTW (drtmle `iptw`) | point estimates in `extra["adaptive_iptw"].untargeted`, with no SE. drtmle's `ci` refuses it too |
| known regimes: `interventions=` on an arm-coded treatment, every entry passing the shipped `refuse_regime_densities` (`Static`, `Rule(..., rule_kind="known")`, `Stochastic(..., density_kind="known")`, or any `Intervention` declared known) | supported (rev3, rev3.1; 2.8). The route is set by the evaluated density, not the class (finding 11): a regime whose `RegimeSet.values` are 0 or 1 on every row takes **S9** (one indicator key); any other takes **S11** (one key per arm, outcome `g*(a \| W) Y`). Targets `ey_regime` and `ate_regime`. Composes with S3 **in sample only** (R17; F21), with S4, with S5 on complete data, and with S6-S8 (Q18) |
| missing-outcome natural course: `ey_obs` with `delta=`, alone, or stacked with arm targets (`par`, `paf`, `ey_obs` beside `ey0` etc.) | supported (S10, rev3; 2.8), in sample and cross-fitted. The S10 key exists only when `data.has_missing_outcome`; complete-data `ey_obs` keeps the closed form (finding 10). The response mechanism `P(Delta = 1 \| A, W)` is the only mechanism of the scalar target. `estimands="all"` drops `ey_obs`, `par` and `paf` beside `delta=`, as TMLE does (`tmle.py`, the `droppable` rule) |
| refused (messages in 2.6) | continuous treatment; `shift=`, `incremental=`, `learned_rule=`, `policies=` (R2b); a cross-fitted regime with any missing data (R17); the natural course, or a known mechanism, with a missing treatment (the shipped gate); ATT, ATC, MSM; an intermediate variable; `n_bootstrap`; `repeats > 1`; `targeting_scheme="fold"`; `cv_evaluation=True`; longitudinal data; and the outcome-fluctuation keywords of 2.1 |

Rev3: X34 is folded into X21 (`ROADMAP-MERGE-map.md`). No roadmap row X34 is opened. The two
reductions reuse the S1 indicator path and the S3 composite path (2.8), so their marginal cost is
two indicator routes, two witnesses, four mutations and two study cells. Rev3.1 adds the known
stochastic regime (S11, orchestrator decision on major 6), three cells (stochastic regime, RM,
MA), and the in-sample limit of blocker 1.

### 1.2 Contract

| item | contract |
| --- | --- |
| base result | van der Laan (2014), Theorem 1, as read in WP302 Section 2, pp. 5-6, with Lemmas 1 and 2, pp. 27-28. Treatment-specific mean `psi_0 = E_0 E_0(Y | A = 1, W)`. IPTW `Psi(g) = P_n D(g)`, `D(g) = Y I(A = 1)/g(1 | W)` (Horvitz-Thompson, not Hajek) |
| reduced regression | `Qr_0 = E_0(Y | A = 1, g_0(W))`. The estimator `Qr_n` regresses `Y` on `g_n(W)` among rows with `A = 1`, "treating `g_n` as a fixed covariate". `H_n = Qr_n / g_n` |
| targeting | the submodel `logit g_n(eps) = logit g_n + eps H_n`, fitted by maximum likelihood, so `P_n H_n (A - g*_n) = 0`. drtmle refits `Qr` on `g*` and fluctuates again until the score is small. Lemma 2 covers that loop: it is stated for **any** `H_n` consistent for `H_0` and **any** `g*_n` that solves `P_n D_{H_n}(g*_n) = 0`. So the refitted `H* = Qr*/g*` at convergence is covered. Cite Lemma 2 for the loop |
| influence curve | `IC = D(g_0) - psi_0 - H_0 (A - g_0)`. WP302 prints the last term with a **plus** sign twice: in the Theorem 1 display (p. 6) and in Section 2.1 (p. 7). Four sources give **minus**. (i) The proof: the preamble (p. 26) gives `P_0(D(g_n) - D(g_0)) ~ -(Psi^r_1(g_n) - Psi^r_1(g_0))`, and Lemma 2 gives `Psi^r_1(g_n) - Psi^r_1(g_0) = (P_n - P_0) D_{H_0}(g_0) + R`. (ii) WP302 p. 7 itself says that the curve is the EIF of `E Y(1)` for the reduced data `(g_0(W), A, Y)`, and that EIF is `AY/g - psi - (Qr/g)(A - g)`. (iii) drtmle `cov.t` uses `eval_Diptw - eval_Diptw_g`. (iv) The planning probe gives a Monte Carlo SD of 0.78 for arm 1, against 0.762 for minus and 1.228 for plus. The package uses minus. The contract page records both printed locations. W3 and M2 pin it |
| one-step form | not in WP302. Its source is the drtmle vignette (l. 1317-1324) and `adaptive_iptw.R:208-215`: `psi_os = P_n D(g_n) - P_n D_{H_n}(g_n)` at the initial `(g_n, Qr_n)`. It is an estimating-equation one-step. The exact identity `P_0 D(g) - P_0 D_{Qr/g}(g) - psi_0 = P_0[(Qr_{0,g} - Qr)(g_0 - g)/g]` holds, with `Qr_{0,g} = E_0(Y | A = a, g_0(W), g(W))`, because `Q_0 - Qr_{0,g}` is orthogonal to the functions of `(g_0, g)`. So the remainder is second order, and the influence curve is the Theorem 1 curve. The steps are linearity and this identity, so they are standard. A verdict row records them |
| steps beyond Theorem 1 | **S1** indicator reduction: `1{A = a}` with `g(a | W)` for each arm. **S2** fixed-dimension stack: the arm curves sit on the same rows, so contrasts, RR and OR follow by linearity and the delta method. For complete data, `ey_obs` is the sample mean with curve `Y - E Y`, so PAR (`ey_obs - ey0`) and PAF follow by linearity and the delta method. **S3** composite indicator: `Delta_A * Delta * 1{A = a}` with the composite mechanism, under the MAR identification that X23 records. **S4** known mechanism: Theorem 1 at `g_n = g_0`. Then `eps = O_P(n^(-1/2))` and the remainders are `O_P(1/n)`. **S5** cross-fitting: Theorem 1 assumes a Donsker class. With `cross_fit=True`, the one reduced regression is the DR-TMLE `qr` family. "Reduced-regression cross-fitting" in `docs/technical-reference/dr-tmle/targeting.md:166-218` supplies the argument for the pooled construction: term [A] by conditional independence, and term [B] under conditions (E) and (S). That page states that "(S) is the open condition" and that the pooled construction is "supported, not shown". X21 inherits both conditions and that status unchanged, and quotes them. **S3 x S5**: S3 is applied on the reduced data `O'_a`, then S5 is applied to `O'_a` unchanged. **S6** weights: Theorem 1 on the weight-tilted law, by the chain rule for a known weight. The curve is `(w / P_n w)(D - psi - D_g)`. **S7** clusters: the iid result with independent clusters as the units, and cluster-summed curves. **S8** strata: Theorem 1 inside each of a fixed number of baseline strata (`1{V = v}` times the arm indicator), then stacked. **S9** deterministic regime (rev3): for a known rule `d` (`rule_kind="known"`, a fixed function of `W`), `B = 1{A = d(W)}` is a binary treatment with mechanism `g_d(W) = P(B = 1 \| W) = sum_a g(a \| W) 1{d(W) = a}`, and `E Y(d) = E_0 E_0(Y \| B = 1, W)` under consistency, no unmeasured confounding and `g_d > 0`. Theorem 1 on `(W, B, Y)` gives `Qr_d = E_0(Y \| B = 1, g_d(W))`, `H_d = Qr_d/g_d`, the tilt `logit g*_d = logit g_d + eps H_d`, and `IC_d = B Y/g_d - psi_d - H_d (B - g_d)`. With missing data, `B` is replaced by `Delta_A Delta B` with the composite `g_d` (S9 x S3). **S10** natural course (rev3): with `X = (A, W)` as the covariate and `Delta` as the treatment, the missing-outcome natural-course mean `E_0 E_0(Y \| Delta = 1, A, W)` is the treatment-specific mean of Theorem 1, under MAR (C5) and `pi(A, W) = P(Delta = 1 \| A, W) > 0`. Then `Qr_nc = E_0(Y \| Delta = 1, pi_0(A, W))`, `H_nc = Qr_nc/pi`, the tilt `logit pi* = logit pi + eps H_nc` on response `Delta`, and `IC_nc = Delta Y/pi - psi_nc - H_nc (Delta - pi)`. Stacked with arm keys on the same rows (S2), it gives `par = ey_obs - ey0` and `paf` under missing outcomes. **S11** known stochastic regime (rev3.1): for a known density `g*(a \| W)`, `E Y(g*) = sum_a E_0 E_0(Y'_a \| A = a, W)` with `Y'_a = g*(a \| W) Y`, a bounded function of `(W, Y)`. Each summand is Theorem 1 for arm `a` (S1) with outcome `Y'_a` (the chain rule for a known weight), and the sum is linearity. Per arm: `Qr'_a = E_0(Y'_a \| A = a, g_a(W))`, the tilt `logit g*_a = logit g_a + eps_a Qr'_a/g_a` on response `1{A = a}`, and `IC_s = sum_a [1{A = a} Y'_a/g_a - psi'_a - (Qr'_a/g_a)(1{A = a} - g_a)]`. With missing outcomes, `1{A = a}` becomes `Delta 1{A = a}` with the composite `g` (S11 x S3, in sample only). Each of S1-S4, S6-S11 is a standard step in the Eligibility table (S9-S11 are indicator reductions; S11 adds the chain rule for a known weight and linearity). S5 reuses a shipped, written argument. Rev3.1 (blocker 1): S3 with a missing treatment, S9 x S3 and S11 x S3 are in sample only, because roadmap F21 records their cross-fitted forms as needing their own result |
| data-adaptive choices | Theorem 1 takes `g_n` as any estimator. It names the super learner, with its cross-validated weights, as the worked example (pp. 4-7). So learner selection inside `g_n` is published support, not a new selection step. `Qr_n` is "nonparametric estimation", so any learner that meets C2 and C3 is covered. The round count and the tolerance select nothing, because only the solved score matters (Lemma 2). `g_bounds="auto"` is a fixed function of `n` |
| inherited conditions (the contract page states each one) | **C1** Donsker: `D(g*_n)` and `D_{H_n}(g*_n)` lie in a `P_0`-Donsker class w.p. -> 1 (in sample), or (E) and (S) hold under `cross_fit=True`. **C2** consistency: `P_0{D(g*_n) - D(g_0)}^2 = o_P(1)` and `P_0{D_{H_n}(g*_n) - D_{H_0}(g_0)}^2 = o_P(1)`. **C3** second order: `P_0 Q_0 (g_0 - g_n)^2/(g_0 g_n)`, `P_0 (Qr_{0,n} - Qr_0)(g_0 - g_n)/g_0` and `P_0 (H_n - H_0)(g_0 - g_n)` are each `o_P(n^(-1/2))`. That holds when `g_n` converges at `o_P(n^(-1/4))` and `g_n > delta > 0`. **C4** the targeted score `P_n D_{H_n}(g*_n) = o_P(n^(-1/2))`, which the fit's score check reports. **C5** identification: consistency, no unmeasured confounding and positivity, plus MAR of `Delta_A` and `Delta` for S3. What fails, stated on the page: a wrong `g_n` makes the estimator inconsistent (single robustness). A `Qr_n` that does not converge to `Qr_0` leaves a first-order term `P_0[(H_0 - H_infinity)(g_n - g_0)]`, which the reported curve omits. The one-step SE is evaluated at the untargeted `g_n`, so its error is first order in `‖g_n - g_0‖` (finding 1). The **default reduced learner** is the fit's outcome learner (Q4). A selecting learner, such as the default super learner, is outside (E) and (S) under the default `cross_fit=True`. The page recommends a fixed-basis one-dimensional learner. It also states the cost: `Qr` refits = folds x rounds x arms (x strata) |
| objection search | WP302 and Benkeser et al. (2017) record no step as open. The only defect is the printed sign, which appears twice and which the proof corrects. The vignette (l. 1340-1344) says only that "we expect" `iptw_tmle` to behave better in finite samples, "though further study is needed". It does not call `iptw_os` "not recommended" (rev 1 misquoted it). The `confint.R` docstring calls `iptw_os` "not recommended", and the contract page quotes it there, with its locator |
| status | `influence_curve` for both forms, with `estimated_weight_plugin` and `few_cluster_plugin` through `precedent_status`. No new `InferenceStatus` member |

The contract goes to a new page, `docs/technical-reference/adaptive-iptw.md`. Verdict rows go to
`natural-extension-verdicts.md` for S1-S11, S3 x S5 (missing outcome only), S9 x S3 and S11 x S3
(in sample), S9 x S5, S10 x S5, S11 x S5 (complete data), S10 x S2, and the one-step form. The
S9-S11 rows cite the Eligibility table's "an indicator reduction" row, whose example
`Delta * 1{A = a}` already names a composite indicator. The S3 x S5 row states that F21 keeps the
cross-fitted missing-treatment and regime forms refused.

### 1.3 Definition of done

- `AdaptiveIPTW` is exported from `cleverly.estimators`. `AdaptiveIPTWMethod` is exported from
  `cleverly`, has a `SHORTCUTS` entry, and has an `available_methods` row. Every public result
  method returns a value or raises a named refusal (2.7).
- The exact-law, witness, mutation, refusal, keyword and surface tests in section 3 pass. Each
  refusal has a pre-fit test that pins its message. A spy learner asserts zero `fit` calls.
- The registered study `adaptive-iptw` is committed with `publication_policy="reporting"`. Each
  red cell has an owner in "Red-cell owners", under the pre-routing rule of 3.5.
- A default fit of every shipped estimator is bit-identical before and after X21 (A2 and B4).
- For each indicator reduction (S9 deterministic regime, S10 natural course, S11 known stochastic
  regime), an exact-law witness with a nonzero tilt and an independent expected value (W14, W15,
  W16), a mutation control that drops that tilt and fails (M13, M14, M17), and a
  truth-calibrated cell in the same registered study (`interval_calibration/regime`,
  `/natural_course`, `/stochastic_regime`).
- Each supported composition has a truth-calibrated cell (rev3.1): regimes with missing outcomes
  (`insample_regime_missing`), `par` and `paf` with `delta=` (the joint `natural_course` cell),
  and a missing treatment (`insample_missing_treatment`). Each rev3.1 cell is paired with
  `drtmle::adaptive_iptw` where the D2a probe passes (3.5), and is truth-only otherwise, as
  recorded before D3.
- `"adaptive_iptw"` is in the in-sample path of `missing_treatment_refusal`. TMLE and DRTMLE stay
  bit-identical (A2, B4). Roadmap F21 names AdaptiveIPTW (E2).
- The docs, references, evidence row, validation-grid row, method-evidence page, scope and
  refusals rows, and natural-extension verdicts are updated. The X21 row leaves the roadmap. No
  X34 row is added (rev3).
- `ruff format` and `ruff check` (whole tree), mypy, the fast suite, `python -m tests.prose` with
  `--update` and judged findings, and `nox -s docs` pass. CI is green.

### 1.4 Parity table (target state)

| `drtmle::adaptive_iptw` 1.1.2 | cleverly after X21 | note |
| --- | --- | --- |
| `a_0 = c(0, 1)` | arms of a binary treatment | per-arm fluctuation on the `(n, 2)` mechanism (D1) |
| `a_0` with several levels | `(n, K)` mechanism | yes |
| `DeltaY`, `DeltaA` | `delta=`, `treatment_delta=` | composite indicator. `DeltaY` alone: in sample and cross-fitted. `DeltaA`: in sample and cross-fitted (rev3.3) |
| `stratify` (the missingness regression per arm) | the missingness learner's own design | no keyword |
| `SL_g`, `glm_g` | `treatment_learner` | yes |
| `SL_Qr`, `glm_Qr` | `reduced_outcome_learner` | the default falls back to `outcome_learner` (Q4) |
| `gn=` | X15 `treatment_probabilities=` | yes. A constant `g` gives the arm mean as `Qr` (D7) |
| `cvFolds` | `cross_fit=True`, pooled targeting | yes. R draws its folds inline (3.5) |
| `maxIter`, `tolIC` | `max_iter=`, `tol=` | the shipped relative score rule (D3) |
| `tolg` | `g_bounds=(tolg, 1 - tolg)` | two-sided here, floor only there (D2) |
| `iptw_tmle` | `form="targeted"` | default |
| `iptw_os` | `form="one_step"` | yes |
| `iptw` (no `ci`: "Theory does not support inference for naive IPTW with super learner.") | `extra["adaptive_iptw"].untargeted` point estimates, no SE | yes |
| `ci(contrast=c(1, -1))`, `ci(contrast=list(f, f_inv, h, fh_grad))`, `wald_test` | `ate`, `rr`, `or`, `ey_obs`, `par`, `paf`, X20 contrasts and tests | more than parity |
| none | `weights=`, `id=`, `strata=`, `treatment_adjustment=` | more than parity (S6-S8) |
| `a_0 = 1` on the recoded `A' = 1{A = d(W)}` with `gn = g_d` | deterministic `interventions=` (S9) | parity by recode (rev3.1, Q15), where the D2a probe passes |
| `a_0 = 1` on the recoded `A' = Delta` with covariates `(A, W)` and `gn = pi` | `ey_obs` with `delta=` (S10) | parity by recode (rev3.1, Q15), where the D2a probe passes. `par` and `paf` SEs come from curves the runner rebuilds |
| `a_0 = a` per arm with `Y' = g*(a \| W) Y`, `family = gaussian()` | known stochastic `interventions=` (S11) | parity by transformed outcome (rev3.2, Q20), where the D2a probe passes |
| covariance `stats::cov(D)/n` (`n - 1`, centred) | the `make_estimate` convention | D4 |

---

## 2. Design

### 2.1 API and keyword inventory

- Engine: `class AdaptiveIPTW(TMLE)` in a new `src/cleverly/estimators/iptw.py`. It overrides
  hooks the way `DRTMLE(TMLE)` does (`drtmle.py:283`, `_nuisances` l. 779, `_inference_status`
  l. 579). `_assessment_method = "adaptive_iptw"`. New keywords: `form="targeted"` and
  `reduced_outcome_learner=None`.
- Default estimands: `estimands=None` resolves to `default_names(family, n_arms)` filtered to
  `MEAN_GROUP_ESTIMANDS`. That is `ate`, `ey`, `ey1` and `ey0` for a binary treatment, because
  the default set otherwise contains `att` and `atc` (`targets/builtin.py:559-617`).
  `estimands="all"` resolves to the mean-group names of `all_names(...)`. An explicit ATT, ATC or
  MSM request meets R3. Rev3.1 (finding 3): on a regime fit, `estimands=None` and `"all"` both
  resolve to `("ey_regime", "ate_regime")`, the regime axis's two targets
  (`targets/builtin.py:705-724`, `group="regime"`), with no mean-group filter. No regime `rr` or
  `or` exists. With `delta=`, `ey_obs`, `par` and `paf` are named requests only (2.8).
- `_outcome_scale_refusal` (`tmle.py:1767-1798`) is overridden to return `None`. IPTW does not
  scale `Y`, so a cross-fitted continuous outcome fits without `q_bounds`.
- `treatment_adjustment=` (X22): the mechanism fits on `Wg`. `Identification.model_restrictions`
  gains this label: `"treatment-mechanism covariates: the treatment mechanism conditions on {Wg} only. AdaptiveIPTW is consistent only when {W minus Wg} holds no confounder given {Wg}."`
- Study API: `AdaptiveIPTWMethod(TMLEMethod)` in `methods.py`, `name="adaptive_iptw"`, with the
  fields `form` and `reduced_outcome_learner`. `estimator_kwargs(longitudinal=True)` raises R12,
  mirroring `DRTMLEMethod` (`methods.py:861-959`). Its numpydoc docstring has an example that runs
  in the fast tier.
- `IdentifiedEffect.available_methods` (`study.py:2675-2740`) gains
  `MethodAvailability("adaptive_iptw", ...)`. It is available on the `arm` axis for the
  mean-group targets, on the `regime` axis for `ey_regime` and `ate_regime`, and for `ey_obs`,
  `par` and `paf` beside `delta=`, with the `intermediate` and longitudinal blockers. It has no
  cluster blocker. With a missing treatment, `missing_treatment_design_refusal`
  (`composite.py:521-565`) applies at the design level, unchanged.
  Add the constructor-map entry (`study.py:2882-2886`) and the dispatch (`study.py:2913-2922`).
  Update the doctest at `study.py:2664-2665`, because `'adaptive_iptw'` now sorts first.
- `extra["adaptive_iptw"]` holds a frozen `AdaptiveIPTWFit` with these fields: `form`, `arms`,
  `strata`, `untargeted` (key to float), `one_step` (key to estimate and SE), `targeted` (key to
  estimate and SE), `epsilon` (key to the tuple of steps), `rounds`, `stop` (`"tolerance"` or
  `"cap"`), `score` (key to `P_n D_g`), `reduced_learner` (repr), `constant_design` (keys where
  the D7 branch ran), and `bound_active` (the rows clipped by `g_bounds`, per key). A key is an
  arm, or an arm and a stratum. Rev3: a key can also be a regime code (with `axis="regime"` and
  the regime labels recorded), a regime code and an arm (S11), or the natural-course key
  `"ey_obs"`, each optionally with a stratum. `AdaptiveIPTWFit` gains `axis` (`"arm"` or
  `"regime"`), `regimes` (labels, or `None`) and `regime_route` (regime label to `"S9"` or
  `"S11"`). Register the class in `estimators/serialize.py`.

Keyword inventory (every inherited `TMLE.__init__` keyword at `tmle.py:721-767`):

| keyword | X21 |
| --- | --- |
| `outcome_learner` | applies, as the default `Qr` learner. Giving it together with `reduced_outcome_learner` raises R13 |
| `treatment_learner`, `missingness_learner`, `screen_treatment`, `screen_threshold`, `min_retain`, `g_bounds`, `nuisance_bound`, `family`, `reference`, `alpha_sig`, `n_folds`, `learner_folds`, `stratify_folds`, `split_plan`, `max_iter`, `tol`, `random_state`, `run_id`, `n_jobs`, `estimands` (mean group) | applies. `family` sets the `Qr` task: classification for a binary `Y`, regression otherwise. S11 keys always regress (R19) |
| `simultaneous`, `n_multiplier`, `multiplier_kind` | applies. The band is built from the stacked curves, and the study cell `simultaneous_coverage` measures it (3.5) |
| `intermediate_learner` | R4 |
| `fluctuation`, `q_bounds`, `alpha` (the outcome-submodel bound, default 0.9995), `target_weights`, `step_size`, `targeting="one_step"` | R13. Each acts on an outcome fluctuation that X21 does not run. `targeting="one_step"` would also read as a second meaning of "one step" beside `form="one_step"` |
| `targeting_scheme="fold"` | R8 |
| `cv_evaluation=True` | R9 |
| `repeats > 1` | R16. No registered study measures a repeat aggregate of this estimator |
| `n_bootstrap > 0`, a non-default `bootstrap_resampling` | R10 |
| `interventions` | applies to every entry that passes the shipped `refuse_regime_densities` (an undeclared or `"estimated"` entry meets it first). The evaluated density decides the route: 0 or 1 on every row gives S9, anything else gives S11 (2.8). With missing outcomes and `cross_fit=True`: R17 |
| `cross_fit` | applies. For a regime fit with any missing data, `True` meets R17 |
| `shifts`, `incremental`, `learned_rule`, `policies` | R2b |
| `msm` | R3 |
| `density_bins` | not applicable. A continuous treatment meets R1 first |
| X22 `outcome_by_arm`, `iterate`, `stopping`, `step_bound`, `step_search` | R13 |
| X22 `treatment_adjustment` | applies (above) |

### 2.2 Nuisances and the route

- Add an internal `fit_outcome: bool = True` to `fit_nuisances` (`_nuisance.py:1031`). `False`
  returns an `UnfittedOutcome` marker, like `UnfittedPropensity` (`_nuisance.py:272`), and no
  outcome learner runs. Its accessors raise `CapabilityError` (not `RuntimeError`) with this text:
  `"this fit has no outcome regression: AdaptiveIPTW weights the observed outcomes and fits only the treatment mechanism and the reduced regression of the outcome on it"`.
  The default branch is the unmodified old code (`if fit_outcome: <old code>`).
- Route rule: X21 has its own
  `iptw_missing_data_route(data, estimands) -> "complete" | "composite" | "missing_outcome"`. Any
  missing outcome or missing treatment gives `"composite"`, with or without a known mechanism.
  Rev3.1 (finding 16): the scalar natural-course request (`estimands == ("ey_obs",)` with a
  missing outcome) records `"missing_outcome"`, as TMLE records the same request, because it uses
  no composite mechanism. A joint natural-course fit records `"composite"`. A1 adds both cases to
  the reader dispositions.
  X21 never calls `missing_data_route`, which would give `"missing_outcome"` for an estimator
  without `guard` and `"randomized_missing_outcome"` under a known mechanism
  (`composite.py:117-127`). The route is recorded in `extra["missing_data"]`, as every fit records
  it. A1 checks every reader of that record (2.7). Rev3: the natural-course key (S10) is not a
  route value. It is a key kind beside the composite arm keys, and the fit records it as TMLE
  records a natural-course fit, so `is_natural_course_fit`, `reads_natural_course_mean` and
  `natural_course_names` (`assessment.py`) classify it. A1 confirms each of the three.
- The mechanism: the ordinary `(n, K)` propensity for complete data, in its **`(n, 2)` form at two
  arms**. X21 never uses the one-column `complement_form` carry (`composite.py:131`), because the
  fluctuation is per arm. Under the composite route, the mechanism is the product from
  `composite_mechanism` (`composite.py:211-255`) with its `composite_bounds`. With a known
  mechanism, its treatment factor is the known array. `cross_fit=True` with missing outcomes is
  **supported** for arm keys and the natural-course key. X21 does not call DRTMLE's refusal
  (`drtmle.py:1258-1264`), and it does not call `_refuse_cross_fitted_missing_off_contract`. The
  same S3 x S5 argument would lift DRTMLE's refusal. That is outside X21, and the orchestrator
  decides it (Q14, F21).
- Rev3.1 (blocker 1). The orchestrator keeps two forms in sample, because roadmap F21 records
  their cross-fitted versions as needing their own result. (i) A missing treatment: X21 calls
  the shipped `missing_treatment_refusal` (`composite.py:428-518`) with `"adaptive_iptw"` added
  to the method tuple at l. 465, `("tmle", "drtmle", "adaptive_iptw")`. In sample the gate then
  applies only its identification tests (`_UNIDENTIFIED_TARGETS`, intermediate, incremental,
  policies, learned rule, known mechanism). Rev3.3: the `cross_fit` branch (l. 477-483) gains
  the condition `method != "adaptive_iptw"`, so a cross-fitted AdaptiveIPTW fit with a missing
  treatment passes (the Q21 argument below). TMLE and DRTMLE paths do not change (A2, B4), and
  unit tests pin the new tuple member and show that TMLE and DRTMLE still meet the branch. (ii) A regime (S9 or S11) with missing outcomes and
  `cross_fit=True` meets R17 in `_check_iptw`, which cites F21 and names `cross_fit=False`.
- Rev3.2 (Q19). A known treatment mechanism with a missing treatment needs a result that no
  read source gives, so it stays refused. The composite indicator is
  `C_a = Delta_A Delta 1{A = a}`. Its mechanism factors as
  `P(Delta_A = 1 | W) P(A = a | Delta_A = 1, W) pi(a, W)`, the three factors the composite fit
  estimates (`tests/discrete_law_composite.py` module docstring, "The composite identity").
  A known `g(a | W) = P(A = a | W)` is none of them. It replaces the middle factor only if
  `Delta_A` is independent of `A` given `W`. The composite contract does not assume that:
  `pi_A(a, w)` depends on `a`, and the same docstring records that `P(A = a | w)` is not
  identified from the observed data. The other factorization,
  `g(a | W) P(Delta_A = 1 | A = a, W) pi(a, W)`, needs `P(Delta_A = 1 | A = a, W)`, which is
  not identified, because `A` is unobserved where `Delta_A = 0`. So admitting the composition
  needs a new identification restriction, not a standard step. X21 adds an explicit
  `adaptive_iptw` branch to `missing_treatment_refusal`, before the shipped known-mechanism
  branch, with the R20 text. TMLE and DRTMLE keep the shipped branch unchanged.
- Rev3.2 (Q21). F21's recorded reason for keeping a cross-fitted DRTMLE fit with `delta=`
  refused is that it "needs a fold-local composite mechanism and a direct interval result for
  it". Neither need is open for an AdaptiveIPTW arm or natural-course key with a missing
  outcome. (a) X21 reduces each key to binary-treatment data `O'_a = (W, C_a, C_a Y)`, with
  `C_a = Delta 1{A = a}` or `Delta`. The fold-local composite mechanism is the product of the
  out-of-fold factor fits, `composite_mechanism` applied to out-of-fold `g` and `pi`. Every
  factor is fitted on the training folds only, so the product is an out-of-fold estimate of
  `P(C_a = 1 | W)` on `O'_a`, which is what S5 takes as `g_n`. (b) The interval result is S5
  on `O'_a`: X21 has no outcome regression and one reduced regression, the `qr` family that
  "Reduced-regression cross-fitting" (`dr-tmle/targeting.md:166-218`) covers, with its open
  condition (S) inherited and stated (1.2). DRTMLE also has an outcome regression and the `gr`
  reduced regression of the composite indicator on the outcome fit. That second family is
  outside the shipped S5 argument, so F21's reason applies to DRTMLE and not to X21. TMLE's
  shipped cross-fitted arm-indexed and natural-course missing-outcome contracts
  (`cv-tmle.md`, linked from F21) are precedent for the targets, not proof for X21. Rev3.3: the
  same argument reaches a missing treatment. There `C_a = Delta_A Delta 1{A = a}`, and the
  fold-local composite is the product of three out-of-fold factor fits
  (`P(Delta_A = 1 | W)`, `P(A = a | Delta_A = 1, W)`, `pi(a, W)`), each fitted on the training
  folds only, so it is an out-of-fold estimate of `P(C_a = 1 | W)` on `O'_a`. The orchestrator
  lifted the refusal on this argument, and E2 narrows F21. Regimes stay in sample (R17),
  because F21 lists cross-fitted regime targets separately. The re-review checks this argument.
- The reduced regression: `Qr_{a(,v)}` regresses `Y` on `g_a` among rows with
  `Delta_A * Delta * 1{A = a} (* 1{V = v}) = 1`, and predicts on every row (of the stratum). Under
  `cross_fit=True` it uses the primary folds, as `reduced_crossfit="pooled"` does. Reuse
  `reduced._reduced_column` (`reduced.py:824`), which dispatches to `_stratified_column`
  (`reduced.py:893`) or `_pooled_column` (`reduced.py:952`). Call it directly with
  `design = g_a` (the current, untruncated `g`, as `reduced_designs` does), `target = Y` on the
  original scale, `fit_mask` as above, the fit's weights, and `task` from `family`. Do not go
  through `fit_reduced(families=("qr",))`, which refuses a partial refit (`reduced.py:572-578`),
  and do not build a fake `ReducedSet`.
- **Constant design (D7, drtmle parity):** when a training design has one distinct value (a known
  constant `g`, in sample or in a cross-fit training fold), `Qr` is the weighted mean of `Y` over
  the training rows of that arm (and stratum). This matches `estimate.R:1110-1121, 1166-1172`. The
  learner does not run. `constant_design` records the key.

### 2.3 Targeting (the drtmle loop)

For each key `k` (an arm, or an arm and a stratum), with `I_k` the composite indicator, `w` the
weights (1 without `weights=`), and `g = g_n(a | W)` clipped to `g_bounds`:

1. `psi_naive(k) = P_n[w I_k Y / g] / P_n[w 1_v]`. Fit `Qr` on `g`. `D_g = (Qr/g)(I_k - g)`.
2. One-step: `psi_os(k) = psi_naive(k) - P_n[w D_g]/P_n[w 1_v]`. Its curve is
   `(w 1_v / P_n[w 1_v])(I_k Y/g - D_g - psi_os(k))`.
3. Targeted: loop while `max_k |P_n w D_g|` fails the shipped relative rule (D3) and
   `round < max_iter`:
   - `H = Qr/g`, built per key directly (finding 15). Fluctuate `logit g* = logit(clip(g)) + eps H`
     by weighted logistic MLE on `I_k` with an offset. Rev3: call the binary
     `solve_bounded_mechanism` (`fluctuation/mechanism.py:406`) once per key with the response
     `I_k`. That is the loop `solve_armwise_bounded_mechanism` (`mechanism.py:576`) runs, but
     the wrapper builds its response as `(a == arm)` from the treatment codes, so it cannot
     take `1{A = d(W)}`, `Delta`, or the composite `Delta_A Delta 1{A = a}`. For a
     complete-data arm key, `I_k = (a == arm)`, and a unit test pins the per-key result
     bit-identical to the wrapper (D1 and M4 are unchanged). Rev3.1 (finding 14): the pin covers
     every branch X21 now writes itself (binary `(n, 2)`, three arms, the stratum-major slice
     `h[:, column : k * width : k]`, non-constant weights, and a bound-binding case that takes
     the `hybr` branch) and compares `propensity`, `epsilon`, `score`, `score_scale`,
     `converged` and `failure`. For strata, use the stratum-major covariate layout of
     `mechanism.py:298-301` (`stratify_columns`).
   - Clip `g*` to `g_bounds`. Refit `Qr` on `g*`, then recompute `D_g = (Qr/g*)(I_k - g*)`.
4. `psi_t(k) = P_n[w I_k Y / g*] / P_n[w 1_v]`. Its curve uses the **refitted** `Qr` and `g*`, as
   `adaptive_iptw.R:286-296` does.
5. Build the estimates through `make_estimate` (`inference/influence.py:1049`), with `cluster=`
   when `id=` is set. Contrasts, RR, OR, `ey_obs`, PAR and PAF come from the shipped target
   machinery over the arm means. With complete data, `ey_obs` has the closed-form curve
   `w(Y - P_n wY)/P_n w` and never uses the S10 key (rev3.1, finding 10). With a missing outcome,
   `ey_obs` is the S10 key (2.8). The implementer adds no new delta-method code.
6. **Range rule (finding 9).** A Horvitz-Thompson mean is not a substitution estimator, so a
   binary-outcome arm mean can leave `(0, 1)`. If `rr`, `or` or `paf` is requested and a mean it
   needs leaves its domain, the fit raises `DataError` after targeting and before assembly. The
   message is `"AdaptiveIPTW estimated E[Y({arm})] = {value:.6g}, outside (0, 1). A Horvitz-Thompson mean is not confined to the outcome's range, so {estimand} is undefined on this sample. Request ate and the arm means, or use TMLE, whose substitution means stay in (0, 1)"`.
   (`rr` needs `> 0`, and its message says so.) The defaults (`ate`, `ey`, `ey0`, `ey1`) never
   trigger it. A unit test constructs `psi > 1`. The regime targets `ey_regime` and `ate_regime`
   need no range, so the rule never applies to them (rev3.1, finding 3).

Theorem 1 needs one MLE step, because the score equation holds exactly with `H` fixed. The loop
is drtmle's, and Lemma 2 covers it. X21 follows drtmle for parity.

### 2.4 Declared differences from drtmle (each pinned by a test)

| id | drtmle | cleverly | pin |
| --- | --- | --- | --- |
| D1 | one fluctuation per arm, so `g*_0 + g*_1 != 1` | the same at every arm count (not DRTMLE's shared tilt for a one-column binary mechanism) | W5, M4 |
| D2 | `tolg` floors an estimated `g` (`estimate.R:593-595`) but not a supplied one. It trims the offset to `[tolg, 1 - tolg]` (`trimLogit`), and it floors only the fluctuated prediction | `g_bounds` clips both sides at every step. `solve_bounded_mechanism`, the per-key solver (rev3), returns the unconstrained root bit for bit when no bound binds (`mechanism.py:439-446`) | the paired cells assert that no bound binds. The flexible cell clips the supplied `gn` to `[0.01, 0.99]` as part of the declared learner and records `bound_active`. W8 pins the clip where it binds |
| D3 | stop on `max |P_n D_g| <= tolIC` (default `1/n`), `maxIter = 2` | the shipped relative rule and `max_iter` | the R runner passes `tolIC = 1e-8` and `maxIter = 100` |
| D4 | `stats::cov(D)/n`: an `n - 1` denominator, centred | the `make_estimate` convention | the SE ratio is `sqrt(n/(n-1))`, which is 1.00017 at n = 3,000. The equivalence margin absorbs it |
| D5 | the GLM `glm_Qr` path keeps rows with `A == a & DeltaY == 1` (`estimate.R:1146-1150` repeats `trainDeltaY` and omits `DeltaA`) | `Delta_A * Delta * 1{A = a}` | equal in effect, because `A` is `NA` where `Delta_A = 0` and `Aeqa[is.na] <- FALSE`. W9's missing-`A` fixture pins it |
| D6 | the fluctuation GLM retries without `start`, and sets `eps = 0` when `|eps| > 1e3` or the fit fails | the shipped solver. The record states `stop` | a unit test on a separable sample |
| D7 | a constant design gives `Qr` as the arm mean | the same (2.2) | no difference. A unit test pins it in sample and in a cross-fit fold |

### 2.5 Inference and status

- The reported curve of each key is the Theorem 1 curve (minus sign) at the final nuisances, or
  the one-step curve at the initial ones. The keys stack. Wald intervals use the shipped reference,
  and `few_cluster_plugin` uses its t rule. Bands come from the stacked curves.
- The status is `influence_curve`. `_inference_status` resolves `estimated_weight_plugin` (weights
  declared estimated) and `few_cluster_plugin` through `precedent_status`, as DRTMLE does.
- `untargeted` carries no SE, matching `ci.adaptive_iptw`'s refusal.

### 2.6 Refusals

Each refusal is pre-fit, except the range rule. A spy learner shows zero `fit` calls. Each row has
a test with `pytest.raises(match=re.escape(...))` and a `scope-and-refusals.md` row. Rev3: R2 is
deleted, because S9 and S10 are supported. The id is not reused.

| id | trigger | type | message |
| --- | --- | --- | --- |
| R1 | continuous treatment, including a deterministic regime on a continuous dose | CapabilityError | `AdaptiveIPTW weights each row by the probability of its own treatment arm, so it needs an arm-coded treatment. A continuous dose has no arm probability. Use TMLE with shift= or incremental=` |
| R2b | `shift=`, `incremental=`, `learned_rule=`, `policies=` (rev3.1: a known stochastic regime is supported as S11 and is no longer here) | CapabilityError | `AdaptiveIPTW estimates arm means, the means of known regimes, the natural-course mean, and the targets built from them. {axis} defines its intervention through the fitted treatment mechanism or through a rule learned from the sample, and van der Laan (2014) Theorem 1 covers neither. Use TMLE` |
| R3 | `att`, `atc`, or an MSM | CapabilityError | `AdaptiveIPTW reports arm means, the means of known regimes, the natural-course mean, and the targets built from them. {target} weights the rows by a propensity odds or projects onto a working model, and its targeting equation for this estimator is not derived. Use TMLE` |
| R4 | `intermediate=` | CapabilityError | the shipped `available_methods` blocker text (`study.py:2701-2703`) |
| R8 | `targeting_scheme="fold"` | MethodConfigurationError | `AdaptiveIPTW targets the propensity once on all rows, as drtmle does. targeting_scheme='fold' replaces that pooled update with one update per fold, and no reviewed result covers it` |
| R9 | `cv_evaluation=True` | MethodConfigurationError | `AdaptiveIPTW reports the pooled estimate. cv_evaluation=True evaluates each fold on its own, and no reviewed result covers that for the targeted propensity` |
| R10 | `n_bootstrap > 0`, or a non-default `bootstrap_resampling` | MethodConfigurationError | `AdaptiveIPTW reports a Wald interval from its influence curve. No registered study measures a bootstrap of the targeted propensity, so n_bootstrap= is refused` |
| R11 | `form` not in the set | ValueError | `form must be 'targeted' or 'one_step'; got {form!r}` |
| R12 | longitudinal data, or `estimator_kwargs(longitudinal=True)` | MethodConfigurationError | `adaptive IPTW has no longitudinal derivation` |
| R13 | `fluctuation`, `q_bounds`, `alpha`, `target_weights`, `step_size` or `targeting="one_step"` set to a non-default value; the X22 `outcome_by_arm`, `iterate`, `stopping`, `step_bound` or `step_search`; `outcome_learner` together with `reduced_outcome_learner` | MethodConfigurationError | `AdaptiveIPTW fits no outcome regression, so {keyword}= does not apply. Remove it` (for the learner pair: `outcome_learner= and reduced_outcome_learner= both name the one reduced regression. Pass one of them`) |
| R16 | `repeats > 1` | MethodConfigurationError | `AdaptiveIPTW fits one split. No registered study measures a repeat aggregate of the targeted propensity, so repeats= must be 1` |
| R17 (rev3.1, rev3.3) | a regime (S9 or S11) with a missing outcome or a missing treatment, and `cross_fit=True` | CapabilityError | `AdaptiveIPTW does not cross-fit a regime with missing data. A cross-fitted regime target with missing data needs its own source audit and contract (roadmap F21). Pass cross_fit=False (CrossFitting(enabled=False) on a method)` |
| R18 | deleted in rev3.3: a cross-fitted fit with `treatment_delta=` is supported (2.2). The id is not reused | n/a | n/a |
| R19 (rev3.1) | an S11 regime with an explicitly passed `reduced_outcome_learner` or `outcome_learner` that is a classifier. Without one, S11 keys resolve the shipped default regression library, so a default fit never meets R19 | MethodConfigurationError | `A stochastic regime regresses the transformed outcome g*(a \| W) Y, which is not binary, so the reduced regression needs a regressor. Pass a regressor as reduced_outcome_learner=` |
| range | 2.3 step 6 | DataError | the text in 2.3 |
| R20 (rev3.2) | a known treatment mechanism (`treatment_probabilities=`, `randomized=True`, or the X15 carrier) with `treatment_delta=` | CapabilityError | an `adaptive_iptw` branch of `missing_treatment_refusal`: `AdaptiveIPTW cannot use a known treatment mechanism when the treatment is missing. The composite mechanism needs P(A = a \| Delta_A = 1, W), and a known P(A = a \| W) equals it only if recording does not depend on A given W. The composite construction does not assume that, and no reviewed result identifies the composite mechanism from a known P(A = a \| W). Drop the known mechanism. The composite construction then estimates P(A = a, Delta_A = 1, Delta = 1 \| W) from the data, in sample` |
| shipped | the natural course (`ey_obs`, `par`, `paf`), an intermediate, `incremental=`, `policies=` or `learned_rule=` with `treatment_delta=` | the shipped type | the shipped `missing_treatment_refusal` branches, reached because `"adaptive_iptw"` is in its method tuple (2.2). X21 adds no text |
| shipped | an undeclared or `"estimated"` regime entry | CapabilityError | the shipped `refuse_regime_densities` text |

Each message passes the STE prose check, with no em dash.

### 2.7 Result surface

`assessment.py:306` gives every point capability to `("tmle", "collaborative_tmle", "drtmle")` by
default. X21 adds `"adaptive_iptw"` per operation, as the table says, and never by the default
tuple. A refused operation reports `available=False` with the reason, and calling it raises
`CapabilityError` with that reason.

| surface | X21 | how |
| --- | --- | --- |
| `estimate`, `psi`, `ate`, `n`, `estimates`, `influence_curves`, `influence_frame`, `covariance`, `contrast`, `ratio`, `to_frame`, `summary`, `save`/`load`, `inference_status`, `replayability` | supported | the shipped code over arm estimates and curves. `summary()` prints the form, the rounds, the stop reason and the route |
| `nuisance`, `nuisances` | supported | a `NuisanceEstimates` with an `UnfittedOutcome`. Its outcome accessors raise the named `CapabilityError` |
| `fluctuations` | supported | the mechanism tilts per key from `AdaptiveIPTWFit` |
| `n_repeats`, `split_plan`, `repeat_spread` | supported | one repeat (R16), so the shipped single-repeat values |
| `cv_targeting`, `ctmle_selection` | `None` | shipped |
| `coefficients` | refused | the shipped refusal for a fit without `msm=`. The sweep test pins it |
| `score_verdict` | supported | reads `P_n w D_g` per key against the fit's own SE (`ScoreCheck`) |
| `validate` | refused | `CapabilityError`: `"validate() checks the outcome regression and the targeting of a TMLE fit, and AdaptiveIPTW fits no outcome regression. Use result.diagnostics.nuisance_models() for the treatment mechanism"` |
| `assess`, `diagnostics.run_all`, `sensitivity.run_all` | supported | they run the available operations and list the refused ones |
| `diagnostics.support` | supported | mechanism support only |
| `diagnostics.nuisance_models` | supported | the treatment, observation and missingness models. The outcome row reads "not fitted" |
| `diagnostics.score_equations` | supported | the mechanism score per key |
| `diagnostics.corrections` | refused | the shipped drtmle-only reason |
| `diagnostics.truncation_curve` | refused | `"truncation_curve() refits the targeting of a TMLE fit at each bound, and no retargeting of the IPTW propensity is implemented"` |
| `diagnostics.refute` | refused | `"refute() refits a TMLE under placebo and resampled data, and no refutation of AdaptiveIPTW is registered"` |
| `sensitivity.evalue` | supported **if** A1 confirms that it reads only the estimates and intervals. Otherwise it is refused with the text below | the E-value is a function of the estimate and its interval |
| `sensitivity.omitted_confounding`, `robustness_value`, `elements`, `benchmark`, `contour` | refused | `"the omitted-variable bound needs the outcome regression's residual, and AdaptiveIPTW fits no outcome regression"` |
| `sensitivity.simulated_confounding`, `missingness`, `tipping_gamma` | refused | `"{operation}() refits or tilts the outcome regression, and AdaptiveIPTW fits no outcome regression"` |

A1 also greps for `_assessment_method`, `"drtmle"` and `isinstance(.*DRTMLE` over `src/` and
`tests/` (for example `tmle.py:979, 1751, 1852, 1962-1968, 2023, 2627`, `composite.py:457` and
`sensitivity/positivity.py`). It writes one disposition per hit to `X21-progress.md`. Any
`== "tmle"` branch that routes IPTW wrongly gets an explicit IPTW branch or a refusal.

Rev3 surface notes: a regime fit uses the rows above with regime keys. A scalar natural-course
fit has an `UnfittedPropensity` and an `UnfittedOutcome`. `diagnostics.support` and
`nuisance_models` read the response model only. The treatment and outcome rows read "not
fitted". `sensitivity.tipping_gamma` keeps the shipped `_tipping_natural_course_reason` refusal
for a natural-course fit. The sweep test (3.4) adds a regime fit and a natural-course fit.
Rev3.1 (finding 15): `docs/architecture-invariants.md` requires every fit kind in `KINDS`
(`tests/unit/_capability_sweep_support.py`), so `test_capability_row_sweep.py` covers four
AdaptiveIPTW kinds: arm, deterministic regime, stochastic regime and natural course. An S11 fit
uses the regime rows, with keys per regime and arm.

### 2.8 Indicator reductions folded from X34 (rev3, rev3.1)

The three reductions add key kinds to the loop of 2.3. None adds a solver, a reduced-regression
path or a curve formula. For each key `k`, the loop reads four arrays: the indicator `I_k`, the
mechanism `g_k`, the reduced-regression target `T_k` (`Y`, or `g*(a | W) Y` for S11), and the
fit mask (`I_k = 1`). Everything else in 2.3 (steps 1-6), 2.4 and 2.5 applies unchanged, with
`Y` read as `T_k` in steps 1, 2 and 4.

Route rule (finding 11): after `refuse_regime_densities`, `RegimeSet.evaluate(...)` gives
`values[i, a, r]`. A regime whose `values[:, :, r]` lie in {0, 1} on every row takes S9.
Any other known regime takes S11. The class does not decide: a degenerate `Stochastic` takes S9,
and a user `Intervention` declared known with a 0/1 density takes S9. 3.4 pins both.

| item | S9 deterministic regime | S10 missing-outcome natural course | S11 known stochastic regime (rev3.1) |
| --- | --- | --- | --- |
| API surface | `AdaptiveIPTW(interventions=[...])` and `AdaptiveIPTWMethod` on the regime axis. `reference=` names the reference regime, as in TMLE. Targets `ey_regime` (each regime) and `ate_regime` (each non-reference regime against the reference) | `AdaptiveIPTW(estimands=["ey_obs"])` with `delta=`. The joint forms `["ey_obs", "ey0", "ey1", "ate"]`, `["par"]` and `["paf"]` stack the natural-course key with arm keys. The key exists only when `data.has_missing_outcome` (finding 10) | the same as S9, with an entry such as `Stochastic(density, name=..., density_kind="known")`. A fit may mix S9 and S11 regimes |
| `available_methods` | the `regime` axis for `ey_regime` and `ate_regime` | `ey_obs`, `par` and `paf` beside `delta=` | as S9 |
| keys and indicator `I_k` | one key per regime `r`. `I_r = values[i, A_i, r]`, which is `1{A = d_r(W)}`. With a missing outcome (in sample), `I_r = Delta_A Delta values[i, A_i, r]`, with `values[i, A_i, r] = 0` where `Delta_A = 0` | one key `"ey_obs"`. `I = Delta`. With strata, one key per stratum, times `1{V = v}` | one key per regime `r` and arm `a`. `I_{r,a} = 1{A = a}`, or the composite `Delta_A Delta 1{A = a}` (in sample) |
| mechanism `g_k` | `g_r(W) = sum_a g(a \| W) values[:, a, r]`, the probability of the realized regime arm. Composite: `sum_a composite[:, a] values[:, a, r]` from `composite_mechanism`. Known mechanism (S4): the X15 array in place of `g` | `pi(A_i, W_i)` from `nuisance.missingness_at_realised_arm(data.treatment)` | `g(a \| W)`, or the composite column `a` |
| reduced-regression target `T_k` | `Y` | `Y` | `values[:, a, r] * Y`, that is `g*_r(a \| W) Y`. The `Qr` task is regression even for a binary `Y` (R19 refuses a classifier) |
| nuisances fitted | treatment (and observation factors under S3); no outcome | the response model only: `fit_nuisances(fit_outcome=False, fit_treatment=False)` for the scalar target, as TMLE passes `fit_treatment=not natural_course`. The joint stack fits the treatment model too | as S9 |
| bound | `g_bounds`, as for arm keys | `(missingness_bound, nextafter(1, 0))`, the bound the shipped observation tilt uses (`targeting.py:2530-2545`; finding 14) | `g_bounds` |
| reduced regression | `_reduced_column` with `design = g_r`, `target = Y`, `fit_mask = I_r` | `_reduced_column` with `design = pi(A, W)`, `target = Y`, `fit_mask = Delta` | `_reduced_column` with `design = g_a`, `target = g*_r(a \| W) Y`, `fit_mask = I_{r,a}`, `task="regression"` |
| estimating equation | `P_n w (Qr_r/g*_r)(I_r - g*_r) = 0`, then `psi_r = P_n[w I_r Y/g*_r]/P_n w` | `P_n w (Qr_nc/pi*)(Delta - pi*) = 0`, then `psi_nc = P_n[w Delta Y/pi*]/P_n w` | per arm `P_n w (Qr'_{r,a}/g*_a)(I_{r,a} - g*_a) = 0`, then `psi_r = sum_a P_n[w I_{r,a} g*_r(a \| W) Y/g*_a]/P_n w` |
| influence curve | `(w/P_n w)(I_r Y/g*_r - psi_r - (Qr*_r/g*_r)(I_r - g*_r))`, minus sign as in 1.2 | `(w/P_n w)(Delta Y/pi* - psi_nc - (Qr*_nc/pi*)(Delta - pi*))` | `sum_a (w/P_n w)(I_{r,a} T_{r,a}/g*_a - psi'_{r,a} - (Qr'*_{r,a}/g*_a)(I_{r,a} - g*_a))`, the sum of the arm curves |
| targets | `ey_regime` and `ate_regime` through the shipped regime-axis assembly (`tmle.py`, `_reference_arm(data, regimes, ...)`). `ate_regime` is a difference, so no range rule applies | `ey_obs`. `par = ey_obs - ey0` and `paf` by linearity and the delta method on the stack (S10 x S2). The range rule applies to `paf` | as S9 |
| one-step form | `psi_os = psi_naive - P_n w D_g` at the initial `(g_r, Qr_r)`, as for arms | the same at `(pi, Qr_nc)` | the same per arm, summed |
| reuse of S1 | the S1 per-key loop, keyed by regime code | the S1 per-key loop with one key | the S1 per-arm loop, once per regime, with the target `T_k` |
| reuse of S3 | the composite mechanism and indicator, read at the regime arm, in sample only | the response model, the composite route's MAR identification and its bound. The key reads the response factor alone, without `g` | the composite mechanism and indicator per arm, in sample only |
| cross-fitting | complete data only. With any missing data, R17 | supported (S10 x S5) | as S9 |
| refused here | continuous dose (R1), MSM over regimes (R3), `learned_rule=` (R2b), cross-fitted with any missing data (R17) | `treatment_delta=` (shipped gate), `intermediate=` (R4) | as S9, plus a classifier as the reduced learner (R19) |
| static check | a static set `[Static(0), Static(1)]` equals the arm fit bit for bit (`RegimeSet.is_static`), pinned in W14 | complete data has no S10 key. W15 pins the closed form bit for bit | a degenerate `Stochastic` equals the matching `Rule` fit bit for bit (W16) |

The step list is unchanged in kind: S9-S11 are indicator reductions, and S11 adds the chain rule
for a known weight and linearity. S9 x S3 and S11 x S3 (in sample), S9 x S5 and S11 x S5
(complete data), S10 x S5 and S10 x S2 are compositions of rows already in the plan. The (E) and
(S) disclosure of S5 covers every new key.

---

## 3. Evidence

### 3.1 Exact-law construction (finding 5)

`tests/unit/test_adaptive_iptw_exact.py` uses a discrete law with 8 support points of `W`.
`A` is binary, or has three arms. Choose a fixed `g~ != g_0` with two tied pairs of support
points. In each pair the points have the same `g~` value but **different `g_0` and different
`Q_0`**, so `Qr_{0,g~} != Qr~` and the C3 term is nonzero. Ties in `Q_0` alone would give zero.

The test runs the **shipped** code paths, not a test-side `Qr`. The `Qr` learner is saturated:
one indicator per distinct value of its design. The shipped solver runs with the population
probabilities as row weights on the support rows. The internal functions take `weights` (and now
so does the public API).

### 3.2 Exact tests and nonzero witnesses

| id | test | nonzero by construction |
| --- | --- | --- |
| W1 population fixed point | iterate the shipped loop (2.3) on the weighted support until `|P_0 D_{Qr*/g*}(g*)| < 1e-13`. Assert the fixed-point identity `psi(g*) - psi_0 = P_0[(Qr_{0,g*} - Qr*)(g_0 - g*)/g*]` to 1e-12 | `eps != 0` at round 1 (asserted `> 1e-3`). The remainder is above a named floor of 1e-6 |
| W2 score solved | on a finite sample, `|P_n D_g(Qr, g*)|` is below the fit's tolerance after targeting, and above it at round 0 | the initial score is asserted `> 1e-3` |
| W3 curve sign | on law P with oracle `g_0` and the exact `Qr_0` on a 2e5-row draw: the curve's SD equals the closed form (arm 1 0.7623, arm 0 0.7472, tolerance 1e-2), and the plus-sign curve's SD (1.228, 2.140) lies outside it | the two curves differ by `2 D_g`, whose SD is above 0.5 |
| W4 one-step identity | at `(g~, Qr~)` on the support, with `Qr~` the saturated fit on `g~`: `P_0 D(g~) - P_0 D_{Qr~/g~}(g~) - psi_0 = P_0[(Qr_{0,g~} - Qr~)(g_0 - g~)/g~]` to 1e-12. On a sample, `psi_os = psi_naive - P_n D_g` holds exactly, and the curve has mean zero to 1e-12 | the remainder and `P_n D_g` are above their floors |
| W5 per-arm tilt | binary: after targeting, `max |g*_0 + g*_1 - 1| > 1e-6` | asserted |
| W6 composite | missing `Y` and `A`: the indicator is `Delta_A Delta 1{A = a}`, `Qr` fits only on those rows, and W1 holds with the composite mechanism, in sample and with two folds (rev3.3). W17 checks the two-fold composite independently | rows with `Delta = 0` and `A = a` exist and would change `Qr` |
| W7 known mechanism | X15's known array on law P: `eps != 0`, and the targeted SE (0.762) is below the known-`g` IPTW SE (0.901, arm 1) | asserted |
| W8 bound | `g_bounds` binds on a constructed row. The clip applies at every step, and `bound_active` counts it | asserted |
| W9 drtmle fixtures | small fixtures printed from the pinned image: binary complete, three arms, and missing `Y` with missing `A` (in sample, `cvFolds = 1`). Each passes Python's fitted (composite) `g` to R as `gn`, because no API supplies known missingness probabilities. Each uses `glm_Qr = "qlogis(gn)"` with `family = binomial()`, `tolIC = 1e-10` and `maxIter = 100`. The fixtures pin `iptw_tmle`, `iptw_os`, `iptw` and the covariances: rtol 1e-6 in CI, bit-level only locally. A fourth fixture uses `cvFolds = 3` with the folds R draws inline (3.5), and a fifth uses a constant `gn` (D7). Rev3.1 (finding 4): three recode fixtures, one per paired rev3.1 key kind (the PD regime key `A' = 1{A = d(W)}`, the CN natural-course key `A' = Delta`, and the RM regime key `A' = Delta 1{A = d(W)}` in sample), each run exactly as 3.5 "Recode pairing" states. Each records the nuisance metric of 3.5 (max absolute difference of the initial `Qr`) and pins `iptw_tmle`, `iptw_os` and the covariance | the fixture's `iptw_tmle` differs from `iptw` by more than 1e-3 |
| W10 weights, clusters, strata | weights: W1 on the weight-tilted support. Clusters: the cluster-summed curve equals the row curve summed per cluster. Strata: each stratum's targeted estimate equals a fit on that stratum's subset, with the same `g` passed in. Rev3: one regime key and one natural-course key are added to each case (Q18) | the weights are non-constant, the clusters have unequal sizes, and the strata have different `eps` |
| W11 constant design | a constant known `g`: `Qr` equals the arm mean in sample and in each cross-fit training fold | asserted |
| W12 range rule | a constructed sample with `psi_1 > 1`: `or` raises the `DataError` text after targeting, and `ate` alone fits | asserted |
| W13 treatment adjustment | a fit with `treatment_adjustment=["W1"]` fits the mechanism on `W1` only, and `model_restrictions` holds the pinned label | asserted |
| W14 regime (rev3, rev3.1) | the 3.1 support (8 points of `W`; 32 rows of `(W, A, Y)`), population probabilities as row weights, and a known rule `d` that sends four points to arm 1 and four to arm 0. Fixed learners return `g~ != g_0`, chosen so that two pairs of points tie in `g~_d` and differ in `g_{0,d}` and in `Q_0(d(W), W)`, with one pair split across `d = 0` and `d = 1`. Run the shipped loop through `interventions=[Rule(d, rule_kind="known")]` to the population fixed point. Assert (a) the round-0 mechanism the shipped loop reads equals the test's `g~_d` row by row (to 1e-15); (b) an **independent expected value**: the test iterates the population fixed point itself in numpy from its own `g~_d` and a saturated `Qr` (score below 1e-13), and the shipped `psi_d` and round-1 `eps_d` equal it to 1e-10 (rev3.1, finding 7); (c) the W1 identity for `g_d` to 1e-12 and `|P_0 D_{Qr*/g*}(g*_d)| < 1e-13`. Variants: a three-arm `d` that uses all three arms; the composite form on the W6 support (S9 x S3), **in sample only**; and the static set `[Static(0), Static(1)]`, which equals the arm fit bit for bit | `eps_d` at round 1 is asserted `> 1e-3`. The remainder is above the 1e-6 floor. The arm-split tie makes the `d = 0` block nonzero, so a mechanism read at the wrong arm fails (a) and (b) |
| W15 natural course (rev3, rev3.1) | the law C l1 support: 18 points `(W, A, Delta, Y)` (3 values of `W`, 2 of `A`, and `Delta = 0`, `(Delta, Y) = (1, 0)`, `(1, 1)`), with population probabilities as row weights (finding 13). Fixed learners return `pi~ != pi_0`, chosen so that two cell pairs tie in `pi~` and differ in `pi_0` and in `Q_0`, with one pair split across `A = 0` and `A = 1`. The pair `(W = 1, A = 0)`, `(W = 2, A = 1)` is excluded, because both have `Q_0 = 0.20`. Run the shipped loop with `estimands=["ey_obs"]` to the population fixed point. Assert (a) the round-0 mechanism equals `pi~` at the realized arm row by row; (b) the independent numpy fixed point from the test's own `pi~` and a saturated `Qr`: the shipped `psi_nc` and round-1 `eps_nc` equal it to 1e-10; (c) `psi_nc(pi*) - psi_0 = P_0[(Qr_{0,pi*} - Qr*)(pi_0 - pi*)/pi*]` to 1e-12, with `psi_0 = sum P_W g Q = 0.494`; (d) zero `fit` calls on a spy treatment learner. Variants: the joint `["ey_obs", "ey0", "par"]` stack, where (a)-(c) hold for the `ey_obs` key, the `ey_obs` key is bit-identical to the scalar fit's, and `par`'s curve equals the `ey_obs` curve minus the `ey0` curve to 1e-12; and complete data, where no S10 key exists and `ey_obs` equals the closed form (sample mean, curve `Y - P_n Y`) bit for bit (finding 10) | `eps_nc` at round 1 is asserted `> 1e-3`. The remainder is above the 1e-6 floor. The joint-stack covariance between `ey_obs` and `ey0` is asserted above 1e-6 |
| W16 stochastic regime (rev3.1) | the 3.1 support, binary `A`, with a known `Stochastic(s, density_kind="known")` whose `s(1 \| W)` is non-degenerate and differs across each tie pair. Fixed learners return `g~ != g_0` with the W1 tie pairs. Per arm key: (a) the round-0 mechanism equals `g~(a \| W)` row by row; (b) the test's own numpy fixed point per arm, with target `s(a \| W) Y` and a saturated `Qr'` by least squares: the shipped `psi_r = sum_a psi'_{r,a}` and each round-1 `eps_a` equal it to 1e-10; (c) the W1 identity per arm key with `Y'_a` in place of `Y`, to 1e-12. Variants: three arms; the composite form on the W6 support (S11 x S3), in sample only; a degenerate `Stochastic` (0/1 density) takes S9 and equals the `Rule` fit bit for bit; and a user `Intervention` declared known with a 0/1 density takes S9 (finding 11) | each `eps_a` at round 1 is asserted `> 1e-3`. `s` differs within each tie pair, so the target `s(a \| W) Y` and the target `Y` give `Qr'` values that differ by more than 1e-3 on the tied points |
| W17 cross-fitted missing treatment (rev3.3) | the W6 support (missing `Y` and `A`, `pi_A` depending on `A`) with two fixed folds and fitted saturated factor learners. Assert (a) the composite mechanism the shipped loop reads equals, row by row (1e-15), the product of the three factor fits made on the other fold, computed by the test in numpy; (b) an independent expected value: the test runs the cross-fitted loop itself (out-of-fold composite, saturated `Qr` on the primary folds, pooled tilt) and the shipped `psi` and round-1 `eps` equal it to 1e-10; (c) the score is below the fit's tolerance | the two folds' factor fits differ by more than 1e-3 on some cell (asserted), so a composite built from full-sample fits fails (a) and (b). Round-1 `eps` is asserted `> 1e-3` |

### 3.3 Mutation controls

Take a hash-verified backup first. Run one mutation process at a time in the worktree. Record each
result in `X21-progress.md`.

| id | mutation | must fail |
| --- | --- | --- |
| M1 | drop the targeting (`eps = 0`) | W1, W2, W9 (`iptw_tmle`) |
| M2 | flip the sign of `D_g` in the curve | W3, W9 (cov) |
| M3 | fit `Qr` on every row, not only where `I_k = 1` | W1, W6, W9 |
| M4 | one shared tilt of `g1` at two arms | W5, W9 |
| M5 | keep the initial `Qr` (no refit after each step) | W1 (fixed-point identity), W9 |
| M6 | evaluate the one-step form at `g*` | W4, W9 (`iptw_os`) |
| M7 | drop `Delta_A` from the composite indicator | W6, W9 (missing data) |
| M8 | no clip after the fluctuation | W8 |
| M9 | regress `Qr` on the support point (`W`) instead of on `g` | W1, W4 |
| M10 | drop the weights from the fluctuation | W10 (weights) |
| M11 | one tilt over all strata | W10 (strata) |
| M12 | skip the constant-design branch | W11, W9 (constant `gn`) |
| M13 (rev3) | drop the regime tilt (`eps_r = 0` for regime keys only) | W14 (b) (`psi_d` and round-1 `eps_d` against the independent fixed point) and (c) (the score) |
| M14 (rev3) | drop the natural-course tilt (`eps_nc = 0`) | W15 (b) and (c) |
| M15 (rev3) | read the regime mechanism at arm 1 on every row (`g_r = g(1 \| W)`), the block that vanishes when `d` is constant | W14 (a) and (b) on the arm-split tie and the three-arm variant, and the static variant through `Static(0)`. The identity (c) alone cannot see it (rev3.1, finding 7) |
| M16 (rev3) | divide the natural-course key by the arm composite `g(A \| W) pi(A, W)` in place of `pi(A, W)` | W15 joint-stack variant, (a) and (b). It runs on the joint stack, because the scalar fit fits no treatment model and would fail only by an exception |
| M17 (rev3.1) | drop the stochastic-regime tilt (`eps_a = 0` for S11 keys only) | W16 (b) and (c) |
| M18 (rev3.1) | regress `Qr'` on the target `Y` in place of `s(a \| W) Y` (the known weight vanishes from the reduced regression) | W16 (b) |
| M19 (rev3.3) | build the cross-fitted composite from full-sample factor fits in place of out-of-fold fits | W17 (a) and (b) |

M13, M14 and M17 are unit-level proofs on the witnesses. The study cells do not run mutated code. Their
`targeting_necessity` pairs (3.5) measure the same failure on the untargeted estimate, which every
fit publishes.

### 3.4 Refusal, keyword and surface tests

- `tests/unit/test_adaptive_iptw_refusals.py`: R1, R2b, R3-R20 and the range rule, each with
  its message and type, and zero spy-learner fits for the pre-fit ones. Rev3 adds: a
  deterministic regime on a continuous dose meets R1, the natural course with `treatment_delta=`
  meets the shipped gate, and the deterministic regime and the natural course each fit (no
  refusal). Rev3.1 adds: R17 and R19 with their texts (rev3.3: R17 with a missing treatment;
  a cross-fitted fit with `treatment_delta=` fits); a known mechanism with
  `treatment_delta=` meets the shipped gate; an in-sample fit with `treatment_delta=` fits; a
  known stochastic regime fits (S11); and the route edge cases of finding 11 (a degenerate
  `Stochastic` and a user `Intervention` declared known with a 0/1 density each take S9). A test
  pins `"adaptive_iptw"` in the method tuple of `missing_treatment_refusal`, and the A2 replay
  shows TMLE and DRTMLE unchanged. One test per row of the keyword inventory (2.1) asserts
  "applies" by fitting, or the named refusal.
- `tests/unit/test_adaptive_iptw_surface.py`: build a small binary fit and a three-arm composite
  fit. Call every public method of the result, `result.diagnostics`, `result.sensitivity` and
  `assess()` with minimal arguments. Assert a value, or `CapabilityError` with the table text.
  Never `AttributeError`, `RuntimeError`, `ValueError` or `NotImplementedError`. Also assert that
  `capabilities()` agrees with the calls in both directions.
- `tests/unit/test_adaptive_iptw_api.py`: `AdaptiveIPTWMethod` round-trips through the study API.
  `available_methods` agrees with the fit for every capability cell. `extra["adaptive_iptw"]`
  pickles. The default estimands are the mean-group defaults on the arm axis and
  `("ey_regime", "ate_regime")` on the regime axis (finding 3). A cross-fitted continuous
  outcome fits without `q_bounds`.
- `test_registry.py` needs no new target row. Add an `evidence.md` "Estimator variants" row. It
  names the instruments above and the blind spots: a fixed-basis `Qr`; laws with a bounded
  propensity; the declared perturbation instrument (3.5); and law P, where `Q_0 = Qr_0`. Rev3
  and rev3.1 blind spots: one known rule and one stochastic regime on law PD (S9, S11) (rev3.2:
  the effect-modified PD outcome separates every regime truth from the static arms and from the
  other regime by 39 to 159 Monte Carlo SE, design item 6);
  law C l1 for S10 and the RM cell, where `pi` is injective over the six cells and the declared
  saturated bases reach `Qr_0 = Q_0`, so the S10 curve is the EIF at the declared learner's
  limit and the population remainder is exactly zero (finding 2: those cells measure calibration
  and necessity, not C3); law PD, where the targeted remainder is about 0.0006 SD, so PD cannot
  measure a C3 failure either (finding 9); and no cross-fitted missing-treatment or
  missing-outcome regime cell, because both are refused (F21). Rev3.2 (Q18): regime and
  natural-course keys under `weights=`, `id=` or `strata=` are "witness-covered, no dedicated
  cell" (W10). The same steps are validated on arm keys by the WT, CL and ST cells.
- Rev3.2 (Q19): `test_adaptive_iptw_refusals.py` pins R20 with each known-mechanism form, and a
  test shows that TMLE and DRTMLE still meet the shipped known-mechanism branch.
- Rev3: `test_adaptive_iptw_surface.py` adds a regime fit and a natural-course fit to the sweep.
  `test_adaptive_iptw_api.py` checks that `available_methods` agrees with the fit on the regime
  axis and for `ey_obs` beside `delta=`. W10 gains one regime key and one natural-course key
  (strata: each stratum's estimate equals the subset fit). A unit test pins the per-key binary
  solver bit-identical to `solve_armwise_bounded_mechanism` for complete-data arm keys, over the
  cases and fields of 2.3 (finding 14).
- Rev3.1 (finding 15): add the four AdaptiveIPTW kinds (arm, deterministic regime, stochastic
  regime, natural course) to `KINDS` in `tests/unit/_capability_sweep_support.py`, so that
  `test_capability_row_sweep.py` covers them, as `docs/architecture-invariants.md` requires.
  `test_adaptive_iptw_surface.py` also adds a stochastic-regime fit and an in-sample
  missing-treatment fit.
- Rev3.1 (finding 5): a unit test pins the `ey_obs` key bit-identical between the scalar fit and
  the joint `["ey_obs", "ey0", "par", "paf"]` fit on one sample, so the joint CN cell also covers
  the scalar path.

### 3.5 Registered study `adaptive-iptw`

Modules: `tests/studies/canonical_adaptive_iptw.py` (the runner),
`tests/studies/adaptive_iptw_properties.py`, and `tests/canonical/adaptive_iptw/` (`draw_folds.R`,
`run_study.R`, `print_fixtures.R`, `regenerate.py`, `README.md`). The study reuses the image
`cleverly-drtmle-reference:538a3a2` from `tests/canonical/drtmle/Dockerfile` without change. It
records the new runner hashes in `reference_sha256`, which the gate checks. It has its own
`StudyRecord` and its own seed. It imports the laws, not another study's samplers. The policy is
`reporting`, declared in the record before the run.

**Cross-fit pairing (finding 2; the orchestrator's honesty requirement).** `adaptive_iptw` draws
its folds inline with `split(sample(seq_len(n)), rep(1:cvFolds, length = n))`
(`adaptive_iptw.R:129`). It never calls `make_validRows`, so the DR-TMLE runner's patch does not
reach it. X21 does not patch the package. Instead, **R draws the folds, and Python uses them**:

1. Phase 0 (R, `draw_folds.R`): for each paired cross-fitted replicate, set `RNGkind` to the R
   4.5.2 defaults, call `set.seed(r_seed)`, evaluate exactly that expression, and write the fold
   vector. `r_seed` comes from `stream_seed(record, "r-folds", replicate)`.
2. Phase 1 (Python): fit `g` and `AdaptiveIPTW` with those folds (the `FixedFoldDRTMLE` pattern,
   `canonical_drtmle.py:216`), and write `gn` (out of fold).
3. Phase 2 (R, `run_study.R`):
   - Assert that the redrawn vector under `set.seed(r_seed)` equals the supplied one.
   - Call `set.seed(r_seed)` again, then `adaptive_iptw(..., gn = ..., cvFolds = K)` at once.
     With `gn` supplied, nothing consumes the generator before line 129. `match.call`,
     `length(Y)` and the lazy defaults draw nothing.
   - Independent check on every replicate: rebuild the initial cross-fitted `Qr` by hand. Fit one
     `glm` per fold and arm on the supplied folds, and compare with `fit$iptw_os_nuisance$Qrn` to
     1e-10. A mismatch stops the run. This proves that the inline draw equals the supplied folds.
   - With `gn` supplied, R cross-fits only `Qr`. The page states this.

The in-sample cells pair at `cvFolds = 1`. The fold law (a uniformly random balanced partition)
is the same as `random_partition`'s, and the page states that the paired and calibration cells
on law P draw their folds from R.

**Recode pairing (rev3.1, orchestrator decision Q15, review finding 4).** S9 and S10 are Theorem 1
on a recoded binary treatment, so `drtmle::adaptive_iptw` estimates the same quantity when it is
given that treatment. drtmle's mean is `mean(1{A' = a_0} Y/gn)` with indicator-only bookkeeping
(`adaptive_iptw.R:161-168`), and its tilt and curves are the X21 formulas with `A'` in place of
`I_k`. With `gn` supplied, drtmle fits no mechanism, so the only nuisance it fits is the initial
`Qr`, by `stats::glm(..., family = family)` at the default `glm.control` (`estimate.R:1160-1180`).

| rev3.1 key | R call | notes |
| --- | --- | --- |
| PD regime `d` (S9, cross-fitted) | `A' = 1{A = d(W)}`, `a_0 = 1`, `gn = g_d` (Python's out-of-fold value), `cvFolds = 10` with the phase-0 R folds | `family = binomial()` explicit |
| PD `Static(0)` (S9, cross-fitted) | a second call on the original `A`, `a_0 = 0`, `gn = g(0 \| W)`, the same folds | two overlapping indicators cannot share one `A` |
| CN `ey_obs` (S10, cross-fitted) | `A' = Delta`, `W' = (A, W)`, `Y` with `NA` where `Delta = 0`, `a_0 = 1`, `gn = pi` (out of fold), `cvFolds = 10` with the phase-0 R folds | `DeltaY` defaults to `!is.na(Y) = Delta`, so the indicator is `Delta`. `Y` holds `NA`, so drtmle's default family becomes `gaussian()`: pass `family = binomial()`. With `gn` supplied no response model is fitted |
| CN `ey0` (S3, cross-fitted) | the standard composite call: `A`, `Y` with `NA`, `a_0 = 0`, `gn` = Python's composite `g(0 \| W) pi(0, W)` | as the W9 missing-data fixture |
| RM regime `d` (S9 x S3, in sample) | `A' = 1{A = d(W)}`, `Y` with `NA` where `Delta = 0`, `a_0 = 1`, `gn` = Python's composite `g_d pi(d(W), W)`, `cvFolds = 1` | `family = binomial()` explicit |
| MA arms (S3 with missing `A`, in sample; rev3.3 also cross-fitted) | the standard composite call: `A` with `NA` where `Delta_A = 0`, `Y` with `NA`, `a_0 = c(0, 1)`, `gn` = Python's composite (out of fold when cross-fitted), `cvFolds = 1`, or `cvFolds = 10` with the phase-0 R folds | as the W9 missing-`A` fixture |
| S11 arm keys (PD cross-fitted, RM in sample) (rev3.2, Q20) | one call per arm `a`: the original `A`, `a_0 = a`, `Y' = g*(a \| W) Y` (with `NA` where `Delta = 0` on RM), `gn` = Python's `g(a \| W)` (out of fold on PD, the composite on RM), `family = gaussian()`, `glm_Qr` the declared cubic (PD) or quadratic (RM) least-squares formula | the gaussian `glm` is the least-squares `Qr'` X21 fits. The tilt of `g` is logistic whatever the family. `ey_regime[s]` and `ate_regime[s]` SEs come from the summed rebuilt arm curves |

Every call passes `glm_Qr` as the declared basis formula of its law (3.5 laws table), with
`tolIC = 1e-8` and `maxIter = 100` (D3). drtmle returns covariances, not curves. So the runner
rebuilds each key's curve from `iptw_tmle_nuisance` (`gn` star and `QrnStar`) and
`iptw_os_nuisance`, and it computes the SEs of `ate_regime`, `par` and `paf` from the stacked
rebuilt curves. The page declares those SEs a runner computation, not drtmle output. The runner
asserts that each rebuilt single-key variance equals drtmle's `cov` to 1e-10 before it uses the
curves.

Nuisance gate (the orchestrator's 1e-8 rule). The metric is the maximum absolute difference
between Python's initial out-of-fold `Qr` and `iptw_os_nuisance$Qrn`, on the same rows and folds.
The threshold is 1e-8, fixed now, before D3. It runs in two places, never in the design test
(which does not fit and has no R image): the C2 recode fixtures (W9), and the pre-declaration R
probe D2a, on the D2 smoke draws (20 per paired rev3.1 cell). A key whose maximum exceeds 1e-8 in
either place stays truth-only. The declaration commit records which keys are paired and why any
key is not, before D3. A key that passes is paired by the shipped paired-difference rule.

Laws:

| id | law | `Q_0 = Qr_0`? | `g` learners | `Qr` learner (both implementations) |
| --- | --- | --- | --- | --- |
| P | Benkeser et al. (2017) paper law (`canonical_drtmle` law: `W1 ~ U(-2, 2)`, `W2 ~ Bern(0.5)`, `logit g = -W1 + 2 W1 W2`, `logit Q = 0.2 A - W1 + 2 W1 W2`). Truth from the existing quadrature `truth()` | **yes**: `Q_0(1, W) = expit(0.2 + logit g_1(W))` and `Q_0(0, W) = 1 - g_0(W)`, so `Qr_0 = Q_0` and the curve is the EIF | `correct`: logistic GLM with W1:W2. `rate`: the same GLM plus `2 n^(-1/3) (1 + W2)` on the logit, with `n` the cell's declared size. `wrong`: main-terms GLM (control). `flexible`: `HistGradientBoostingClassifier(max_iter=100, learning_rate=0.1, max_leaf_nodes=8, min_samples_leaf=40, early_stopping=False, l2_regularization=0.0)`, with `gn` clipped to `[0.01, 0.99]` | logistic GLM on `logit(g)`, which is exact on this law |
| M | `multi_arm_common.law()` (`MultiArmDGP`), as `canonical-multi-arm-drtmle`. The outcome uses `w[:, 2]` and `g` does not | **no**. The design test reports `L2(Q_0 - Qr_0)` per arm | `correct`: `LogisticRegression(C=1e6)` multinomial. `rate`: the same plus `2 n^(-1/3) (1 + W_1)` added to the logit of each non-reference arm | logistic GLM on `logit(g)`, `logit(g)^2`, `logit(g)^3`. The design test reports the basis's exact L2 error to `Qr_0` |
| C | `mar_arm_indexed_laws` l1 (binary, missing `Y`) and l3 (three arms, missing `Y`; rev3.1 correction, finding 18: no `LAWS` entry sets `pi_treatment`, so neither law has a missing treatment), as `composite-missing-drtmle` | likely yes (finite `P_W`; the design test checks injectivity of `g_c`) | the laws' oracle mechanisms | the cubic basis. On a finite support with at most 4 points per arm it may be exact, and the design test says so |
| WT | `weighted_point_common` law, with fixed known weights | as reported | its correct GLM | the cubic basis |
| CL | `clustered_unequal_laws`, unequal sizes, about 200 clusters | as reported | its correct GLM | the cubic basis |
| ST | `stratified_law`, its declared strata | as reported | its correct GLM | logistic GLM on `logit(g)` per stratum |
| PD (rev3, rev3.1, rev3.2) | rev3.2: law P's covariates and treatment mechanism with an effect-modified outcome, `logit Q(a, W) = -W1 + 2 W1 W2 + a (0.2 + W1)` (law P is the same formula without `a W1`; `Q(0, W) = g_1(W)` is unchanged). Three regimes in one fit: `Static(0)` (name `"never"`, the reference), the known rule `d(W) = 1{W1 > 0}` (`Rule(..., name="treat if W1 > 0", rule_kind="known")`, S9), and the known stochastic regime `s(1 \| W) = expit(W1)` (`Stochastic(..., name="treat w.p. expit(W1)", density_kind="known")`, S11). Truths by quadrature in the runner module (rev3.2 probe): `E Y(never) = 0.500000`, `E Y(1) = 0.536965` (not a fit key), `E Y(d) = 0.601005`, `E Y(s) = 0.562006` | **no** for `d` and `s` (the level sets of `g_d` and `g_a` pair points with different `Q_0` and `s`). Curve SDs at the declared basis limits: `never` 0.748, `d` 0.805, `s` 0.793 | rev3.2 `rate_scaled`: the correct GLM with its logit scaled, `logit g1_n = (1 + 2 n^(-1/3)) logit g1`. For a binary treatment this gives `logit g_k,n = (1 + eps) logit g_k` for every arm and every rule, so each key's perturbed mechanism is a monotone function of its true mechanism. The rev3.1 `rate_regime` offset is withdrawn (Rev3.2 table) | the cubic basis on `logit(g_k)`, logistic for S9 keys and least squares for S11 keys. The design test reports its L2 error to `Qr_0` |
| CN (rev3, rev3.1) | law C l1 (`mar_arm_indexed_laws.LAWS["l1"]`), a joint fit of `ey_obs`, `ey0`, `par` and `paf` (finding 5). Truths (exact): `ey_obs = 0.494`, `ey0 = 0.380`, `par = 0.114`, `paf = 0.230769` (the shipped `paf = par/ey_obs`; A1 confirms the definition) | **yes**: `pi` is injective over the six cells and the `ey0` composite over three, and both bases are saturated, so each curve is the EIF at the declared learner's limit (curve SDs 0.772 and 1.063) | `rate_response`: a saturated logistic on the six `(W, A)` cells plus `2 n^(-1/3) (1 + A)` on the logit of `pi`; treatment: a saturated logistic on the three `W` cells | rev3.1 (finding 2): an unpenalized logistic basis of degree 5 in `logit(pi)` for the `ey_obs` key (saturated on six values; the review probe gives population remainders of about 1e-14), and degree 2 in `logit` of the composite for the `ey0` key (three values). R gets the same `glm_Qr` formulas. Under cross-fitting the out-of-fold `pi` values form six clusters; the design test asserts that the smallest gap between cluster logits (0.25) exceeds 5 times the fold-to-fold SD of the fitted logit at the declared n |
| RM (rev3.1, Q16) | law C l1 with the known rule `d(W) = 1{W != 0}` (S9 x S3) and the known stochastic regime `s(1 \| W) = (0.2, 0.8, 0.8)` for `W = 0, 1, 2` (S11 x S3), one fit, **in sample** (R17 forbids the cross-fitted form). Truths (exact): `E Y(d) = 0.390`, `E Y(s) = 0.428`, `ate_regime[s] = 0.038` against the reference `d` | **yes**: the composite `g_d = (0.15, 0.36, 0.20)` and each arm composite take three distinct values (asserted), and the bases are saturated | treatment: a saturated logistic on the `W` cells plus `2 n^(-1/3) (2 d(W) - 1)` on the logit of `g_1`; response: a saturated logistic on the `(W, A)` cells | a degree-2 basis in `logit` of the composite, logistic for the `d` key and least squares for the S11 keys (saturated on three values; the review probe gives remainders of about 1e-14 for `d`) |
| MA (rev3.1, finding 18) | `tests/discrete_law_composite.TWO` (binary; missing `Y` and `A`, with `pi_A` depending on `A`), `ey0`, `ey1`, `ate`, in sample and (rev3.3) cross-fitted, two fits on the same draws. Truths from `TWO.truth(name)` | **yes** (finite support; the design test asserts that each arm composite takes three distinct values) | in sample: the oracle factor learners the `drtmle_composite` study uses (A1 names them), so the composite equals the law's. Cross-fitted: a saturated logistic on the `W` cells for each of the three factors, fitted per training fold | a degree-2 logistic basis in `logit` of each arm composite (saturated) |

Cells. Every cell fits once per draw and publishes both forms and the untargeted estimate. The
property families reuse the shipped verdict functions and the shipped `Margins()` defaults unless a
row says otherwise. Every positive calibration cell is **cross-fitted** (`cross_fit=True`,
`n_folds=10`; 5 on M). Only the `insample_*` cells fit in sample.

| family / cell | role | law, scenario, n, R | rule |
| --- | --- | --- | --- |
| paired equivalence | n/a | P correct, rate, wrong, flexible (cross-fit, R folds; the first 800 draws of each); P `insample_correct` (800); M correct and rate (5 R folds, n = 2,000, 800); C l1 and l3 in sample (n = 2,000, 800 each); C `composite_l1_crossfit` (R folds, 800); ST per-stratum subsets (800) | the shipped paired-difference rule (`paired_difference_margin_sd` 0.15) on the `iptw_tmle` and `iptw_os` estimates and SEs |
| `interval_calibration/correct` | positive | P correct, n = 3,000, R = 2,400 | shipped bands (SE ratio [0.93, 1.07], coverage [0.92, 0.98]) for `ey0`, `ey1`, `ate`, `par`, `paf` (targeted) |
| `interval_calibration/rate` | positive | P rate, n = 3,000, R = 2,400 | the same (targeted) |
| `interval_calibration/rate_reduced` | positive | M rate, n = 2,000, R = 800 | the same (targeted). This is the cell that uses `Q_0 != Qr_0` |
| `interval_calibration/three_arm`, `/composite_l1`, `/composite_l3`, `/composite_l1_crossfit`, `/weighted`, `/clustered`, `/stratified` | positive | M correct; C; WT; CL; ST; R = 800 each | the same (targeted) |
| `interval_calibration/wrong_mechanism` | control | P wrong, R = 800 | must fail coverage (probe: bias about 10 SD) |
| `simultaneous_coverage/arms_band` | positive | P correct, the 2,400 draws | the shipped simultaneous-band rule over `ey0`, `ey1`, `ate` |
| `targeting_necessity` (`ey0`, `ey1`, `ate`; `__targeted` against `__untargeted`) | positive and control | P rate, the calibration draws, paired by replicate | `necessity_verdicts` with a declared displacement threshold of 1.0 |
| `root_n_and_efficiency` (`n_500`, `n_1500`, `n_4500`) and `root_n_rate` | positive | P rate, R = 800 per size, cross-fitted | the shipped families. The perturbation shrinks with each declared `n` |
| `interval_calibration/one_step_correct`, `/one_step_three_arm`, `/one_step_composite_*` | positive (**not** pre-routed) | the same draws as their targeted twins | the same bands. A red cell gets a "defect suspected" owner row |
| `interval_calibration/one_step_rate`, `/one_step_rate_reduced` | reporting, **pre-routed** | P rate, M rate | the same bands |
| `interval_calibration/flexible`, `/one_step_flexible` | reporting, **pre-routed** | P flexible, R = 800 | the same bands |
| `interval_calibration/regime` (rev3, rev3.1, rev3.2) | positive (**not** pre-routed) | PD `rate_scaled`, cross-fit (10 R folds), n = `N_PD`, R = 800 | the shipped bands for `ey_regime[never]`, `ey_regime[treat if W1 > 0]` and `ate_regime[treat if W1 > 0]` (targeted), against the quadrature truths |
| `interval_calibration/stochastic_regime` (rev3.1, major 6) | positive (**not** pre-routed) | the PD fits (the same draws and fits; S11 is the third regime) | the shipped bands for `ey_regime[treat w.p. expit(W1)]` and its `ate_regime` against `never` |
| `interval_calibration/natural_course` (rev3, rev3.1) | positive (**not** pre-routed) | CN joint, cross-fit (10 R folds), n = `N_CN`, R = 800 | the shipped bands for `ey_obs`, `ey0`, `par` and `paf` (targeted), against 0.494, 0.380, 0.114 and 0.230769. This is the S10 x S2 cell (finding 5) |
| `interval_calibration/insample_regime_missing` (rev3.1, Q16) | positive (**not** pre-routed) | RM, in sample, n = `N_RM`, R = 800 | the shipped bands for `ey_regime[d]`, `ey_regime[s]` and `ate_regime[s]` (targeted), against 0.390, 0.428 and 0.038 |
| `interval_calibration/missing_treatment_crossfit` (rev3.3) | positive (**not** pre-routed) | MA, cross-fit (10 R folds), the `insample_missing_treatment` draws, n = `N_MA`, R = 800 | the shipped bands for `ey0`, `ey1` and `ate` (targeted), against `TWO.truth` |
| `interval_calibration/insample_missing_treatment` (rev3.1, finding 18) | positive (**not** pre-routed) | MA, in sample, n = `N_MA`, R = 800 | the shipped bands for `ey0`, `ey1` and `ate` (targeted), against `TWO.truth` |
| `targeting_necessity` (rev3.1 rows: `<cell>__targeted` against `<cell>__untargeted` for `regime`, `stochastic_regime`, `natural_course` and `insample_regime_missing`) | positive and control | the cells' own draws, paired by replicate | `necessity_verdicts` with the declared displacement threshold of 1.0, on `ey_regime[treat if W1 > 0]`, `ey_regime[treat w.p. expit(W1)]`, `ey_obs`, and the RM `ey_regime[d]`. Only keys that pass design item 1 get a row: the RM S11 key and the MA cell have none (3.5 sizing) |
| paired equivalence (rev3.1, Q15; rev3.2, Q20) | n/a | PD `d`, `never` and S11 arm keys; CN `ey_obs` and `ey0` keys; RM `d` and S11 arm keys; MA arms, in sample and (rev3.3) cross-fitted. Each only if it passes the D2a nuisance gate | the shipped paired-difference rule on the `iptw_tmle` and `iptw_os` estimates and the SEs. `ate_regime`, `par` and `paf` pair through the rebuilt curves |

Rev3 and rev3.1 cells have no one-step verdict cell. Each fit still publishes the one-step
estimate. A red rev3.1 cell gets an owner row and a diagnostic reading after the run, under the
Q5 rule (it is not pre-routed). The two `insample_*` rev3.1 cells are in sample by necessity
(R17) or by design (MA's in-sample twin), so they are named as the rev2 rule for in-sample
cells requires. Method-evidence
scope (finding 9, rev3.2 values): under `rate_scaled` the reference `never` key is also biased
untargeted (displacement +3.05 SD at n = 2,000), and PD's targeted remainders are at most
0.006 SD, so PD measures calibration and necessity, not a C3 failure.

**Pre-declared routing (orchestrator decision Q5).** Only the four pre-routed cells above may be
read as finite-sample without a new diagnostic. The declared reading for the one-step rate cells
and `one_step_flexible`: "the one-step curve is evaluated at the untargeted `g_n`. Its SE error is
first order in `‖g_n - g_0‖`, which the declared `n^(-1/3)` perturbation (or the flexible learner)
sets near 10% at n = 3,000." The declared reading for `flexible` (targeted): "the declared
gradient-boosting learner has no proven `o(n^(-1/4))` rate on law P, so C3 is not guaranteed for
it." Every other red cell, one-step or targeted, gets an owner row and a diagnostic reading
**after** the run under the "Red-cell owners" rules. No budget, margin, law, learner or size
changes after a verdict.

Design test `tests/unit/test_adaptive_iptw_study_design.py` (before the declaration commit; it
does not fit):

- Control discrimination: the exact first-order bias slope of the untargeted IPTW on law P by
  quadrature (probe: arm 0 about 0.31 and arm 1 about -0.21 per unit of logit shift), times the
  declared `1 + W2` direction. It asserts that the control is discriminated, and that the
  displacement reaches 1.0, with probability at least 0.95 at R = 800 and n = 3,000. Probe: the
  untargeted bias is 4.2 SD (arm 0) and 3.1 SD (arm 1).
- The C3 remainder: the exact `P_0[(Qr_{0,g*} - Qr*)(g_0 - g*)/g*]` (the W1 identity), at the
  population limit of the perturbed and then targeted `g`, in SD units, at each ladder size, on
  laws P and M. Assert below 0.1 SD at the calibration size.
- The one-step SE ratio by quadrature: `sqrt(P_0 IC(g_n)^2 / P_0 IC(g_0)^2)` at the declared
  perturbation, published before the run. Review probe: arm 1 0.851, 0.894 and 0.928 at
  n = 500, 3,000 and 8,000, and arm 0 1.191, 1.119 and 1.094.
- Monte Carlo errors: the coverage SE at R = 2,400 is 0.0044 (99% half-width 0.0115). The SE-ratio
  relative error is `1/sqrt(2R)` (1.44%). The bias in SD units has a 99% half-width of 0.053.
  Assert that each half-width fits inside its band around the probe values.
- `L2(Q_0 - Qr_0)` and the `Qr`-basis L2 error, per law and arm.
- The probability that a binary arm mean leaves `(0, 1)` at each declared n (negligible).
- `g_bounds = (0.01, 0.99)` never binds on law P under correct, rate or wrong. `g` lies in
  (0.119, 0.881), and the largest perturbation at n = 500 is 0.50 on the logit.
- Rev3.1 sizing of `N_PD`, `N_CN`, `N_RM` and `N_MA` (computed here, not copied from a sibling
  cell). For each rev3.1 cell, on the exact law (quadrature for PD, exact sums for CN, RM and
  MA), at each `n` of the declared grid {2,000, 3,000}. The grid floor is 2,000, the size of the
  law M and law C cells, because nothing checks the finite-sample SE ratio at 1,000 rows over 10
  folds and the rev3.1 cells are not pre-routed (finding 8).
  1. Necessity power, for each key with a `targeting_necessity` row. The untargeted displacement
     is `sqrt(n) * bias_n / sd`, with `bias_n` the exact first-order bias of the untargeted IPTW
     under the declared perturbation and `sd` the curve SD **at the declared learner's
     population limit** (finding 2). With R = 800, the mean displacement has an SE of
     `1/sqrt(800) = 0.035`. Assert `P(displacement >= 1.0) >= 0.95`, which needs a true
     displacement of at least 1.058. A key that fails at every grid value gets no necessity row,
     decided here, before D3.
  2. The C3 remainder, for each key. Compute `P_0[(Qr_{0,g*} - Qr*)(g_0 - g*)/g*]` at the
     population limit of the perturbed, then targeted, mechanism, with `Qr*` the population
     limit of the **declared** basis of 3.5 (the W1 identity, with `g` read as `g_k`). Assert
     below 0.1 SD. With the saturated bases of CN, RM and MA it is zero to rounding.
  3. Bounds. No key's mechanism meets `g_bounds` or the response bound under the perturbation.
     Planning check: `logit g_d` stays in [-2.4, 2.4] on PD at n = 2,000, and `pi >= 0.25` on
     l1.
  4. Monte Carlo. At R = 800, the coverage 99% half-width is 0.0199, inside the [0.92, 0.98]
     band around 0.95. The SE-ratio 99% half-width is `2.576/sqrt(1,600) = 0.064`, inside
     [0.93, 1.07].
  5. Identifiability of the saturated bases: the distinct-value counts of 3.5 (six for CN
     `ey_obs`, three for each l1 and MA composite, before and after the perturbation), and the
     CN cluster-gap check. Rev3.3: the same cluster-gap check for each MA arm composite under
     the fitted factor learners of the cross-fitted cell.
  6. Regime separation (rev3.2, orchestrator decision). For each regime cell (PD and RM), each
     regime truth differs from the static-arm truths `E Y(0)` and `E Y(1)` and from every
     other regime truth of the cell by at least 3 Monte Carlo SE, with
     `MC SE = max(curve SD of the pair) / sqrt(n R)`. Rev3.2 probe, PD at n = 2,000:
     `d`-`never` 159, `d`-`always` 101, `s`-`never` 99, `s`-`always` 39, `d`-`s` 61. RM at
     n = 3,000 (exact sums): `d`-`never` 14 (0.390 against 0.380), `s`-`never` 70,
     `d`-`s` 54, and at least 240 against `always` (0.590).

  Each `N_` constant is the smallest grid value at which every key with a necessity row passes
  item 1 and every key passes items 2, 3, 5 and 6. The design test fails if no grid value passes, and the
  plan then changes before D3, never after a verdict. Planning probes for items 1 and 2 (not
  evidence; `_x21_rev32_design_probe.log` for PD, the review's `_x21_rev3_review_probe.log` and
  `_x21_rev31_design_probe.log` for the rest):

  | cell, key | n = 2,000 | n = 3,000 | curve SD | item 1 | item 2 (review probe) |
  | --- | --- | --- | --- | --- | --- |
  | PD, `ey_regime[never]` (no necessity row) | +3.05 | +3.21 | 0.748 | n/a | -0.001 SD |
  | PD, `ey_regime[treat if W1 > 0]` | displacement +2.08 | +2.18 | 0.805 | passes | +0.006 SD |
  | PD, `ey_regime[treat w.p. expit(W1)]` (S11) | +1.98 | +2.07 | 0.793 | passes | +0.001 SD |
  | CN, `ey_obs` | 3.31 | 3.60 | 0.772 (degree-5 limit = EIF) | passes | about 1e-14 |
  | CN, `ey0` (no necessity row) | 1.19 | 1.28 | 1.063 | n/a | zero (saturated) |
  | RM, `ey_regime[d]` | 1.03 (detection 0.78) | 1.11 (0.999) | 1.086 | passes at 3,000 only | about 1e-14 |
  | RM, `ey_regime[s]` (S11; no necessity row) | 0.47 | 0.52 | 0.890 | fails at both | zero (saturated) |
  | MA (oracle factors; no necessity row) | n/a | n/a | from `TWO.eif` | n/a | zero (saturated) |
  | MA cross-fitted (rev3.3; fitted saturated factors, no perturbation, no necessity row) | n/a | n/a | from `TWO.eif` | n/a | zero (saturated, items 2-5 set `N_MA`) |

  Planning values: `N_PD = 2,000`, `N_CN = 2,000`, `N_RM = 3,000` and `N_MA = 2,000`. History
  of the PD perturbation: the undirected `(1 + W2)` offset gives a displacement of 0.530 at
  n = 1,000 and 0.504 at n = 3,000 (`_x21_rev31_design_probe.log`), below the floor. The rev3.1
  directed offset passes item 1 but fails item 2 for the arm keys: on the rev3.2 PD outcome the
  targeted remainder is -0.28 SD for `never` and -1.84 SD for the S11 key at n = 2,000
  (`_x21_rev32_design_probe.log`), because the offset moves an arm key's mechanism off its own
  level sets. The scaled-logit perturbation passes both items for every key.
- Rev3.1: `L2(Q_0 - Qr_0)` and the declared-basis L2 error for every rev3.1 key.

Planning and review probes (not evidence; `_x21_sim_probe.py` and `_x21_review_probe.py`, in
sample, n = 3,000):

| scenario | arm | untargeted bias/SD | targeted bias/SD | targeted SE ratio | targeted coverage | one-step SE ratio | one-step coverage |
| --- | --- | --- | --- | --- | --- | --- | --- |
| correct | 0 | 0.02-0.04 | 0.02-0.04 | 1.009-1.020 | 0.941-0.953 | 0.998 | 0.941-0.956 |
| correct | 1 | 0.01-0.02 | 0.01-0.02 | 0.976-1.061 | 0.946-0.961 | 1.023 | 0.946-0.960 |
| rate (c = 2) | 0 | 4.19-4.27 | -0.04 to -0.07 | 1.028-1.038 | 0.949 | 1.119 | 0.969-0.971 |
| rate (c = 2) | 1 | -3.03 to -3.29 | 0.04-0.06 | 0.981-1.061 | 0.941-0.959 | 0.894 | 0.916-0.933 |
| wrong | 0 and 1 | about 10 | about 10 | 1.01-1.04 | 0.000 | n/a | 0.000 |

The directed perturbation `1 + W2` is partly absorbed by the `H` tilt. `L2(g* - g_0)` over
`L2(g_n - g_0)` is 0.44 for arm 1 and 0.77 for arm 0. So the targeted SE ratio partly reflects
that direction. The method-evidence page states the instrument's scope: it tests C3 at a declared
rate with an exact first-order bias. It does not test C1, (E) or (S). Law M's rate cell and the
flexible cell carry the rest.

Budget (finding 16; rev3.1 re-estimate, including the R calls):

| part | Python fits | R `adaptive_iptw` calls |
| --- | --- | --- |
| rev2 cells | 16,000 | 9,600 (with the per-stratum subsets and the `Qr` check) |
| PD (cross-fit, n = 2,000; four keys: `never`, `d`, and two S11 arm keys) | 800 | 3,200 (the `d` recode, the `never` call, and two S11 arm calls) |
| CN joint (cross-fit, n = 2,000; `ey_obs` and `ey0` keys, treatment model fitted) | 800 | 1,600 (the `ey_obs` recode and the `ey0` composite call) |
| RM (in sample, n = 3,000; `d` and two S11 arm keys) | 800 | 2,400 (the `d` recode and two S11 arm calls) |
| MA (in sample, n = 2,000; two arm keys) | 800 | 800 |
| MA cross-fitted (rev3.3; n = 2,000, the same draws) | 800 | 800 |
| D2a probe (20 draws per paired cell, on the D2 smoke draws) | 0 (reuses D2) | 220 |
| total | about 20,000 | about 18,600 |

At an estimated 0.3 to 1.5 s per Python fit (a cross-fit with 10 `g` or `pi` fits, plus `Qr`
refits per round, 3 to 9 rounds, per key and stratum; the in-sample fits cost less), the Python
side is 1.7 to 8.3 CPU-hours. At an estimated 0.5 to 2 s per R call, the R side is 2.6 to 10.3
CPU-hours. Phase 0 is seconds. The total is an estimated 4 to 19 CPU-hours (rev3.3). A key that fails the
D2a gate drops its R calls. If the design test raises `N_PD` or `N_CN` to 3,000, the rev3.1 share
grows by about half, which stays inside that range. The smoke run measures it. If the
measurement is above 1.5 times the upper figure, report it before the declaration. The phases
run one at a time, with nothing else heavy on the machine.

---

## 4. Ordered checklist

- **A0** Wait until X33 merges. Then `git fetch` and `git merge origin/main` into `agent/beta-x21`.
  Refresh the worktree venv (`uv pip install -e ".[dev,docs]"`).
- **A1** Re-read every cited site after the merge: `fit_nuisances`, `reduced.py`
  (`_reduced_column`, `_stratified_column`, `_pooled_column`), `fluctuation/mechanism.py`,
  `composite.py` (`composite_mechanism`, `composite_bounds`, `missing_data_route`),
  `influence.py` (`make_estimate`), `_strata.py`, the X15 carrier, the X22 `Targeting` fields
  and `treatment_adjustment`, the X20 contrasts, `study.py` `available_methods`, `methods.py`,
  `assessment.py`, the status table, the E-value code, and `targeting.md`. Rev3 sites:
  `RegimeSet` and `refuse_regime_densities` (`interventions/base.py`), the regime-axis estimand
  resolution and reference assembly in `tmle.py`, `missingness_at_realised_arm`, the
  natural-course predicates (`_is_natural_course`, `_is_joint_natural_course`, the `droppable`
  rule), `missing_treatment_refusal`, and the three `assessment.py` natural-course readers.
  Rev3.1 sites: `missing_treatment_refusal` and `missing_treatment_design_refusal`
  (`composite.py:428-565`), the `Stochastic` signature and `density_kind`
  (`interventions/base.py:351-425`), the regime targets (`targets/builtin.py:705-724`), the
  shipped observation tilt's bound (`targeting.py:2530-2545`), `KINDS`
  (`tests/unit/_capability_sweep_support.py`), the `paf` definition, the oracle factor
  learners of the `drtmle_composite` study, and roadmap F21. Add the `"missing_outcome"` and
  `"composite"` natural-course route records to the reader dispositions (finding 16). Run
  the 2.7 grep and write a disposition for every hit. Update the file:line map in `X21-progress.md`.
- **A2** Baseline: run the fast suite. Record an A/B replay baseline of 20 draws each from
  canonical-drtmle, multi-arm DR-TMLE, composite DR-TMLE, canonical TMLE, and one weighted, one
  clustered and one stratified DRTMLE fit (`_x23_replay.py` pattern).
- **B1** `fit_nuisances(fit_outcome=False)` and `UnfittedOutcome`.
- **B2** `estimators/iptw.py`: `AdaptiveIPTW`, `AdaptiveIPTWFit`, `iptw_missing_data_route`,
  the D7 branch, the loop (2.3) with the per-key binary solver, weights, clusters and strata, the
  regime, stochastic-regime and natural-course keys (2.8) with the route rule by evaluated
  density, the range rule, the curves, `serialize.py` registration and the exports. Add
  `"adaptive_iptw"` to the method tuple of `missing_treatment_refusal` (2.2).
- **B3** `AdaptiveIPTWMethod`, `SHORTCUTS`, the top-level export, `available_methods` with the
  doctest update (the arm axis; the regime axis with `ey_regime` and `ate_regime`; and `ey_obs`,
  `par` and `paf` beside `delta=`), the constructor map, dispatch, and the per-operation
  capability tuples (2.7). Also the refusals R1, R2b, R3-R20 and the shipped gates in one
  `_check_iptw`, before any learner. Add the four `KINDS` entries (finding 15).
- **B4** Replay: the A2 draws are bit-identical locally, or equal to 1e-12 in CI.
- **C1** W1-W8, W10-W17, and the refusal, keyword, surface and API tests (3.2, 3.4), including
  the per-key solver equivalence test over every case of finding 14, the scalar-joint `ey_obs`
  bit-identity test, and the gate tuple test.
- **C2** `print_fixtures.R` in the pinned image, then the W9 tests, including the three recode
  fixtures. Record each fixture's nuisance metric (3.5) in `X21-progress.md`.
- **C3** Mutations M1-M19, one at a time, from a hash-verified backup. Record each result and the
  assertion that failed (3.3).
- **D1** The study modules, `draw_folds.R`, `run_study.R`, `regenerate.py`, the `StudyRecord`
  (with the PD, CN, RM and MA scenarios and the rev3.1 `property_cells`), the PD, CN, RM and MA
  truths in the runner module, the recode calls of 3.5 in `run_study.R`, the `descriptions.py`
  keys, and the design test (3.5). Run the design test, and write `N_PD`, `N_CN`, `N_RM` and
  `N_MA` and the list of necessity rows from its rev3.1 sizing into the record before D3.
- **D2** Disposable smoke run (R = 20 per cell, all three phases). Measure the budget, check the
  schema and the `Qr` cross-check, and report against 3.5.
- **D2a** (rev3.1, Q15) Pre-declaration R probe on the D2 smoke draws: for each paired rev3.1
  key, compute the nuisance metric of 3.5 (max absolute difference of the initial `Qr`) and
  the rebuilt-curve variance check. Keys at or below 1e-8 here and in C2 are paired. The others
  stay truth-only. Record the per-key result in `X21-progress.md` and in the D3 commit message.
- **D3** Declaration commit: record, margins, policy, routing text, sizes, seeds, the paired
  keys from D2a, and the necessity rows from D1. Push
  `agent/beta-x21`, because the run guard needs a pushed upstream.
- **D4** One run of `python -m tests.canonical.adaptive_iptw.regenerate`, at full cores, alone on
  the machine.
- **D5** Read the verdicts. Add owner rows by the routing rule. Commit the artifacts with LF line
  endings, and verify the hashes.
- **E1** Docs:
  - `docs/technical-reference/adaptive-iptw.md`, with contract 1.2, design 2.2-2.5, the result
    surface, the S5 status quote and the instrument scope.
  - `method-evidence/adaptive-propensity-iptw.md`, with measured values through `claims.py` and
    generated tables.
  - Rows in `validation-grid.md`, `evidence.md` "Estimator variants" (with its blind spots), the
    implementation matrix in `technical-reference/index.md`, `scope-and-refusals.md` (R1, R2b,
    R3-R20 and the range rule), and `natural-extension-verdicts.md` (S1-S11, S3 x S5 for a
    missing outcome, S9 x S3 and S11 x S3 in sample, S9 x S5, S10 x S5, S11 x S5, S10 x S2,
    one-step).
  - Rev3 and rev3.1: the contract page gains a section for S9-S11 (the 2.8 table) and the F21
    in-sample limits. The method-evidence page reports the regime, stochastic-regime,
    natural-course, RM and MA cells, the recode pairing and its gate results, the rebuilt-curve
    SEs, and the scope text of 3.5 (the `never` key's untargeted bias, PD's near-zero
    remainder, the saturated bases' zero remainder; finding 9). Rev3.2: the regime separations
    of design item 6, the withdrawn PD offsets and why, and "witness-covered, no dedicated
    cell" for regime and natural-course keys under weights, clusters and strata (Q18).
  - `references.md`: WP302 with its locators (the Theorem 1 display p. 6, Section 2.1 p. 7, the
    preamble p. 26, Lemma 1 p. 27, Lemma 2 pp. 27-28). Extend both van der Laan (2014) entries
    with the sign correction and the numbering evidence. Cite the drtmle vignette as the source
    of the one-step form, with lines, and pin `adaptive_iptw`.
  - User guide: `methods-learners.md` and a `capabilities.md` row.
  - The `AdaptiveIPTWMethod` docstring example, and the `study.py:2664` doctest.
- **E2** Roadmap edits:
  - Delete the X21 row and section. Rev3: no X34 row is added.
  - Rev3.1, rev3.3: narrow F21's hard stop. "Any cross-fitted fit with a missing treatment"
    becomes a cross-fitted TMLE or DRTMLE fit with a missing treatment, with the reason that
    their outcome regression, and DRTMLE's `gr` reduced regression, lie outside the shipped S5
    argument. Record that AdaptiveIPTW supports cross-fitted arm and natural-course keys with
    missing outcomes and cross-fitted arm keys with a missing treatment, under the S3 x S5
    argument (`technical-reference/adaptive-iptw.md`), and that a cross-fitted AdaptiveIPTW
    regime fit with missing data stays refused (R17), with its in-sample form supported.
  - Note under F21 (moved from F5, finding 1) that the S3 x S5 argument applies to DRTMLE's
    cross-fitted composite refusal, for the orchestrator to triage.
  - Grep for `#x21-adaptive-propensity-iptw` and update every cross-reference.
- **E3** Run `python -m tests.prose`, review each finding, then run `--update` and judge each
  finding in `tests/prose-report.md`. Run `nox -s docs` (`-W`).
- **E4** Run `ruff format .`, `ruff check .`, mypy, and the fast suite
  (`pytest -q -n auto --dist loadgroup`). Do not run the fast suite beside a study.
- **F1** `git merge origin/main` again, and confirm that `gh pr view --json mergeable` is
  `MERGEABLE`. Hand off to the implementation review.

---

## 5. Risks and open questions

| id | item | decision |
| --- | --- | --- |
| Q1 | weights, clusters, strata | **decided**: in X21 (S6-S8), with cells WT, CL and ST. The reservation of X34 in this decision is **superseded** by the roadmap consolidation, which folds X34 into X21 (S9, S10). The orchestrator **confirmed** this (rev3 decisions). The S6-S8 part of Q1 stands |
| Q2 | the journal version cannot be read | cite WP302 with its locators, plus the numbering evidence. If the user supplies the journal PDF, confirm Theorem 1's number and both sign locations before E1 |
| Q3 | the sign | minus (1.2). Record both printed locations |
| Q4 | the default reduced learner | the fit's outcome learner, as DRTMLE does. The page discloses (E) and (S) and the cost (finding 14) |
| Q5 | one-step under-coverage | **decided**: finite-sample (the plug-in variance at the untargeted `g_n`). Pre-route only the one-step rate cells and the flexible cells (3.5) |
| Q6 | a flexible learner | **decided**: the HGB cell specified in 3.5, reporting and pre-routed |
| Q7 | the cubic `Qr` basis on M, C, WT and CL | accept it. The design test publishes its error. M's rate cell reads any first-order remainder. Rev3.1 exception (finding 2): CN, RM and MA use saturated bases (degree 5 or 2), because a fixed cubic on six values leaves a first-order remainder under the rate perturbation |
| Q8 | merge drift (nine rows land first) | A1 re-reads every site and runs the grep. Pins come after the merge |
| Q9 | Windows fixtures against Linux CI | rtol 1e-12 internally and 1e-6 for the R fixtures in CI. Bit-exact checks run locally only |
| Q10 | memory and contention | probes at n <= 8,000 and < 4 GB. The study runs alone |
| Q11 | targeting moves a known mechanism | intended, as with drtmle `gn=` and X15 C5. The docs say so |
| Q12 | `sensitivity.evalue` | supported if A1 shows that it reads only the estimates and intervals. Otherwise it is refused with the 2.7 text |
| Q13 | R's fold redraw depends on the generator state | the runner reasserts the draw, and it rebuilds `Qr` by hand on every replicate. Any mismatch stops the run, so a silent fold mismatch is impossible |
| Q14 | DRTMLE's cross-fitted composite refusal | outside X21. Record the S3 x S5 argument under F21, which holds the refusal (rev3.1, finding 1; E2) |
| Q15 | a comparator for S9 and S10 | **decided** (orchestrator, rev3 and rev3.1): pair by the binary recode wherever it reproduces cleverly's nuisance to 1e-8. Folded into 3.5 "Recode pairing": PD `d` and `never`, CN `ey_obs` and `ey0`, RM `d`, MA arms. The gate runs in C2 and D2a, not in the design test. A key that misses stays truth-only, recorded before D3 |
| Q16 | a regime with missing data, and `par`/`paf` with `delta=` | **decided** (orchestrator): each supported composition has a truth cell. RM (`insample_regime_missing`) covers S9 x S3 and S11 x S3 in sample, CN joint covers S10 x S2, and MA covers a missing treatment |
| Q17 | the per-key binary solver in place of the armwise wrapper | **decided** (orchestrator): accepted, with the bit-identity pin over the cases and fields of finding 14 |
| Q18 | regime and natural-course keys under `weights=`, `id=` or `strata=` | **decided** (orchestrator, rev3.2): supported, not refused. Each is a standard step applied to a key that a study cell validates, and the same step is validated on arm keys (WT, CL, ST). W10 carries the composition. The evidence page states "witness-covered, no dedicated cell" |
| Q19 | a known mechanism with a missing treatment | **decided** (rev3.2, by the orchestrator's rule): refused by R20, an explicit `adaptive_iptw` gate branch, because admitting it needs a new identification result (2.2). Rev2's S4 x S3 claim was wrong for a missing treatment: the known `g(a \| W)` is not a factor of the identified composite mechanism. Missing outcomes alone stay supported |
| Q20 | a comparator for S11 | **decided** (orchestrator, rev3.2): one drtmle call per S11 arm key with `Y' = g*(a \| W) Y` and `family = gaussian()`, under the 1e-8 nuisance gate. A key that misses stays truth-only |
| Q21 | F21 also records a cross-fitted DRTMLE fit with `delta=` as open | **decided** (orchestrator, rev3.2): kept, with the argument of 2.2 that F21's DRTMLE reason (the `gr` reduced regression and its interval result) does not apply to X21. Rev3.3 (orchestrator): the argument also covers a cross-fitted fit with a missing treatment, which X21 now supports, with cell `missing_treatment_crossfit`, W17 and M19. E2 narrows F21 to TMLE and DRTMLE |

---

## 6. Review disposition (`X21-plan-review.md`)

| # | finding | disposition |
| --- | --- | --- |
| 1 | the one-step under-coverage is a slow-rate variance effect; the pre-route was too broad | adopted. Only the one-step rate cells and the flexible cells are pre-routed (orchestrator decision). Every other one-step cell is a positive cell. The design test predicts the one-step SE ratio. The probe table now includes it. The vignette quote is corrected, and the "not recommended" phrase is attributed to `confint.R` |
| 2 | the R runner cannot take supplied folds | adopted, but with a different mechanism from the review's `body()` substitution. R draws the folds under a recorded seed, Python fits on them, and the runner redraws, reasserts and rebuilds `Qr` by hand. This leaves the package unpatched, which meets the orchestrator's honesty requirement. The in-sample pairing is kept as well |
| 3 | result surface | adopted (2.7, and the sweep test in 3.4) |
| 4 | missing data with cross-fitting | adopted: own route function, supported, S3 x S5 verdict, cell `composite_l1_crossfit`. DRTMLE's refusal goes to the orchestrator (Q14) |
| 5 | W1 | adopted: shipped paths, a saturated `Qr`, the population fixed point, ties that differ in `g_0` and `Q_0`, the W4 one-step identity, and M9 |
| 6 | weights, clusters, strata | adopted (orchestrator decision Q1). R5-R7 are deleted, and cells WT, CL and ST are added. `_reduced_column` is used. Rev3: "X34 is not opened for them" still holds, and X34 is not opened at all |
| 7 | over-stated refusals | adopted: `ey_obs`, `par`, `paf` and `treatment_adjustment=` are supported. R2 is split into the X34 text (deterministic regimes, natural course) and R2b. R3 is reworded. Rev3: R2 is deleted and both reductions are supported in X21 (S9, S10, 2.8). This goes beyond the finding, which asked only for the refusal to name them as indicator reductions |
| 8 | keywords, default estimands, `q_bounds` | adopted: the mean-group default, the `_outcome_scale_refusal` override, and the full inventory. `repeats` is refused (R16) |
| 9 | the HT mean outside `(0, 1)` | adopted: the `DataError` range rule, W12, and a design-test probability |
| 10 | the study cannot tell `Qr` from `Q` | adopted: law M rate cell, the per-law `L2(Q_0 - Qr_0)`, and the named blind spot |
| 11 | study underspecified | adopted: every positive calibration cell is cross-fitted, the instrument's scope is written down, the design test computes the exact remainder, and the HGB cell is specified |
| 12 | constant `g` | adopted: the explicit branch, D7 now reads "no difference", and W11 and M12 |
| 13 | locators, one-step source | adopted |
| 14 | S5 inherits an open condition | adopted: quoted on the page, and Q4 states the disclosure |
| 15 | implementation details | adopted: `H` is built directly, the `(n, 2)` wording is corrected, the doctest is listed, W9 passes the composite `g`, and A2 is extended |
| 16 | budget | adopted: re-estimated at 3 to 12 CPU-hours, with the 1.5x reporting rule. Historical: rev3.1 re-estimates it at 4 to 16 CPU-hours (3.5) |

Additional changes not raised by the review:

- `simultaneous_coverage/arms_band` is added, because the default fit reports a band (RM36 rule).
- The flexible targeted cell is pre-routed with its own reading, as the orchestrator instructed.
- The surface table lists every refusal text.

The rev3 review (`X21-plan-review-rev3.md`) disposition is the Rev3.1 table at the top of
this file.

## Orchestrator decisions (rev3, 2026-10-07)

- Q1 (rev3 conflict): confirmed superseded. The roadmap consolidation folded X34 into X21
  (ROADMAP-MERGE-map.md); the weights, clusters and strata part of Q1 stands.
- Q17: accept the per-key binary `solve_bounded_mechanism` call, subject to the plan review. The
  bit-identity pin against the old armwise wrapper on complete-data arms is required.
- Q15: pair `drtmle::adaptive_iptw` (pinned drtmle 1.1.2) with a reduction only where the binary
  recode reproduces cleverly's own nuisance fit. The design test must show that to 1e-8 before
  declaration. Where it does not, the cell stays truth-only and the plan records why. Parity is
  preferred wherever it holds.
- Q16: add a truth-calibrated cell for a regime with missing outcomes, sized by the same design
  test. A supported composition ships with study evidence, not a witness alone.

## Orchestrator decisions (rev3 review, 2026-10-07)

- Blocker 1 (missing treatment and cross-fitting): keep these fits in sample. Roadmap F21 is a
  recorded objection that cross-fitted fits with a missing treatment, and cross-fitted regimes with
  missing outcomes, need their own result. Add "adaptive_iptw" to `missing_treatment_refusal`'s
  methods for the in-sample path. Refuse `cross_fit=True` with `treatment_delta=`, and refuse a
  cross-fitted regime with missing outcomes. Each refusal cites F21 and names `cross_fit=False` as
  the supported route. Edit F21 so it names AdaptiveIPTW.
- Major 6 (known stochastic regime): support it. It reduces to arm keys with outcome g*(a|W)Y,
  which uses only standard steps. Give it a nonzero witness, a mutation control and a truth cell.
  It may share law P with the deterministic regime cell.
- Majors 2, 3, 4, 5 and 7, and all 11 minors: remediate as the review proposes. For Q15, run the
  1e-8 nuisance check in a pre-declaration R probe, not in the design test. For Q16 and par/paf
  with delta=, choose the cheapest option the review offers that still gives a truth cell for each
  supported composition. One law may serve two cells. Add a cell that exercises a missing A.

## Orchestrator decisions (rev3.1 questions, 2026-10-07)

- Q18: keep regime and natural-course keys under weights, clusters and strata supported. Do not
  refuse them. Each is a standard step (a weight, a cluster as the unit, a finite partition)
  applied to a key that a study cell validates, and the same step is validated on arm keys. The
  witnesses carry the composition. Disclose it on the evidence page as "witness-covered, no
  dedicated cell".
- Q19: do not narrow rev2's support without cause. If a known treatment mechanism with a missing
  treatment, in sample, needs no new result, admit it through an explicit gate branch. If it does
  need one, keep the refusal, state the missing result, and cite it. The plan states which case
  holds, with the argument.
- Q20: add the transformed-outcome pairing (`family = gaussian()`) for the stochastic-regime keys,
  subject to the same pre-declaration 1e-8 nuisance check. A key that misses stays truth-only.
- Q21: keep cross-fitted arm and natural-course keys with missing outcomes, unless F21's recorded
  reason for DRTMLE applies to AdaptiveIPTW. The plan states why it does not apply, and the
  re-review checks that.
- Law P regime blind spot: fix it, do not only disclose it. Choose the regime rule, or a
  perturbation of law P, so that each regime cell's truth differs from the static-arm truths and
  from the other regimes by a margin the cell can resolve, at least 3 Monte Carlo SE at the planned
  n. Keep the witnesses.

## Orchestrator decision (rev3.2 question, 2026-10-07)

- Cross-fitted AdaptiveIPTW with a missing treatment: lift the refusal in X21. The Q21 argument
  covers it: each key reduces to binary-treatment data, and the only reduced regression is the `qr`
  family that S5 covers. Add a cross-fitted cell on law MA, sized by the design test, with a
  witness and a mutation control. Narrow F21 to the estimators the argument does not cover,
  DRTMLE with its `gr` regression among them. Fold the change into the plan as rev3.3. The focused
  re-review checks this argument with the rest.

## Orchestrator decisions (rev3.3 re-review, 2026-10-07)

- N2 (blocker, validity of the Theorem 1 curve): an interval ships only where the cited theorem's
  conditions hold for that key and law. Do not build new theory.
  1. State the exact condition from the source, citing page and equation.
  2. Audit every planned key and cell against it. The audit covers arm keys on law M and the
     WT/CL/ST cells as well as the regime, stochastic and natural-course keys. It checks the
     shipped arm design too.
  3. Where the condition fails, choose one of two routes. (i) Change the key's mechanism estimator
     so the condition holds, but only if the source supports that as a standard step, for example
     the outcome-adaptive propensity the source defines. (ii) Otherwise withhold the interval
     through an inference status with a stated reason, keep the point estimate, and give it a
     truth cell for bias only.
  4. Never publish conservative intervals as calibrated.

  The scaled-logit perturbation stays only with the property disclosed. If the audit finds that
  the shipped arm design is affected, stop and report before any further revision.
- N4 (R17): follow N2. If regime keys keep intervals, lift R17 and add a cross-fitted RM twin. If
  regime intervals are withheld, keep R17 with an honest reason that does not cite F21.
- N1 (R = 800): size R for each positive calibration cell so that a perfectly calibrated cell
  passes the shipped SE-ratio rule with probability of at least 0.90, computed in the design
  test before D3. Re-estimate the budget. If the budget exceeds 30 CPU-hours, cut cells before
  cutting R, and record which.
- N3: correct E2's reasons for F21. DRTMLE stays refused because its missing-outcome theorem has
  no cross-validated extension (drtmle.py:1259). TMLE's cross-fitting rests on CV-TMLE. Remove the
  self-contradiction across 2.2, Q14, Q21 and E2.
- N5: the response-factor learner uses the (W, A) cells. Define the fold-to-fold SD, then re-size
  the cross-fitted MA cell and re-check CN under the same definition.
- N6 and n1-n9: fix them all.

## User decision (2026-10-08): X21 scope after the validity verification

The independent verification (X21-validity-verification.md) confirmed N2: WP302's conditioning
remainder is linear in g_n - g_0. The user chose "points everywhere; intervals only with a known
mechanism":

- Every key reports its point estimate, paired with drtmle where the recode check holds.
- Intervals ship only where the key's whole mechanism is known (H2): S4 on complete data, and the
  S9 and S11 keys with a known g. Those pair with drtmle through `gn=`. A known g multiplied by an
  estimated response factor is not H2.
- Every key with an estimated mechanism gets a non-inferential status that names the WP302
  condition, through `_inference_status.py`. It gets truth cells for bias only, including laws
  where Q is not a function of g.
- Rejected: intervals labelled conservative, Benkeser-style extra targeting, and dropping
  intervals entirely.
- The projected (M-estimation) SE for a declared parametric g becomes a post-beta roadmap row,
  added by X21's roadmap edit.
- Cite WP302 for the estimator, and state the corrected condition with the verifier's derivation.
  The published IJB 2014 version is paywalled and unread; the docs say so and do not cite its
  locators.
