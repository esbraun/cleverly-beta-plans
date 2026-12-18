# X151-F18 plan review 1 (statistics and design)

Reviewer: independent Opus plan review, 2026-12-18. Subject: `rows/X151/fixes/F18/plan.md` at
08cf2a59144, against `diagnosis.md`, probes p01 to p03, library main (`_arm_leverage.py`,
`_inference_status.py`, `tests/studies/sparse_arm_support*.py`, `docs/technical-reference/inference.md`),
and the PDF text of arXiv:2411.06342v3 and arXiv:1810.03030v1 (read first-hand).

**Verdict: REVISE (narrow).** The route is right: R1, isotonic-calibrated propensity weights used
in both targeting and the IC, is the best candidate on the merits. The mechanism holds up
(section A). But three things must change before P04 runs. First, the bound order as filed
re-creates F18 in about half the draws of the scale law (B1). Second, control-only level sets
break the plan's conservativeness argument (B2). Third, P04 as seeded cannot resolve the
differences it predicts (B3). The library work (step 2) and the registered study (step 4) can
stay as planned once the majors below are folded in.

## A. Independent check of the mechanism (small, done for this review)

On 6 draws of `_mix(120, 0.9, 0.0065, J=400, M=20)` at n = 8,000, I used D2's propensity learner
(sklearn `LogisticRegression`, C = 1, on W0-W5 and v), fitted in sample and 5-fold out of fold.
I applied an sklearn `IsotonicRegression` of A on ĝ. Two quantities were read. B is
Σ_{treated, v=0} 1/ĝ / N_R. The plug-in ratio is the low-region Σ_treated 1/ĝ² over its balanced
value t_R (N_R/t_R)². The script is not kept; it took 25 lines and ran in seconds.

| quantity | in sample | cross-fitted |
| --- | --- | --- |
| B, raw ĝ | 0.79-0.90 | 0.80-0.94 |
| plug-in ratio, raw ĝ | 0.63-0.83 | 0.66-0.92 |
| plug-in ratio, calibrated, no bound | 0.84-1.17 | 0.97-1.11 |
| plug-in ratio, calibrated **then auto-bounded** | 0.54-1.00 | 0.74-1.00 |
| level sets inside R | 3-9 | 2-7 |
| R rows in control-only level sets | 18-655 | 6-182 |

- **The mechanism is confirmed in kind.** D2's ĝ is too high in R, by about 20%, as the plan
  derives from the penalty score: Σ_R(ĝ − A) ≈ β̂_v ≈ 7. Calibration restores the plug-in to
  balance or above.
- **The magnitudes are consistent with the probes.** Raw low-region plug-in variance is about
  0.75 of balanced. That gives SE/SD near 0.87 once the sparse region carries most of the
  variance, before the leverage multiplier.
- **Not consistent with the plan's claim.** Cross-fitted D2 ĝ is not materially better balanced
  than in-sample ĝ (B is the same). The cross-fit vs in-sample gap in p03 (0.908 vs 0.852) must
  therefore come mostly from Jensen inflation of out-of-fold 1/ĝ². The leverage of noise
  covariates explains less of it than the plan says. P04's a2/a5 contrasts will show this.
  File it as a prediction rather than asserting it in §1.

## Blockers

**B1. Calibrate-then-bound under the auto bound brings F18 back on the very law it targets.**
- At n = 8,000 the auto bound is 0.00622. The calibrated value in R is t_L/N_L, and t_R ~
  Poisson(36.4), so ĝ* < 0.00622 whenever t_R ≤ 34. That is about 45% of draws.
- In those draws, bounding after calibration raises ĝ* and shrinks the sparse weights again. My
  check reads plug-in ratios of 0.54-0.84 on exactly those draws (table above).
- Today this is invisible because D2's raw ĝ (about 0.008) sits above the bound. So P04's
  prediction P4 ("a7 within 0.03 of a1") is uninformative. It tests truncation on the one arm
  where truncation is inactive.

Fixes:
- (a) In P04, run the R1 prototype under three settings: calibrate-then-bound,
  bound-then-calibrate, and no bound (1e-4). Run all three on a1 and a4, on the same draws.
- (b) Make the bound order an owner decision (D7, below) rather than a D-F18-2 tuning factor.
  The two orders give `g_bounds` different meanings:
  - Bound-then-calibrate lets the calibrated weight exceed 1/bound, up to N_L/t_L ≤ n. The
    user's `g_bounds=(0.01, 0.99)` would then no longer bound anything.
  - Calibrate-then-bound keeps that meaning but re-truncates exactly where F18 lives.
- A defensible design is to apply a user-supplied bound after calibration, and to let the auto
  bound act only as a guard before calibration (on ĝ's inputs to the ranking). Either way, write
  the rule into `docs/architecture-invariants.md` and `inference.md`.
- (c) Make P4 a statement about R1, not about raw D2.

**B2. Control-only level sets break the Cauchy-Schwarz conservativeness argument (§3).**
- The argument Σ_L N_L²/t_L ≥ N_R²/t_R assumes every row of R lies in a level set that holds a
  treated row.
- An unconstrained PAVA solution starts with a control-only block below the first treated row.
  Algorithm 1 gives that block the truncated weight, which only control rows use. The treated
  weights then sum to N_R − N_0, not N_R. The check above found up to 655 such rows in R (12%),
  with a plug-in ratio of 0.84.
- In the limit of a learner that separates treated from control inside R, all controls fall into
  zero blocks and α* → 1 on the treated rows. This happens with an in-sample random forest, or
  with p comparable to t_R, which is the plan's own 100k × 100 motivation. The plug-in collapses.

Fixes:
- Require k_min ≥ 1 treated rows in **every** level set as a hard invariant, not a grid value.
  This is the paper's own §2.3 option ("ensuring that at least one treated observation lies in
  each level set"), and under it the eq. (4) balance holds on every level set. Drop "1" as a
  *selectable* floor in D-F18-2 only if the invariant already covers it.
- Add a unit witness: a ĝ that ranks every treated row in R above every control row. Without the
  constraint it must give α* ≈ 1 on those rows; with it, α* = N_R/t_R.
- Restate U1. As written it is false on zero blocks.
- Note the implementation cost honestly. sklearn's `IsotonicRegression` has no minimum-count
  constraint, so the 0.04 s figure is for the unconstrained fit. A min-treated-count PAVA is a
  small custom routine (merge adjacent blocks until each holds ≥ k treated, then re-pool for
  monotonicity). It needs its own tests, including monotonicity after merging.

**B3. P04's seeds are unpaired, and its tolerances are inside Monte Carlo error.**
- Seeds `[18, 4, arm, rep]` draw different data per arm. At R = 600, SE/SD carries about 2.9%
  relative noise per arm. A difference between two arms then has an SD of about 0.041. That is
  wider than P4's 0.03 tolerance, and comparable to the P2 band edge (true 0.98 reads below 0.95
  about 15% of the time).
- p03 drew all its arms from the same `[18, 3, rep]` draws. That is why its four arm SDs agree to
  0.001.

Fixes:
- Seed the data by `[18, 4, rep]`, shared across arms, and the fold split by `rep`.
- Read arm contrasts as paired ratios of mean SE on common draws. Where the estimator does not
  move, the SD cancels.
- State each prediction's tolerance against its paired MC SE.
- Make P1 falsifiable. Instead of "tracks B", file a number per arm: the replayed SE at raw ĝ
  over the replayed SE at the true g, predicted from B and the region's variance share. Then
  test agreement within a stated tolerance.

## Major

**M1. The R1-over-R1v rationale states the wrong direction.**
- On a rigid Q, the estimator's sparse-region term is Σ r_i/(nĝ_i), so its variance reads ĝ.
- D2's ĝ is biased up in R. R1v's α* weights are therefore *larger* than the estimator's, and R1v
  is conservative there, not anti-conservative. R1v is anti-conservative only where ĝ is biased
  down in R (for example, out-of-fold noise with small t_train).
- So the case for R1 is consistency, not a sign: one nuisance feeds the estimator and the
  variance. It is supported by vdL Theorem 2 (MSE no worse than the best monotone transform) and
  Theorem 3 (AIPW efficiency).
- Rewrite §3 and D1 accordingly. Revise P3 to a magnitude statement with a sign filed per arm:
  on a6, R1v's SE exceeds R1's by more than X.

**M2. What the cited theorems guarantee, and what they don't, must be stated in the plan and
later in the docs.**
- All of vdL's results are asymptotic under C2, strong positivity with α* uniformly bounded. In
  the ladder law, `lo` shrinks with n so that t_R stays fixed, so C2 fails by design. The F18
  regime is exactly outside the theorems.
- Theorem 3 covers the IC-**AIPW**. There is no theorem for IC-TMLE; §4 only reports its
  simulation.
- No theorem in the paper addresses **variance estimation** or interval coverage.
- The claim that R1 restores coverage at a fixed sparse count therefore rests on the plan's own
  derivation (balance per level set, plus Cauchy-Schwarz, with B2's constraint), verified by the
  study. Under CLAUDE.md's theory rule that is acceptable for the support label, which is already
  an empirical rule, but the docs must not cite vdL as the warrant for the interval.
- Two citation details:
  - The paper's constraint is a minimum number of *observations* per segment, meant to ensure at
    least one treated row. A minimum *treated* count k_min > 1 is the plan's generalization.
  - In ACIC setting 18, IC-TMLE covers 1.00. That reads as conservative, consistent with the
    fragmentation over-width the plan expects. Cite it under the F5 over-width risk.
- Other citations check out against the text: eq. (4) balance, Algorithm 1's single
  non-cross-fitted fit with truncation at the largest finite treated weight, Theorems 1-2's
  rates and conditions, and Tran §3.2 / §4.2 / §5.3.

**M3. Whether the default learner has the defect is still unanswered, yet D2 rests on it.**
- The diagnosis listed "whether the default learner behaves the same way" as a check still
  needed. The plan asserts that "the defect hits default fits" and recommends calibration on by
  default, a library-wide result-determining change, with only a *reported* `SL_scale` cell at
  the very end.
- The default library (HGB, RF and an L1 logistic CV) behaves differently from D2's learner.
  RF out-of-fold probabilities in R are often 0 and then truncated. L1-CV shrinkage of v depends
  on the CV-chosen C.
- Fix: add a default-learner arm to P04, with and without R1, on about 200 paired draws (with
  the slow learner, budget it in D6). Put D2's recommendation behind that number. If the default
  library does not show the shortfall, R1 on by default becomes a harder sell.

**M4. Multi-arm ATT/ATC weights are not covered by the "α*(r) − 1" identity.**
- That identity is (1 − g_r)/g_r = g_a/g_r only for a **binary** treatment. With three or more
  arms the ATT weight is g_a/g_r. Per-arm isotonic fits do not sum to one, so α*(r) − 1 is the
  odds against r, not against a.
- Fix: state the binary scope. For multi-arm ATT, either use ĝ*_a · α*_r with both calibrated (no
  source; gate it with an arm3 ATT cell) or leave multi-arm ATT uncalibrated and say so (D5-like).
- Add a U3 case with three arms that fails under the binary identity.

**M5. The steps contradict D6 on how many times the study regenerates.**
- Step 6 runs the amended sparse-arm-support study (172,400 replicates plus SL) **before** step
  7 hands over to the 0.2.12 F5 multiplier selection.
- §5 says F5 must re-select on the calibrated SE. If it does, that selection changes the factor,
  and the whole study runs a second time. D6 asks for "regenerate together, once".
- Fix the order: P04 → implement R1 → D-F18-2 → F5's 0.2.12 selection on calibrated SE (or one
  joint selection with k_min as a factor) → **one** registered run carrying both the F18
  amendment and F5's replacement.
- Alternatively, if Eric wants F18 shipped separately, make the two runs an explicit D6 cost
  line.

**M6. The SE/SD the probes report is not the raw IC SE.**
- p01 to p03 read SE as the CI half-width / 1.96. That half-width carries the leverage factor
  1 + 2/c and the t quantile at c − 1, which `ARM_LEVERAGE_ALLOWANCE` = 0 leaves in force. At
  c ≈ 34 that is about ×1.07. So the "known g reads 1.006" baseline is a raw IC SE/SD near 0.94.
- c is computed from ĝ, and R1 changes it. Across P04's arms the factor therefore differs.
- Fix: report the raw IC SE, the factor, and the t quantile separately in P04 and in the study
  outputs. Read P2's band on the same basis the gate uses, and say which.

## Should-fix

1. **Pass probability assumes a perfect fix.** The 0.988 joint bound takes true coverage at 0.95.
   - If R1 reaches SE/SD 0.97 (coverage about 0.943), P(cov ≥ 0.935) per test is about 0.95, and
     over 12 tests the bound falls to about 0.5 (correlated, so somewhat better).
   - File the forecast from D-F18-2's development readings, not from nominal. Give the joint
     figure with the existing study's forecast, because the whole study reruns under R1 and every
     existing gate's forecast changes.
2. **Controls: use a more powerful firing statistic.** M1 (identity calibration) has a firing
   probability of 0.96-0.99 by coverage, depending on which estimand and cell.
   - Fire on SE/SD ≤ 0.93 instead. Truth is about 0.87, with relative SE 0.016 at R = 2,000, so
     z ≈ 3.7 and P(fire) is about 1. This also targets the mechanism directly.
   - Say whether "fires" means EY1 or ATE, or both.
   - M2 (shuffled ranks) destroys the high/low split and fails grossly. The conditional on
     "P04 shortfall ≥ 0.03" is unnecessary, so keep it unconditionally at R = 500.
3. **`scale_noise30`: say where the noise goes.** If the 30 noise covariates also enter D2's
   pairwise Q, that is 703 features on 8,000 rows, which is a Q-overfit law and a different
   failure. Put them in g's design only, or state both.
4. **Known propensities must pass through.** `treatment_probabilities=` (p02's known arm) must not
   be calibrated. State it, and add a unit test that a supplied g is used unchanged.
5. **Bootstrap.** `bootstrap=` refits must re-run calibration inside each resample. Otherwise the
   bootstrap measures a different estimator. State it and add it to the wiring list.
6. **Clustered and cluster-assigned treatment.** Isotonic on rows ignores clustering. Under
   cluster-assigned treatment the effective count of each level set is in clusters, so
   fragmentation follows cluster noise. The rerun keeps the `ct` cells. Name them as the
   witness, and report the level-set count per fit in clusters as well as rows.
7. **Extrapolation claim.** §1 asserts that the failure is "more likely in real use" at 100k. The
   ladder stops at 8,000 because of the auto bound. Either drop the claim, or add one reported
   cell at n = 32,000 with `lo` about 1.2 × the auto bound (t_R about 60, R = 300). It shows
   whether the shortfall and the fix persist where the bound does not bite.
8. **Over-width.** The check above shows calibrated plug-ins up to 1.17 of balanced (about 1.08
   in SE) from fragmentation, before the HC3 factor. D-F18-2's "+0.03 median SE/SD" guard is
   right. Also report the share of fits with SE/SD > 1.15 per cell, so that F5 gets a
   distribution, not a median.
9. **a6 needs a filed SD prediction.** Under the rigid Q, the estimator's SD should drop and
   should now depend on the g arm. File both predictions. They are what shows the "Q's local
   intercept carries the SD" reading is right.

## Minor

- §2: Algorithm 1's truncation is written `1/{c ∨ g}` with c the smallest calibrated treated
  propensity. "Largest finite treated weight" is equivalent; the plan can say so.
- §3 table: R3's "cross-fitting still reads 0.90" uses the multiplier-inclusive SE (M6).
- The plan says `_arm_leverage.py` "reads h from α*, with no formula change". Say also that the
  ATT label's flat block is unchanged.
- Name the new constant's provenance as the other constants in `_inference_status.py` do, and
  join `tests/docs_map.py` and a tier list for the new unit module.
- In the meantime, `inference.md` line 330 says "X151-F18, under diagnosis". Until R1 ships, it
  should state the known limit: penalized or over-parameterized propensity learners at a fixed
  sparse treated count.

## Missing owner decisions (add to §7)

- **D7. The meaning of `g_bounds` under calibration** (B1): does a user bound still bound the
  weights, and what does the auto bound do?
- **D8. The k_min ≥ 1 invariant** (B2): a hard rule, separate from D-F18-2's tuning of a larger
  k.
- **D9. Multi-arm ATT/ATC** (M4): calibrate both arms, or leave it uncalibrated with a stated
  limit.
- **D10. One registered run or two** (M5), with the core-hour cost of each.
- **D11. The interim doc limit for 0.2.11 users** (minor above).
- **D2 should be re-asked after P04's default-learner arm** (M3), with the regeneration list (from
  the study registry) attached. A default-on change moves every estimated-g result in the library.

## On the rejected alternatives (question 3)

- **R2 (DR g-term).** Rejected correctly. Under the absorbing, correct Q the g-term vanishes to
  first order. The defect is a biased ĝ inside the plug-in, not missing g-estimation variance.
- **R3 (HC3/LOO on ĝ).** Rightly rejected. It is learner-specific, and A above shows the shift is
  a penalty effect that is equally present out of fold.
- **R4 (bootstrap).** Rightly rejected as the default. Tran §3.2 states that the nonparametric
  bootstrap is generally invalid with adaptive nuisances, and §4.2 fixes ĝ.
- **R5 (label rule).** Detection only, so secondary. It may still be needed as the label for the
  scopes R1 does not cover (CTMLE, RieszTMLE, multi-arm ATT if D9 declines).
- **R7 (Tran plug-in).** Rightly rejected: it is linear in 1/ĝ and keeps about 0.8 of the
  penalty shift.
- **R1v.** Its rejection stands, but on consistency, not on sign (M1).

R1 is the best-on-merits choice, not the cheapest one. Its cost is regeneration, and the plan says
so.

## Remediation (plan rev 2, 2026-12-18)

| finding | adopted? | plan section changed | note |
| --- | --- | --- | --- |
| B1 bound order | adopted | 4.2, step 1 (P4), U7, D7 | auto bound clips raw ĝ before calibration only; a numeric bound truncates the calibrated g. Re-truncation probability recomputed as P(t_R ≤ 34) = 0.386 under Binomial(5600, 0.0065), not 45% |
| B2 control-only level sets | adopted | 3, 4.1, P6, U6, D8 | hard invariant by a constrained PAVA with a stated merge rule. Correction to the review's witness: with treated rows not tied, the constrained fit gives Σ_treated α* = N_R and Σ α*² ≥ N_R²/t_R, not α* = N_R/t_R on each row (a 2,000-row scratch check put weight 1,981 on one treated row); that over-width is what k_min > 1 prices |
| B3 unpaired seeds | adopted | step 1 | data and folds by `[18, 4, rep]` shared by arms; contrasts as paired ratios of mean SE against a8; paired SD ≤ 0.0052 at R = 600 from p01's per-replicate SE CV of 0.09; P0-P7 filed with numbers |
| M1 R1v direction | adopted | 3, P3, D1 | R1v conservative where ĝ is biased up; the case for R1 is consistency |
| M2 theorem scope | adopted | 2, 7 | C2 fails by design; no IC-TMLE or variance theorem; min-count constraint is the plan's; ACIC setting 18 cited under over-width (6) |
| M3 default learner | adopted | step 1 (a10, a10k, P7), D2, D6 | |
| M4 multi-arm ATT | adopted | 4.3, U3, `A3_ATT`, D9 | pair-propensity calibration recommended |
| M5 one run | adopted | 5 (step order), 6, D10 | |
| M6 SE basis | adopted | 1, step 1, P2 | raw IC SE, factor and t quantile read separately; p01's factor is 1.067 at n = 8,000 |
| should-fix 1-9 | adopted | step 7, 4.3, 1 | 7: reported `scale_n32000` cell added and the extrapolation claim made a hypothesis |
| minors | adopted | 2, 3, 4.3, step 3, 7 (D11 text) | |
| D7-D11, D2 re-ask | adopted | 8 | |
