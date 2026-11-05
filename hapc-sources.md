# hapc source read: highly adaptive principal components (research session on Eric's machine, 2026-11-05)

Eric (2026-11-05 04:14Z): "consider using the hapc library where hal would be helpful (ep learner,
adaptive tmle)". This file records what hapc is, what its papers prove, and how it could plug
into P1 (EP learner) and X90 (A-TMLE) as an **optional external learner**. It does not change the
standing decision in PRIORITIES.md that HAL itself is out of scope. Files on Eric's machine:
`cleverly-references\hapc\` (`2602.10613v2.pdf`, `2603.18204v1.pdf`, text extracts). **[derivation]**
marks this session's own reasoning.

## 1. The library

| item | value |
| --- | --- |
| name | `hapc`, "Highly Adaptive Principal Components" (R and Python sharing one C++/Eigen core) |
| repo | https://github.com/meixide/hapc, head `54c32338a1471af8adc5b4096175247effd83096` (2026-10-27) |
| author | Carlos García Meixide (ICMAT; Berkeley coauthors on the papers) |
| release | PyPI **2.7.1** (2026-10-23; 2.7.0 was tagged but never published). The development head carries unreleased changes: `norm="sv"` is now a convex ball solver, and an R `hapc.ate.tmle` exists (NEWS.md: "No release has been made") |
| license | MIT. README, PyPI and DESCRIPTION say MIT; the LICENSE file is the R "MIT + file LICENSE" stub (YEAR 2025, COPYRIGHT HOLDER Carlos García Meixide), which is why GitHub shows NOASSERTION |
| Python | `requires-python >=3.8`; deps `numpy>=1.24,<2.3`, `scipy>=1.9` (scikit-learn dropped in 2.7.x) |
| wheels | CPython **3.8-3.12** only (manylinux2014 x86_64, macOS universal2, win_amd64). **No cp313 wheel**: on 3.13 it builds from sdist, which needs C++17, CMake >= 3.15 and Eigen3 |
| R | not on CRAN (crandb: not found); install from GitHub |
| docs | https://hapc.readthedocs.io (Python), pkgdown (R) |

Python API (2.7.1, `python/hapc/`):
- `hapc(X, Y, family, max_degree, npcs, lambda_, norm, predict, center, ...)`: a single-lambda fit.
  `family` is `"gaussian"` or `"binomial"`. `norm` is `"sv"` (PC-HAGL, the default), `"1"`
  (PC-HAL, closed-form lasso) or `"2"` (PC-HAR, closed-form ridge).
- `cv_hapc(X, Y, family, max_degree, npcs, log_lambda_min/max, grid_length, nfolds, norm, predict,
  extend_grid, ...)`: K-fold CV over lambda. It also handles `family="logit-hazard"`, and with
  `extend_grid` it reports whether lambda landed on a grid edge.
- `design_hapc(X, max_degree, npcs, center)` returns `(H, U, d, V)`. `kernel_hapc` returns
  K = H H'. `cross_kernel_hapc(X, Xte, ...)` returns H_te H_tr', which lets new points be
  projected without forming H.
- `hazard_hapc(X, T, Delta, ...)`: a discrete-time logistic hazard via person-period expansion.
- `ate_hapc(W, Y, A, method="undersmooth"|"crossfit")`: an AIPW ATE with HAPC nuisances. The R
  `hapc.ate.tmle` is in the development head only, and NEWS says "No coverage or superiority
  claim is implied".
- **No sample weights and no offset** appear anywhere in the public Python API (grep of
  `core.py`, `cv.py`, `single.py`, `ate.py`). Binomial fits accept soft labels in [0,1]
  (norms "1" and "2") but not weights.
- README caveat: the binomial `norm="sv"` and `norm="2"` paths "still materialise the HAL design and
  do not scale to n ≈ 2000 with p ≈ 30. Prefer `norm = "1"`."

## 2. Papers

### 2a. Wang, Schuler, van der Laan, García Meixide, "Highly Adaptive Principal Component Regression", arXiv:2602.10613 **v2** (2026-05-05; v1 2026-02-11), preprint

- HAL kernel trick (Sec 3): the zero-order HAL design H has p = n(2^d - 1) columns. Its Gram matrix
  has the closed form K(x, x') = sum_i (2^{|S_i(x,x')|} - 1), where S_i(x,x') is the set of
  coordinates with min(x,x')_j >= x_ij (Schuler et al. 2024).
- PCHAL/PCHAR (Sec 4): eigendecompose K = U D U'. The PC scores are Z_k = U_k D_k^{1/2}, and new
  points use the cross-kernel. The basis is **outcome-blind**, depending only on the covariates.
  Theorem 2 gives closed forms:
  - ridge: beta = (D_k + n lambda I)^{-1} D_k^{1/2} U_k' Y;
  - lasso: soft-thresholding, with PC j active iff lambda < sqrt(d_j)|u_j'Y|/n, so lambda gives a
    nested sequence of selected components.
- Tuning (Sec 4.1): lambda is chosen by V-fold CV within each k. k is then chosen by **training**
  risk, and the paper concedes the scheme "is not fully honest" (the PC basis is built once on all
  training rows). Sec 4.2 adds an early-stopped gradient-descent variant.
- Evidence (Sec 5, Table 1): real-data RMSE on 11 UCI sets, n <= 2000, 5 random 80/20 splits. HAR,
  PCHAR and PCHAL are comparable to one another, with XGBoost or RF best on several sets.
  There is **no inference** and no causal use. Rate claims are deferred to 2b (Sec 6).

### 2b. García Meixide, Wang, Schuler, van der Laan, "Highly Adaptive Empirical Risk Minimization with Principal Components", arXiv:2603.18204 **v1** (2026-03-18), preprint, math.ST

- PC working model (Sec 2-3): the n eigenvectors of H'H give n basis functions
  phi~_m = sum_j E(j,m) phi_j, each a combination of HAL splines (zero order or k-th order). The
  regularized MLE over their span takes one of three norms:
  - **PC-HAGL**, which constrains ||beta(alpha)||_1, the implied sectional variation norm (hapc
    `norm="sv"`);
  - **PC-HAL**, which constrains ||alpha||_1 (`norm="1"`);
  - **PC-HAR**, which constrains ||alpha||_2 (`norm="2"`).
- Rates:
  - **Theorem 1** (Assumptions 2-4, approximate sufficiency of the design points) and
    **Theorem 2** (Assumptions 5-7, i.i.d. design points, loss dissimilarity equivalent to
    squared L2): d0(theta_n, psi_N,0) = O_P^+(n^{-2k*/(2k*+1)}), k* = k+1. Zero order gives an
    L2 rate of n^{-1/3} up to logs, as for HAL.
  - **Corollary 1**: PC-HAL needs ||alpha*||_1 = O(1) **and** max |alpha*_j| = O(1/n), which the
    standard lasso does not enforce. PC-HAR needs ||alpha*||_2 = O(n^{-1/2}). Only PC-HAGL controls
    the variation norm by construction (Assumption 7 note).
- Score equations: **Theorem 3** (Sec 6) shows PC-HA solves empirical score equations exactly for
  every direction orthogonal to one constraint direction, and approximately for that direction.
- Plug-in efficiency: **Theorem 4** (Sec 7). A PC-HA plug-in Phi(theta_n) of a pathwise
  differentiable parameter is asymptotically efficient if three conditions hold:
  1. it solves the EIF score to o_P(n^{-1/2}), which "is satisfied if the PC-basis is sufficiently
     rich ... and the regularization parameter allows for adequate fit" (Supplement E);
  2. the plug-in influence curves form a Donsker class;
  3. the remainder is o_P(n^{-1/2}).
- Pointwise inference: **Theorem 5** (Sec 8) gives pointwise asymptotic normality and simultaneous
  bands around the **sparse oracle working-model** target psi_0,n. The variance has no closed form,
  and the paper "recommend[s] using the nonparametric bootstrap" with the PC working model held
  fixed.
- Simulations (Sec 9):
  - 9.1 (norm scaling): PC-HAGL adapts its variation norm with n. PC-HAR settles high ("spectral
    dead weight"). PC-HAL is roughly flat.
  - 9.2 (rates): the expected slopes.
  - 9.3 (plug-in ATE, two covariates, known propensity): CV-selected versus undersmoothed (lambda
    lowered until |P_n EIF| is small).

## 3. Fit to P1 (EP learner) **[derivation]**

| EP role (P1-sources.md Sec 3) | hapc fit | notes |
| --- | --- | --- |
| nuisance mu(a,w), pi(a given w) | **yes**, as an optional candidate learner | `cv_hapc` gaussian for mu (A as a column), binomial `norm="1"` for pi. 2b's Theorems 1-2 give the n^{-1/3}-type L2 rate, meeting EP's C2 (faster than n^{-1/4}) under 2b's assumptions; for PC-HAL that needs Corollary 1's coefficient condition. Cross-fitting stays cleverly's |
| sieve phi_k for the debias step (Algorithm 2) | **possible, not covered by theory** | The leading k HAL principal components of V, built from `design_hapc` or `kernel_hapc` and extended to new points with `cross_kernel_hapc`, give a nested, outcome-blind basis. EP Theorem 2 assumes a **deterministic** sieve with a controlled Lebesgue constant (C3a) and approximation rate (C3b). A W-data-dependent PC sieve meets neither as stated, so a cleverly claim would need its own argument or a study. The debias regression itself (weights 1/pi, offset mu_n) stays in cleverly, because hapc has no weights or offset |
| final-stage learner for the CATE | **yes** | Unweighted least squares of mu*(1,V) - mu*(0,V) on V; `cv_hapc` gaussian fits directly. As with RF and XGBoost in the EP paper, it is outside EP's ERM theorems unless the CV-selected fit is treated as ERM over a fixed-norm class (2b's PC-HAGL is a constrained ERM at fixed C) |
| final-stage learner for the log-CRR | **no** | It needs a weighted logistic regression (weights mu*(1)+mu*(0)) and hapc has no weights. Soft labels do not replace weights |

## 4. Fit to X90 (A-TMLE) **[derivation]**

| A-TMLE role (X90-sources.md Sec 3, Second read (6)) | hapc fit | notes |
| --- | --- | --- |
| nuisances g, theta, Pi, Q~ | **yes**, as optional candidates | Karim (2026) found flexible nuisances, not the dictionary, decided ATE coverage under selective enrollment (X90-sources.md Third read). A HAL-type candidate is exactly what the X90 paper recommends (Sec 7) |
| working-model dictionary for tau_A(W) and tau_S(W,A) | **yes as a basis generator; no as the fitter** | The R-loss fit is a **weighted** least squares of the pseudo-outcome, with weights (A-g)^2 or (S-Pi)^2, and hapc has no weights. Pre-scaling rows by sqrt(w) does not work either, because hapc builds its basis from X. Feasible route: take the leading PC scores of the HAL kernel on W (or (W,A)) from `design_hapc`, then run cleverly's shipped weighted lasso plus relaxed refit on them. That is the X90 construction with a PC-HAL dictionary in place of atmle's enumerated HAL basis, and it keeps the selection inside cleverly, where the EIF and targeting live |
| theory for that working model | **partial** | Ref [9] (ADML, arXiv:2307.12544v2) allows any data-driven working model meeting C1-C4, or E2-E7 for the partially linear R-loss estimator. 2b supplies rates for PC-HA in general losses, and the R-loss is a squared loss under Assumption 5. Nothing proves the oracle-approximation condition (Theorem 1 of the X90 paper, ADML C4/E7) for a lasso over PC scores. It is the same gap as atmle's lasso over enumerated HAL, no better and no worse |

## 5. Costs and risks for cleverly **[derivation]**

- **Python 3.13**: there is no wheel, so CI on 3.13 would build from source (C++17, CMake, Eigen),
  or the extra must be skipped on 3.13.
- **numpy < 2.3**: hapc pins it, while cleverly's dependency floor is numpy >= 1.24 and its
  type-check comments reference numpy 2.5 stubs. Installing hapc would cap numpy for the whole
  environment. This is the main reason to keep it an optional extra and never a core dependency.
- **Compute**: the method needs the n x n kernel and its eigendecomposition, O(n^2) memory and
  O(n^3) time per fit, and per fold if the basis is rebuilt honestly. That is fine at n of a few
  thousand and heavy at n near 10^4 (about 0.8 GB per kernel).
- **Maturity**:
  - Both papers are preprints, and 2b is v1.
  - The released 2.7.1 `norm="sv"` differs from the development head's convex-ball solver.
  - The binomial "sv" and "2" paths don't scale.
  - 2.7.0 changed binomial outputs incompatibly.
  - Pin an exact version in any extra.
- **No weights or offsets**: hapc cannot be the fitter in any step whose loss is weighted. That
  covers EP's debias and CRR stages and A-TMLE's R-loss and Pi fluctuation. It fits as a nuisance
  learner, a CATE final-stage learner, and a basis generator.

## 6. Proposed use

1. Add hapc as an **optional extra** learner (the `cleverly[hapc]` pattern of "Add an optional
   dependency"), offered as an unweighted regression and classification candidate for nuisances and
   for EP's CATE final stage. Pin `hapc==2.7.1`, skip it on Python 3.13 until a wheel exists, and
   keep it out of the default library so numpy is not capped.
2. For X90, optionally offer a "PC-HAL dictionary" working-model basis (leading HAL principal
   components on W or (W,A)) beside the main-terms and spline dictionaries, with the lasso, refit,
   EIF and targeting still done by cleverly. Any claim needs a study cell where the bias is not in
   the main-terms span (scenarios like (c), (d)). Ref [9] gives no lasso-specific guarantee.
3. Do not use hapc's `ate_hapc` or `hapc.ate.tmle` as validation comparators. The author marks the
   TMLE as exploratory, with no coverage claim.
