# X91: review of two external packages (dltmle, pytmle)

2026-11-07, cloud thread 9h4v0k. Eric 04:44Z: "make sure to consider
https://github.com/shirakawatoru/dltmle and https://github.com/SCAI-BIO/pytmle. deep learning
methods should use pytorch and be a package optional install." 04:45Z: "look up associated papers
and review code. update survival and competing risk plans based on findings."

Code read at the default branches cloned 2026-11-07 (depth 1). The papers behind both packages
were read by the local paper thread (X91-sources.md section 8, plans #498), which adds findings on
both codebases beyond the ones below (sources 8.1 and 8.8). Plan rev 2.3 folds them in.

## 1. dltmle (Deep LTMLE)

Shirakawa, Li, Wu, Qiu, Li, Zhao, Iso, van der Laan, "Targeted Minimum Loss-Based Estimation with
Temporal-Difference Heterogeneous Transformer", ICML 2024. MIT. Version 0.0.11, 891 lines, 4
commits, no tests, no release on PyPI.

**What it estimates.** The mean of a binary outcome at the last node under a static regimen
`a` (a vector over nodes), discrete time, one binary treatment `A_t`, one censoring indicator
`C_t` and an absorbing outcome `Y_t` per node, baseline `W` and time-varying `L_t`
(`function/dgp.py`). With an absorbing `Y_t` this is the survival risk at the last node. No
competing events, no categorical treatment, no stochastic or dynamic regimen, one horizon per fit.

**How.** One transformer encoder (`model/dltmle.py`) reads the tokens `W, L_t, A_t, C_t, Y_t`
with a causal attention mask and has three heads: `logit_Q` (the sequential regressions), `G_a`
and `G_c` (treatment and censoring). The "temporal-difference" part: the target of `Q_t` is
`V_{t+1}`, the same network's prediction at node `t+1` on the counterfactual token sequence
(treatment set to `a`, censoring set to 0), with gradients blocked (`logit_V ... .detach()`).
So all sequential regressions are fitted jointly, in one network, by a bootstrapped TD loss
`sum_t R_t (1-C_t) BCE(Q_t, V_{t+1})`, plus the two propensity losses (weights `alpha`, `beta`).

**Targeting.** `solve_canonical_gradient_common_eps`: one logistic fluctuation `logit Q_t + eps`
with the same `eps` at every node, fitted on all nodes stacked with weight `r_t g_t` (cumulative
inverse probability), iterated (`max_iter=1000`) and stopped when `|P_n IC| / se < 1/log n`. The
summed `eps` is then added to every node. The influence curve is
`sum_t g_t (V*_{t+1} - Q*_t)` with `Q*_0` the sample mean of `V*_0`.

**Inference.** Wald from the empirical influence curve (`ral.py`), delta method for the risk
ratio and odds ratio.

**Findings that matter for cleverly.**

| # | finding | where | consequence for our plan |
| --- | --- | --- | --- |
| d1 | No sample splitting: the transformer, the propensity heads, the targeting and the influence curve all use the same rows. A transformer is not a Donsker class, so the Wald interval has no stated cover condition. | `function/fit.py` (one `trainer.fit`, then `trainer.predict` on the same loader) | cleverly cross-fits the joint learner (one model per outer fold), as the shipped `LTMLE(n_folds>1)` does. |
| d2 | The cumulative inverse weight is clipped at 100 silently (`torch.clip(g, 0, 100)`), a fixed truncation in weight units that depends on the number of nodes. | `model/dltmle.py`, `forward` | Use cleverly's `g_bounds` on the cumulative product, which the diagnostics report. |
| d3 | Common-epsilon targeting solves the stacked score `sum_t P_n[g_t r_t (V_{t+1}-Q_t)] = 0`, not each node's score. That is enough for the efficient influence curve equation (the EIF is the sum over nodes), so it is a valid targeting choice, but it differs from cleverly's per-node backward fluctuation. Settled by the read: the paper's sequential (per-node) targeting solves the EIF too (Lemma 4.4, sources 8.1). | `solve_canonical_gradient_common_eps` | cleverly's per-node targeting stays; no common-epsilon option. |
| d4 | `RALEstimate.__rsub__` with a number returns the influence curve of `x` instead of its negative, so `1 - psi` carries the wrong sign. The standard error of `1 - psi` alone is unaffected (it squares the curve), but any product or ratio built from it is wrong, which includes the README's odds ratio `psi/(1-psi)`. | `ral.py:63-65` | A test in our comparator study must not read dltmle's odds-ratio interval. |
| d5 | Pins `numpy<2` and needs `torch`, `lightning`, `optuna`, `tensorboard`; writes TensorBoard logs under `./artifact` on every fit. | `pyproject.toml`, `function/fit.py` | Do not depend on it. As a comparator it runs in its own environment. Our own code needs `torch` only. |
| d6 | The DGP leaves `Y_t = 0` after censoring and resets `C_t = 0` after an event, which encodes the monotone coarsening by hand. | `function/dgp.py` | Our containers already carry `uncensored` and the event masks. |

## 2. pytmle

SCAI-BIO (Fraunhofer), "A Flexible Python Implementation of Targeted Estimation for Survival and
Competing Risks Analysis" (paper: medRxiv 2025.07.02.25330730, not peer reviewed). Apache-2.0. Version 0.7.0 on PyPI, 4,582 lines, tests and a
simulation-study folder. It is a Python port of the R package `concrete` (comment at
`estimates.py:145` links `imbroglio-dc/concrete`), which implements the continuous-time TMLE of
Rytgaard and van der Laan (one-step form: Biometrika 111(1):129-145, 2024).

**What it estimates.** Counterfactual cause-specific absolute risks (cumulative incidence)
`F_j(tau | do(A=a))` for every observed cause `j` and every target time `tau`, a binary baseline
treatment, right censoring, baseline covariates only; risk differences and ratios with Wald
intervals; bootstrap and an observed-covariate E-value benchmark (McGowan and Greevy 2020). Time is
continuous: the grid is the set of observed event times.

**Nuisances.** Cause-specific and censoring hazards from a "state learner" (Munch and Gerds, now titled "The joint survival super learner",
arXiv 2405.17259, `get_initial_estimates.py:128`) over a library of a DeepHit network (pycox,
PyTorch; optional), scikit-survival Cox and random survival forest, selected by an integrated Brier
score of the state probabilities, cross-fitted with `StratifiedKFold` (no shuffle). Propensity:
a stacked super learner, cross-fitted, optionally calibrated.

**Targeting.** One-step TMLE on the hazards (`tmle_update.py`): every target `(j, tau)` at once,
hazard `<- hazard * exp(eps * sum_{j,tau} PnEIC_{j,tau} h_{j,tau} / ||PnEIC||)` (the direction
of steepest descent of the norm of the score vector, the one-step "universal least favourable"
construction), step halving when the norm does not fall or a risk leaves `[0, 1]`, stop when every
`|PnEIC_{j,tau}| <= se_{j,tau} / (sqrt(n) log n)`. Clever-covariate denominator
`g(a|W) S_c(t-|a,W)` truncated at `5 / (sqrt(n) log n)` by default (`estimates.py:121-126`).

**Inference.** Pointwise Wald from the influence curve; no simultaneous band over times.

**Findings that matter for cleverly.**

| # | finding | where | consequence for our plan |
| --- | --- | --- | --- |
| p1 | The all-cause survival is built as `exp(-sum of cumulative hazards)` while the incidence is the discrete sum `sum_t S(t-) lambda_j(t)`. The two agree only to first order in the hazard jumps, so the cause incidences need not add to `1 - S`. | `tmle_update.py` (`new_surv = np.exp(-np.cumsum(...))`), `pycox_wrapper.py:394`, `get_initial_estimates.py:110` | Build `S` as the product limit `prod(1 - sum_j lambda_j)`, so that on a grid the engine reduces exactly to the shipped discrete-time hazard TMLE. |
| p2 | `update_hazards` starts from `np.zeros_like(hazards)` and skips every cause not in `target_events`, so a call that targets a subset of causes sets the other causes' hazards to zero and the all-cause survival ignores them. The `PyTMLE` class always passes every observed cause, so the default path is not affected; a direct `tmle_update(target_events=[1])` on competing-risk data is. | `tmle_update.py:84`, `:95-96` | Our update moves every cause's hazard (the EIF has a term for each cause, `leq_j - h_fs`), whether or not its incidence is reported. |
| p3 | The clever covariate's `h_fs` is clipped to `[0, 1]` in the update but not in the influence curve, so the score the loop drives to zero is not the curve the interval reads when the clip binds. | `tmle_update.py:115-117` vs `get_influence_curve.py` | One clever covariate for both, with a test that they match. |
| p4 | Cross-fitting folds are `StratifiedKFold(n_splits)` with no shuffle, so the folds follow the row order. | `get_initial_estimates.py:252` | Our folds are seeded and shuffled already. |
| p5 | The influence curve builds the counting-process indicators with a Python loop over units inside loops over causes and times (`get_influence_curve.py`, `nlds`), quadratic in practice. | `get_ic` | Vectorise over the event-time grid. |
| p6 | Pointwise intervals only; the multi-target update targets all times at once, which is what a simultaneous band needs. | `predict_ate.py` | Add the sup-t multiplier band the longitudinal engines already have. |
| p7 | Depends on `mlflow`, `pandoc`, `seaborn`, `scikit-survival`, and `pycox` from a git fork (`tool.uv.sources`). | `pyproject.toml` | Do not depend on it. As a comparator it runs in its own environment. Our DeepHit-style network is our own PyTorch code, not pycox. |

## 3. What cleverly takes

1. **A continuous-time point-treatment survival and competing-risks TMLE** (new X91 part G): the
   estimand pytmle and `concrete` target, on cleverly's `TimeToEvent` design without a coarsening
   grid, every cause and many times targeted at once, with a simultaneous band. It fixes p1 to p6
   by construction. Exact check: with event times on a declared grid it equals the shipped hazard
   `LTMLE`.
2. **Survival learners** for that engine: a small hazard-learner protocol with scikit-survival
   adapters (optional extra `survival`) and a state-learner selector (Munch and Gerds 2024).
3. **PyTorch learners in an optional extra `cleverly[torch]`** (new row X94, Eric's rule): an MLP
   for any nuisance, a discrete-time cause-specific hazard network for part G, and a Deep LTMLE
   joint sequential learner (Shirakawa et al. 2024) for the iterated-mean `LTMLE`, cross-fitted
   (d1) and targeted by cleverly's own step (d3), with `g_bounds` (d2).
4. **Comparators, never blocking**: pytmle (Python) and `concrete` (R) for part G, dltmle for the
   Deep LTMLE learner, each in its own environment (d5, p7).
