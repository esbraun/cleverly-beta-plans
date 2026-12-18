# X151-F18 fix plan: the influence-curve SE is short in a fixed-count sparse region

Rev 2, 2026-12-18

Status: plan only, for a repeat review and then the owner (Eric). Library base: cleverly-tmle
main 08a5e5ac. Inputs: `findings/X151-F18.md` (plans `external-review/library-audit-2026-12-06/`),
`fixes/F18/diagnosis.md`, probes p01 to p03 here, and `plan-review-1.md`.

## 1. What the probes establish, and what they rule out

- **The estimator is right; its variance estimate is not.** In p03 the Monte Carlo SD of EY1 is
  0.0519 to 0.0528 in all four propensity arms, and |bias|/SD is under 0.05. Only the reported SE
  moves: SE/SD is 0.908 cross-fitted and 0.852 in sample with D2's propensity learner, and 1.021
  and 0.974 with an unpenalized logistic on `v` alone. With the true propensity (p02), SE/SD is
  1.006.
- **Two SE bases.** Those ratios use the shipped interval (half-width / 1.96), which carries the
  leverage factor 1 + 2/c and the t quantile at c − 1. From p01's saved `raw_lo`/`raw_hi` at
  n = 8,000, that factor is 1.067 at the median, and the raw IC SE/SD is 0.80 (0.92 at
  n = 2,000). The known-g baseline 1.006 is therefore a raw IC SE/SD near 0.94. Every reading
  below names its basis: **shipped** (what the gate reads) or **raw IC**.
- **Fixed sparse count, growing n.** In p01 the median c_lab stays between 30 and 34, while
  shipped SE/SD falls from 0.99 to 0.86 as n goes from 2,000 to 8,000. The count c_lab is
  computed from the same fitted g, so it cannot see the problem.
- **The outcome model in this law is correctly specified.** The truth is
  `expit(-0.4 + 0.7a + 0.8W0 - 0.5W1 + 0.4aW3)` (`cluster_mass_concentration_laws.q_bin`). D2's Q
  is a logistic regression on all pairwise products of (A, W0-W5, v), so it contains the truth.
  It also contains `A*v`, which gives Q a free treated-arm intercept in the low region (`v = 0`)
  that only the roughly 36 treated rows there fit. Under a correct Q the DR-inference g-term is
  zero to first order, so **a Benkeser et al. (2017)-type g-estimation IC term is predicted not
  to fix F18** (section 3, R2).

**Working mechanism (my derivation; P04 tests it).** Let R be the low region, with N_R rows and
t_R treated. Q's local intercept is fitted on those t_R residuals, so the region's contribution
to the estimator flows through Q̂, about (N_R/n)²σ²/t_R, whatever ĝ is: the SD does not depend on
the g arm. The plug-in IC reads Σ_{treated in R} σ²/(nĝ_i)². It equals the true contribution
when the weights balance in R (Σ_{treated in R} 1/ĝ_i = N_R) and are equal; the unpenalized
`v`-only MLE gives exactly ĝ = t_R/N_R. D2's L2 penalty (sklearn `C = 1`) shrinks the `v`
coefficient (about 7.2 logits); with the intercept unpenalized, the low-region logit rises by
about β_v/I_v ≈ 0.2, so Σ_R(ĝ − A) ≈ β̂_v ≈ 7 and the squared weights fall by about a third.
Review 1's check on six draws confirms the kind: B = Σ_{treated, v=0}(1/ĝ)/N_R reads 0.79-0.94,
and the low-region plug-in reads 0.63-0.92 of its balanced value. The same check found B no
better cross-fitted than in sample, so the cross-fit vs in-sample gap in p03 (0.908 vs 0.852)
is **predicted** to come mostly from the dispersion of out-of-fold 1/ĝ² (Jensen), not from the
leverage of the noise covariates (P04, P5).

**The defect, stated generally.** The plug-in IC variance is consistent only when ĝ is accurate,
in relative terms, where the IC weight concentrates. In a region with a fixed treated count a
penalized, over-parameterized or overfit ĝ is not, and nothing in the count-based rule detects
it. Whether this grows at larger n with more covariates is a hypothesis; the reported
`scale_n32000` cell (step 7) reads the one rung where the auto bound does not bite.

## 2. Sources, and what they do and do not cover (read first-hand, 2026-12-18)

- **van der Laan, Lin, Carone and Luedtke**, *Stabilized inverse probability weighting via
  isotonic calibration*, arXiv:2411.06342v3.
  - *Covers:* §2.2 eq. (1), balance within level sets of ĝ. §2.3 eqs. (3)-(5): the antitonic
    weight is the inverse of an isotonic regression of 1(A = a) on ĝ, and eq. (4) gives exact
    empirical balance Σ_{i∈L}(1(A_i = a)α*_i − 1) = 0 on every level set L **with finite α***
    (h(∞) := 0), so α* = N_L/t_L there. Algorithm 1: one isotonic fit, not cross-fitted, on the
    pooled out-of-fold ĝ; its boundary correction truncates at 1/{c ∨ ĝ} with c the smallest
    calibrated treated propensity, which is the same as the largest finite treated weight.
    Theorems 1-2: calibration error O_p(n^{-2/3}), and MSE no worse than any monotone transform
    of ĝ. Theorem 3: the cross-fitted IC-**AIPW** of the ATE is asymptotically efficient under
    C1-C2 and D1-D2. §4 (ACIC-2017): an IC-TMLE is simulated; in setting 18 it covers 1.00,
    which reads as conservative (section 6).
  - *Does not cover:* every result assumes C2, strong positivity with α* uniformly bounded. The
    F18 ladder shrinks `lo` with n to hold t_R fixed, so **C2 fails by design: F18 lies outside
    the theorems.** No theorem covers IC-TMLE (§4 is simulation only), and none treats the
    plug-in variance estimator or interval coverage at a fixed sparse count. The paper's
    constraint is a minimum number of *observations* per segment (Appendix B, xgboost
    `min_child_weight`, a Hessian-weight sum), offered to ensure a treated row per level set. A
    minimum *treated* count, and the exact pooled-adjacent-violators routine of section 4.1, are
    this plan's.
  - *So:* the claim that R1 restores coverage at a fixed sparse count rests on this plan's
    derivation (balance per level set under D8's invariant, plus the Cauchy-Schwarz bound of
    section 3), verified by the registered study. That meets CLAUDE.md's theory rule for the
    support label, which is already empirical. The docs cite vdL for the balance property and
    the estimator, never as the warrant for the interval.
- **Tran, Petersen, Schwab and van der Laan**, *Robust variance estimation and inference for causal
  effect estimation*, arXiv:1810.03030v1. §1 and §5.3: the empirical-IF variance is
  anti-conservative under practical positivity violations. §3: a plug-in TMLE of σ² integrated
  over all W. §3.2: the nonparametric bootstrap is generally invalid with adaptive nuisances.
  §4.2: a bootstrap of the targeting step only, with ĝ and Q̂ held fixed.
- **Reading requests (not read, not relied on):** Deshpande and Kuleshov (2023); Ballinari and
  Bearth (2024), cross-fitted isotonic calibration; van der Laan, Luedtke and Carone (2024),
  calibrated debiased ML; Benkeser et al. (2017), only if R2 must be re-argued; Wu et al.,
  arXiv:2511.17907 (downloaded, unread).

## 3. Candidate remedies

Costs were measured on this VM for n = 100,000 and p = 100: a logistic g fit takes 0.17 s, an
unconstrained `IsotonicRegression` on ĝ 0.04 s (49 levels), and the GLM hat diagonal 1.1 s. The
constrained routine of section 4.1 is one sort plus two linear passes; its cost is timed in step 3.

| id | remedy | theory for this defect | fixes p03's arms? | cost at 100k × 100 | verdict |
| --- | --- | --- | --- | --- | --- |
| R1 | **Isotonic-calibrated propensity weights (IC-TMLE)**: calibrate ĝ once, after cross-fitting, under D8's invariant; α* feeds targeting, the IC and the counts | balance on every level set (vdL eq. 4 under D8) restores what the `v`-only MLE gives; estimator and variance read one nuisance | predicted yes: the penalty and in-sample shifts are monotone within R | one sort and two passes per arm, independent of p and the learner | **recommended** |
| R1v | the same calibration in the **variance only** | estimator reads ĝ, variance reads α*: conservative where ĝ is biased up in R, anti-conservative where biased down | yes on this law (ĝ biased up) | same | rejected (D1) |
| R2 | DR-inference g-term (Benkeser 2017, van der Laan 2014; in `DRTMLE`) | zero to first order under a correct Q, which this law has | predicted no | 2 univariate fits per arm | rejected unless P04 contradicts it |
| R3 | leverage or jackknife on the g fit (HC3 on ĝ, leave-one-out ĝ_i) | addresses in-sample overfit only; the shift is a penalty effect present out of fold too (cross-fitted shipped SE/SD 0.908) | partial | 1.1 s for a GLM; undefined for a stacked learner | rejected |
| R4 | bootstrap: full refit, or g-only refit | targets the spread directly; Tran §4.2 holds ĝ fixed and so misses this; §3.2 questions the full refit with adaptive nuisances | likely yes | B × (Q + g fit), minutes each at 100k | offered (`bootstrap=`), not the default |
| R5 | label rule: a propensity-side count, or local g degrees of freedom against t_R | detects without fixing; an ML learner's degrees of freedom are undefined | n/a | cheap | secondary: the label for scopes R1 leaves out (D5, D9) |
| R6 | refuse, or label every supported fit at large n | honest, but removes a claim the probes show is recoverable | n/a | 0 | rejected |
| R7 | Tran §3 plug-in TMLE of σ² over all W | linear in 1/ĝ, so it keeps about 0.8 of the penalty shift; §5.3 reads it as conservative for TMLE | partial | one more learner fit | rejected as primary |

**Why R1 and not R1v: consistency, not a sign.** On a rigid Q the estimator's sparse-region term
is Σ r_i/(nĝ_i), so its variance reads ĝ. R1v puts α* in the variance only. Where ĝ is biased up
in R (D2's penalty), α* > 1/ĝ and R1v is conservative; where ĝ is biased down (out-of-fold noise
with few training treated rows), it is too short. R1v has no sign guarantee. R1 makes the
estimator and its variance read the same α*, and is backed for the estimator by vdL Theorem 2
(MSE no worse than the best monotone transform of ĝ) and Theorem 3 (IC-AIPW efficiency).

**Why the R1 plug-in is exact or conservative, and when it is not.**
- **Rigid Q.** The plug-in is conditionally unbiased for the variance the α* weights give the
  estimator.
- **Absorbing Q.** The region's true term is (N_R/n)²σ²/t_R. Under D8 every level set holds a
  treated row and balances, so the treated weights in R sum to N_R. If R is a union of level sets
  L, Σ_L N_L²/t_L ≥ (Σ_L N_L)²/Σ_L t_L by Cauchy-Schwarz: the plug-in is exact with one level
  set and conservative with more. This holds under constant σ² in R; heterogeneous σ² makes it
  approximate, which the study checks.
- **Where it fails.** (i) Without D8, a control-only block at the bottom of R takes no treated
  weight; the treated weights sum to N_R − N_0, and a learner that separates treated from
  control inside R drives α* → 1 on the treated rows (review 1 found up to 655 such rows, 12% of
  R). (ii) A level set that **straddles** R and the high region reverses the inequality: a
  coarser partition gives a smaller Σ N_L²/t_L, so the plug-in is short. Straddling needs ĝ to
  mis-rank R against the high region; mutation M2 (shuffled ranks) is its control. (iii) Under
  D8 with k_min = 1, a separating learner concentrates R's weight on one treated row (a block of
  all R's controls plus one treated row): balanced but very wide. That over-width is what
  D-F18-2's k_min > 1 candidates price.

**What R1 costs.** It changes point estimates wherever g is estimated, so it is
result-determining across the library (sections 5 and 6, D2, D10).

## 4. Design of R1

### 4.1 Calibration under the level-set invariant (D8)

For each arm a, separately: sort rows by the pooled out-of-fold ĝ_a (in sample on a
`cross_fit=False` fit), pool ties into initial blocks, and run weighted pooled-adjacent-violators
(PAVA) on y = 1(A = a) with the sampling weights as case weights. Then apply the **merge rule**:

1. While some block holds less than k_min weight of arm-a rows, take the deficient block with the
   smallest ĝ.
2. Merge it with the adjacent block whose merge raises the weighted squared error least,
   w₁w₂/(w₁ + w₂)·(m₁ − m₂)², taking the lower-ĝ neighbour on a tie.
3. If the arm's total is below k_min, one block holds every row.

Merging adjacent blocks of a monotone sequence keeps it monotone, so no re-pooling is needed.
Each block's value is its weighted mean, so balance Σ_{i∈L} w_i(1(A_i = a)α*_i − 1) = 0 holds on
every level set, and every α* is finite: Algorithm 1's truncation has nothing left to do. Under
`cluster=`, k_min counts treated clusters (D-F18-2) while the invariant k_min ≥ 1 is automatic
once a block holds a treated row. A 300-case randomized check of this rule (ties, weights,
k_min 1-3) gave monotone output, ≥ k_min treated weight per block, exact per-block balance, and
equality with sklearn's `IsotonicRegression` wherever the unconstrained solution already met the
constraint (scratch script, not kept).

The result is stored as a second `Propensity` with `simplex=False`: per-arm fits under the
constraint need not sum to one, and `Propensity.bounded` then clips column by column. The raw
`Propensity` is kept for diagnostics and for D4's column.

### 4.2 Bounds (D7, recommended option)

- `g_bounds="auto"` clips the raw ĝ **before** calibration and nothing after. Clipping is
  monotone, so it only pools the rows below the bound into one tie. The calibrated weight is
  then bounded by the level-set structure, α* ≤ N_L/k_min, which does the auto bound's job of
  controlling 1/g; the ATT's fixed 0.025 auto bound follows the same rule.
- A numeric `g_bounds` truncates the **calibrated** propensity, so a user's bound still bounds
  the weights. The docs say that such a bound can cut the sparse weights and re-create F18.
- Why not calibrate then auto-bound: at n = 8,000 the auto bound is 0.00622, and the region's
  calibrated value t_R/N_R falls below it whenever t_R ≤ 34, P = 0.386 under
  Binomial(5600, 0.0065), and more often per level set. Review 1 read plug-in ratios of 0.54-0.84
  on exactly those draws. Today this is invisible because D2's raw ĝ (about 0.008) sits above the
  bound.

### 4.3 Scope and wiring

- **Point-treatment `TMLE`**, where the clever covariate is built: EY_a, the ATE, RR and OR,
  binary ATT and ATC, multi-arm EY_a and contrasts, weighted, clustered and missing-outcome fits.
- **Binary ATT/ATC.** The weight (1 − g_r)/g_r = α*_r − 1 on reference rows, from arm r's own
  calibration; Σ over r rows in L of (α*_r − 1) = t_L(a), the ATT balance. This is my
  derivation, gated by the ATT cells.
- **Multi-arm ATT/ATC (D9).** The weight is g_a/g_r, and α*_r − 1 is the odds against r, not
  against a, so the binary identity fails. Recommended: calibrate the pair propensity
  π = g_a/(g_a + g_r) by the same routine on the rows with A ∈ {a, r}; the binary identity then
  holds on that subsample, giving weight π*/(1 − π*). Gated by a new three-arm ATT cell.
- **Known propensities pass through.** `treatment_probabilities=` is used unchanged.
- **Bootstrap.** `bootstrap=` refits re-run calibration inside each resample, or the bootstrap
  measures a different estimator.
- **Observation probability (D3).** The missing-outcome Δ weight is not calibrated; a follow-up
  finding covers it.
- **Other estimators (D5).** `DRTMLE`'s initial ĝ enters the same clever covariate and is
  calibrated. `AdaptiveIPTW` targets its own propensity and falls under the 2026-11-14 rule on
  non-TMLE methods; `CTMLE`'s collaborative g and `RieszTMLE`'s representer have no theory for
  post-calibration. Those three keep their g, and the docs state the F18 limit for them.
- **Counts.** `_arm_leverage.py` reads h from α*, with no formula change; the ATT label's flat
  block is unchanged. A sensitivity sweep re-truncates the calibrated propensity without a refit.

## 5. Steps

The order puts every development selection before **one** registered run (D10).

**Step 1: mechanism probe P04 (development, not gated; budget in D6).**

- Scale law `_mix(120, 0.9, 0.0065, J=400, M=20)`, n = 8,000, unclustered, R = 600 draws.
  **Data and fold splits are seeded by `[18, 4, rep]` and shared by every arm**, disjoint from
  the registered seeds and p01 to p03. Arms differ only in the learner and the variant.
- An R1 prototype (a test-side hook that swaps ĝ for α* before targeting; no library change)
  re-targets from the same initial Q, so a variant costs a targeting step, not a fit.

| arm | g learner | fit | Q | draws |
| --- | --- | --- | --- | --- |
| a1 | D2's (penalized, W0-W5 + v) | cross-fitted | D2 (absorbing) | 600 |
| a2 | unpenalized, W0-W5 + v | cross-fitted | D2 | 600 |
| a3 | penalized, v only | cross-fitted | D2 | 600 |
| a4 | unpenalized, v only | cross-fitted | D2 | 600 |
| a5 | D2's | in sample | D2 | 600 |
| a6 | D2's | cross-fitted | **rigid**: logistic on A, W0-W5, A·W3, no v (still correct) | 600 |
| a7 | D2's plus 30 N(0,1) noise covariates, **in g only** | cross-fitted | D2 | 600 |
| a8 | known g (`treatment_probabilities=`) | n/a | D2 | 600 |
| a10 | default learner library, g and Q | cross-fitted | default | 200 |
| a10k | known g | n/a | default | 200 |

Variants (no refit): raw (shipped); R1 with k_min = 1 under each bound setting of D7 (auto
guards input, calibrate-then-auto, no bound 1e-4), on a1 and a4; R1 unconstrained (no D8), on a1
and a5; R1 (recommended setting) and the R1v replay on a3, a5, a6, a7 and a10; mutations M2
(shuffled ĝ ranks) and M3 (calibration against 1(A ≠ a)) on a1.

Read on every fit: the estimate; the **raw IC SE, the factor 1 + 2/c with its c, and the t
quantile, separately**, and the shipped half-width; B; t_R; whether the calibrated t_R/N_R falls
below the auto bound; the level sets in R, their treated counts, and the rows in control-only
blocks; the replayed plug-in SE at raw ĝ, at α* and at the true g.

**How contrasts are read.** On common draws, an arm contrast is the ratio of mean SE, x over a8
(or a10 over a10k). Where the estimator does not move, the SD cancels. Per-replicate SE has a CV
of about 0.09 at n = 8,000 (p01), so the SD of a ratio of means is at most 0.09·√2/√R: **0.0052
at R = 600 and 0.009 at R = 200** (at zero correlation; positive correlation shrinks it). A
tolerance of ± 0.016 is three paired SDs at R = 600. Absolute SE/SD carries the SD estimate's
relative error 1/√(2R) = 0.029, common to every arm on one Q, so absolute bands are wider.

Predictions, filed before the run (shipped basis unless named):

- **P0, absorbing Q.** The SD of the estimate on a1-a5 and a7 is within ± 0.02 of a8's (p03:
  0.0519-0.0528).
- **P1, raw shortfall per arm** (mean SE over a8): a1 0.90 ± 0.03; a3 0.91 ± 0.04 (the penalty
  alone); a5 0.85 ± 0.03; a2 1.01 ± 0.04; a4 1.01 ± 0.03; a7 ≤ 0.90. The tolerances are three
  paired SDs plus an allowance for p03's different draws. Mechanistic form: per arm, the mean
  replay ratio (raw ĝ over true g) is at least mean √(1 − s + sB²) − 0.01, with s the region's
  share of the true-g plug-in variance, and exceeds it by at most 0.06 (Jensen).
- **P2, R1 fixes it.** Under D7's recommended setting and k_min = 1, mean SE over a8 lies in
  [0.97, 1.10] on a1, a3, a5 and a7, on both the shipped and the raw IC basis.
- **P3, rigid Q (M1, review should-fix 9).** On a6: (i) raw shipped SE/SD lies in
  [0.94, 1.10], with no F18 shortfall, because estimator and plug-in both read ĝ; (ii) SD(a6
  raw)/SD(a1) lies in [0.82, 0.97]; (iii) SD(a6 R1)/SD(a1) lies in [0.95, 1.05]; (iv) R1v's mean
  SE over raw a6's is ≥ 1.05, so R1v is conservative here (sign: positive).
- **P4, bound order (B1).** On a1 and a4, in draws with calibrated t_R/N_R below the auto bound
  (about 39%), calibrate-then-auto reads mean SE over a8 at least 0.06 below the recommended
  setting; in the other draws they agree within 0.02. No-bound agrees with the recommended
  setting within 0.02 on all draws.
- **P5, cross-fit vs in sample.** B on a1 and a5 agrees within 0.03 (paired), and the dispersion
  t_R·Σ(1/ĝ²)/(Σ1/ĝ)² over R's treated rows is larger on a1 by at least 0.05.
- **P6, the invariant (B2).** The unconstrained fit leaves control-only rows in R in more than
  half the draws on a1 and a5; the constrained fit leaves none, and its mean raw IC SE on a5
  exceeds the unconstrained one by at least 2%.
- **P7, default library (no prediction of sign).** Reported: a10's mean SE over a10k's, with its
  paired SD. The shortfall counts as **shown** if the ratio plus three paired SDs is below 0.98.
  If it is shown, R1 on a10 reads in [0.97, 1.10].
- **Mutations.** M2 reads mean SE over a8 ≤ 0.90; M3 fails grossly. These feed the forecasts of
  the controls in step 7.

Stop rules: P2 fails, stop and re-plan. P3(i) fails (a rigid Q also falls short), the mechanism
is wrong; re-plan. P4 fails, re-ask D7 with the numbers. P3(iv) has the wrong sign, re-ask D1.
P7 decides how D2 is re-asked. Output: `fixes/F18/probes/p04_mechanism.{py,txt}`, a compact
per-replicate `.json` under 5 MB, and a note in the diagnosis.

**Step 2: owner card.** D1, D2 (re-asked with P7 and the regeneration list from the study
registry), D5, D7, D8, D9 and D10, with P04's numbers. D11 can go first, before P04 (section 7).

**Step 3: library implementation (branch `claude/x151-f18-calibrated-g`).**

- New module `src/cleverly/estimators/_propensity_calibration.py`: the constrained PAVA of
  section 4.1, the bound rule of 4.2, and D9's pair calibration. Wire it as section 4.3 lists,
  including `bootstrap=` resamples and the `treatment_probabilities=` pass-through. Add D4's
  column if chosen.
- Join `tests/docs_map.py` and a tier list in `tests/tiers.py` for the new unit module. Record in
  `docs/architecture-invariants.md` that one calibrated α* feeds targeting, the IC and the counts,
  and that the auto bound acts before calibration.
- `PROPENSITY_CALIBRATION_MIN_TREATED` in `_inference_status.py` carries the provenance comment
  the other constants carry (filled at step 4).

Unit tests (`tests/unit/test_propensity_calibration.py`):

- **U1, balance.** Σ_{i∈L}(1(A=a)α* − 1) = 0 on every level set (all hold a treated row under
  D8), with a nonzero witness: ĝ × 1.3 on a block fails before calibration, passes after.
- **U2, fixed point.** An already balanced ĝ (the `v`-only MLE on a two-level law) is unchanged
  within 1e-12.
- **U3, ATT.** The binary weight is α*_r − 1 on reference rows, plus the arm-flip identity of the
  existing ATC test. A three-arm case where α*_r − 1 ≠ g_a/g_r fails under the binary identity
  and passes pairwise balance Σ_{r rows in L} w = t_L(a) under D9's pair calibration.
- **U4, mutations that must fail.** M1 identity calibration; M2 shuffled ĝ ranks (the low-block
  weight moves by more than 20% on the two-block law); M3 calibration against 1(A ≠ a).
- **U5, weights.** Weighted balance on a weighted law.
- **U6, the invariant (B2).** (a) Witness: one region of 2,000 rows with 20 treated, and a ĝ
  that ranks every treated row above every control. Unconstrained, Σ_treated α* = 20 (α* = 1);
  constrained, Σ_treated α* = 2,000 = N_R and Σ α*² ≥ N_R²/t_R. (b) Randomized inputs with ties
  and weights: the output is monotone, each block holds ≥ k_min treated weight, the fitted
  values are block means, and the output equals `IsotonicRegression` wherever the unconstrained
  fit already meets the constraint. (c) The merge rule is deterministic under ties. (d) An arm
  below k_min gives one block.
- **U7, bound order (B1).** At n = 8,000, a level set of N_L = 4,000 with t_L = 10 calibrates to
  0.0025, below the auto bound 0.00622. Under `"auto"` its treated weight is exactly 400; under
  `g_bounds=0.01` it is exactly 100. Applying the auto bound after calibration (weight 160.8) must
  fail the test. Rows of ĝ below the auto bound are pooled into one tie before calibration.
- **U8, known g.** A supplied `treatment_probabilities=` is used unchanged.
- **U9, bootstrap.** Each resample recalibrates: calibration runs once per resample, and a
  resample's α* differs from the full-data α* on its rows.
- **U10, storage.** The calibrated binary propensity has `simplex=False` and `bounded` clips per
  column; the ATE reads each arm's own calibration.

Run the new module's tests and the touched modules' tests locally; CI runs the fast suite. Run
`nox -s docs`.

**Step 4: development selection D-F18-2 (k_min).**

- Candidates: k_min ∈ {1, 5, 10, 20}, treated rows (treated clusters on clustered fits). The
  value 1 means the invariant alone. The bound rule is fixed by D7, not tuned.
- Pool: the sparse-arm-support gated cells, the two scale cells, `scale_IS`, `scale_rigidQ` and
  `scale_noise30`, on development seeds `[18, 5, ...]`, R = 600 per cell. One fit per draw; the
  candidates are post-processings with re-targeting.
- Rule: the smallest k_min where every cell meets the per-cell bar of 0.935, the pooled bar of
  0.945 holds, and the median shipped SE/SD on the gated cells rises by no more than 0.03 over
  main. Report per cell the share of fits whose SE exceeds the cell's SD by more than 15%, so F5
  gets a distribution, not a median.
- If F5's 0.2.12 selection (step 5) is ready to run, select k_min jointly with its multiplier as
  one more factor; otherwise k_min first, on today's multiplier.
- Output: `fixes/F18/d1/`, a select output, and the constant with its provenance.

**Step 5: F5's 0.2.12 multiplier selection on the calibrated SE** (owned by X151-F5; section 6).

**Step 6: declaration and forecast.** Draft the amended sparse-arm-support declaration (revision
F18, carrying F5's replacement). File the forecast from D-F18-2's development readings, not from
nominal (section 5, pass probability), and get an Opus design review.

**Step 7: one registered run (amend `sparse-arm-support` as revision F18).** R1 and F5's
replacement move every cell, so the whole study reruns on fresh seeds: 172,400 replicates plus
the SL block, about 8 core-hours plus SL, and about 6 more for the cells and controls below.
Added cells, cross-fitted unless stated:

| cell | law | n | R | role |
| --- | --- | --- | --- | --- |
| `scale_L0.0065_noid` | as registered | 8,000 | 2,000 | gated |
| `scale_L0.0065_id` | as registered, clustered | 8,000 | 2,000 | gated |
| `scale_IS` | scale law, `cross_fit=False` | 8,000 | 2,000 | gated |
| `scale_rigidQ` | scale law, a6's Q | 8,000 | 2,000 | gated |
| `scale_noise30` | scale law, 30 noise covariates in g's design only | 8,000 | 2,000 | gated |
| `ladder_n4000` | `_mix(60, 0.9, 0.013, J=200, M=20)` | 4,000 | 2,000 | gated |
| `A3_ATT` | `_arm3(0.03)`, ATT of each arm against 0 (D9) | 8,400 | 2,000 | gated if multi-arm ATT is supported, else reported |
| `SL_scale` | scale law, default learner | 8,000 | 500 | reported |
| `scale_n32000` | `_mix(480, 0.9, 0.00323, J=1600, M=20)`, lo = 1.2 × auto bound, t_R ≈ 72 | 32,000 | 300 | reported |
| `DRTMLE_scale` | scale law, `DRTMLE` (D5) | 8,000 | 500 | reported |

The D2-learner ladder stops at 8,000 because at 16,000 the auto bound (0.0041) exceeds the scaled
true propensity (0.00325), a truncation-bias law on main. `scale_n32000` keeps `lo` above the
bound so main and R1 read the same law.

Gates per new gated cell, on supported fits of EY1 and the ATE (the ATT on `A3_ATT`): coverage
≥ 0.935 and shipped SE/SD ≥ 0.93. The existing gates are unchanged. Clustered cells, including
the `ct` cells kept from the registered study, report the level-set count per fit in rows and in
clusters, and they are the witness for cluster-assigned treatment.

**Pass probability.** At a true coverage of 0.95 and R = 2,000, the coverage SE is 0.0049 and
P(cov ≥ 0.935) = 0.999 per test. A perfect fix is not assumed: if R1 reaches SE/SD 0.97
(coverage about 0.943), P is about 0.95 per test, and over 14 tests the independent bound falls
near 0.5 (correlation helps somewhat). The declaration therefore files each test's probability
from D-F18-2's development coverage and SE/SD, and states the joint figure **together with the
existing gates' forecasts, recomputed under R1 and F5**, since every cell moves. If the joint
figure is under the owner's bar, the new cells' R rises; the gates do not loosen.

**Controls** on `scale_L0.0065_noid`. Each fires on **both** EY1 and the ATE, read on the gate's
basis; forecasts are refiled after F5's selection.

- **M1, identity calibration**, R = 2,000: fires if SE/SD ≤ 0.93. Expected about 0.87 with
  relative SE 0.016, so z ≈ 4 and P(fire) > 0.999 per estimand.
- **M2, shuffled ĝ ranks**, R = 500, unconditional: fires if SE/SD ≤ 0.90 (straddling level sets;
  P04's M2 reading files the forecast).
- **M3, calibration against 1(A ≠ a)**, R = 500: fires if coverage ≤ 0.90; gross failure
  expected.
- **Null, the `v`-only unpenalized g**, R = 1,000: SE/SD stays in [0.95, 1.10].

Reported, not gated: per cell, the share of fits whose SE exceeds the SD by more than 15%, and
SE/SD > 1.20, both to the X151-F5 ledger; the reported cells above.

**Step 8: regeneration and docs.**

- `python -m tests.docs_impact --worktree` lists the pages. In
  `docs/technical-reference/inference.md`, replace D11's interim limit with the calibrated-weight
  rule, the bound semantics of D7, and the scopes left out (D3, D5, D9). Cite vdL et al. in
  `docs/references.md` for balance and the estimator only (section 2). Close the finding and
  update the roadmap.
- The library-wide regeneration runs **once**, for R1 and F5's replacement together, after the
  post-release reruns Q1 to Q5 (RUN pinned at 08a5e5ac), which validate 0.2.11 and stay valid for
  it. The PR body lists the regenerated studies from the study registry.

## 6. Interaction with the 0.2.12 F5 multiplier replacement

The F5 factor m = 1 + (2 + b)/c and its allowance b were selected against today's plug-in SE,
and the docs say b covers "learner shrinkage of the propensity in the sparse stratum", which R1
removes at the source. R1 changes both inputs of the factor: the base SE rises where ĝ is
unbalanced, and c reads α*'s flatter weights, moving toward the treated count. The over-width reds
(SE/SD 1.09-1.3 at few clusters, up to 1.2 on case-control) are owned by X151-F5. R1 can raise
them through fragmentation (review 1 read calibrated plug-ins up to 1.17 of balanced, about 1.08
in SE, before the factor; vdL's ACIC setting 18 IC-TMLE covers 1.00), and lower them where
cross-fit noise in ĝ inflated the weights.

- **Rule:** F5's 0.2.12 selection runs on the calibrated SE, after D-F18-2 or jointly with k_min.
  It must not tune against the uncalibrated SE.
- `ARM_SUPPORT_FLOOR_IN_SAMPLE` = 160 exists because in-sample g overfits a sparse arm. R1
  addresses that cause, so F5's selection re-reads the in-sample rungs.
- F18 therefore ships when F5's 0.2.12 work ships (D10), and D11's interim text covers 0.2.11
  users until then.

## 7. Recommended route

Take **R1, isotonic-calibrated propensity weights** under the treated-row invariant (D8), with
the auto bound acting before calibration and a user bound after (D7), used for targeting, the IC
and the counts. Choose k_min by D-F18-2 and F5's multiplier on the calibrated SE, then run the
amended sparse-arm-support study once with both. Ship D11's interim doc text now.

R1 is learner-agnostic (a 1-D post-processing of ĝ, whatever the learner), has a first-hand
source for its balance and for the estimator's efficiency, keeps the estimator and its variance
on one nuisance, and removes the propensity-shrinkage term that the F5 allowance only
approximated. Its interval claim rests on this plan's derivation and the registered study, not on
the source. Its cost is regeneration, not computation.

**D11 interim text** for `inference.md`, replacing "(X151-F18, under diagnosis)": "At n = 8,000 on
a law with 120 sparse covariate strata, supported ATE and treated-mean intervals with counts well
above 20 covered 0.913 to 0.919, with an SE ratio near 0.87 (X151-F18). The shortfall comes from
the propensity fit where a small, fixed number of treated rows (about 36 here) sits in a large
low-propensity region. A penalized propensity model, or one that includes covariates that do not
affect treatment, overstates the propensity there, and the influence-curve variance inherits the
error. With the true propensity the same fits covered 0.940 to 0.948. The count behind the
support label is computed from the same fitted propensity and cannot detect this, so a supported
interval can be short when few treated rows inform a large low-propensity region."

## 8. Decisions for Eric

Each decision is written for a card: the question, options with a label and a one-sentence
consequence, the recommended option, and the reason.

**D1. Which remedy: calibrated weights for the estimate and the SE (R1), or the SE only (R1v)?**
1. *R1: calibrate estimate and SE.* Point estimates move wherever g is estimated; the estimator and
   its SE read one calibrated propensity, so the SE is right whichever way the learner errs.
2. *R1v: calibrate the SE only.* No point estimate moves and less regenerates, but the SE and the
   estimator read different weights: wide where g is biased up, short where it is biased down.

Recommend 1: consistency of estimator and variance, backed by vdL Theorems 2-3 for the
estimator; R1v has no sign guarantee (section 3).

**D2. Should calibration be on by default? (Re-asked with P04's default-library numbers.)**
1. *On by default.* Every estimated-g TMLE result moves and regenerates; every user's propensity
   learner gets the protection.
2. *Opt-in keyword.* `calibrate_propensity=True`; defaults are unchanged, but supported default
   fits can stay short and need an R5 label rule to be honest.

Recommend 1, provisionally: calibration is learner-agnostic and users bring their own propensity
learners (2026-11-30), so the library cannot know which fits are affected. Re-ask with P7 and the
regeneration list.

**D3. Calibrate the missing-outcome observation probability too?**
1. *No: file a follow-up finding.* Missing-outcome fits keep a raw observation weight and the docs
   state the limit; a new finding probes whether F18 occurs there.
2. *Yes: calibrate it in this fix.* The same mechanism is handled now, but whether to calibrate
   the product g·π or each factor has no source, and a gated missing-outcome cell is needed.

Recommend 1: which quantity to calibrate is an open design question, and no probe shows the
shortfall there yet.

**D4. Report the calibration shift in `to_frame()`?**
1. *Add a reported column.* `propensity_calibration_shift` (plug-in variance at α* over that at
   raw g) shows per fit how far calibration moved the SE; it is not a label rule.
2. *No column.* Less output; the shift is visible only by refitting without calibration.

Recommend 1: it lets a user see when their learner's propensity was off where it mattered.

**D5. Which estimators that fit their own g get calibration?**
1. *TMLE and DRTMLE; limit for others.* DRTMLE is calibrated with a reported cell; AdaptiveIPTW,
   CTMLE and RieszTMLE keep their g and the docs state the F18 limit for them.
2. *TMLE only; limit for the rest.* DRTMLE keeps its raw g with a stated limit; less to validate.
3. *All four.* Also post-calibrates CTMLE's collaborative g, AdaptiveIPTW's targeted g and a Riesz
   representer, none of which has theory for it.

Recommend 1: DRTMLE's initial g enters the same clever covariate; the other three target or
select their own g, and AdaptiveIPTW also falls under the 2026-11-14 rule.

**D6. Approve the development compute before the registered run?**
1. *P04 with the default arm, D-F18-2.* About 6 core-hours for P04's D2 arms, up to 10 for the
   default-library arms (timed on 5 draws first, capped), and about 3 for D-F18-2.
2. *P04 without the default arm.* Saves up to 10 core-hours, but D2 is then decided without
   knowing whether default fits show the shortfall.

Recommend 1: D2 moves every estimated-g result in the library and should rest on that number.

**D7. What does `g_bounds` mean once the propensity is calibrated?**
1. *Auto guards input; user bound after.* The auto bound clips raw g before calibration only, so
   sparse weights stay N/t; a numeric g_bounds truncates calibrated g and keeps its meaning.
2. *Any bound after calibration.* One meaning for every bound, but the auto bound re-truncates the
   sparse region in about 39% of scale-law draws, and F18 returns there.
3. *Any bound before calibration.* Sparse weights are never cut, but a user's g_bounds no longer
   bounds the weights: they can reach N_L/t_L.

Recommend 1: under D8 the calibrated weight is bounded by its level set (≤ N_L/k_min), which does
the auto bound's job, while a user who sets a number gets the truncation asked for.

**D8. How are level sets with no treated row handled?**
1. *Every level set holds a treated row.* A constrained PAVA merges deficient blocks into the
   nearer neighbour; balance holds on every level set and the plug-in is at least the balanced one.
2. *The paper's truncation only.* Control-only blocks get the largest finite weight; treated
   weights can sum to less than N_R and the SE collapses under a separating learner.
3. *A minimum of rows per segment.* The paper's xgboost option counts all rows, not treated ones,
   so a large control-only segment can still occur.

Recommend 1: it is the only option under which the conservativeness argument holds; k_min above
1 is then tuned in D-F18-2.

**D9. How are multi-arm ATT/ATC weights calibrated?**
1. *Calibrate the pair propensity.* Calibrate P(A=a | W, A in {a, r}) on the a and r rows, so the
   binary identity holds pairwise; this plan's derivation, gated by a new three-arm ATT cell.
2. *Multiply per-arm calibrations.* Uses calibrated g_a times α*_r; no balance property and no
   source, and it needs the same three-arm ATT cell.
3. *Leave multi-arm ATT uncalibrated.* Multi-arm ATT/ATC keep raw g with a stated F18 limit;
   binary ATT and every other estimand are calibrated.

Recommend 1: it reduces to the binary case, where balance holds exactly.

**D10. Run the registered study once, with F5's replacement, or twice?**
1. *One joint run with F5's change.* One sparse-arm-support run (about 14 core-hours) and one
   library regeneration (about 2,400 core-hours, shared with F5); F18 waits for F5's selection.
2. *Two runs: F18 now, F5 later.* F18 ships sooner, but the study and every study R1 moves
   regenerate again once F5 re-selects its multiplier on the calibrated SE.

Recommend 1: F5 must re-select on the calibrated SE, so a separate F18 run is invalidated by it.

**D11. What should `inference.md` say about F18 until the fix ships?**
1. *State the measured limit and cause.* Replace "under diagnosis" with section 7's text: the
   shortfall, its cause, and that the count label cannot see it.
2. *Limit plus a learner hint.* Option 1 plus a note that a smaller propensity model avoided it
   here; users might drop confounders from g on that hint.
3. *Keep "under diagnosis".* No doc change until the fix; users get no description of when a
   supported interval can be short.

Recommend 1: the diagnosis is done, and users need the limit now; a learner hint risks
confounding bias.
