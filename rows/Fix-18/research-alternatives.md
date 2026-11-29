# Fix-18 research: alternatives for the scale-policy ratio

Local research session on Eric's machine, 2026-11-28. Advisory: the default change Eric chose
(dose second-order candidates, `default-change-plan.md`) is not reopened here, and the row's
thread decides. **[derivation]** marks this session's own reasoning; no code was run.
Papers are in `cleverly-references\Fix-18\alt\`.

## Bottom line

- **No source gives a ratio learner or variance estimator that is shown to reach the oracle at
  n = 2,000** on a problem like this one, and no source read treats scale policies specially.
- The most promising additions are two cheap post-processing steps on the classifier route:
  **choose the ensemble weights by the squared-error (Riesz) loss instead of log loss**, and
  **isotonically calibrate the cross-fitted ratio**. Both keep the TMLE.
- Screen both with a ratio-only probe (about 2 CPU-h, [below](#the-recommended-probe)) before the
  law H pilot. If either is adopted, adopt it before law H and the 470 CPU-h regeneration, so
  that neither is run twice.
- Variance-only fixes do not remove the remainder.

## Why a classifier ratio shrinks where it is large

1. **Log loss puts little weight on large ratios.** Classification with a proper loss fits the
   ratio under a Bregman divergence whose weight depends on the loss (Menon and Ong 2016). Log
   loss is the "negative binomial" case with weight F''(r) = 1/(r(1 + r)) (Hines and Miles,
   Table 1). **[derivation]** The weight is about 1.04 at r = 0.6, 0.30 at r = 1.4 and 0.05 at
   r = 4. The Super Learner's weights (`nnloglik`) and the default lasso's penalty are both chosen
   by log loss, so a candidate that is poor in the band just below the cap costs little.
   Zellinger (ICLR 2025) makes the same point: logistic loss favours accuracy on small ratios.
2. **What the curve and the remainder need is squared error.** The product-rate conditions use
   ‖r̂ − r‖ in L2(P) (Díaz et al. 2023, Theorem 3), and the curve weights rows by r̂². Squared
   error on r is the Bregman divergence with uniform weight (Kanamori's LSIF, Riesz regression).
3. **Attenuation has a signature that needs no truth. [derivation]** E_policy[f] = E_obs[r f] for
   any f, so κ = E_n[r̂(A^d, H)] / E_n[r̂(A, H)²] on held-out rows estimates E[r r̂]/E[r̂²]. It is
   1 for a calibrated ratio and above 1 for a shrunk one. It costs nothing and could be a
   diagnostic whatever else is decided.

Stage 3's ratio probe fits this picture on its two n = 2,000 draws: over-prediction in the 2 to
3.5 band (0.85 against 0.79) and under-prediction in the 3.5 to 4.4 band (1.16 against 1.40). The
extreme band 4.4 to 5.5 is mixed (4.62 and 4.01 against about 3.95).

## Ranked options

| rank | option | expected effect at n = 2,000 | cost in cleverly | theory behind the interval |
| --- | --- | --- | --- | --- |
| 1 | Ensemble weights (or candidate selection) by the Riesz loss | unmeasured; cannot beat the best candidate in the library, helps when log loss mis-weights them | small: one meta-loss for the ratio route | same as now (product rate). The loss is a valid risk for r |
| 2 | Isotonic calibration of the cross-fitted ratio | unmeasured; removes shrinkage that is monotone in the fitted score, nothing else | small: one post-processing step in `classifier_ratio` | none for LTMLE or MTP. Proven for point-treatment AIPW and one-step estimators |
| 3 | Policy-weighted variance under cross-fitting | variance only; perhaps half the variance shortfall **[derivation]** | medium: fold-wise variance regressions plus a study | needs a consistent ratio; only widens the interval |
| 4 | End-to-end Riesz or Bregman learners (boosting, neural nets, cumulative-ratio Riesz) | unknown; the one prototype tried here did no better | large: custom objectives or new dependencies | same product rate |
| 5 | Structured density route (model g, derive the ratio) | high if the density model is right, which law H is built to deny | large; `ratio="density"` did not finish one fit | standard, under the density model |

### 1. Riesz-loss weights for the stacked classifier

- **Mechanism.** Keep the candidates as classifiers. Turn each candidate's held-out probability
  into a ratio r_k = p_k/(1 − p_k) and choose convex weights that minimise
  mean_obs[(Σ w_k r_k)²] − 2 mean_policy[Σ w_k r_k]. This is a quadratic programme on the simplex.
- **Source.** Hines and Miles, "Learning density ratios in causal inference using Bregman-Riesz
  regression", [arXiv:2510.16127v2](https://arxiv.org/abs/2510.16127v2), Sections 2.2 to 2.5
  (classification, uLSIF and Riesz regression are one family; the stacked data are their MTP
  augmentation). Menon and Ong, [PMLR 48](https://proceedings.mlr.press/v48/menon16.html).
- **Warning from the same source.** Training whole learners with the squared loss did worse than
  the other divergences when ratios were large (their Table 3 and Figure 2), which they suggest is
  over-fitting of large values. On their average shift (δ = 0.1) the divergence made no clear
  difference (Table 4). **[derivation]** So use the squared loss to weigh a few candidates, not to
  train them. Stage 5's sieve Riesz learner, which trains with it, did not help on the one draw
  tried.
- **Inference.** An oracle inequality applies to a bounded valid loss. Nothing new about the
  interval.
- **Cost.** A meta-loss option used by the ratio route, its tests and docs. It also changes the
  point-treatment classifier route, so the gated cells there would move.

### 2. Isotonic calibration of the ratio

- **Mechanism.** Fit a nondecreasing map of the pooled held-out classifier score and use its odds.
  **[derivation]** On the stacked design, minimising the Riesz loss over monotone maps of the
  score gives the same level sets as ordinary isotonic calibration of the label probability (each
  block's ratio is its policy weight over its observed weight), so scikit-learn's
  `IsotonicRegression` is enough. A block with no observed rows needs a clip. Calibration forces
  κ = 1 within each block.
- **Sources.** van der Laan, Lin, Carone and Luedtke, "Stabilized inverse probability weighting
  via isotonic calibration" ([PMLR 275](https://proceedings.mlr.press/v275/laan25a.html),
  arXiv:2411.06342v3): the loss, the equivalence with probability calibration for treatment
  weights (Section 2.3), and Theorem 3 (efficiency of calibrated AIPW asks consistency
  and a product rate only of the best monotone transform of the initial weight, with an outcome
  rate of n^(-1/6)). van der Laan, Luedtke and Carone,
  "Doubly robust inference via calibration",
  [arXiv:2411.02771v3](https://arxiv.org/abs/2411.02771v3): calibrating **both** nuisances gives,
  under a partial orthogonality condition, doubly robust asymptotic linearity, with a bootstrap interval, for linear functionals of one
  outcome regression.
- **Limits.** Both results are for one time point and one-step estimators. The second paper names
  an isotonic-calibrated TMLE and longitudinal data as open (its discussion): calibration and
  targeting solve different score equations. Calibration cannot separate two histories that the
  classifier scores alike, so it will not repair a misranked band.
- **Cost.** A few dozen lines after cross-fitting. Predictions at both observed and policy rows
  are needed.

### 3. Variance that tolerates a misestimated ratio

- **Policy-weighted variance** (already shipped as `variance="policy_weighted"`, refused when
  `n_folds` > 1 because no study measures it). It reads each ratio once, at the policy dose,
  where the curve variance reads it squared at the observed dose. **[derivation]** A ratio shrunk
  by a factor c in a band therefore loses about c there, not c². The fit reports the larger of
  the two variances, so the option only widens. Its point-treatment closed form is Tran, Petersen, Schwab and van der Laan
  ([arXiv:1810.03030](https://arxiv.org/abs/1810.03030); J Causal Inference 2023), whose targeted
  variance addresses under-estimation from positivity and can over-cover.
- **Targeting the variance** (Ji, van der Laan and Hubbard,
  [arXiv:2505.10624](https://arxiv.org/abs/2505.10624)): point treatment, risk ratio; abstract
  only read.
- **Bootstrap.** Tran et al. bootstrap the targeting step with the nuisances held fixed
  (Section 4.2), and call the full nonparametric bootstrap with data-adaptive nuisances generally
  invalid. Neither sees a fixed ratio error. Not recommended, as the plan already says.
- **Higher-order corrections.** Liu, Mukherjee and Robins
  ([arXiv:1904.04276](https://arxiv.org/abs/1904.04276), abstract only) give U-statistic tests of
  whether a Wald interval's bias is negligible. A diagnostic, not a variance fix, and costly.
- **Undersmoothing** was not researched: `cleverly.learners` has no highly adaptive lasso to
  undersmooth.

### 4. Other ratio learners

- **Riesz regression for LMTPs**: Susmann, Williams, Rudolph and Díaz
  ([arXiv:2405.06135](https://arxiv.org/abs/2405.06135)) fit the **cumulative** ratio directly with
  neural nets and report better finite-sample stability (abstract and introduction read).
- **RieszBoost** (Lee and Schuler, [arXiv:2501.04871](https://arxiv.org/abs/2501.04871)): gradient
  boosting for the Riesz loss; searched only.
- **KLIEP and uLSIF** kernel fits did worse than neural nets, and about as well as boosting, on
  Hines and Miles' shift experiment (Table 4).
- **Telescoping ratios** address very distant distributions. Ratios here reach about 4.

### Do not use

- **Wu and Benkeser's density-ratio super learner loss**
  ([arXiv:2408.04796v1](https://arxiv.org/abs/2408.04796v1), equation (8)),
  L = −1(λ = 1) log ψ + 1(λ = 0) log ψ. **[derivation]** Its risk is linear in log ψ, so it is
  unbounded below: raise ψ without limit wherever the policy density exceeds the observed one.
  The proof of their Theorem 2.1 should not be relied on.
- **Calibrated DML as a replacement estimator.** It is not a TMLE.

## What the MTP literature says about scale policies

- Díaz, Williams, Hoffman and Schenck (JASA 2023; arXiv:2006.01366v4) require the policy to be
  **piecewise smooth invertible** (Assumption 4) and estimate ratios by this stacked
  classification (Section 5.4). A multiplicative shift δ(h)·a appears as an example. No
  scale-specific condition, learner or finite-sample warning was found.
- Hoffman et al. (Epidemiology 2023; arXiv:2304.09460v3) list multiplicative shifts as an example
  of a shift function, recommend designing the intervention to avoid positivity problems, and
  otherwise suggest truncating density ratios, with possible bias (`../X80/sources.md`). They also
  note that a threshold intervention is not piecewise smooth invertible.
- **[derivation]** For a normal dose the log ratio of a shift is linear in the dose and that of a
  scale is quadratic, so a main-terms learner can represent the first and not the second. That is
  this package's finding (`plan.md`), not a published one.
- No source read reports variance under-estimation for a scale policy.

## The recommended probe

One script, ratio fits only (node 2, no LTMLE), n = 2,000, 40 draws on each of two laws.

- **Law M**, the matched continuous law on the Stage 2 seeds: the 40 draws of `stage5/cv.jsonl`,
  where the truth and the oracle's ratio error are already known (median MSE 0.004; 0.051 with the
  fixed-ridge candidates).
- **Law P**, a throwaway proxy that is **not law H** and not law H's family, so law H stays blind:
  for example a lognormal node-2 dose whose log standard deviation depends on history, scaled by
  1.25 with the same hold rule. Its log ratio is quadratic in log a, not in a, and the truth is
  analytic. Fix its constants before the first draw.
- **Two fits per draw**: the current default stack, and the default stack with the dose
  candidates. Keep every candidate's held-out probability at observed and policy rows.
- **Four readings from each fit, at no further cost**: weights as now (log loss); Riesz-loss
  weights; each of the two with isotonic calibration.
- **Report** per variant: median ratio MSE; E_n[r̂²]/E_n[r²] overall and in the dose bands; κ; the
  largest ratio.
- **Reading**, declared before the run: carry a step into the default only if, on **both** laws,
  it lowers median ratio MSE by at least 20% against the dose-candidate stack with current weights
  and moves E_n[r̂²]/E_n[r²] toward 1 on most draws. Otherwise keep the plan as it is. The 20% is
  a proposal for the row's thread to set.
- **Cost**: about 40 draws × 2 stacks × 2 laws × about 40 s, near 2 CPU-h (Stage 2 timed a whole
  fit at n = 2,000 at 41 CPU-s).

**What it cannot show.** It is a screen on ratio error, not coverage. Stage 4's feasibility review
found the remainder share tracks ratio MSE (1.3 to 1.6 times), which is why ratio MSE is a fair
proxy on law M; that relation is not established on another law. If a step is adopted, law H's new
default (arm H2) changes and the plan needs its re-review before the pilot.

**On whether anything is needed.** The feasibility review found nothing a user receives wrong at
n = 2,000 with the dose candidates (bias, RMSE, efficiency, SE ratio and coverage match the
oracle). The probe's value is mainly as insurance for law H, where the dose basis does not match
the law and only the choice among candidates and their calibration is left to help.
