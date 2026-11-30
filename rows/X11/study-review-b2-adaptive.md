# X11 (b2)(1) study design review: `learned-regimen-ltmle-three-node-adaptive`

Reviewer: independent Opus review. Date: 2026-11-30. Plan: `rows/X11/plan-b2.md` rev 10, section 5b.
Code: cleverly-tmle `claude/project-thread-kw0z0u` at `50803396` (law module), plus the
uncommitted drafts `tests/studies/learned_regimen_ltmle_three_node_adaptive{,_properties}.py` and
`tests/unit/test_learned_regimen_three_node_adaptive_design.py`. Pilot:
`rows/X11/scripts/b2-adaptive-pilot/` (4,000 rows). Rules: `guide/science.md` (The nuisance
standard), `guide/studies.md` (Red cells, Sizing, Nuisances in estimator studies).

Counts: **0 blocking, 3 should-fix, 5 minor.** Verdict at the end.

## What I recomputed

- `readings.py` on `pilot.jsonl` reproduces every number in the section 5b table. Ratio 0.975323,
  bias 0.011418 SD, coverage 0.94425 (reported range-logit), Wald 0.93425, oracle/SD 0.9038,
  controls 0.780/0.868 and 0.719/0.835, bootstrap 99% interval of the ratio 0.9485 to 1.0035, and
  weight errors 0.040, 0.088 and 0.142.
- The sizing, using the design test's own helpers (`test_learned_regimen_ltmle_design.py:506-603`)
  on the pinned pooled reading:
  - `interval_calibration`: 8,400 draws, predictive pass 0.9512 (ratio leg 0.9513, coverage leg
    0.9999), plug-in pass 0.9982.
  - Primary: 1,200 draws, pass 0.9983.
  - Each control falls below the band with probability 1.000.
  - Family product 0.9496.
- Fresh fits on 12 throwaway seeds, comparing the parent's correct parametric learners
  (`declared`) with `adaptive`:

  | | median `weight_log_rmse` at nodes 1, 2, 3 |
  | --- | --- |
  | parametric | 0.023, 0.047, 0.075 |
  | sieve | 0.039, 0.089, 0.138 |

  The sieve figures match the pilot's. The mean of log(fitted/true) is below 0.01 at every node in
  both arms, and the smallest fitted cumulative probability is 0.017, so the 0.01 cumulative
  bound never acts.
- I instrumented `SieveLogistic.fit` and `SieveRegression.fit` on one fit to see which designs the
  library hands them:
  - g1 sees (W1, W2).
  - c1 sees (W1, W2, A1), and so on up to c3 on 7 columns.
  - The 80 Q-learning node-3 strata each get 2 to 3 knots.
  - **The targeting node-3 regression is a `SieveLogistic` on (W1, W2, L2, L3) over the
    followers.**
- I rescanned the integrator 50 times finer (200,001 points) on 6 adaptive fold sequences. It
  found the same breakpoints (19 to 32 per W2 level) and the value moved by at most 1.8e-15.

## Findings

### 1. The arm is adaptive under the guide's letter, but on this law its g and c fits are almost parametric (should-fix)

Evidence:
- The law's mechanisms are all linear logits in W1 and the binary history (`_learned_regimen_k3_law.py:93-106`).
- `SieveLogistic` contains the linear term and every binary main effect and pairwise product (`:427-429`), so its class contains every true g_k and c_k exactly, with zero approximation bias.
- At the declared n the knot rule gives 4 interior knots for every g and c fit (m about 2,880). Each fit is therefore a correctly specified logistic MLE with about 4 to 15 superfluous columns.
- Its weight error is 1.7 to 1.9 times the correct parametric MLE's (table above). That is the parametric rate with a larger constant, not a nonparametric rate.

Why it matters:
- The "Why" paragraph (plan:568-578) motivates the arm by JCI Cor 3: with adaptive g, omitting D_g need not be conservative.
- For an MLE in a model that contains the truth, which includes a sieve MLE, the same tangent-space projection argument that makes the parametric omission conservative still applies asymptotically.
- So the arm tests the regime the parent already covers in theory, with more variance. It does not test the regime the "Why" names: a non-likelihood learner such as boosting or a forest, whose g error is genuinely slower and whose D_g term is not a projection.
- The pilot does show a shift: the ratio is 0.975 here against 1.015 in the parent. The evidence is useful, but it is narrower than "G66 covers adaptive fits".

On the knot rule: a fixed knot rule with no cross-validation is a legitimate adaptive (sieve) learner. `guide/studies.md` asks for a learner that reaches the rate on the study's law and does not ask for tuning, so the arm counts.

Remedy:
- Rewrite the "Why" paragraph and the rate paragraph to say what the arm tests: sieve-MLE g and c whose classes contain the law's mechanisms, so the errors are near-parametric (record the 1.7 to 1.9 times reading).
- Make G66's limits and the method-evidence page say the same, as information.
- Optional, not required by the guide: a follow-up or owner note for a non-likelihood treatment and censoring learner (for example the guide's shallow regularized booster), with its weight error reported. That would test the regime the "Why" describes.

### 2. The rate claim "faster than the m^-1/4 each nuisance needs" is false for the outcome regressions (should-fix)

Evidence:
- The claim is at plan:598-602 and repeated in `_Sieve`'s docstring at `:357-367`.
- **Node-3 targeting regression.** It is fitted on the followers with (W1, W2, L2, L3) only (instrumented above). Its target is E[Y | H, A = d(H)]. That target jumps where d switches in W1, and its W1 slope differs by arm (the blip's 1.9 W1 a3 term). An additive spline cannot represent either feature, so this nuisance is **inconsistent**, not slow.
- **Q-learning node-1 and node-2 targets.** These are expectations of a max, so they are kinked in W1. A fixed-quantile cubic spline gets about m^-3/10 on them, which is still above m^-1/4.
- **Node-1 and node-2 targeting regressions.** Their targets jump at the rule boundaries. The tensor sieve is consistent there but only at about m^-1/10.
- So, as in the parent, coverage rests on g and c alone: double robustness through a near-parametric g (finding 1).

On the two forms:
- The additive form is justified for g, for c and for the Q-learning node-3 strata, whose stratum logits are additive (`:85-91` and `eta`).
- The tensor form is justified for the Q-learning node-1 and node-2 regressions. `test_the_tensor_sieve_gives_each_binary_cell_its_own_spline` is a good deliberate control for that.

Remedy: state, per nuisance, which ones reach which rate, and say plainly that the targeting regressions are approximations (the plan already hints at this at :572-574), so the interval's validity rests on the g and c rate. Fix the docstring the same way.

### 3. The nuisance-error reading is correct, but it is one-sided and has no reference point (minor)

Evidence:
- `step.clever` is 1/`cumulative[:, t-1]` on `trained_on` and zero elsewhere (`sequential.py:903-910`), where `cumulative` is the out-of-fold product of the 2t treatment and censoring factors.
- `true_follow_probability` (`:945-956`) multiplies the law's g_j and c_j through node k, including c_k, matching that product.
- My mean-log-ratio check (|mean| < 0.01 at every node) rules out a dropped or shifted censoring factor, which would show as about log c ≈ -0.08.
- The reading is meaningful as the g-side factor of the product remainder.

Gaps:
- The Q-side factor is not reported, and finding 2 shows it is the weak one.
- A level at one n carries no scale.

Remedy:
- Pin the parametric baseline (about 0.023, 0.047, 0.075, read on the parent's learners with this function) next to the sieve's, so the limits can say "about 1.8 times the correct parametric error".
- Optionally report a Q-side error, for example the RMSE of the node-1 targeted prediction against the harness's exact Q_1 under the fold rules.
- Leave both ungated (nuisance standard 3).

### 4. Rule L4 stays sound with the sieves; two cheap checks are missing (minor)

What holds:
- The knots, the scaler and the lbfgs solve are deterministic functions of the fitting rows.
- The longhand refits on the same `train & took(prefix)` row set with the same factories (`:806-814`).
- The pilot found 0 mismatches over 40,000 fold refits.
- The hand-computed `predict_proba` is shared by the library fit and the longhand, so L4 cannot see an error in it. It is pinned against scikit-learn to 1e-12 by `test_the_hand_computed_predictions_are_scikit_learns`, which suffices.

Gaps:
- `test_the_integrator_matches_quad_at_a_fitted_fold_sequence` covers only a `declared` sequence, and it passes the integrator's own breakpoints to `quad`, so it cannot detect a missed double crossing. The sieve rules are far wigglier (about 20 to 30 breakpoints per W2 level).
- No L4 negative control exercises the sieves.

Remedy:
- Add a design test that rescans one adaptive fold sequence on a finer grid and requires the same breakpoints and value. My run gives 0 extra breakpoints and 1.8e-15.
- Add an L4 mutation: refit with `rate=0.25`, a different knot count, and require `HarnessMismatch`.
- Nits:
  - `_Sieve`'s docstring says "B-spline" but the basis is truncated-power.
  - The `config_context` around `_design` (`:407`) is dead and can go.

### 5. The sizing reproduces, and both pilot extensions follow the guide (fine; minor wording)

The counts:
- 8,400 at 0.951 and 1,200 at 0.998, as above.
- The model's pilot SD of the ratio (`pilot_sigma(4000)` = 0.0120) is above the bootstrap SD (0.0109), so the rule errs conservative.

The extensions:
- At 400 draws (ratio 0.918) the plug-in pass at the at-target count 2,400 was 0.0004.
- At 2,000 draws (ratio 0.964) it was 0.36.
- Both are below 0.90, so "extend the arm whose plug-in pass is below 0.90" applies.
- Neither reading was a confirmed departure: the 99% interval at 2,000 was 0.928 to 1.006.

Pooling:
- All three labels share the law, the estimator, n and the code, and no draw was discarded, so pooling is sound.
- The per-label spread is consistent with noise: 0.918 at 400 sits about -1.5 SD from the pool, with an SD of the ratio of about 0.038 at 400.

Minor:
- The family product is 0.9496, just under 0.95. "About 0.95" is accurate, and the guide's per-cell rule governs a single calibration arm.
- The designed red chance of about 0.049 is **entirely low-side**: P(lower end < 0.93) ≈ 0.049, and the high side is negligible. That is the route that withdraws `wald`. The declaration should state this, as Red cells asks for the designed chance of each reading.

### 6. The red-cell route is the right one under the nuisance standard (fine; minor additions)

Why it is right:
- At R = 8,400 the 99% half-width of the SE ratio is about 0.021 and that of coverage about 0.0065, so no finite-sample red is possible. Any red is a confirmed departure, and under `guide/studies.md` it is a defect suspect first.
- The plan diagnoses first: the curve, the harness, then SEs against the oracle and SD by weight tertile.
- With no defect it withdraws `wald` from G66 row-wide. That is the only narrowing that reads no learner (science.md, point 2), and it follows "refuse rather than approximate".

No better route exists within the rules:
- More replications or a moved band is gaming.
- The conservative reading applies only on the high side.
- Keying on a learner is forbidden.
- The real fix would be a method change (an SE that carries the mechanism-estimation term, or a bootstrap). That belongs in the owner row, not here.

Additions:
- Record now, in the declaration, the pilot's tertile signature:

  | `weight_log_rmse_3` tertile | SE ratio | Wald coverage |
  | --- | --- | --- |
  | low | 0.993 | 0.939 |
  | middle | 0.986 | 0.938 |
  | high | 0.949 | 0.926 |

  The shortfall is already concentrated where the nuisance error is largest, which is the expected cause the route names.
- Name the owner row's content (a mechanism-aware variance for learned three-node regimens) and say that G66 keeps `point`.
- "Ratio interval below 0.93" (plan:658) should read "lower end below 0.93".

### 7. The likely green outcome is anti-conservative by a measurable amount, and the registration must say so (should-fix)

At the pilot ratio, the run's 99% interval is expected near 0.954 to 0.996: inside the band but wholly below 1. The guide's band rule passes it (the anti-conservative side keeps the full band test), so the cell will read green. If the limits or the evidence page then say "calibrated with adaptive nuisances", the row would overclaim.

Remedy: the registration text (plan:668-673) should require G66's limits and the method-evidence page to state each of these, all as information and with no learner reaching a key (nuisance standard 2 and 4):
- the measured SE ratio and its interval;
- the reported-interval coverage against Wald coverage (pilot 0.944 against 0.934);
- that the g and c sieve classes contained the law's mechanisms;
- that the node-3 targeting regression was an additive approximation;
- the nuisance errors against the parametric reference.

The page must not present the sieves as validated learners.

### 8. Can the study fail for a real defect? (minor)

- The gated legs can fail: the controls are rejected with probability above 0.999, and the ratio leg sits close to its edge.
- The primary's SE sanity band (0.80, 1.20) cannot fail at 0.975, as in the parent. It is harmless but adds nothing.
- An adaptive-path defect that leaves the interval intact would not be caught: for example, in-fold rather than out-of-fold mechanism predictions, which barely matter for a near-parametric sieve. That is acceptable, because the parent's fold-locality cell and the weight-error mutation test (`test_the_nuisance_error_reads_the_fits_own_weights`) cover the mechanics.
- No change is required beyond findings 1 and 7, which keep the claim as narrow as the evidence.

## Remediation table

| # | severity | change |
| --- | --- | --- |
| 1 | should-fix | Plan "Why" and rate text, limits and evidence page: g and c sieve classes contain the law's mechanisms; error 1.7 to 1.9 times parametric. Optional follow-up with a non-likelihood g learner. |
| 2 | should-fix | Per-nuisance rate statement; targeting regressions named as approximations (node 3 inconsistent); docstring fixed. |
| 3 | minor | Pin the parametric weight-error reference; optional Q-side error. |
| 4 | minor | Fine-scan test on an adaptive fold sequence; L4 sieve mutation; docstring and dead `config_context`. |
| 5 | minor | State that the designed red chance (0.049) is all low-side. |
| 6 | minor | Record the tertile signature, the owner-row content and "G66 keeps point"; wording "lower end below 0.93". |
| 7 | should-fix | Registration narrates the expected below-1 ratio, both coverages and the learner facts as information. |
| 8 | minor | None beyond 1 and 7. |

None of these changes a count, a seed, the law or a gate, so the sizing stands as pinned. Findings
1, 2, 6 and 7 are declaration text and must land before the run. Finding 4 is test code.

**Overall verdict: remediate.**

## Remediation (plan rev 10, same day)

| # | change |
| --- | --- |
| 1 | Section 5b's "Why" now names the Cor 3 projection argument, and a new paragraph, "What the arm tests, and what it does not", says the sieve classes contain the law's g and c, records the 1.6 to 1.9 times parametric error, says a non-likelihood learner is not measured, and makes that a follow-up outside the row. |
| 2 | "Rates, per nuisance" replaces the single rate claim: near-parametric for g, c and the Q-learning node-3 strata; about m^-3/10 on the kinked Q-learning node-1 and node-2 targets; the estimator's node-3 regression inconsistent and the node-1 and node-2 targeting regressions slow; coverage rests on g and c. `_Sieve`'s docstring says the same and no longer says B-spline. |
| 3 | Parametric reference pinned: 200 fits of section 5's learners under label 20271997 (`reference.py`, `reference.jsonl`): 0.024, 0.052, 0.077; the sieve's error is 1.64, 1.71 and 1.85 times it. The outcome side is stated as not reported. |
| 4 | Design tests `test_a_finer_scan_finds_the_same_breakpoints_and_value` (40,001-point scan on an adaptive fold sequence) and `test_rule_l4_catches_a_sieve_with_another_knot_rule` (the node-1 and node-2 sieve at rate 0.25 must raise `HarnessMismatch`). The dead `config_context` is gone. |
| 5 | The sizing paragraph gives the family product 0.950 (0.9496) and says the red chance, about 0.05, is all low-side. |
| 6 | The tertile signature (0.993, 0.986, 0.949) is recorded; the red route says G66 keeps `point` and names the owner row's content; "lower end below 0.93". |
| 7 | The registration paragraph requires the limits and the page to state the expected below-1 ratio, both coverages, the learner facts and the weight errors against the reference, and not to call the interval calibrated for adaptive learners in general. |
| 8 | None. |

Also changed after the review: the record seeds moved to 20272021 and 20272022, because 20272007
draws a seed of `learned-rule-optimal-value`'s pilot label 20269193 (caught by that study's design
test); the design test pins the refusal.

## Re-review (2026-11-30, plan rev 10 as remediated)

Scope: the remediation table above, the revised section 5b, the new design tests, `reference.{py,jsonl}`
and the seed move to 20272021. The design test passes in full: 26 tests in 112 s.

| # | resolved? | check |
| --- | --- | --- |
| 1 | yes | "What the arm tests, and what it does not" states the sieve class, the projection argument, the near-parametric error and the follow-up for a non-likelihood learner, and keeps the sieves out of any validation claim. |
| 2 | yes | "Rates, per nuisance" matches my reading. The estimator's node-3 regression is inconsistent, the node-1 and node-2 targeting regressions are slow, and coverage rests on g and c. The `_Sieve` docstring agrees and no longer says B-spline. |
| 3 | yes | `reference.jsonl` holds 200 rows, replicates 0 to 199. Recomputed medians: 0.0244, 0.0515, 0.0765. The pilot's medians are 1.639, 1.708 and 1.850 times these, as pinned. Label 20271997 is in `PILOT_LABELS`, so its seeds are checked against the declared ones. |
| 4 | yes | `test_a_finer_scan_finds_the_same_breakpoints_and_value` uses a scan ten times finer, compares breakpoints at 1e-12 and the value at 1e-12, and requires more than 10 breakpoints, so it cannot pass vacuously. `test_rule_l4_catches_a_sieve_with_another_knot_rule` first shows the harness accepts the fit, then raises under `rate=0.25`. Both pass. The `config_context` is gone, which changes no result. |
| 5 | yes | The family product 0.9496 and the about-0.05, all-low-side red chance are stated. |
| 6 | yes | The tertile signature is recorded, with Wald coverage 0.938, 0.938 and 0.926; my 0.9385, 0.9385 and 0.926 agree. G66 keeps `point`, the owner row's content is named, and the threshold now reads "lower end below 0.93". |
| 7 | yes | The registration paragraph requires the expected below-1 ratio, both coverages, the learner facts and the reference, and forbids "calibrated for adaptive learners in general". |

**Seeds:**
- 20272021 and 20272022 follow the declared rule.
- `test_the_first_seed_candidates_were_refused` checks that every odd candidate from 20272001 up to the seed is refused: nine for clashing with another X11 study's seeds, and 20272007 for drawing a seed of label 20269193 of `learned-rule-optimal-value`'s pilot, regenerated the way that study draws it.
- `RESAMPLING_SEED = SEED + 1` is pinned.
- No count changes, and the seed move cannot move any reading.

**New issues:** none that block. One information-only nit: a design-test fit emits the library's `SparseInfluenceWarning` (Kish 41). That is a diagnostic warning, not a solver warning, so it does not enter `solver_warnings`. No action is needed.

**Re-review verdict: clean.**
