# X94 part D2: reducing the stacked initial's remainder bias

Rev 2, 2026-12-03, adopting `plan-d2-review.md` (section 5). Evidence: S-d's 1,600-draw pilot.
Every bias is in units of JS's SD at 1,600 draws.

## 0. What the pilot already says

`JS - KS` is the remainder plus an empirical-process difference. In the review's exact form (m7),
`R2 = Σ_t P0[I_t δ_t (1/(π̂_{1:t-1} π_t) - 1/π̂_{1:t})]`, where `δ_t = Q*_t - Q_t`. Write
`H_t = 1/π̂_{1:t}` and `ρ_t = π̂_{1:t}/π_{1:t} - 1`.

1. **Predictive risk is not aligned with the remainder.** JS beats JS0 on Q RMSE at nodes 3-5
   yet has 8 times its bias (0.221 against 0.028); XS2 (worse candidate) has less (0.193).
2. **KS rules out only the empirical-process term.** Under KS, `R2 ≡ 0` for any initial. Whether
   the selection itself contributes is tested directly, by D3's fixed-`w` frontier and arm F.
3. **The g factor is large.** JI's `wratio` RMSE rises from 0.21 at node 1 to 0.38 at node 5.
4. **Paired differences from JS have small SDs** (`s_d`, in units of JS's SD): 0.05 to 0.06 for
   JSn, 0.07 to 0.14 for JS0, 0.12 to 0.14 for JI, 0.21 to 0.30 for KS.
5. **With a wrong S, a blend cannot do better than both candidates.** JSn's bias is 0.11 to 0.28,
   and a blend only interpolates between N's remainder and S's.

## 1. Candidates

| id | change | S-free | status |
| --- | --- | --- | --- |
| H-lin | node fluctuation `logit Q̃ + ε0 + ε1 log H_t`, loss weight `H_t` | yes | stage A |
| H2, H4 | one intercept per equal-count bin of `logit π̂_{1:t}`, J = 2 or 4 | yes | stage A; J = 8 only if H4 passes |
| ISO | per-node isotonic calibration of the network's g and censoring heads | yes | stage A |
| A1 | selection loss weighted by `H_t` | no | stage B, reporting |
| F, D3 | one weight per cell; fixed-`w` frontier | n/a | stage B, reporting |
| C, D, E, G, M | targeted-`Z*` selection; CV-TMLE selector; C-TMLE; Super Learner/NNLS; mechanism stack | no / n/a | dropped (finding 6) |

**H family: theory and its finite-sample cost.** Take any partition or basis `b` that contains the
constant. Solving `P_n[I_t H_t b (Z*_t - Q*_t)] = 0` keeps `P_n D* = 0`, and with `m_t` the
`H`-weighted projection of `ρ_t` on span(`b`),

`R2_t = +(P_n - P0)[I_t H_t m_t (Z*_t - Q*_t)] + P0[I_t H_t (ρ_t - m_t)(Q*_t - Q̄_t)]`.

The first term has mean zero to first order, so H turns the `m`-part of the bias into variance:
the node's effective IC is `I_t H_t (1 + m_t)(Z* - Q*) ≈ I_t/π_t (Z* - Q*)`, not `D*(ĝ)`, with
`‖m‖` up to 0.38. If π̂ overstates small π, the plug-in SE understates, and JS's conservative SE
(1.03 to 1.065) can turn anti-conservative; hence the SE floor (section 3). The second term, the within-stratum
covariance of `ρ` and the Q error, is the `Cov(g_0, D | g_n)` term `dr-tmle/theorem.md` ("A
data-adaptive mechanism") measured as first order, where the correction worsened the bias.

Monotonicity of g's error in π̂ is unshown, so stage A measures the removed bias directly. H-lin
adds one parameter per node, avoids small high-`H` bins and bound ties, and is exact for a g error
linear in `log π̂`. Bins add a bias of roughly
`J/√n_t` SD from estimating ε: up to about 0.16 at J = 4 and 0.33 at J = 8 at node 5 (about 600
followers). The paired KSH − KS reading measures it. Bins are equal-count and merge with a neighbour
without a root (`_root_exists`; likely at horizon nodes with 5-10% events) or below Kish size 30.
Tied π̂ stay in one bin. H plays, on the Q side, the role of Benkeser, Carone, van der Laan and
Gilbert's reduced regression on `g_n` (2017, Biometrika 104(4):863–880); the exact analogue is to
be verified (section 6).

**ISO.** Out-of-fold `ĝ_t` is mapped by an isotonic regression of `A_t` (and of `C_t`) on it among
the node's at-risk rows. The map is applied to the observed-pass and regimen-pass heads alike,
before `g_bounds`. It shrinks `ρ` itself, keeps the shipped targeting, and is a monotone (Donsker) map of fixed
predictions (L. van der Laan, Lin, Carone and Luedtke 2024; L. van der Laan, Luedtke and Carone
2024, arXiv:2411.02771; both to verify). Failure modes: per-node calibration does not calibrate
the cumulative product, and the level-set term is untouched.

**A1** stays as the S-dependent comparator (a Cauchy–Schwarz norm on `R2`; reading 1).

## 2. Cache and replay

`deep_ltmle_crossfit.shared_networks` already memoizes `fit_networks`. So:

- **Cache.** `--cache DIR` saves, per draw, the fold indices, every `JointPredictions` array **per
  ensemble member** (about 6 MB; it keeps the option of taking Q and g from disjoint members) and
  `law_q` with its noise.
- **Replay.** `replayed_networks(DIR, r)` patches `fit_networks` to return the cached tuples
  through a stub network that carries `members_`, which `network_errors` keys on. It asserts that
  the cached folds equal the regenerated ones.
- **Patches.** H patches `sequential._fluctuate_node` per bin. With unit weights, bins of
  `loss_weights` are bins of π̂, and H-lin reads `log H` as `log loss_weights`. ISO wraps the
  supplied factors.
- **Controls.** Replayed JS, JI, JS0, KS equal live fits, and H's null equals JS, to 1e-10.
- **Draws.** Stream `stream_seed(STUDY, "screen-d2", ...)`; ensemble only, about 11 CPU-min each.

## 3. Screen: stage A kill, stage B rules

**Monte Carlo SE at R draws** (in units of JS's SD): one arm unpaired, `1/√R`; paired Δ,
`s_d/√R`; `b_JS(1600)`, 0.025; the paired SE ratio (H against JS), about 0.02 at R = 200.

**Stage A: shard 1 alone (50 draws, about 9 CPU-h).**
- Check the replay controls on its first draw.
- Diagnostics, not gates: the exact `R2` per node for JS, JI and JS0, whose mean must match `JS - KS`
  (m7); and D4, the per-node `H`-weighted correlation of each candidate's Q error with `ρ`, which
  tests whether N's error is aligned with its own `ρ` and S's is not.
- **Kill rule:** a candidate continues only if the paired `Δ(cand - JS) ≤ -0.03` at both ate_t5
  and risk_always_t5. At `s_d = 0.30` the SE is 0.042. A candidate that halves the bias (true Δ
  -0.11 and -0.09) passes with probability about 0.9. A null candidate passes with probability
  about 0.15.
- If nothing passes, register as measured (section 4) after 9 CPU-h, not 37.

**Stage B: extend to R = 200 (about 28 CPU-h more).** Sizing: `SE(Δ̂) ≤ 0.021` at `s_d = 0.30`.
The arms are the survivors, each with its KS-paired and JSn-library versions; XH (the winner's
basis on a permuted π̂) as control; A1, F and D3 as reporting.

| rule (every target unless pooled) | estimate | SE at R = 200 | pass if H halves the bias |
| --- | --- | --- | --- |
| bias | `|b_JS(1600) + Δ̂| ≤ 0.15` (point threshold) | 0.033 | ≈ 0.85 (worst target, true 0.11: 0.89) |
| S-free | pooled over targets where JSn's bias ≥ 0.15 (ate_t3, ate_t5, risk_always_t5, risk_never_t5): sign-adjusted `Δ(JSn·cand − JSn) ≤ -0.07` (a third) | ≈ 0.02 | ≈ 0.95 |
| SE floor | JS's 1,600-draw SE ratio × the paired ratio: ≥ 0.97 pooled over targets and ≥ 0.93 on each; pooled coverage ≥ 0.935 | 0.02 pooled | ≈ 0.93 if calibrated; a true 0.95 fails w.p. ≈ 0.84 |
| SE ceiling | paired SE-ratio increase over JS ≤ 0.05 | 0.02 | ≈ 0.99 |
| construction | `|Δ(KS·cand − KS)| ≤ 0.03` (with the true g, `m = 0`: isolates overfitting of the fluctuation) | ≈ 0.007 | ≈ 0.99 if no overfit |
| RMSE | paired RMSE ratio ≤ 1.05 | ≈ 0.01 | ≈ 0.99 |

Overall about 0.7 for an H that halves the bias (correlated rules, so the product is a floor); a
null candidate passes the bias rule w.p. about 0.02. Sanity: the screen's JS bias is within 2.5
unpaired SE (0.18) of `b_JS(1600)` per target; 0.075 is one SE and would fire on a third by chance.

**Tie-break, stated in advance:** S-free candidates first, then the smaller ate_t5 bias, then the
smaller RMSE. At equal standing, fewer parameters win (H-lin, ISO, H2, H4). If only A1 passes, it
is not shipped (it relies on S): the reading reports it and the row registers as measured.

## 4. Recommendation

**Run stage A on H-lin, H2, H4 and ISO. Ship the stage-B winner. Otherwise: no credible
improvement, register as measured.** My prior favours H-lin, then ISO: both have one parameter per
node or fixed complexity and are S-free. The fallback runs S-d's primary as declared and registers
JS's bias (0.22 at ate_t5) as a limit, with its conservative SE.

**Code (a separate PR after the screen).**
- H: modelled on `_fold_fluctuations` (one ε per partition cell); `LTMLE(fluctuation_strata=...)`,
  where `"linear"` means H-lin and an int means bins. `node_bounds`, `step_bound` and `stopping` are
  routed through each cell's solve. `plan.fold_average` is refused (bins × folds). The option is
  joint-path only. It is refused under `msm=`, policy nodes, competing risks and IPSI/SDR, each
  with its reason. The truncation replay recomputes the strata.
- ISO: `joint_mechanism="isotonic"`, which maps the supplied factors in `joint_fold_fits`.
- The stack record and `validate()` carry ε or the maps; the support key adds the option only.
- Tests: the null equals shipped bit for bit. A nonzero witness: an exact law with
  `ĝ = expit(0.6 logit g)` and a Q error along π̂, where the candidate removes the remainder and
  permuted strata (or a shuffled calibration map) do not. Dropping a bin breaks `P_n D* = 0`.
- Docs: `longitudinal-tmle.md` (derivation, variance warning, level-set case), `methods-learners.md`.

**S-d.** The winner replaces JS as gated arm (JS reports), with JI/JSn versions reporting, its KS
version gated, XH as control, the SE floor in the gates and the per-member cache on every draw. The
pilot reruns 400 fresh draws (about 87 CPU-h) after declaration, design tests and design review.

## 5. Review findings and resolutions

| # | finding | resolution |
| --- | --- | --- |
| 1 | sign; bias into variance; anti-conservative SE | sign fixed; effective-IC warning; SE floor (0.97 pooled, 0.93 each, coverage 0.935) |
| 2 | D1 wrong and late | D1 dropped; stage A kill on paired Δ ≤ −0.03 at 50 draws; leftover term named |
| 3 | rules unmeasurable at R = 200 | paired rules, point thresholds, pass probabilities, KS-paired construction, margin 0.05, pooled S-free rule, SD named |
| 4 | smooth H missing | H-lin and H2 added; J = 8 only after J = 4 |
| 5 | bins against n | equal-count bins, root/Kish merging, tie rule; KSH pairing measures ε bias |
| 6 | 25 arms, no tie-break | about 12 arms; order and A1-only case pre-stated |
| 7 | D2 is not R2 | exact `R2` diagnostic, checked against `JS - KS` |
| 8 | sharper mechanism; reading 2 overclaims | D4 added; reading 2 corrected; F and D3 kept |
| 9 | isotonic g and disjoint members missed | ISO in stage A; per-member cache |
| 10 | replay details | all four adopted (section 2, 4) |
| 11 | compositions | `fold_average` refused; bounds, step, stopping per cell; tie rule |
| 12 | JS sanity; M's g learner | 2.5-SE rule (reason given); M dropped |

## 6. To verify first-hand (paper-reading thread)

- Shirakawa et al., Theorem C.1.
- Benkeser et al. (2017): the Q-side equation; the IC with one nuisance inconsistent.
- van der Laan (2014), IJB 10(1):29–57.
- arXiv:2411.02771: the calibration condition, and `R_4`.
- L. van der Laan, Lin, Carone and Luedtke (2024), isotonic-calibrated IPW.
- The 2006 oracle inequality: `docs/references.md` cites van der Vaart, Dudoit and van der Laan.
- Whether a longitudinal Q-side DR equation is published (I know of none; ours is derived here).
