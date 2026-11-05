# P1 source read: EP-learner (research session on Eric's machine, 2026-11-05)

First-hand read of van der Laan, Carone and Luedtke, "Combining T-learning and DR-learning: a
framework for oracle-efficient estimation of causal contrasts", arXiv:2402.01972 **v2** (posted
2026-03-19; v1 2024-02-03). Files on Eric's machine: `cleverly-references\P1\` (`2402.01972v2.pdf`,
`2402.01972v2.html`, text extracts `p1u.txt`). Released code read at the commits named in
section 8.

Citation status: **preprint**. No journal version found (web search 2026-11-05). Every locator
below is v2's; v1 numbering differs. A doc that cites this paper must cite `arXiv:2402.01972v2`
with these locators and must not present the claims as peer reviewed. **[derivation]** marks this
session's own reasoning, not the paper's.

HAL: the paper never needs HAL. It appears only as one example of a nuisance learner that meets
the rate condition C2 (Sec 5.1, after C3). The sieve is trigonometric in every experiment.

## 1. Data, estimand and identification

| item | content | locator |
| --- | --- | --- |
| data | O = (W, A, Y) iid, nonparametric model; W in R^d, A in a set A (possibly continuous, though all results and experiments use binary A), Y **bounded** real | Sec 2.1 |
| nuisances | mu_P(a, w) = E(Y given A=a, W=w); pi_P(a given w) = P(A=a given W=w) | Sec 2.1 |
| target | theta_0 = argmin over the L2(P_W)-closure of a user-chosen **convex** class F of R_0(theta) = E_P[L_mu(W, theta)]. If the contrast lies in F, theta_0 is the contrast; otherwise theta_0 is its risk projection onto F ("working model") | Sec 2.2 |
| loss family | L_mu(w, theta) = h1(theta(w)) sum_s c_{s,1} g1(mu(s, w)) + h2(theta(w)) sum_s c_{s,2} g2(mu(s, w)); h twice differentiable, g with Lipschitz derivative, known c | eq (1) |
| CATE | R^-(theta) = E[theta(W)^2 - 2 theta(W){mu(1,W) - mu(0,W)}] | Example 1, eq (2) |
| log-CRR | Y binary or nonnegative; R^div(theta) = E[{mu(1,W)+mu(0,W)} log(1+exp theta(W)) - mu(1,W) theta(W)]; minimizer log mu(1,w) - log mu(0,w) | Example 2, eq (3) |
| modifier subset V = f(W) | same risk minimized over L2(P_V) gives the V-specific CATE E[mu(1,W)-mu(0,W) given V] (and V-specific CRR log E[mu(1,W) given V] - log E[mu(0,W) given V]); credited to Morzywolek et al. 2023 | Examples 1 and 2 |
| existence and uniqueness | gamma-strong convexity of the loss suffices (Lemma 15); sufficient pointwise condition in Lemma 16; holds for CATE and CRR | Sec 2.2 |
| identification | stated only as "under causal conditions" the contrast equals a functional of mu; potential outcomes Y^a introduced (Rubin 2005). The paper states **no formal consistency / exchangeability list**; the only formal assumption is overlap A1: P(pi_P(a given W) > delta) = 1 for all a | Sec 1.1, Sec 2.1, A1 before Thm 1 |

**[derivation]** For cleverly the identification conditions are the usual point-treatment ones
(consistency, conditional exchangeability given W, positivity). They come from the shipped ATE
theory, not from this paper; the paper only supplies the statistical estimand and its estimator.

## 2. Efficient influence function

Theorem 1 (under A1): for fixed theta in F the nonparametric EIF of P -> R_P(theta) is

D_{P,theta}(w, a, y) = L_mu(theta, w) + Delta_{pi,mu}(w, a, y; theta) - R_P(theta),
Delta = (1 / pi_P(a given w)) * sum_{m=1,2} H_{m,mu}(a, w) h_m(theta(w)) {y - mu(a, w)},
H_{m,mu}(a, w) = c_{a,m} * g_m'(mu(a, w)).

L + Delta is the Neyman-orthogonal loss; the one-step risk estimator is eq (4). For the CATE this
one-step risk is exactly the DR-learner risk with pseudo-outcome
mu(1,W)-mu(0,W)+(2A-1)/pi(A given W)(Y-mu(A,W)) (Sec 3.1). The EIF is of the **risk at a fixed
theta**, not of theta_0 (which is not pathwise differentiable in general).

## 3. Algorithm

Meta-algorithm (Algorithm 1): (1) build mu*_n from mu_n, pi_n so the debiasing term
(1/n) sum Delta_{pi_n, mu*_n}(O_i; theta) is small for all theta in F; (2) plug-in risk
R*_n(theta) = (1/n) sum L_{mu*_n}(W_i, theta); (3) minimize R*_n with any learner.

Debiasing step (Algorithm 2), with J-fold cross-fitted pi_{n,j}, mu_{n,j} and a feature map
phi_k: R^d -> R^k:

1. Feature vector phi_{k,j(i)}(a, w) = (H_{1,n,i}(a,w), H_{2,n,i}(a,w)) phi_k(w), dimension 2k.
2. One **pooled** weighted regression over all n rows (each row uses its own out-of-fold nuisance),
   weight 1/pi_{n,j(i)}(A_i given W_i), offset the initial fit:
   - Method 1 (Y in [0,1]): logistic regression, offset logit mu_{n,j(i)}(A_i, W_i);
   - Method 2 (general Y): linear regression, offset mu_{n,j(i)}(A_i, W_i);
   - Method 3 (App C.2, bound-preserving): rescale to [a, b] = range of {Y_i, mu_n(A_i, X_i)}, then
     logistic as in Method 1; the update stays inside [a, b].
3. mu*_{n,j}(a, w) = g^{-1}( g(mu_{n,j}(a,w)) + phi_{k,j}(a,w)' beta_n ), eq (7).

The score equations (6) then hold exactly for every psi1, psi2 in the sieve span H_k.
Simplification for CATE (App C.1): when h1 o theta = h2 o theta, use phi_{k,j}(a,w) =
sum_m H_m(a,w) phi_k(w); for CATE this is **(2a - 1) phi_k(w)**, which halves the regression.
Example 1 in Sec 4 (linear F) shows the fixed-dimension case is a TMLE of the best linear
projection of the CATE: beta_n = argmin sum (1/pi_n(A_i given W_i)) (Y_i - mu_n - (2A_i-1) beta'W_i)^2.

Final stage:
- CATE: regress mu*_n(1, W_i) - mu*_n(0, W_i) on W_i (or V_i) with any supervised learner
  (Sec 3.1; Algorithm 3 line 2).
- log-CRR: weighted logistic regression of mu*_n(1,W)/[mu*_n(1,W)+mu*_n(0,W)] on W with weight
  mu*_n(1,W)+mu*_n(0,W); weights are nonnegative and pseudo-outcomes lie in [0,1], so the loss is
  convex and standard logistic software works (Sec 3.2). The one-step (DR) CRR loss is nonconvex
  with negative weights; the paper does not implement a DR-learner for CRR for that reason.

Sieve dimension: Algorithm 3 fixes k; **Algorithm 4** selects k from phi_1, ..., phi_K(n) by
J-fold cross-validation of the **one-step (DR) risk** of the fold-specific EP fits, then refits with
Algorithm 3 at k_cv. Nuisances are cross-fitted once on the full data and reused inside CV; the
paper flags the resulting leakage and says refitting nuisances per training fold avoids it at a
computational cost (text after Algorithm 4). The claim that CV over k is equivalent to an oracle
selector is stated as "it can be shown" under mild conditions, with **no theorem** (Sec 5.1, after
C3).

Cross-fitting: nuisances are J-fold cross-fitted; mu*_n depends on the whole sample through
beta_n, so the EP loss is **not** independent of fold j. This is why the proofs need sup-norm
entropy conditions (C4) instead of sample-splitting bounds (Sec 2.3 last paragraph, Sec 5.1).

Positivity: the debiasing regression still uses inverse propensity weights, so EP "may suffer from
instability when treatment overlap is limited" (Sec 4, after eq (6)).

## 4. Conditions and results

| label | content | locator |
| --- | --- | --- |
| C1 | strong positivity for pi_0 and pi_{n,j} in [eta, 1-eta]; mu_{n,j}, mu*_{n,j} bounded by M | Sec 5.1 |
| C2 | rates: (a) pi error O_p(n^{-gamma/(2gamma+1)}); (b) mu error O_p(n^{-beta/(2beta+1)}), with beta > 1/2 if the loss is not linear in mu; (c) mu* error O_p(n^{-beta/(2beta+1)} + sqrt(k log n / n)); and beta > 1/(4 gamma) (product rate). CATE and log-CRR losses are linear in mu | Sec 5.1; App H verifies C2c for Method 2 |
| C3 | sieve: (a) Lebesgue constant O((log k)^nu); (b) sup-norm approximation O(k^{-rho}) over H = {h_j o theta}; (c) rho >= 1/(2beta+1) if min(beta,gamma) > 1/2, else rho >= 1/(4 min(beta,gamma)). Met by trigonometric, spline, wavelet, local-polynomial sieves under Holder/Sobolev s > d/2 with rho = s/d (Chen 2007; Belloni et al. 2012) | Sec 5.1 |
| C4 | F uniformly bounded, convex, sup-norm entropy J_inf(delta, F) <= C delta^{1-1/(2alpha)}, alpha > 1/2 (Holder/Sobolev s > d/2 gives alpha = s/d) | Sec 5.1 |
| C5 | sup-norm coupling: sup norm <= C L2^{1-1/(2alpha)} on F - F | Sec 5.2 |
| C6 | oracle rate tight in expectation | Sec 5.2 |
| Thm 2 | under C1-C4 and two growth conditions on k(n): sqrt(n) sup_theta abs(debiasing term) -> 0, the EP risk equals the oracle one-step risk to o_p(n^{-1/2}) uniformly over F, and sqrt(n)(R_n - R_0) converges in l^inf(F) to a Gaussian process with covariance P0(D_{0,theta1} D_{0,theta2}). The risk is doubly robust when the loss is linear in mu (Lemmas 12, 14) | Sec 5.1 |
| Thm 3 | oracle learner rate n^{-alpha/(2alpha+1)} (C1a, C4); minimax in the CATE case | Sec 5.2 |
| Thm 4 | ERM EP-learner within O_p(eps_n) + O_p(n^{-alpha/(2alpha+1)}) of the oracle learner (C1, C2, C3a, C3b, C4, C5) | Sec 5.2 |
| Thm 5 | oracle efficiency: norm(theta*_n - theta_n0) = O_p(E norm(theta_n0 - theta_0)) under C6, gamma > 1/2, beta > max{1/(4gamma), 2alpha/(4alpha^2+1)}, C3b with rho = alpha, and a faster k(n) growth | Sec 5.2, 5.3 |
| Thm 6 | KNN EP-learner: sup error <= sup error of the adjusted T-learner + O_p((K log n / n)^{1/d}); consistent even with K fixed if mu*_n(1,.)-mu*_n(0,.) is uniformly consistent (W uniform on [0,1]^d, mu_0 Lipschitz) | Sec 6, App D |

What the theory covers and does not:
- Theorems 2 to 5 are for **empirical risk minimization over a convex F** with a **deterministic**
  k(n). The paper says only GAM at fixed tuning is an ERM among its experiment learners; MARS,
  random forests and xgboost are "greedy" and outside the theorems (Sec 7.1). Theorem 6 covers KNN.
- No theorem covers data-driven k (Algorithm 4); see Sec 3 above.
- **No confidence intervals or bands for theta_0 are given**, pointwise or uniform. The inferential
  result (Thm 2) is about the risk process, not the contrast. **[derivation]** cleverly must not
  attach intervals to EP CATE/CRR predictions on the strength of this paper. Two inferential
  objects it does license: (i) the one-step/EP risk of a fixed candidate theta (Thm 2, for model
  assessment), and (ii) the fixed-k linear case, which is a TMLE of the best linear projection of
  the CATE onto span(phi_k) (Sec 4 Example 1), a finite-dimensional pathwise-differentiable
  parameter whose Wald interval follows from standard TMLE theory, not from this paper.
- Rates hold under smoothness of the transformed action space with respect to the sieve; in
  low-smoothness regimes EP, DR and R learners are all not minimax (Sec 5.3).

## 5. Non-HAL estimators the paper allows

| role | allowed | locator |
| --- | --- | --- |
| nuisance mu, pi | any learner meeting C2; named: GAMs, RKHS, HAL, some neural nets; experiments use a CV ensemble of xgboost (depth 1-8) and GAMs | Sec 5.1, Sec 7.1 |
| sieve phi_k | trigonometric (used: univariate cosine, additive, Zhang and Simon 2022, R `Sieve`), B-splines, wavelets, local polynomials, RKHS leading eigenfunctions; tensor-product sieves suggested for interactions; choosing among basis families by Algorithm 3/4 CV is suggested | Sec 4 end, Sec 8 |
| final learner | any supervised learner; ERM in a convex class for the theorems (GAM at fixed tuning); used greedily: MARS (`earth`), random forests (`ranger`), xgboost; KNN in Thm 6; for CRR: GAM, GLM, xgboost RF/boosting | Sec 7.1, Figs 3-5 |
| propensity alternatives | direct inverse weights (stable balancing weights, autoDML) and calibrated propensities suggested as future work, not analyzed | Sec 8 |

## 6. Simulation designs

All CATE/CRR experiments: n in {500, 1000, 2000, 3000, 4000, 5000}, **1000** datasets per cell,
metric Monte Carlo MSE of the contrast; sieve = additive cosine basis, truncation chosen by CV
among the first six frequencies; tuning of all learners by 10-fold CV on the DR loss (Sec 7.1, App B.2).

| experiment | design | locator |
| --- | --- | --- |
| Fig 1 illustration | n=1500, W1 ~ t_5, pi = expit(W1), mu0 = 0.35+0.65 expit(W1-2), mu1 = mu0 + expit(2W1+2) - expit(W1-2) - 0.349, Y binary; ranger with depth 1-7; EP MSE 0.0021 vs DR 0.012 vs T 0.005 (one dataset) | Sec 3.1, App B.1 |
| CATE d=3 | W iid U(-1,1)^3; pi = expit(sum w/3) (moderate) or expit(sum w) (limited); Y ~ N(mu0(0,w) + a theta(w), variance 4); mu0(0,w) = sum_k {w_k/2 + sin(5w_k) + 1/(w_k+1.2)}; simple theta = 1 + sum w_k; complex theta = 1 + sum {w_k + sin(5w_k)} | App B.2 |
| CATE d=20, 5 active | W/2 truncated MVN on [-2,2], var 1, cov 0.4; logit pi = (w1+w5+w9+w11+w19)/1.3; Y ~ N(., var 4); mu0(0,w) = (cos 4w1 + cos 4w5 + sin 4w9 + 1/(1.5+w15) + 1/(1.5+w10))/5; simple theta = 1 + (w1+w5+w9+w15+w10)/5; complex theta = 1 + (sin 4w1 + sin 4w5 + cos 4w9 + 1.5(w15^2 - w10^2))/5 | App B.2 (formula read from the HTML LaTeX) |
| log-CRR d=3 | W iid U(-1,1)^3; same two propensities; Y ~ Bern(mu0(0,w) exp{a theta(w)}); logit mu0(0,w) = -1 + 0.3 sum w_k + sin(4w_k) as printed (sum scope ambiguous); simple theta = -0.1 + 0.1 sum w_k; complex -0.1 + 0.1 sum {w_k + sin 4w_k}; comparators T-learner and IPW E-learner (Jiang et al. 2019) | App B.2, Sec 7.1 |
| Nie-Wager setups A-D | d=5, sigma=1, n in {500, 1000, 2000}, **100** draws; Nie and Wager (2020) functions | Sec 7.2, Fig 5 |

Reported pattern (not a guarantee): with trees/boosting EP beats DR at all n (about 3x MSE at
n=5000 with xgboost); with GAM, EP is about equal to DR and worse than R and T at d=3; R-learner and
causal forest win in setup C (constant CATE); T wins in setup D.

Defects noticed: App B.1's Figure 2 code uses `A` before assigning it; the CRR baseline formula's
summation scope is ambiguous. Neither affects the method.

## 7. What P1 needs from this read **[derivation]**

- Part A (CATE contract) can take its estimand directly from Sec 2.2: theta_0 as a risk
  minimizer over a declared class F on modifiers V, with the CATE and log-CRR risks of eqs (2)-(3).
  When F does not contain the contrast, the estimand is the risk projection, and the result must
  say so.
- Part B builds on shipped pieces: cross-fitted mu and pi, one pooled weighted least-squares (or
  offset logistic) regression on (2A-1) phi_k(V), then a second-stage learner on the adjusted
  T-learner contrast. No HAL, no new nuisance machinery. Sieve: additive cosine (the paper's
  experimental choice) or B-splines; k by Algorithm 4.
- The CRR EP-learner needs Method 1 or 3 so mu* stays positive; log of a nonpositive mu* is
  undefined.
- Evidence claims available: Thm 2 (risk efficiency, DR), Thm 4-5 (rates, oracle efficiency, ERM
  only). Not available: intervals for theta_0, theory for greedy final learners or CV-chosen k.

## 8. Released code (comparator candidates)

| code | what | state read | use |
| --- | --- | --- | --- |
| `Larsvanderlaan/hte3` (R, MIT, v0.1.1) | `Lrnr_cate_EP`, `Lrnr_crr_EP`, plus DR, R, T, IPW learners; built on `sl3` and `tmle3` (tlverse, GitHub-only), `Sieve`, `glmnet` | commit `eac64673f6fdf75f130275646657f08d1cb198e9` (pushed 2026-04-17) | comparator for EP CATE/CRR. CATE EP: sieve on the modifier matrix, ridge with lambda=1e-8 (effectively OLS) of Y on (2A-1) phi with offset mu_n(A,W), weights 1/pi(A given W); default basisN = ceil(n^{1/3} d), interaction order 3 (the paper's experiments used additive) |
| `hte3/paper_EPlearner_experiments` | scripts and batch logs for Sec 7 | same commit | reproduce DGPs |
| `Larsvanderlaan/npcausalML` (`reproduceSims/introCATEFigure.R`) | Fig 1 code | not fetched | optional |

Package-only features **not in the paper**: `targeting_style = "r"` (an overlap-weighted
R-learner-style targeting, documented as targeting an overlap-weighted projection when V is a
strict subset of W) and `screen_basis_with_lasso` (marked experimental, "no theoretical
guarantees"). A comparator run must pin `targeting_style = "dr"`, no lasso screening, an additive
or declared interaction order, and a declared basisN, or it will not match the paper or cleverly.

## Addendum (2026-11-05): the oracle learner, and the d=20 covariate law

Answers to two questions from the P1 thread. Formulas are quoted from the v2 HTML LaTeX
(`cleverly-references\P1\p1_html.txt`). The DGP code is from hte3 at
`eac64673f6fdf75f130275646657f08d1cb198e9`.

### A1. What theta_{n,0} is in Theorems 3-5

It is the **ERM of the one-step (debiased) risk with the true nuisances**. It is not the plug-in
with the true mu. Sec 5.2 says: "we compare it with the oracle learner
`$\theta_{n,0}\in\argmin_{\theta\in\mathcal{F}}R_{n,\pi_{0},\mu_{0}}(\theta)$`, which minimizes the
oracle efficient one-step risk estimator over `$\mathcal{F}$`". The proofs restate it as "the oracle
empirical risk minimizer `$\theta_{n,0}=\argmin_{\theta\in\mathcal{F}}R_{n,0}(\theta)$` of the
oracle efficient one-step risk estimator `$R_{n,0}$`" (Appendix, proof of Theorem 5).

R_{n,pi,mu} is eq (4), Sec 2.3:
R_{n,pi,mu}(theta) = (1/n) sum_i L_mu(theta, W_i) + (1/n) sum_i Delta_{pi,mu}(O_i; theta),
with Delta_{pi,mu}(w,a,y; theta) = (1/pi(a given w)) sum_m H_{m,mu}(a,w) h_m(theta(w)) {y - mu(a,w)}.
The oracle uses pi = pi_0 and mu = mu_0. For the CATE (Sec 3.1) this is
(1/n) sum_i [theta(W_i)^2 - 2 theta(W_i) chi_0(O_i)], with
chi_0 = mu_0(1,W) - mu_0(0,W) + (2A-1)/pi_0(A given W) (Y - mu_0(A,W)).
So theta_{n,0} is the **least-squares regression over F of the true-nuisance DR pseudo-outcome**:
an oracle DR-learner.

Theorem 5 states norm(theta*_{n,k(n)} - theta_{n,0}) = o_p(E_0^n norm(theta_{n,0} - theta_0)).
In the stated rate the "O_p" is a little-o, rendered by `\mathchoice{...\mathcal{O}}` in the
LaTeX; the PDF glyph is small. Theorem 4 has the form O_p(eps_n) + o_p(n^{-alpha/(2alpha+1)}),
again with a little-o on the second term. Theorem 3 bounds norm(theta_{n,0} - theta_0) =
O_p(n^{-alpha/(2alpha+1)}). Condition C6 is "tight oracle learner rate:
n^{-alpha/(2alpha+1)} / E_0^n norm(theta_{n,0} - theta_0) = O(1)".

**Correction to Sec 4 above**: its table writes Theorem 5 as "= O_p(E norm(theta_n0 - theta_0))"
and Theorem 4 as "O_p(eps_n) + O_p(n^{-alpha/(2alpha+1)})". Both second terms are little-o (o_p).

### A2. The d=20 covariate law: the paper and the code disagree

The paper's LaTeX (App B.2): "The covariate `$W$` is drawn such that `$W/2$` is distributed as a
mean-zero multivariate truncated normal random variable with support `$[-2,2]$`, variances `$1$`,
and covariances `$0.4$`." Read literally, W is in [-4,4], and
`$\mu_{0}(0,w)=(\cos(4w_{1})+\cos(4w_{5})+\sin(4w_{9})+1/(1.5+w_{15})+1/(1.5+w_{10}))/5$` has a
pole inside the support (w = -1.5).

The code (`paper_EPlearner_experiments/code_for_main_experiments_section_7/generate_data_CATE_HighDim.R`,
`sim.CATEHighDim`) does the opposite:

```r
W <- rtmvnorm(n, mean = rep(0, d), sigma = Sigma,
              lower = rep(-2, d), upper = rep(2, d), algorithm = "gibbs")/2
```

Here **2W** is the truncated MVN on [-2,2] (unit variances, 0.4 covariances, before truncation),
so **W is in [-1,1]**. On that support 1/(1.5+w) lies between 0.4 and 2, with no pole. The paper
sentence has the ratio inverted, and the code is the authoritative law. **[derivation]** A cleverly
reproduction should use W = Z/2, Z ~ TMVN_[-2,2](0, Sigma), Sigma_ii = 1, Sigma_ij = 0.4.

The same function differs from App B.2 in four more places. Treat the code as what produced
Figures 3 and 7-8, and say so in any study declaration:
- **Propensity**: `positivity=TRUE` gives logit pi = (W1+W5+W9+W11+W19)/5, and `FALSE` gives /1.3.
  The paper prints only /1.3, although the experiment has moderate and limited overlap arms.
- **Baseline mean**: EY0W adds `(sin(5*W1) + sin(5*W5) + sin(5*W9))/2` to the paper's mu_0(0,w).
- **Noise**: `Y <- rnorm(n, EY0W + A*CATE, 1)` has SD 1. The paper says variance 4.
- **CATEs**: the simple and complex CATEs match the paper (`hard = FALSE`/`TRUE`). The complex one
  is 1 + (sin 4W1 + sin 4W5 + cos 4W9 + 1.5(W15^2 - W10^2))/5.

I did not check the d=3 and CRR generators (`generate_data_CATE.R`, `generate_data_RR.R`) against
B.2. Read them before reproducing those cells.
