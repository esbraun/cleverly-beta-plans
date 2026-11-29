# X99 local source read: history-adjusted MSMs

Local research session on Eric's machine, 2026-11-29, for `x99/source-request.md`.
**[derivation]** marks this session's own reasoning. Files are in `cleverly-references\X99\`.

## Verdict on the route

The route is **sourced in two halves, with the join not published** in anything read.

- **The reduction** is published: the history-adjusted model equals the intersection over `j` of
  ordinary MSMs in which the observed past up to `j` is the baseline (van der Laan, Petersen and
  Joffe 2005, Appendix 1).
- **The TMLE** for a working-model projection with a modifier `V` that is a function of baseline,
  while the regressions condition on all of baseline, is published (Petersen et al. 2014).
- **Applying the second to the first is [derivation]** (section 7). No source read states a TMLE
  for a history-adjusted projection. Zheng et al. (2018) treats a counterfactual modifier, not
  this case.
- The 2007 commentary that states the limitations of these models **was not obtained** (item 5).

## What was read

| item | source | version read |
| --- | --- | --- |
| 1 | van der Laan, Petersen and Joffe (2005), *Int J Biostat* 1(1) Art. 4 | **published** De Gruyter PDF, whole paper. Pages below are its printed article pages |
| 2 | Petersen and van der Laan, Berkeley WP 175 (2005) | the bepress copy, whole paper |
| 3 | Zheng, Luo and van der Laan (2018), *Int J Biostat* 14(1), 20180039 | the publisher's open PDF, which is headed "Automatically generated rough PDF by ProofCheck"; Sections 1-4. Pages are its own |
| 4 | Petersen, Deeks, Martin and van der Laan (2007), *AJE* 166(9):985-993 | **author manuscript**, PMC2561999. Pages are the manuscript's |
| 5 | Robins, Hernán and Rotnitzky (2007), *AJE* 166(9):994-1002 | **not read**: Oxford refuses access, no PMC copy, OpenAlex and Semantic Scholar report it closed |
| 6 | Petersen, Schwab, Gruber, Blaser, Schomaker and van der Laan (2014), *J Causal Inference* 2(2):147-185 | **published** PDF; Sections 2-3 and Appendices A-C |

WP 158 (2004), an earlier and much shorter version of item 1, was opened and not used.

## 1. van der Laan, Petersen and Joffe (2005)

Data `O = (L(0), A(0), …, L(K), A(K), Y = L(K+1))`. Below `a(j)` and `A(j)` with an underline in
the paper, the whole future from `j`, are written `a(j+)` and `A(j+)`.

**(a) The parameter** (eq. (6), p. 11): `θ0(j, a(j+) | V(j)) = E(Y_{Ā(j−1), a(j+)} | V(j))`,
`j = 0..K`, with `V(j)` a user-chosen subset of `(Ā(j−1), L̄(j))`. The model (eq. (7), p. 12) is
**assumed correct**: `θ0 = m_β(j, a(j+) | V(j))`.

- Projection reading (p. 15): a parametric HA-MSM "can be viewed as a way of defining a smooth
  parameter" in the larger model, like least squares, where "the choice of estimating function
  corresponds with selecting the weights in a Hilbert space norm". **No loss, weight or projection
  formula is written.**
- Coefficients may be common over `j` (eq. (8), p. 13) or separate `β_j` solved independently
  (p. 15).
- If only one change of treatment is possible, `V(j)` must contain `Ā(j−1)` (p. 11, p. 20).

**(b) Conditioning.** Only on the past **before** `A(j)`; `A(j)` is part of the future regimen.

- When `V(j)` is the whole observed past the parameter depends on the full-data law alone
  (p. 13). With a subset it is a parameter of the full data **and the treatment mechanism**: a
  different mechanism gives a different parameter (pp. 13-15).
- **No equivalence with a structural nested model blip is stated.** The discussion (p. 29)
  describes SNMMs as modelling the effect of treatment at `j` "conditional on the observed past,
  setting future treatment to 0", and says extending them to a subset of the past, as HA-MSMs
  allow, is future work.
- **[derivation]** From the definitions, with `V(j)` the whole past and a binary `A(j)`,
  `θ0(j, (1,0,…,0) | V) − θ0(j, (0,0,…,0) | V)` is the mean blip at `j` with later treatment at 0.
  With a smaller `V` it averages that blip over the observed law of the past given `V`.

**(c) Identification** (pp. 9-10): consistency with temporal ordering (1), sequential
randomization (2), experimental treatment assignment (3). Theorem 1 (p. 20), eq. (9): the
G-computation formula at each `j`, with `W(j) = (Ā(j−1), L̄(j))` as baseline, given `V(j)`.
Variables are taken as discrete.

**(d) Estimating functions.**

- IPTW (p. 21):
  `IC0^j = h^j(A(j+), V(j), Ā(j−1)) / g0(A(j+) | X, Ā(j−1)) × (Y − m_β(j, A(j+) | V(j)))`,
  `g0(A(j+) | X, Ā(j−1)) = Π_{l=j}^K g0(A(l) | Ā(l−1), L̄(l))`, `h^j` arbitrary. Suggested
  (p. 21): `h^j = g*(A(j+) | V(j), Ā(j−1)) ∂m_β/∂β`.
- With that choice and a linear mean it is weighted least squares over `n × (K+1)` rows with
  weight `g*_n / g_n` (p. 23).
- **Double robust** (eq. (10), p. 23):
  `IC^j = IC0^j − Σ_{l=j}^K { E(IC0^j | Ā(l), L̄(l)) − E(IC0^j | Ā(l−1), L̄(l)) }`.
  The later-node terms are given only in this projection form. No sequential-regression
  expression is written; the paper points to van der Laan and Robins (2002), pp. 319-322.
- The pooled function is `IC = Σ_{j=0}^K IC^j` (pp. 22-25). The sum-space of the `j`-specific
  orthogonal complements lies in the model's; equality "requires a technical proof" (p. 24).
- **No efficient influence curve is written out**, and no efficient `h` is given.

**(e) Robustness and conditions.**

- Eq. (11) (p. 23) and p. 24: unbiased if `g1 = g0` or `Q1 = Q0`, given positivity for `g1`.
- Asymptotic linearity (pp. 25-27), stated "without presentation of the formal conditions". With
  `g` right and `Q_n → Q1`, eq. (12):
  `−c0^{−1} Σ_j { IC^j(g0, Q1) − Π(IC^j(g0, Q1) | T_{G,j}) }`.
- Theorem 2 (pp. 32-33), a one-step estimator with `g` consistent: the linearisation (18); (i) a
  Donsker condition; (ii) `L2` convergence of the function; (iii) a linearisation in `g`; (iv) an
  efficient estimator of that term. The proof is omitted as analogous to van der Laan and Robins
  Theorem 2.4. The discussion (pp. 33-34) asks that the product `(G_n − G0)(Q_n − Q1)` terms be
  `o_P(n^{−1/2})`.

**(f) Pooling and variance** (pp. 26-27). One equation summed over `j`.
`Σ_n = n^{−1} Σ_i IC(O_i) IC(O_i)ᵀ`, where for the double-robust case with `g` right, `−c0^{−1} IC` is
suggested as a conservative influence curve; the bootstrap is offered in general. **[derivation]** The display on p. 27
prints `Σ_n` with the estimating function `IC` and no `c^{−1}`; the covariance of `β_n` is
`c^{−1} Σ_n c^{−1ᵀ}`.

**(g) Substitution estimators.** A likelihood G-computation estimator (pp. 20-21): fit `Q`,
simulate for each `j`, regimen and `v`, then fit the model to the pooled simulated data. **No
TMLE.**

## 2. Petersen and van der Laan, WP 175

An eleven-page application note that refers implementation to "our companion papers".

- **(a)** `E(Y_{Ā(j−1) a(j, j+m−1)}(j+m) | V(j))`, `V(j) ⊂ (Ā(j−1), L̄(j))`,
  `j = 0..K+1−m` (eq. (7), p. 5). Common model over `j` allowed; example linear
  model with `j` interactions.
- **(b)** Conditions on the past before `A(j)`. No blip or SNMM equivalence.
- **(c)** Consistency, temporal ordering, sequential randomization, positivity (eqs. (3)-(6), pp. 4-5).
- **(d)-(g)** No estimating function, influence curve, conditions, variance or TMLE.
- **Differences from item 1:** the outcome is `m` periods ahead (a moving outcome) rather than a
  fixed final `Y`; the regimen has finite length `m`; the subject is the derived "statically
  optimal" dynamic rule.

## 3. Zheng, Luo and van der Laan (2018)

**Counterfactual modifier or observed history?** Counterfactual only.

- Data `(W, A0, V, L0, A1, L1, …, AK, LK)`; `V` lies between `A0` and `A1`.
- Target (eq. (2), p. 4): `ρ(a, v) = E(Y(a) | V(a0) = v)`. Section 2.2 contrasts it with the
  "traditional" history-adjusted `E(Y(A0, a_{1:K}) | V = v, A0 = a0)`, which "may still depend on
  the observed treatment mechanism". **No efficient influence function or TMLE is given for the
  history-adjusted parameter.**
- After eq. (7) (p. 5) the paper prints, for settings "where the modifier `V` is not
  counterfactual", `E_W{ w · Q^a_1(L0, V=v, W) | V=v, A0=a0 }`, with
  `w = P(a0|W)^{−1} / E(P(a0|W)^{−1} | V=v, A0=a0)`, and says it equals a stratified analysis when
  `A0` does not depend on `W`. **[derivation]** That weighted expression reproduces `ρ(a,v)` of
  eq. (6); dropping the weight `w` gives the history-adjusted mean. Do not take the display as the
  history-adjusted estimand.

**Target** (p. 4-5). Working model `m_ψ(a,v) = expit(ψ·φ(a,v))` (3). `ψ` minimises
`−Σ_{a,v} P(V(a0)=v) h(a,v) {ρ log m_ψ + (1−ρ) log(1−m_ψ)}` (4). Identification: positivity and
sequential randomization; `γ(a0,v) = E_W P(V=v | a0, W)` (5);
`ρ(a,v) = E_W{ P(V=v|a0,W)/γ(a0,v) × Q^a_0(v, W) }` (6), `Q^a_t` the iterated regressions (7), (9).

**EIF** (Lemma 1, eq. (12), p. 9): `M(ψ)^{−1} D`, `D = Σ_{t=0}^K D_t + D_V + D_W`, with
`h̃ = h φ`, `C^a_t = I(Ā_t = ā_t) / [g(a0|W) Π_{j=1}^t g(a_j | …)]`:

    D_t = Σ_a C^a_t h̃(a,V) { Q^a_{t+1}(L̄_t, V, W) − Q^a_t(L̄_{t−1}, V, W) }
    D_V = Σ_a I(A0=a0)/g(a0|W) { h̃ [Q^a_0(V,W) − m_ψ] − E_V( h̃ [Q^a_0 − m_ψ] | A0, W ) }
    D_W = Σ_a E_V[ h̃(a,V) (Q^a_0(V,W) − m_ψ(a,V)) | A0 = a0, W ]

Solving it identifies `ψ` if `Q` (which includes the law of `V`) or `g` is correct.

**Full TMLE** (Section 3.3.2, pp. 9-10).

1. Loss: quasi-binomial for each `Q^a_t` (13). Submodel (14):
   `logit Q^a_t(ε) = logit Q^a_t + ε · h̃(a,v) C^a_t(g)`.
2. `t = K` down to `0`: regress the targeted `Q*_{t+1}`, fluctuate (implemented as a logistic
   regression on `φ C^a_t` with weights `h`, pooled over `a`), update.
3. `ψ^1`: weighted logistic regression of `Q*_0(v, W)` on `φ(a,v)` over all `(a, v, i)`, weights
   `h(a,v) Q̂^V(v|a0,W)`.
4. Tilt the density of `V`: `Q^V(ε) ∝ Q^V exp(ε·B)`,
   `B = Σ_a I(A0=a0)/g(a0|W) h̃ {Q^a_0(V,W) − m_ψ}`.
5. Repeat 3-4 until `ε_V ≈ 0`.

**Projected TMLE** (Lemma 2, eq. (15), Section 3.3.4, pp. 10-11): the influence function in the
model where `g(A0|W)` is known,
`D^{A0} = Σ_{t=1}^K D_t + Σ_a I(A0=a0)/g(a0|W) h̃ [Q^a_1(L0,V,W) − m_ψ]`.
Target `Q_t` for `t = K..1`, then one weighted logistic regression of `Q*_1` on `φ(a,V)` with
weights `h I(A0=a0)/ĝ(a0|W)`. Consistent if `g(A0|W)` is right and, for `t ≥ 1`, `g_t` or `Q_t`.
No iteration, no density of `V`.

**Remainder and conditions.** There is **no theorem on asymptotic linearity and no displayed
remainder**; it is asserted "under standard regularity and empirical process conditions"
(pp. 10-11). Section 3.3 (p. 8) states in words a Donsker condition and that the product of the
`L2` errors of the outcome regressions and of the mechanisms vanishes "at a rate faster than
`n^{1/2}`" as printed (**[derivation]** `n^{−1/2}` is meant). Variance: sample covariance of
`M^{−1} D` (or `M^{−1} D^{A0}`).

**Simulation** (Section 4, pp. 11-13). `K = 3`; `A0` is a missingness indicator for a
three-level `V`, `A1` the treatment, later `A_t` censoring; interventions `(1,0,1,1)`,
`(1,1,1,1)`; six-term logistic MSM; `h = P(a1 | v, a0)` taken as known; mechanism products
truncated below at 0.025; `n = 500, 2000`. The text says results are "appraised using 500 and 2000
repetitions" (**[derivation]** the coverage entries are multiples of 0.002, as for 500). Scenarios:
all correct, `g_t` wrong, `Q_t` wrong, `g(A0|W)` always right. **Only the projected TMLE, IPW and
G-computation are simulated.**

| coverage range over six coefficients and both `n` (Table 2) | projected TMLE | IPW |
| --- | --- | --- |
| `Q`, `g` correct | 0.906-0.946 | 0.912-0.966 |
| `g` wrong | 0.932-0.986 | 0.022-0.964 |
| `Q` wrong | 0.896-0.958 | not reported |

## 4. Petersen, Deeks, Martin and van der Laan (2007)

- **Estimator:** IPTW only, by weighted least squares (manuscript pp. 5-6). No double-robust or
  substitution estimator.
- **Weights:** per `j`, denominator `Π_{l=j}^{j+m−1} g(A(l) | Ā(l−1), L̄(l))`; stabilised numerator
  `Π_{l=j}^{j+m−1} g*(A(l) | Ā(j, l−1), V(j))`. Censoring weights multiply in. The treatment
  mechanism was fitted by cross-validated D/S/A logistic regression. No truncation is mentioned.
- **Working models:** linear. `m = 8`, `j = 0..8`, among those not yet switched and never
  resuppressed. Separate per `j`:
  `E(Y(j+8) | …, CD4(j)) = β0 + β1 c(j) + β2 CD4(j) + β3 c(j) CD4(j)`; common over `j` adding
  `j`, `c(j) j`, `j CD4(j)`, `c(j) CD4(j) j` (p. 8).
- **Intervals:** "robust standard error estimates using generalized estimating equations" (table
  footnotes). The methods text says this or the nonparametric bootstrap is needed because each
  subject gives several rows.
- Sample: 100 patients, 116 episodes with an outcome.

## 5. Robins, Hernán and Rotnitzky (2007)

**Not read.** Nothing about incompatibility across `j`, or about the projection under
misspecification, can be stated from it. None of items 1-4 or 6 discusses whether models at different
`j` can all hold at once. Someone with Oxford access would have to supply the article.

## 6. Petersen et al. (2014)

**`V` and the regressions.**

- Section 2.3, p. 153: the working model may condition on "some baseline covariate `V` that is a
  function of the collection of all baseline covariates `L(0)`". The parameter is the projection
  with a user weight `h(d,t,V)`; the choice of `h` changes the target unless the model is correct
  (p. 154).
- Section 3.4, p. 159: the sequential regressions run down to `Q̄^{d,t}_1(L(0))`, on all of `L(0)`;
  only the final step regresses on `(d, t, V)`, with weight `h`.

**Submodel** (Section 3.5, pp. 159-160):
`logit Q̄^{d,t}_k(ε) = logit Q̄^{d,t}_k + ε h1(d,t,V) / g_{0:k−1}`, on those following `d` through
`k−1`; score `h1 I(Ā(k−1) = d̄_{k−1}) / g_{0:k−1} (Q̄_{k+1} − Q̄_k)`;
`h1 = h ∂m/∂β / (m(1−m))` for the logistic model, `h ∂m/∂β` for the linear one.

**Appendix B** (pp. 178-180). Theorem 1, for `Ψ = f(Q̄_{L(1)}, Q_{L(0)})`:

    D* = D*_{L(0)}(Q) + Σ_{d,t} f'_{d,t}(L(0)) Σ_{k=1}^t I(Ā(k) = d̄_k(L̄(k))) / g_{0:k}
                                                  × (Q̄^{d,t}_{L(k+1)} − Q̄^{d,t}_{L(k)})

Corollary 1, for the MSM parameter, with `c(Q) = E Σ_{t,d} h1 ∂m/∂β`:

    D* = c^{−1} Σ_{t,d} h1(d,t,V) (Q̄^{d,t}_{L(1)} − m_β(d,t,V))
       + c^{−1} Σ_t Σ_{k=1}^t Σ_d h1(d,t,V) I(Ā(k) = d̄_k) / g_{0:k} × (Q̄^{d,t}_{L(k+1)} − Q̄^{d,t}_{L(k)})

**Index discrepancy.** The appendix prints `Ā(k)` and `g_{0:k}`; Section 3.5, with the same
`g_{0:k} = Π_{j=0}^k g_{A(j)}`, uses `Ā(k−1)` and `g_{0:k−1}`. **[derivation]** The main text is
right: `Q̄_{L(k+1)} − Q̄_{L(k)}` has mean zero given the past before `L(k)`, so the weight stops at
`A(k−1)`. Code from Section 3.5, not from the appendix display.

The appendix states double robustness: consistent if `Q` or `g` is. **Inference** (Section 3.7,
p. 162): with `g` a maximum-likelihood fit in a correct semiparametric model, `n^{−1} Σ D*²` gives
asymptotically conservative intervals, treating `h` as known (or defining the target by the
estimated `h`); for data-adaptive `g` this is suggested "without proof".

## 7. The join [derivation]

Take node `t`, `H_t = (L̄(t), Ā(t−1))`, `V_t = V_t(H_t)`, regimens `a = (a_t, …, a_K)` in a
declared set (for the node-`t` blip: treatment or not at `t`, reference after). By item 1's
Appendix 1, its assumptions (1) to (3) give item 6's assumptions for the data
`(H_t, A_t, L(t+1), …, A_K, Y)` with `H_t` as baseline. Let `Q^a_{t,K+1} = Y` and, for `l = K` down
to `t`, `Q^a_{t,l} = E(Q^a_{t,l+1} | L̄(l), Ā(t−1), (A_t..A_l) = (a_t..a_l))`. Item 6's Corollary 1,
with its corrected index, then reads

    D_t = Σ_a h1_t(a, V_t) [ Q^a_{t,t}(H_t) − m_β(t, a, V_t) ]
        + Σ_a h1_t(a, V_t) Σ_{l=t}^K  I(A_t..A_l = a_t..a_l) / Π_{s=t}^l g_s  × (Q^a_{t,l+1} − Q^a_{t,l})

and for a model common over `t`, `IF = c^{−1} Σ_t D_t`,
`c = E Σ_t Σ_a h1_t ∂m/∂β`. Pooling the `D_t` per subject before squaring gives the variance, as
item 1 pools its `IC^j`.

Points the plan has to settle:

1. **The target depends on the observed treatment mechanism** unless `V_t` is the whole past
   (item 1 pp. 13-15; item 3 Section 2.2).
2. **The regressions condition on all of `H_t`, not on `V_t`** (item 6's construction).
3. **A projection of the arm means is not automatically a projection of the blip.** With a linear
   working model, the same basis in both arms and a weight `h(V)` equal across the two arms, the
   fitted contrast is the `h`-weighted least-squares projection of the blip onto that basis. With a
   logistic link, unequal arm weights or a smaller basis for the reference arm, it is not.
4. **One model over several `t`** adds restrictions linking the nodes. Whether they can all hold at
   once is the question item 5 is cited for, and it is unread. Separate coefficients per `t`
   (item 1, p. 15) avoid imposing them.
5. Item 6's variance statement assumes a parametric or correctly specified `g`; nothing read proves
   it for data-adaptive nuisances without cross-fitting conditions.
