# X39 plan review (rev 2)

**Verdict: amend then implement.** The rev-1 blockers are fixed in kind: the MSM pair is now a
labelled projection pair, and n no longer comes from the gated statistic. But the remediation
introduced a parity gate that dilutes a single-replicate break, and several of the new design rules
cannot reach their own acceptance as written. One rev 3 of sections 4.2, 5.1, 5.3 and 5.4 fixes
them without a new architecture. A focused re-review of those sections is enough.

Counts: **1 blocker, 6 major, 10 minor, 1 nit.**

Reviewer: adversarial statistical and code review, 2026-10-14, cleverly-tmle `bb7a0ce`, plans
`bf5be99`. Scratch: `_x39/review2/` (scripts `wframe.py`, `bothwrong.py`, `mutc.py`, `dinf.py`,
`tau80.py`, `ocboot.py`, `grange.py`, `bridge.py`, `wdiag*.py`; logs beside them; fresh `lmtp`
fetches in `_x39/review2/lmtp/`). Every Python command ran with
`/home/claude/cleverly-tmle/.venv/bin/python`. No file other than this review and the scratch
folder was written.

The scratch tool `wframe.py` builds the weighted exact frame of section 4.1 (one row per observed
support point, weight = mass) for any (K, m, B, s, c0) of the law family, and fits `LTMLE` on it
with `weights="w"` and `n_folds=1`. It is the instrument behind findings 3, 4 and 5. Its exactness
check: known mechanism plus the misspecified GLM returns every truth to 1e-6 at K = 5, m = 3
(`wf_5_3_known.log`, bias `-0.000000` on all seven estimands).

## Rev-1 findings

| rev-1 finding | status | evidence in this review |
| --- | --- | --- |
| B1 MSM pairs two estimands | **resolved** | per-plan R `ltmle` fits projected with joint curves, identity link, unit weights; labelled; margins only; out of G-P. `ltmle_msm/run_study.R:42-63` does this projection. One residue: minor 9 |
| B2 n chosen from the gated statistic | **resolved for the n rule; the law rule raises major 2** | the criterion reads only exact-law quantities and is declared before any pilot. Recomputed: `ec_5_2_decl.log`, `ec_5_3_decl.log`, `ec_4_3_decl.log` reproduce byte for byte; MSM n_kappa 23,574 / 14,374; sqrt((kappa-1)/n) = 0.248 (m = 2, n = 60,000), 0.249 (m = 3, n = 64,000), 8.123 (rev-1 pilot law, n = 4,000). Kept as a reporting family with a prediction and tripwire, but see minor 7 |
| M3 9996b04 breaks the adapters | **resolved in design; minor 4 on the image** | the new adapters never read `fits`; the per-fold validation score is computable from `cf_tmle`'s returned `natural`/`shifted` matrices and the supplied ratios, so G0 can test it. One-fold identity holds by the code (the fluctuation response `natural$train[i, Y]` at `f04a2b4` and `pred_shifted_valid[i_valid, t+1]` at `9996b04` are the same vector when training equals validation). The Dockerfile as specified does not build |
| M4 positives and primary rows not sized | **resolved, one inconsistency (minor 2)** | recomputed with `sizing2.py`: bias 0.15 SD at R = 1,000 passes with 0.72; truth row at R = 1,200 needs coverage 0.9365 and bias 0.108 SD; root-n rung 0.9394 at R = 1,000; band 0.9293 at R = 2,000; control half-width 2.576 x 0.0354 x 0.2 = 0.018. Power of `coin_vs_coinlast` at 60,000 = Phi(0.0176 x 244.9 / 1.083 - 1.96) = 0.978 |
| M5 mechanism mutations blind | **not resolved as written (major 4)** | the GLM-plus-known-mechanism design is right (`wf_5_3_known.log`), but the declared GLM moves the c_t mutation by 1.6e-6 to 1.3e-3, below the 1e-3 floors |
| M6 checkpoints not on main | **resolved (hard dependency); minor 6** | TRACKER row 0: RM39b2 IN PROGRESS on `claude/rm39b-2cuzj7`; `RM39b2-plan-rev3.md` (a delta X39 does not cite) now governs `FAILURE_BOUND` and per-family clause trees |
| M7 support criterion and bounds | **resolved** | exact minimum over followed support: 3.54e-4 at K = 5 (m = 2 `mix`), 8.4e-4 for `dur1`, 4.6e-5 on the realistic law, all above 1e-6. `g_bounds=(1e-8, 1)` per cell is tabled |
| M8 pooled unlike cells | **partially resolved (major 5)** | independent streams and within-regime pooling are right. The per-arm branch can never reach the 0.95 floor, and it fires in 80 percent of regimes |
| M9 locators | **resolved** | every locator in sections 2.1-2.5 matches `X39-sources.md` items 1-6 (Díaz v4 Section 3 p. 11, Lemma 2 p. 22, Theorem 3 p. 22, Theorem 4 and Lemma 3 Eq. (8) and Lemma 4 p. 25, m-dagger p. 24, Section 5.2 Step 3 pp. 20-21; van der Laan & Gruber Theorem 2 p. 13; Rotnitzky et al. Section 4.7.1, Lemma 2(i), Eq. (34), pp. 33-35; Luedtke et al. Definition 2, Theorem 2, Remark 8 pp. 18-19; Petersen et al. Sections 2.3 and 3.4; `ltmle` 1.3-0 lines). `references.md:781-782` support the two rows section 2.5 cites from them |
| m10 decomposition | resolved | |
| m11 G-P floor and scope | resolved, but the RMS form is the blocker below | |
| m12 noise control, power SD | resolved | sigma_inf from the weighted frame (`dinf_5_3.log`): `high` 8.239 against sigma_eff 8.152, so the noise-control ratio is 0.711, plus 0.018, below 0.93 |
| m13 empty cells | resolved by the oracle learner, which raises major 7 | |
| m14, m15, m17, m18 | resolved | |
| m16 covariance pair | resolved | `mix_vs_mixlast` corr 0.529-0.582, inflation 1.386-1.450 over the six (K, m) logs; the control reads well clear of 1.07 |

## New findings

### 1. Blocker: G-P is an RMS over 1,200 replicates, so one replicate can break parity by a third of the targeting move and the gate still passes

Evidence. Section 5.4: G-P passes when RMS(`cleverly - ltmle`) over the replicates is at most
max(0.01 x RMS(move), 1e-6). Let one replicate differ by d and the rest agree exactly. Then
RMS(diff) = d / sqrt(R). With R = 1,200 the gate passes whenever d <= 0.01 x sqrt(1200) x RMS(move)
= 0.346 x RMS(move). A matching-implementation claim is "numerical parity within declared
tolerances" (`roadmap.md:412`), a per-replicate claim, and the shipped parity statement is a
per-replicate range ("agree to between 1e-10 and 2e-7", `ltmle_regimen_adapter.R:66-67`). A rare
path (a Q clip at the 1e-4 bound, a weight near 1/pmin) is the case the evidence n exists to
exercise, and it is the case the RMS averages away. More replicates make the dilution worse.

What is new against the rev-1 review: rev 1's finding 11 proposed this RMS form; the dilution
argument was not considered there.

Remediation. Gate every replicate: max over r of |cleverly_r - ltmle_r| <= max(0.01 x RMS(move),
1e-6), or a per-replicate relative form against |move_r|. Report the RMS as a summary only. Apply
the same max form to G1.

### 2. Major: the one-law-per-arm-count rule gates all three-level evidence on a near-randomized law, although the criterion admits most three-level cells on the realistic law

Evidence.
- `python grange.py`: on the declared three-level law (0.25, 0, 3.5) every arm probability at
  every node and history lies in [0.225, 0.437]. With s = 0 the treatment mechanism does not
  sharpen over time. On the realistic law (1, 0.1, 3.5) the range is [0.020, 0.850].
- The ess metric cannot tell confounding from the arm count: the randomized law (0, *, 3.5) has
  node-5 ess 0.002133 for `high`, smaller than the declared law's 0.002218 (`lawscan_lowB.log`).
  So for m = 3 the support loss of the gated law is structural (three arms, five nodes, censoring),
  not confounding-driven.
- The criterion admits most gated three-level cells on the realistic law itself
  (`ec_{3,4,5}_3_pilot.log`, n_kappa):

  | K | `respond_vs_ref` | `policy` | `policy_vs_ref` | `policy_vs_policylast` | `static_contrast` | admitted at n <= 64,000 |
  | --- | ---: | ---: | ---: | ---: | ---: | --- |
  | 3 | 777 | 3,280 | 563 | 1,739 | 20,270 | 5 of 5, at n = 24,000 |
  | 4 | 5,183 | 22,032 | 2,652 | 10,927 | 273,587 | 4 of 5, at n = 24,000 |
  | 5 | 44,025 | 173,126 | 14,646 | 83,950 | 3,754,107 | 2 of 5, at n = 48,000 |

  Eleven of fifteen three-level gated cells, including the K = 5 paired policy contrast against
  the reference, can be gated on the realistic law. The plan gates none of them there. For m = 2
  the issue is small: all five K = 5 gated quantities are admissible on the realistic law at
  60,000, and only the `always` truth row (75,504) moved the law from s = 0.1 to 0.05.

So the gated three-level claim is weaker than the criterion allows, and the roadmap's "realistic
support loss" (`roadmap.md:657`) is met for three levels by reporting cells only. The rule is still
principled: no step reads an estimator output.

Remediation. Assign the law per gated quantity, not per arm count: each quantity is gated on the
most support-depleted law of the grid, with the realistic law added to the grid, at which it meets
the criterion at n <= N_max. The rest keep the current declared law. The pages then state, per
cell, which law and which arm-probability range it covers, and say that the three-level `high`,
`switch` and K = 5 `policy` cells rest on a near-randomized law. Regimes for sizing (section 5.3)
become (study, law, K, folds, n).

### 3. Major: the bias-family controls cannot reach the plan's own 3-SD floor at the declared laws

Evidence. `bothwrong.py`. The arm is the declared `double_robustness` control `respond_vs_ref__k5__both_wrong`:
a per-node constant mechanism and the declared outcome learner. Its exact limit comes from the
weighted frame. The SD is that of the arm's own limit curve at the cell n.

```
K=5 m=2 law=(1.0,0.05,3.5) n=60000 constant mechanism + GLM: respond_vs_low bias +0.0480, SD 0.0346, displacement 1.39 SD
K=5 m=2 law=(1.0,0.05,3.5) n=60000 constant mechanism + intercept-only: bias +0.0200, SD 0.0370, displacement 0.54 SD
K=5 m=3 law=(0.25,0.0,3.5) n=64000 constant mechanism + GLM: respond_vs_low bias +0.0053, SD 0.0587, displacement 0.09 SD
K=5 m=3 law=(0.25,0.0,3.5) n=64000 constant mechanism + intercept-only: bias +0.0466, SD 0.0617, displacement 0.75 SD
```

A reversed mechanism (B = -1) does no better at m = 3 (`wf_5_3_wrongBneg1.log`: contrast bias
0.0035). On the realistic three-level law the GLM pair gives 0.021 (`wf_5_3_realistic_constant.log`),
about 0.66 SD at 48,000. Section 5.3 requires each control's exact displacement to be at least
3 SD. At m = 3 the control even lies inside the positive band (0.09 < 0.25 SD), so it would pass
and read as a design defect. No law in the family gives this pair 3 SD at the evidence n. The same
mild "wrong" nuisances drive `node3_both_wrong_control` and `ltmle_P_odd_control` in S3. The
declared law rule (5.1, rule 1) claims B >= 0.25 is what "the double robustness controls need".
That claim is unsupported.

Remediation. Before any pilot, declare each control's misspecification from an ordered list of
candidate wrong nuisances (for example: per-node constant; a mechanism that drops L_t; an outcome
regression without L_K and L_{K-1}). Pick the first candidate whose exact displacement on the
weighted frame is at least 3 SD at the cell's n. The pick reads no estimator output, so it is
admissible. If no candidate reaches 3 SD, state the control as a reporting row with its exact
displacement. Do not leave a passing control to the red-cell route.

### 4. Major: the M5 mutation floors are not reachable with the declared GLM (M5 not resolved as written)

Evidence. `mutc.py`, weighted exact frame, declared GLM, known mechanism, `n_folds=1`. The
unmutated estimate equals the truth, as section 4.2 says. The exact shift from setting c_t = 1:

```
m=3 declared law: |shift| from 1.6e-06 (low, t=3) to 6.5e-04 (high, t=5); no (t, plan) reaches 1e-3
m=2 declared law: |shift| from 3.8e-07 (mix, t=3) to 1.27e-03; 18 of 20 (t, plan) below 1e-3
m=3, intercept-only outcome: up to 6.0e-03, but 1e-3 is still missed at t = 1, 2 for every plan
```

The table in section 4.2 fixes the floor at 1e-3 for the censoring factor, the censoring mask, the
rule mask, the third arm and the policy input. The shift is a product of a small mechanism error
(retention is 0.93 to 0.97 at c0 = 3.5) and a small outcome error. Most rows will fail their
floor, and the design test stops the row. The SDR-pattern witness ("an LTMLE fit in the same
pattern misses by more than 1e-3") has the same exposure on the near-randomized three-level law
(finding 3: the full both-wrong miss there is 0.005).

A second trap: `LTMLE` defaults to `n_folds=10` (`estimator.py:4031`). With the default the
weighted frame is cross-fitted over support points and the known-mechanism fit misses the truth
by 0.016 to 0.032 at K = 3 (`wf_3_3_known_default_folds10.log`). Exactness needs `n_folds=1`.

Remediation. These are exact-law witnesses with CI noise of 1e-12. Set each floor from the
design test's recorded exact shift, for example at a tenth of it, and never below 1e-8. Or run the
mechanism witnesses on a law with lower retention and the realistic confounding, where the product
term is larger. Declare `n_folds=1` in every exact witness.

### 5. Major: the calibration sizing rule stops the row almost surely, even for perfectly calibrated cells (M8 partially resolved)

Evidence. `tau80.py` (20,000 draws, k perfectly calibrated independent arms, s = 0.0354):

```
k=5: P(tau80 = 0) = 0.202     k=6: 0.200     k=10: 0.203     k=17: 0.208
per-arm form, rhat_j = 1, tau80 = 0, R = 16,000: cell 0.8792, 16 cells 0.128, 17 cells 0.112, 32 cells 0.0163
```

tau80 is an 80 percent upper bound, so it is positive in 80 percent of homogeneous regimes. Then
section 5.3 switches to rho_j ~ N(rhat_j, s^2 + tau80^2). That predictive SD is at least the
400-replicate pilot SD of one arm, and no R removes it. The best case caps one cell at 0.879 at the
R ceiling. A study has 3 to 7 regimes, so P(every regime has tau80 = 0) is at most 0.2^3 = 0.008.
The rule "if no R on the ladder reaches the floor, the row stops" then fires with probability
above 0.99. Also, s^2 + tau^2 is the predictive variance of a new arm, not of arm j given its own
reading.

Remediation. Use the arm's posterior under the random-effects model (shrinkage toward the regime
mean with variance s^2 tau^2 / (s^2 + tau^2), plus the mean's uncertainty), or pilot each arm with
enough replicates that its own SD is small (3,200 replicates give s about 0.0125). Keep the brief's
rule (pass probability at least 0.90 per cell under perfect calibration) as the floor that always
applies.

### 6. Major: the sample archive at n = 60,000 to 64,000 does not fit the shipped driver contract

Evidence. `draw_and_fit` concatenates every replicate's sample into one frame
(`canonical_longitudinal_sdr.py:626`, `samples = pd.concat(...)`). `regenerate.py:855-921` writes
it as one `samples.csv.gz` for the R runner. The lmtp runners need `ratio__<plan>__<node>` and
`shift__<plan>__<node>__<copy>` columns beside the data (`canonical_longitudinal_sdr.py:508-517`).
Rows and float64 size, with column counts estimated from the plan's scenarios (K = 5: 16 data
columns, 15 or 10 probability columns, 30 ratio columns, 4 copies per policy node):

| study | rows (scenarios x 1,200 x n) | columns, about | in memory, float64 |
| --- | ---: | ---: | ---: |
| S1 | 4 x 1,200 x 60,000 = 288 M | 33 | about 76 GB |
| S2 | 5 x 1,200 x 64,000 = 384 M | about 106 | about 330 GB |
| S3 | 6 x 1,200 x 64,000 = 461 M | about 150 | about 550 GB |

The largest shipped archive is X19 (two scenarios x 1,000 x 96,000 = 192 M short rows), where the
Python parent "peaks near 9 GB" with compact types (TRACKER row 9a). Rev 1 ran at 4,000 to 8,000;
rev 2 multiplied the archive by 8 to 16. Section 5.6 budgets fit memory only.

Remediation. Write samples per replicate or per chunk in replicate order, the order that
`study_stream` (`study_harness.R:939-1001`) already reads, and use compact dtypes. Do not hold one
frame. Measure the Python parent's peak and the archive's disk size in step 6, and state both in
the declaration.

### 7. Major: `OracleRegression` bypasses the regression path that the double-robustness positives claim to test

Evidence. Section 4.1: the oracle "returns the oracle's Q-bar^A_t for the node and ignores its
training rows". It is used for the K = 4 and 5 "correct outcome" arms, `double_robustness`
(`both_correct`, `outcome_correct`) and the SDR patterns. Section 5.2 states that the family's
failure target is "the sequential-regression and mechanism paths over five nodes".
- `both_correct`: the untargeted oracle plug-in is already unbiased, so the arm passes whatever the
  update does.
- `outcome_correct`: with Q exact, E[H (Z - Q0)] = 0 for any clever covariate H. So a wrong
  cumulative product or a wrong follower mask also gives an unbiased estimate.
- No regression is fitted, so a pseudo-outcome built on the wrong rows, a targeted-versus-initial
  mix-up, or a wrong stratification is invisible at K = 4 and 5.

The third positive, `mechanism_correct`, runs with the known mechanism, so its remainder is zero by
the H2 identity. At K = 5 the three positives therefore measure almost nothing about the recursion.
(Finding 3 shows the control measures little too.) For SDR the oracle value equals m-dagger in the
limit under each pattern (Rotnitzky et al. Eq. (33)/(35); Luedtke et al. Theorem 2), so the
specification is right. The problem is the missing fit.

Remediation. Realize "outcome correct" as a fitted, correctly specified model: a quasibinomial GLM
fitted on the node's own pseudo-outcome rows, with offset logit(oracle Q-bar^A_t) and main terms.
Its coefficients converge to zero, and it has no empty cells. A row, follower or pseudo-outcome
defect then biases the fit. If the oracle stays, state on the pages what the arm does not test.

### Minor findings

1. **The scanned set is not the declared set.** `lawscan.py` scores `GATED` only (no `switch`,
   `mixlast`, `taper`, no duration plans). `exactcrit.py 5 2 0.05 3.5 1.0 low dur1 ... dur5`
   (`ec_5_2_dur.log`) gives `dur1` n_kappa = 78,112, above N_max. If `binary_k5_msm` publishes
   per-plan means, the declared binary law fails rule 2. State the MSM scenario's estimand list, and
   make the design test scan the full Q set.
2. **The primary rows are not at the criterion n.** The M4 remediation states that primary rows run
   at the criterion n, and section 5.4 says the pilot uses the "same law, same n". With one n per
   record, the K = 3 and 4 truth rows run at 60,000 to 64,000 against pilots at 4,000 and 12,000.
   Q10(a) removes the inconsistency.
3. **The N_max rationale is miscited.** The X19 container kill at n = 96,000 came from the pinned
   `ipsi` bootstrap matrix, about 19 GB (TRACKER row 9a). It says nothing about `lmtp` memory. The
   law choice is insensitive from 64,000 to 128,000 (verified from `lawscan*.log`: m = 3 keeps
   (0.25, 0, 3.5); m = 2 moves to s = 0.1 at 80,000, ess 0.0123 against 0.0128). So N_max is a cost
   bound. Say so, and take `lmtp` memory from G0.
4. **The 9996b04 image does not build as specified.** A fresh fetch of `NAMESPACE` at `9996b04`
   adds `importFrom(origami,make_folds)` and `importFrom(collapse,fmean|fsum)`. Its `DESCRIPTION`
   lists neither package. The shipped `lmtp_crossfit/Dockerfile` installs `collapse` but not
   `origami`, and it asserts `packageVersion('lmtp') == '1.5.4'`. A copy with only the commit and
   sha changed fails `R CMD INSTALL`'s load test. Pin `origami` by archive sha256 and assert 1.5.5.
   Add the NAMESPACE diff to the audit table. The other R files compared (`density_ratios`,
   `recombine`, `eif`, `checks`, `lmtp_control`, `shift`, `sl`, `sdr`, `theta`, `estimators`,
   `make_folds`, `lmtp_survival`, `print`, `tidy`, `contrasts`) are identical; only `tmle.R` and
   `utils.R` differ. Record package versions in both images, so that G0's cross-image byte identity
   cannot fail on dependency drift. Add "image fails to build" to the fallback triggers.
5. **The inner-fold saving is already in the numbers.** The shipped runners already use
   `.learners_outcome_folds = 2`: `lmtp_sdr_adapter.R` default, `lmtp_policy_adapter.R:86`,
   `categorical_ltmle_runner.R:92-93` and `stochastic_categorical_ltmle_runner.R:126,155-156`.
   The rev-1 R base (`longitudinal_sdr/timing.csv`) ran with 2. The table label "inner folds 5"
   and the "roughly a third" saving are not supported. Conversely, the crossfit and policy adapters
   run `cf_density_ratios` on every replicate, and that cost is not in the SDR-based base.
6. **RM39b2 rev 3.** `RM39b2-plan-rev3.md` makes `FAILURE_BOUND = 0.01` a working default that
   awaits the owner's ruling (OQ-3'). It also requires a declared clause tree for every family.
   X39 cites rev 2 only, and its new family `support_loss` needs a clause tree.
7. **The realistic tripwire reads the wrong statistic.** On the realistic law, the oracle predicts
   coverage 0.946 / 0.937 / 0.930 at 4,000 / 16,000 / 64,000 together with SE ratio 0.43 / 0.58 /
   0.76 (`oc_R3.log`; rerun `ocboot.log`: 0.4346, bootstrap MC SD 0.0092, coverage 0.9457). So
   "weak support makes intervals short" (user guide) is not what the exact law predicts for
   coverage. Make the tripwire two-sided and add the coverage prediction. Word the pages from
   measured coverage. The quoted MC SD 1/sqrt(2 reps) is normal-theory. At the declared three-level
   law a rerun with 4,000 draws read 1.018 +- 0.011 against the plan's 0.989, so quote bootstrap MC
   SDs.
8. **The comparator margin rows are not sized.** A margins row is the four-leg verdict of
   `comparison.py:154-200`: similarity 0.15 SD, RMSE non-inferiority 1.10, coverage
   non-inferiority -0.025, and calibration non-inferiority 0.05 with a resolution requirement.
   Section 5.3 sizes only the truth rows. Compute each margins row's pass probability from the
   step-6 paired SDs, as X30 recorded them.
9. **The MSM `gcomp=TRUE` calls carry no claim.** `binary_k5_msm` "fits each of the six duration
   plans with the same call" (two calls per plan), but MSM is excluded from G-P, which is the only
   reader of the gcomp move. The six extra calls are about 19 percent of the S1 R time.
10. **Section 4.1 does not match section 5.2.** Section 4.1 assigns saturated cell means to "the
    'correct outcome' arms at K = 3 (n = 8,000)". Section 5.2 has no K = 3 correct-outcome arm, and
    K = 3 cells run at n_3 = 4,000.

Nit. The noise-control condition reads "sigma_inf < 2.1 sigma_eff". The exact bound is 2.22
((1 + x)^(-1/2) + 0.018 < 0.93 gives x > 0.202). This is harmless.

## Answers to Q10, Q11 and N_max

- **Q10 (per-scenario n).** Take (a). It is statistically neutral or stronger. Each K's truth and
  margins rows then sit at that K's own criterion n, the least favourable n the criterion admits,
  and the pilot then really is at "the same n" (minor 2). Parity (G-P, G1) is an algebraic claim
  whose strength does not depend on n inside the regime. No claim loses strength. If the shared
  harness change is unwanted, split each study into two records with one n each (K <= 4, K = 5).
  One reference per record still holds. This option needs more pages, not a harness change.
- **Q11 (property phase).** Run it in the cloud, by the owner's rule that cloud threads run the
  Python-only parts of a study where feasible. It is feasible: about 85 hours (about 110 if the
  fresh pilot pushes R to 16,000) on four workers, about 3 GB at n = 64,000. Two conditions apply.
  A background command stops at 2 hours, so the phase resumes about 45 times, which is why RM39b2's
  per-replicate checkpoints stay a hard dependency. The property artifacts must also come from the
  declared, pushed head that the local `--skip-properties` run reuses.
- **N_max = 64,000.** Keep it. Lowering it would choose milder laws (m = 3 at 32,000 would pick
  (0.25, 0, 5.5), ess 0.0041 against 0.0022), which weakens the design. Raising it to 128,000 changes
  nothing for m = 3 and almost nothing for m = 2. Fix its rationale (minor 3).

## Minimal comparator design

Comparator claims on the pages, and what each needs at full strength:

| claim | kind | n it needs | replicates it needs | minimal design |
| --- | --- | --- | --- | --- |
| G-P parity, S1 `binary_k3/k4/k5` | matching implementation, per replicate (after finding 1) | any n inside the K's regime. The criterion n is where the large-weight and Q-clip paths occur, so run at n_K | per-replicate claim. Its reach over rare paths grows with R, so keep 1,200 | n_K per scenario (4,000 / 12,000 / 60,000), 1,200, max-form gate |
| G1 exact rows (`coin`, `mix`) | per replicate | as above | as above | ride in the scenarios below at no extra cost |
| margins (S1 MSM, every S2 pair, S3 label and rule plans, crossfit pairs) | different estimator or design, statistical (four legs) | the K's criterion n, where the comparative claim is made. Below it both sides leave the regime and the claim changes | the calibration leg's resolution needs about R >= 1,200 at s = 0.035. Unsized in the plan (minor 8) | n_K per scenario, 1,200 until a step-6 pass probability says otherwise |
| `gcomp=TRUE` calls in `binary_k5_msm` | none (MSM is out of G-P) | | | **remove** |
| rows above n_K in the K = 3 and 4 scenarios (all three studies) | none | | | **remove** (Q10(a)) |
| `always` in S2 `binary_policy_k5` | duplicates S1 `binary_k5`'s parity claim on the same law and estimator | | | optional removal if the S2 page cites S1. Not counted below |
| per-replicate `cf_density_ratios` in the crossfit and policy adapters | an input guard; no published number reads it | | | optional: G0, the smoke and the first chunk per scenario. Not counted below |

No comparator replicate count can fall without weakening a claim. The margin legs and the
per-replicate parity claims both need the 1,200. What carries no claim is the excess n of the
K = 3 and 4 scenarios and the MSM gcomp calls.

**Recomputed local R budget.** Cost model: per replicate, n x K x plan units. Units: a label or
rule plan is 1; a policy plan is 4 (four copies); five folds is 4x; `ltmle` is two calls per plan.
The model reproduces rev 1's "five-fold scenario is about 60 percent of S2" (55 percent) and scales
the plan's own per-study ranges.

| study | plan rev 2 | units, rev 2 | units, minimal | minimal, CPU-h |
| --- | ---: | ---: | ---: | ---: |
| S1 (`ltmle`) | 225-450 | 156 (k3 24, k4 32, k5 40, msm 60) | 78 (k3 1.6, k4 6.4, k5 40, msm 30 without gcomp) | **112-225** |
| S2 (`lmtp_tmle`) | 800-1,110 | 434 (k3 36, k4 48, k5 60, crossfit 240, policy 50) | 361 (k3 2.25, k4 9) | **666-924** |
| S3 (`lmtp_sdr`) | 720-1,020 | 441 (k3 24, k4 32, k5 40, cat 60, crossfit 240, policy 45) | 390 (k3 1.5, k4 6, k5 37.5) | **637-902** |
| total | 1,745-2,580 | | | **about 1,415-2,050** (-19 to -20 percent) |

The two optional items and a measured inner-fold effect (minor 5) would move this further. Step 6
replaces every number with measured times. The sample archive (finding 6) must be solved first,
whatever the budget.

## Commands and outputs cited

```
$ python ../exactcrit.py 5 2 0.05 3.5 1.0 ; 5 3 0.0 3.5 0.25 ; 4 3 0.0 3.5 0.25   -> identical to ec_*_decl.log
$ python ../exactcrit.py 5 2 0.05 3.5 1.0 low dur1 dur2 dur3 dur4 dur5
  dur1  psi=0.5899 sigma=6.046 kappa=4882.9 n_kappa=78112 pmin=0.000841
$ python grange.py
  m=3 B=0.25 s=0.0: [0.225, 0.437]   m=3 B=1.0 s=0.1: [0.020, 0.850]   m=2 B=1.0 s=0.05: [0.098, 0.902]
$ python wframe.py 5 3 0.0 3.5 0.25 known          -> every bias 0.000000 (n_folds=1)
$ python wframe.py 3 3 0.0 3.5 0.25 known (n_folds default 10) -> bias +0.016 to +0.032
$ python dinf.py 5 3 0.0 3.5 0.25 / 5 2 0.05 3.5 1.0
  high sigma_inf=8.239 kappa_inf=3090.9 n_kappa_inf=49439 / high sigma_inf=3.564 kappa_inf=2171.7 n_kappa_inf=34732
  (D_inf is lighter-tailed than D*: the design test's D_inf pass moves no n upward)
$ python bothwrong.py ...   (finding 3)
$ python mutc.py 5 3 0.0 3.5 0.25 ; 5 2 0.05 3.5 1.0 ; 5 3 0.0 3.5 0.25 dummy   (finding 4)
$ python tau80.py   (finding 5)
$ python ocboot.py 5 3 0.1 3.5 1.0 high 4000 10000  -> SE ratio 0.4346, MC SD 0.0092, coverage 0.9457
$ python ocboot.py 5 3 0.0 3.5 0.25 high 64000 4000 -> SE ratio 1.0182, MC SD 0.0111, coverage 0.9433
$ curl raw.githubusercontent.com/nt-williams/lmtp/{9996b04,f04a2b4}/{NAMESPACE,DESCRIPTION,R/*.R}
  9996b04 NAMESPACE: importFrom(origami,make_folds), importFrom(collapse,fmean), importFrom(collapse,fsum); DESCRIPTION Imports: neither
  R/ files: only tmle.R and utils.R differ
$ python bridge.py   (two-node law, CellMeans, N-row vs weighted support rows: never 0.46875 / 0.46875, always 0.625 / 0.625, treat_if_l2 0.4375 / 0.4375)
```
