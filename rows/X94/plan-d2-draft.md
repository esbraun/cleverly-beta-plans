# X94 part D2: reducing the stacked initial's remainder bias

Rev 2.1, 2026-12-03. It adopts `plan-d2-review.md`: the review (section 6) and the re-review, whose
verdict was "proceed to screen" (section 7). It also folds in the first-hand source reading
`sources-d2.md` section 5 (section 7). Evidence: S-d's 1,600-draw pilot. Every bias is in
units of JS's SD at 1,600 draws.

## 0. What the pilot already says

`JS - KS` is the remainder plus an empirical-process difference. The exact remainder is
`R2 = Σ_t P0[I_t δ_t (1/(π̂_{1:t-1} π_t) - 1/π̂_{1:t})]`, with `δ_t = Q*_t - Q_t` and `π_t` the
node's true treatment factor times its true retention factor. Write `H_t = 1/π̂_{1:t}` and
`ρ_t = π̂_{1:t}/π_{1:t} - 1`.

1. **Predictive risk is not aligned with the remainder.** At nodes 3 to 5, JS beats JS0 on Q RMSE,
   yet its bias is 8 times larger (0.221 against 0.028). XS2, which takes the worse candidate,
   has less bias than JS (0.193).
2. **KS rules out only the empirical-process term**: under KS, `R2 ≡ 0`. D3 and arm F test the
   selection itself.
3. **The g factor is large.** JI's `wratio` RMSE is 0.21 at node 1 and 0.38 at node 5.
4. **Paired differences from JS have small SDs** (`s_d`): 0.05 to 0.06 for JSn, 0.07 to 0.14 for
   JS0, 0.12 to 0.14 for JI, 0.21 to 0.30 for KS.
5. **No blend helps when S is wrong.** JSn's bias is 0.11 to 0.28, and a blend only interpolates
   between two remainders.

## 1. Candidates

| id | change | S-free | status |
| --- | --- | --- | --- |
| H-lin | node fluctuation `logit Q̃ + ε0 + ε1 log H_t`, loss weight `H_t` | yes | stage A |
| H2, H4 | one intercept per equal-count bin of `logit π̂_{1:t}` | yes | stage A; J = 8 only if H4 passes |
| ISO | per-node isotonic calibration of the network's g and censoring heads, **cross-fitted** | yes | stage A |
| A1 | selection loss weighted by `H_t` | no | stage B, reporting |
| F, D3 | one weight per cell; the fixed-`w` frontier | n/a | stage B, reporting |
| C, D, E, G, M | other selectors; the mechanism stack | | dropped |

### H family

Take a basis `b` that contains the constant. Solving `P_n[I_t H_t b (Z*_t - Q*_t)] = 0` keeps
`P_n D* = 0`. With `m_t` the `H`-weighted projection of `ρ_t` on span(`b`) (a bin mean, for bins),
the decomposition is (sign checked in `sources-d2.md` 5.1):

`R2_t = +(P_n - P0)[I_t H_t m_t (Z*_t - Q*_t)] + P0[I_t H_t (ρ_t - m_t)(Q*_t - Q̄_t)]`

**What a fixed basis removes (sources 5.3).** With J fixed, H removes only the **bin-average**
calibration error of the cumulative weight. The variation of `E[ρ | π̂]` inside a bin stays in
`ρ - m`. "Removes the calibration error" holds only as J grows with enough followers per bin.

**The first term is a linear term missing from the IC unless `‖m_t‖ → 0`.** That happens when π̂
is calibrated in bins in the limit, as it is for a consistent π̂. Otherwise the term is mean zero and
of order `n^{-1/2}`. It is not bias, but the reported IC `D*(ĝ)` leaves it out. Its effective
counterpart is `I_t H_t (1 + m_t)(Z* - Q*)`, and `‖m‖` reaches 0.38 here. The plug-in SE can then
err either way. At n = 2,000, `m_t` does not vanish in practice, so the screen has to catch this:
- The SE floor (0.97 pooled, 0.93 per target) and pooled coverage ≥ 0.935 catch an understated SE.
- The SE ceiling (a paired increase of at most 0.05) catches an overstated one.
- An **IC-gap reading** computes `m_t` exactly per draw from the frame's true probabilities. It
  reports the variance of `Σ_t I_t H_t m_t (Z* - Q*)` and its covariance with `D*`, so that a pass
  or failure of the floor can be traced to this term. This is a reading, not a gate.
- A production estimator of `m_t` needs no true g: the `H`-weighted follower mass of each bin
  against the at-risk mass estimates `E[π_0/π̂ | bin]`. That is the project's own derivation, so it
  is left to the PR and is not used by the screen.

**The leftover, stated plainly (sources 5.2).** H projects the weight error on π̂, not on the
outcome regression. When g's error is not a function of π̂ and the Q error is correlated with what
is left over, the second term `P0[I_t H_t (ρ_t - E[ρ_t | π̂])(Q*_t - Q̄_t)]` stays **of the order
of the Q error**. H then removes nothing of it. This is the level-set case `dr-tmle/theorem.md`
("A data-adaptive mechanism") measured as first order, and it is why stage A measures the removed
bias directly. Bins crossed with the outcome fit would come nearer to van der Laan's `g^r`, which
conditions on (Q, g). They are not screened here and are a possible later variant.

**Relation to the literature.** H adds to the Q fluctuation a bin sieve in π̂. Its scores play the
role of the Q-side extra equation of van der Laan (2014, IJB 10(1):29–57, Theorem 3 and p. 40) and
Benkeser, Carone, van der Laan and Gilbert (2017, Biometrika 104(4):863–880; reduced regressions eq.
(3), p. 869; univariate construction and Theorem 1, p. 870). In H the weight error is projected on
π̂ rather than on the outcome regression. Those papers condition the reduced treatment regression on
Q (Benkeser) or on (Q, g) (van der Laan), and their second-order conditions control exactly the
step that H's conditioning lacks.

The undersmoothing link (van der Laan, Benkeser and Cai 2023, IJB 19(1):261–289) is narrow. H's
span can express `a/π_0` only if π_0 is a function of π̂ and the bins refine. No theorem covers a
fixed J, a non-HAL fit or iterated means. No published iterated-mean version of H was found
(sources section 4), so its remainder argument, witness and study are the project's own.

**H-lin** avoids small high-`H` bins and ties at the bound. It is first-order exact for a
calibration error of the form `π_0 = e^{a} π̂^{b}`. The full error `ρ = e^{-a} π̂^{1-b} - 1` is not
linear in `log π̂`.

**Bins** add about `J/√n_t` SD of bias, which the paired construction arm measures. They are
equal-count. A bin merges with its neighbour when it has no root (`_root_exists`) or a Kish size
below 30. Tied π̂ stay in one bin.

### ISO

ISO maps the out-of-fold `ĝ_t` (and the retention head) by an isotonic regression of `A_t` (or of
`C_t`) among the node's at-risk rows.
- **Cross-fitted (R1).** Fold `k`'s map is fitted on the other folds' rows, so no row's calibrated
  `ĝ` reads its own treatment. This removes the own-row term `theorem.md` measured.
- PAVA end blocks are merged up to a Kish size of 30, to match the bins.
- The map applies to the observed-pass and regimen-pass heads alike, before `g_bounds`.
- The targeting stays as shipped, and the reported IC is the shipped `D*` at the calibrated g.
  ISO shrinks `ρ` directly (isotonic-calibrated IPW: L. van der Laan, Lin, Carone and Luedtke 2024,
  not yet read first-hand).

Failure modes: per-node calibration does not calibrate the cumulative product, and the level-set
term is untouched.

## 2. Arms and controls by candidate

| candidate | construction arm (paired with KS) | negative control |
| --- | --- | --- |
| H-lin, H2, H4 | KS with H: true g, so `m = 0`; this isolates overfitting of ε | XH: the basis on a permuted π̂ |
| ISO | **KS-ISO: KS with the cross-fitted map applied to the declared true probabilities**, which measures the map's overfitting on an already calibrated g (R1) | **ISO-shuf: maps fitted on `A_t` shuffled within each node's at-risk rows**, which must shift the estimate away from ISO (R1) |

Each candidate also runs with the JSn library (the S-free rule).

## 3. Screen rules

**Monte Carlo SE** (in units of JS's SD):
- one arm, unpaired: `1/√R`
- a paired Δ: `s_d/√R`
- `b_JS(1600)`: 0.025
- the paired SE ratio: about 0.02 at R = 200

**Stage A: draws 0 to 49 (about 9 CPU-h).**
- The replay controls (section 4) run on draw 0.
- Readings, not gates:
  - the exact `R2` per node for JS, JI and JS0, with `Q*_t` taken from each targeted step's value.
    Its mean must agree with `mean(JS - KS)` within 3 paired SE.
  - D4: the per-node `H`-weighted correlation of each candidate's Q error with `ρ`.
  - The IC-gap reading for the H arms (section 1).
- **Kill rule.** A candidate continues only if the paired `Δ(cand - JS) ≤ -0.03` at both ate_t5 and
  risk_always_t5. The SE is 0.042.
  - A candidate that halves the bias passes with probability about 0.9.
  - A null candidate passes with probability 0.06 to 0.24.
  - With four candidates, the chance that some null passes is 0.2 to 0.45. That null then costs the
    28 CPU-h extension, and stage B rejects it with probability 0.98. This cost is accepted.
- If no candidate passes, the row is registered as measured.

**Stage B: draws 50 to 199 (about 28 CPU-h).** The rules read draws 50 to 199 only, so no decision
reuses the draws the survivors were selected on (minor: draw reuse). All 200 draws are reported as a
reading. The paired SE at `s_d = 0.30` is 0.0245.

| rule (every target unless pooled) | estimate | SE | pass if H halves the bias |
| --- | --- | --- | --- |
| bias | `|b_JS(1600) + Δ̂| ≤ 0.15` | 0.035 | ≈ 0.87 (worst target) |
| S-free | pooled over ate_t3, ate_t5, risk_always_t5, risk_never_t5 (JSn bias ≥ 0.15): sign-adjusted `Δ(JSn·cand − JSn) ≤ −0.07` | ≈ 0.023 | ≈ 0.95 |
| SE floor | JS's 1,600-draw SE ratio × the paired ratio: ≥ 0.97 pooled and ≥ 0.93 on each target; pooled coverage ≥ 0.935 | 0.02 | ≈ 0.92 |
| SE ceiling | paired SE-ratio increase ≤ 0.05 | 0.02 | ≈ 0.99 |
| construction | `|Δ(construction arm − KS)| ≤ 0.03`, section 2 | ≈ 0.008 | ≈ 0.99 |
| control | the negative control shifts the estimate from the candidate by more than 3 paired SE at ate_t5 | | ≈ 0.95 |
| RMSE | paired RMSE ratio ≤ 1.05 | ≈ 0.01 | ≈ 0.99 |

Overall pass probability for an H that halves the bias: about 0.65. A null passes the bias rule with
probability 0.02.

JS sanity: the screen's JS must lie within 2.5 unpaired SE of `b_JS(1600)` on every target.

Tie-break, in order: S-free candidates first, then the smaller ate_t5 bias, then the smaller RMSE,
then fewer parameters (H-lin, ISO, H2, H4). If only A1 passes, it is reported but not shipped.

## 4. Screen implementation

Everything below is harness code on a branch of cleverly-tmle. **Nothing changes in `src/` for the
screen.**

**New module `tests/studies/deep_ltmle_stack_screen.py`** (exploration; it is not in
`STUDY.modules`). Its functions:

| function | does |
| --- | --- |
| `screen_seed(r)`, `screen_fit_seed(r)` | `stream_seed(study.STUDY, "screen-d2", "sample" / "fit", r)` |
| `cache_draw(r, cache_dir)` | samples the frame and fits JI, JS, JS0 and KS live under `base.shared_networks()` with `capture_members` active; writes the `.npz` below and `live-r{r:06d}.json` (estimates, SEs, per-node readings); skips a draw whose `.npz` exists; writes to a temporary file and renames it |
| `capture_members()` | context wrapping `joint_module.fit_networks`. After the original returns, it rebuilds `tokens, followers, arms` with `joint_module.panel_tokens` and `_plan_inputs`. For each fold network it predicts member 0 through `copy.copy(net)` with `members_ = ()`, and each `net.members_[j]`, with `predict_panel(tokens.subset(test), arms[:, test], horizons)`. It asserts that `expit(mean(member logits))` equals the stored ensemble prediction to 1e-12 |
| `replayed_networks(npz)` | context patching `joint_module.fit_networks`. It recomputes `base.network_key(...)` for the call, asserts that it equals the cached digest (folds, tokens, followers, arms, horizons, weights, learner parameters and seed), and returns `[(train, test, _Stub, JointPredictions(ensemble arrays))]`. `_Stub` has `training_record=None` and `members_` of length 4, so `network_errors` keys it `"ensemble"` |
| `strata_fluctuation(kind)` | context patching `sequential._fluctuate_node` with a dispatcher modelled on `_fold_fluctuations`. It builds strata from `log loss_weights` on `fitted_on` rows (unit weights here). For bins, it calls the original once per stratum and stitches the rows and the per-stratum `epsilon`. For `"linear"`, it runs a harness Newton on the two columns (1, `log H`) and returns a `Fluctuation` with a two-entry `epsilon` |
| `isotonic_mechanism(folds, shuffle=False)` | context wrapping `joint_module._treatment_factors` and `_censoring_factors`. Per node and fold it fits `sklearn.isotonic.IsotonicRegression(out_of_bounds="clip")` on the other folds' at-risk rows, merges end blocks to Kish size 30, and maps both passes |
| `true_g_isotonic(frame, folds)` | the same map applied to `frame[TRUE_G]` and `frame[RETENTION]` before they are declared (KS-ISO) |
| `exact_r2(result, frame, law)` | the section 0 formula, per node and target |
| `ic_gap(result, frame)` | for the H arms: the exact `m_t` from the true probabilities, the variance of `Σ_t I_t H_t m_t (Z* - Q*)` and its covariance with `D*` (section 1) |
| `replay_draw(r, cache_dir, stage)` | every arm of the stage, under `replayed_networks`, as rows in the pilot's column layout, plus `r2_n<t>` and `d4_n<t>` |
| `read(rows, stage)` | the stage A kill readings or the stage B rule table, as JSON |
| `main` | the subcommands `cache`, `replay` and `read`; `--start`, `--draws`, `--jobs` (across draws), `--cache`, `--out` |

**Cache format.** One file per draw, `draw-r{r:06d}.npz` (`np.savez_compressed`), 4 to 7 MB:
- `meta`: a JSON string with the replicate, both seeds, `n`, the `network_key` digest, the
  cleverly commit, the torch version, `n_folds` and `n_members`.
- `assignment` (n,), int8.
- For fold `k` and set `s ∈ {ens, m0, …, m4}`: `q_observed_k{k}_{s}` and `q_regimen_k{k}_{s}`
  (R, K, n_k, T); `treatment_…` and `censoring_…` (n_k, T); `treatment_regimen_…` and
  `censoring_regimen_…` (R, n_k, T). All are float64.
- `law_q` and `law_noise`, (R, K, n, T).

The files are not committed. The runner keeps them and hands them over as a tarball (about 1 GB at
200 draws). The rows and readings are committed in the plans repo under `rows/X94/screen-d2/`.

**Controls before any reading:**
- Replayed JS, JI, JS0 and KS equal `live-r*.json` to 1e-10.
- `strata_fluctuation` with J = 1, and `"linear"` with ε1 fixed at 0, equal JS to 1e-10.
- The member-average check above.

`tests/unit/test_deep_ltmle_stack_screen.py` runs all three at n = 300 with a two-member,
two-epoch network. It joins the 3.13 tier in `tests/tiers.py`, and `tests/docs_map.py` gains the
module if its area rule requires it.

**Stage A command** (one VM, from the branch, after `uv sync --extra dev --extra torch`):

```
.venv/bin/python -m tests.studies.deep_ltmle_stack_screen cache \
    --start 0 --draws 50 --jobs $(nproc --all) --cache /var/tmp/sd2-cache \
    > /tmp/sd2-cache.log 2>&1
.venv/bin/python -m tests.studies.deep_ltmle_stack_screen replay --stage A \
    --start 0 --draws 50 --jobs $(nproc --all) --cache /var/tmp/sd2-cache \
    --out /var/tmp/sd2-rows/stageA
.venv/bin/python -m tests.studies.deep_ltmle_stack_screen read --stage A \
    --out /var/tmp/sd2-rows/stageA > stageA-reading.json
```

The `cache` step is resumable draw by draw, which matters given the VM restarts. Stage B runs the
same three commands with `--start 50 --draws 150` and `--stage B`.

## 5. Recommendation and the production PR

Run stage A on H-lin, H2, H4 and ISO, and ship the winner of stage B. If nothing passes, there is no
credible improvement: run S-d's primary as declared, and register JS's bias (0.22 at ate_t5) as a
limit.

**src changes if H wins:**
- `sequential._strata_fluctuations`, modelled on `_fold_fluctuations`.
- `LTMLE(fluctuation_strata="linear" | int)`, with `node_bounds`, `step_bound` and `stopping` routed
  per stratum.
- **H-lin (R2):** `_fluctuate_node_ruled`'s bounded step assumes one coefficient. The PR either
  adds a two-coefficient step (bound the step's norm along the Newton direction) or refuses
  `step_bound` and `iterate="best"` with `"linear"`, each with its reason.
- Refusals: `plan.fold_average`; joint path only; `msm=`, policy nodes, competing risks, IPSI/SDR.
  The truncation replay recomputes the strata.

**src changes if ISO wins:**
- `LTMLE(joint_mechanism="isotonic")`: cross-fitted maps in `joint_fold_fits` before
  `_treatment_factors`, with the same Kish rule.

**Either way:**
- The stack record and `validate()` carry ε or the maps. The support key gains the option only.
- Tests: the null equals the shipped estimator bit for bit. A nonzero witness: an exact law with
  `ĝ = expit(0.6 logit g)` and a Q error along π̂. The candidate removes the remainder; permuted
  strata or a shuffled-`A` map do not. Dropping a bin breaks `P_n D* = 0`.
- Docs: `longitudinal-tmle.md` (the derivation, the variance warning, the level-set case) and
  `methods-learners.md`.

**S-d.** The winner becomes the gated arm and JS becomes reporting. Section 2's construction arm is
gated, and its control is a control arm. The SE floor joins the gates, and every draw writes the
cache. The pilot reruns 400 fresh draws (about 87 CPU-h) after the declaration is updated, the
design tests pass and a design review is done.

## 6. Review findings (rev 2) and resolutions

| # | finding | resolution |
| --- | --- | --- |
| 1 | sign; bias becomes variance; anti-conservative SE | sign fixed; effective-IC warning; SE floor |
| 2 | D1 is wrong and comes too late | stage A kill on the paired Δ at 50 draws |
| 3 | rules not measurable | paired rules, point thresholds, pass probabilities, SD named |
| 4 | no smooth H | H-lin and H2 added; J = 8 only after J = 4 |
| 5 | bins against n | equal-count bins, root and Kish merging, tie rule |
| 6 | too many arms, no tie-break | about 12 arms; order stated in advance |
| 7 | D2 is not R2 | exact `R2` reading |
| 8 | the mechanism; reading 2 | D4 added; reading 2 corrected; F and D3 kept |
| 9 | ISO and disjoint members | ISO added; per-member cache |
| 10 | replay details | section 4 |
| 11 | compositions | `fold_average` refused; per-stratum routing |
| 12 | JS sanity; M | 2.5-SE rule; M dropped |

## 7. Re-review (rev 2) and resolutions

| item | resolution |
| --- | --- |
| R1: ISO's construction check is identically zero, it has no control, and it has an own-row term | KS-ISO (map on the true probabilities) and ISO-shuf (shuffled `A_t`) in section 2; maps cross-fitted, with end blocks merged to Kish size 30 |
| R2: H-lin under the ruled solver; "exact" | two-coefficient step or refusal in section 5; "first-order exact" |
| draw reuse | stage B rules read draws 50 to 199 |
| exact-R2 check | `π_t` = treatment × retention factor; `Q*_t` from step values; agreement within 3 paired SE |
| continuing on noise | the probability and the accepted cost are stated in section 3 |
| source reading (`sources-d2.md` section 5) | (a) the first term's sign is `+` (section 1); (b) the leftover is of the order of the Q error when g's error is not a function of π̂, stated plainly, and "instead of a fitted `Q_r`" is replaced with the verified wording; (c) the arXiv:2411.02771 analogy is dropped; (d) the fixed-J limit and the missing linear term are stated, and the SE floor, the SE ceiling, coverage and the IC-gap reading catch them; citations corrected (section 8) |
| section 6 duplicates; author order | section 8 deduplicated. plan-d's "van der Laan, Dudoit and van der Vaart (2006)" should read "van der Vaart, Dudoit and van der Laan (2006)" (`docs/references.md`). That fix is left to plan-d's owner, because this revision edits only this file |

## 8. Sources

Verified first-hand in `sources-d2.md`:
- Benkeser et al. (2017): eq. (3), p. 869; Theorem 1 and the IC `D* - D_A - D_Y`, p. 870.
- van der Laan (2014): Theorem 3 and p. 40.
- van der Laan, Benkeser and Cai (2023), IJB 19(1):261–289.
- No published longitudinal binned-fluctuation version was found.

Still to read:
- Shirakawa et al., Theorem C.1.
- L. van der Laan, Lin, Carone and Luedtke (2024), isotonic-calibrated IPW.
- Benkeser's thesis (2015), chapter 3: the nearest longitudinal construction. It uses
  node-specific propensities, and some printed powers of g need re-deriving.
