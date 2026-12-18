# X151-F18 fix plan: the influence-curve SE is short in a fixed-count sparse region

Status: plan only (2026-12-18), for an Opus design review and then the owner (Eric). Library base:
cleverly-tmle main aafe5f1d. Inputs: `findings/X151-F18.md` (plans
`external-review/library-audit-2026-12-06/`), `fixes/F18/diagnosis.md`, and probes p01 to p03 here.

## 1. What the probes establish, and what they rule out

- **The estimator is right; its variance estimate is not.** In p03 the Monte Carlo SD of EY1 is
  0.0519 to 0.0528 in all four propensity arms, and |bias|/SD is under 0.05. Only the reported SE
  moves: SE/SD is 0.908 cross-fitted and 0.852 in sample with D2's propensity learner, and 1.021
  and 0.974 with an unpenalized logistic on `v` alone. With the true propensity (p02), SE/SD is
  1.006.
- **Fixed sparse count, growing n.** In p01 the median c_lab stays between 30 and 34, while SE/SD
  falls from 0.99 to 0.86 as n goes from 2,000 to 8,000. The count c_lab is computed from the
  same fitted g, so it cannot see the problem.
- **The outcome model in this law is correctly specified.** The truth is
  `expit(-0.4 + 0.7a + 0.8W0 - 0.5W1 + 0.4aW3)` (`cluster_mass_concentration_laws.q_bin`). D2's Q
  is a logistic regression on all pairwise products of (A, W0-W5, v), so it contains the truth.
  It also contains `A*v`. That term gives Q a free treated-arm intercept in the low region
  (`v = 0`), and only the roughly 36 treated rows there fit it. So the diagnosis's first reading,
  that the g-estimation error times a Q residual is not second order, does not apply here: under
  a correct Q, that DR-inference term is zero to first order. **A Benkeser et al. (2017)-type
  g-estimation IC term is therefore predicted not to fix F18**, and the plan does not choose it
  (section 3, R2).

**Working mechanism (my derivation; step 1 must confirm it).** Let R be the low region, with N_R
rows and t_R treated. Q's local intercept is fitted on those t_R residuals, so the region's
contribution to the estimator flows through Q̂, about (N_R/n)²σ²/t_R, whatever ĝ is. That is why
the SD does not depend on the g arm. The plug-in IC reads Σ_{treated in R} σ²/(nĝ_i)². It equals
the true contribution only when the weights balance in R (Σ_{treated in R} 1/ĝ_i = N_R) and are
equal; the unpenalized `v`-only MLE gives exactly ĝ = t_R/N_R. D2's learner breaks balance twice.
The L2 penalty (sklearn `C = 1`) shrinks the `v` coefficient (about 7.2 logits); with the
intercept unpenalized, the low-region logit rises by roughly β_v/I_v ≈ 0.2, which cuts the
squared weights by about 1/3. In sample, six covariates that do not affect treatment also let the
fit raise ĝ on the treated rows through their leverage: the gap between 0.85 and 0.90.

**The defect, stated generally.** The plug-in IC variance is consistent only when ĝ is accurate
where the IC weight concentrates. In a region with a fixed treated count, a penalized,
over-parameterized, or overfit ĝ is not accurate in relative terms, and nothing in the
count-based rule detects that. At 100k rows and 100+ covariates the local dimension is larger
still, so the same failure is more likely in real use than in this law.

## 2. Sources (read first-hand for this plan, 2026-12-18)

- **van der Laan, Lin, Carone and Luedtke**, *Stabilized inverse probability weighting via
  isotonic calibration*, arXiv:2411.06342v3 (read from the PDF text). §2.2 eq. (1) defines
  balance within level sets of ĝ. §2.3 eqs. (3)-(5): the antitonic weight fit is the inverse of an
  isotonic regression of 1(A = a) on ĝ. Eq. (4) gives exact empirical balance
  Σ_{i∈L}(1(A_i = a) α*_i − 1) = 0 on every level set L, so α* = N_L/t_L there. Algorithm 1: one
  isotonic fit, not cross-fitted, on the pooled out-of-fold ĝ, with adaptive truncation at the
  largest finite treated weight; the text also gives a minimum-count-per-level-set option.
  Theorems 1-2: calibration error O_p(n^{-2/3}), and MSE no worse than any monotone transform of
  ĝ, under conditions that include positivity C2. Theorem 3: the calibrated AIPW is efficient
  under D1-D2. §4: on ACIC-2017 with limited overlap, coverage improves; an IC-TMLE is reported.
- **Tran, Petersen, Schwab and van der Laan**, *Robust variance estimation and inference for causal
  effect estimation*, arXiv:1810.03030v1. §1 and §5.3: the empirical-IF variance is
  anti-conservative under practical positivity violations. §3: a plug-in TMLE of σ² integrated
  over all W. §4.2: a bootstrap of the targeting step only, with ĝ and Q̂ held fixed.
- **Reading requests (not read, not relied on):** Deshpande and Kuleshov (2023), which vdL et al.
  cite for "calibration reduces AIPW error"; Ballinari and Bearth (2024), on cross-fitted isotonic
  calibration; van der Laan, Luedtke and Carone (2024), on calibrated debiased ML; Benkeser et al.
  (2017), needed only if the owner wants R2 re-argued; Wu et al., arXiv:2511.17907 (downloaded,
  unread).

## 3. Candidate remedies

Costs were measured on this VM for n = 100,000 and p = 100: a logistic g fit takes 0.17 s,
`IsotonicRegression` on ĝ takes 0.04 s (49 levels), and the GLM hat diagonal takes 1.1 s.

| id | remedy | theory for this defect | fixes p03's arms? | cost at 100k × 100 | verdict |
| --- | --- | --- | --- | --- | --- |
| R1 | **Isotonic-calibrated propensity weights (IC-TMLE)**: calibrate ĝ once, after cross-fitting, and use α* for both targeting and the IC | balance on level sets (vdL et al. eq. 4) restores what the `v`-only MLE gives, and the estimator and its variance read the same weights (§4) | predicted yes: the penalty and in-sample shifts are monotone within R | +0.04 s per arm, independent of p and of the learner | **recommended** |
| R1v | the same calibration in the **variance only**, with the point estimate unchanged | right only when Q absorbs the region (§1). When Q is rigid, the estimator's variance reads the uncalibrated weights, and R1v can be anti-conservative | yes on this law, unknown on rigid Q | same | fallback (§5, D1) |
| R2 | DR-inference g-term (Benkeser 2017, van der Laan 2014; in `DRTMLE`) | zero to first order under a correct Q, which this law has | predicted no | 2 extra univariate fits per arm | rejected unless step 1 contradicts it |
| R3 | leverage or jackknife correction on the g fit (an HC3 on ĝ, leave-one-out ĝ_i) | addresses the in-sample overfit only; cross-fitting already gives out-of-fold ĝ and still reads 0.90 | partial (in-sample part only) | hat diagonal 1.1 s for a GLM; none for a stacked or ML learner | rejected: learner-specific and partial |
| R4 | bootstrap: full refit, or g-only refit | targets the estimator's spread directly. Tran §4.2 holds ĝ fixed, so their cheap version misses this. A full refit is valid only where the bootstrap is, which Tran §3.2 questions with data-adaptive nuisances | likely yes | B × (Q + g fit): about 200 × minutes with the default learner library at 100k | already offered (`bootstrap=`); not the default |
| R5 | label rule: a propensity-side count, or local g degrees of freedom against t_R | detects without fixing. The degrees of freedom of an ML learner are undefined, and a threshold would be an empirical tuning | n/a | cheap | secondary only (D4) |
| R6 | refuse, or label every supported fit at large n | honest, but removes a claim that the probes show is recoverable | n/a | 0 | rejected |
| R7 | Tran §3 plug-in TMLE of σ², integrated over all W | averages 1/ĝ over every row of R, which removes the in-sample treated-row overfit. It keeps the penalty shift, and its source (§5.3) reads it as conservative for TMLE | partial | one more learner fit (σ² on W) | rejected as primary |

**Why R1 and not R1v.** In R1, the estimator's sparse-region term and the plug-in read the same α*.

- **Rigid Q.** The plug-in is conditionally unbiased for the variance that the α* weights give
  the estimator.
- **Absorbing Q.** The region's true term is (N_R/n)²σ²/t_R. With R a union of level sets L,
  Σ_L N_L²/t_L ≥ (Σ_L N_L)²/Σ_L t_L by Cauchy-Schwarz, so the plug-in is exact or conservative,
  and exact when there is one level set. This holds under constant σ² in R; heterogeneous σ²
  makes it approximate. That is a theory gap the study must check, not a claim.
- **R1v.** R1v keeps ĝ in the estimator and α* in the variance, and so it is right only in the
  absorbing regime.

**What R1 costs.** R1 changes point estimates wherever g is estimated, so it is result-determining
across the library (section 6).

**Known risks of R1, each with its check.** Level sets that straddle regions shrink the sparse
weights (mutation M2). A region fragmented into level sets with few treated rows widens the
interval (k_min, chosen in D-F18-2; over-width reported to F5). The ATT and ATC are not in the
source: their weight (1 − g_r)/g_r = α*(r) − 1 is my derivation, gated by the ATT cells. The auto
`g_bounds` at n = 8,000 is 0.00622 against a true 0.0065, so truncation is a confound that step 1
separates.

## 4. Steps

**Step 1: mechanism probe P04 (development, not gated, about 5 core-hours, forecast from p03).**

- Scale law `_mix(120, 0.9, 0.0065, J=400, M=20)`, n = 8,000, unclustered, 600 replicates per
  arm.
- Seeds `[18, 4, arm, rep]`, disjoint from the registered seeds and p01 to p03.

Arms:

| arm | g learner | fit | Q | g_bounds |
| --- | --- | --- | --- | --- |
| a1 | D2's (penalized, W0-W5 + v) | cross-fitted | D2 (absorbing) | auto |
| a2 | unpenalized, W0-W5 + v | cross-fitted | D2 | auto |
| a3 | penalized, v only | cross-fitted | D2 | auto |
| a4 | unpenalized, v only | cross-fitted | D2 | auto |
| a5 | D2's | in sample | D2 | auto |
| a6 | D2's | cross-fitted | **rigid**: logistic on A, W0-W5, A·W3, no v (still correct) | auto |
| a7 | D2's | cross-fitted | D2 | 1e-4 |
| a8 | D2's with 30 extra N(0,1) noise covariates | cross-fitted | D2 | auto |
| a9 | known g | n/a | D2 | auto |

Read on every fit: coverage and SE/SD for EY1 and the ATE; the low-region balance ratio
B = Σ_{treated, v=0}(1/ĝ_i)/N_R; and the plug-in SE replayed (no refit) from the saved ĝ,
residuals and h at raw ĝ, at R1v's α* and at the true g. Arms a1, a3, a5 and a6 also refit under
an R1 prototype, a test-side probe hook that swaps ĝ for α* before targeting (no library change).

Predictions, filed before the run: (P1) SE/SD tracks B (B < 1 on a1, a3, a5; B ≈ 1 on a2, a4).
(P2) R1 brings a1, a3 and a5 to SE/SD in [0.95, 1.10]. (P3) On a6, R1v is off by more than R1.
(P4) a7 reads SE/SD within 0.03 of a1, so truncation is not the cause. If P2 fails, stop and
re-plan; if P4 fails, add a bound rule to the scope; if P3 fails, D1 may prefer R1v. Output:
`fixes/F18/probes/p04_mechanism.{py,txt}` and a note in the diagnosis.

**Step 2: library implementation (branch `claude/x151-f18-calibrated-g`).**

- Add a new module `src/cleverly/estimators/_propensity_calibration.py`. It holds a weighted
  isotonic fit of 1(A = a) on the pooled out-of-fold ĝ_a (in sample on a `cross_fit=False` fit),
  one fit per arm. It applies vdL Algorithm 1's adaptive truncation, enforces at least k_min
  treated rows per level set, and applies `g_bounds` after calibration.
- Wire the module where the point-treatment `TMLE` builds the clever covariate. That covers EY_a,
  the ATE, RR and OR, the ATT and ATC, multi-arm fits, and weighted, clustered and
  missing-outcome fits; the observation probability is not calibrated (D3).
- `_arm_leverage.py` reads h from α*, with no formula change.
- The estimators that report through `TMLE` but fit their own g (`DRTMLE`, `CTMLE`,
  `AdaptiveIPTW`, `RieszTMLE`) take the decision in D5.
- Join `tests/docs_map.py`, and record the change in `docs/architecture-invariants.md`: one
  calibrated α* feeds targeting, the IC and the counts.

Unit tests (`tests/unit/test_propensity_calibration.py`): (U1) exact balance
Σ_L(1(A=a)α* − 1) = 0 on every level set, with a nonzero witness (ĝ × 1.3 on a block fails before
calibration, passes after); (U2) an already-balanced ĝ (the `v`-only MLE on a two-level law) is a
fixed point within 1e-12; (U3) the ATT weight is α*(r) − 1 on reference rows, plus the arm-flip
identity of the existing ATC test; (U4) mutations that must fail: M1 identity calibration, M2
shuffled ĝ ranks (the low-block weight moves by more than 20% on the two-block law), M3 calibration
against 1(A ≠ a); (U5) weighted balance on a weighted law. Then the fast suite and `nox -s docs`.

**Step 3: development selection D-F18-2 (k_min and the order of the bound).**

- Candidates: k_min ∈ {1, 5, 10, 20} × the order {calibrate then bound, bound then calibrate}.
- Pool: the sparse-arm-support gated cells, plus the two scale cells, plus a8, on development
  seeds (`[18, 5, ...]`), with R = 600 per cell.
- Rule: the smallest k_min where every cell meets the per-cell bar of 0.935, the pooled bar of
  0.945 holds, and the median SE/SD on the gated cells does not rise by more than 0.03 over main.
  The last condition guards the F5 over-width.
- Output: `fixes/F18/d1/`, a select output, and constants in `_inference_status.py`
  (`PROPENSITY_CALIBRATION_MIN_TREATED`) with the provenance comment the other constants carry.

**Step 4: registered study (amend `sparse-arm-support` as revision F18).**

R1 moves every cell of the study, so the whole study reruns: 172,400 replicates plus the SL
block, about 8 core-hours plus the SL block, on fresh seeds. Added gated cells, cross-fitted
unless stated:

| cell | law | n | R |
| --- | --- | --- | --- |
| `scale_L0.0065_noid` | as registered | 8,000 | 2,000 (now gated) |
| `scale_L0.0065_id` | as registered, clustered | 8,000 | 2,000 (now gated) |
| `scale_IS` | scale law, `cross_fit=False` | 8,000 | 2,000 |
| `scale_rigidQ` | scale law, a6's Q | 8,000 | 2,000 |
| `scale_noise30` | scale law plus 30 noise covariates | 8,000 | 2,000 |
| `ladder_n4000` | `_mix(60, 0.9, 0.013, J=200, M=20)` | 4,000 | 2,000 |
| `SL_scale` (reported) | scale law, default learner | 8,000 | 500 |

The ladder stops at 8,000: at n = 16,000 the auto bound (0.0041) exceeds the scaled true
propensity (0.00325). That is a truncation-bias law, not F18.

Gates per new cell, on supported EY1 and ATE fits: coverage ≥ 0.935 and SE/SD ≥ 0.93. The
existing gates are unchanged.

**Pass probability.** At a true coverage of 0.95 and R = 2,000, the coverage SE is 0.0049, so
P(cov ≥ 0.935) = Φ(3.08) = 0.999 per cell and estimand. The SE/SD estimate has a relative SE of
about 1/√(2R) = 0.016, so P(SE/SD ≥ 0.93 | 1.0) ≈ 1. Over 6 cells × 2 estimands the joint pass
probability is at least 0.988. Combined with the existing study's forecast, the owner's bar is
read against the product, which the review checks.

**Controls** on `scale_L0.0065_noid`, each of which must fire:

- **M1, identity calibration**, R = 2,000: fires if coverage ≤ 0.930. Truth is about 0.915 with
  SE 0.0062, so P(fire) = Φ(2.4) = 0.992. At R = 1,000 it would be only 0.955.
- **M2, shuffled level sets**, R = 1,000: fires if coverage ≤ 0.930. Kept only if P04 shows a
  shortfall of at least 0.03; otherwise dropped.
- **M3, calibration against 1(A ≠ a)**, R = 1,000: fires if coverage ≤ 0.90; gross failure
  expected, P ≈ 1.
- **Null**, the `v`-only unpenalized g, R = 1,000: SE/SD stays in [0.95, 1.10], so calibration
  does not move a balanced g.

Reported but not gated: SE/SD > 1.20 per cell, which goes to the X151-F5 ledger, and the SL
cell. A design review (Opus) comes before the run, with the forecast filed in the declaration.

**Step 5: knock-on regeneration and docs.**

- `python -m tests.docs_impact --worktree` lists the pages. Change
  `docs/technical-reference/inference.md`: replace the "X151-F18, under diagnosis" sentence with
  the calibrated-weight rule. Add vdL et al. to `docs/references.md` with section numbers, close
  the F18 finding, and update the roadmap.
- R1 moves every TMLE-family result with an estimated g, so the registered studies that read
  those fits must regenerate. The PR body lists them from the study registry. **This must be
  sequenced with the post-release reruns (Q1 to Q5), whose RUN is pinned at 08a5e5ac. Those
  reruns validate 0.2.11 behavior and stay valid for 0.2.11; the 0.2.12 regeneration then runs
  once, after R1 and the F5 replacement.**

## 5. Interaction with the 0.2.12 F5 multiplier replacement

The F5 factor m = 1 + (2 + b)/c and its allowance b were selected against today's plug-in SE,
and the docs say b covers "learner shrinkage of the propensity in the sparse stratum", which R1
removes at the source. R1 changes both inputs of the factor: the base SE rises where ĝ is
unbalanced, and c reads α*'s flatter weights, moving toward the treated count. The over-width reds
(SE/SD 1.09-1.3 at few clusters, up to 1.2 on case-control) are owned by X151-F5; R1 can raise
them where it widens, and lower them where cross-fit noise in ĝ inflated the weights (Jensen).
- **Rule:** the 0.2.12 F5 study must select its replacement multiplier with R1 in place: run D-F18-2
  first, then F5's selection on the calibrated SE. Alternatively, a joint selection with k_min
  as one more factor. It must not tune against the uncalibrated SE.
- `ARM_SUPPORT_FLOOR_IN_SAMPLE` = 160 exists because in-sample g overfits a sparse arm. R1
  addresses that cause, so F5's 0.2.12 selection should re-read the in-sample rungs.

## 6. Recommended route

Take **R1, isotonic-calibrated propensity weights**, used for targeting, the IC and the arm
counts, with k_min chosen by D-F18-2. Sequence it before the 0.2.12 F5 multiplier selection, and
gate it by the amended sparse-arm-support study with the controls above.

R1 is the one candidate that is learner-agnostic (a 1-D post-processing of ĝ, 0.04 s at
100k × 100 whatever the learner), has a first-hand source for its balance and efficiency, keeps
the estimator and its variance on one nuisance, and removes the propensity-shrinkage term that the
F5 allowance only approximated. Its cost is regeneration, not computation.

## 7. Open decisions for Eric

- **D1. R1 or R1v.** R1v changes no point estimate and needs a far smaller regeneration, but it
  can be anti-conservative on a rigid Q (P04 arm a6 decides this empirically). Recommendation:
  R1, unless P3 fails.
- **D2. Default or option.** Calibration can be on by default (recommended, since the defect hits
  default fits) or opt-in, `calibrate_propensity=True`. Opt-in leaves supported default fits
  short, so it would also need R5's label.
- **D3. Scope.** The missing-outcome observation probability stays uncalibrated here; recommend a
  follow-up finding, since the same mechanism applies. Weighted isotonic regression for weighted
  fits is not in the source and is read only by the reported W cells.
- **D4. Label.** Choose whether to add R5's diagnostic, `propensity_calibration_shift`, the ratio
  of plug-in variance at α* to that at ĝ, as a reported `to_frame()` column. It would not be a
  label rule.
- **D5. Estimators reporting through `TMLE` with their own g.** Calibrate in `DRTMLE`,
  `AdaptiveIPTW` and `RieszTMLE` too, or state the F18 limit for them. `CTMLE`'s collaborative g
  should not be post-calibrated without its own theory. Recommendation: calibrate `DRTMLE` and
  `AdaptiveIPTW`; state the limit for `CTMLE` and `RieszTMLE`.
- **D6. Budget and ordering.** About 5 core-hours for P04, about 3 for D-F18-2, and about 12 for
  the study (including the new cells and controls), plus the library-wide 0.2.12 regeneration
  shared with F5. Confirm that F18 and F5 regenerate together, once.

## 8. Step list

1. Run P04 (step 1). File the probe and the decision note. Stop on P2 failure.
2. Owner card: D1, D2 and D5 using P04's numbers.
3. Implement R1 (step 2) with the unit witnesses and mutations U1 to U5. Fast suite, docs build.
4. Run D-F18-2 to choose k_min and the bound order. Pin the constant with its provenance.
5. Draft the amended sparse-arm-support declaration (step 4) and get an Opus design review.
6. Run the study, record it, write the verdict, and file the over-width reads to X151-F5.
7. Hand the calibrated base to the 0.2.12 F5 multiplier selection (section 5).
8. Update the docs and references, close X151-F18, and add a regeneration list to the PR.
