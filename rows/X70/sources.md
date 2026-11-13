# X70 source read: Stitelman, De Gruttola and van der Laan (2012); Rytgaard, Gerds and van der Laan (2022)

First-hand read on Eric's machine, 2026-11-13, for the coordinator's X70 brief. Files are in
`cleverly-references\X70\`. **[derivation]** marks this session's own reasoning, never a source's
claim. "Not read" means exactly that, and nothing below rests on it. Locators are each paper's own
page, section and display numbers. In Rytgaard et al. the text layer lost the symbol for the covariate process and its counting process; it is written `ℓ` (`N^ℓ`, `λ^ℓ`) here.

| # | paper | version read |
| --- | --- | --- |
| 1 | Stitelman O, De Gruttola V, van der Laan MJ (2012), "A general implementation of TMLE for longitudinal data applied to causal inference in survival analysis", *Int J Biostat* 8(1), Article 26, doi:10.1515/1557-4679.1334 | **Published version** (De Gruyter, open access, pp. 1-37). The Berkeley technical report it cites (Stitelman, De Gruttola and van der Laan 2011) was **not** read. |
| 2 | Rytgaard HC, Gerds TA, van der Laan MJ (2022), "Continuous-time targeted minimum loss-based estimation of intervention-specific mean outcomes", *Ann Statist* 50(5):2469-2491, doi:10.1214/21-AOS2114 | **Published version** (Project Euclid, main text, pp. 2469-2491). The Supplementary Material (S1-S3) was **not** obtained. The arXiv v1 (2105.02088, 5 May 2021) was read for the appendix material the published text points to (notably the targeting-algorithm detail, arXiv Appendix C.2). Numbering and wording of arXiv v1 may differ from the published supplement. |

## 1. Stitelman, De Gruttola and van der Laan (2012)

### (a) Data structure, node order, types of L

- **Data (§2, pp. 5-6).** `O = (W, A(0), then for t = 1, ..., k-1: Y(t), CD4(t), VL(t), Ac(t); Y(k))`.
  Baseline covariates `W`; a **single binary baseline treatment** `A(0)` (efavirenz versus nevirapine, randomized); a
  death process `Y(t)` that jumps once from 0 to 1; time-varying `CD4(t)` and `VL(t)` (continuous processes); a censoring process
  `Ac(t)` that jumps once from 0 to 1. The time ordering is stated on p. 6:
  `W → A → Y(1) → CD4(1) → VL(1) → Ac(1) → ... → Y(k-1) → CD4(k-1) → VL(k-1) → Ac(k-1) → Y(k)`.
  Within an interval the order is **event, then covariates (CD4 before viral load), then censoring**. `t = k` is the time of interest.
  Nodes in bold in the paper (treatment and censoring) are the intervention nodes.
- **Types of L.** Binary, ordered categorical and continuous are discussed; **continuous time-varying covariates are discretized
  into ordered categories** (p. 11): each of `CD4(t)` and `VL(t)` "was divided into three ordered categorical levels" (CD4 cut points 200 and 400;
  viral load cut points 400 and 2000, p. 12). "The number of levels chosen and their cut points should be based on subject matter knowledge of the observed
  process, or one could adaptively select the number of levels using cross-validation." Continuous variables in `W` "may remain continuous."
- **Factorization of a multi-level or multivariate L (pp. 11-13).** Each ordered categorical process is written as **hazards of its levels**:
  `CD4(t,1) = 1(CD4(t) <= 200)`, `CD4(t,2) = 1(200 < CD4(t) < 400)`, the third indicator is implied; the hazard of level 2 is
  `P(CD4(t,2) = 1 | CD4(t,1) = 0, ...)`. Hence every factor of `Q_0` is a **binary** conditional distribution `L(t, j, l)`, with `t` the time,
  `j` the process (event, CD4, viral load, so `n(t) = 3` in the Tshepo analysis) and `l` the level (display (3), (4); `n(t,j)` levels). Several processes at one time
  are ordered (CD4 then viral load) and each is factorized separately. The censoring mechanism `g_Ac(t)` is **not** factorized and may use the continuous
  CD4 and viral load (p. 20).

### (b) Targets, regimens, contrasts

- **Target (§2, pp. 8-9).** The treatment-specific survival curve `Ψ_a(P) = P_{A=a, Ac(t)=0}(Y(k) = 0)`, the survival probability past `k` under
  `A = a` and no censoring (g-computation formula, display (2)). Contrast: the **risk difference** `RD = Ψ_1 - Ψ_0` (footnote 3: ratios or averages over
  `t` are possible). The paper's §5 also reports effect modification by gender.
- **Regimens.** **Static** baseline treatment only, with no censoring. Dynamic regimens and time-dependent treatment are mentioned for the general method (pp. 4, 32-34:
  "The TMLE presented here generalizes to ... any other multiple time point intervention", "a time-dependent treatment or exposure") but are **not derived, implemented or simulated** here. The Discussion
  (p. 34) says the generalization to general longitudinal structures and marginal structural working models for static or dynamic interventions is in "the Appendix to our earlier technical report".

### (c) Likelihood factorization: what is fluctuated

- **Display (1), p. 7.** `P(O) = P(W) P(A | W) Π_{t=1}^{k-1}[P(Y(t) | Pa) P(CD4(t) | Pa) P(VL(t) | Pa) P(Ac(t) | Pa)] P(Y(k) | Pa)`. `Q` is the non-bold part (`W`, `Y`, `CD4`, `VL`); `g` is
  the bold part, treatment and censoring (the "coarsening factor", p. 7).
- **Fluctuated:** every binary factor `Q_{L(t,j,l)}` for `t >= 1` (the death hazard, the CD4 level hazards, the viral-load level hazards), p. 14.
  **Not fluctuated:** `Q_{L(0)}` (the empirical distribution of `W`, because "fluctuating the estimate would result in the same estimate", p. 19; the fluctuation parameter `ε_0`
  is zero, p. 19) and **`g`** (`g_A(0)` and `g_Ac(t)`), which is estimated once and enters through the weights.

### (d) The EIF and clever covariates

- **EIF (Appendix A, p. 37).** `D(Q, g) = (D_IPCW | T_Q) = D_0 + Σ_{t,j,l} D_{tjl}`, with `D_0 = P[L^{a,0}(K+1,1,1) = 0 | A = a, L(0)]` (as printed, with no centering term) and
  `D_{tjl} = C_{tjl}(Q, g)[L(t,j,l) - Q_{L(t,j,l)}(1 | Pa(L(t,j,l)))]`, the projection of `D_IPCW(O) = 1(A=a) 1(C>K) 1(T>K) / (g_A(0)(a) Π_{t=1}^K g_Ac(t)(0 | Pa))` onto `T_Q` (also p. 10).
- **Clever covariate, factorized (body displays (6), (7), p. 14; Appendix displays (8), (9), p. 37).** `C_{tjl}(Q, g) = C_{tjl}(Q) C_{tjl}(g)` with
  `C_{tjl}(Q) = P[L^{a,0}(K+1,1,1) = 0 | L(t,j,l) = 1, Pa(L(t,j,l))] - P[L^{a,0}(K+1,1,1) = 0 | L(t,j,l) = 0, Pa(L(t,j,l))]` and
  `C_{tjl}(g) = 1(A = a) 1(C > t-) / (g_A(0)(1 | L(0)) Π_{s=1}^{t-1} g_Ac(s)(0 | Pa(Ac(s))))`. The paper notes (p. 14) that the **factorization into a `Q` part and a `g` part "is not stressed in van der Laan (2010a)"**
  and is what makes the later speed-up possible. The printed `g_A(0)(1 | L(0))` in `C(g)` is as printed; the text elsewhere says `g_A(0)(a)`.

### (e) The fluctuation

- **Form (p. 14).** `logit Q_{(t,j,l),n}(ε) = logit Q_{(t,j,l),n} + ε_{t,j,l} C_{tjl}(Q_n, g_n)`: **one `ε` per binary factor (per node), not shared**, fit by a logistic parametric submodel
  (the paper uses "the negative log-likelihood loss", p. 17).
- **Iteration: one backward pass, no iteration.** The scheme (pp. 14, 17-18) "first updates the last factor, and then proceeds backwards which converges to `P*_n` in one set of updates through the M nodes";
  `Q^1_n, ..., Q^M_n` are M successive updates and "the first J-1 factors in the update are still equal to" the initial ones. The clever covariate at a node depends on `P_n` only through the nodes that follow it,
  which are already updated. There is **no stopping rule** because there is no outer loop.
- **Horizons.** `C_{tjl}(Q)` is defined for one terminal event `L^{a,0}(K+1,1,1) = 0`, so the algorithm targets **one horizon `k` at a time** (the estimator is computed at `t_0 = 3` in the simulations, p. 22).
- **Weighted-loss version actually used (§3.3, pp. 19-20).** `C_{tjl}(g)` is moved from the clever covariate into the **observation weight** of the loss,
  `L_g(Q) = -log Q_{L(0)} - Σ_{tjl}{log Q_{tjl}} C_{tjl}(g)`, and the covariate becomes `C_{tjl}(Q_n)` alone:
  `logit Q_{(t,j,l),n}(ε) = logit Q_{(t,j,l),n} + ε_{t,j,l} C_{tjl}(Q_n)` for each of the three processes (p. 19). The authors state that the weighted loss and submodel "map into the same desired score ... at zero fluctuation"
  as the unweighted ones (p. 20). The advantage is that `C(g)` needs evaluating only at observed histories, not at all histories (p. 20).

### (f) Computing the plug-in and the conditional expectations

- **Exact expression (display (5), p. 13).** `Ψ(Q_0) = E_{L(0)} Σ_{L(k,1,1) = 0} Π_{t=1}^k Π_j Π_l Q_{L(t,j,l),a,0}(...)`, "where the sum is taken over all possible combinations of variables ending in `L(k,1,1) = 0`".
- **Why not enumeration or Monte Carlo (§3, p. 15).** Evaluating the integral "over a very large number of possible combinations of the binary factors in both the evaluation of `Ψ(Q_n)` and the clever covariates" is
  exponential in `k` and in the number of intermediate variables; "Various numerical integration procedures may be employed, including Monte Carlo simulation. However, these methods are computationally expensive".
  **No Monte Carlo draw count is given, and none is used.**
- **What is done instead (§3.1-3.2, pp. 16-19).**
  1. A **Markov-type restriction on `Q_n`** (§3.1): each `L(t,j,l)` depends on the history only through not being censored or dead, the baseline `W`, and the **most recent** CD4 and viral load
     (explicit forms on p. 17: `P(Y(t) | Ābar(t-1) = 0, Ȳ(t) = 0, W, CD4(t-1), VL(t-1))`, and so on). Then each conditional probability has "only few possible realizations", so the number of values to integrate over in `C(Q_n)` is
     "linear in the number of binary variables". The authors say the Markov degree could be relaxed (more time points, summaries such as a slope) and chosen by cross-validation (p. 17).
  2. **Backward passing with iterated conditional expectations** (§3.2, pp. 17-19): the clever covariate of a node is computed as a simple iterated conditional expectation from the already-evaluated expectations of the nodes that follow and the
     newly updated conditional probability of the current node: `P(L^{a,0}(K+1,1,1) = 0 | O(k-1), Pa) = Σ_{o(k)} P(... | O(k) = o(k), Pa(O(k))) P(O(k) = o(k) | Pa(O(k)))`; for a censoring node the
     sum collapses to the intervened value 0. The final step gives `P(L^{a,0}(K+1,1,1) = 0 | W, A = a)` for every observed `W`, and "the empirical mean of the latter is now the TMLE" (p. 19).
  3. **Weighted loss** (§3.3, above).
  So the conditional expectations are computed by **exact summation over the (few) categorical states within the Markov structure**, not by enumeration over full covariate paths and not by Monte Carlo.

### (g) Inference conditions, double robustness, variance, theorem

- **No theorem is stated.** The paper relies on the general TMLE theory (van der Laan and Rubin 2006; van der Laan and Rose 2011; van der Laan 2010a), cited for the statement that the update "ensures that the estimates ... solve the efficient influence curve equation" (p. 10).
- **Claims (abstract, p. 1; Discussion).** The TMLE is "a double robust locally efficient substitution estimator that will be consistent and asymptotically linear if either the censoring mechanism is consistently estimated, or if the maximum likelihood based
  estimator is already consistent"; "under the independent censoring assumption ... this TMLE is always consistent and asymptotically linear". No remainder or rate condition is given.
- **Variance.** Wald-type confidence intervals "constructed by relying on the fact that the TMLE solves the efficient influence curve estimating equation" (p. 26) and "influence curve based standard errors"; "For more details concerning these confidence intervals see
  Stitelman, De Gruttola, and van der Laan (2011)" (the technical report, **not read**). The estimator of the IC is not written out in this paper.
- **Stability.** If a subject's censoring probability approaches 1, "large values of the fluctuation parameters" enter on the logistic scale, so predicted probabilities "can at most ... approach 1 or 0" (p. 33).

### (h) Simulations

- **Design (§4, pp. 21-28).** `O = (W(0), A(0), N(1), W4(1), W5(1), A(1), ..., N(K+1))`, `W(0)` five baseline covariates (truncated multivariate normal, covariance 1 on the diagonal, 0.2 off, truncated at ±2), randomized `A(0)` with probability 0.5, continuous time-varying `W4(t)`, `W5(t)`, event indicator `N(t)`, censoring `Ac(t)` (all
  given by logistic or linear laws; the printed coefficients have lost their decimal points in the text layer and are not transcribed). **`n = 500`, 500 simulated data sets, `t_0 = 3`, true `S_1(t_0) = 0.469`.** The conditional distributions of the time-varying covariates are estimated **inconsistently** by discretizing them into binary indicators with logistic parametric fits, while the
  censoring and failure-time intensities are consistent.
- **Competitors.** Baseline TMLE, baseline IPCW, baseline A-IPCW, time-dependent TMLE, time-dependent IPCW, and a time-dependent estimating-equation estimator ("EE") built from the same EIC representation.
- **Results, coverage of 95% IC-based Wald intervals (Tables 1-4).**
  Informative censoring (Table 1): low, TD-TMLE 0.942, EE 0.942, IPCW 0.986; high, TD-TMLE **0.898**, EE 0.898, IPCW 0.996 (MSE of the baseline estimators over 13 times the TD-TMLE's in the high case; TD-TMLE's MSE about 75% below the EE's).
  Modified informative censoring (Table 2): low 0.960, 0.960, 0.974; high 0.960, 0.960, **0.000** (IPCW mean estimate 0.174 against 0.469). Independent censoring (Table 3): none 0.952, 0.952, 0.990; medium 0.960, 0.960, 0.996; high 0.988, 0.988, 0.978; the TD-TMLE is about 1.8 times as efficient as the baseline TMLE and
  the EE's MSE is about 2.25 times the TD-TMLE's in the high-censoring case. Both initial estimators misspecified (Table 4, §4.3): with `W4` removed TMLE and EE coverage 0.900 with mean SE 0.034 against 0.063 for EE; with both `W4` and `W5` removed the EE mean estimate is 1.243 (outside the parameter range) while the TMLE's is 0.462, and the IC-based SE
  "blows up" for both (coverage 1, "useless in practice"); the authors suggest a nonparametric bootstrap would "still produce reasonable confidence intervals".
- **Tshepo analysis (§5, pp. 28-31):** 650 subjects, six cART regimens; TD-TMLE and baseline TMLE give similar point estimates; the double robust estimators have much smaller SEs than IPCW.

### (i) Stated computational limits

- The unmodified algorithm's cost grows **exponentially** with the number of time points and binary factors and "makes it impossible to implement with even a reasonable amount of these factors" (p. 15); the three adjustments (Markov restriction, ICE backward pass, weighted loss) make it **linear** in the number of binary factors (p. 20). The authors name "the more complex method" as the one limitation relative to IPCW (p. 34). No run times are tabulated.

## 2. Rytgaard, Gerds and van der Laan (2022)

### Setting and what is targeted

- **Data (§2.1, pp. 2472-2474).** A continuous-time counting-process model on `[0, τ]`: baseline `L_0`; counting processes `N^a` (treatment monitoring), `N^ℓ` (covariate changes), `N^c` (censoring), `N^d` (death); treatment `A(t)` (finite set) changes only at `N^a` jumps, covariates `L(t)` (compact subset of `R^d`) at `N^ℓ` jumps; outcome `Y` at `τ`. Subjects have finitely many monitoring times.
  The history up to each jump is `F_{t-}`.
- **Target (§2.4, p. 2476, display (8)).** `Ψ^G(P) = E_{P^G}[Y]`, here `Y = N^d(τ)` (risk of death by `τ`), under a regime `G = (π_t, λ^c)` for the interventional part, **dynamic regimes allowed** (§2.2); the simulations contrast "always treat" with "never treat", both with no censoring (§9.2). Identification: Assumption 1 (positivity, `P_{Q,G} << P_{Q,G_0}`) and Assumption 2 (no unmeasured confounding at each treatment time `T^a_k`).

### How time-varying covariates enter the targeting

- **The covariate density is not targeted.** The paper parametrizes the target by **iterated conditional expectations `Z`** (§3, displays (9)-(11), Lemma 1, p. 2478): `Z^G_t = E_{P^G}[Y | L(t), N^ℓ(t), N^a(t), N^d(t), F_{t-}]`
  and `Z^G_{t,L(t)} = E_{P^G}[Z^G_t | N^ℓ(t), N^a(t), N^d(t), F_{t-}]` (covariate `L(t)` integrated out). The target is a functional of `Z = (Z_t, Z_{t,L(t)}, λ^ℓ, λ^a, λ^d)` and of `G`.
  §5 (p. 2481): "Here we focus on `Z` rather than the full likelihood so that we can avoid targeting the conditional density of the potential high-dimensional `L(t)`." The discrete-time approach of Stitelman et al. (2012) and van der Laan (2010a), which targets **every** likelihood factor, is named there as the alternative they do not take.
  The Discussion repeats it (p. 2489): "our targeting algorithm does not depend on the conditional density `μ_t` of the covariates `L(t)` ... it can be a big advantage to avoid estimation of `μ_t` altogether".
- **What is fluctuated (§5-§7).** Only (i) `Z^G_{t,L(t)}`, by a logistic submodel with the **clever weight** `h^G_t` and the log loss indexed by `Z^G_t` (§5.1, p. 2481), and (ii) the **intensities `λ^x` for `x = ℓ, a, d`** (the covariate-change, treatment-monitoring and death intensities), each by a proportional-hazards-type submodel
  `dΛ^x(t; ε) = dΛ^x(t) exp(ε h^G_t h^x_t)` with a partial log-likelihood loss (§5.2, display (20), p. 2482). **Not fluctuated:** the interventional part `G = (π_t, λ^c)`; it enters through the clever weights, and the censoring intensity is estimated and held fixed.
- **Clever weights and covariates (displays (15)-(18), p. 2481).** `h^G_t = Π_{s<t} dG*_s/dG_s` (Radon-Nikodym derivative, depends on `G` only); `h^ℓ_t = E_{P^G}[Y | N^ℓ(t)=1, F_{t-}] - E_{P^G}[Y | N^ℓ(t)=0, F_{t-}]`;
  `h^a_t` the same with `N^a`; `h^d_t = 1 - E_{P^G}[Y | N^d(t) = 0, F_{t-}]`; all depend on `Z` only.
- **Canonical gradient (Theorem 1, pp. 2477-2478; in the targeting form, display (19), p. 2481).** `D*(P) = Z_{t=0} - Ψ^G(P) + ∫ h^G_t (Z^G_t - Z^G_{t,L(t)}) dN^ℓ(t)` plus, for `x ∈ {ℓ, a, d}`, `∫ h^G_t h^x_t (dN^x(t) - dΛ^x(t))`.

### How the conditional expectations in the clever covariates are computed

- **Main text (§7, p. 2484).** At each ordered event time `t_r`, from the current estimators build `Z_{t_r}`, `Z_{t_r,L(t_r)}` (displays (22), (23)) and the further expectations `E[Y | N^a(t_r), N^d(t_r), F_{t_{r-1}}]`, `E[Y | N^d(t_r), F_{t_{r-1}}]`, `E[Y | F_{t_{r-1}}]` (displays (24)-(26)); "a more detailed description of this procedure is given in Section S3.2 of the Supplementary Material", which was **not obtained**.
- **From arXiv v1, Appendix C.2 (pp. 54-56), read.** With `Z^G_{t_r,N^ℓ(t_r)}`, `Z^G_{t_r,N^a(t_r)}`, `Z^G_{t_r,N^d(t_r)}` defined by what was last integrated out over `(t_{r-1}, t_r]` (displays (51)-(55)), the clever covariates are computed as differences of these
  (`ĥ^ℓ_{t_r,m} = Σ_{δ=0,1}(2δ-1) Ẑ_{t_r,L(t_r),m}(N^ℓ(t_r) = N^ℓ(t_{r-1}) + δ)` and likewise for `a`; `ĥ^d_{t_r,m} = 1 - Ẑ_{t_r,N^a(t_r),m}(N^d(t_r) = 0)`). After an update step, the updated `Ẑ_{t_r,L(t_r),m+1}` is propagated backwards **by integrating out** `N^ℓ(t_r)` with the updated `λ̂^ℓ_{m+1}`, then `N^a` with `λ̂^a_{m+1}`, then `N^d` with `λ̂^d_{m+1}`, and finally `N^c(t_{r-1})` and `A(t_{r-1})` according to `dG` (e.g. with no censoring and `A = a*`:
  `Ẑ_{t_{r-1},m+1} = Ẑ_{t_r,N^d(t_r),m+1}(N^c(t_{r-1}) = 0, A(t_{r-1}) = a*)`). So the expectations are computed by **backward recursion over the observed event times with the pooled regressions and intensities**, with no Monte Carlo draws and no enumeration of covariate paths. The initial `Ẑ` are regressions (logistic or squared error, HAL via `hal9001` in the paper's code, arXiv App. C.4) of the iterated outcomes, pooled over `t`.

### Treatment at several times

- Interventions are on the treatment **decision** `π_t` at every treatment monitoring time `T^a_k` (and on censoring), with `N^a` and `N^ℓ` left to occur naturally (§1.1, p. 2472; §2.2). The Discussion adds that intervening on the monitoring intensity `λ^a` is possible: "the targeting procedure remains the same, although, for the latter, `λ^a` is taken out of the non-interventional part, and thus out of the targeting procedure"
  (p. 2488). Stochastic and optimal interventions are listed as future work. **A modified treatment policy or a density-ratio weight is not treated** (the clever weight is `Π dG*/dG` for the regimes defined in §2.2, with the simulations using deterministic always/never treat).

### Theorem and conditions

- **Theorem 2 (§4, pp. 2479-2480).** If an estimator `P̂_n` satisfies `P_n D*(P̂_n) = o_P(n^{-1/2})` and **Condition 1:** `R_2(P̂_n, P_0) = o_P(n^{-1/2})`, **Condition 2:** `D*(P̂_n)` lies in a Donsker class and `P_0(D*(P̂_n) - D*(P_0))² → 0` in probability, then `Ψ^G(P̂_n) - Ψ^G(P_0) = P_n D*(P_0) + o_P(n^{-1/2})`: asymptotically linear with IC `D*(P_0)`, hence efficient.
  The expansion is `Ψ^G(P) - Ψ^G(P_0) = -P_0 D*(P) + R_2(P, P_0)` (display (12)).
- **Remainder (display (13)).** `R_2(P, P_0) = ∫ Y ((ḡ_{0,t} - ḡ_t)/ḡ_t) Π_{s<t} dG_s Π_{s<t} dQ_{0,s}(dQ_{0,t} - dQ_t) Π_{s>t} dQ_s`, with `ḡ_t = Π_{s<t} g_s`. **Remark 1:** it has a **double robustness structure**, `R_2 = 0` if `ḡ_t = ḡ_{0,t}` or `q_t = q_{0,t}`; for `ḡ_t` bounded away from zero, Cauchy-Schwarz gives
  `∫_0^τ ‖ḡ_{0,t} - ḡ_t‖_{P_0} ‖q_{0,t} - q_t‖_{P_0} dt` (using `Y ∈ [0, 1]`), so `o_P(n^{-1/2})` follows if both parts are estimated faster than `o_P(n^{-1/4})`. **Remark 2:** Donsker conditions (supplement S2.1) rest on a finite number of monitoring times per subject; càdlàg functions with finite variation form a Donsker class.
- **HAL (§6, pp. 2482-2483).** Under càdlàg parametrizations with bounded sectional variation norm, HAL estimators attain `n^{-1/4}` (improved `n^{-1/3}(log n)^{d/2}`, Bibaut and van der Laan 2019), giving Conditions 1 and 2; "the aim of introducing HAL estimation is mainly theoretical". A super learner containing HAL "will converge at the same rate".
- **Variance (§8, display (27), p. 2485).** `σ̂²_n := P_n(D*(P̂*_n))²`, Wald intervals from `N(0, P_0 D*²(P_0))`.
- **Targeting iteration (§7.3, p. 2484).** Update steps for `Z_{t,L(t)}` and the intensities alternate and **iterate** `m = 0, 1, 2, ...` until `|P_n D*(Ẑ^m_n, Ĝ_n)| <= s_n` with `s_n = o_P(n^{-1/2})`, for example `s_n = σ̂_n/(n^{1/2} log n)`.

### Simulations (§9, pp. 2485-2488)

- Setup: `n = 1000`, `M = 1000` repetitions; logistic data laws, `L_0 ∈ {1, ..., 6}`, binary `A(t)` and `L(t)`, time-dependent confounding of treatment and censoring; follow-up `τ` = 5, 30, 50, 100 days with about the same number of monitoring times per subject (so more days means fewer events per grid time). Contrast `ψ_0 = ψ^1_0 - ψ^0_0`.
- **Table 1 (p. 2487):** at `τ = 5`, 30, 50: LTMLE coverage 0.941, 0.972, 0.986 with `√MSE` 0.034, 0.048, 0.039 and mean `σ̂` 0.034, 0.051, 0.052 (the SE "completely off" at `τ = 50`); the continuous-time TMLE 0.947, 0.956, 0.953 with `√MSE` 0.033, 0.034, 0.035 and `σ̂` 0.033, 0.035, 0.034; bias at most 0.001.
- **Table 2:** `τ = 30, 50, 100`, correctly specified initial estimation: coverage 0.956, 0.953, 0.945, `√MSE` about 0.034-0.035; misspecified (time-varying variables left out of the outcome process): 0.936, 0.955, 0.944, with bias of the initial estimate 0.019, 0.013, 0.001 corrected to 0.000-0.001 by targeting.
- Stated conclusions (§9.4): IC-based intervals have valid coverage when initial estimation is correctly specified; the new algorithm "produces similar results to the existing LTMLE for the settings where LTMLE applies. When `τ` gets larger ... LTMLE breaks down"; misspecification of the `Q` part is corrected by targeting.

### Discrete-time remarks

- Introduction (p. 2471): "While the theory and asymptotic performance of LTMLE remain valid on any arbitrarily fine time-scale as long as it is discrete", the limitation of LTMLE "is that one needs sufficiently many events at each time-point to fit the regressions. In contrast, our method can be applied when there are monitoring times with few events, or just one event." The framework "covers both the continuous and the discrete-time case, where intensities of monitoring times are modeled separately and the regression approach can be used to deal with high-dimensional covariates."
- Discussion (p. 2488): "In a sense, the estimation procedure we have presented amounts to doing a sequential regression for each infinitesimal time interval, but simultaneously by pooling over all `t`."

## 3. How the two papers differ on the X70 questions (summary)

| question | Stitelman et al. 2012 | Rytgaard et al. 2022 |
| --- | --- | --- |
| time-varying `L` in targeting | every discretized binary level factor of `L` is **fluctuated**, backward, once | `L`'s density is **not** targeted; `Z_{t,L(t)}` and the monitoring and death intensities are fluctuated |
| clever covariate | `C(Q)·C(g)`, `C(Q)` a difference of probabilities of `L^{a,0}(K+1,1,1) = 0` given the node 1 or 0; `C(g)` moved into a weight | clever weight `h^G_t` (from `G`) times clever covariates `h^ℓ, h^a, h^d` (differences of `E[Y | ...]`) |
| expectations computed | iterated conditional expectation backward pass over binary nodes, Markov restriction, exact summation; no Monte Carlo | backward recursion over event times, integrating out `N^ℓ`, `N^a`, `N^d`, then `N^c`, `A` by the intensities and `dG`; no Monte Carlo |
| iteration and stopping | single backward pass, no stopping rule | iterate targeting steps until `|P_n D*| <= s_n = o_P(n^-1/2)` |
| horizons | one horizon `k` per run | a single end-of-follow-up `τ` |
| theorem | none; claims in prose | Theorem 2 with a double-robust remainder and Donsker conditions |
| treatment | binary baseline, static | decisions at every monitoring time, dynamic regimes in the formulation, deterministic always/never in the simulations; no MTP or density ratio |
| inference | IC-based Wald; details in the unread technical report; SE blows up when both initial fits are wrong | IC-based Wald from `P_n(D*)²` |

## Not read

The Berkeley technical report of Stitelman, De Gruttola and van der Laan (2011); the Supplementary Material of Rytgaard et al. (2022), sections S1 (proofs of Theorem 1 and Lemma 1), S2 (HAL conditions) and S3.2 (computation), read only through the matching arXiv v1 appendix C.2; arXiv v1 appendices B (HAL conditions) and the proofs; van der Laan (2010a), "Targeted maximum likelihood based causal inference, Parts I and II" (cited by both).
