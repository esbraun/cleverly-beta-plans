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
