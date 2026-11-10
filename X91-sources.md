# X91 source read: survival estimands (research session on Eric's machine, 2026-11-07)

First-hand read on Eric's machine for the brief `X91-research-brief.md` (branch
`claude/project-thread-9h4v0k`, e24af0a). Files are in `cleverly-references\X91\` (PDFs and
`pdftotext -layout` extracts). **[derivation]** marks this session's own reasoning. "Abstract only"
means only the abstract was read (via OpenAlex or arXiv metadata), never the paper.

**Access.** The De Gruyter, PMC and bepress copies sit behind bot-check pages ("Just a moment",
"Preparing to download"). This session did not try to get around them, so items 2 and 3 are read
from arXiv, not the DOI version. Eric downloaded item 1's open-access PDF in his browser
(`cleverly-references\X91\stitelman2010.pdf`), and section 1 is read from it.

| # | source | version read | published version | TMLE? |
| --- | --- | --- | --- | --- |
| 1 | Stitelman and van der Laan (2010), C-TMLE for time to event data | **published version** | Int J Biostat 6(1), Art. 21 (2010), doi:10.2202/1557-4679.1249 | **yes**: TMLE and C-TMLE |
| 2 | Young, Stensrud, Tchetgen Tchetgen and Hernán (2020) | arXiv:1806.06136**v3** (7 Nov 2019) | Stat Med 39(8):1199-1236, doi:10.1002/sim.8471; author manuscript PMC7811594 (blocked) | **no**: parametric g-formula and IPW |
| 3 | Stensrud, Young, Didelez, Robins and Hernán (2022) | arXiv:1901.09472**v3** (13 Feb 2020) | JASA 117(537):175-183, doi:10.1080/01621459.2020.1765783 | **no**: parametric g-formula and two IPW estimators |
| 4 | Stensrud, Hernán, Tchetgen Tchetgen, Robins, Didelez and Young (2021) | **published version** (Springer open access; Lifetime Data Anal 27(4):588-631) | doi:10.1007/s10985-021-09530-8 | **no**: g-formula and weighted estimators; EIF estimators named as future work |
| 5 | Wang, van der Laan, Petersen, Gerds, Kvist and van der Laan, "TMLE for longitudinal mediation analysis" | arXiv:2304.04904**v1** (11 Apr 2023) | J Causal Inference 13(1):20230013 (2025), doi:10.1515/jci-2023-0013 (not reachable) | **yes**: iterative and one-step TMLE |
| 6a | Díaz (2019), "Statistical inference for data-adaptive doubly robust estimators with survival outcomes" | arXiv:1709.00401**v3** (29 Jan 2019) | Stat Med 38(15):2735-2748, doi:10.1002/sim.8156 | **yes**: drift-corrected TMLE |

Section and equation numbers in the brief for items 2 and 3 were checked against the arXiv text.
Item 2's numbering matches the brief. Item 3's does not (section 3 below). Journal numbering can
move (memory note "preprint-and-published-section-numbers-differ").

## Answers in brief

| brief item | finding |
| --- | --- |
| 1 Stitelman and van der Laan 2010 | Target ψ_a(t_k) = Pr(T_a > t_k) (4), with RD, RR and RH contrasts (5)-(7). The TMLE fluctuates the logit event hazard with the clever covariate h_a (11), iterated (16); g is not updated. The C-TMLE greedily adds main terms to the treatment **or** the censoring mechanism; its loss is a penalized log-likelihood (24), and V-fold CV chooses the number of moves. Inference: the empirical variance of the EIF (19)-(20), with no theorem; bootstrap offered. Simulations: n = 500, 500 replications, positivity (ETA) violations. Node order: the event comes before censoring within an interval. |
| 2 Young et al., eliminated competing events | Risk under elimination, eq (5); direct effect (6); identification (20)-(22); g-formula (23); IPW form (24)-(25), treating the competing event exactly like loss to follow-up; estimators (36) and (37) in Sec 8.1. Node order: (C_{k+1}, D_{k+1}, Y_{k+1}) then L_{k+1}. Not a TMLE. For DR estimators, Sec 8.1 points to earlier work that treats the competing event "like loss to follow-up". |
| 3 Stensrud et al. 2022, separable effects | In arXiv v3 the separable-effect g-formula is **(8)** in Sec 5.2; **(5) is the estimand** Pr(Y^{aY,aD}_{k+1} = 1). With censoring, (10) in Sec 5.4. Conditions: exchangeability, consistency, positivity (6) and (7), dismissible components Δ1, Δ2 (Sec 5.1). The treatment is split into A_Y and A_D (A ≡ A_Y ≡ A_D observed). Baseline L only. Not a TMLE. |
| 4 Stensrud et al. 2021, time-varying common causes | Confirmed in the published text: Sec 6.2, eq **(19)**, with a user-chosen partition L_k = (L_{Y,k}, L_{D,k}) under the assumed order (L_{D,k}, L_{Y,k}); dismissible conditions (14)-(17); strong positivity (18); censoring version (20); weighted estimators (21) and (22), Sec 7; sensitivity analysis Sec 7.3 and App F. Not a TMLE. |
| 5 Wang et al. | **Not a separable-effects paper.** It is a TMLE of longitudinal natural direct and indirect effects defined by random (stochastic) interventions on the mediator, with sections on right censoring (2.2) and competing risks (2.3). The words "separable" and "dismissible" never appear. Its EIC (Thm 3.2), iterative TMLE (5.1), one-step TMLE (5.2), conditions B1-B3 and simultaneous bands (5.3), and multiple robustness (Sec 7) are recorded below. |
| 6a DR inference (Benkeser et al. 2017) on censored survival | **Exists**: Díaz (2019) gives a drift-corrected TMLE of the treatment-specific survival P(T¹ > τ) in discrete time with right censoring, asymptotically normal at √n when one of {propensity and censoring} or {hazard} is consistent at o_P(n^{−1/4}) (Thms 1-3; cross-fitted version Thm 3). Point treatment, one arm, no competing events. |
| 6b adaptive truncation (Ju, Schwab and van der Laan 2019) on censored survival | **Nothing found.** No citing work of Ju et al. (OpenAlex, 37 citing works) extends it to censored survival. Gruber et al. (2022, AJE, doi:10.1093/aje/kwac087) gives a fixed n-based truncation rule (weights ≤ √n·ln n/5) that "naturally extends to data structures with missing outcomes" (abstract only). Collaborative selection for survival is item 1 itself (unread). |
| 7 sensitivity analysis for survival fits | Díaz and van der Laan (2013) is general (it can be used "in conjunction with any existing asymptotically linear estimator", abstract only) and does not specifically cover survival. Survival-specific sources found: Stensrud et al. 2021 Sec 7.3/App F (violations of the dismissible conditions); Amoafo, Xu, Platz and Scharfstein, arXiv:2403.02539 (unmeasured confounding with time-to-event outcomes, influence-function based, not TMLE; abstract only); Jin and Fang, arXiv:2601.06296 (TMLE of an RMST difference via pseudo-observations, with a copy-reference sensitivity analysis **for censoring**; abstract only); Scharfstein, Rotnitzky and Robins (1999), cited by item 2 for sensitivity bounds under violations of (20) (not read). |

## 1. Stitelman and van der Laan (2010), C-TMLE for time to event data

Read from the published PDF (Int J Biostat 6(1), Art. 21, in the 2010 bepress layout; page
numbers are the article's). Eric downloaded it on 2026-11-07.

**Data and order (Secs 4-5).** O = (W, A, T̃, Δ): binary A, baseline W only, discrete T in
{1, …, K}. In long form, N1(t) is the event indicator and N2(t) the censoring indicator. The
likelihood (1) factors as P(W) P(A \| W) Π_t P(N1(t) \| N1(t − 1), N2(t − 1), A, W)
P(N2(t) \| **N1(t)**, N2(t − 1), A, W). So **within an interval the event comes before censoring**,
the reverse of Young et al.'s (C, D, Y). Q = (Q1 = P(W), Q2(t, A, W), the event hazard given no event
yet); g = (g1 = P(A \| W), g2(t, A, W), the censoring hazard). S0(t_k \| A, W) = Π_{t ≤ t_k}[1 − Q2(t, A, W)] (2).
Identification: consistency and coarsening at random, read off the causal graph (Fig 2); CAR holds
if T ⊥ C \| A, W. Positivity is discussed as the "ETA" (experimental treatment assignment) assumption.

**Estimands (Sec 6).** ψ_a(t_k) = Pr(T_a > t_k) = E_W S0(t_k \| A = a, W) (4), via the g-computation
formula (3). Contrasts: RD (5); RR (6); and the log of the ratio of log survivals,
RH = log{log ψ1 / log ψ0} (7). Averages over time points are allowed. Footnote 5: the mean of RH over
all time points equals the Cox coefficient if the Cox model holds.

**Comparators (Sec 7).** IPW (8)-(9), and the AIPW of Hubbard, van der Laan and Robins (1999),
which solves the EIF equation (12). The EIF is (10):
D_a = Σ_{t ≤ t_k} h_a(t, A, W)[I(T̃ = t, Δ = 1) − I(T̃ ≥ t) Q2(t, A = a, W)] + S0(t_k \| A = a, W) − ψ_a(t_k).
Its **clever covariate** is (11):
h_a(t, A, W) = − I(A = a) / [g1(a \| W) Π_{i=1}^{t−1}(1 − g2(i \| A, W))] × S0(t_k \| A, W)/S0(t \| A, W) × I(t ≤ t_k).

**TMLE (Sec 8; Moore and van der Laan 2009).**
- Fluctuate the event hazard on the logit scale, logit Q2(ε) = logit Q2 + ε h(t, A, W) (16), with a
  pooled logistic regression on the long-form rows using the initial fit as offset.
- g1 and g2 are fitted once (Super Learner suggested) and **not updated**.
- h depends on Q2, so iterate until ε̂ falls below a tolerance (e.g. 0.001).
- The estimate (13) is the substitution estimator (1/n) Σ_i Ŝ*(t_k \| a, W_i).
- One t_k per fit, because h carries I(t ≤ t_k).

**Inference (Sec 9).**
- The TMLE solves the EIF equation (17)-(18). The variance estimate is the empirical variance of D
  at (Q̂*, ĝ) (19), and the interval is the Wald interval ψ̂ ± 1.96 σ̂/√n (20).
- Justification: when g is consistent and Q possibly misspecified, the estimator is
  asymptotically linear with IC D(Q, g0) + D1 (van der Laan and Robins 2003, Sec 2.3.7); van der
  Laan and Gruber (2010) generalize this to "collaborative consistency" of (Q̂, ĝ). Using D alone is
  then conservative.
- Bootstrap intervals are offered as an alternative, which "in certain situations … produce better
  coverage in finite samples".
- Delta-method ICs for RD, RR and RH are (21)-(23). As printed, (22) divides by 1 − ψ̂ and does not
  match (6); see section 1.1.
- The paper states no theorem.

**C-TMLE (Sec 10).**
- Hold the initial Super Learner fit Q̂2 fixed.
- Build a sequence of moves M0, …, MJ, J = 2·(number of covariates) + 1. Each move is a pair: a
  main-term logistic g1 and a main-term pooled logistic g2. M0 has an intercept-only g1 and a g2
  with a nonparametric time term only.
- Each step adds one main term to **either** g1 (from W) **or** g2 (from A, W): whichever most
  increases the penalized log-likelihood of the resulting TMLE. A term used in one mechanism leaves
  that mechanism's candidate set.
- When no addition increases the penalized log-likelihood, the current TMLE becomes the new initial
  Q̂2 and a new clever covariate is started.
- Loss: the log-likelihood of the hazard, penalized by the variance term (24)-(25). That term is a
  version of the IC variance that conditions on A = a and averages over all observed W, so it grows
  where A = a is unlikely even if no such row is observed ("sensitive to … theoretical
  non-identifiability").
- The number of moves is chosen by **V-fold cross-validation** of the penalized log-likelihood
  (Fig 7, steps 1-6). The sequence is then rerun on the full data to that number of moves.
- Variations tried: trimming and truncation at a fixed X% (little effect); quantile-binarized
  covariates (the largest gain; used in the simulations, split at the 33rd and 66th percentiles);
  MSE loss (worse than the log-likelihood).
- A dimension-reduction step drops covariates with an FDR-adjusted p > 0.10 in an offset univariate
  regression before sequencing.

**C-TMLE inference (Sec 11).** As in Sec 9: the C-TMLE and its ĝ solve the EIF equation (van der
Laan and Gruber 2010), so intervals are IC-based Wald intervals. No separate theorem.

**Simulations (Secs 12-14).**
- Design: W1-W5 multivariate normal (covariance 0.2, truncated at ±2);
  P(A = 1 \| W) = expit(0.4 + 0.4 W1 + 0.4 W2 − 0.5 W3 + log(ETA OR)·W4), ETA OR ∈ {1, 10, 15}; event
  hazard expit(0.25 − 0.6 W1 − 0.6 W2 − 0.6 W3 − A); censoring hazard expit(−3 − 0.1(W1 + W2 + W3 + A)).
- 500 datasets of n = 500; the target is ψ1(2). Q is either correct or misspecified (A and the noise
  covariate W5 only).
- Compared: IPW, MLE, AIPW and TMLE (all given the true g model), AIPW and TMLE without W4, and
  C-TMLE. A second scenario makes W4 also a confounder.
- Results: Wald coverage for C-TMLE ranges from 0.89 to 0.95 (Table 7). TMLE and C-TMLE coverage
  falls below 95% when Q is misspecified under high ETA. AIPW keeps its coverage with wider
  intervals, up to 67% wider than C-TMLE's in the confounder scenario.

**TMLE: yes.** TMLE and C-TMLE for the treatment-specific survival curve with right censoring.
Scope: point treatment, baseline covariates, no competing events, one time point per fit.
**[derivation]** Selecting g1 and g2 jointly in one greedy sequence is the C-TMLE route to adaptive
selection of the censoring mechanism that brief item 6 asks about. Adaptive truncation itself
(Ju et al.) is not in this paper; only fixed-percentage truncation was tried, as a variation.

### 1.1 Second check for part B (2026-11-09)

Seven questions relayed from the survival thread, answered from the same published PDF. The
equations were read from page images rendered from the PDF (pdf.js), because the text layer
scrambles the fractions; quotes are as printed. Article page numbers as above. **[derivation]**
marks this session's reasoning.

**Eq (24) and (25), as printed (p 24).**

(24) $\frac{1}{n}\sum_{i}^{n}\sum_{t}^{t_k}\frac{1}{\hat g_1(A=a\mid W)\prod_{i=1}^{t-}[1-\hat g_2(i\mid A,W)]}\,\frac{\hat S(t_k\mid A,W)}{\hat S(t\mid A,W)}\,I(t\le t_k)\,\lambda(1-\lambda)$,
"where" (25) $\lambda = \hat Q_2(N_1(t) = 1, A = a, W)$.

The text before it: "we use an alternative version of the variance of the influence curve which first
conditions on A and then averages over all levels of W observed in the data set".

| question | answer |
| --- | --- |
| node range | t runs up to t_k (the upper limit of the inner sum, with I(t ≤ t_k) repeated); the censoring product runs from 1 to "t−" (the index i is reused for both the subject sum and the product) |
| summed or averaged | **averaged over subjects** (1/n Σ_i over all n rows, with no at-risk or A = a indicator) and **summed over t** |
| targeted or initial Q2 | as printed, $\hat Q_2$ and $\hat S$ carry no star. In Sec 10 "$\hat Q_2$ ... is fit on all the data and held fixed" (p 21) and the candidate TMLEs are written $\hat Q_2^{j*}$, so by the paper's notation **λ and Ŝ are the initial fit**. The text does not say so explicitly. **[derivation]** Since the penalty is meant to score each candidate g along the sequence, the g's vary across candidates while (by the notation) Q does not. |
| scaling | the penalty itself is (24), with the 1/n. **How it is added to the log-likelihood is not stated anywhere in the paper**: it says only "the log-likelihood loss function penalized by equation 24" (p 25) and reports "penalized log-likelihood" values such as −3,364 in Fig 6. No weight, no n factor, no sign convention is given. |
| conditional on A = a? | yes in intent ("first conditions on A"): g1 is evaluated at A = a and λ at A = a, while the printed $\hat g_2(i\mid A,W)$ and $\hat S(\cdot\mid A,W)$ keep a bare A. **[derivation]** For a conditional-on-A = a penalty they must be read at A = a. |
| is it the IC variance? | **[derivation]** Not exactly. The conditional variance of the EIF's hazard term at A = a is Σ_t (1/(g1 G(t−))) (S(t_k)/S(t))² λ(1 − λ) S(t−1), with the ratio **squared** and an at-risk factor S(t−1). The printed (24) has the ratio unsquared and no at-risk factor. It is a variance-like penalty, not the IC variance, so reuse should state which form it implements. |

**Contrasts.** Selection is described and run for one arm only: (24) fixes a, Sec 10 builds one
sequence, and the simulation targets ψ1(2) alone ("the treatment specific survival curve for A = 1 at
time 2", p 28). **The paper does not say how a contrast (RD, RR, RH) is selected**, once for the
contrast or once per arm. **[derivation]** With (24) indexed by a, the natural reading is one
selection per arm, then a delta-method contrast (21)-(23); a single selection for the contrast would
need a penalty for the contrast's IC, which the paper does not give.

**Fig 7 and the CV algorithm (pp 25-27).**
- Q2 refit in each fold: **no.** Step 1 is "Estimate Q20 on the full data", and Sec 10 says Q̂2 "is
  fit on all the data and held fixed". The training-fold sequences start from this full-data fit.
- Training predictions in sample: **yes, for Q̂2** ([derivation]: the full-data fit has seen the
  test rows). Only the moves (step 3) and the sequence of TMLEs (step 4) are built on each training
  set.
- CV penalty per fold or pooled: **per fold, then summed.** Step 5: "Calculate cross-validated
  penalized log-likelihood (LLp) of each TMLE in sequence on test set"; the figure: "Sum of penalized
  log-likelihoods over test sets for each number of moves is the cross-validated penalized
  log-likelihood." Step 6: choose the number of moves that maximizes it. Step 7: rerun the sequence
  on the full data to that number.
- V: **not stated.**
- Ties: **no tie rule** is stated, neither for the greedy move choice nor for the CV maximum. The
  greedy step stops "until none of the possible steps increase the penalized log-likelihood" (p 22),
  a strict-increase rule.

**g2 at the starting model.** **A is not in g2 at M0.** "M0 is composed of an estimate for g10 using
the logistic intercept model and for g20 using a logistic regression non-parametrically fitting
time": $g_{2M0} = \text{logit}[P(N_2(t) = 1\mid A, W_1, \ldots, W_K)] = \alpha_0 + \alpha_1 I(t = 2) + \ldots + \alpha_L I(t = L)$
(pp 21-22). A is a candidate move for g2 only: "the set of possible g2M1 are constructed by adding a
main term from the set {A, W1, …, WK}" (p 22). In Fig 6 A enters g2 at move M5.

**Simulation details (Secs 12-14, pp 27-29).**
- Intervals: **not stated.** The event and censoring hazards are constant in t ("at each point in
  time, t"), and the target is ψ1(2), so only t = 1, 2 enter the estimator ([derivation]; Data
  Structure IV builds rows t = 1, …, t_k). The truth is 0.462 (Table 1).
- W: "multivariate normal with mean = 0, variance = 1, and covariance = .2", so **marginal variance 1**
  before truncation.
- Truncation of W: "If any W were greater than 2 or less than -2 they were set to 2 or -2,
  respectively" (censoring at ±2, not rejection).
- Truncation of g (a variation, p 26): "All subjects who had a treatment mechanism which predicted
  treatment less than X percent of the time ... were set to X percent. X could be say 5 or 10
  percent." It "had little effect" and is **not** part of the reported C-TMLE.
- Binarized covariates: **C-TMLE only.** "All C-TMLE estimates presented in the remainder of this
  paper include the dimension reduction step and use binary covariates for the secondary sequencing
  step" (p 26), split "at the 33rd and 66th precentile" (p 28). The comparators (IPW, AIPW, TMLE)
  use the true g model on the original W.
- 500 datasets of n = 500 for each ETA level; the confounder variant sets the W1 odds ratio to 15
  (p 29).

**Code.** **No code is released or mentioned**; the article has no software or availability
statement.

**Eq (22), as printed (p 20):**
$D^*_{RR}(\hat P^*)(t_k) = -\frac{1}{1-\hat\psi^*_1(t_k)}D^*_1(\hat P^*)(t_k) + \frac{1}{1-\hat\psi^*_0(t_k)}D^*_0(\hat P^*)(t_k)$.
With RR defined in (6) as $\Psi_1(P_0)(t_k)/\Psi_0(P_0)(t_k)$ (survival ratio, p 13):
**[derivation]** the IC of RR is $D_1/\psi_0 - \psi_1 D_0/\psi_0^2$, and of log RR is
$D_1/\psi_1 - D_0/\psi_0$. The printed (22) is the IC of $\log\{(1-\psi_1)/(1-\psi_0)\}$, the log ratio
of the **event** probabilities, so it matches neither (6) nor its log. Likewise (23) as printed,
$-\frac{1}{\hat\psi_1\log\hat\psi_1}D_1 + \frac{1}{\hat\psi_0\log\hat\psi_0}D_0$, has the opposite sign
of the IC of (7), $D_1/(\psi_1\log\psi_1) - D_0/(\psi_0\log\psi_0)$; the sign does not change a variance
but does change a covariance with other ICs. Do not reuse (22) or (23); derive the contrast ICs from
(5)-(7).

## 2. Young, Stensrud, Tchetgen Tchetgen and Hernán (2020)

**Data and order (Sec 2, Sec 5).** Discrete intervals k = 0, …, K + 1; Y_k event of interest, D_k
competing event, L_k time-varying covariates, L0 before baseline treatment A; D0 ≡ Y0 ≡ 0. Within
an interval the order is (D_k, Y_k, L_k) (Sec 2). With loss to follow-up C_{k+1}, the order
(C_{k+1}, D_{k+1}, Y_{k+1}) (Sec 5), so per interval: **C, D, Y, then L**. If D_k = 1 with Y_{k−1} = 0,
then all future Y are 0 (deterministic).

**Estimands (Sec 4, Table 1).** Risk under elimination of competing events Pr[Y^{a,d=0}_{k+1} = 1]
(5) ("marginal cumulative incidence", "net risk"); direct effect (6), a controlled direct effect
not through the competing event. Total effect (8) uses Pr[Y^a_{k+1} = 1] (cause-specific cumulative
incidence). Every estimand is also indexed by c = 0 under loss to follow-up (Sec 5).

**Censoring definition (Sec 5, def (19)).** A censoring event is one that makes all future
counterfactual outcomes of interest unknown even under intervention a. Under the direct effect, D
is a censoring event; under the total effect, it is not.

**Identification of (6) (Sec 6.1).**

| condition | content | eq |
| --- | --- | --- |
| Exchangeability 1 | Y^{a,c=d=0}_{K+1} ⊥ A \| L0; Y^{a,c=d=0}_{k+1} ⊥ (C_{k+1}, D_{k+1}) \| L̄_k, Ȳ_k = C̄_k = D̄_k = 0, A = a. Fails by design even in a trial ("loss to follow-up and competing events cannot be randomly assigned") | (20) |
| Positivity 1 | f(a, l̄_k, 0, 0, 0) ≠ 0 ⇒ Pr[C_{k+1} = 0, D_{k+1} = 0 \| l̄_k, C_k = D_k = Y_k = 0, A = a] > 0 | (21) |
| Consistency 1 | A = a and C_{k+1} = D_{k+1} = 0 ⇒ L̄_{k+1}, Ȳ_{k+1} equal their counterfactuals; needs a well-defined intervention to eliminate the competing event | (22) |
| g-formula | Σ_{l̄_K} Σ_{k=0}^{K} Pr[Y_{k+1} = 1 \| L̄_k, C_{k+1} = D_{k+1} = Y_k = 0, A = a] × Π_{j=0}^{k} {Pr[Y_j = 0 \| L̄_{j−1}, C_j = D_j = Y_{j−1} = 0, A = a] f(l_j \| l̄_{j−1}, C_j = D_j = Y_j = 0, a)} | (23) |
| IPW form | Σ_k h_k(a) Π_{j<k}[1 − h_j(a)], h_k(a) = E[Y_{k+1}(1 − Y_k) W_k \| A = a]/E[(1 − Y_k) W_k \| A = a], W_k = W^C_k × W^D_k: products over j ≤ k of I(C_{j+1} = 0)/Pr[C_{j+1} = 0 \| …] and I(D_{j+1} = 0)/Pr[D_{j+1} = 0 \| L̄_j, C_{j+1} = D_j = Y_j = 0, A = a] | (24), (25) |

If only L0 is measured, exchangeability must hold with L0 alone, "often an implausible
assumption, particularly when competing events are defined as censoring events" (end of 6.1).

**Total effect (Sec 6.2).** Exchangeability 2 (26) needs only C_{k+1} independent of the future;
D_k enters as a covariate. Positivity 2 (27), consistency 2 (28). g-formula (29), simplified to
(30) with the competing-event hazard Pr[D_{k+1} = 0 \| …] inside the product. IPW forms (31)-(32).

**Estimation (Sec 8.1).** Parametric g-formula (36) under exchangeability given L0: a pooled
logistic model for the cause-specific hazard of Y. IPW (37): the complement of a weighted
Kaplan-Meier, weights from pooled logistic models for the C and D hazards; stabilized weights
allowed. Consistency needs the weight models correct. "Alternative estimators … with double-robust
properties follow from previous work by treating competing events like loss to follow-up" (Robins
and Rotnitzky 1992; Robins 1993; van der Laan and Robins 2003; Bang and Robins 2005; Schnitzer et
al. 2015). **Not a TMLE.** **[derivation]** The direct-effect estimand is the treatment-specific
risk with D folded into the censoring indicator, so a longitudinal survival TMLE that treats
(C, D) jointly as censoring targets (23) under (20)-(22).

## 3. Stensrud, Young, Didelez, Robins and Hernán (2022)

**Numbering.** The brief's "Section 5.2 formula (5)" does not match arXiv v3: there, (5) is the
estimand Pr(Y^{aY,aD}_{k+1} = 1) (start of Sec 5) and the identification formula in Sec 5.2 is (8).
Check the JASA text for the published numbers before citing.

**Setup (Secs 2-4).** Baseline covariates L only; binary A randomized; Y_k, D_k as in item 2. The
treatment decomposition assumes A ≡ A_Y ≡ A_D in the observed data, with A_Y acting on Y only
through its own paths and A_D on D. Separable direct effect: A_Y varied at fixed A_D; separable
indirect: A_D varied at fixed A_Y. Their sum is the total effect (Sec 4).

**Conditions (Sec 5.1).** Exchangeability Ȳ^a_{K+1}, D̄^a_{K+1} ⊥ A \| L; consistency; positivity (6)
for A given L and (7) for A given L among those event-free (D_{k+1} = Y_k = 0). The stricter
positivity for (A_Y, A_D) jointly fails by construction and is replaced by:
- Dismissible component condition 1 (Δ1): the counterfactual discrete hazard of Y is the same
  under a_D = 0 and a_D = 1 at every k.
- Dismissible component condition 2 (Δ2): the counterfactual discrete hazard of D is the same
  under a_Y = 0 and a_Y = 1.

An unmeasured common cause of D and Y violates both. Separate unmeasured causes of Y alone or D alone
do not. The conditions are not testable unless A_Y and A_D are randomized separately (Sec 5.1).

**Identification (Sec 5.2, eq (8)).** Pr(Y^{aY,aD}_{k+1} = 1) =
Σ_l Σ_{s=0}^{k} Pr(Y_{s+1} = 1 \| D_{s+1} = Y_s = 0, A = a_Y, L = l)
× Π_{j=0}^{s} Pr(D_{j+1} = 0 \| D_j = Y_j = 0, A = a_D, L = l) Pr(Y_j = 0 \| D_j = Y_{j−1} = 0, A = a_Y, L = l)
× Pr(L = l). The Y-hazards come from arm a_Y and the D-hazards from arm a_D. Censoring: (10) (Sec 5.4),
the same with C̄ = 0 in every condition, under censoring independent of the future given L.
Weighted forms (11) and (12) (Sec 5.5).

**Estimation (Sec 6).** Parametric g-formula; IPW estimator θ̂_1 from (11) (D-hazard ratio weights
plus censoring weights); θ̂_2 from (12) (Y-hazard ratio weights). 95% intervals by nonparametric
percentile bootstrap (Sec 6.2; App F uses 500 resamples). **Not a TMLE**; no DR estimator.

## 4. Stensrud et al. (2021), generalized separable effects (published version)

**Data (Sec 2).** Order (D_k, Y_k, L_k) in each interval; L0 before A. Works for terminal (competing
risks) and nonterminal (semicompeting) events of interest. Loss to follow-up from Sec 6.3.

**Isolation and Z_k partition (Secs 5.1-5.5).** Z_k partition (conditions (8)-(9)): the only causal
paths from A_Y to D and Z_D go through Y or Z_Y, and from A_D to Y and Z_Y through D or Z_D. Z_k
partition is necessary but not sufficient for the dismissible conditions (Sec 6.1, App C).

**Identification (Sec 6).** Exchangeability (11), consistency (12), positivity (13), dismissible
component conditions (14)-(17) defined in a hypothetical four-arm trial G, and strong positivity
(18): f(l̄_k, D_{k+1} = 0, Y_k = 0) > 0 ⇒ Pr(A = a \| D_{k+1} = Y_k = 0, L̄_k = l̄_k) > 0. Strong
positivity can fail even in a randomized trial but is checkable in the data. The dismissible
conditions hold only when L_{D,k} and L_{Y,k} are independent of each other given the measured past
(Sec 6.1).

**The g-formula (Sec 6.2, eq (19)).** For a **user-chosen partition** L_k = (L_{Y,k}, L_{D,k}) under the
assumed temporal order (L_{D,k}, L_{Y,k}):

Pr(Y^{aY,aD}_{k+1} = 1) = Σ_{l̄_k} Σ_{s=0}^{k} Pr(Y_{s+1} = 1 \| D_{s+1} = Y_s = 0, L̄_s, A = a_Y)
× Π_{j=0}^{s} [ Pr(D_{j+1} = 0 \| D_j = Y_j = 0, L̄_j, A = a_D)
  × Pr(Y_j = 0 \| Y_{j−1} = D_j = 0, L̄_{j−1}, A = a_Y)
  × f(L_{Y,j} \| Y_j = D_j = 0, L̄_{j−1}, L_{D,j}, A = a_Y)
  × f(L_{D,j} \| Y_j = D_j = 0, L̄_{j−1}, A = a_D) ].

So the L_Y density takes the a_Y arm and the L_D density the a_D arm. Appendix C: choosing
L_{D,k} = L_k (L_Y empty) implies A_Y partial isolation; L_{Y,k} = L_k implies A_D partial isolation.
With censoring: (20) (Sec 6.3).

**Estimation (Sec 7).** Weighted estimators (21) and (22) generalize those of item 3; Sec 7.1 gives
simplified versions under assumptions on L_k; pooled logistic models; 95% intervals from 500
nonparametric bootstrap samples. **Not a TMLE.** Discussion: "In future work, we aim to derive new
estimators from the efficient influence function". Sensitivity analysis for violations of
condition (14) (Sec 7.3, App F): a selection-bias function t_k(l̄_k, a_Y), the difference of the
counterfactual Y-hazards under a_D = 0 and 1, inspired by Tchetgen Tchetgen (2014), re-estimating θ̂_2
over a range of t_k.

## 5. Wang et al. (arXiv:2304.04904; JCI 2025)

**Not separable effects.** The paper targets natural direct and indirect effects with random
interventions on the mediator distribution (Didelez et al. 2006; Zheng and van der Laan 2017).
**[derivation]** Separable effects identify through formulas of the same form as interventionist
mediation effects (item 4, Sec 6.2 says (19) "is equivalent to identification formulas for
path-specific effects … and interventionist's mediation effects (Robins et al. 2020)"), so this
TMLE's machinery is the nearest TMLE template, but the paper does not derive a separable-effects
estimator, and the identification conditions differ. An X91 separable-effects TMLE would be new
work.

**Data and order (Sec 2).** O = (L0, A1, R1, Z1, L1, …, A_K, R_K, Z_K, L_K): treatment A_t,
pre-mediator covariates R_t, mediator Z_t, post-mediator covariates L_t. Censoring (Sec 2.2):
A_t = (A^C_t, A^E_t), the uncensored indicator first, then the treatment. Survival: Y_t = I{T > t}
inside L_t. Competing risks (Sec 2.3): Y_t = (N_t(1), N_t(2)) in L_t; the targets are the
cumulative incidences of every cause at every time.

**Estimands (Sec 3.1).** NIE = E[Ȳ(a, Γ^a) − Ȳ(a, Γ^{a′})], NDE = E[Ȳ(a, Γ^{a′}) − Ȳ(a′, Γ^{a′})],
Γ^{a′} the counterfactual mediator densities under the control intervention; NIE + NDE = total
effect. Identification (Sec 3.2): sequential exchangeability (A1), mediator randomization (A2),
strong positivity (A3), from Zheng and van der Laan (2017). Theorem 3.1 (g-computation formula,
eq (2)): the L and R densities under a, the Z densities under a′.

**EIC (Thm 3.2, Sec 3.4).** A sum over t of components D_{s,R_t}, D_{s,Z_t}, D_{s,L_t}: each a
treatment-weight indicator I{Ā_t = ā_t}/Π p_A, times ratios of mediator densities (for R and L
components) or of L and R densities (for Z components) between arms, times a difference of
sequential regressions Q. Sequential-regression form in Sec 3.3, eq (3).

**Estimators.**
- Iterative TMLE (Sec 5.1, Algorithm 1): a multivariate locally least favorable submodel
  (1 + ε·D)p for **every** conditional density factor (R_t, Z_t, L_t), over all outcome components s
  and all three interventions at once, iterated until P_n D = o_P(n^{−1/2}) (stop at
  σ_n/(√n log n)).
- One-step TMLE (Sec 5.2, Algorithm 2): small fixed steps along a universal least favorable path
  for the stacked EIC vector.
- It updates densities, not regressions, so all targets come from one likelihood: survival
  estimates are monotone in t, and cause-specific incidences sum correctly (Sec 3.3).
- HAL-EIC (Sec 6, Lemma 6.1): a projection representation of the EIC, approximated with HAL,
  to avoid nested integrals.

**Inference (Sec 5.3).** Expansion (4). Asymptotic linearity under (B1) EIC convergence in L2(P0)
and a Donsker class; (B2) remainders o_P(n^{−1/2}); efficiency under (B3). Simultaneous 95% band:
Ψ(P*_n) ± q_{0.95,n} σ_n/√n with q the Monte Carlo 0.95 quantile of max\|Z\|, Z ~ N(0, the
correlation of the EIC covariance P_n D D^T).

**Rates (Sec 7).** Multiple robustness: the remainders are o_P(n^{−1/2}) if two of three sets
{p_{A_t}}, {p_{Z_t}}, {p_{R_t}, p_{L_t}} are consistent at o_P(n^{−1/4}) in L2(P0) (App E).
HAL in the super learner is recommended so all rates hold. Even in an RCT only p_A is known, so
the robustness is not automatic.

## 6. Source audit: DR inference and adaptive truncation for censored survival

**Method.** OpenAlex lists of works citing Benkeser et al. (2017, Biometrika,
doi:10.1093/biomet/asx053; 116 citing works), Ju, Schwab and van der Laan (2019, SMMR,
doi:10.1177/0962280218774817; 37) and Díaz and van der Laan (2013, IJB, doi:10.1515/ijb-2013-0004;
50), filtered by title for survival, censoring, time-to-event, hazard and competing; plus arXiv
searches. Citation lists can be incomplete; this is a search, not a proof of absence.

### 6a. Díaz (2019), DR inference for survival (read)

Read twice: first for the original brief (table below), then on 2026-11-09 for the ten passages of
`X91-F-audit.md` section 7 (branch `claude/project-thread-9h4v0k`, 0b0901c), from the arXiv v3 PDF
and its LaTeX source (`cleverly-references\X91\diaz2019.pdf`, `X91\diaz_src\paper.tex`). Equation
and condition numbers are the PDF's: (1) data, (5) EIF, (6) expansion, (7) error functions, (8)
conditional probabilities, (9) clever covariates, (10) kernel example, (14)-(16) submodels; C1-C4.
The Stat Med version (38(15):2735-2748) is closed access and was not read; OpenAlex lists the arXiv
copy as the only open one. **[derivation]** marks this session's reasoning.

| item | content | locator |
| --- | --- | --- |
| data | O = (W, A, Δ, T̃), discrete T in {1, …, K}, censoring C in {0, …, K}; coded longitudinally as (W, A, R0, L1, R1, …, R_{K−1}, L_K), R_t censoring and L_t event indicators | Sec 2, eq (1) |
| estimand | θ0 = P0(T¹ > τ), the survival curve at τ under A = 1 with censoring set to K; A = 0 symmetric | Sec 2 |
| nuisances | g_A(w) = P(A = 1 \| W), censoring hazard g_R(t, w), event hazard h(t, w) | Sec 2 |
| problem | DR consistency does not give DR asymptotic normality: if one nuisance is inconsistent, the drift term β(η̂) = P0 D_{η̂,θ0} is not O_P(n^{−1/2}) in general; Remark 1 adds that Gaussianizing β may reduce bias under double inconsistency | Sec 3, eq (6), Remark 1 |
| Theorem 1 | β(η̂) = P0{D_{A,ĝ} + D_{R,ĝ} + D_{L,ĥ}} + o_P(n^{−1/2}) under C3, with clever covariates (9) built from the auxiliary regressions (7) and (8) | Sec 4, Thm 1 |
| estimator | drift-corrected TMLE: logistic fluctuations of g_A, g_R and h, iterated (Sec 5, Steps 1-5) | Sec 5 |
| Theorem 2 | √n-normal with variance var{D_{η1,θ0} − D_{L,h1} − D_{R,g1} − D_{A,g1}} under **C2 (Donsker) and C3 for the targeted η̃, and C4 (auxiliary smoothing rate) for λ̂** | Sec 5, Thm 2 |
| Theorem 3 | cross-fitted version, same variance, without C2 (C3 for η̃, C4 for λ̂) | Sec 5.1, Thm 3 |
| scope | binary point treatment, right censoring, one survival probability; no competing events, no time-varying covariates (the Discussion names time-dependent confounding of censoring as future work) | Sec 8 |

**Correction to the first read.** It said Theorem 2 holds "under C2-C4 (C4 a Donsker condition)".
C2 is the Donsker condition; C4 is the rate of the auxiliary smoothing. The table above has the
corrected statement.

**TMLE: yes.** This is the survival extension of Benkeser et al. (2017) the brief asks about.

#### 6a.1 The ten audit passages (`X91-F-audit.md` section 7)

**Item 1: coding and order within a time step.** "$R_t = \one\{\tilde T = t, \Delta=0\}$ and
$L_t= \one\{\tilde T = t, \Delta=1\}$" (Sec 2, after eq (1)), with $\Delta = \one\{T\leq C\}$ and
$\tilde T=\min(C,T)$. So **R_t = 1 means censored at t**. The order is
$R_0, L_1, R_1, L_2, \ldots$: the event at t comes **before** censoring at t (if T = C = t the event
is observed, since Δ = 1). The at-risk indicators are "$I_t=\one\{\bar R_{t-1}=0, \bar L_{t-1}=0\}$"
(at risk of an observed event at t) and "$J_t=\one\{\bar R_{t-1}=0, \bar L_t=0\}$" (at risk of
censoring at t), with $J_0 = 1$. Retention is $G_0(t,w)=P_0(C\geq t\mid A=1,W=w)=\prod_{m=0}^{t-1}\{1-g_{R,0}(m,w)\}$
(eqs (3), (4)), uncensored through t − 1, so the audit's `π_k = g_A G_k` is the paper's
$g_A(W)G(t, W)$ with G indexed so that censoring at t does not remove the event at t.

**Item 2: the EIF and its sign.** Eq (5):
$$D_{\eta,\theta}(O)=-\sum_{t=1}^\tau\frac{\one(A=1)I_t}{g_A(W)G(t,W)}\frac{S(\tau,W)}{S(t,W)}\{L_t-h(t,W)\} + S(\tau,W) - \theta.$$
It **matches** the audit's `D(η)` (section 1 there) term by term, with `R_k` ↔ `I_t` and
`π_k` ↔ `g_A(W)G(t,W)`.

**Item 3: the exact remainder.** Not in Remark 1 (which is about bias under double inconsistency).
The proof of Theorem 1 (Supplementary Material) opens with Lemma 1 of the supplement of Díaz et al.
(2018): "$P_0 D_{\hat\eta,\theta_0}=\sum_{t=1}^\tau E_0\left[-\frac{\hat S(\tau)}{\hat g_A\hat S(t)\hat G(t)}S_0(t-1)\{h_0(t)-\hat h(t)\}\left\{g_{A,0} G_0(t)- \hat g_A\hat G(t)\right\}\right]$".
**[derivation]** This equals the audit's `R(η̂) = Σ_k P0[(π̂_k − π_{0,k})/π̂_k · S0(k−1) Ŝ(τ)/Ŝ(k) · (h0 − ĥ)(k)]`
exactly (same sign). The paper calls it β(η̂) = P0 D_{η̂,θ0} (Sec 3, after eq (6)).

**Item 4: eqs (7) and (8), verbatim (Sec 4).** With "$G_g(t,w) = g_{A,1}(w)G_1(t,w)$,
$C_h(k,w)=S_1(\tau,w)/S_1(k,w)$, and ... $M(w)=\sum_{t=1}^\tau S_1(t,w)$, where $G_1$ and $S_1$ denote
the censoring and survival probabilities under the limits $g_{R,1}$ and $h_1$ of the estimators":

(7) "$e_{R,0}(k, w) = E_0\left[\frac{R_k-g_{R,1}(k,W)}{G_g(k+1, W)}\midd J_k=1, A=1,C_h(k, W) = C_h(k, w)\right]$,
$e_{L,0}(t, w) =E_0\left[C_h(t, W)\{L_t- h_1(t)\}\midd I_t=1, A=1, G_g(t, W) = G_g(t, w)\right]$,
$e_{A,0}(w)=E_0\left[\frac{A-g_{A,1}(W)}{g_{A,1}(W)} \midd M(W) = M(w)\right]$."

(8) "For each $k$, ... $d_{k,0}(t, w) = P_0\left[R_t = 1\mid J_t = 1, A = 1, C_h(k, W) = C_h(k,w)\right]$,
$b_{k,0}(t, w) = P_0\left[L_t = 1\mid I_t = 1, A = 1, C_h(k, W) = C_h(k,w)\right]$,
$u_{k,0}(t, w) = P_0\left[R_t = 1\mid J_t = 1, A = 1, C_g(k, W) = C_g(k,w)\right]$,
$v_{k,0}(t, w) = P_0\left[L_t = 1\mid I_t = 1, A = 1, C_g(k, W) = C_g(k,w)\right]$,
$q_0(w) = P_0\left[A=1\mid S_1(\tau, W) = S_1(\tau,w)\right]$."

| regression | outcome | conditioning index | subpopulation | weights | how many |
| --- | --- | --- | --- | --- | --- |
| e_{R,0}(k) | (R_k − g_{R,1}(k, W)) / {g_{A,1}(W) G_1(k+1, W)} | C_h(k, W) = S_1(τ, W)/S_1(k, W) (hazard side) | J_k = 1, A = 1 | none | one per k = 0, …, τ − 1 |
| e_{L,0}(t) | C_h(t, W) {L_t − h_1(t, W)} = S_1(τ)/S_1(t) · (L_t − h_1(t)) | G_g(t, W) = g_{A,1}(W) G_1(t, W) (mechanism side, the product, not g_A and G separately) | I_t = 1, A = 1 | none | one per t = 1, …, τ |
| e_{A,0} | (A − g_{A,1}(W)) / g_{A,1}(W) | M(W) = Σ_{t≤τ} S_1(t, W) | everyone | none | one |
| d_{k,0}(t) | R_t | C_h(k, W) | J_t = 1, A = 1 | none | one per pair (k, t) |
| b_{k,0}(t) | L_t | C_h(k, W) | I_t = 1, A = 1 | none | one per pair (k, t) |
| u_{k,0}(t) | R_t | C_g(k, W) | J_t = 1, A = 1 | none | one per pair (k, t) |
| v_{k,0}(t) | L_t | C_g(k, W) | I_t = 1, A = 1 | none | one per pair (k, t) |
| q_0 | A | S_1(τ, W) | everyone | none | one |

Notes. (a) **No pooling over t**: each regression is fitted separately for its t (and k); the kernel
example (10) for $\hat b_k(t,w)$ smooths on $\hat C_h(k,W_i)$ among rows with $I_{t,i}A_i = 1$,
unweighted. (b) The indices are the **limits** (g_{A,1}, G_1, S_1); in practice they are replaced by
estimates $\hat C_g$, $\hat C_h$, $\hat M$ (C4). (c) **[derivation]** $C_g$ in (8) is never defined;
it appears again in the proof (with $M_0$) and as $\hat C_g = \hat g_A \hat G$ in Lemma A, so
$C_g \equiv G_g = g_{A,1}G_1$. (d) The at-risk subpopulation is part of the conditioning event
(I_t = 1 or J_k = 1, and A = 1), not a weight. **[derivation]** In the proof the regression is used
only inside $E_0[A I_t \cdot]$ (or $E_0[A J_k \cdot]$), so the at-risk tilt the audit worried about
(its section 2, feature 2) is absorbed exactly; it produces no separate first-order term. (e) The
branch structure: the g-side drift (h inconsistent) runs through e_{L,0}, u, v on the
**mechanism index** G_g; the h-side drift (g inconsistent) runs through e_{R,0}, e_{A,0}, d, b, q on
**hazard indices** C_h, M, S_1(τ).

**Item 5: the step that swaps the estimated index for the true one (proof of Theorem 1).** In the
branch $g_1 = g_0$ the proof defines the estimated-index regressions
"$\hat e_{L,0}(t, w) =E_0\left[\frac{S_1(\tau)}{S_1(t)}\{L_t- h_1(t)\}\midd I_t=1, A=1, \hat C_g(t, W) = \hat C_g(t, w)\right]$,
where the expectation is taken with respect to $P_0$ taking $\hat C_h$ and $\hat C_g$ as fixed
functions", then writes the third line of the display as
$\sum_t E_0[-AI_t e_{L,0}(t)\{\frac{1}{\hat g_A \hat G(t)} - \frac{1}{g_{A,0}G_0(t)}\}] - \sum_t E_0[\frac{AI_t}{\hat g_A \hat G(t)}\{\hat e_{L,0}(t) - e_{L,0}(t)\}]$
and drops the second sum with: "where we get
$\sum_{t=1}^\tau E_0\left[\frac{AI_t}{\hat g_A \hat G(t)}\{\hat e_{L,0}(t) - e_{L,0}(t)\}\right]=0$
using the law of iterated expectation."

- **What it conditions on:** the estimated index $\hat C_g$ alone in $\hat e_{L,0}$ and the true
  index $G_g$ alone in $e_{L,0}$. It **does not condition on the pair** $(\hat C_g, C_g)$, and it does
  not cite Díaz and van der Laan (2017) eq (21) or a kernel lemma.
- **What order it claims:** **exactly zero**, not $O_P(\|\hat g - g_0\|^2)$.
- **[derivation] The claim does not hold in general.** Because $1/(\hat g_A \hat G(t)) = 1/\hat C_g(t)$
  is a function of the estimated index, iterated expectation gives
  $E_0[AI_t \hat e_{L,0}/\hat C_g] = E_0[AI_t C_h(L_t - h_1)/\hat C_g]$. But
  $E_0[AI_t e_{L,0}(G_g)/\hat C_g]$ equals that only if $1/\hat C_g$ is a function of the **true**
  index $G_g$. In general the dropped sum is
  $\sum_t E_0[A I_t \{\delta_t - E_0(\delta_t \mid G_g, AI_t = 1)\}\{C_h(t)(L_t - h_1(t)) - e_{L,0}(t)\}]$
  with $\delta_t = 1/\hat C_g(t) - 1/G_g(t)$. Its first factor is $O_P(\|\hat g - g_0\|)$; its second
  factor is not small in the branch where it matters ($h_1 \ne h_0$, so
  $E_0[C_h(L - h_1)\mid W]$ varies with W beyond $G_g$). The term is therefore **linear** in
  $\hat g - g_0$, first order, which is the LINEAR-REMAINDER-AUDIT pattern. It vanishes when the
  first-order part of $\delta_t$ is a function of $G_g$ (for example, a parametric $\hat g$ whose
  error is a function of the index) or when the conditional mean of $C_h(L-h_1)$ given W is a
  function of $G_g$.
- The same move appears in the branch $h_1 = h_0$: the display adds
  $E_0[\sum_k A J_k \frac{\hat S(\tau)}{\hat S(k)}\{\hat e_{R,0}(k) - e_{R,0}(k)\}]$ and the next line
  drops it **without comment**. **[derivation]** $\hat S(\tau)/\hat S(k) = \hat C_h(k)$, so the same
  argument applies with the hazard index: the dropped term is linear in $\hat h - h_0$.
- A second swap in the g-branch is handled differently: the proof introduces
  $\tilde u_{k,0}, \tilde v_{k,0}$ conditioning on the pair $(C_g(k,W), M_0(k,W))$ with
  $M_0(k) = \{g_{R,0}(k) - \hat g_R(k)\}G_0(k)/G_0(k+1)$, states
  "$P_0\{\tilde v_{k,0}(t) - v_{k,0}(t)\}=O_P(||\hat g_R - g_{R,0}||)$", and concludes a remainder
  "$O_P(||\hat g_R - g_{R,0}||^2)$" because the difference multiplies $\{g_{R,0} - \hat g_R\}$. That
  is the pair-conditioning device, here with the error itself as the second index.
- Lemma A (Supplementary Material, behind Theorem 2) treats the estimated-to-true gap of
  $\hat v_{k,0}, \hat u_{k,0}, \hat e_{L,0}$ as "converges as $||\hat C_g- C_g||$" and uses it only
  inside the product $O_P(\|\hat g_R - g_{R,0}\| \cdot \|\hat H_R - H_R\|)$, which is second order.
  The first-order gap is the one in Theorem 1's proof.

**Item 6: C1-C4, verbatim (Secs 3-4).**
- "C1 (Doubly robust consistency of $\hat \eta$). ... Assume $||\hat g_A - g_{A,1}||=o_P(1)$,
  $||\hat g_R - g_{R,1}||=o_P(1)$, and $||\hat h - h_1||=o_P(1)$, where either
  $(g_{A,1}, g_{R,1}) = (g_{A,0}, g_{R,0})$, or $h_1=h_0$."
- "C2 (Donsker). Assume the class of functions
  $\{(g_A,g_R,h):||g_A-g_{A,1}||<\delta,||g_R-g_{R,1}||<\delta,||h-h_1||<\delta\}$ is Donsker for some
  $\delta > 0$."
- "C3 (Consistency rate for $\hat \eta$). Assume C1. In addition, assume that
  $||\hat g_A - g_{A,1}||=o_P(n^{-1/4})$, $||\hat g_R - g_{R,1}||=o_P(n^{-1/4})$, and
  $||\hat h - h_1||=o_P(n^{-1/4})$."
- "C4 (Convergence rate for auxiliary nuisance parameter estimators). Let $\hat \lambda_0$ denote (7)
  and (8) with the auxiliary covariates $G_g$, $C_h$, and $M$ replaced by estimates $\hat C_g$,
  $\hat C_h$, and $\hat M$. ... Assume that the smoothing method used to obtain $\hat \lambda$
  satisfies $||\hat\lambda - \hat\lambda_0||=o_P(n^{-1/4})$." The text adds: "the above assumption is
  purely about the consistency of the smoothing method ... because the covariates ... are the same in
  $\hat\lambda$ and $\hat\lambda_0$."
- **No condition is placed on the convergence of $\hat\lambda_0$ (estimated index) to $\lambda_0$
  (true index).** That gap is handled only inside the proofs (item 5).

**Item 7: Sec 5, the algorithm.** Step 1 fits $\hat g_A, \hat g_R, \hat h$ and, **once**, the
univariate regressions $\hat e_A, \hat e_R, \hat e_L$ and the (k, t)-indexed probabilities (the text
repeats "$d_{k,0}$" five times for d, b, u, v, q). Step 2 computes $\hat H_A, \hat H_R, \hat H_L$ from
(9) and "$\hat Z(t, W_i)=\frac{\hat S(\tau,W_i)}{\hat g_A(W_i)\hat S(t,W_i)\hat G(t,W_i)}$". Step 3 fits
three logistic submodels (14)-(16): $g_A$ with $\epsilon_A\hat H_A$ on the short form; $g_R$ with
$\epsilon_R \hat H_R$ among $(J_t, A) = (1,1)$ in the long form; $h$ with
$\epsilon_{L,1}\hat H_L + \epsilon_{L,2}\hat Z$ among $(I_t, A) = (1,1)$. **So g_A and g_R are
updated**, and h carries both the drift covariate and the EIF covariate. Step 4: "Repeat steps 2-4
until convergence. In practice, we stop the iteration once
$\max\{|\hat\epsilon_R|, |\hat\epsilon_A|, |\hat\epsilon_L|\}< 10^{-4}n^{-3/5}$." **The reductions are
not refitted between steps**: the loop repeats Steps 2-4 only, so the H's are recomputed from the
updated η with the Step 1 $\hat\lambda$ held fixed. Step 5: plug-in
$\frac{1}{n}\sum_i \prod_{m\le\tau}\{1-\tilde h(m,W_i)\}$.

**Item 8: Theorems 2 and 3.** Theorem 2: "Assume C2 and C3 hold for $\tilde \eta$, and C4 holds for
$\hat\lambda$. Then $n^{1/2}(\dtmle - \theta_0)\to N(0, \sigma^2)$, where $\sigma^2 = \var\{\infun(O)\}$
and $\infun(O)=D_{\eta_1, \theta_0}(O) - D_{L,h_1}(O) - D_{R,g_1}(O) - D_{A,g_1}(O)$"; "(i) if
$(g_{A,1}, g_{R,1}) = (g_{A,0}, g_{R,0})$ then $D_{R,g_1}(O)= D_{A,g_1}(O)=0$, and (ii) if $h_1=h_0$,
then $D_{L,h_1}(O)=0$"; Wald interval with $\hsigma^2$ "the empirical variance of $\widehat \infun(O)$".
Theorem 3: same $\sigma^2$ under C3 for $\tilde\eta$ and C4, without C2; cross-fitting replaces
$\hat\eta$ "in steps 2 and 3 of the first iteration of the TMLE algorithm" (Sec 5.1). The scores are
$D_{A,\hat g} = -H_A(w)\{a-\hat g_A(w)\}$, $D_{R,\hat g} = -\sum_{k=0}^{\tau-1}a\,j_k H_R(k,w)\{r_k - \hat g_R(k,w)\}$,
$D_{L,\hat h} = -\sum_{t=1}^\tau a\,i_t H_L(t,w)\{l_t - \hat h(t,w)\}$ (Thm 1). The reported curve is
**D − D_L − D_R − D_A**, the sign the audit marked [confirm]. **The printed items (i) and (ii) have the pair swapped; see 6a.2.** Lemma A uses C2 even for Theorem 2's
pieces.

**Item 9: simulation (Sec 6).** d = 10, W ~ multivariate normal truncated to (−1.5, 1.5) per margin,
Toeplitz Σ with first row (10, …, 1)/10, so **W is continuous**; nonlinear scores
$U_1 = |W_1W_2|^{1/2}-|W_{10}|^{1/2} + \cos(W_5)-\cos(W_6)\cos(W_5)$ and
$U_2 = |W_1W_{10}|^{1/2}-|W_9|^{1/2} + \cos(W_5)-\cos(W_7)\cos(W_6)$;
$g_{A,0}(u) = \expit(-2u)$, $g_{R,0}(t,a,u) = \expit\{-4 + a + a\cos(t) - aut^{1/2}\}$,
$h_0(t,a,u) = \expit\{-3 + a - 2u\log(t) + 0.5au - 0.6(a+1)u\sin(t)\}$. n ∈ {400, 900, 1600, 2500,
3600, 4900}, 1000 datasets each. Consistent nuisances: $\ell_1$-penalized logistic regression on a
rich dictionary (sqrt, cosine, two-way interactions; time as categorical crossed with A for $g_R$, h),
so **the consistent nuisance in a one-wrong cell is data-adaptive**; inconsistent ones: main-terms
logistic regression. Scenarios (a) all consistent, (b) only h, (c) only (g_A, g_R); the all-wrong
case "results are uninformative and are not presented". τ and K are not stated in the text.
**Coverage is reported only graphically** (Fig 1: Cov(0.90), Cov(0.95), Cov(0.99), bias, sd, SE
estimate); the text says the drift-corrected coverage is "closer to the nominal level for all sample
sizes and all three scenarios" and that $\hsigma$ "seems to consistently estimate the standard
error". **[derivation]** The figure was not read numerically (the PDF has no data table). The
scores $U_1, U_2$ make the true indices continuous, nonlinear functions of W.

**Item 10: known mechanisms and the published version.** The paper never treats a known g_A or
g_R; it notes only that randomization "holds by design in a randomized trial" (Sec 2). No discussion
of a known censoring mechanism. The Stat Med version was not read (closed access, see the top of
this section); the arXiv v3 (29 Jan 2019) is the version posted after acceptance and is the text
used here.

#### 6a.2 Eq (9) and the pairing in Theorem 2 (2026-11-09)

Follow-up from the survival thread, whose derivation pairs the drift terms with the consistency
cases the opposite way from item 8's quote. Transcribed from the LaTeX source of arXiv:1709.00401v3
and checked against the PDF text (the PDF prints the same items).

**(a) Eq (9), in full** (Theorem 1, Sec 4):
$$H_A(w) = \sum_{t=1}^\tau \frac{U_{t,0}(t,w)}{G_0(t,w)} \frac{V_{t,0}(t-1,w)}{g_{A,0}(w)} e_{L,0}(t,w),$$
$$H_R(k,w) = \frac{1}{g_{A,0}(w)G_0(k+1,w)}\left\{\sum_{t=k+1}^{\tau} \frac{V_{t,0}(t-1,w)}{V_{t,0}(k,w)} \frac{U_{t,0}(t,w)}{U_{t,0}(k,w)} \frac{G_0(k,w)}{G_0(t,w)}e_{L,0}(t,w) \right\},$$
$$H_L(t,w)=\frac{S_0(\tau,w)}{S_0(t,w)}\left\{\sum_{k=0}^{t-1}\frac{S_0(t-1,w)}{S_0(k,w)} \frac{B_{k,0}(k,w)}{B_{k,0}(t-1,w)} \frac{D_{k,0}(k,w)}{D_{k,0}(t,w)} e_{R,0}(k,w) + \frac{e_{A,0}(w)}{q_0(w)D_{t,0}(t,w)}\frac{S_0(t-1,w)}{B_{t,0}(t-1,w)}\right\},$$
with scores $D_{A,\hat g}(o) = -H_A(w)\{a-\hat g_A(w)\}$,
$D_{R,\hat g}(o) = -\sum_{k=0}^{\tau-1}a\,j_k H_R(k,w)\{r_k - \hat g_R(k,w)\}$ and
$D_{L,\hat h}(o) = -\sum_{t=1}^\tau a\,i_t H_L(t,w)\{l_t-\hat h(t,w)\}$.

**(b) Theorem 2's items, verbatim** (Sec 5): "(i) if $(g_{A,1}, g_{R,1}) = (g_{A,0}, g_{R,0})$ then
$D_{R,g_1}(O)= D_{A,g_1}(O)=0$, and (ii) if $h_1=h_0$, then $D_{L,h_1}(O)=0$."

**Verdict: the quote in item 8 was right; the paper's Theorem 2 has the pair swapped; the survival
thread's derivation is right.**
- H_A and H_R are both proportional to $e_{L,0}$. By (7),
  $e_{L,0}(t) = E_0[C_h(t)\{L_t - h_1(t)\} \mid I_t=1, A=1, G_g(t)]$, which is **zero when $h_1 = h_0$**
  (the conditioning index is a function of W, and $E_0[L_t \mid I_t=1, A=1, W] = h_0(t, W)$). So
  **$D_{A,g_1} = D_{R,g_1} = 0$ when h is consistent**, case (ii), not case (i).
- H_L is built from $e_{R,0}$ and $e_{A,0}$, which are **zero when $(g_{A,1}, g_{R,1}) = (g_{A,0}, g_{R,0})$**:
  $e_{R,0}$ has outcome $R_k - g_{R,1}(k)$ given $J_k=1, A=1$ and an index of W, and $e_{A,0}$ has outcome
  $(A - g_{A,1})/g_{A,1}$ given an index of W. So **$D_{L,h_1} = 0$ when g is consistent**, case (i).
- The paper's own proofs agree with this, not with Theorem 2's statement. Lemma A (Supplementary
  Material): "If $h_1=h_0$, then $e_L(t,w)=0$, which implies $H_R(t,w)=0$. Thus,
  $D_{R,\hat g}(o)=D_{R,g_1}(o)=0$". The proof of Theorem 1 derives the $D_A$ and $D_R$ terms in the
  branch "Assume first that $g_1=g_0$" (where h may be inconsistent, so $e_{L,0} \ne 0$) and the $D_L$
  term in the branch "Assume now $h_1=h_0$".
- **[derivation]** This is also what the drift argument needs: when g is consistent and h is not, the
  drift is linear in $\hat g - g_0$ and is Gaussianized by the g-tangent scores $D_A, D_R$, which are
  then nonzero; when h is consistent and g is not, the h-tangent score $D_L$ carries it.
- **Corrected statement:** (i) if $(g_{A,1}, g_{R,1}) = (g_{A,0}, g_{R,0})$ then $D_{L,h_1}(O) = 0$;
  (ii) if $h_1 = h_0$ then $D_{R,g_1}(O) = D_{A,g_1}(O) = 0$. The influence function
  $D_{\eta_1,\theta_0} - D_{L,h_1} - D_{R,g_1} - D_{A,g_1}$ and the efficiency remark ("if $\eta_1=\eta_0$
  then IF $= D_{\eta_0,\theta_0}$") are unaffected, since all three terms vanish when both hold.

Item 8 above quotes the printed items correctly; read it with this correction.

#### 6a.3 The product functions U, V, B and D in eq (9) (2026-11-09)

The paper defines them once, in Sec 4 right after (8) and before Theorem 1 (LaTeX source of
arXiv:1709.00401v3; the PDF prints the same). Verbatim:

"and the corresponding time-to-event functions
$D_{k,0}(t) = \prod_{m=0}^{t-1}\{1 - d_{k,0}(m)\}$, $B_{k,0}(t) = \prod_{m=1}^{t}\{1-b_{k,0}(m)\}$,
$U_{k,0}(t) = \prod_{m=0}^{t-1}\{1-u_{k,0}(m)\}$, $V_{k,0}(t) = \prod_{m=1}^t\{1 - v_{k,0}(m)\}$."

They are survival-type products of the (8) probabilities. The **first subscript k fixes the
conditioning index**; the argument and the product variable m run over the **event or censoring
time**. The appendix uses them but adds no other definition. (The name $D_{k,0}$ clashes with the
scores $D_{A}, D_{R}, D_{L}$ and with the EIF D; it is a product of censoring probabilities.)

| function | built from | index it conditions on (8) | product range in m | where eq (9) uses it, with the (k, t) range |
| --- | --- | --- | --- | --- |
| $U_{k,0}(t)$ | $u_{k,0}(m) = P_0[R_m = 1 \mid J_m=1, A=1, C_g(k,W)]$ | $C_g(k,W)$, read as $G_g(k,W) = g_{A,1}(W)G_1(k,W)$ (6a.1 note (c)) | m = 0, …, t − 1 | $H_A$: $U_{t,0}(t)$ for t = 1, …, τ; $H_R$: $U_{t,0}(t)/U_{t,0}(k) = \prod_{m=k}^{t-1}\{1-u_{t,0}(m)\}$ for k = 0, …, τ − 1 and t = k + 1, …, τ |
| $V_{k,0}(t)$ | $v_{k,0}(m) = P_0[L_m = 1 \mid I_m=1, A=1, C_g(k,W)]$ | $C_g(k,W)$ | m = 1, …, t | $H_A$: $V_{t,0}(t-1)$ for t = 1, …, τ; $H_R$: $V_{t,0}(t-1)/V_{t,0}(k) = \prod_{m=k+1}^{t-1}\{1-v_{t,0}(m)\}$ for k = 0, …, τ − 1 and t = k + 1, …, τ |
| $B_{k,0}(t)$ | $b_{k,0}(m) = P_0[L_m = 1 \mid I_m=1, A=1, C_h(k,W)]$ | $C_h(k,W) = S_1(\tau,W)/S_1(k,W)$ | m = 1, …, t | $H_L$ first sum: $B_{k,0}(k)/B_{k,0}(t-1) = 1/\prod_{m=k+1}^{t-1}\{1-b_{k,0}(m)\}$ for t = 1, …, τ and k = 0, …, t − 1; second term: $B_{t,0}(t-1)$ for t = 1, …, τ |
| $D_{k,0}(t)$ | $d_{k,0}(m) = P_0[R_m = 1 \mid J_m=1, A=1, C_h(k,W)]$ | $C_h(k,W)$ | m = 0, …, t − 1 | $H_L$ first sum: $D_{k,0}(k)/D_{k,0}(t) = 1/\prod_{m=k}^{t-1}\{1-d_{k,0}(m)\}$ for t = 1, …, τ and k = 0, …, t − 1; second term: $D_{t,0}(t)$ for t = 1, …, τ |

Notes **[derivation]**:
- **Which index.** In $H_A$ and $H_R$ the first subscript of U and V is the event time t of
  $e_{L,0}(t)$, not the censoring time k: the u and v regressions there condition on
  $C_g(t, W) = g_{A,1}G_1(t)$, the same index as $e_{L,0}(t)$. In the first sum of $H_L$ the
  subscript is the censoring time k of $e_{R,0}(k)$, so b and d condition on $C_h(k)$, the index of
  $e_{R,0}(k)$; in its second term (the $e_{A,0}$ part) the subscript is t, so b and d condition on
  $C_h(t)$.
- **Edge indices.** $C_h(0, W) = S_1(\tau, W)$ (since $S(0) = 1$), the same index as $q_0$, and
  $C_h(\tau, W) = 1$ is constant, so $b_{\tau,0}$ and $d_{\tau,0}$ (used in $H_L$'s second term at
  t = τ) are the unconditional at-risk probabilities among A = 1. $B_{k,0}(k)$ with k = 0 is an
  empty product, 1.
- **What they stand for.** In the proof $V_{t,0}(t-1)U_{t,0}(t)$ replaces the at-risk indicator
  $I_t$: it is $P_0(I_t = 1 \mid A = 1, C_g(t))$ built sequentially (no censoring at m = 0, …, t − 1 and
  no event at m = 1, …, t − 1), matching the event-before-censoring order of item 1. The ratios
  in $H_R$ and $H_L$ are the same probabilities from node k on.
- **How many regressions.** Each (index time, node m) pair is a separate univariate regression of
  R_m or L_m on one scalar index in its at-risk set among A = 1: u and v for index times 1, …, τ,
  b and d for index times 0, …, τ, each over the m ranges in the table. None is pooled over m or
  over the index time in the paper.

**What this means for part F (for the plan, not decided here).** Items 4 and 5 decide scope:
the auxiliary regressions are **one per t (and per (k, t) for the probabilities), on scalar indices,
in the A = 1 at-risk subpopulation, unweighted**, and the proof's swap from the estimated index to
the true one is asserted **exactly zero by iterated expectation**, without the pair conditioning.
**[derivation]** That swap is first order in general (item 5), so Theorem 1 as proved does not cover
data-adaptive g or h on the inconsistent-index side; the audit's verdict that the linear-remainder
pattern applies to Theorem 1 stands, with the specific step now located.

#### 6a.4 Signs and indices in eq (9), checked against the proof (2026-11-10)

This section answers four questions from the survival thread. Its exact finite-law check of the
drift identity holds to second order only after three changes: flip the sign of $D_R$, flip the
sign of the $e_R$ sum inside $H_L$, and use the k = 0 index for the products in the $e_A$ term.
I transcribed the definitions from the LaTeX source of arXiv:1709.00401v3 and checked them against
the PDF text, which prints the same signs and subscripts. I then traced each one through the
paper's own proof (Supplementary Material, "Theorem 1"). **Verdict: all three are defects in the
source, not transcription slips.** The paper prints the forms the thread had before its changes,
and the proof shows where each one comes from. **[derivation]** marks this session's reasoning.

**(1) $D_R$, verbatim (Theorem 1):**
$D_{R,\hat g}(o) = -\sum_{k=0}^{\tau-1}a\,j_k H_R(k,w)\{r_k - \hat g_R(k,w)\}$, with a **minus**. The
other two scores carry a minus as well:
$D_{A,\hat g}(o) = -H_A(w)\{a-\hat g_A(w)\}$ and
$D_{L,\hat h}(o) = -\sum_{t=1}^\tau a\,i_tH_L(t,w)\{l_t-\hat h(t,w)\}$.

**(2) $H_L$, verbatim (eq (9)):**
$$H_L(t,w)=\frac{S_0(\tau,w)}{S_0(t,w)}\left\{\sum_{k=0}^{t-1}\frac{S_0(t-1,w)}{S_0(k,w)}\frac{B_{k,0}(k,w)}{B_{k,0}(t-1,w)}\frac{D_{k,0}(k,w)}{D_{k,0}(t,w)}e_{R,0}(k,w) + \frac{e_{A,0}(w)}{q_0(w)D_{t,0}(t,w)}\frac{S_0(t-1,w)}{B_{t,0}(t-1,w)}\right\}.$$
The $e_R$ sum and the $e_A$ term carry the **same sign (+)**.

**(3) Subscripts in the $e_A$ term:** $D_{t,0}(t,w)$ and $B_{t,0}(t-1,w)$, so the first subscript is
**t**, the same as the argument. The proof repeats this: "(betaA) equals
$-E_0\left[\frac{e_{A,0}}{q_0}A\sum_{t=1}^\tau\frac{S_0(\tau)}{S_0(t)}\frac{S_0(t-1)}{B_{t,0}(t-1)}\frac{I_t}{D_{t,0}(t)}\{L_t-\hat h(t)\}\right]$",
which it reaches only through "Similar arguments can be used to show". $D_{k,0}$ and $B_{k,0}$
condition on $C_h(k,W) = S_1(\tau,W)/S_1(k,W)$ (see 6a.3).

**(4) $R_t$ and $g_R$, verbatim (Sec 2):** "$R_t = \mathbb{1}\{\tilde T = t, \Delta=0\}$ and
$L_t= \mathbb{1}\{\tilde T = t, \Delta=1\}$ ... consists of all 0's until the first time that either the
event is observed or censoring occurs. In the former case $L_t=1$; otherwise $R_t=1$." So
**$R_t = 1$ means censored at t**. "$g_{R,0}(t,w)=P_0(R_t=1\mid J_t=1, A=1, W=w)$" is the
**censoring hazard**, with $J_t=\mathbb{1}\{\bar R_{t-1}=0, \bar L_t=0\}$, $J_0 = 1$, and
$G_0(t,w)=\prod_{m=0}^{t-1}\{1-g_{R,0}(m,w)\}$ (the probability of staying uncensored through t − 1).

**Where the signs go wrong in the proof.** The paper's telescoping lemma is stated correctly:
$\prod_{t=1}^{m}(1-a_t) - \prod_{t=1}^{m}(1-b_t) = \sum_{t}\prod_{k<t}(1-a_k)(b_t-a_t)\prod_{k>t}(1-b_k)$.
Applied to $G_0 - \hat G$ with $a = g_{R,0}$ and $b = \hat g_R$, it gives
$G_0(t) - \hat G(t) = \sum_{k=0}^{t-1}G_0(k)\{\hat g_R(k) - g_{R,0}(k)\}\hat G(t)/\hat G(k+1)$.
- **$D_R$.** The proof's step for term (eq:term1) writes this sum with
  $\{g_{R,0}(k) - \hat g_R(k)\}$, the opposite sign ("where the first equality follows from Lemma
  telescope"). **[derivation]** Check at t = 1: $G_0(1) - \hat G(1) = \hat g_R(0) - g_{R,0}(0)$, while
  the proof's form gives $g_{R,0}(0) - \hat g_R(0)$. Every later step carries the error, so the
  printed $D_R$ has the wrong sign. The correct score is
  $D_{R,\hat g} = +\sum_k a\,j_k H_R(k)\{r_k - \hat g_R(k)\}$. The term (eq:term2) behind $D_A$ does
  not use the lemma, and its sign checks.
- **$e_R$ in $H_L$.** The proof opens (betaR) with
  $\frac{g_{A,0}}{g_{A,1}}\sum_{k=0}^{t-1}\{g_{R,0}(k) - g_{R,1}(k)\}\frac{G_0(k)}{G_1(k+1)}$ for
  $\frac{g_{A,0}}{g_{A,1}}\{G_0(t)-G_1(t)\}/G_1(t)$, which is the same slip. **[derivation]** The
  correct expansion is $-\sum_k\{g_{R,0}(k) - g_{R,1}(k)\}G_0(k)/G_1(k+1)$. The term (betaA),
  $(g_{A,0}-g_{A,1})/g_{A,1}$, is correct. So the $e_R$ sum and the $e_A$ term should carry
  **opposite** signs. The proof has a second sign slip further down, but it cancels: after the
  correct telescope step $S_0(\tau) - \hat S(\tau) - \frac{\hat S(\tau)}{\hat S(k)}\{S_0(k)-\hat S(k)\}$
  the proof writes $S_0(k)\{\hat S(\tau)/\hat S(k) - S_0(\tau)/S_0(k)\}$ where
  $S_0(k)\{S_0(\tau)/S_0(k) - \hat S(\tau)/\hat S(k)\}$ is correct. It then turns this back into a sum
  over t with the same reversed identity, so the two slips cancel. The only error left in (betaR)
  is the $G$ one.
- **The $e_A$ index.** **[derivation]** The W-function multiplying $(g_{A,0}-g_{A,1})/g_{A,1}$ in
  (betaA) telescopes to $S_0(\tau) - \hat S(\tau)$. Its limiting index is
  $S_1(\tau,W) = C_h(0,W)$, because $S(0) = 1$. That is the index of $q_0$, which is conditioned on
  $S_1(\tau, W)$. The at-risk probability $P_0(I_t = 1\mid A=1, \text{index})$ that replaces $I_t$
  must therefore condition on the same index. That makes it $D_{0,0}(t)B_{0,0}(t-1)$, not
  $D_{t,0}(t)B_{t,0}(t-1)$, whose $C_h(t,W) = S_1(\tau)/S_1(t)$ is the index of the $e_R(t)$ terms,
  not of $e_A$. This agrees with the thread's k = 0 fix.

**Two more things seen while checking (not asked):**
- $e_{A,0}$ is defined conditional on $M(W) = \sum_{t=1}^\tau S_1(t,W)$ (eq (7)), while $q_0$
  conditions on $S_1(\tau,W)$. **[derivation]** $M(W)$ is the restricted-mean index; for
  $\theta_0 = P_0(T_1>\tau)$ the argument above gives $S_1(\tau,W)$ for $e_A$ too. $M(W)$ looks
  carried over from the restricted-mean version of the method. Worth checking with the finite-law
  check: conditioning $e_A$ on $M$ instead of $S_1(\tau)$ can leave a first-order remainder, since $M$
  does not in general determine $S_1(\tau)$.
- The proof's last display for $D_L$ has $\frac{D_{k,0}(k)}{S_{k,0}(t)}$ where eq (9) has
  $\frac{D_{k,0}(k)}{D_{k,0}(t)}$. This is a typo in the proof; eq (9) is the intended form.

Item 8 and 6a.2 are unaffected: the pairing of the scores with the consistency cases does not
depend on these signs.

### 6b. Adaptive propensity truncation

Nothing extends Ju, Schwab and van der Laan (2019) to censored survival. Gruber et al. (2022, AJE
191(9):1640) propose a fixed truncation level from n (weights at most √n ln n/5; for TMLE a lower
propensity bound 5/(√n ln n/5)), extended in its abstract to missing outcomes, not to survival
(abstract only). Longitudinal C-TMLE: Schomaker et al., "Data-adaptive longitudinal model selection
in causal inference with collaborative targeted minimum loss-based estimation", Biometrics
76(1):145-157 (2019), doi:10.1111/biom.13135 (first 700 characters of the abstract only; it
selects confounders for longitudinal LTMLE, and that part says nothing about censoring or survival). The C-TMLE for survival with collaborative
selection of the treatment and censoring mechanisms is item 1 (section 1); it tries only
fixed-percentage truncation, as a variation.

## 7. Source audit: sensitivity analysis covering survival

| source | covers survival? | estimator | read |
| --- | --- | --- | --- |
| Díaz and van der Laan (2013), IJB 9(2), doi:10.1515/ijb-2013-0004 | not specifically; usable "in conjunction with any existing asymptotically linear estimator" | general | abstract only |
| Stensrud et al. (2021) Sec 7.3, App F | yes (competing events; violations of dismissible condition (14)) | weighted estimator θ̂_2 re-estimated over a bias function | read |
| Amoafo, Xu, Platz and Scharfstein, arXiv:2403.02539 | yes (unmeasured confounding, time-to-event, censoring mapped through the influence function) | influence-function based, not TMLE | abstract only |
| Jin and Fang, arXiv:2601.06296 | yes, but for **censoring** (copy-reference), not confounding | TMLE on pseudo-observations, RMST difference | abstract only |
| Scharfstein, Rotnitzky and Robins (1999), JASA | yes (informative censoring) | cited by item 2, Sec 8.1, for bounds under violations of (20) | not read |

## 8. Second read (2026-11-07): continuous-time TMLE, the state learner, dltmle and pytmle

Brief relayed from the X91 thread (Eric 04:44Z and 04:45Z: consider dltmle and pytmle, deep
learning in PyTorch as an optional install, update the survival and competing-risk plans). Files in
`cleverly-references\X91\` (PDFs, `pdftotext -enc UTF-8` extracts) and `cleverly-references\X91\repos\`
(shallow clones: `dltmle` 2a27886, `pytmle` 1ea45c8 of 2026-11-06, CRAN mirror `concrete` 1.0.5,
`lida-appendix` = Rytgaard's web appendix to the Lifetime Data Analysis paper). **[derivation]**
marks this session's own reasoning; "abstract only" means only the abstract was read.

**Access.** The Hage et al. published PDF and supplement came from PMC through the browser (the
direct PDF URL returns a bot page to scripts). Two Rytgaard papers are closed access and were not
read in their published form; their arXiv versions were read instead, as the table says. The
Lifetime Data Analysis paper has no preprint, so only its abstract and its R web appendix were read.

| # | source | version read | published version | TMLE? |
| --- | --- | --- | --- | --- |
| 8 | Shirakawa, Li, Wu, Qiu, Li, Zhao, Iso and van der Laan, "Longitudinal TMLE with Temporal-Difference Heterogeneous Transformer" | **published** PMLR 235 (ICML 2024) PDF; arXiv:2404.04399v2 (6 Jun 2025) checked, identical text | PMLR 235, 2024 | **yes**: LTMLE with a transformer initial fit |
| 9 | Rytgaard, Eriksson and van der Laan, "Estimation of time-specific intervention effects on continuously distributed time-to-event outcomes by TMLE" | arXiv:2106.11009**v1** (21 Jun 2021) | Biometrics 79(4) (2023), doi:10.1111/biom.13856 (closed; OpenAlex lists only the arXiv copy as open) | **yes**: iterative continuous-time TMLE |
| 10 | Rytgaard and van der Laan, "One-step TMLE for targeting cause-specific absolute risks and survival curves" | arXiv:2107.01537**v2** (1 Sep 2021, "tech report") | **Biometrika 111(1):129-145 (2024)**, doi:10.1093/biomet/asad033 (closed) | **yes**: one-step TMLE |
| 11 | Rytgaard and van der Laan, "TMLE for causal inference in survival and competing risks analysis" | **abstract only** + web appendix code (`helenecharlotte/Web-appendix-TMLE-causal-inference-survival-analysis`) | Lifetime Data Anal 30(1):4-33 (2024), doi:10.1007/s10985-022-09576-2 (closed, no preprint) | yes |
| 12 | Chen, Rytgaard, Fong, Tarp, Petersen, van der Laan and Gerds, "concrete" | arXiv:2310.19197**v2** (21 Mar 2025) + CRAN `concrete` 1.0.5 source | not found in a journal | **yes**: one-step TMLE software |
| 13 | Munch and Gerds, "The joint survival super learner" (v1 title: "The state learner") | arXiv:2405.17259**v2** (4 Sep 2025) | not found | no (a nuisance selector) |
| 14 | van Hage, le Cessie, van Maaren, Putter and van Geloven, "Doubly robust estimation of marginal cumulative incidence curves for competing risk analysis" | **published** Stat Med 44:e70066 (2025) + supplement (PMC12333911) | doi:10.1002/sim.70066 | **no**: AIPW on pseudo-observations |
| 15 | Guski, Aborageh and Fröhlich, "PyTMLE" | medRxiv 2025.07.02.25330730 **v1** (3 Jul 2025, not peer reviewed) + repo 0.7.0 | none found | yes (port of `concrete`) |

**Correction to the brief.** The brief's "Rytgaard and van der Laan (2024, Lifetime Data
Analysis), one-step TMLE" conflates two papers. The one-step paper (item 10) is in **Biometrika**;
the Lifetime Data Analysis paper (item 11) is the applied guide with super learning of the hazards.
`concrete`'s DESCRIPTION cites items 9 and 11; its paper cites item 10's arXiv version for the
algorithm.

### Answers in brief

| question | answer |
| --- | --- |
| estimand (items 9, 10, 12, 15) | Ψ_{j,k}(P) = E_W F_j(t_k ∣ a*, W) = E_W ∫_0^{t_k} S(s− ∣ a*, W) Λ_j(ds ∣ a*, W): the cause-j absolute risk at each target time under a baseline intervention on binary A, with no censoring; differences and ratios are built from it. Item 9 allows a stochastic π*; `concrete` static and dynamic rules; pytmle static rules only. |
| EIF | D*_{j,k} = Σ_l ∫ h_{j,l,k,t} (N_l(dt) − 1{T̃ ≥ t} Λ_l(dt ∣ A, W)) + F_j(t_k ∣ a*, W) − Ψ_{j,k}, with h_{j,l,k,t} = [1{A=a*} 1{t ≤ t_k} / (π(A∣W) S_c(t− ∣ A, W))] · (1{l=j} − (F_j(t_k) − F_j(t))/S(t)). Every cause l has a term, so targeting one cause's risk moves every cause's hazard (item 10 Sec 3.1; matches finding p2). |
| update | Iterative (item 9 Sec 5.1): λ_l(t; ε) = λ_l(t) exp(ε w_t h_t), one ε per cause, solved by its score equation, repeated. One-step (item 10 Def 1, Sec 3.4): λ_{l,ε} = λ_l exp(∫_0^ε ⟨P_n D*(λ_x), h_l(λ_x)⟩_Σ / ‖P_n D*(λ_x)‖_Σ dx), run in small recursive steps dx along the local path. The MLE along it solves every (j, k) score at once, so the cause risks and the survival add to one and the curves are monotone (Tables 1-2). |
| stopping rule | max over targets of ∣P_n D*_t∣ / σ̂_t ≤ 1/(√n log n) (item 10 Sec 4.3, Lemma 1). Item 9 states s_n = σ̂_n/(n^{−1/2} log n), which **[derivation]** is a typo for σ̂_n/(√n log n), the form every other source and both packages use. |
| Wald conditions | Pointwise (item 9 Sec 4.1): P_n D*(P̂*) = o_P(n^{−1/2}); remainder R = o_P(n^{−1/2}); D*(P̂*) in a Donsker class with L2 consistency. The remainder is a product of (G_0 − G)/G, G = S_c π, and (λ_0 − λ) (Sec 4.2), so G and λ each at o_P(n^{−1/4}) in L2(π*⊗µ⊗Lebesgue) suffice. Assumption 5: càdlàg nuisances with finite sectional variation norm (HAL gives the Donsker class and the rate), positivity S_c(τ ∣ a, L) π(a ∣ L) > η, and S(τ) > η′. No cross-fitting anywhere in items 9-12. |
| band conditions | Item 10 Sec 4.1-4.2: (i) sup_t ∣P_n D*_t∣ = o_P(n^{−1/2}); (ii) {D*_t} Donsker with sup_t L2 consistency; (iii) sup_t ∣R_{2,t}∣ = o_P(n^{−1/2}). Theorem 1: targeting on a grid with mesh O_P(n^{−1/3−η}) solves (i) on all of [0, τ] given A1 (L2 continuity) and A2 (h Hölder-1/2 in t, verified for the absolute risk in App B). Then √n(ψ̂ − ψ_0) converges to a Gaussian process; the band uses the simulated quantile of max_k ∣ψ̂_k − ψ_k∣/(σ̂_k/√n). |
| `concrete` defaults | Propensity: SuperLearner with `xgboost` and `glmnet`. Hazards: discrete super learner over two Cox models (treatment only, main terms), cross-validated partial likelihood; coxnet available. Folds: `origami`, stratified by event type, from 2 (n > 10,000) to LOOCV (n < 30). `OneStepEps = 0.1` (the roxygen text says 1; the code says 0.1), halved when the norm does not fall; `MaxUpdateIter = 500`; `MinNuisance = 5/(√n log n)` on π(a∣W) S_c(t−∣a,W); stop at ∣P_n D∣ ≤ σ̂/(√n log n); Wald and a simultaneous band from the multivariate normal with the EIC covariance. |
| state learner | Loss: integrated Brier score over the four observed states (at risk and uncensored, cause 1, cause 2, censored). Library: Cartesian product of learners for Λ_1, Λ_2 and the censoring hazard Γ; discrete selector. Proper scoring (Prop 5.1); finite-sample oracle inequality (Prop 5.2); near-parametric or oracle rate if the library grows polynomially (Cor 5.3). The guarantee is on the observed-data state probabilities F, not on Λ_j or G separately (Sec 8 says so). |
| Hage et al. | AIPW of the treatment-specific CIF with Andersen-Perme pseudo-observations from Aalen-Johansen, plus weighted Aalen-Johansen (IPW) and cause-specific Cox standardization (OR). Scenarios 1-4, N = 4,000, M = 1,000, censoring independent of everything. Truth in closed form (constant hazards). Not a TMLE; bootstrap-only intervals. |
| PyTMLE paper | Yes: medRxiv preprint (item 15). A port of `concrete` with an open nuisance library (scikit-survival Cox and RSF, pycox DeepHit), the state learner fitted out of fold (no refit, so the nuisances are cross-fitted), a bootstrap of the targeting stage only, and E-values. |
| dltmle targeting (finding d3) | Both forms solve the EIF equation: the common-ε loss has derivative equal to the EIF sum (Thm 4.2, Cor 4.3), and sequential per-node fluctuations from the transformer's initial Q̂_t also solve it (Lemma 4.4, Alg 3). Their simulations show the two alike (Table 5). cleverly's per-node step needs no common-ε option. |

### 8.1 Shirakawa et al. (2024), Deep LTMLE (item 8)

| item | content | locator |
| --- | --- | --- |
| data | O = (W, L_1, A_1, Y_1, ..., L_τ, A_τ, Y_τ); with censoring, (L_t, A_t, C_t, Y_t) per period; nodes freeze after an event or censoring | Sec 3.1, App I |
| estimand | E Y^g for a dynamic rule g on the full history; in survival Y_τ = 1{T ≤ τ} (cumulative incidence by τ, one cause) | (2), (6) |
| identification | positivity g ≪ π (3); sequential randomization (4); g-formula (5) | Sec 3.2 |
| sequential means | Q_t = E_g[Y ∣ L_{1:t}, A_{1:t}, Y_{1:t−1}], V_t = E_g[Y ∣ L_{1:t}, A_{1:t−1}, Y_{1:t−1}], V_{t+1} = E_{A_{t+1}∼g} Q_{t+1} | (8), (9) |
| initial fit | one decoder-only transformer over typed tokens (type and positional embeddings); heads give π̂_t after each L token and Q̂_t after each A token; temporal-difference loss L_t^Q = BCE(Q̂_t, V̂_{t+1}) for all t at once, plus α·BCE(π̂_t, A_t) (and β times a censoring loss) | (11)-(17), Alg 1, Fig 1 |
| TD convergence | with variation-independent Q_t spaces containing the truth, the fixed-point iteration recovers Q in τ + 2 steps (an argument, not a rate) | App D |
| EIF | D* = (V_1 − ψ) + Σ_t I_t (V_{t+1} − Q_t), I_t = Π_{s≤t} dg_s/dπ_s | Thm 4.1, (18), (35) |
| TD targeting | logit Q_{t,ε} = logit Q̂_t + ε, one ε for all t; minimize Σ_t I_t BCE(Q_{t,ε}, V_{t+1,ε}); iterate until ∣P_n D*∣ < σ̂_n/log n with σ̂_n² = n^{−1} P_n D*², that is ∣P_n D*∣ < SE/log n | (19)-(22), Alg 2 |
| sequential targeting | per-node ε_t backward from τ, starting from the transformer's Q̂_t (no re-regression) | (23)-(24), Lemma 4.4, Alg 3 |
| remainder | R_2 = Σ_t ∫ (dg_{1:t}/dπ̂_{1:t}) (∫V_{t+1}(η̂)dη_{t+1} − Q_t(η̂)) d(π_{1:t} − π̂_{1:t}) dη_{1:t}; o_P(n^{−1/2}) when δ = sup dg/dπ̂ is finite and ‖Q̂_t − Q_t‖ ‖ê_s − e_s‖ = o_P(n^{−1/2}) for s ≤ t | Thm C.1, C.2 |
| inference | Wald from the EIF variance; Donsker plus L2 consistency assumed (App C.3); **no cross-fitting** (a 30% validation split is used only to tune hyperparameters, App F); no theorem that the transformer meets the conditions | Alg 2-3, App C, F |
| simulations | 100 replications per cell. Continuous outcome n = 500, τ = 10. Complex survival DGP n = 1,000, τ = 10/20/30: TD-targeted coverage 0.99 / 0.95 / 0.78, sequential 0.99 / 0.97 / 0.78 (Table 1). Simple survival n = 1,000: 0.91 / 0.92 / 0.90 TD, 0.91 / 0.91 / 0.92 sequential, untargeted 0.82 / 0.87 / 0.73 (Table 5). Semi-synthetic with unmeasured confounding: 1.00 / 0.95 / 1.00 | Tables 1, 2, 5 |
| limits stated | no competing risks, no visit process, discrete time only | Sec 6 |

**[derivation]** With 100 replications the Monte Carlo SE of a 0.95 coverage is about 0.022, so
the tables cannot separate 0.93 from 0.97; the τ = 30 shortfall (0.75-0.78) is real. The
"robust under unmeasured confounding" claim (Sec 6) rests on one semi-synthetic design whose
outcomes come from an XGBoost fit (App H.1), so it is not evidence about confounding, and cleverly
should not repeat it. The censoring version (App I) adds a censoring head and weight; how the
"simultaneous confidence intervals" of Fig 3 are built is not stated.

Code (dltmle 0.0.11) beyond `X91-external-code-review.md` d1-d6: `fit()` returns one estimate at τ
per call, for a fixed array `a` of treatment values (binary A only, static or precomputed rules);
the TD loss is semi-gradient (the counterfactual pass is detached), the initial Q_0 is set to the
sample mean of V_0, and `tune()` selects on `val/GQ`, the unweighted sum of the Q, A and C losses,
not the α/β-weighted training loss. The code's stopping rule is ∣mean(ic)/se∣ < 1/log n, matching
Alg 2.

### 8.2 Rytgaard, Eriksson and van der Laan (Biometrics 2023; arXiv v1) (item 9)

| item | content | locator |
| --- | --- | --- |
| data | O = (L, A, T̃, Δ), A ∈ {0,1}, continuous T̃; competing risks in App A | Sec 2 |
| estimand | Ψ_τ(P) = 1 − ∫ Σ_a S(τ ∣ a, ℓ) π*(a ∣ ℓ) dµ(ℓ), stochastic π* allowed; the ATE as a contrast of two static π* | (8), (9) |
| identification | consistency; T ⊥ C ∣ A, L; no unmeasured confounding; positivity P(C ≥ τ ∣ a, L) π(a ∣ L) > η | Assumptions 1-4 |
| EIF | D* = ∫ w_t h_t (N(dt) − Λ(dt ∣ A, L)) + 1 − Σ_a S(τ ∣ a, L) π*(a ∣ L) − Ψ; clever weight w_t = 1{T̃ ≥ t} π*(A∣L)/π(A∣L) · 1{t ≤ τ}/S_c(t− ∣ A, L); clever covariate h_t = S(τ ∣ A, L)/S(t ∣ A, L) | Defs 1-2, (16) |
| update | λ(t; ε) = λ(t) exp(ε w_t h_t), ε from score equation (20), iterated; stop at ∣P_n D*∣ ≤ s_n (see the typo note above) | (19), (20), Sec 5.1 |
| competing risks | separate ε_1, ε_2; h_{1,t} = 1 − (F_1(τ) − F_1(t))/S(t), h_{2,t} = −(F_1(τ) − F_1(t))/S(t); both hazards updated | App A, (A.2)-(A.4) |
| remainder | exact form with factor (S_c,0 π_0 − S_c π)/(S_c π) times (λ_0 − λ); zero if (π, S_c) or λ is right; Cauchy-Schwarz gives the n^{−1/4} product rate | Sec 4.2 |
| initial fit | HAL for the log hazard f(t, A, L), fitted as L1-penalized Poisson regression on a time grid with exact risk-time offsets; CV over the variation bound | Sec 6.1, App B |
| one-step | sketched only (App D), developed in item 10 | App D |
| simulation | randomized A, L ∈ R^3, Weibull baselines, change-point treatment effect at 0.7, τ = 1.2; HAL-TMLE, misspecified-Cox TMLE and KM; coverage 0.954 / 0.950 / 0.932 (dependent censoring), 0.936 / 0.932 / 0.930 (independent); n and replications are not stated in v1 | Sec 7, Table 1 |

### 8.3 Rytgaard and van der Laan, one-step TMLE (Biometrika 2024; arXiv v2) (item 10)

| item | content | locator |
| --- | --- | --- |
| estimand | Ψ_{j,k} = E F_j(t_k ∣ a*, L), J causes × K times (multivariate), or the curve t ↦ E F_1(t ∣ a*, L) on [0, τ] (infinite-dimensional) | (3), Sec 4 |
| EIF | D*_{j,t_k} with h_{j,l,k,t} as in the answers table; a term for every cause l | Sec 3.1 |
| universal submodel | Def 1: λ_{l,ε} = λ_l exp(∫_0^ε ⟨P_n D*(λ_x), h_l(λ_x)⟩_Σ/‖P_n D*(λ_x)‖_Σ dx); d/dε P_n L(λ_ε) = ‖P_n D*(λ_ε)‖_Σ, so the MLE ε̂ solves every score | (4)-(7) |
| implementation | recursive small steps dx along the local least favourable path | Sec 3.4 |
| norms | Euclidean (Remark 1), diagonal EIF variances, "σ_n-weighted" (Remark 2), full EIF covariance, "Σ_n-weighted" (Remark 3); Σ_n converged much faster in their runs | Remarks 1-3, Sec 6 |
| conditions | Assumption 1: càdlàg finite-variation nuisances, S_c(τ ∣ a, L) π(a ∣ L) > κ, S(τ ∣ A, L) > κ | Sec 3.2 |
| band | (i)-(iii) of Sec 4.1; Theorem 1 (grid mesh O_P(n^{−1/3−η}), A1, A2); Lemma 1 (a bounded likelihood along the path lets the maximum standardized score reach 1/(√n log n)); App C: the covariance norm needs c_n = √M_n | Sec 4.1-4.3, Thm 1, Lemma 1, App A-C |
| practical grid | grow the grid until the EIC equation holds at 100 random times; n = 1,000, one replicate: grid 20 solves 72%, grid 120 solves 99% | Sec 5.2, Table 4 |
| simulation | n = 200, M = 500. Survival ATE at 10 times: marginal coverage 0.943-0.982, simultaneous 0.941 (Fig 1). Relative MSE of the σ_n-weighted, Σ_n-weighted and unweighted one-step and the iterative TMLE within about 0.98-1.26 (Tables 3, 5) | Sec 5 |
| data example | PBC (n = 312), transplant and death, 10 times; one-step state probabilities sum to 1.0000 at every time, iterative ones to 0.9989-1.0082 | Tables 1-2 |

### 8.4 Rytgaard and van der Laan, Lifetime Data Analysis 2024 (item 11)

Abstract only: TMLE for survival and competing risks in continuous time, univariate and
multidimensional targets, and an extension to loss-based cross-validated (super learner)
estimation of the hazards, shown on the colon cancer trial. Web appendix `R/contmle.R` defaults:
iterative targeting (`one.step = FALSE`; a comment says one-step is the default for competing
risks), `deps.size = 0.1`, `no.small.steps = 200`, censoring-survival truncation
`cut.off.cens = 1e-3`, and a library of Cox models and HAL variants with CV over the HAL knot grids.

### 8.5 `concrete` (item 12)

| item | content | locator |
| --- | --- | --- |
| scope | binary baseline A, static and dynamic rules (an `intervention` and a `g.star` function), right censoring, J competing risks, many target times; not clustering, delayed entry or interval censoring | Sec 1, 3.1 |
| target | J × K × M vector of absolute risks, jointly targeted; RD and RR derived | (9)-(10) |
| update | λ_l^{b+1} = λ_l^b exp(⟨P_n D*(λ^b), h_{l,s}(λ^b)⟩/‖P_n D*(λ^b)‖ · ε_b), Euclidean norm, ε_b halved when the norm does not fall | (11) |
| stop | every ∣P_n D*∣ ≤ sqrt(P_n D*²)/(√n log n) | (12); `R/doTmleUpdate.R` |
| variance, band | Wald from P_n D*²; band by simulating the 1 − α quantile of a multivariate normal with the EIC covariance; bootstrap suggested under sparsity | Sec 2.3, "Estimating variance" |
| defaults | see the answers table; `MinNuisance` is a lower bound with a mirrored 1 − MinNuisance upper bound (paper), code default `5/sqrt(n)/log(n)` (`R/formatArguments.R:156`) | Sec 3.1; source |
| diagnostics | unconverged targets listed with their ratio to the cutoff; share of bounded nuisance weights; weight density plot | Sec 3.5 |

**[derivation]** `concrete` uses super learning to *select* each nuisance and then fits it on the
full sample. Nothing in the paper cross-fits, so the Wald interval leans on the Donsker condition
of the selected Cox model, which holds for a fixed finite library of Cox models.

### 8.6 Munch and Gerds, the joint survival super learner (item 13)

| item | content | locator |
| --- | --- | --- |
| observed process | η(t) ∈ {−1, 0, 1, 2} (censored, at risk, cause 1, cause 2); state probabilities F(t, l, x) from (Λ_1, Λ_2, Γ) by (7) | Sec 4, (6), (7) |
| loss | B̄_τ(F, O) = ∫_0^τ Σ_l (F(t, l, X) − 1{η(t) = l})² dt; needs no censoring model as input and yields one as output | Sec 4 |
| library | Φ = A_1 × A_2 × B (Cartesian product); any survival learner, including KM-type estimators and forests that the partial-likelihood loss cannot score | (8), Sec 3 |
| theory | strictly proper (Prop 5.1); E‖φ̂_n − F_P‖² ≤ (1 + 2δ) E‖φ̃_n − F_P‖² + (1 + δ) 16Kτ (13 + 12 log(1 + ∣Φ_n∣))/(δ n) (Prop 5.2); rates in Cor 5.3; T ⊥ C ∣ X and bounded cumulative hazards assumed | Sec 2, 5 |
| simulation | synthesized prostate-cancer data, n = 512 / 1,024 / 2,048, 1,000 replications; beats IPCW(KM) under covariate-dependent censoring, matches IPCW(Cox) with a correct censoring model, matches or beats `survSL` | Sec 6, Figs 1-3 |

**[derivation]** TMLE needs rates on λ_j and on G = S_c π, while Prop 5.2 bounds the error in F
(the observed-data state probabilities). F determines (Λ_1, Λ_2, Γ) through (3)-(4), but the paper
gives no rate transfer from ‖F̂ − F‖ to the hazards, so cleverly should cite it for the selector's
oracle property and not as a rate for the hazards.

### 8.7 Hage et al. (2025) (item 14)

| item | content | locator |
| --- | --- | --- |
| estimand | I_k^z(t) = P(T^z ≤ t, Δ^z = k), z ∈ {0, 1} | Sec 2.2 |
| estimators | crude Aalen-Johansen; IPW (weighted Aalen-Johansen, logistic propensity); OR (cause-specific Cox, standardized); DR = (1/n) Σ [y*_{ik}(t) 1{Z=z} − Î_k(t, X_i, z)(1{Z=z} − P̂(z ∣ X_i))]/P̂(z ∣ X_i), with y* the Andersen-Perme pseudo-value | Sec 2.3-2.5 |
| DGP | X_1, X_2 indicators of a 3-level factor (1/3 each), X_3 ∼ N(0,1); constant cause-specific hazards exp(λ_{k,0}) exp(Xβ_k + Zθ_k); θ = (−1, −0.5), β_1 = (1, −1, 0.5), β_2 = (−1, 1, −0.5); propensity logit ω = (1, −1, 1); C ∼ U(P_20(T), P_95(T)), about 25% censored, independent of X and Z | Sec 3.1.1 |
| scenarios | 1 both correct; 2 treatment model wrong (treated kept from scenario 1, controls drawn from a Bern(0.5) population); 3 outcome wrong (λ_{k,0} = 2 with a −4·1{X_3 < 1} term); 4 both; S2 positivity violation with ω = (6, −1, 1) | Sec 3.1.2; Suppl S2 |
| truth | I_k^z(t, x) = (λ_k^z/λ^z)(1 − e^{−tλ^z}) integrated over X numerically; in scenarios 2 and 4 the integral is over the **control-group** covariate law | Suppl S1 |
| performance | N = 4,000, M = 1,000, bias and RMSE at about mid follow-up; DR unbiased when either model is right and no worse than the others when both are wrong; OR most efficient when right | Sec 3.2-3.4 |
| inference | bootstrap (B = 250) only; an analytic DR variance is named as future work | Sec 4, 5 |
| censoring | pseudo-observations need covariate-independent censoring, so the DR estimator is sensitive to dependent censoring | Sec 5 |

**[derivation]** Two cautions for using these scenarios as checks. (1) Supplement S1 calls
1 − exp(−tλ) "the all-cause survival function"; the formula is right only read as the all-cause
distribution function. (2) In scenarios 2 and 4 the realised sample is a mixture (selected treated
plus marginal controls), while the published truth integrates over the control (marginal) law.
pytmle's harness measured that OR and DR track the realised mixture to 0.00085 and miss the
marginal target by 0.052 (`simulation-study/VALIDATION.md`, rung 2b; not re-run here). A cleverly
check built on Hage's DGP should use scenarios 1 and 3, where the two targets coincide, or state the
mixture as its truth.

### 8.8 PyTMLE (item 15) and the pytmle repository

Paper: the targeting is `concrete`'s (eqs (10)-(15)). The differences are the open nuisance
library (scikit-survival Cox and RSF, pycox DeepHit with 15 quantile cuts, a discrete state learner
with the same learner for every cause, out-of-fold predictions without a refit), a propensity
`StackingClassifier` through `cross_val_predict`, deterministic interventions only, and a bootstrap
of the second stage with the initial fits held fixed. Section 2.5 converts a risk difference to an
approximate risk ratio by RR ≈ exp(0.91·RD) for E-values. **[derivation]** That conversion is
VanderWeele and Ding's for a standardized mean difference of a continuous outcome, not for a risk
difference. The 0.7.0 code returns E-values only on the RR scale (`predict_ate.py`; RD rows are
NaN), so the paper's formula is not in the code.

Code 0.7.0 beyond `X91-external-code-review.md` p1-p7: `min_nuisance` is a lower bound only (no
upper mirror, unlike `concrete`'s paper); an update is rejected and ε halved when any CIF exceeds
1.1 (`cif_within_bounds`); `target_times` defaults to the last event time; `fit()` defaults to 10
folds, `max_updates = 500` and `one_step_eps = 0.1`.

The repository's `simulation-study/` (added 2026-11-06: `FINDINGS.md`, `STUDY_A/B/C.md`,
`VALIDATION.md`) is a large study of pytmle itself. It was read, not re-run, and the numbers are its
authors'. The parts that bear on cleverly's design:

| finding | content | file |
| --- | --- | --- |
| a misspecification must reach the contrast | a covariate term entering both arms equally moved the cumulative hazard 12-fold and the RD by 0.002; an arm-specific (treatment × term) misspecification is needed | FINDINGS 2 |
| propensity misspecification by an omitted confounder | shape distortions of a logistic propensity push e(W) to the boundary before they bias anything; dropping a confounder works | FINDINGS 6 |
| `concrete` agreement | with byte-identical nuisances the two packages solve the same score to their own tolerance; CIF levels differ by about 1e-3 from the time grid, the targeting increment (tmle − gcomp) by about 2e-4; seEIC agrees to about 1e-4 | FINDINGS 7, 11 |
| Wald coverage | with a correct propensity, SE/SD 1.004 and coverage 0.946 at n = 1,000; with a wrong propensity 0.91-0.92 (the EIF variance is not the estimator's influence function then) | FINDINGS 8 |
| stress | treatment positivity is a variance failure (coverage 0.703, SE/SD 0.61 at the worst level, not improved by n); rare events at early τ fail on one side; dependent censoring over-covers early and under-covers late, fixed by an oracle censoring model | STUDY_B 3-5 |
| remedies | raising `min_nuisance` lowers coverage under poor overlap; more update steps change nothing; a percentile bootstrap of the second stage recovers coverage under positivity stress (0.733 to 0.960) but is worse than Wald under rare events; bias-corrected is never better | STUDY_B 8-11, FINDINGS 9, 15 |
| bootstrap filter | dropping unconverged resamples was selection on the outcome; removed upstream | FINDINGS 9 |
| `min_nuisance` bug | the user's bound was dropped after the first step; fixed upstream in c43539e | FINDINGS 1 |

**[derivation]** The second-stage-only bootstrap holds the nuisance fits fixed, so it measures the
targeting step's variability and not the first stage's. That it repairs the positivity failure fits
the diagnosis that the failure is in the weights, which each resample redraws; it is not a general
interval for the estimator.

### 8.9 What this means for X91 (for the plan, not decided here)

- **Part G engine.** Item 10 states the EIF, the one-step update with the Σ_n (covariance) norm
  option, the stopping rule, and both the pointwise Wald interval and the sup-t band with their
  conditions. Section 8a of the plan can cite item 10 (Biometrika) for these and item 9 for the
  iterative form and the remainder. Every cause's hazard moves (item 10 Sec 3.1). Both items assume
  a Donsker initial fit (HAL). Cross-fitting is cleverly's choice, not the sources', and the band
  then rests on the cross-fitted version of conditions (ii)-(iii) (**[derivation]**: standard, but
  no source here proves it for this estimator).
- **Grid.** Item 10 Theorem 1 justifies targeting on a grid of mesh O_P(n^{−1/3−η}) for the curve,
  and its Table 4 gives a practical check (solve at random off-grid times).
- **State learner.** Cite Munch and Gerds for the selector's oracle inequality on F only.
- **Deep LTMLE.** d3 is settled: per-node targeting is valid (Lemma 4.4). The paper has no
  cross-fitting and no rate for the transformer, so cleverly's cross-fitted joint learner is the
  safer composition. Their coverage evidence is 100 replications per cell and falls short at τ = 30.
- **Studies.** pytmle's FINDINGS 2 and 6 are design rules for the misspecified-g and
  misspecified-hazard cells. Hage scenarios 1 and 3 work as truth-known checks; 2 and 4 only with the
  mixture truth.

## 9. Third read (2026-11-08): separable effects in continuous time (part D)

Brief relayed by the coordinator on 2026-11-08 for X91 part D. Files in `cleverly-references\X91\`:
`martinussen2023_arxiv.pdf` (+ LaTeX source in `ms_src\`) and `breum2024_lida.pdf`. Quotes are
verbatim; mathematics in the Martinussen and Stensrud quotes is copied from the arXiv LaTeX source.
**[derivation]** marks this session's own reasoning.

| # | source | version read | published version |
| --- | --- | --- | --- |
| 16 | Martinussen and Stensrud, "Estimation of separable direct and indirect effects in continuous time" | arXiv:2008.13126**v1** (30 Aug 2020; the only arXiv version) and its LaTeX source | Biometrics 79(1):127-139 (2023), doi:10.1111/biom.13559. The accepted manuscript on the Copenhagen repository sits behind a Cloudflare bot check that did not clear, and Wiley is closed, so the published text was **not** read. Locators are arXiv v1 pages. |
| 17 | Breum, Munch, Gerds and Martinussen, "Estimation of separable direct and indirect effects in a continuous-time illness-death model" | **published** Lifetime Data Anal 30:143-180 (2024; online 4 Jun 2023), doi:10.1007/s10985-023-09601-y (Springer open access) | same. Locators are journal pages. |

The brief named item 17 "the 2024 Lifetime Data Analysis illness-death extension"; its authors are
Breum, Munch, Gerds and Martinussen (not Stensrud).

### 9.1 Answers in brief

| question | item 16 (competing risks) | item 17 (illness-death) |
| --- | --- | --- |
| target | δ_1(t, 1) = P_1(t, 1, 1) − P_1(t, 0, 1), P_1(t, a_Y, a_D) = E ∫_0^t e^{−Λ_1(s∣a_Y,W) − Λ_2(s∣a_D,W)} dΛ_1(s∣a_Y, W) (cause-specific hazards; Y is cause 1, D cause 2) | SDE(τ, a_I) and SIE(τ, a_D) of P(T_2 ≤ τ) built from the three transition hazards Λ_12, Λ_13, Λ_23 |
| influence function | nonparametric EIF, eq (Del1_infl_expr3) and observed-data form (Obs_infl_expr3), pp 5-6 | full-data EIF (8), p 152; observed-data EIF (9), p 154 |
| robustness | "consistent if the following models are correctly specified: (i) and (ii), or (i), (iii) and (iv), or (ii), (iii) and (iv)", with (i) λ_1, (ii) λ_2, (iii) P(A=1∣W), (iv) λ_C (Sec 3.1, p 6; App, pp 16-18) | Lemma 3 (p 154): mean-zero EIF if π and censoring are right and **two of the three** transition hazards are right, or if **all three** transition hazards are right |
| rate conditions | **none stated.** Robustness is consistency under the limits of possibly misspecified working models; variance by "the non-parametric bootstrap" | **none stated.** "compatible with data adaptive estimation of nuisance parameters provided certain rate conditions hold" (pp 151, 165), never written out |
| one-step | eq (EIF-est): δ̂_1e(t,1) = n^{-1} Σ {δ̂_1(t,1,W_i) + φ̂(t, D_i)} (p 6) | eq (11): n^{-1} Σ φ(π̂, Λ̂_12, Λ̂_13, Λ̂_23, Λ̂_C)(O_i), φ = EIF + ψ (pp 155-156) |
| TMLE | iterative TMLE sketched in the Appendix (multiplicative hazard fluctuations, propensity not fluctuated), p 19 | none |
| discrete time | only that earlier work was discrete: "So far the theory on the separable effects has been restricted to settings in discrete time" (Sec 1, p 2) | only that other mediation work measures the mediator "at discrete time-points" (p 145) |
| cause order within a time step | **not discussed** (continuous time, no ties) | **not discussed** |

### 9.2 Martinussen and Stensrud (item 16)

**Identification** (Sec 2.3, pp 3-4): conditional exchangeability $(T^a, \epsilon^a) \perp\!\!\!\perp A
\mid W$; consistency; positivity of A and of remaining uncensored among the event-free; dismissible
components "$\mathbf{\Delta1:\;} \lambda_1^{a_Y,a_D=1}(t|W=w) = \lambda_1^{a_Y,a_D=0}(t|W=w)$" and
"$\mathbf{\Delta2:\;} \lambda_2^{a_Y=1,a_D}(t|W=w) = \lambda_2^{a_Y=0,a_D}(t|W=w)$". The hazards
$\lambda_j(t \mid A=a, W=w)$ are "the conditional cause specific hazard function with $j=1, 2,$
denoting the $j$th cause", so λ_1 is the hazard of Y among those still free of **both** events.

**Efficient influence function** (Sec 3, p 5), without censoring:
$\tilde \psi(t,Z) = \int h_1(s,t,A,W)dM^T_1(s|A,W) + \int h_2(s,t,A,W)dM^T_2(s|A,W) + \delta_1(t,1,W) -
E\{\delta_1(t,1,W)\}$ with
$h_1 = I(s\leq t)g(A,W)\frac{e^{-\Lambda_2(s|1,W)}}{e^{-\Lambda_2(s|A,W)}}\{ 1- \frac{F_1(t|A,W)-F_1(s|A,W)}{P(T>s|A,W)}\}$,
$h_2 = I(s\leq t)\frac{g(A,W)}{P(T>s|A,W)} \{P_1(t,0,1,W)-P_1(s,0,1,W)- \frac{e^{-\Lambda_2(s|1,W)}}{e^{-\Lambda_2(s|A,W)}}\{F_1(t|A,W)-F_1(s|A,W)\}\}$,
$g(A,W)= \frac{A}{P(A=1|W)}-\frac{1-A}{P(A=0|W)}$. With censoring (p 6), each integrand is divided by
$K_C(s \mid A, W)$ and the martingales become the observed ones (via Tsiatis 2006, formula 10.76, and
Lu and Tsiatis 2008, Lemma A.2). The indirect effect's EIF (Sec 5, p 8) replaces the ratio
$e^{-\Lambda_2(s|1,W)}/e^{-\Lambda_2(s|A,W)}$ by one minus it.

**[derivation]** Both hazards enter at both treatment levels: Λ_2 through the ratio at a = 1 and
a = A and through $dM_2(\cdot \mid 0, W)$ and $dM_2(\cdot \mid 1, W)$; Λ_1 through F_1(· ∣ A, W)
and $dM_1(\cdot \mid A, W)$.

**One-step estimator** (eq (EIF-est), p 6): "The one-step estimator based on the efficient influence
function is thus given by $\hat \delta_{1e}(t,1)=n^{-1}\sum_{i=1}^n \{\hat \delta_1(t,1,W_i)+ \hat
\phi(t,D_i)\}$, where $\hat \delta_1(t,1,W_i)$ is defined analogously to $\delta_1(t,1,W_i)$, except
that the unknown quantities are replaced with estimated counterparts, and similarly for $\hat \phi$.
This part requires working models". No sample splitting or cross-fitting.

**Robustness** (Sec 3.1, p 6): "Let $H$ denote the unknown parameters that goes into the efficient
influence function $\tilde \psi(t,Z)$, i.e. $H=\{\Lambda_1(\cdot|A,W),\Lambda_2(\cdot|A,W),P(A=1|W)\}$.
... We show in the Appendix that the resulting estimator is consistent if two out of the three
possible working models are correctly specified. ... Let $G$ denote the unknown parameters ... i.e.
$G=\{\Lambda_1(\cdot|A,W),\Lambda_2(\cdot|A,W),P(A=1|W),\Lambda_C(\cdot|A,W)\}$ so there are now four
models, which we denote (i) to (iv) in the order indicated in the definition of $G$. We show in the
Appendix that $\hat\delta_{1e}(t,1)$ is consistent if the following models are correctly specified:
(i) and (ii), or (i), (iii) and (iv), or (ii), (iii) and (iv). Hence, in a randomized study with the
censoring being independent of $W$ then we obtain consistency if one of the two cause specific hazard
models is correctly specified, but not necessarily both."

The Appendix proof (pp 16-18) states the hazard cases at both levels: "Assume first that
$\lambda_1(t| j,W)$ and $\lambda_2(t| j,W)$, $j=0,1$, are correctly specified"; "We now assume that
$P(A=j|W)$ and $\lambda_2(t| j,W)$ are correctly specified but $\lambda_1(t| j,W)$ may be
mis-specified"; "We now assume that $P(A=j|W)$ and $\lambda_1(t| j,W)$ are correctly specified but
$\lambda_2(t| j,W)$ may be mis-specified", concluding "Hence, $\hat \delta_{1e}(t,1)$ is consistent if
two of the three models (i): $\lambda_1(t|j,w)$; (ii): $\lambda_2(t|j,w)$ and (iii): $P(A=j|W)$, are
correctly specified." For censoring: "the mean of the latter term ... is zero if either models (i)
and (ii) are correctly specified or if model (iv) is correctly specified."

**Asymptotics and variance** (Sec 4.2, p 7): the expansion "following \citet{10.2307/25734118}"
leaves a term $E n^{1/2}\{\tilde \phi(t,D,G_n)-\tilde \phi(t,D,G)\}$ whose form "depends on the
specific chosen working models $G_n$ ... Instead we recommend using the non-parametric bootstrap
procedure to estimate the variance". Concluding remarks (p 10): "It is, however, not straightforward
to estimate the variance of the resulting estimator, because it depends on the working models".

**Simulation** (Sec 6, pp 8-9, Table 2 p 21): n = 400, 1,000 replicates, 250 bootstrap replicates;
Cox working models for both cause-specific hazards, logistic propensity, Cox censoring with A only.
Scenarios A1 (all right), A2 (censoring wrong), B1 (propensity wrong), B2 (propensity and censoring
wrong), C1 (λ_1 not proportional; propensity and censoring right), C2 (λ_1 not proportional; censoring
wrong). In C1 the one-step is near the truth (0.064 / 0.114 / 0.118 / 0.105 / 0.091 against 0.065 /
0.120 / 0.120 / 0.110 / 0.092) while the plug-in is biased; in C2 it is "slightly biased". Scenario D
("Neither $\lambda_1$ nor $\lambda_2$ are proportional hazards") is **defined but has no rows in
Table 2** of v1. No scenario has λ_2 wrong with λ_1 right.

**[derivation]** Two typos to avoid copying: the Appendix TMLE plug-in integrates
$d\hat\Lambda^{(k)}_2(s|0,W_i)$ in its second term where the identifying formula needs
$d\hat\Lambda^{(k)}_1(s|0,W_i)$; and the proof writes $P^*(T>u|j,w) = e^{-\Lambda^{*}_{2}-\Lambda^{*}_{2}}$
where $e^{-\Lambda^{*}_{1}-\Lambda^{*}_{2}}$ is meant.

### 9.3 Breum, Munch, Gerds and Martinussen (item 17)

- **Setting** (Sec 2, pp 145-148): irreversible illness-death model, states 1 (healthy), 2 (ill), 3
  (dead); transition hazards λ_12(t ∣ a, w), λ_13(t ∣ a, w), λ_23(t, t − r ∣ a, w) (the last depends
  on the time r of illness); censoring hazards α_{C,1}, α_{C,2}; treatment components A_D (direct) and
  A_I (through illness).
- **Identification** (Lemma 1, pp 150-151): A.0-A.3 plus dismissible components Δ1 (λ_12 free of
  a_D), Δ2 (λ_13 free of a_I), Δ3 (λ_23 free of a_I).
- **EIF** (8) full data, p 152, and (9) observed data, p 154: one martingale integral per transition,
  weighted by $I(A = a_I)/\pi(a_I \mid W)$ for 1→2 and $I(A = a_D)/\pi(a_D \mid W)$ for 1→3 and 2→3,
  divided by $K_{C,1}$ or $K_{C,2}$, plus $P_{13}(\tau, a_D, a_I, W) - \psi$.
- **Lemma 2** (p 153), full data: "$E\{\tilde\psi(Q^*)(Z)\} = \psi(Q) - \psi(Q^*)$ if one of the
  following holds (i) $\pi^*= \pi$, $\Lambda^*_{12} = \Lambda_{12}$ and $\Lambda^*_{23} = \Lambda_{23}$
  ... (ii) $\pi^* = \pi$, $\Lambda^*_{13} = \Lambda_{13}$ and $\Lambda^*_{23} = \Lambda_{23}$ ... (iii)
  $\pi^* = \pi$, $\Lambda^*_{12} = \Lambda_{12}$ and $\Lambda^*_{13} = \Lambda_{13}$ ... for all t
  ∈ [0, τ], a ∈ {0, 1} and almost all w." Then: "The multiple robustness properties stated in the
  lemma above imply that the full-data influence function ... is a consistent estimating function of
  ψ(Q) when at most one of the transition intensities is inconsistently estimated."
- **Lemma 3** (p 154), observed data: (i)-(iii) as Lemma 2 with the censoring hazard also correct, and
  "(iv) $\Lambda^*_{12} = \Lambda_{12}$, $\Lambda^*_{13} = \Lambda_{13}$ and $\Lambda^*_{23} =
  \Lambda_{23}$". "This means that when the censoring distribution is correctly specified the same
  multiple robustness properties hold as in the full-data case. The censoring model and propensity
  score are allowed to be misspecified when all three transition intensites are correctly specified."
- **Note on Lemma 2 versus the text.** Each case of Lemma 2 requires π correct, so the lemma does not
  cover "all three transitions right, π wrong" in full data; Lemma 3 (iv) does, with censoring too.
- **One-step** (eq (11), pp 155-156): "Since the EIF in equation (9) is linear in the parameter of
  interest, this results the estimator: $\hat\Psi^{one-step}_n(\tau, a_D, a_I) = n^{-1}\sum
  \varphi(\hat\pi_n, \hat\Lambda_{12,n}, \hat\Lambda_{13,n}, \hat\Lambda_{23,n},
  \hat\Lambda_{C,n})(O_i;\tau, a_D, a_I)$" with $\varphi = \tilde\psi + \psi$, equal to the
  G-computation estimate plus the mean EIF. "The estimator in (11) is multiply robust. In particular
  it is consistent under misspecification of (i) Λ12, (ii) Λ13, (iii) Λ23 or (iv) [π] and ΛC̃ as
  shown in Lemma 3."
- **Variance** (Sec 4.3, p 156): the EIF variance is consistent only when all nuisance models are
  correct; with Cox models "deriving an explicit estimator of the variance goes beyond the scope of
  this paper"; the simulations and application use the bootstrap (250 and 500 resamples).
- **Simulation** (Sec 5.1 and App G, pp 157-160, 178): n = 400, 1,000 datasets, Cox working models
  with main effects (Λ_23 by delayed entry), logistic propensity, censoring Cox with no covariates.
  Scenarios (iii)-(v) misspecify one transition hazard each: "the one-step estimator provides a bias
  reduction over the plug-in estimator". (vi) misspecifies Λ_12 **and** Λ_13, (vii) the censoring
  model and Λ_23, (viii) the propensity and Λ_23: "In scenarios (vi)–(viii) where we consider
  misspecifications that go beyond the robustness properties of lemma 3 both the plug-in estimator
  and the one-step estimator are biased, except in scenario (vi) where the plug-in estimator
  surprisingly appears unbiased."

### 9.4 Check of the implementation's claim

Claim under review: "with the treatment and censoring mechanisms correct, the estimator is consistent
when either the competing hazard is correct at both treatment levels or the event hazard among the
competing-free is correct at both levels, and it is not consistent when both are wrong."

| part of the claim | verdict | evidence |
| --- | --- | --- |
| propensity and censoring correct, competing hazard (λ_2) correct at both levels ⇒ consistent | **matches** item 16 case "(ii), (iii) and (iv)" | Sec 3.1, p 6; App p 17 ("$P(A=j|W)$ and $\lambda_2(t| j,W)$ are correctly specified but $\lambda_1(t| j,W)$ may be mis-specified", j = 0, 1) |
| propensity and censoring correct, event hazard (λ_1) correct at both levels ⇒ consistent | **matches** case "(i), (iii) and (iv)" | same; App pp 17-18 |
| "the event hazard among the competing-free" | **matches in continuous time, with a wording caution.** Item 16's λ_1 is the cause-specific hazard among those free of both events, $\lambda_1(t \mid a, w) = \lim h^{-1}P(t \le T < t+h, \epsilon = 1 \mid T \ge t, a, w)$. **[derivation]** In discrete time the hazard of Y "among the competing-free" depends on whether D in the same interval is counted before Y; neither paper says anything about that ordering, so a discrete-time implementation must fix the order itself and test that its λ_1 is the one the identifying formula $P_1(t,a_Y,a_D)$ uses. | Sec 2.3, p 4 |
| "at both treatment levels" | **matches** the theorem's hypotheses: the proof assumes each model correct for "j = 0, 1". **[derivation]** The EIF uses Λ_2 at a = 0 and a = 1 and Λ_1 at a = A, so a model right at one level only is not covered. | App pp 16-17 |
| "not consistent when both are wrong" | **not a theorem.** Item 16 states sufficient conditions only and never asserts inconsistency. **[derivation]** With π and C right but λ_1 and λ_2 both wrong, the cancellation in the proof needs one of them exact; the leftover is a product of the two hazard errors, which is nonzero in general, so the estimator is **not guaranteed** consistent and is generically biased. Item 16's v1 has no simulation of that case (scenario D has no results). Item 17's scenario (vi), two transition hazards wrong in the illness-death analogue, shows the one-step biased. | Sec 3.1; App; item 17 Sec 5.1 |
| rates | **the claim and both papers are silent.** The robustness results are about consistency under misspecified working-model limits, with no rate conditions and no √n theory for the data-adaptive case. **[derivation]** For √n inference with flexible learners the remainder is a sum of products of errors (propensity or censoring error times hazard error, and the λ_1-error times λ_2-error term); a cross-fitted one-step or TMLE needs each product to be $o_P(n^{-1/2})$, which neither paper proves. | |

**Suggested wording** (**[derivation]**): "With the treatment and censoring mechanisms correctly
specified, the estimator is consistent if the cause-specific hazard of the competing event, or the
cause-specific hazard of the event of interest (both among those free of either event), is correctly
specified at both treatment levels (Martinussen and Stensrud 2023, Sec 3.1 and Appendix). Consistency
is not guaranteed when both hazards are misspecified; the theorem gives sufficient conditions only."

### 9.5 What this means for X91 part D (for the plan, not decided here)

- The EIF and one-step of item 16 are in continuous time; part D's discrete-time engine must derive
  its own EIF for the discrete hazards and fix the within-interval order of Y and D, because neither
  source covers it.
- The robustness statement cleverly documents should cite item 16's three-way condition with
  censoring, and item 17's Lemma 3 if the illness-death form is shipped. Neither paper gives rate
  conditions or cross-fitting; interval claims rest on cleverly's own remainder argument, or on the
  bootstrap as both papers do.
- A mutation-style check is available from the sources: right propensity and censoring, one hazard
  wrong (consistent) against both wrong (biased), mirroring item 16 C1 and item 17 (vi).
