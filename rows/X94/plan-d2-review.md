# Review of plan-d2-draft (X94 part D2)

**Verdict: revise.** H is a valid TMLE asymptotically and its algebra is right. The screen needs three fixes before it spends 37 CPU-h: an early kill test, rules a 200-draw run can measure, and a lower SE bound.

## Major

**1. The IC is the EIF only in the limit; at n = 2,000, H turns bias into variance.** `P_n D* = 0` holds, because the bins partition the followers. For any bin function, `P0[I H b(Q̄ − Q*)] = −(P_n − P0)[I H b(Z* − Q*)]`, so

`R2_t = +(P_n − P0)[I H m (Z* − Q*)] + P0[I H (ρ − m)(Q* − Q̄)]`

The draft has the first sign flipped, and `m` is the H-weighted bin projection of `ρ`. The node's effective IC is therefore `I H (1 + m)(Z* − Q*) ≈ I/π (Z* − Q*)`, not `D*(ĝ)`. With `‖m‖` up to 0.38, the gap is not negligible.

Under the draft's own shrinkage hypothesis, π̂ overstates small π, so the true variance exceeds the plug-in. H can then make JS's conservative SE (ratio 1.03 to 1.065) anti-conservative. The rule "SE ratio ≤ JS + 0.02" would pass that. **Fix:** add a floor of SE ratio ≥ 0.97 or coverage ≥ 0.935.

**2. The kill rule (D1) uses the wrong metric and comes too late.**
- The leftover term is the within-bin covariance of ρ and the Q error. That is the same `Cov(g_0, D | g_n)` term that `dr-tmle/theorem.md` ("A data-adaptive mechanism") measured as first order, where the correction made the bias worse (+1.5 against +0.4 SD).
- The variance of ρ explained by the bins does not predict the share of bias removed. The removed part and the leftover can have opposite signs, and a shared trunk is where the leftover is largest.
- "g errors largely monotone in π̂" is asserted, not shown.
- Stage 1 reads a cache that costs the full 37 CPU-h, so its kill saves nothing.

**Fix:** run shard 1 alone (50 draws, about 9 CPU-h). Check the replay controls on its first draw. Run H itself on the shard, which takes seconds per draw on replay. Kill H unless the paired Δ(H − JS) at ate_t5 and risk_always_t5 is ≤ −0.03 SD.

**3. Several advance rules cannot be measured at R = 200.** Monte Carlo SE of the bias, in SD units:

| quantity | SE |
| --- | --- |
| one arm, unpaired | 0.071 |
| paired Δ, s_d 0.05 / 0.14 / 0.30 | 0.004 / 0.010 / 0.021 |
| `b_JS(1600)` | 0.025 |
| `b_JS(1600) + Δ̂`, s_d 0.30 | 0.033 |

H's s_d is probably KS-like (0.21 to 0.30), so the draft's SE ≤ 0.035 holds, but only just.
- An upper 90% bound of 0.18 requires a point estimate ≤ 0.138. At a true bias of 0.11, H passes one target with probability about 0.80. Six targets and four more rules leave a genuinely good H below even odds. **Fix:** this is a screen with a fresh pilot behind it, so set point thresholds for sensitivity. State the pass probability for an H that halves the bias, as S-d's gates do.
- "True-g within 0.03 SD of zero" is unpaired at SE 0.071. It passes with probability 0.33 when exact, and KS's own bias reaches 0.045. **Fix:** require |Δ(KSH − KS)| ≤ 0.03, paired. With the true g, m = 0, so this isolates the bias from overfitting the fluctuation (finding 5).
- "SE ratio ≤ JS + 0.02": the paired SE is about 0.015 to 0.02, so use a margin of 0.05.
- "Cuts JSn's bias by a third" means a cut of 0.037 measured with SE 0.02 at a target where JSn's bias is 0.11. Pool the targets where JSn's bias is at least 0.15.
- Name the SD that standardizes the bias: JS's at 1,600 draws.

**4. A smooth H is missing.** For a monotone g error, the case H is built for, the covariates {H, H·logit π̂_{1:t}} need one parameter per node. They avoid small high-H bins and ties at the `g_bounds` floor. Screen H-lin and J = 2, and screen J = 8 only if J = 4 passes.

**5. Bins against n.** J = 8 means 40 ε per cell and about 75 followers per bin at node 5. Heuristically, estimating ε adds a bias of order J/√n_t SD, at most about 0.16 at J = 4 and 0.33 at J = 8. That is comparable to the 0.15 target, and the KSH pairing measures it.
- A bin whose weighted mean of Z is 0 or 1 has no root (`_root_exists`), which is likely at horizon nodes with 5 to 10% events.
- Weighted-quantile bins can leave the high-H bin with very few rows.

**Fix:** use equal-count bins, and merge bins on root existence and Kish effective size rather than on a count of 50.

**6. About 25 arms and no tie-break** invite a winner's curse. Pre-state an order: S-free first, then ate_t5 bias, then RMSE. Also pre-state what happens if A1 passes and H fails.

## Minor

**7. D2 is not R2.** `law_q` is `Q_t`, not `Q̄_t(Q*_{t+1})`. Use the exact form `R2 = Σ_t P0[I_t δ_t (1/(π̂_{1:t−1} π_t) − 1/π̂_{1:t})]` with `δ_t = Q*_t − Q_t`. It needs only the true node-t factor, which the frame holds, and its sum should match JS − KS draw by draw.

**8. The diagnosis (question 2) is right, but the mechanism can be stated more sharply.** N's Q error is aligned with its own ρ, and S's is not. Add D4: the per-node correlation of each candidate's Q error with ρ.

Reading 2 overclaims. Under KS, R2 ≡ 0 for any Q̃, so KS rules out only the empirical-process term. D3's fixed-w frontier tests selection directly, so keep F. The rejections of E and G are sound, and A1 and D are norms, as the draft says.

**9. Two candidates are missed:**
- (a) Per-node isotonic calibration of the network's g heads on their out-of-fold predictions. It is S-free, shrinks ρ directly, and replays from the cache.
- (b) Q and g taken from disjoint ensemble members. Cache per-member predictions (about 6 MB per draw) so this stays possible.

**10. The replay is valid.** `deep_ltmle_crossfit.shared_networks` already memoizes `fit_networks`, so every pilot arm after the first is a replay. `file_fit` is inside the patched function. Remaining fixes:
- The stub needs `members_`, which `network_errors` keys on.
- Assert that the cached folds equal the regenerated ones.
- Patch `sequential._fluctuate_node` per bin instead of copying `_pooled_targeting`. With unit weights, bins of `loss_weights` are bins of π̂.
- Model the production code on `_fold_fluctuations`, which already solves one ε per partition cell.

**11. Compositions:**
- Refuse or define `plan.fold_average` (bins × folds).
- Route `node_bounds`, `step_bound` and `stopping` through each bin's solve.
- Ties at the bound need a bin-edge rule.
- Censoring, the stacked offset and the listed refusals are fine.

**12.** The screen's JS should match `b_JS(1600)` within 0.075. M needs a declared g learner.

## Literature to verify first-hand

- Shirakawa et al., Thm C.1
- Benkeser et al. 2017: which equation is the Q-side one, and the IC under one inconsistent nuisance
- van der Laan 2014 (IJB 10(1):29–57)
- arXiv:2411.02771: the calibration condition, and whether isotonic calibration avoids `R_4`
- van der Laan, Benkeser and Cai 2023, volume and pages
- The author order of the 2006 oracle inequality, where the draft and plan-d disagree
- *Targeted Learning*, ch. 27
- Ju et al. 2019, Rubin and van der Laan 2008, and Cao, Tsiatis and Davidian 2009, pages
- van der Laan, Lin, Carone and Luedtke 2024 (isotonic-calibrated IPW), for 9a
- Whether a longitudinal Q-side DR equation has been published

## Re-review (rev 2)

**Verdict: proceed to screen.** Fold in R1 and R2 below before the first shard starts; neither needs another review round.

**Findings 1 to 12: resolved.** The things I checked:
- **Finding 1.** The sign is fixed, the effective-IC warning is stated, and the SE floor is built soundly: JS's 1,600-draw ratio times the paired ratio, which has a paired SE of about 0.02.
- **Stage A numbers.** At s_d = 0.30 and R = 50 the SE is 0.042. A candidate that halves the bias passes Δ ≤ −0.03 with Φ(1.90) = 0.97 at ate_t5 and Φ(1.43) = 0.92 at risk_always_t5. A null candidate passes each target with Φ(−0.71) = 0.24, and both with about 0.06 to 0.24 depending on correlation. Both match the draft.
- **Stage B numbers.** The bias rule passes a halved bias with 0.89 at a true bias of 0.11, and passes a null (0.22) with 0.017. The S-free rule: a halved JSn bias is a cut of about 0.105 against the 0.07 threshold, giving 0.96. All correct.
- **The deviation on the JS sanity check is accepted.** My 0.075 was one SE of the difference, √(0.071² + 0.025²). 2.5 SE is the right size. The 1e-10 replay controls already guard code identity.

**R1 (major): ISO lacks a working construction check and control, and it has an own-row term.**
- Under declared true g, ISO changes nothing, so |Δ(KS·ISO − KS)| ≤ 0.03 is identically zero and checks nothing. XH (permuted π̂) does not apply to ISO.
- **Fix:** set ISO's construction arm to KS with the isotonic map applied to the declared true probabilities. That measures the map's overfitting on an already calibrated g. Set its control to a map fitted on shuffled `A_t`, as in the unit test.
- The map is fitted on all rows' `A_t`, so each row's calibrated `ĝ` depends on its own treatment. `theorem.md` measured this term as first order for an in-sample GBM. Isotonic maps are Donsker, but PAVA's end blocks are small exactly at small π, where the weights are large.
- **Fix:** cross-fit the map (fold k's map is fitted on the other folds' out-of-fold predictions), or impose a minimum block size, such as Kish size 30 to match the bins. State which.

**R2 (minor): H-lin under the ruled solver.** `_fluctuate_node_ruled`'s bounded step assumes one coefficient ("along sign(s)"). The screen runs the shipped path and is unaffected. The PR must either add a two-coefficient step or refuse `step_bound` and `iterate="best"` with H-lin. Also, "exact for a g error linear in log π̂" holds only to first order: `ρ = e^{−a} π̂^{1−b} − 1` is not linear in `log π̂`. Say "first-order exact".

**Minor:**
- **Draw reuse.** Stage B's 200 draws include stage A's 50, on which the survivors were selected. The optimism is under 0.01. State it, or read stage B on draws 51 to 200.
- **The exact-R2 diagnostic.**
  - `π_t` must be the node's treatment factor times its retention factor.
  - The targeted `Q*_t` comes from each step's value.
  - "Must match JS − KS" needs a tolerance, because the empirical-process difference is mean zero but not zero per draw. Make it a reading, or set 3 paired SE.
- **Continuing on noise.** With four candidates, the chance that at least one null passes stage A, and so triggers the 28 CPU-h extension, is about 0.2 to 0.45. Stage B then rejects a null with probability 0.98. That cost is acceptable; state it in section 3.
- **Section 6** repeats six entries (the oracle inequality's author order, *Targeted Learning* ch. 27, pages, isotonic IPW, the longitudinal Q-side equation). Deduplicate it. `docs/references.md` settles the author order as van der Vaart, Dudoit and van der Laan, so correct plan-d to match.
