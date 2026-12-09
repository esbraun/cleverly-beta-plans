# X131 source read 4: time rescaling (Brown et al. 2002) and the split test (Kim and Ramdas; Zhao et al.)

Read 2026-12-06 in the cloud thread "Resume X131 Parts B and C". **[derivation]** marks this
session's own reasoning; every other statement is read from the named source.

## 1. Brown, Barbieri, Ventura, Kass and Frank (2002), for Part C

**Published.** "The time-rescaling theorem and its application to neural spike train data
analysis", *Neural Computation* 14(2), 325-346 (2002). **Copy read:** the author copy at
`https://www.stat.cmu.edu/~vventura/rescaling.pdf` (22 pages), which carries the journal's page
headers 325-346 and equation numbers; the locators below are those pages.

| topic | location | page |
| --- | --- | --- |
| conditional intensity `λ(t \| H_t)`, history `H_t` | eq (2.1) | 327 |
| intensity as hazard of the next event given history | eqs (2.2)-(2.4) | 327-328 |
| joint density of `n` events in `(0, T]` | eqs (2.5)-(2.7) | 328-329 |
| the theorem: `Λ(u_k) = ∫_0^{u_k} λ(u \| H_u) du`, with `0 < λ` on `(0, T]` and `Λ(t) < ∞`; the `Λ(u_k)` are a unit-rate Poisson process | statement, eq (2.8) | 329 |
| proof: rescaled inter-event times `τ_k = Λ(u_k) − Λ(u_{k−1})` are i.i.d. Exp(1); the last interval is censored at `τ_T = ∫_{u_n}^T λ`, `Pr(τ_{n+1} > τ_T \| ·) = e^{−τ_T}` | eqs (2.9)-(2.15) | 329-330 |
| goodness of fit: `z_k = 1 − exp(−τ_k)` uniform; KS plot with bands `b_k ± 1.36/√n`; Q-Q plot with pointwise Beta(k, n − k + 1) bands | Section 2.2, eqs (2.16)-(2.18) | 330-332 |
| simulating a point process by time rescaling (a discrete version from eq (2.3) is mentioned) | Section 3.3 | 339-340 |
| measure-theoretic proofs (Meyer 1969; Papangelou 1972; Brémaud 1981) cited, not given | Section 4 (Discussion) | 340-342 |

**What it gives.** For one point process with a continuous, positive conditional intensity, the
compensator evaluated at the event times turns the process into a unit-rate Poisson process; the
gaps are i.i.d. Exp(1), and observation stopping at a fixed `T` leaves the last gap censored at
`τ_T` (eq (2.11)). The goodness-of-fit tests are KS and Q-Q comparisons of the `z_k` with the
uniform law.

**What it does not give.**
- No estimated intensity: the theorem is for the true `λ`; the paper applies the KS bands to a fitted
  model without discussing the effect of estimation (Section 2.2 and the applications).
- No censoring by another process (random or covariate-dependent); only the fixed end `T`.
- No discrete-time or tied-time version: `λ` is a density-based intensity; the paper's discrete
  algorithm is for simulation only. Steps in a fitted compensator (Breslow-type) are not covered.
- No multi-subject pooling rule: each spike train is one process.

**[derivation] What this means for Part C.** For `continuous_longitudinal` event and censoring
intensities given a time-varying history, each subject's compensator `Λ̂_i(t)` gives rescaled gaps
whose last one is censored at the subject's end of follow-up. Censoring by the other process is
handled if the subject's stopping time is a stopping time of the joint filtration (the martingale
form, Brémaud, which the paper cites but does not prove); pooling across subjects is fine because
subjects are independent. A fitted step compensator needs Part A's interval device (spread the
rescaled value over the step), which the paper does not give. Both points belong to Part C's plan.

## 2. Kim and Ramdas (2024), for Part B

**Published.** "Dimension-agnostic inference using cross U-statistics", *Bernoulli* 30(1), 2024
(published page numbers not checked). **Read:** arXiv 2011.05068v7 (11 May 2024).

| topic | location (v7) |
| --- | --- |
| one-sample mean test, split statistic `T†_mean = m_1^{-1} Σ_{i ≤ m_1} f_mean(X_i)` with `f_mean` built from the second half | Section 2.1 |
| why a plain CLT does not apply: `f_mean` shrinks to zero under the null, so the variance can vanish | Section 2.1, end |
| studentized statistic (eq (7)); Lemma 2.1, a conditional Berry-Esseen bound `C E[\|f\|^3 \| X_2] / (E[f^2 \| X_2]^{3/2} √m_1)` from Bentkus and Götze's Theorem 1.1 | Section 2.2 |
| Assumption 2.2 (Lyapunov ratio) and Theorem 2.3 (uniform unconditional bound `CL/√m_1`) | Section 2.2 |
| Remark 2.4: the limit holds for any `m_2`; the studentization is essential (without it the limit is a product of normals); a t reference is allowed; `p = 1 − Φ(T_mean)` is a valid p-value | Section 2.2 |
| the balanced split `m = ⌊n/2⌋` maximizes asymptotic power (Theorems 2.6, 3.2) | Section 4, around eq (31) |

**[derivation]** For Part B the role of `f_mean(X_i)` is `f_i = (c_i − w)ᵀ(r̂(X_i) − w)`, with `r̂`
learned on the second half; under the local null `E[f_i | second half] = 0` and the `f_i` are
i.i.d. given the second half, which is the setting of Lemma 2.1. The paper proves only the
one-direction form; it gives no theory for averaging both directions.

## 3. Zhao, Dalmasso, Izbicki and Lee (2021), for Part B

Read first-hand as arXiv 2102.10473v6 (UAI 2021). Locators and content are in Part B's plan,
section 0 (`rows/X131/plan-B.md`): Definitions 1-3, Theorem 1 (insensitivity of the PIT to covariate
reductions), Theorem 2 and Corollary 1 (local consistency iff `r_α(x) = α`), Algorithm 1 (LCT) and
Algorithm 3 (GCT) with a Monte Carlo null that redraws `U ~ U(0, 1)` independent of `X`. No
censoring.
