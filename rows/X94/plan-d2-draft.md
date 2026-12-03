# X94 part D2 (draft): reducing the stacked initial's remainder bias

Draft, 2026-12-03. Code: cleverly-tmle `claude/project-thread-icanou`. Evidence: S-d's 1,600-draw
pilot (`sd-pilot-reading.md`).

## 0. What the pilot already says (free readings from the committed parts)

The bias is `JS - KS = R2 = Σ_t P0[I_t H_t ρ_t (Q*_t - Q̄_t)]` (per node, followers' measure):
`H_t = 1/π̂_{1:t}` (bounded cumulative weight), `ρ_t = π̂_{1:t}/π_{1:t} - 1` (relative weight error),
`Q̄_t = E[Z*_t | H_t]` (Shirakawa et al. Thm C.1; plan-d section 0). From the parts:

1. **Predictive risk is not aligned with the remainder.** JS beats JS0 on Q RMSE at nodes 3-5
   (ate_t5 node 5: 0.063 vs 0.088) with 8 times its bias (0.221 vs 0.028 SD); XS2 (weights forced
   to the *worse* candidate) has *less* ate_t5 bias (0.193). Norm-ranking selectors help by accident.
2. **Selection adaptivity is not the cause:** KS shares the selected weights and is unbiased.
3. **The g factor is large:** JI's `wratio` RMSE is 0.21 at node 1 rising to 0.38 at node 5.
4. **Paired comparisons are cheap.** Paired-difference SD from JS, in JS SDs: 0.05-0.06 (JSn),
   0.07-0.14 (JS0), 0.12-0.14 (JI), 0.21-0.30 (KS).
5. With a misspecified S (JSn) the bias is 0.11-0.28; a blend only interpolates between N's and
   S's remainders, so no `w`-selector beats both.

## 1. Candidates

| id | what it changes | targets | verdict before the screen |
| --- | --- | --- | --- |
| A1 | selection loss weighted by `H_t` | the Q factor of the Cauchy–Schwarz bound on `R2` | screen; relies on S |
| A2 | selection loss weighted by `H_t^2` | the IC variance (efficiency) | screen as A1's variant |
| C | select `w_t` against the targeted `Z*_t` | the regression the remainder is about | screen; small expected |
| D | select by cross-validated loss after targeting | Q error orthogonal to `H` | screen if cheap; low prior |
| E | C-TMLE penalized selection | bias via a reference estimate | rejected |
| F | one weight per cell, not per node | selection variance | rejected (reading 2); one free arm |
| G | Super Learner / NNLS with more candidates | predictive risk | rejected (reading 1) |
| **H** | **fluctuation solved within strata of `π̂_{1:t}`** | **the part of `R2` along functions of `π̂`** | **screen; S-free** |
| M | stack the mechanism with a user g learner | the g factor | reporting arm only |

**A1/A2, weighted selection loss.** `|R2_t| ≤ ‖(Q*_t - Q̄_t)√H_t‖ · ‖ρ_t√H_t‖` in the followers'
L2, so `H_t`-weighted BCE is the bound's Q factor, a counterfactual-measure risk (Sugiyama,
Krauledat and Müller 2007, JMLR 8:985–1005; Robins, Sued, Lei-Gomez and Rotnitzky 2007, Stat Sci
22(4):544–559). A2's `H^2` weight is empirical efficiency maximization (Rubin and van der Laan 2008,
IJB 4(1) Art. 5; Cao, Tsiatis and Davidian 2009, Biometrika 96(3):723–734). The van der Vaart, Dudoit and van der Laan (2006)
oracle inequality holds with constants in `max H`. Failure: still a norm (reading 1), loose under systematic errors, noisier at node 5, useless when
S is wrong. Cost: none (`stack_cell` takes the out-of-fold `π̂`); targeting unchanged.

**C.** `R2` concerns `Q̄_t(Q*_{t+1})`; the stack selects against the untargeted `Z̃_t`.
Interleaving selection into `_pooled_targeting`'s backward loop aligns them; the targeted step is
small, so the gain should be too.

**D** (CV-TMLE, Zheng and van der Laan 2011, Targeted Learning ch. 27): post-targeting loss drops
the error along `H_t`, but `R2`'s direction is `H_t ρ_t`; another norm. **E** (van der Laan and
Gruber 2010, IJB 6(1) Art. 17; Ju et al. 2019, SMMR 28(2):532–554): C-TMLE selects g given Q; its
penalty needs a bias reference `ψ̂(w) - ψ̂(w_0)` that is itself biased here, and Q-by-IC-variance is
A2. **F**: across-draw SD of `w_t` is 0.08-0.18, but reading 2 rules variance out as the cause.
**G** (van der Laan, Polley and Hubbard 2007, SAGMB 6(1) Art. 25): with two candidates it is the
current stack; more S candidates belong in the user's S; same misaligned loss.

**H, strata-calibrated fluctuation (the S-free candidate).** At node `t`, replace the single
weighted intercept fluctuation by `J` intercepts, one per weighted quantile bin of
`logit π̂_{1:t}` among node-`t` followers (bins disjoint, their indicators summing to 1). Each bin
solves `P_n[I_t H_t 1{bin j}(Z*_t - Q*_t)] = 0`. The sum is the shipped EIF equation, so `P_n D* = 0`
still holds and the IC is unchanged. Write `m_t = E[ρ_t | bin, follower]`; then

`R2_t = -(P_n - P0)[I_t H_t m_t (Z*_t - Q*_t)] + P0[I_t H_t (ρ_t - m_t)(Q*_t - Q̄_t)]`.

The first term is an empirical process with L2 norm `≤ C‖m_t‖ → 0`: `o_P(n^{-1/2})`, not a bias.
The second is bounded by `‖Q* - Q̄‖ · ‖ρ - m‖`, against `‖Q* - Q̄‖ · ‖ρ‖` today. So H removes the
remainder carried by the *calibration* error of the cumulative weight, whatever S is, on JI as well
as JS. Regularization shrinkage (shared trunk, averaged logits) makes g errors largely monotone in
`π̂`, the case H removes. H is the Q-side analogue of the extra equation of Benkeser, Carone, van der
Laan and Gilbert (2017, Biometrika 104(4):863–880; van der Laan 2014, IJB 10(1):29–57), with a fixed
bin sieve instead of a fitted `Q_r`, which avoids the term the repo's GBM probe found first order
(`dr-tmle/theorem.md`, "A data-adaptive mechanism"). It is undersmoothing in spirit (van der Laan,
Benkeser and Cai 2023, IJB 19(1):261–289: solve the scores the remainder needs) and resembles
calibrating Q against the Riesz representer (L. van der Laan, Luedtke and Carone 2024,
arXiv:2411.02771). **Verify (paper-reading thread):** that paper's calibration condition, the
undersmoothing paper's volume and pages, and whether a published iterated-mean version of the
Q-side equation exists (I know of none; the derivation is ours). Failure modes: level-set-breaking g
error (`π_0` not a function of `π̂`) is untouched, the residual case `theorem.md` documents; small
high-`H` bins add variance (about 150 followers per bin at node 5, `J = 4`); bin edges are a
finite-dimensional all-rows choice like `ŵ` (plan-d section 4's argument). Cost: `J` 1-D solves.

**M.** Blending the network's g heads with a user g learner shrinks `ρ` directly, but relies on
that learner (probably near-correct on this law, as poly2 is) and touches the projection SE term.

Out of scope: SDR (refuses `joint_learner`) and variance corrections.

## 2. Offline screen: cache once, replay every candidate

**The parts are insufficient** (no predictions). But nothing downstream of `joint.fit_networks`
reads the trained networks except diagnostics and `keep_learners`, so:

- **Cache.** `--cache DIR` in `deep_ltmle_stack_pilot.py` saves per draw the ensemble's
  `fit_networks` output (fold indices, every `JointPredictions` array, float64 `.npz`) and `law_q`
  with its noise: about 1.2 MB. The frame regenerates from its seed.
- **Replay.** A context `replayed_networks(DIR, r)` patches `fit_networks` to return the cached
  tuples with a stub network (`training_record=None`, no members). Every arm then runs through
  production `LTMLE.fit` in seconds. A1, A2, F wrap `stack_cell` (as XS1-XS3 do); C, D, H use a
  per-node hook in a harness-local copy of `sequential._pooled_targeting`. Controls: replayed JS, JI, JS0 and KS equal the live fits of the
  same draw to 1e-10, and H at `J = 1` equals JS to 1e-10 (null hook).
- **Draws.** A new stream `stream_seed(STUDY, "screen-d2", ...)`, disjoint from the pilot and
  primary streams (seed hygiene as plan-d section 5). Only the ensemble is trained (J is skipped):
  about 11 CPU-min per draw. **R = 200, about 37 CPU-h**, run as four shards of 50 with `--chunk 4`.
  By reading 4, differences from JS are measured to 0.01-0.02 SD; a candidate's bias is
  `b_JS(1,600) + Δ̂(200)`, SE ≤ 0.035.

**Stage 1 (minutes, from the cache, before any candidate is run).**
- D1: per node and regimen, the share of the variance of `ρ_t` among followers that is explained by
  `J`-bin means of `π̂_{1:t}` (`J = 4, 8`). This predicts H's ceiling.
- D2: `P_n[I_t H_t ρ_t (Q̃_t - law_q_t)]` per node for JS, JI, JS0: the bias by node.
- D3, the frontier: fixed `w ≡ c` for `c ∈ {0, .25, .5, .75, 1}`, under poly2 and poly2prev, each
  with the network g and the true g. The minimum over `c` of poly2prev's bias is the best any
  `w`-selector can do when S is not the law's form.

**Stage 2 arms** (each with network g and true g): A1, A2, C, D, F; H at `J ∈ {4, 8}` on JS, JI and
JSn's S; H + A1; M; XH (H with bins on a permuted `π̂`, a control that must lose H's gain).

**Pre-stated rule.** Advance if, on all six targets: bias ≤ 0.15 SD (upper 90% bound ≤ 0.18);
the JSn-library version cuts JSn's bias by a third or more (S-free); SE ratio ≤ JS's + 0.02; RMSE
≤ 1.05 × JS's; true-g version within 0.03 SD of zero (construction check). Kill rules: D1 under 30% at nodes 3-5 drops H before
stage 2; a D3 poly2prev minimum above 0.15 makes every `w`-selector (A, C, D, F) report-only.

## 3. Recommendation

**Candidate H, gated by the screen; fallback "no credible improvement: register as measured".**
H alone is independent of S (reading 5) and acts on the product's direction, where readings 1-3
put the bias. A1 is runner-up but can at best rediscover JS0 and fails with a wrong S. If H fails the rule, run
S-d's primary as declared and register JS's measured bias (0.22 SD at ate_t5) as a limit, with the
conservative SE.

**Code changes if H passes** (cleverly-tmle; a separate PR after the screen):
- `sequential._pooled_targeting`: an optional `strata: int | None`. Weighted quantile bins of
  `logit cumulative[:, t-1]` over node-`t` followers. Bins with fewer than 50 followers merge with
  a neighbour. One existing 1-D solve per bin. Score rows report the summed node score and the
  largest bin score.
- `LTMLE(fluctuation_strata=None)`: validated `int ≥ 2`. Accepted only with `joint_learner` (until
  a study covers the shipped recursion). Refused, with the reason, under `msm=`, policy nodes,
  competing risks and IPSI/SDR. The truncation replay recomputes bins. The stack record and
  `validate()` gain bin edges and per-bin `ε`. Support key adds `("fluctuation_strata", True)` only.
- Tests: `J = 1` equals shipped bit for bit; per-bin scores solved; nonzero witness: an exact law
  with `ĝ = expit(0.6 logit g)` and a Q error along `π̂`, where H removes the remainder and
  permuted bins do not; dropping a bin breaks `P_n D* = 0`.
- Docs: `longitudinal-tmle.md` (derivation, failure case), `methods-learners.md`, `docs_map.py`.

**S-d changes.** Gated arm JSH (= JS + `fluctuation_strata=4`); JS demoted to reporting; JIH
(S-free evidence), JSnH and M as reporting; KSH gated (H's targeting with a known mechanism); XH
control paired against JSH. Every draw writes the prediction cache, so later arms need no networks.
The pilot reruns from 400 draws on a fresh stream (about 87 CPU-h with J) after updated
declaration, design tests and a design review.
