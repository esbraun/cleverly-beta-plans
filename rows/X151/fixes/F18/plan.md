# X151-F18 fix plan: the influence-curve SE is short in a fixed-count sparse region

Rev 5, 2026-12-19 (P04's readings folded in; step 1 "Outcome")

Status: plan only, for a repeat review and then the owner (Eric). Library base: cleverly-tmle
main 08a5e5ac. Inputs: `findings/X151-F18.md` (plans `external-review/library-audit-2026-12-06/`),
`fixes/F18/diagnosis.md`, probes p01 to p04 here, and plan reviews 1 to 3. The D1 and D3-D11
cards were answered on 2026-12-19 (all as recommended). P04, P04b and P04c then showed the
estimator does not read the **level** of the fitted propensity in the sparse region, only its
shape, so the recommended remedy moves from R1 to **R1s**: calibrate the level of the variance's
weights on each level set and keep ĝ's shape inside it; the estimate is untouched. D1 was
re-asked (R1s, R1v or R1) beside D2. Eric answered both on 2026-12-19 19:19Z: D1 "R1s: fix SE
level, keep shape" and D2 "On by default". Sections 3-8 are written for R1s; "the calibrated SE"
means R1s.

## 1. What the probes establish, and what they rule out

- **The estimator is right; its variance estimate is not.** In p03 the Monte Carlo SD of EY1 is
  0.0519 to 0.0528 in all four propensity arms, and |bias|/SD is under 0.05. Only the reported SE
  moves: SE/SD is 0.908 cross-fitted and 0.852 in sample with D2's propensity learner, and 1.021
  and 0.974 with an unpenalized logistic on `v` alone. With the true propensity (p02), SE/SD is
  1.006. P04, on 600 shared draws, reads 0.850 cross-fitted and 0.801 in sample with D2's
  learner, and 0.963 with the unpenalized `v`-only logistic, against 1.000 with the true
  propensity.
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
was predicted to come mostly from the dispersion of out-of-fold 1/ĝ² (Jensen). P04 refuted that
(P5): B and the dispersion agree cross-fitted and in sample, and the in-sample fit's own Q
residuals shrink its plug-in even at the true g (0.936 of the SD, against 0.972 cross-fitted).

**What P04 established about the mechanism.** The plug-in IC reads ĝ's level in R, and the
estimator does not (it self-normalizes there and reads only ĝ's shape; section 3). That holds for the absorbing Q and also for a rigid, correct
parametric Q (a6): there the estimator's SD is 0.95 of a8's, and the plug-in at the true g with
a6's own Q residuals matches it (SE/SD 1.002), while the replay at the bounded raw ĝ reads 0.856
(the shipped raw IC, 0.842). Across
every arm the replay ratio sits on the Jensen bound √(1 − s + sB_g²) to within 0.03 on its
bounded replay (0.01 on a1, a3, a4 and a5; P1-mech). Both a penalty and the auto bound's clip
bias ĝ up in R (step 1, Outcome).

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
  - *So:* the claim that the calibrated SE restores coverage at a fixed sparse count rests on this plan's
    derivation (balance per level set under D8's invariant, plus the Cauchy-Schwarz bound of
    section 3), verified by the registered study. That meets CLAUDE.md's theory rule for the
    support label, which is already empirical. The docs cite vdL for the balance property only:
    under R1s the estimator is not vdL's, and vdL is never the warrant for the interval.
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
| R1 | Isotonic-calibrated propensity weights (IC-TMLE): calibrate ĝ once, after cross-fitting, under D8's invariant; α* feeds targeting, the IC and the counts | balance on every level set (vdL eq. 4 under D8); estimator and variance read one nuisance | yes (P04 P2), but the estimator gains nothing and loses 2-9% MSE at k_min = 5 (P8, P04b) | one sort and two passes per arm | D1 option 2 |
| R1s | **Level-calibrated variance**: on each level set L of the constrained calibration (k_min treated rows), the variance's treated weight is (1/g̃_i)·N_L/Σ_{treated in L}(1/g̃), with g̃ the auto-bounded ĝ the estimator targets with; arm 0 alike; used by the **IC and the counts only**; targeting is unchanged | the estimator self-normalizes in R: it ignores ĝ's level there but reads its (bounded) shape (P04, P04b). R1s balances every level set and keeps that shape; Cauchy-Schwarz across level sets makes its plug-in conservative (section 3) | yes: coverage 0.952-0.970 and SE/SD 1.018-1.071 at k_min = 5 on the six arms read (a1, a3, a5, a6, a7, a9); a7 1.022; largest weight × auto bound 2.2-2.7 at the 99th percentile, as α*'s; MSE unchanged | same | **recommended** |
| R1v | **Flat calibrated variance**: α* (constant within each level set) in the IC and counts only | the same balance, but flat inside a level set, so it drops the shape the estimator carries | within 0.005 of R1s on five arms; on a7 (30 noise covariates) SE/SD 1.010 against R1s's 1.022, coverage 0.950-0.953: the least margin of the three | same | D1 option 2 |
| R2 | DR-inference g-term (Benkeser 2017, van der Laan 2014; in `DRTMLE`) | zero to first order under a correct Q, which this law has | predicted no | 2 univariate fits per arm | rejected (P04: the estimator does not read ĝ's level, so a g-term adds nothing) |
| R3 | leverage or jackknife on the g fit (HC3 on ĝ, leave-one-out ĝ_i) | addresses in-sample overfit only; the shift is a penalty effect present out of fold too (cross-fitted shipped SE/SD 0.908) | partial | 1.1 s for a GLM; undefined for a stacked learner | rejected |
| R4 | bootstrap: full refit, or g-only refit | targets the spread directly; Tran §4.2 holds ĝ fixed and so misses this; §3.2 questions the full refit with adaptive nuisances | likely yes | B × (Q + g fit), minutes each at 100k | offered (`bootstrap=`), not the default |
| R5 | label rule: a propensity-side count, or local g degrees of freedom against t_R | detects without fixing; an ML learner's degrees of freedom are undefined | n/a | cheap | secondary: the label for scopes R1s leaves out (D5, D9) |
| R6 | refuse, or label every supported fit at large n | honest, but removes a claim the probes show is recoverable | n/a | 0 | rejected |
| R7 | Tran §3 plug-in TMLE of σ² over all W | linear in 1/ĝ, so it keeps about 0.8 of the penalty shift; §5.3 reads it as conservative for TMLE | partial | one more learner fit | rejected as primary |

**Why R1s, not R1v or R1 (rev 5, from P04, P04b and P04c).** Rev 4 chose R1 on the premise that a rigid
Q's sparse-region term is Σ r_i/(nĝ_i), so the estimator's variance reads ĝ, and R1v would then
have no sign guarantee. P04 refuted the premise. Regressing each arm's estimate on a8's (known g)
over the shared draws gives slopes of 0.98-1.01 on the absorbing-Q arms and 0.93 on the rigid
Q, flat across B; P04b's a9, a rigid Q with W0 dropped (misspecified everywhere), reads 0.94,
and its known-g variant 0.96. The estimator's variance is the plug-in at the **true** g with
its own Q residuals on the rigid-Q arms (SE/SD 1.002 on a6, 1.012 on a9), and somewhat below it
elsewhere (0.94-0.97). The reason is self-normalization: the scalar fluctuation's ε·H is about the
mean residual over R when 1/ĝ varies little there, so the estimator is Hájek-like in R. It
ignores ĝ's level there and reads its shape (R1's 3.5-6.5% SD rise is the shape changing). Its
variance in R rises with the dispersion of 1/ĝ over R's treated rows, disp = t_R·Σ(1/ĝ²)/(Σ1/ĝ)²,
but by less than disp itself (no exact form is claimed): on a7 the SD over a8's rises 1.011,
1.028 and 1.038 across disp tertiles of mean 1.10, 1.15 and 1.23. R1s keeps the shape the
estimator targets with (the auto-bounded ĝ) inside each level set and balances its level, so its
plug-in carries the dispersion term in full and is conservative, more so with more level sets
(next paragraph). R1v flattens the shape inside each level set and drops the term: on a7 (mean
disp 1.16) R1v reads SE/SD 1.010 at k_min = 5 against R1s's 1.022; elsewhere the two agree
within 0.005 (`probes/p04_out/p04c_summary.txt`; per-tertile readings there have SE near 0.05
and are not used as evidence). Taking the shape from the unbounded ĝ instead reads 1.047 on a7,
with the largest weight × auto bound up to 3.6 (99th percentile) against 2.2 bounded: wider
than the estimator's own shape warrants, and an extrapolated 1/ĝ that D7 rules out. Neither
sign depends on ĝ's bias. R1 changes the estimator to
one with larger variance and no measured gain: at k_min = 5 its MSE rises 2-3% cross-fitted, 5%
on the default library, 8% on a9 and 9% in sample, and at k_min = 1 up to 20%
(`probes/p04_out/p04b_r1v.txt`). vdL's Theorem 2 (calibration does not hurt MSE) assumes C2,
which this law violates by design, and P04 shows the cost. On the six arms P04c read, R1s's
coverage matches R1's (0.952-0.970) at the raw estimator's SD, and its SE/SD reads 1.018-1.071
at k_min = 5 and 1.018-1.086 at 1. The R1v and R1s readings are emulations: the shipped raw interval
is widened by the replay ratio at the initial Q, keeping the raw count c, multiplier and df,
which the calibrated counts move slightly (on a1 mean c 34.4 raw, 30.3 at α*; under 1% in the
multiplier). On the default library (a10), P04 read R1v at SE/SD 0.965-0.999 against a
known-g fit that is itself short, coverage 0.983-0.992 on 120 draws; P04c's 40 draws read R1s
within 0.13% of R1v there (paired replay ratio 1.0013, SE 0.0015), with the largest weight ×
auto bound at 1.41 (99th percentile): flexible learners did not widen R1s here. That is D2's
precondition on the default library; `SL_scale` reads it again at R = 500 in step 7. a9's misspecification
(W0 dropped) is unrelated to ĝ's ranking inside R, so a misspecification aligned with that
ranking is untested; that is the open case for R1, which D1's option 3 keeps.

**Why the calibrated plug-in is exact or conservative, and when it is not.**
- **Rigid Q.** The estimator's variance is the true-g plug-in (P04 a6, P04b a9); R1s's plug-in
  reads 1.05-1.09 of it (P04c), conservative.
- **Absorbing Q.** The region's true term rises with disp but by less than disp (a7 above).
  Under D8 every level set holds a treated row and balances, so the treated weights in R sum to
  N_R; R1s carries the full disp term inside each level set, which only adds to the
  conservative side. If R is a union of level sets
  L, Σ_L N_L²/t_L ≥ (Σ_L N_L)²/Σ_L t_L by Cauchy-Schwarz: the plug-in is exact with one level
  set and conservative with more. This holds under constant σ² in R; heterogeneous σ² makes it
  approximate, which the study checks.
- **Where it fails.** (i) Without D8, a control-only block at the bottom of R takes no treated
  weight; the treated weights sum to N_R − N_0, and a learner that separates treated from
  control inside R drives α* → 1 on the treated rows (review 1 found up to 655 such rows, 12% of
  R). (ii) A level set that **straddles** R and the high region reverses the inequality: a
  coarser partition gives a smaller Σ N_L²/t_L, so the plug-in is short. Straddling needs ĝ to
  mis-rank R against the high region; mutation M2 (shuffled ranks) is its control. (iii) With
  level sets defined as runs of equal fitted value (section 4.1), a learner that ranks every
  treated row of R above every control gives one level set and α* = N_R/t_R on every treated
  row, the balanced value. What remains is a large control block ranked next to a lone treated
  row whose other neighbour has a higher frequency: at k_min = 1 the merge gives that one row the
  whole block's weight (N_L up to a large share of n), balanced but very wide and noisy, with a
  relative error near 1/√t_L. That over-width, and the loss of the old weight ceiling (D7), are
  what D-F18-2's k_min > 1 candidates price.

**What R1s costs.** No point estimate moves. Every interval of an estimated-g TMLE or DRTMLE
fit moves (D2), so it is still result-determining for intervals and support verdicts across the
library (sections 5 and 6, D10). It is conservative: SE/SD 1.02-1.03 at k_min = 5 on the
cross-fitted absorbing-Q and noise arms, 1.05-1.07 on the rigid Qs, and up to 1.2% wider than
R1v (on a7).

## 4. Design of the calibrated variance (R1s)

### 4.1 Calibration under the level-set invariant (D8)

For each arm a, separately: sort rows by the pooled out-of-fold ĝ_a (in sample on a
`cross_fit=False` fit), pool ties into initial blocks, and run weighted pooled-adjacent-violators
(PAVA) on y = 1(A = a) with the sampling weights as case weights.

**Level sets.** A block is a maximal run of equal fitted value, as in vdL's definition (the level
sets of the fitted function). PAVA pools adjacent blocks on a violation **or on equal values**,
and the merge rule re-pools equal values after every merge. Two adjacent blocks L and M have
equal values when |Σ_L wA·Σ_M w − Σ_M wA·Σ_L w| ≤ 1e-12·Σ_L w·Σ_M w (a relative tolerance on
the cross-multiplied weighted means), so equal means in floating point do not stay as separate
blocks. The fitted values are the same under
either pooling convention, but the blocks are not: on U6(a)'s witness, strict pooling puts weight
1,981 on one treated row (Σα*² = 3.92M), while equal-value pooling gives α* = 100 = N_R/t_R on
every treated row (Σα*² = 200,000).

**Counts.** A block's count is the number of rows with A = a and w > 0 (distinct such clusters
under `cluster=`). Its value and the balance stay in weights: the value is Σ_L wA/Σ_L w. So a lone
treated row of weight 0.3 satisfies k_min = 1, and a treated row of weight 0 does not. Rows of
weight 0 take the value of the level set they fall in.

Then apply the **merge rule**:

1. While some block's count is below k_min, take the deficient block with the smallest ĝ.
2. Merge it with the adjacent block whose merge raises the weighted squared error least,
   w₁w₂/(w₁ + w₂)·(m₁ − m₂)², taking the lower-ĝ neighbour on a tie; then re-pool equal values.
3. If the arm's total count is below k_min, one block holds every row.

Merging adjacent blocks of a monotone sequence gives a value between theirs, so the output stays
monotone, and each merge removes a block, so the rule terminates. The rule is a greedy heuristic,
not the constrained least-squares optimum; nothing here needs the optimum. Each block's value is
its weighted mean, so balance Σ_{i∈L} w_i(1(A_i = a)α*_i − 1) = 0 holds on every level set, and
every α* is finite: Algorithm 1's truncation has nothing left to do. A 300-case randomized check
of this rule (ties, exponential weights, k_min 1-3, both input orders) gave monotone output, the
count in every block, exact per-block balance, the same output under reversed input order, and
equality with sklearn's `IsotonicRegression` at k_min = 0 (scratch script, not kept).

The result is stored as a second `Propensity` with `simplex=False`: per-arm fits under the
constraint need not sum to one, and `Propensity.bounded` then clips column by column.

**Variance weights (R1s).** The calibration supplies the level sets and their balanced level;
g̃, the auto-bounded ĝ that targeting uses, supplies the shape. On each level set L of arm a, a
row with A = a gets the propensity g̃_a,i·Σ_{A=a in L}(w/g̃_a)/Σ_L w (sampling weights w; 1 when
unweighted), so its inverse sums to N_L over L's arm-a rows, exactly as α* does, while the ratios
between rows stay g̃'s. Inside a level set, two rows' weights differ by at most the ratio of
their bounded g̃, which the auto bound caps, so the largest weight stays near α*'s (P04c: 99th percentile of the largest weight ×
auto bound 2.2-2.7, α* 2.2-2.6); the fit records it. Under a numeric `g_bounds`, g̃ is ĝ
clipped at that bound, and the rescaled propensity is truncated at it too (D7). With one
row per level set, or ĝ constant on L, this is α*. This propensity feeds the influence curve and
the support counts only. Targeting, and so the point estimate, keep the raw `Propensity` with
today's bounds, and D4's column compares the plug-in at the R1s propensity with the one at raw ĝ.
D9's pair calibration and the ATT/ATC weights take the same level rescaling on the arm that
carries the weight.

### 4.2 Bounds (D7)

**What changes.** Under R1s the estimator keeps today's bounds on raw ĝ, so its weight ceiling
is unchanged; the rule below governs only the weights inside the IC. Isotonic calibration
depends only on the ranks of ĝ, so clipping raw ĝ before
calibration bounds no weight: it only forces the rows below the bound into one tie, and that tie
can itself create the straddling case (ii) on a law whose true g is below the bound. Any rule
that leaves the calibrated weights untruncated therefore **removes the library's default
positivity guard from the variance's weights** (not from the estimator's): the ATE family's 5/(√n ln n) and the ATT/ATC's fixed 0.025,
which `bounds.py` justifies by the ATT IC's sensitivity to small 1 − g. No a priori ceiling then
remains below N_L/k_min, and at k_min = 1 that ceiling can approach n.

**Recommended rule (D7 option 1).**
- `g_bounds="auto"` applies **no** clip, before or after calibration. The weight is the inverse
  of an observed level-set frequency, N_L/t_L, backed by at least k_min treated rows, rather than
  an extrapolated 1/ĝ; its relative error is about 1/√t_L. The positivity guard becomes k_min,
  chosen in D-F18-2, plus the support label's counts.
- A numeric `g_bounds` truncates the **calibrated** propensity, with no forced tie before
  calibration, so a user's bound still bounds the weights. The docs say that such a bound can
  cut the sparse weights and re-create F18.
- **Diagnostics.** Every fit records max α* × (auto bound) per arm, the ratio of the largest
  weight to the ceiling the old guard allowed, as a reported column; P04 and the study report
  its quantiles per cell.
- **Witnesses that removing the guard costs nothing, read in development.** The `smooth` cells
  (`SATT0.02_3`, `SATT0.03_3`, `SATT0.015_3`, `SATT0.02_4`, `SATT0.01_3`, `S0.01_4`,
  `IS_S0.03_3`), the low-`lo` cells (`L0.01_noid`, `L0.01_id`) and every cell carrying the ATT,
  gated or reported (including `mix6_noid`, `ATT6_0.9_noid`, `ct_equal100`, `iid_equal100_noid`
  and `IS_L0.02_noid`), join D-F18-2's development pool and its held-out block (step 4), where
  the guard binds hardest. Each is compared **paired, on the same draws**, against the raw-ĝ
  auto-truncated replay (today's estimator), at the chosen k_min, over the 1,200 draws of the two
  blocks. The rule fires, and D7 is re-asked before step 6, if on any witness and estimand:
  the calibrated interval's coverage is below the gate's 0.935 and below the replay's by more
  than two paired SEs (from the per-draw discordant covers). Under R1s the estimate is the
  replay's, so no MSE comparison remains; under D1's option 2 (R1) the MSE trigger of rev 4
  returns (the ratio R1/replay above 1.05 and above 1 by two paired SEs). Each statistic is
  reported with its paired SE. The registered run reports the same comparison as confirmation
  only; it is not a re-ask trigger.

**Why not calibrate then auto-bound (option 2).** At n = 8,000 the auto bound is 0.00622. The
region's calibrated value t_R/N_R falls below it whenever t_R ≤ 34, P = 0.386 under
Binomial(5600, 0.0065), and some level set in R falls below it more often still when R splits into
several level sets, so 39% is a floor. Review 1 read plug-in ratios of 0.54-0.84 on those draws.
Rev 4 thought this invisible today because D2's raw ĝ (about 0.008) sits above the bound; P04
found the clip binding in 98% of a1's draws (step 1, Outcome).

### 4.3 Scope and wiring

- **Point-treatment `TMLE`**, where the influence curve is built: EY_a, the ATE, RR and OR,
  binary ATT and ATC, multi-arm EY_a and contrasts, weighted, clustered and missing-outcome fits.
- **Binary ATT/ATC.** The weight (1 − g_r)/g_r = α*_r − 1 on reference rows, from arm r's own
  calibration; Σ over r rows in L of (α*_r − 1) = t_L(a), the ATT balance. This is my
  derivation, gated by the ATT cells.
- **Multi-arm ATT/ATC (D9).** General rule: calibrate on the pair's rows, and count the arm
  whose rows carry the weight. For the ATT the weight is g_a/g_r, and α*_r − 1 is the odds against
  r, not against a, so the binary identity fails. Recommended: on the rows with A ∈ {a, r}, rank by
  ĝ_r/(ĝ_a + ĝ_r) and calibrate ρ = 1(A = r) by the routine of 4.1, with k_min counted on **r
  rows**, because the ATT weight falls on reference rows. The weight is 1/ρ* − 1 = π*/(1 − π*),
  and Σ_{r rows in L}(1/ρ* − 1) = t_L(a) on every level set. Counting a rows instead would leave
  level sets with a rows and no r rows, which cannot balance: the ATT's own F18, where reference
  rows are sparse because arm a is common. For the ATC the weight g_r/g_a falls on arm-a rows:
  rank by ĝ_a/(ĝ_a + ĝ_r), calibrate π = 1(A = a) with k_min on a rows, and use 1/π* − 1. A
  numeric `g_bounds` truncates the calibrated ρ* (ATT) or π* (ATC) at its lower bound, as it
  truncates g*_r in the binary case, so a user's bound means the same thing for both. Gated by a
  new three-arm ATT cell, which reads the ATC too.
- **Known propensities pass through.** `treatment_probabilities=` is used unchanged.
- **Bootstrap.** `bootstrap=` intervals read the spread of the unchanged estimator, so
  calibration does not enter them; only the IC-based interval and the counts use α*.
- **Observation probability (D3).** The missing-outcome Δ weight is not calibrated; a follow-up
  finding covers it.
- **Other estimators (D5).** `DRTMLE`'s IC reads the same initial ĝ and gets the calibrated
  variance. `AdaptiveIPTW` targets its own propensity and falls under the 2026-11-14 rule on
  non-TMLE methods; `CTMLE`'s collaborative g and `RieszTMLE`'s representer have no theory for
  post-calibration. Those three keep their g, and the docs state the F18 limit for them.
  `DRTMLE`'s own validation-grid rows regenerate under the calibrated SE and gate it; its scale cell is
  reported.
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

Variants (no refit): raw (shipped); R1 with k_min = 1 under each bound setting of D7 (option 1,
no clip under auto; option 2, calibrate then auto-bound; option 3, clip raw ĝ at the auto bound
then calibrate), on a1 and a4; R1 unconstrained (no D8), on a1 and a5; R1 at k_min = 5, on a1 and
a5, for the weight ceiling; R1 (recommended setting) and the R1v replay on a3, a5, a6, a7 and a10;
mutations M2 (shuffled ĝ ranks), M3 (calibration against 1(A ≠ a)) and strict pooling (section
4.1) on a1. The prototype pools equal values, as section 4.1 defines level sets.

Read on every fit: the estimate; the **raw IC SE, the factor 1 + 2/c with its c, and the t
quantile, separately**, and the shipped half-width; B = Σ_T 1/ĝ / N_R and B_g = Σ_T 1/ĝ /
Σ_T 1/g over R's treated rows; t_R; whether the region-wide t_R/N_R, and whether any level set's
t_L/N_L in R, falls below the auto bound; the level sets in R, their treated counts, and the rows
in control-only blocks; max α* × (auto bound) per arm; the replayed plug-in SE at raw ĝ, at α*
and at the true g.

**How contrasts are read.** On common draws, an arm contrast is the ratio of mean SE, x over a8
(or a10 over a10k). Where the estimator does not move, the SD cancels. Per-replicate SE has a CV
of about 0.09 at n = 8,000 (p01), so the SD of a ratio of means is at most 0.09·√2/√R: **0.0052
at R = 600 and 0.009 at R = 200** (at zero correlation; positive correlation shrinks it). A
tolerance of ± 0.016 is three paired SDs at R = 600. That assumes the p01 CV in every arm; R1
at k_min = 1 and a10 may have heavier tails. So each contrast is reported with its **measured**
paired SD next to the filed tolerance, and a prediction counts as failed only when it fails
against both. Absolute SE/SD carries the SD estimate's relative error 1/√(2R) = 0.029, common to
every arm on one Q, so absolute bands are wider.

Predictions, filed before the run (shipped basis unless named):

- **P0, absorbing Q.** The paired ratio SD(x)/SD(a8) lies in [0.98, 1.02] for x in a1-a5 and
  a7 (p03's arm SDs: 0.0519-0.0528).
- **P1, raw shortfall per arm** (mean SE over a8): a1 0.90 ± 0.03; a3 0.91 ± 0.04 (the penalty
  alone); a5 0.85 ± 0.03; a2 1.01 ± 0.04; a4 1.01 ± 0.03; a7 ≤ 0.90. The tolerances are three
  paired SDs plus an allowance for p03's different draws. Mechanistic form, on one
  normalization: per arm, the mean replay ratio (plug-in SE at raw ĝ over that at the true g) is
  at least mean √(1 − s + sB_g²) − 0.01, with s the region's share of the true-g plug-in
  variance, and exceeds it by at most 0.06. The lower bound is Jensen's, Σ_T 1/ĝ² ≥
  (Σ_T 1/ĝ)²/t_R, up to the residual weighting; the slack is the dispersion of 1/ĝ within R.
- **P2, R1 fixes it.** Under D7's recommended setting and k_min = 1, mean SE over a8 lies in
  [0.97, 1.10] on a1, a3, a5 and a7, on both the shipped and the raw IC basis.
- **P3, rigid Q (M1, review should-fix 9).** On a6: (i) raw shipped SE/SD lies in
  [0.94, 1.10], with no F18 shortfall, because estimator and plug-in both read ĝ; (ii) SD(a6
  raw)/SD(a1) lies in [0.82, 0.97]; (iii) SD(a6 R1)/SD(a1) lies in [0.95, 1.05]; (iv) R1v's mean
  SE over raw a6's is ≥ 1.05, so R1v is conservative here (sign: positive).
- **P4, bound order (B1).** On a1 and a4, split draws by the event "some level set in R has
  t_L/N_L below the auto bound", and report that event's share on each arm (at least 39%, and
  more on a1, where R splits into 2-7 level sets). In draws with the event, option 2 reads mean SE
  over a8 at least 0.06 below option 1 (a single-level-set calculation gives 0.89-0.92 for
  s = 0.7-0.9); in draws without it they agree within 0.02. On a4, where ĝ is nearly constant in
  R, the region-wide split (t_R ≤ 34) is reported as well. Option 3 agrees with option 1 within
  0.02 on all draws. On a1 the clip never binds, because D2's raw ĝ (about 0.008) sits above the
  bound. On a4 it does bind: the out-of-fold ĝ in R is t_train/N_train, centred at 0.0065 with
  SD about 0.0012 (about 29 treated rows in 4,480), so some fold falls below 0.00622 in a large
  share of draws and the clip ties it. The tie stays inside R, so the plug-in stays exact or
  conservative and the 0.02 agreement is still predicted; the share of a4 draws where the clip
  binds is reported.
- **P5, cross-fit vs in sample.** B on a1 and a5 agrees within 0.03 (paired), and the dispersion
  t_R·Σ(1/ĝ²)/(Σ1/ĝ)² over R's treated rows is larger on a1 by at least 0.05.
- **P6, the invariant (B2).** The unconstrained fit leaves control-only rows in R in more than
  half the draws on a1 and a5; the constrained fit leaves none, and its mean raw IC SE on a5
  exceeds the unconstrained one by at least 2%.
- **P7, default library (no prediction of sign).** Reported: a10's mean SE over a10k's, with its
  paired SD. The shortfall counts as **shown** if the ratio plus three paired SDs is below 0.98.
  If it is shown, R1 on a10 reads in [0.97, 1.10].
- **P8, the estimator under R1 (for D2).** On a1, a5, a7 and a10, paired: SD(R1)/SD(raw) ≤ 1.05
  and MSE(R1)/MSE(raw) ≤ 1.05, with the 50th, 90th and 99th percentiles of max α* × (auto bound)
  at k_min = 1 and 5. vdL Theorem 2 does not cover this regime (C2 fails), so this is read, not
  assumed. Filed next to P7 on the D2 card.
- **Mutations.** M2 reads mean SE over a8 ≤ 0.90; M3 fails grossly. These feed the forecasts of
  the controls in step 7.

Stop rules: P2 fails, stop and re-plan. P3(i) fails (a rigid Q also falls short), the mechanism
is wrong; re-plan. P4 fails, re-ask D7 with the numbers. P3(iv) has the wrong sign, re-ask D1.
P8 fails at k_min = 1, D-F18-2 drops 1 from its candidates. P7 and P8 decide how D2 is
re-asked. Output: `fixes/F18/probes/p04_mechanism.{py,txt}`, a compact
per-replicate `.json` under 5 MB, and a note in the diagnosis.

**Outcome (P04, 2026-12-19; RUN 5126151d, PROBES_REV 220ffca8; `probes/p04_out/`,
`probes/p04_extra.{py}` and `p04_out/p04_extra.txt`).** Draws: 600 per arm, 120 on a10 (its
known-g baseline is a10's own `known` variant).

- **P0, P2, P4, P6 and M2 pass.** R1 at k_min = 1 under D7's option 1 reads mean SE over a8 of
  1.047 (a1), 1.014 (a3), 1.072 (a5) and 1.058 (a7), shipped basis, with coverage 0.955-0.968.
  P4: the event share is 0.74 on a1 and 0.39 on a4; option 2 reads 0.153-0.159 below option 1
  in event draws and agrees otherwise; option 3 agrees with option 1 within 0.007. D7 stands.
  Contrary to the filed text, the auto clip binds on a1's raw ĝ in R in 98% of draws (about 5
  treated rows); option 3's agreement holds anyway. The clip matters for the cause (next item).
- **P1 fails on its filed centres, not on its mechanism.** Mean shipped SE over a8: a1 0.854,
  a3 0.837, a5 0.794, a2 0.962, a4 0.961, a7 0.871: 0.05-0.07 below the filed centres (taken
  from p03's draws). **The shortfall has two sources, not one.** The penalty biases ĝ up in R
  (B_g before the clip: a1 0.879, a3 0.849, a5 0.851). The auto bound then clips the out-of-fold
  ĝ that falls below 0.00622 (binding in 98-100% of draws on a1, a2, a5 and a7, 57% on a4), which
  also biases it up: B_g falls from 1.090 to 0.963 on a2, 1.038 to 0.967 on a4 and 0.996 to
  0.853 on a7. Unclipped, the unpenalized and noise arms' plug-in reads at or above the SD (a2
  1.056, a4 1.002, a7 1.003); clipped, 0.93-0.94 and 0.83. So nearly all of a7's shortfall is
  the clip. A correctly specified, unpenalized g still reads short under the shipped auto bound,
  which is why D7's option 1 (no clip under auto) matters for any remedy, R1 or R1v. P1-mech:
  the replay ratio sits on the bound to within 0.01 on a1, a3, a4 and a5 bounded; a2 unbounded
  exceeds it by 0.014, a7 bounded by 0.021-0.027 and a7 unbounded by 0.071-0.074 (allowed
  0.06), the extra dispersion of 30 noise covariates.
- **P3(i) fails, and the stop rule fired.** Raw a6 reads shipped SE/SD 0.866, not
  [0.94, 1.10]. Its premise, that a rigid Q makes the estimator read ĝ, was wrong: a correct Q
  self-normalizes the targeting step in R, so the estimator does not read ĝ's level there (section
  3, "Why R1s"). The working mechanism (the plug-in reads ĝ's level) is confirmed, but the
  premise behind rev 4's choice of R1 is not, so the re-plan moves to R1s: on a6, R1s reads
  SE/SD 1.051 and coverage 0.967 at k_min = 5 at the raw estimator's SD, while R1 reaches 0.997
  only by raising the SD 6.5%. P3(ii)-(iv) pass. `scale_rigidQ` stays a gated cell: it witnesses a
  correct Q that is not absorbing.
- **P04b, a misspecified Q (added after the rev 5 review; `probes/p04b_misspecified_q.py`,
  `p04_out/a9.jsonl.gz`, `p04b_summary.txt`, `p04b_r1v.txt`).** a9 is a6's rigid Q without W0
  (the truth has 0.8·W0), 600 draws on P04's seeds. Raw: bias +0.0005, SD 0.0548, SE/SD 0.877,
  coverage 0.925 (EY1). Known g: SD 0.0561, MSE 1.05 of raw. R1 at k_min = 5: SE/SD 1.018,
  coverage 0.963, MSE 1.080 of raw. R1v at k_min = 5: SE/SD 1.057, coverage 0.968; R1s 1.064,
  0.970; MSE unchanged. The ATE reads alike. Even with a wrong Q the estimate's slope on a8's is
  0.94 and does not follow ĝ, so no arm shows R1 improving the estimator.
- **P04c, R1s against R1v (replay only; `probes/p04c_shape.py`, `p04_out/p04c_*.jsonl`,
  `p04c_summary.txt`).** On a1, a3, a5, a6, a7 and a9 (600 draws) and a10 (40), one fit per
  draw on P04's seeds. R1s (shape from the bounded ĝ) and R1v agree within 0.005 except on a7
  (1.022 against 1.010), where R1v drops the dispersion term (section 3). The unbounded-shape
  variant, read too, is rejected there. P04's
  stop rule "P8 fails at k_min = 1, drop 1" was written for R1; step 4 reads it under R1s.
- **P5 dispersion fails** (a1 minus a5: 0.005, not ≥ 0.05); section 1 is corrected.
- **P7: the default library shows the shortfall.** a10 reads 0.918 (EY1) and 0.921 (ATE) of its
  known-g fit, paired SD 0.010; R1 reads 1.043 and 1.042. That is relative to known g: the
  known-g default fit is itself short here (shipped SE/SD 0.931, coverage 0.908), and R1 reads
  SE/SD 0.942. a10 ran 120 draws, not 200, under D6's 10 core-hour cap.
- **P8 fails at k_min = 1,** so 1 leaves D-F18-2's candidates. SD(R1)/SD(raw) and MSE ratio:
  a1 1.035 / 1.071, a5 (in sample) 1.097 / 1.202, a7 1.041 / 1.085, a10 1.037 / 1.074. At
  k_min = 5 (`p04_extra`): a1 1.015 / 1.030, a7 1.012 / 1.023, a10 1.025 / 1.051 (R = 120,
  MSE paired SD about 0.03), a5 1.045 / 1.091. On a6, R1 at k_min = 1 raises the SD by 6.5%, to
  a8's level: calibration gives up the extra efficiency of a correct parametric Q. The cost is
  the weight on few treated rows: max α* × (auto bound) has its 99th percentile at 4.9 (a1) and
  7.9 (a5) at k_min = 1, and 2.2 and 2.6 at k_min = 5.
- **Mutations.** M2 reads 0.18-0.21 of a8 (coverage 0.30); M3 0.08-0.29. Both fire grossly. The
  strict-pooling mutation equals R1 on this law (no level set straddles R and the high region in
  93.5% of draws), so it is not a witness here; U6(a)'s synthetic witness carries it.

**Step 2: owner card.** D1, D2 (re-asked with P7, P8 and the regeneration list from the study
registry), D5, D7, D8, D9 and D10, with P04's numbers. D11 can go first, before P04 (section 7).

**Step 3: library implementation (branch `claude/x151-f18-calibrated-g`).**

- New module `src/cleverly/estimators/_propensity_calibration.py`: the constrained PAVA of
  section 4.1, the bound rule of 4.2, and D9's pair calibration. Wire it as section 4.3 lists
  (the IC and the counts read α*; targeting reads raw ĝ), including the
  `treatment_probabilities=` pass-through. Add D4's column.
- Join `tests/docs_map.py` and a tier list in `tests/tiers.py` for the new unit module. Record in
  `docs/architecture-invariants.md` that one calibrated α* feeds the IC and the counts while
  targeting keeps the raw, bounded ĝ, that the auto setting truncates α* neither before nor after
  calibration, and that a numeric bound truncates both ĝ (as today) and α* (D7).
- `PROPENSITY_CALIBRATION_MIN_TREATED` in `_inference_status.py` carries the provenance comment
  the other constants carry (filled at step 4).

Unit tests (`tests/unit/test_propensity_calibration.py`):

- **U1, balance.** Σ_{i∈L}(1(A=a)α* − 1) = 0 on every level set (all hold a treated row under
  D8), with a nonzero witness: ĝ × 1.3 on a block fails before calibration, passes after.
- **U2, fixed point.** An already balanced ĝ (the `v`-only MLE on a two-level law) is unchanged
  within 1e-12.
- **U3, ATT and ATC.** The binary weight is α*_r − 1 on reference rows, plus the arm-flip identity of the
  existing ATC test. A three-arm case where α*_r − 1 ≠ g_a/g_r fails under the binary identity
  and passes pairwise balance Σ_{r rows in L} w = t_L(a) under D9's pair calibration. A second
  three-arm case has a level set of π̂ holding a rows only: the routine with k_min counted on a
  rows must fail the balance there, and the one counted on r rows must pass. The ATC mirror: a
  level set holding r rows only, where counting r rows must fail the ATC balance
  Σ_{a rows in L}(1/π* − 1) = t_L(r) and counting a rows must pass. A numeric bound truncates ρ*
  and π* at its lower bound.
- **U4, mutations that must fail.** M1 identity calibration; M2 shuffled ĝ ranks (the low-block
  weight moves by more than 20% on the two-block law); M3 calibration against 1(A ≠ a).
- **U5, weights.** Weighted balance on a weighted law. A lone treated row of weight 0.3 at
  k_min = 1 does not trigger a merge; a lone treated row of weight 0 does.
- **U6, the invariant (B2).** (a) Witness: one region of 2,000 rows with 20 treated, and a ĝ
  that ranks every treated row above every control. Unconstrained, α* = 1 on every treated row;
  constrained, α* = 100 = N_R/t_R on every treated row. The strict-pooling output (one row at
  1,981) is a mutation that must fail. (b) Randomized inputs with ties and weights: the output is
  monotone, each block's count (rows with A = a and w > 0) is at least k_min, the fitted values
  are weighted block means, no two adjacent blocks have equal values under section 4.1's
  tolerance, and the output equals
  `IsotonicRegression` at k_min = 0. (c) The output is the same under reversed input order and
  under ties (section 4.1's convention). (d) An arm below k_min gives one block.
- **U7, bound order (B1).** At n = 8,000, a level set of N_L = 4,000 with t_L = 10 calibrates to
  0.0025, below the auto bound 0.00622. Under `"auto"` its treated weight is exactly 400; under
  `g_bounds=0.01` it is exactly 100. Applying the auto bound after calibration (weight 160.8) must
  fail the test. Neither `"auto"` nor a numeric bound clips or ties the raw ĝ before
  calibration: a strictly monotone transform of the raw values below the bound leaves α*
  unchanged, and
  clipping them first (D7 option 3) must fail. The fit records max α* × (auto bound).
- **U8, known g.** A supplied `treatment_probabilities=` is used unchanged.
- **U9, the estimate does not move.** On a fixture with a penalized ĝ, the point estimate with
  calibration on equals the one with it off to 1e-12, while the IC variance differs; a mutation
  that feeds α* to targeting must fail. A `bootstrap=` fit's interval is unchanged by the switch.
- **U10, storage.** The calibrated binary propensity has `simplex=False` and `bounded` clips per
  column; the ATE reads each arm's own calibration.
- **U11, shape kept.** Inside each level set the ratio of two arm-a rows' variance weights equals
  the ratio of their 1/ĝ to 1e-12, and the weights sum to N_L (U1's balance). A mutation that
  uses α* (flat inside the level set) must fail the ratio test on a fixture with unequal ĝ in one
  level set; a mutation that keeps 1/ĝ unscaled must fail the balance.

Run the new module's tests and the touched modules' tests locally; CI runs the fast suite. Run
`nox -s docs`.

**Step 4: development selection D-F18-2 (k_min).**

- Candidates: k_min ∈ {1, 5, 10, 20}, treated rows (treated clusters on clustered fits). P8's
  stop rule dropped 1 for R1, whose estimator it degrades; under R1s the estimator does not move,
  so 1 returns, and over-width decides instead. No candidate reaches a cell's typical t_R (27 / 36 / 47 at the 5th /
  50th / 95th percentile on the scale law), where a level set would have to straddle R and the
  high region (section 4.1's failure mode (ii)); a candidate above a cell's 5th-percentile t_R is
  read on that cell as a straddle witness only. Each candidate reports its straddle share per
  cell. Under D1's option 2 (R1), P8's MSE bound joins the rule, and a cell where no candidate
  meets it (P04: a5 in sample at 1.09 and a10 at 1.051 at k_min = 5) goes to the owner as a card.
  The bound rule is fixed by D7, not tuned.
- Pool: the sparse-arm-support gated cells, the two scale cells, `scale_IS`, `scale_rigidQ`,
  `scale_noise30`, and D7's reported witness cells (section 4.2), on development seeds
  `[18, 5, ...]`, R = 600 per cell. One fit per draw; the candidates, and the raw-ĝ
  auto-truncated replay that D7's rule reads against, are IC replays (the estimate does not
  move, so nothing is re-targeted).
  The reported witnesses enter D7's rule, not the k_min rule's bars.
- Rule: among candidates where every cell's coverage is at least 0.940 (a margin of 0.005 over
  the gate's 0.935, about half a coverage SE at R = 600), every cell's shipped SE/SD is at least
  0.97 (read with its SE; coverage at R = 600 cannot see a 1-2% SE shortfall), the pooled bar of
  0.945 holds, and on cells F18 does not affect (raw SE/SD within 0.03 of the known-g replay) the
  median shipped SE/SD rises by no more than 0.03 over main, take the one with the smallest
  pooled mean shipped SE/SD (the narrowest valid interval; P04c reads k_min = 5 0-5% narrower
  than 1); ties go to the smaller k_min. Report per cell the share of fits whose SE exceeds the cell's SD by more than
  15%, and the quantiles of max α* × (auto bound), so F5 gets distributions, not medians.
- If F5's 0.2.12 selection (step 5) is ready to run, select k_min jointly with its multiplier as
  one more factor. Otherwise select k_min first on today's multiplier, and **after F5's selection
  re-read the k_min rule under the final multiplier** on the same development draws (a
  post-processing, so cheap); if the chosen k_min no longer passes, take the smallest that does.
- **Held-out forecast.** A separate block of development seeds `[18, 6, ...]`, R = 600 per cell,
  including D7's witness cells, is fitted once at the chosen k_min and the final multiplier. The
  registered forecast (step 6) is filed from it, not from the draws that selected k_min, and
  D7's rule (section 4.2) is applied over both blocks before step 6.
- Output: `fixes/F18/d1/`, a select output, and the constant with its provenance.

**Step 5: F5's 0.2.12 multiplier selection on the calibrated SE** (owned by X151-F5; section 6).

**Step 6: declaration and forecast.** Draft the amended sparse-arm-support declaration (revision
F18, carrying F5's replacement). File the forecast from D-F18-2's held-out block, not from
nominal or from the selecting draws (section 5, pass probability), and get an Opus design
review.

**Step 7: one registered run (amend `sparse-arm-support` as revision F18).** R1s and F5's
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
bound so main and R1s read the same law.

Gates per new gated cell, on supported fits of EY1 and the ATE (the ATT on `A3_ATT`): coverage
≥ 0.935 and shipped SE/SD ≥ 0.93. The existing gates are unchanged. Clustered cells, including
the `ct` cells kept from the registered study, report the level-set count per fit in rows and in
clusters, and they are the witness for cluster-assigned treatment.

**Pass probability.** At a true coverage of 0.95 and R = 2,000, the coverage SE is 0.0049 and
P(cov ≥ 0.935) = 0.999 per test. A perfect fix is not assumed: if R1s reaches SE/SD 0.97
(coverage 0.9427, SE 0.0052), P is 0.931 per coverage test, and 0.931¹⁴ = 0.37 over the 14
coverage tests (independent). The 14 SE/SD ≥ 0.93 tests double the count; each passes with
P ≈ 0.995 at 0.97 (relative SE 0.016), so the joint figure is about 0.34, somewhat better under
correlation. The declaration therefore files each test's probability from D-F18-2's held-out
coverage and SE/SD, and states the joint figure **together with the
existing gates' forecasts, recomputed under R1s and F5**, since every cell moves. If the joint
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
SE/SD > 1.20, both to the X151-F5 ledger; the quantiles of max α* × (auto bound) per cell; the
reported cells above. D7's witness comparison (section 4.2) is reported again on the
registered draws as confirmation; it does not re-ask D7.

**Step 8: regeneration and docs.**

- `python -m tests.docs_impact --worktree` lists the pages. In
  `docs/technical-reference/inference.md`, replace D11's interim limit with the calibrated-weight
  rule, the bound semantics of D7, and the scopes left out (D3, D5, D9). Cite vdL et al. in
  `docs/references.md` for balance only (section 2). Close the finding and
  update the roadmap.
- The library-wide regeneration runs **once**, for R1s and F5's replacement together, after the
  post-release reruns Q1 to Q5 (RUN pinned at 08a5e5ac), which validate 0.2.11 and stay valid for
  it. The PR body lists the regenerated studies from the study registry.

## 6. Interaction with the 0.2.12 F5 multiplier replacement

The F5 factor m = 1 + (2 + b)/c and its allowance b were selected against today's plug-in SE,
and the docs say b covers "learner shrinkage of the propensity in the sparse stratum", which R1s
removes from the variance. R1s changes both inputs of the factor: the base SE rises where ĝ is
unbalanced, and c reads α*'s flatter weights, moving toward the treated count. The over-width reds
(SE/SD 1.09-1.3 at few clusters, up to 1.2 on case-control) are owned by X151-F5. R1s can raise
them through fragmentation (review 1 read calibrated plug-ins up to 1.17 of balanced, about 1.08
in SE, before the factor; vdL's ACIC setting 18 IC-TMLE covers 1.00, an R1 reading that does
not transfer to R1s), and lower them where
cross-fit noise in ĝ inflated the weights.

- **Rule:** F5's 0.2.12 selection runs on the calibrated SE, after D-F18-2 or jointly with k_min.
  It must not tune against the uncalibrated SE.
- `ARM_SUPPORT_FLOOR_IN_SAMPLE` = 160 exists because in-sample g overfits a sparse arm. R1s
  addresses that cause, so F5's selection re-reads the in-sample rungs.
- F18 therefore ships when F5's 0.2.12 work ships (D10), and D11's interim text covers 0.2.11
  users until then.

## 7. Recommended route

Take **R1s, the level-calibrated variance**: level sets from isotonic calibration under the
treated-row invariant (D8), each rescaled to balance while keeping the bounded ĝ's shape inside it, with no
truncation under the auto setting and a user bound applied after calibration (D7), used by the
IC and the counts, while targeting keeps the raw, bounded ĝ. Choose k_min by D-F18-2 and F5's multiplier on the calibrated SE, then run the amended
sparse-arm-support study once with both. D11's interim doc text has shipped (#1225).

R1s is learner-agnostic (a 1-D post-processing of ĝ, whatever the learner) and has a first-hand
source for its balance. It matches the variance the estimator actually has: the estimator
self-normalizes in the sparse region, ignoring ĝ's level and reading its shape (P04, P04b,
P04c), and R1s fixes the level and keeps the shape. It leaves the estimate alone, so it costs
no precision. Its interval claim
rests on this plan's derivation and the registered study, not on the source. Its cost is
regeneration, not computation.

**D11 interim text** (merged in cleverly-tmle #1225) for `inference.md`, replacing "(X151-F18, under diagnosis)": "At n = 8,000 on
a law with 120 sparse covariate strata, supported ATE and treated-mean intervals with counts well
above 20 covered 0.913 to 0.919, with an SE ratio near 0.87 (X151-F18). The shortfall comes from
the propensity fit where a small, fixed number of treated rows (about 36 here) sits in a large
low-propensity region. A penalized propensity model (here scikit-learn's default L2 penalty)
overstates the propensity there, and out-of-fold noise in the fitted propensity can add to the
shortfall; the influence-curve variance inherits both errors. With the true propensity the same fits covered 0.940 to 0.948. The count behind the
support label is computed from the same fitted propensity and cannot detect this, so a supported
interval can be short when few treated rows inform a large low-propensity region."

## 8. Decisions for Eric

Each decision is written for a card: the question, options with a label and a one-sentence
consequence, the recommended option, and a one-sentence reason.

**D1 (re-asked 2026-12-19 after P04, P04b and P04c). Which F18 fix: fix the SE's level only (R1s), flatten it (R1v), or recalibrate the estimate too (R1)?**
1. *R1s: fix the SE's level, keep its shape.* Estimates unchanged; coverage 0.952-0.970 and
   SE/SD 1.02-1.07 on six arms; up to 1.2% wider than R1v where the fitted propensity is noisy.
2. *R1v: flat calibrated SE.* Estimates unchanged; within 0.5% of R1s on five arms; SE/SD 1.010
   on the noisy arm (coverage 0.950-0.953), the least margin of the three.
3. *R1: recalibrate estimate and SE.* Same coverage, but estimates lose precision: MSE 2-9%
   higher at k_min 5, up to 20% at 1; no arm showed a gain.

Recommend 1: the estimator ignores the fitted propensity's level in the sparse region but reads
its shape, and R1s is the SE that matches that. (The first answer, 2026-12-19 06:40Z, chose R1
on rev 4's premise, which P04 refuted; a second card for R1v was withdrawn after review.)

*Answered 2026-12-19 19:19Z: R1s.*

**D2 (asked 2026-12-19 with P04's numbers). Turn the calibrated SE on by default for TMLE and DRTMLE?**
1. *On by default.* Every estimated-propensity TMLE/DRTMLE interval changes, about 61 studies
   (F5's `probes/r51_regen.py` list less AdaptiveIPTW, C-TMLE and known-mechanism studies, about
   2,180 of its 2,400 core-hours), all inside F5's joint rerun, so no extra compute.
2. *Opt-in keyword.* Defaults are unchanged, but supported default fits stay short (the default
   library reads 0.92 of its known-propensity SE, P7) and need an R5 label rule. A correctly
   specified, unpenalized g still reads short under the auto bound's clip (step 1, Outcome).

Recommend 1: the default learner library also falls short, and the library cannot tell which
user learners are affected.

*Answered 2026-12-19 19:19Z: on by default.*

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

Recommend 1: it shows a user when their learner's propensity was off where it mattered.

**D5. Which estimators that fit their own g get calibration?**
1. *TMLE and DRTMLE; limit for others.* DRTMLE's SE is calibrated and its grid rows regenerate and gate
   it; AdaptiveIPTW, CTMLE and RieszTMLE keep their g with a stated F18 limit.
2. *TMLE only; limit for the rest.* DRTMLE keeps its raw g with a stated limit; less to validate.
3. *All four.* Also post-calibrates CTMLE's collaborative g, AdaptiveIPTW's targeted g and a Riesz
   representer, none of which has theory for it.

Recommend 1: DRTMLE's initial g enters the same clever covariate; the other three target or
select their own g, and AdaptiveIPTW falls under the 2026-11-14 rule.

**D6. Approve the development compute before the registered run?**
1. *P04 with the default arm, D-F18-2.* About 6 core-hours for P04's D2 arms, up to 10 for the
   default arms (timed first, capped), about 4 for D-F18-2 and 4 for its held-out block.
2. *P04 without the default arm.* Saves up to 10 core-hours, but D2 is then decided without
   knowing whether default fits show the shortfall.

Recommend 1: D2 moves every estimated-g result in the library and should rest on that number.

**D7. What does `g_bounds` mean once the propensity is calibrated?**
1. *Auto: no clip; user bound after.* The variance's sparse weights stay N_L/t_L, and the auto
   bound no longer bounds them (the estimator keeps it); k_min is the guard; a numeric bound truncates.
2. *Any bound after calibration.* Keeps the default weight ceiling, but the auto bound re-truncates
   the sparse region in at least 39% of scale-law draws, and F18 returns there.
3. *Clip raw g, then calibrate.* Clipping before a rank-only calibration bounds no weight and can
   pool the sparse region with its neighbours; a user's g_bounds stops bounding weights.

Recommend 1: the weight is an observed level-set frequency, not an extrapolated 1/g; D7 is
re-asked before the run if a witness cell loses coverage against today's interval. (Answered
2026-12-19, option 1. Under R1s it governs only the variance's weights. R1s's level is that
observed frequency and its shape is the bounded ĝ's, so its weights stay within the old guard's
ratios inside a level set; the reason stands.)

**D8. How are level sets with no treated row handled?**
1. *Every level set holds a treated row.* A constrained PAVA merges each deficient block into the
   neighbour with the smaller merge cost; balance holds on every level set.
2. *The paper's truncation only.* Control-only blocks get the largest finite weight; treated
   weights can sum to less than N_R and the SE collapses under a separating learner.
3. *A minimum of rows per segment.* The paper's xgboost option counts all rows, not treated ones,
   so a large control-only segment can still occur.

Recommend 1: only it keeps the plug-in at or above the balanced value, given no level set
straddles R and σ² is constant in R; k_min above 1 is tuned in D-F18-2.

**D9. How are multi-arm ATT/ATC weights calibrated?**
1. *Calibrate the pair, count weighted arm.* On the a and r rows, calibrate the arm whose rows
   carry the weight (r for ATT, a for ATC) and count it; balance holds pairwise. Gated by a new cell.
2. *Multiply per-arm calibrations.* Uses calibrated g_a times α*_r; no balance property and no
   source, and it needs the same three-arm ATT cell.
3. *Leave multi-arm ATT uncalibrated.* Multi-arm ATT/ATC keep raw g with a stated F18 limit;
   binary ATT and every other estimand are calibrated.

Recommend 1: it reduces to the binary case, where balance holds exactly, and counts the rows
that carry the weight: reference rows for the ATT, arm-a rows for the ATC.

**D10. Run the registered study once, with F5's replacement, or twice?**
1. *One joint run with F5's change.* One sparse-arm-support run (about 14 core-hours) and one
   library regeneration (about 2,400 core-hours, shared with F5); F18 waits for F5's selection.
2. *Two runs: F18 now, F5 later.* F18 ships sooner, but the study and every study R1s moves
   regenerate again once F5 re-selects its multiplier on the calibrated SE.

Recommend 1: F5 must re-select on the calibrated SE, so a separate F18 run would be invalidated.

**D11. What should `inference.md` say about F18 until the fix ships?**
1. *State the measured limit and cause.* Replace "under diagnosis" with section 7's text: the
   shortfall, its cause (a penalized propensity fit), and that the count label cannot see it.
2. *Limit plus a learner hint.* Option 1 plus a note that an unpenalized propensity model avoided
   it here; users might drop the penalty or confounders on that hint.
3. *Keep "under diagnosis".* No doc change until the fix; users get no description of when a
   supported interval can be short.

Recommend 1: the diagnosis is done and users need the limit now; a learner hint rests on one law
and could push users toward unstable or confounded propensity fits.
