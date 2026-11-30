# X99 plan: history-dependent treatment effects by targeted estimation

Rev 6.6, 2026-11-30

This plan is meant to stand alone. A reviewer and then an implementer read it with no other
context. Code anchors are `file:line` at cleverly-tmle commit `0950da67`. Paths under `src/` and
`tests/` are in cleverly-tmle; `rows/`, `guide/` and `TRACKER.md` are in cleverly-beta-plans.
Design numbers quoted in sections 2 and 5 come from `rows/X99/design_numbers.py`
(numpy and scipy only; it runs in about three seconds). Marks used below:

- **[source]** a statement read first-hand, with its locator (section 0).
- **[derivation]** this plan's own argument. Each is written out in full in section 2 so that a
  reviewer can check it without the sources, and each has an exact-law check in section 4.

## 0 Sources read

| id | source | version read | what it gives this row |
| --- | --- | --- | --- |
| [VJ] | Vansteelandt and Joffe (2014), *Statistical Science* 29(4):707-731, doi 10.1214/14-STS493 | IMS reprint (arXiv:1503.01589v1), published pagination; read in the cloud (`rows/X99/sources.md`) | Section 5.1, p. 713: the blip with later treatment at the reference, conditional on $A_m$. Eq. (32), p. 718: sequential ignorability, which makes the blip the same whether or not $A_m$ is conditioned on. Section 9, p. 723: SNM parameters are model parameters, undefined off the model |
| [LS] | Lewis and Syrgkanis (2021), arXiv:2002.07285v5 | arXiv v5; read in the cloud; already cited by `StructuralNestedMean` (`src/cleverly/longitudinal/structural.py:1-26`) | Section 3, p. 16: the blip with an all-reference continuation. Assumption 2, p. 17: linear blips with a true $\psi^*$. Sections 4-5: the orthogonal moments `StructuralNestedMean` solves. The related comparator of part (b), never the base result |
| [HA1] | van der Laan, Petersen and Joffe (2005), *Int J Biostat* 1(1) Art. 4, doi 10.2202/1557-4679.1003 | published De Gruyter PDF, whole paper, read locally (`rows/X99/sources-local.md` section 1) | Eq. (6), p. 11: $\theta_0(j, a(j+) \mid V(j)) = E(Y_{\bar A(j-1), a(j+)} \mid V(j))$, conditioning only on the past before $A(j)$. Pp. 9-10: identification assumptions (1)-(3). **Appendix 1, Theorem 1, p. 20, eq. (9): the G-computation formula at each $j$ with $W(j) = (\bar A(j-1), \bar L(j))$ as the baseline**, the published reduction this plan uses. Pp. 13-15: with $V(j)$ a strict subset of the past, the parameter depends on the treatment mechanism. P. 15: separate coefficients per $j$ allowed; a projection reading only in words. Eq. (10), p. 23: the double-robust estimating function in projection form. No TMLE, no efficient influence curve written, no stated equivalence with an SNMM blip (p. 29) |
| [HA2] | Petersen and van der Laan, Berkeley WP 175 (2005) | bepress copy, read locally (sources-local section 2) | Nothing beyond [HA1] for this row (no estimating function, influence curve or TMLE) |
| [P14] | Petersen, Schwab, Gruber, Blaser, Schomaker and van der Laan (2014), *J Causal Inference* 2(2):147-185, doi 10.1515/jci-2013-0007 | published PDF, Sections 2-3 and Appendices A-C (sources-local section 6; earlier locators in `docs/references.md:899`) | **Section 2.3, p. 153: $V$ may be any function of all baseline covariates $L(0)$; the parameter is the projection with a user weight $h(d,t,V)$**, and $h$ changes the target unless the model is correct (p. 154). **Section 3.4, p. 159: the sequential regressions condition on all of $L(0)$; only the last step regresses on $V$.** **Section 3.5, pp. 159-160: the submodel $\mathrm{logit}\,\bar Q_k(\varepsilon) = \mathrm{logit}\,\bar Q_k + \varepsilon h_1/g_{0:k-1}$ on those following $d$ through $k-1$**, with $h_1 = h\,\partial m/\partial\beta$ for the linear model. Appendix B, Theorem 1 and Corollary 1, pp. 178-180: the EIF, **printed with the weight index one step late** ($I(\bar A(k))$, $g_{0:k}$); Section 3.5 is right. Section 3.7, p. 162: the variance statement, for a maximum-likelihood $g$ in a correct model |
| [ZLV] | Zheng, Luo and van der Laan (2018), *Int J Biostat* 14(1) 20180039 | publisher's "rough PDF", Sections 1-4, read locally (sources-local section 3) | Counterfactual modifiers $V(a_0)$ only. Section 2.2: the history-adjusted mean "may still depend on the observed treatment mechanism"; no EIF or TMLE for it. Lemma 1, eq. (12), p. 9 and Lemma 2, eq. (15), pp. 10-11: the full and the projected TMLE for a counterfactual modifier. **A design reference for section 2.5 (the projected TMLE is the analogue of this plan's IPCW-only route, which the plan rejects), not a base result.** No asymptotic-linearity theorem. Section 4: $K = 3$, $n \in \{500, 2000\}$, about 500 repetitions, projected-TMLE coverage 0.896-0.986 |
| [PD] | Petersen, Deeks, Martin and van der Laan (2007), *AJE* 166(9):985-993 | author manuscript PMC2561999 (sources-local section 4) | An applied HA-MSM by IPTW with GEE robust SEs and separate per-$j$ linear models. Background only |
| [RHR] | Robins, Hernán and Rotnitzky (2007), *AJE* 166(9):994-1002 | **not read** (no access) | Its subject, the compatibility of models across $j$, matters only to a model common over nodes, which this row does not offer (section 1.3). Nothing is cited from it |
| [DWHS] | Díaz, Williams, Hoffman and Schenck (2023), *JASA* 118(542) | as recorded in `docs/technical-reference/msm-projections.md:140-160` | Section 5.2, p. 852 and Theorem 3, p. 853: the cross-fitted construction the shipped pooled pass uses (fluctuation on all rows) |
| [vdLG] | van der Laan and Gruber (2012), *Int J Biostat* 8(1) | as recorded in `docs/references.md:898` | Theorem 2, p. 13: the double robustness of the longitudinal EIF that section 2.6 rewrites as a sum of products |

Where the two halves meet. [HA1] Appendix 1 reduces the history-adjusted parameter at node $t$ to an
ordinary longitudinal MSM with $H_t$ as the baseline. [P14] gives the TMLE of an ordinary MSM
projection whose modifier is a function of the baseline while the regressions condition on the
whole baseline. **No source read states a TMLE for a history-adjusted projection, nor that a
history-adjusted MSM contrast is a projection of the blip.** Both joins are [derivation] (sections
2.2 to 2.4), with their own exact-law checks (section 4). Censoring before node $t$ makes $H_t$
partly unobserved; its handling (section 2.5, stage B) is also [derivation], built from standard
steps.

`rows/X99/sources-local.md` merged to plans `main` as plans #1055.

## 1 Scope

### 1.1 What ships

A new estimator `cleverly.longitudinal.BlipProjection` and its result `BlipProjectionResult`. For
each declared node $t$ and each non-reference level $a$ of $A_t$ it reports the coefficient vector
$\beta_{t,a}$ of the $w$-weighted least-squares projection of the node-$t$ blip
$\gamma_t(H_t, a) = E[Y(\bar A_{t-1}, a, \underline r) - Y(\bar A_{t-1}, r_t, \underline r) \mid H_t]$
onto the declared features $\varphi_t(H_t)$ (section 2.1). It is a TMLE: the shipped pooled
longitudinal MSM pass (`src/cleverly/longitudinal/msm.py:575-850`) run on a sub-panel whose baseline
is $H_t$, plus, when some units are censored before $t$, a pre-node targeting stage. Supported:

- end-of-study outcomes (PR 1); survival and competing-risk cumulative incidence and repeated
  outcomes at declared horizons $h \ge t$, and `eliminate=` (PR 3);
- censoring at or after node $t$ (PR 1) and censoring before node $t$ (PR 2);
- binary and categorical nodes at $t$ and later, with a declared reference level per node; any node
  kind (binary, categorical, dose, mixed) before $t$, where it is history;
- several nodes in one fit, separate coefficients per node, with the joint covariance of the
  fixed-dimension stack;
- in-sample and cross-fitted fits (default ten folds), observation weights, clusters, declared known
  node mechanisms, `markov_order`;
- Wald intervals, the joint covariance, simultaneous multiplier bands over every reported
  coefficient, `truncation_curve`, and the diagnostics of section 6.

The features use the term grammar of `StructuralNestedMean(blip_features=...)`
(`src/cleverly/longitudinal/structural.py:411-503`): column names or tuples of names for products,
reading baseline columns, covariates through node $t$ and treatments before $t$, the intercept
always included. The projection weight is $w_t(H_t) \ge 0$: uniform by default, or a callable
`weights(node, frame)` declared `weights_kind="known"`, where `frame` is
`LongitudinalData.policy_frame(t)` (`data.py:3380`): $W$, $L_1, \dots, L_t$ and the earlier
treatments $A_1, \dots, A_{t-1}$ under their column names, with no column of $A_t$ or later. The
same weight therefore serves every cell of the node, which section 2.2 needs.

### 1.2 What is refused, with the text

Every refusal raises `CapabilityError` with the reason code shown and is pinned by a test (section
4, B16). Every refusal but the last row fires before any learner.

| request | code | text (condition; alternative) |
| --- | --- | --- |
| `link="logit"` or `"log"` | `different_estimand` | "a logit or log working model over the two arm means is not a projection of the blip: the arm-mean contrast of a nonlinear link is a contrast of two projections, each on its own scale. BlipProjection fits the identity-link projection, whose contrast is the projection of the blip (docs/technical-reference/blip-projections.md)."; alternative: "For a working model of the arm means on a link scale, fit LTMLE(regimens, msm=MSM(..., link='logit')) on the cells you want." |
| `msm=` or `regimens=` | `api_redirection` | "BlipProjection builds its own two-cell working model at each node, with the same features and the same weight in both cells, so it takes no working model and no regimens."; alternative: "Declare features= and weights=; for a working model over regimens fit LTMLE(regimens, msm=MSM(...))." |
| a continuous or mixed node at $t$ or later | `different_estimand` | "the blip at node {t} holds node {s} at a fixed dose, and a static dose on a continuous treatment is not pathwise differentiable (Díaz et al. 2023, Section 4), so no regular estimator of the projection exists."; alternative: "Fit a modified treatment policy with LTMLE, or declare the node categorical." (mirrors `src/cleverly/longitudinal/regimen.py:2060-2072`) |
| a design whose treatment is held over the nodes (`treatment="A"`) | `api_redirection` | "a held design has one decision at node 1 and no later decision to hold at the reference, so its only blip is the effect of the baseline decision given the baseline."; alternative: "Fit LTMLE({'treat': 1, 'control': 0}, msm=MSM(design=..., design_kind='known')) with the modifiers in the design." |
| a horizon $h < t$ on a survival or repeated outcome | `invalid_declaration` | "the blip at node {t} is an effect on an outcome after node {t}; horizon {h} is measured before the treatment it would measure." (no alternative; the code needs none) |
| a feature that reads $A_t$ or later, or a covariate after $t$ | `invalid_declaration` | the shipped parser texts, `structural.py:417-438` |
| `weights=` callable without `weights_kind="known"` | `invalid_declaration` | the shipped declaration text of `MSM(weights=...)` (`src/cleverly/msm.py:556-645`) |
| $M_t$ singular on the realized rows | `invalid_declaration` | the shipped rank text of `check_projection_rank` (`src/cleverly/msm.py:188-216`), naming the node. That function raises `DataError` (`msm.py:203-216`); `BlipProjection.fit` evaluates $\varphi_t$ and $w_t$ on the rows at risk at $t$ before any learner, runs the check there, and re-raises it as this `CapabilityError` |
| a cell whose followers all hold one outcome value | `invalid_declaration` | the shipped pooled-fluctuation text (`msm.py:667-693`), naming the node. It is raised inside the backward pass, after the learners of later nodes have run, so it is the one refusal not made before any learner |

`truncation_curve` is supported; `refute` and every sensitivity row are refused with
`implementation_gap` naming X82 (section 6).

### 1.3 What is out of scope

- **One coefficient vector common over nodes.** Not offered (no keyword). [HA1] eq. (8), p. 13
  allows it, but the restrictions it imposes across nodes are exactly what [RHR] is cited for and
  nobody here has read. Separate coefficients per node, stacked, are the [HA1] p. 15 form.
- **A later continuation other than the reference** (a rule, or the observed policy as in causal
  excursion effects). A different estimand; not offered.
- **The reference-arm projection** $\alpha_t$ (the projection of $\mu_t(\cdot, r)$). It is computed
  and kept in the node record, not reported as a parameter (open question 1).
- `SDR`, hazard targeting (`survival_model="hazard"`), `repeats > 1`, the bootstrap and the
  jackknife variance: the keywords do not exist on `BlipProjection`.

## 2 Theory

### 2.1 Notation and estimand

Data $O = (W, L_1, A_1, C_1, L_2, A_2, C_2, \dots, L_K, A_K, C_K, Y)$, as in
`src/cleverly/longitudinal/data.py:1-60`: $C_s = 1$ means still observed after node $s$, censoring is
monotone and sits after $A_s$. A survival outcome replaces $Y$ by absorbing $Y_s$ after $C_s$. The
history at node $t$ is $H_t = (W, \bar L_t, \bar A_{t-1})$, observed when $\bar C_{t-1} = 1$ (and,
on a survival outcome, when no event occurred through $t-1$). Write $r_s$ for the reference level of
node $s$ (default: the first level, as `StructuralNestedMean` uses, `structural.py:385-388`).

Fix $t$ and a level $a \ne r_t$. Let $Y^{(t,a)}$ be the outcome with censoring prevented at every
node, treatment natural before $t$, $A_t = a$, and $A_s = r_s$ for $s > t$. Define

$$
\mu_t(h, a) = E[Y^{(t,a)} \mid H_t = h], \qquad \gamma_t(h, a) = \mu_t(h, a) - \mu_t(h, r_t),
$$

$$
\beta_{t,a} = \arg\min_b E^\ast\big[ w_t(H_t)\{\gamma_t(H_t, a) - b^\top\varphi_t(H_t)\}^2 \big]
= M_t^{-1} E^\ast[w_t\varphi_t\gamma_t(\cdot, a)], \quad M_t = E^\ast[w_t\varphi_t\varphi_t^\top],
$$

where $E^\ast$ is the expectation over the law of $H_t$ with censoring before $t$ prevented and
everything else natural. On a survival outcome $w_t$ carries the factor $1\{\text{no event through }
t-1\}$, so the projection is over the histories of those still at risk at $t$.

Properties of the estimand, each stated in the docs page:

1. **Defined off the blip model.** $\beta_{t,a}$ exists whenever $M_t$ is invertible. If
   $\gamma_t(\cdot, a) = \psi^\top\varphi_t$ for some $\psi$ (the linear blip model of [LS]
   Assumption 2 with $c(a) = 1\{A_t = a\}$), then $\beta_{t,a} = \psi$ **for every weight** $w_t$.
   Otherwise it depends on $w_t$ (law P: $\beta_2 = (0.220, -0.036, -0.051)$ at $w = 1 + 0.5W$ and
   $(0.197, -0.038, -0.022)$ at $w = 1$).
2. **It depends on the law of the history before $t$.** $\gamma_t$ is a function of the whole
   history; the projection averages it over the law of $H_t$. That law holds the covariates
   $W, L_1, \dots, L_t$ and the treatments $\bar A_{t-1}$ drawn from the observed mechanism, and on
   a survival outcome it is restricted to the at-risk set at $t$, which depends on the treatment
   and the hazard before $t$. A different treatment mechanism, covariate law or at-risk set before
   $t$ can give a different $\beta_{t,a}$; none does when $\gamma_t \in \mathrm{span}\,\varphi_t$.
   [HA1] pp. 13-15 state the mechanism dependence for history-adjusted MSMs with $V(j)$ a strict
   subset of the past; [ZLV] Section 2.2 repeats it. The parameter is "the best $\varphi$-summary of
   the node-$t$ effect in the population as observed, and as treated, up to $t$".
3. **It equals the SNMM blip where that model holds.** [VJ] eq. (32), p. 718: under sequential
   ignorability at $t$, conditioning on $A_t$ does not change the blip, so $\gamma_t$ is the blip of
   [VJ] Section 5.1 and of [LS] Section 3. [derivation] Hence on a law where the linear blip model
   holds with features $\varphi_t$, $\beta_{t,a}$ equals the `StructuralNestedMean` coefficients.
   [HA1] p. 29 states no such equivalence; it is this plan's.

### 2.2 Identification

Assumptions: (I1) consistency; (I2) sequential exchangeability of $(A_s, C_s)$ for $s \ge t$ and of
$C_s$ for $s < t$, given the observed past; (I3) positivity:
$\lambda_s = g_s(d_s \mid H_s)\,\pi_s(H_s, d_s) > 0$ along each cell's path for $s \ge t$ (with
$d_t = a$ or $r_t$, $d_s = r_s$ after), and $\pi_s(H_s, A_s) = P(C_s = 1 \mid H_s, A_s) > 0$ for
$s < t$; (I4) $M_t$ invertible; (I5) $w_t$, $\varphi_t$ known and bounded.

- **Post-node part [source].** [HA1] Appendix 1, Theorem 1, p. 20, eq. (9): under (I1)-(I3) the
  G-computation formula holds at node $t$ with $W(t) = H_t$ as the baseline. In the sequential
  regression form the package uses: $\bar Q^a_{K+1} = Y$ and, for $s = K, \dots, t$,
  $\bar Q^a_s(H_s) = E[\bar Q^a_{s+1} \mid H_s, A_s = d^a_s, C_s = 1]$; then
  $\mu_t(h, a) = \bar Q^a_t(h)$. Every regression conditions on the whole $H_s$, not on
  $\varphi_t$ ([P14] Section 3.4, p. 159).
- **Pre-node part [derivation, standard].** For a function $F$ of $H_t$, under (I2)-(I3) for $s < t$,
  $E^\ast[F(H_t)] = E[R_1]$ with $R_t = F(H_t)$ and
  $R_s(H_s, A_s) = E[R_{s+1} \mid H_s, A_s, C_s = 1]$ for $s = t-1, \dots, 1$ ($R_{s+1}$ a function
  of $(H_{s+1}, A_{s+1})$ for $s + 1 < t$). This is the g-formula of an intervention on censoring
  alone, with natural treatment, so the regressions read the observed $A_s$; it is the
  identification of the shipped censored LTMLE restricted to censoring nodes.
- **The MSM reduction [derivation].** Take the cells $c \in \{$levels of $A_t\}$, each the regimen
  "$c$ at $t$, reference after", and the identity-link working model
  $m(c, H_t; \theta) = \alpha^\top\varphi_t + \sum_{a \ne r_t} 1\{c = a\}\,\beta_a^\top\varphi_t$ with
  projection weight $h(c, H_t) = w_t(H_t)$ for every cell. The normal equations are, for the
  $\alpha$ block, $E^\ast[w\varphi\{\sum_c (\mu_t(\cdot,c) - m(c))\}] = 0$, and for each $\beta_a$
  block, $E^\ast[w\varphi(\mu_t(\cdot,a) - \alpha^\top\varphi - \beta_a^\top\varphi)] = 0$.
  Subtracting gives $E^\ast[w\varphi(\mu_t(\cdot,r_t) - \alpha^\top\varphi)] = 0$, so
  $\alpha = \mathrm{Proj}_w\,\mu_t(\cdot, r_t)$, $\alpha + \beta_a = \mathrm{Proj}_w\,\mu_t(\cdot, a)$,
  and, the projection being linear, $\beta_a = \mathrm{Proj}_w\,\gamma_t(\cdot, a)$. This needs the
  identity link, the same basis $\varphi_t$ in every cell and the same weight in every cell. With a
  logit link the coefficients solve two nonlinear equations whose difference is not a projection of
  $\gamma_t$; with cell-specific weights, $\beta_a = \mathrm{Proj}_{w_a}\mu(\cdot,a) -
  \mathrm{Proj}_{w_r}\mu(\cdot,r)$; with a smaller reference basis the blocks do not decouple. The
  API offers none of these (section 1.2), and mutation M7 checks the weight (section 4).
- **Horizons.** On a survival, competing-risk or repeated outcome a cell is a (level, horizon)
  pair, and the shipped pass puts the horizon inside the design (`msm.py:25-31`). `BlipProjection`
  uses the design $\varphi_t \otimes 1\{\text{horizon} = h\}$ in both blocks, so $\alpha$ and each
  $\beta_a$ have one block per declared horizon $h \ge t$. The normal equations then split by
  horizon, and each horizon decouples as above: $\beta_{t,a,h}$ is the projection of the blip on the
  outcome at $h$. No coefficient pools horizons. When `horizons=None`, each node declares every
  horizon from that node on, counted in nodes from one.

### 2.3 The parameter as a fixed-dimension stack

For node $t$ write $\beta_t = (\beta_{t,a})_{a \ne r_t}$, dimension $p_t(J_t - 1)$. The reported
vector is the stack over the declared nodes, of fixed dimension $\sum_t p_t(J_t - 1)$. Each block
is asymptotically linear on the same $n$ units (section 2.4), so the stack is jointly asymptotically
linear with the stacked curves, by the fixed-dimension stack of
`docs/roadmap.md:277` ("a fixed-dimension stack"). No restriction links the nodes.

### 2.4 The efficient influence curve [derivation]

Write $I^a_{t:s} = \prod_{u=t}^{s} 1\{A_u = d^a_u\}C_u$, $\bar\lambda^a_{t:s} = \prod_{u=t}^s
\lambda^a_u$ and $\bar\pi_{s} = \prod_{u=1}^{s} \pi_u(H_u, A_u)$, $\bar\pi_0 = 1$, $\bar C_0 = 1$.

**Post-node terms.** For fixed $h$, the conditional regimen mean $\mu_t(h, a)$ has the
sequential-regression gradient, conditional on $H_t = h$ ([P14] Section 3.5 weights, [vdLG]):

$$
D^a_{\mathrm{post}} = \sum_{s=t}^{K} \frac{I^a_{t:s}}{\bar\lambda^a_{t:s}}\big(\bar Q^a_{s+1} - \bar Q^a_s\big).
$$

The residual of the node-$s$ regression, $\bar Q^a_{s+1} - \bar Q^a_s$, is weighted by the
indicators and probabilities **through node $s$**: $\bar Q^a_s$ is the regression given
$(H_s, A_s = d^a_s, C_s = 1)$, so the residual has mean zero given the past through $A_s, C_s$,
and the weight stops there. In [P14]'s indexing ($L(k)$ before $A(k)$, $\bar Q_{L(k)}$ given the
past before $L(k)$) this is Section 3.5's $I(\bar A(k-1))/g_{0:k-1}$, not Appendix B's
$I(\bar A(k))/g_{0:k}$. Test B5 fails under the appendix's index.

**Pre-node terms.** For a fixed $F$, the gradient of $E^\ast[F(H_t)]$ is

$$
D_{\mathrm{pre}}(F) = (R_1 - E[R_1]) + \sum_{s=1}^{t-1} \frac{\bar C_s}{\bar\pi_s}\,(R_{s+1} - R_s),
\qquad R_t = F(H_t),
$$

with no treatment factor, because treatment before $t$ is natural.

**The chain rule.** Let $F_\beta(H_t) = w_t\varphi_t\{\gamma_t(H_t, a) - \varphi_t^\top\beta_{t,a}\}$,
so $\beta_{t,a}$ solves $E^\ast[F_\beta] = 0$, and $\partial_\beta E^\ast[F_\beta] = -M_t$. Along a
submodel $P_\varepsilon$ with score $S$, $\partial_\varepsilon E^\ast_\varepsilon[F_{\beta,\varepsilon}]$
has two parts: the change of the law of $H_t$ with $F$ fixed, which is $E[D_{\mathrm{pre}}(F_\beta)S]$,
and the change of $\gamma_t$ with the law of $H_t$ fixed,
$E^\ast[w\varphi\,\partial_\varepsilon\gamma_t] = E[(\bar C_{t-1}/\bar\pi_{t-1})\,w\varphi\,
E\{(D^a_{\mathrm{post}} - D^{r_t}_{\mathrm{post}})S \mid H_t\}]$, using the IPCW form of $E^\ast$ and
that $w\varphi$ is a function of $H_t$. The implicit-function step gives

$$
\boxed{\;\mathrm{IC}_{\beta_{t,a}} = M_t^{-1}\Big[ D_{\mathrm{pre}}(F_\beta) + \frac{\bar C_{t-1}}{\bar\pi_{t-1}}\,
w_t\varphi_t\big(D^a_{\mathrm{post}} - D^{r_t}_{\mathrm{post}}\big)\Big].\;}
$$

With no censoring before $t$ ($\bar C_{t-1} \equiv 1$) it reduces to
$M_t^{-1}w_t\varphi_t[\gamma_t - \varphi_t^\top\beta_{t,a} + D^a_{\mathrm{post}} -
D^{r_t}_{\mathrm{post}}]$, which is the $\beta_a$ block of [P14] Corollary 1 (with the Section 3.5
index) for the two-cell MSM of section 2.2 on the sub-panel, because the decoupled design makes the
$\beta_a$ row of $c^{-1}$ act on the difference of the cell brackets. That block is what the shipped
`_influence` computes (`msm.py:1006-1057`). The model is nonparametric, so this gradient is the
efficient influence curve; $M_t$ and $w_t$ are means and functions of the law and $H_t$, with no
estimated projection weight (`docs/roadmap.md:282`, "a fixed full-rank projection" excludes only
estimated weights). $D_{\mathrm{pre}}$ is linear in $F$, so
$D_{\mathrm{pre}}(F_\beta) = D_{\mathrm{pre}}(w\varphi\gamma) - D_{\mathrm{pre}}(w\varphi\varphi^\top)\beta$.

**Independent check, done.** `rows/X99/design_numbers.py` builds law Q (section 5.2: three binary
nodes, informative censoring at node 1, nonlinear blip, nonconstant $w$), computes $\beta_2$ from
the full trajectory table, and compares the boxed curve with the complex-step Gateaux derivative of
that functional at each of the 212 support points: largest gap $3.6 \times 10^{-14}$. The fast tier
repeats this check against the implementation (B2).

### 2.5 The estimator

For each declared node $t$, with one outer split drawn on the full panel and shared by every node:

**Stage A (nodes $t, \dots, K$): the shipped pooled MSM pass on a sub-panel.**

1. Rows: those in the study at $t$ ($\bar C_{t-1} = 1$, and event-free through $t-1$ on a survival
   outcome), $n_t$ of them.
2. The sub-panel (`LongitudinalData.from_node`, section 3.1): baseline $= H_t$, encoded as the
   shipped mechanism design encodes it (`data.py:3477-3571`): $W$, $L_1, \dots, L_t$ and one block
   per earlier treatment (drop-first indicators for a categorical node, the dose and its atom
   indicators for a dose, the component design for a mixed node); nodes $t..K$ renumbered $1..K-t+1$.
3. Observation weights stay $w^{\mathrm{obs}}$. Every nuisance learner of the sub-panel is fitted
   with $w^{\mathrm{obs}}$ only, as on any `LTMLE` fit: under (I2) the regressions among
   $\bar C_{t-1} = 1$ need no inverse-censoring weight, and the shipped pass hands `data.weights`
   to every learner (`sequential.py:1899`, `:1938`, `:2710`, `:3051`), so an estimated factor there
   would enter fold $k$'s training fits through a mechanism fitted on fold $k$'s held-out rows.
4. The prefix factor $\kappa_i = 1/\hat{\bar\pi}_{t-1,i}$ (the full-panel censoring mechanism, out of
   fold above one fold, bounded below by the lower `g_bounds` value; on an `eliminate=` fit the
   product with the eliminated-cause factor, `Mechanism.censoring_observed`, `sequential.py:410-422`)
   enters only where the curve needs it: the stage-A fluctuation loss weight and the assembled
   curve. Without censoring before $t$, $\kappa \equiv 1$.
5. Cells: one per level of $A_t$ (crossed with each declared horizon on a curve outcome, section
   2.2), regimen ("$c$" at sub-node 1, reference after). Working model: the design of section 2.2,
   evaluated once from the SNM feature evaluator (`structural.py:558-562`) on the full panel at the
   sub-panel rows. Its per-row cell weight is $h_i = w_t(H_{t,i})\,\kappa_i$, the same in every cell
   of the row. The shipped pass reads the MSM weight only in the fluctuation loss weight
   (`src/cleverly/longitudinal/msm.py:706`), in the rank check and in the stage-A projection (`msm.py:960-978`, `:1006-1057`),
   never in a learner. So $\kappa$ reaches the loss weight $w^{\mathrm{obs}}\,w_t\,\kappa\,/\hat{\bar\lambda}$
   and nothing else. Stage A's own projection, now $\kappa$-weighted, is not reported (the next
   paragraph says why). The arrays are handed to `MSM(design=..., weights=..., design_kind="known",
   weights_kind="known")` as closures over precomputed arrays. The "known" declaration is internal:
   $\kappa$ is estimated, and its derivative is carried by stage B's $D_{\mathrm{pre}}$, not by the
   stage-A curve, which `BlipProjection` does not use.
6. Fit `LTMLE(cells, msm=..., q_bounds=<full-panel scaler bounds>, simultaneous=False)` on the
   sub-panel with `_frozen_folds` set to the full split restricted to the sub-panel rows
   (`src/cleverly/longitudinal/estimator.py:5756`, `:9811-9833`) and the private flag `_fold_first`
   (section 3.2), which keeps each fold's untargeted sub-node-1 predictions on every sub-panel row.
   This is the shipped lockstep pass: one stacked fluctuation per node over every follower of every
   cell, design $\varphi$ per cell block ([P14] Section 3.5; above one fold, untargeted fold
   recursions on training rows, stitched, then one pooled update on all rows, [DWHS] Section 5.2).
   Each node's stacked score solves
   $P_n\,w^{\mathrm{obs}}\kappa\,w\varphi\,(I/\hat{\bar\lambda})(\bar Q^{*}_{s+1} - \bar Q^{*}_s) = 0$
   per cell block. Calling the public `LTMLE.fit` inside another estimator has a precedent:
   `StructuralNestedMeanResult.check_model` (`structural.py:2785-2806`).
7. Read $\bar Q^{*c}_t$ and the per-cell residual sums from the result (`cell_terms`, section 3.2),
   and the per-fold untargeted $\bar Q^{(k)c}_t$ from `MSMRegimenFit.fold_first`.

**Stage B (nodes $t-1, \dots, 1$), only when some unit is censored before $t$.** A TMLE of the
censoring-only g-formula (monotone coarsening, natural treatment) for the
$q_t = p_t(J_t-1) + p_t(p_t+1)/2$ components of
$F = (w\varphi\gamma_t, \mathrm{vech}(w\varphi\varphi^\top))$, as a backward pass over nodes
$t-1, \dots, 1$ with the shipped two-step cross-fitted structure:

- *Design.* Every stage-B regression at node $s$ reads $W$, $L_1, \dots, L_s$ and every treatment
  block $A_1, \dots, A_s$, unwindowed whatever `markov_order` says
  (`LongitudinalData.full_history_design(s, include_current=True)`, section 3.1). The target reads
  any column of $H_t$, so its conditional mean given $(H_s, A_s)$ depends on early columns even
  when the law is Markov; the shipped outcome sequence is unwindowed for the same reason
  (`data.py:3223`, `sequential.py:3416`).
- *Initial fits, above one fold.* In each outer fold $k$, form
  $F^{(k)} = (w\varphi(\bar Q^{(k)a}_t - \bar Q^{(k)r}_t), \mathrm{vech}(w\varphi\varphi^\top))$ from
  fold $k$'s untargeted stage-A models (from `fold_first`), on fold $k$'s training rows with
  $\bar C_{t-1} = 1$. Regress it down through $s = t-1, \dots, 1$ on fold $k$'s training rows, each
  node among rows with $\bar C_s = 1$ (learner `pseudo_learner`, weights $w^{\mathrm{obs}}$), and
  predict fold $k$'s held-out rows. Stitch the held-out predictions into one initial $R^{0}_s$ per
  node. No fold reads the targeted stage-A values or another fold's held-out rows. This is
  [DWHS] Section 5.2, Steps 1-4, extended by $t-1$ nodes; it is what the shipped
  `untargeted_fold_recursions` does for a longer panel (`sequential.py:5607-5740`). In sample, the
  same regressions run on all rows from the untargeted stage-A $\bar Q^{c}_t$.
- *Pooled targeting.* Start from $R^{*}_t = F_n = (w\varphi\hat\gamma^{*}_t, \mathrm{vech}(w\varphi\varphi^\top))$,
  the targeted stage-A value. For $s = t-1, \dots, 1$: the pseudo-outcome is $R^{*}_{s+1}$ and the
  initial is the stitched $R^{0}_s$; one stacked logistic fluctuation over the $q_t$ components on all
  rows with $\bar C_s = 1$, design the component indicators, loss weight
  $w^{\mathrm{obs}}/\hat{\bar\pi}_s$ (the product with the eliminated-cause factor on an
  `eliminate=` fit), solved by `solve_fluctuation` (`src/cleverly/fluctuation/iterative.py:558`).
  Each component $j$ is scaled to $[0,1]$ by a fixed range: $[l_j, u_j]$, the smallest and largest
  value of component $j$ over $F_n$ and every fold's $F^{(k)}$ on the rows at risk at $t$ (the
  `OutcomeScaler` rule applied to that union), padded by $10\delta(u_j - l_j)$ on each side, with
  $\delta = 10^{-3}$. On a survival or competing-risk outcome a unit whose event fell at any node
  $s < t$ stays in the stage-B regression at every later step before $t$ with target zero and is
  fitted only where still at risk, so the range and the constant-component rule include zero
  whenever any unit observed before $t$ had an event before $t$ (not only at $t - 1$; an
  implementation that looked only at $t - 1$ was wrong at $t \ge 3$, caught by law El3). The scaled $R^{0}_s$ is clipped into $[\delta, 1 - \delta]$ before the logit,
  and the clipped share per node and component is reported in the diagnostics, as the hazard engine
  clips and reports its initial hazards (`clipped_shares`, `src/cleverly/longitudinal/hazard.py:4003-4009`).
  The padding matters. Several components have conditional means exactly at an end of their data
  range (on Q, five of the nine, since $wL_2A_1 = 0$ when $A_1 = 0$), so an unpadded clip moves a
  correct initial and breaks the $R$-right branch: B11 (i) on Q then errs by $(1.7, 1.7, -3.7) \times
  10^{-5}$, and with the padded range by 0 (`design_numbers.b11_i_clip`). Every value inside the data
  range maps into $(\delta, 1 - \delta)$, so only an initial that extrapolates beyond the data range
  is clipped. That happens in the $\pi$-right branch: the main-terms linear initials of B11 (ii) and
  D-R leave the data range in 4 of the 9 components on Q, and the error with $\pi$ right is still 0
  (`m15_gap`). Both branches are therefore exact under the clip, and the law module computes both.
  The targeted $R^{*}_s$ is then evaluated on the rows at risk at $s$ and carried down.
- *Estimate.* $b_n$ and $M_n$ are the $w^{\mathrm{obs}}$-weighted means of $R^{*}_1$ over the $n$
  rows, and $\beta_{t,n} = M_n^{-1}b_n$.

Each component's score at node $s$ is $P_n w^{\mathrm{obs}}(\bar C_s/\hat{\bar\pi}_s)(R^{*}_{s+1} - R^{*}_s) = 0$,
the $s$-th term of $D_{\mathrm{pre}}$; the first term is solved by taking the mean. $D_{\mathrm{pre}}$ is
linear in $F$, so solving every component solves $D_{\mathrm{pre}}(F_\beta)$. Without censoring before $t$
stage B is skipped and $b_n$, $M_n$ are the sample means over the $n$ rows, which is what stage B
returns there (with $\hat{\bar\pi} \equiv 1$ each node's score preserves the mean); B8 checks both.

**Why stage B rather than IPCW alone.** Solving the projection on the sub-panel with weights
$w^{\mathrm{obs}}\kappa$ (stage A's own coefficients) is the analogue of [ZLV]'s projected TMLE
(Lemma 2): consistent only when the pre-node censoring mechanism is right, and its curve needs the
derivative of the estimated $\hat{\bar\pi}_{t-1}$. Stage B makes the pre-node part doubly robust
(section 2.6; B11 and the study cells D-$\pi$ and D-R check both branches) and its curve is the
boxed one. The cost is $q_t$ small regressions per earlier node and fold.

**The curve.** Assembled from the stored pieces: stage A's per-cell residual sums times
$\bar C_{t-1}\kappa\,w\varphi$, plus $D_{\mathrm{pre}}$ from stage B's targeted
$R^{*}$, mapped back to all $n$ rows (zero post part on rows not in the study at $t$), times
$M_n^{-1}$, with the observation weight multiplying row-wise as the shipped curve does. Variance:
the empirical covariance of the stacked curves, cluster-summed with `id=`, Student $t$ references by
the shipped cluster rules.

### 2.6 Remainder and the linear-remainder verdict

[derivation, standard telescoping] For one cell, with $\bar Q^{n}_{0,s}(H_s) =
E_0[\bar Q_{n,s+1} \mid H_s, A_s = d_s, C_s = 1]$,

$$
\Psi(\bar Q_n) - \psi_0 + P_0 D_{\mathrm{post}}(\bar Q_n, \lambda_n)
= \sum_{s=t}^{K} E_0\Big[\frac{I_{t:s-1}}{\bar\lambda_{0,t:s-1}}\Big(\frac{\bar\lambda_{0,t:s}}{\bar\lambda_{n,t:s}} - 1\Big)\big(\bar Q^{n}_{0,s} - \bar Q_{n,s}\big)\Big],
$$

conditional on $H_t$ (the one-node case is $E[(g_0/g_n - 1)(\bar Q_0 - \bar Q_n)]$). The same
identity with $\bar\pi$ in place of $\bar\lambda$ and $R$ in place of $\bar Q$ gives the pre-node
remainder. So

$$
\beta_{t,n} - \beta_{t,0} = (P_n - P_0)\mathrm{IC} + M^{-1}\big\{\mathcal R_{\mathrm{post}} + \mathcal R_{\mathrm{pre}} + \mathcal R_{\times}\big\} + o_P(n^{-1/2}),
$$

with $\mathcal R_{\mathrm{post}} = E^\ast[w\varphi\sum_c \pm(\bar\pi_{0,t-1}/\bar\pi_{n,t-1})\,\mathrm{Rem}^c(H_t)]$,
$\mathcal R_{\mathrm{pre}}$ the pre-node sum applied to $F_\beta$, and the cross term
$\mathcal R_\times = E^\ast[(\bar\pi_{0,t-1}/\bar\pi_{n,t-1} - 1)\,w\varphi(\gamma_0 - \gamma^{*}_n)]$.
Every term is a product of a mechanism error and a regression error, so each vanishes when the
mechanisms or the regressions are right (B11 checks all three, including a closed-form both-wrong
remainder), and the interval needs the product rates of [DWHS] Theorem 3 with cross-fitting, bounded
density ratios, a fixed number of cells and a full-rank realized $M_t$. When $\hat\pi_{<t}$ is a
correctly specified parametric model, $\|\hat\pi - \pi_0\| = O_p(n^{-1/2})$, so
$\mathcal R_{\mathrm{pre}} = o_p(n^{-1/2})$ as soon as the stage-B regressions are $L_2$-consistent at
any rate. A stage-B library whose limit $R_\infty$ misses $R_0$ leaves
$\mathcal R_{\mathrm{pre}} = O_p(n^{-1/2})$: the point stays consistent, but the estimator then carries
a $\hat\pi$-estimation term that the boxed curve omits. Under the X129 policy (`guide/decisions.md`, 2026-11-29)
the support label states this rate condition as an assumption that the user checks with the
library's learner-assessment tools; no study certifies a learner. The learned cell (N-sl) fits the
study Super Learner to every nuisance on law N, stage B included, and is the adaptive arm of the
claim; it certifies no learner (section 5.3).

The empirical-process term $(P_n - P_0)$ of the difference between the estimated and the limiting
curve is controlled as in the shipped construction
(`docs/technical-reference/msm-projections.md:150-160`), and the two stages are built so that its
premise holds:

- Every initial fit of fold $k$ is a function of fold $k$'s training rows alone. The stage-A
  learners see $w^{\mathrm{obs}}$ only (step 3). The stage-B initial regressions regress fold $k$'s
  own untargeted $F^{(k)}$, built from fold $k$'s stage-A models on its training rows. The
  mechanisms $\hat\lambda$ and $\hat{\bar\pi}$ are out of fold. B13 checks fold purity for both
  stages. One held-out quantity does reach the training fits: `subset` renormalises the
  observation weights to mean one over the sub-panel rows (`data.py:2515-2580`), and which rows
  enter depends on every row's censoring before $t$. That is one scalar per sub-panel, a
  fixed-dimension index like the $\varepsilon$ below, so it leaves the argument intact. Each fold
  scales its stage-B regressions by the padded range of its own $F^{(k)}$ over its training rows and
  returns them unscaled, so the scaling range never reaches an initial fit; only the targeting uses
  the pooled range over all rows at risk, a fixed-dimension index like $\varepsilon$ (a lasso
  stage-B learner witnesses this, since a learner linear in its target cannot).
- The targeting adds a fixed-dimension index to those fixed functions: one $\varepsilon$ per term,
  cell and node in stage A; $q_t$ per node in stage B; and $\beta$. The stage-B pseudo-outcome
  $F_n$ is the targeted stage-A value, a fixed-dimension function of out-of-fold initial fits, and
  it enters only the pooled solve on all rows, as the targeted $\bar Q^{*}_{s+1}$ enters the shipped
  pooled pass.

In sample, a Donsker condition on the nuisance classes replaces that argument, as for the shipped
in-sample LTMLE. [P14] Section 3.7 states
its variance only for a parametric $g$; the data-adaptive claim here rests on cross-fitting and on
the registered study (section 5), not on [P14].

**Linear-remainder verdict: not of the linear-remainder form.** $w_t$ and $\varphi_t$ are known
functions of $H_t$. No step regresses on an estimated index: the fluctuation designs are
$\varphi_t$ times cell indicators (stage A) and component indicators (stage B); $\hat\lambda$,
$\hat{\bar\pi}$ and $\kappa$ enter only as loss weights and in the curve; the stage-B regressions
take an estimated *outcome* ($F_n$) on observed covariates, as every sequential regression does.
No reduced regression or mechanism on $(g_n, \bar Q_n)$ enters, so no H1/H2 restriction is needed
and no non-H1 cell is required (`guide/science.md`, "The linear-remainder check").

### 2.7 Natural-extension record

Base results: [HA1] Appendix 1 Theorem 1 (the reduction) and [P14] Sections 2.3, 3.4, 3.5 with
Corollary 1 (the TMLE, corrected index); [DWHS] Section 5.2 and Theorem 3 (cross-fitting). Steps:
the reduction to a sub-panel (a re-indexing that [HA1] Theorem 1 licenses); the decoupling of
section 2.2 (linear algebra); an indicator reduction per level; the chain rule for the pre-node
stage (a composition with the censoring-only g-formula); a fixed-dimension stack over nodes and
levels; the cluster as unit. No step is recorded as open in any source read; no new limit theorem
is needed. The record joins `docs/technical-reference/natural-extension-verdicts.md` (section 7).

## 3 Code

### 3.1 `src/cleverly/longitudinal/data.py`: the sub-panel

New method `LongitudinalData.from_node(self, time: int) -> tuple[LongitudinalData, BoolArray]`. It
returns the sub-panel of section 2.5 step 2 and the row mask of the full panel it holds. The
sub-panel keeps the observation weights of its rows (section 2.5 step 3).

New method `LongitudinalData.full_history_design(self, time: int, *, include_current: bool = False)
-> FloatArray`: `history_design(time, include_current=...)` with the window ignored, that is
$W$, $L_1, \dots, L_t$ and every treatment block from node 1 (`data.py:3477-3571` without the
`window_covariates` and `window_arm_start` reads at `:3537-3547`). Without `markov_order` it equals
`history_design` bit for bit. `from_node` builds the sub-panel baseline from it and stage B
regresses on it.

- Rows: `uncensored_through(time - 1)` and, on a survival outcome, `event_free_through(time - 1)`
  (`data.py:3055`, `:3162`); built with `subset` (`data.py:2515-2585`) and then re-indexed with
  `dataclasses.replace`.
- Baseline: `full_history_design(time)`: `baseline`, `time_varying[:time]` and the earlier
  treatment blocks, in the order and encoding of `history_design(time)`, with names `{column}` for a binary node and `{column}[{level}]` for an indicator; a repeated outcome's
  earlier $Y_s$ arrive through `time_varying` as they do today.
- Node arrays (`treatment`, `uncensored`, `time_varying[time:]` with an empty first block,
  `event`, `cause_event`, `retained`, `repeated`, `component_values`) sliced from `time - 1`; shared
  per-node fields (`treatment_names`, `treatment_levels`, `node_kinds`, `treatment_components`,
  `component_levels`, `censoring_names`, `event_names`, `dose_supports`, `dose_atoms`,
  `repeated_names`, `time_varying_names`) sliced; `known_mechanisms` re-indexed by a new
  `KnownNodeMechanisms.from_node` (`src/cleverly/data/known_mechanism.py:884`); `time_grid` sliced;
  `markov_order` kept; `panel` and `unit_ids` subset.
- `weights`, `weight_spec`, `cluster`: as `subset` sets them (the observation weights of the rows,
  renormalised to mean one, scale folded into `weight_spec`). The renormalisation is undone where
  the curve is mapped back to the $n$ rows (B18).
- A test, like the one for `_ROW_FIELDS` and `_SHARED_FIELDS` (`data.py:153-196`), checks that every
  field has a `from_node` rule.

Why a sub-panel and not a start-node option on the pass. A start node inside the full panel would
need the outcome regressions after $t$ to read the observed earlier treatments, which the shipped
recursion deliberately omits (`history_design` docstring, `data.py:3507-3530`, and the pinned call
site in `tests/unit/test_sequential_design.py`), and a regimen with natural treatment before $t$,
which the regimen layer refuses (`regimen.py:2611-2624`, `NaturalCourse` nodes). The sub-panel makes
the shipped MSM contract, "the design is handed the baseline frame" (`data.py:3457-3475`), true by
construction with $V = \varphi_t(H_t)$, keeps every shipped guard (positivity bounds, the pinned-cell
refusal, the memory guard, fold integrity), and lets a test assert that the stage-A result is a
plain `LTMLE(msm=)` fit bit for bit. It copies $n_t \times$ (history width) floats per node, which
the memory guard already prices.

### 3.2 `msm.py`, `sequential.py`, `estimator.py`: expose the cell terms and the fold values

- Factor the first half of `_influence` (`msm.py:1006-1057`) into
  `cell_terms(data, steps, scaler) -> tuple[FloatArray, FloatArray]` returning the raw
  $\bar Q^{*}_1$ `(n, C)` and the unscaled per-cell residual sums `(n, C)`; `_influence` calls it.
  `BlipProjection` calls it with the scaler the result keeps (`estimator.py:2199`).
- `FoldRecursionCell` (`sequential.py:5171`) gains `keep_first: bool = False`. With it,
  `_untargeted_recursion_in_fold` also returns the fold's untargeted node-1 prediction on every row
  of the panel (training and held-out), and `untargeted_fold_recursions` (`sequential.py:5607`)
  stacks them into `StitchedInitial.fold_first: FloatArray | None`, shape `(K, n)`. In sample it is
  `None` and the untargeted node-1 prediction of the single fit is used.
- `MSMRegimenFit` gains `fold_first: FloatArray | None = None`, shape `(K, n, C)`, filled by
  `fit_regimens_msm` when the cells ask for it. `LTMLE` gains the private class attribute
  `_fold_first: bool = False`, beside `_frozen_folds` (`estimator.py:5756`), threaded through
  `_run_recursion` (`estimator.py:3848`) to `fit_regimens_msm`.
- The `_influence` docstring (`msm.py:1027`) cites [P14] Appendix B Corollary 1; add that the code
  weights each residual by the indicators and probabilities through its own node, Section 3.5's
  $I(\bar A(k-1))/g_{0:k-1}$, and that the appendix prints the index one step late.

All four changes are result-neutral for every shipped fit: the defaults reproduce today's arrays,
and no committed study moves (no declaration; a refactor).

### 3.3 `src/cleverly/longitudinal/blip.py` (new)

- `BlipProjection.__init__(nodes=None, *, features=None, weights=None, weights_kind=None,
  reference=None, horizons=None, outcome_learner=None, pseudo_learner=None, treatment_learner=None,
  censoring_learner=None, competing_learner=None (falls back to `censoring_learner`, then
  `treatment_learner`), n_folds=10, learner_folds=5,
  g_bounds=DEFAULT_LTMLE_G_BOUNDS, q_bounds=None, alpha=0.9995, max_iter=20, tol=1e-10,
  alpha_sig=0.05, simultaneous=True, n_multiplier=DEFAULT_N_REPLICATES,
  multiplier_kind=DEFAULT_KIND, band_scale=DEFAULT_BAND_SCALE,
  band_reference=DEFAULT_BAND_REFERENCE, random_state=None, run_id=None, n_jobs=1, **refused)`.
  `nodes` lists nodes (counted from one) or treatment names; `None` is every decision node.
  `reference` maps a node to a level label. `weights` is `weights(node, frame)` with `frame` the
  `policy_frame(t)` of the rows at risk at $t$ (section 1.1). `refused` holds `link`, `msm`,
  `regimens` (section 1.2) and otherwise goes to `refuse_unsupported` (`estimator.py:1409`).
- `BlipProjection.fit(data, *, outcome, treatment, baseline, time_varying, censoring, id, weights,
  weights_type, weights_estimated, family, continuous_treatment, treatment_probabilities,
  censoring_probabilities, mechanism_law, eliminate)`: prepares with `_SequentialEstimator._prepare`
  as `StructuralNestedMean.fit` does (`structural.py:1525-1538`), parses features with
  `_parse_blip_features` (`structural.py:462-503`, moved to a shared private module so both
  estimators import it), runs the refusals (including the rank check of section 1.2 on
  $\varphi_t$ and $w_t$ at the rows at risk at $t$), classifies (section 6), draws one split
  (`_folds`, as `estimator.py:9864-9884`), fits the full-panel censoring mechanism when stage B is
  needed (`Mechanism`, `src/cleverly/longitudinal/sequential.py:308`; stage B reads
  `censoring_observed`, the product with the eliminated-cause factor on an `eliminate=` fit,
  `sequential.py:410-422`), then per node stage A and stage B (`_prefix.py` below), assembles the curves and the estimates (`make_estimate`), bands
  (`simultaneous_bands`), status (`supplies_inference`, the shipped longitudinal status rules), and
  records warnings: every warning an inner fit raises is re-raised once with its node named.
- `blip_projection(data, **kwargs)`: the one-call form, as `snmm` (`structural.py`, `__all__`).
- Names: `blip_projection[{treatment}:{level}:{feature}]`, the level as `_node_levels` writes it
  (`structural.py:385-388`), so a `StructuralNestedMean` name maps by its prefix; on a curve outcome
  the shipped infixes (`estimator.py:1038-1044`, `_index` at `:1074-1083`) add the horizon and cause.

### 3.4 `src/cleverly/longitudinal/_prefix.py` (new): stage B

`target_prefix(data, folds, mechanism, targeted: FloatArray (n, q), fold_targets: FloatArray | None
(K, n, q), rows: BoolArray, time, *, learner, g_bounds, alpha, max_iter, tol, n_jobs) -> PrefixFit`.
`targeted` is $F_n$ on the rows at risk at $t$; `fold_targets[k]` is $F^{(k)}$ from fold $k$'s
untargeted stage-A models (`None` in sample). Fields `means (q,)`, `curve (n, q)`, `initial`
(the stitched $R^0_s$ per node), `nodes: tuple[Fluctuation, ...]`, `learner_diagnostics`. The
regressions read `full_history_design(s, include_current=True)`; the fold jobs fan out with
`map_parallel` as `untargeted_fold_recursions` does. The regression learner is `pseudo_learner`
(default `outcome_learner`), as for every pseudo-outcome regression.

### 3.5 `BlipProjectionResult`

A frozen dataclass and `Mapping[str, ParameterEstimate]`, beside `StructuralNestedMeanResult`
(`structural.py:2305`). Fields: `estimates`, `influence_curves`, `data`, `config`
(`BlipConfig`: nodes, references, feature names, weights kind, horizons, causes, n_folds, g_bounds,
q_bounds, alpha_sig, support key, fit seed), `folds`, `node_fits: tuple[LongitudinalResult, ...]`
(stage A), `prefix_fits: tuple[PrefixFit | None, ...]`, `reference_projection` (the $\alpha_t$ point
values, no interval), `provenance`, `simultaneous`, `estimator` (the template, for `refit`),
`label`. Methods: `blip(node, level=None) -> DataFrame`, `covariance(names=None)`, `node_fit(node)`,
`summary(detail=)`, `to_frame()`, `plot(**kwargs)` (forest), `diagnostics()`, `validate()`,
`assess(...)`, `sensitivity`, `replayability`, `refit(data)`, `save(path)`. Class attributes
`assessment_family = "blip"`, `fitted_method = "tmle"`. Summary and repr in
`src/cleverly/longitudinal/_blip_summary.py` (new), following `_structural_summary.py`.

### 3.6 Exports, support and assessment

- `src/cleverly/longitudinal/__init__.py`: export `BlipProjection`, `BlipProjectionResult`,
  `blip_projection`.
- `src/cleverly/_support.py`: `blip_key` and `classify_blip_fit`, modelled on `structural_key` and
  `classify_structural_fit` (`_support.py:1625-1690`, `:2537-2585`).
- `src/cleverly/_support_rows.py`: rows `G66.*` (next free id after G65; check at implementation),
  modelled on `G42` (`_support_rows.py:5954-6008`), added with the registered study (PR 4d).
- `src/cleverly/assessment.py`: family `"blip"` in `_FAMILY_METHODS` (`assessment.py:350-363`) with
  method `"tmle"`, and its capability rows (section 6), modelled on the structural rows
  (`assessment.py:668-760`).

## 4 Tests

Exact-law module `tests/discrete_law_blip.py` (new): laws P, P0, Q, K, S, V, R, Mk4 and El (section
5.2 gives P, P0, Q, K, S, V; R is P with a repeated outcome; Mk4 and El are below). It shares no code
with `src/`: the functional of section 2.1 from the trajectory table, the boxed curve, the remainder
of section 2.6 and the `StructuralNestedMean` limit, by enumeration, as `rows/X99/design_numbers.py`
does. Fits on an exact law lay the support out as rows with probability weights and saturated
`GLM`s, the pattern of `tests/unit/test_structural_nested_mean.py` (W1).

- **Mk4** ($K = 4$, for `markov_order=1`; `design_numbers.make_mk4`): $W \sim$ Bernoulli(0.5);
  $\mathrm{logit}\,P(L_1) = -0.3 + 0.6W$; $\mathrm{logit}\,P(L_{s+1}) = -2.95 + 3.5L_s + 0.5A_s - 0.2W$;
  $\mathrm{logit}\,P(A_s) = -1 + 2L_s + 0.5A_{s-1} - 0.3W$; informative
  $\mathrm{logit}\,P(C_s = 1) = 1.5 - 0.8W - 1.5L_s + 2.5A_s$ at $s = 1, 2, 3$ (smallest
  $\bar\pi_3 = 0.030$); $\mathrm{logit}\,P(Y) = -0.5 + 0.4W + 0.6L_4 + 0.3A_3 + A_4(-1 + 3L_4 + 0.5W)$.
  Every conditional is Markov of order 1, so the windowed mechanism design is correct for $g$ and
  $\pi$. Declared node 4 has features $(1, L_1)$ and weight $1 + 0.5W$; the order-1 window at
  $s = 3$, $(W, L_2, L_3, A_2, A_3)$, does not hold $L_1$. Truth $\beta_4 = (-0.108, 0.123)$.
- **El** (`design_numbers.make_el`): V (the survival law of section 5.2) with Q's informative node-1
  censoring, $P(C_1 = 1) = \mathrm{expit}(2 - 2W + 1.5A_1)$, and a second cause, an absorbing
  competing event $D_1$ at node 1 with $\mathrm{logit}\,P(D_1) = -1.6 + 0.8W - 0.9A_1$, declared in
  `eliminate=`. Within node 1 the order is $C_1$, then $D_1$, then the remaining cause, as the
  competing factor $P(D_t = 0 \mid H_t, C_t = 1)$ of `Mechanism.competing` reads it
  (`sequential.py:410-422`). `eliminate=` needs a competing-risk outcome
  (`LongitudinalData.eliminating`, `data.py:2963-3005`), and with one cause left the data are a
  single-cause survival fit that keeps the declared censoring (`retained=self.uncensored`,
  `data.py:3031-3050`), so El is built on V and not on an end-of-study law; B15 asserts that the
  declared $C_1$ survives elimination. It reports the risk of the remaining cause at node 3, with
  declared nodes 1 and 2. The prevented law removes both the censoring and the eliminated cause
  before node 2, so stage B's $\pi_1$ is the product $P(C_1 = 1)\,P(D_1 = 0)$
  (`Mechanism.censoring_observed`); neither factor is trivial. Truth $\beta_2 = (0.198, -0.129, 0.013)$.

New modules: `tests/unit/test_blip_projection_exact.py` (B1-B11 post-node, B20),
`test_blip_projection_prefix.py` (B8, B11's pre-node branches and the all-wrong check, M14-M16,
B18, B19), `test_blip_projection_stack.py` (B12-B14, B13's stage-B fold purity, M18, M19, the pooled
score, the reports and the assessment), `test_blip_subpanel.py` (B15), `test_blip_projection_refusals.py` (B16),
`test_blip_projection_record.py` (B17-B18), `tests/e2e/test_blip_projection.py`. Each joins the tier
list of `tests/tiers.py` that its subject requires and stays inside `tests/ci-budget.json`.

| id | check | the failure it exists to see |
| --- | --- | --- |
| B1 | on P, P0, Q, K, S, V, R, Mk4 and El, every reported coefficient at every declared node equals the enumerated projection to 1e-9, in sample and at five folds (exact laws are fold-invariant). On V at horizons 2 and 3 each horizon has its own block (section 2.2), and a design pooled over horizons fails | the estimand, the sub-panel, both stages, the horizon blocks and the eliminated-cause product |
| B2 | the reported curve equals the complex-step Gateaux derivative of the B1 functional at every support point, `rtol=0`, `atol=1e-10`, at oracle nuisances and at a nonzero fluctuation (an initial $\bar Q$ off by `logit + 0.3` at node $t+1$ with $g_0$: the targeted fit is exact and every stacked score is below `tol`) | a sign or a block of the curve; a counterfactual block at $\varepsilon = 0$ is seen through the nonzero-$\varepsilon$ variant |
| B3 | **one nonzero witness per history feature.** Law P is built so that each feature column of each node has a coefficient of magnitude at least 0.02 and an IC column with variance at least 0.5: node 1 $W$ (0.207); node 2 $L_2$ ($-0.036$), $A_1$ ($-0.051$) and the product $L_2{*}A_1$ (law P2, the same law with that term declared); node 3 $L_3$ (law Q). Mutations: **M1** earlier treatment read at its reference instead of its observed value (`_phi` with `overrides`, `structural.py:558-562`, and the sub-panel baseline built from the reference) moves the $A_1$ coefficient by more than 1e-3; **M2** $L_t$ read from block $t-1$ moves the $L_2$ coefficient; **M3** stage-A regressions on $\varphi_t$ only (not all of $H_t$; [P14] Section 3.4) fails B1 on P, where $W$ drives $Y$ but is not a node-2 feature | a feature that vanishes or reads the wrong column; regressions on $V$ only |
| B4 | **M4, the later-node terms dropped**: residuals of nodes $s > t$ set to zero in the curve. On P at node 2 the exact curve SD falls to 0.10-0.11 of the truth per coefficient (`design_numbers.py`), so B2 fails by more than 0.1 at some support point. **M5** drops the node-$t$ residual and fails B2 likewise | the later-node terms of the roadmap's acceptance |
| B5 | **M6, the [P14] Appendix B index**: each residual weighted through the next node ($I^a_{t:s+1}/\bar\lambda^a_{t:s+1}$) fails B2 on P. Added also to `tests/unit/test_influence_gateaux_longitudinal_msm.py` for the shipped `LTMLE(msm=)` | the printed index error |
| B6 | **M7, cell-specific weight**: $w$ applied to the treated cell and 1 to the reference cell fails B1 on P (the node-2 intercept moves from 0.220 to a value the law module prints, by at least 0.01); on S the same mutation leaves B1 passing, which is the property-1 witness (S's blip is in the span) | the equal-weight condition of section 2.2 |
| B7 | **M8** later nodes left natural instead of at the reference fails B1 on P (A3 moves Y); **M8b** the node-2 reference taken as level 2 on K moves both level coefficients; **M8c** a declared `reference=` equals the fit of the recoded data to `REDUCTION_TOL` | the continuation and the reference |
| B8 | pre-node stage on Q: **M9** complete case (stage B replaced by the sub-panel means of $w\varphi\hat\gamma^{*}_t$ and $w\varphi\varphi^\top$ with weights $w^{\mathrm{obs}}$ only, no $1/\hat{\bar\pi}$, for both $b_n$ and $M_n$) fails B1 by the exact bias (intercept $-0.035$, $A_1$ $+0.035$ at node 2; `design_numbers.py`); **M10** $D_{\mathrm{pre}}$ dropped from the curve fails B2; **M11** $\bar\pi_{s-1}$ in place of $\bar\pi_s$ in the curve fails B2. Reductions: with no censoring before $t$, stage B run anyway equals the skipped path to `tol`, and the curve equals the shipped `_influence` $\beta$ block to `REDUCTION_TOL` (`rtol=1e-10`, `atol=1e-12`: $M_n^{-1}b_n$ and the shipped $2p$ solve, `msm.py:971-978`, agree in algebra, not in floating point) | the pre-node terms and their index |
| B9 | node 1 equals `LTMLE({c: (c, r, ..., r)}, msm=MSM(<same design>))` to `REDUCTION_TOL`, estimate and curve, in sample and at five folds, on P with censoring | the reduction to the shipped estimator |
| B10 | on S, every node's coefficients equal `StructuralNestedMean(blip_features=<same>)` to 1e-9 for $w = 1$ and $w = 1 + 0.5W$; on P0 (P without censoring; `StructuralNestedMean` refuses censored data, `structural.py:1645-1646`) the two fits differ by the law module's closed form to 1e-9; at the last node of P0, `BlipProjection` with $w = g_K(1 - g_K)$ (the law's known $g$, as a known weight) equals the law module's SNM limit to 1e-9 (at the last node the orthogonal moment of [LS] solves $E[g(1-g)\varphi(\gamma - \varphi^\top\psi)] = 0$) | the related comparison of part (b) on exact laws |
| B11 | remainder. Post-node, on P: $g_0$ with a wrong $\bar Q$ (main-terms logistic) and $\bar Q_0$ with a wrong $g$ are each exact to 1e-9. Pre-node, on Q: (i) a wrong $\hat\pi_{<t}$ (main terms without $A_1$) with saturated stage-B regressions and (ii) wrong stage-B regressions (main terms) with $\pi$ right are each exact to 1e-9. With the retention, the stage-B regressions and stage A's outcome fit all wrong and stage A's mechanisms right, so $\mathcal R_{\mathrm{post}} = 0$ (fixed logit perturbations $\delta$), the error equals $M^{-1}(\mathcal R_{\mathrm{post}} + \mathcal R_{\mathrm{pre}} + \mathcal R_\times)$ from the law module to 1e-9 on Q, and halving $\delta$ divides it by $4 \pm 0.3$. Loss-weight mutations, which an oracle fit cannot see: **M14** stage A's loss weight without $\kappa$, under a node-3 initial $\bar Q$ off by `logit + 0.3 + 0.4 W` on Q, fails B1 at node 2 by $-0.0070$ on the intercept (0.13 SD at $n = 4000$; `design_numbers.m14_gap`), while the $\kappa$-weighted fit stays exact. The shift must leave the fluctuation span: a constant shift is removed by the intercept of $\varphi_t$ whatever the loss weight (gap 0, `m14_gap(0)`), and $W$ is read by $\kappa$ and not by $\varphi_2$. **M15** stage B's loss weight at $\hat{\bar\pi}_{s-1}$, under branch (ii), fails B1 at node 2 by $-0.014$ on the intercept and $+0.0145$ on $A_1$ (0.26 and 0.24 SD; `m15_gap`); on El at node 2, **M17** the censoring factor alone (`censoring_factor_observed`) in place of the product fails B1 under branch (ii) by $+0.0064$ on $A_1$ and B2 at oracle nuisances by 0.20, and **M20** the competing factor alone (`competing_observed`) fails B1 by $+0.016$ on $A_1$ and B2 by 0.33, while the product is exact (`design_numbers.el_numbers`). Branch (i) is checked under the padded clip of section 2.5 (`b11_i_clip`: 0; unpadded $3.7 \times 10^{-5}$). Each gap is computed by `tests/discrete_law_blip.py` and asserted against its floor (1e-3; the B2 gaps against 1e-3 at a support point) by the exact-law module of the PR that ships the mutation, before the mutation's own test: M14, M15 in PR 2, M17, M20 in PR 3. A missed floor redesigns the law, not the test | a first-order term hiding inside the remainder; a loss weight that only a wrong nuisance exposes |
| B12 | stack: `covariance()` equals the empirical covariance of the stacked curves; the node-1/node-2 covariance on P is nonzero (at least 0.05 in correlation); a block-diagonal mutation fails | the joint covariance |
| B13 | cross-fitting and fold purity: each sub-panel split is the full split restricted (a fresh draw fails); no fold solves a fluctuation (inherited, `tests/unit/test_cross_fitted_longitudinal_msm.py`). For each fold $k$, replacing the outcomes and censoring indicators (before $t$ included) of fold $k$'s held-out rows leaves `MSMRegimenFit.fold_first[k]` and stage B's fold-$k$ initial fits unchanged to 1e-12, compared on fold $k$'s training rows, which both sub-panels hold. The replacement changes which rows enter the sub-panel and so the scalar of `subset`'s weight renormalisation (`data.py:2515-2580`); the check therefore runs with uniform $w^{\mathrm{obs}}$, where the renormalisation leaves every weight at 1, and again with non-uniform $w^{\mathrm{obs}}$ and unpenalised `GLM` learners, which that scalar does not move; **M18** $\kappa$ in the stage-A learners' observation weights (rev 1's construction) and **M19** stage B's initial fits regressed from the targeted stage-A values (also rev 1) each break it. Stage B's pooled score is solved on all rows, and a fold-local stage-B fluctuation leaves it unsolved by more than 1e-4 | the [DWHS] construction in both stages |
| B14 | weights and clusters: B1 under observation weights; with `id=` the variance sums the curve within clusters, and dropping the cluster changes it by more than 10% on a law with a shared cluster effect (the W8 pattern of `StructuralNestedMean`) | the curve's unit |
| B15 | `from_node`: every field has a rule; known mechanisms re-indexed equal the declared node-$t$ factors; a repeated $Y_{t-1}$ sits in the sub-panel baseline; on V the rows with an event before $t$ are out, and **M12** keeping them with $H_t$ filled fails B1; the earlier-treatment encoding equals `full_history_design(t)` column for column, and under `markov_order=1` on Mk4 it differs from the windowed `history_design(4)`, which is $W, L_3, L_4, A_2, A_3$ (`window_arm_start`, `data.py:3244-3254`), by the $L_1$, $L_2$ and $A_1$ columns; on El the eliminated fit keeps the declared $C_1$ (`retained`, `data.py:3050`) | the container |
| B16 | each refusal of section 1.2 raises `CapabilityError` with its code and text (the rank refusal wraps the shipped `DataError`); every one but the pinned-cell refusal fires before any learner, checked with a learner that counts its fits | refusals |
| B17 | support key, label and status per configuration; `save`/`load` round trip; summary and repr snapshot; `truncation_curve` at the fit's own bound reproduces the fit | the record |
| B18 | on Q with observation weights, the curve's scaling back to $n$ rows: **M13** scaling stage A's curve by $n_t/n$ fails B2 | the sub-panel weight normalisation |
| B19 | unwindowed stage B on Mk4 under `markov_order=1`: B1 and B2 pass at node 4; **M16** stage B on the windowed `history_design(s, include_current=True)` (the shipped order-1 window, which keeps $A_1$ at $s = 3$) fails B2 at oracle $g$ and $\pi$ by 9.01 at a support point, and fails B1 under a wrong $\hat\pi_{<4}$ (logistic main terms on the window without $A_s$, which Mk4's $C_s$ reads; dropping $A_{s-1}$ would leave the true model) by $+0.0016$ on the $L_1$ coefficient, while the unwindowed stage B under the same wrong $\hat\pi$ is exact (`design_numbers.mk4_numbers`). The law was tuned until that B1 gap cleared the 1e-3 floor (the product of a mechanism error and the window's miss is small). Both floors are asserted in PR 2's exact-law module. B1 alone at a right $\pi$ cannot fail: stage B is doubly robust in $(\pi, R)$, so the windowed regression is wrong but harmless to the point | the window dropping a column the target reads |
| B20 | the weight frame: the callable receives `policy_frame(t)` without $A_t$, and a recording callable sees no column of $A_t$ or later; on P a weight reading $A_1$ ($w = 1 + 0.5A_1$) equals the enumerated projection to 1e-9 | the frame of `weights(node, frame)` |

e2e: a fit on `make_longitudinal` (with censoring) at two nodes, ten folds, a Super Learner; the
summary prints; the user-guide example runs (`tests/unit/test_documentation_runtime.py`).

## 5 Studies

### 5.1 Placement and shape

One gated study `blip-projection` (Python only; no external comparator exists for this target).
Related comparison: the shipped `StructuralNestedMean` on the same draws of law S (where the linear
blip model holds) and, descriptively, of law P (where it does not). `StructuralNestedMean` is itself
comparator-backed against EconML `DynamicDML`
(`docs/technical-reference/structural-dynamic-effects.md:391-425`). No R phase. Evidence label:
"Python property evidence"; the SNM rows are a related comparison, not parity.

### 5.2 Laws

Every law is an exact finite law except N. Nodes are binary unless stated, and $W \sim$ Bernoulli(0.5). The logistic conditionals are those of `rows/X99/design_numbers.py` (`make`): $A_1 \mid W$; $C_1$; $L_2 \mid W, A_1$; $A_2 \mid W, A_1, L_2$; $C_2$; $L_3 \mid L_2, A_2, A_1$; $A_3 \mid L_3, A_2$; $C_3$. The outcome is

$\mathrm{logit}\,P(Y = 1) = -0.6 + 0.5W + 0.6L_3 + A_1(0.4 + 1.2W) + A_2(0.5 + 0.9L_2A_1 - 0.6L_2 + 1.5W) + A_3(0.3 + 0.5L_3)$.

The features are $(1, W)$ at node 1, $(1, L_2, A_1)$ at node 2 and $(1, L_3)$ at node 3. The weight is $w = 1 + 0.5W$ at every node. `tests/studies/blip_projection_laws.py` holds every law, truth and sampler. The design test recomputes each number this section quotes from it.

| law | what differs | declared nodes | truth (node 2) |
| --- | --- | --- | --- |
| P | no censoring at node 1; censoring at nodes 2 and 3 (after or at $t$ for $t \le 2$) | 1, 2 | $\beta_2 = (0.2200, -0.0355, -0.0513)$ and $\beta_1 = (0.0903, 0.2071)$. At $w = 1$, $\beta_2 = (0.1968, -0.0381, -0.0222)$. The blip is not in the span, because $W$ drives it |
| P0 | P without censoring (`make(cens=False)`), for `StructuralNestedMean`, which refuses censored data | 1, 2, 3 | $\beta_2$ as for P, since censoring at or after $t$ moves no truth; the SNM limit comes from the law module |
| Q | P plus informative censoring at node 1, $P(C_1 = 1) = \mathrm{expit}(2 - 2W + 1.5A_1)$ (80% retained) | 1, 2, 3 | $\beta_2$ as for P. The complete-case $\beta_2$ (weights $w^{\mathrm{obs}}$ only) is biased by $(-0.035, 0.002, 0.035)$, which is $(-0.64, 0.03, 0.59)$ SD at $n = 4000$ |
| K | P with $A_2$ three-level (multinomial logistic), reference level 0 | 1, 2 | two level blocks, from the law module |
| S | linear-probability conditionals for $L_2, L_3, Y$, chosen so every blip is exactly linear in its features; no censoring (SNM refuses censoring) | 1, 2, 3 | the SNM coefficients. The design test asserts that changing $w$ moves no coefficient beyond 1e-12 |
| V | the survival version of P: $Y_s$ is absorbing after $C_s$. The fit reports the risk at node 3 only (`horizons=[3]`); the law module keeps horizons 2 and 3 for PR 3's tests | 1, 2 | from the law module |
| R, Rq, Ec, El3 | specified in `tests/discrete_law_blip.py` (PR 3). R has a repeated outcome whose features read $Y_1$. Rq is R with censoring at node 1. Ec is El with a competing cause. El3 is El declared at node 3, with $A_3$ reaching $Y_3$, with and without events at node 2 | 1-3 | from the law module |
| N | $W_1 \sim U(-1, 1)$ and $W_2 \sim$ Bernoulli(0.5), $K = 2$, with the conditionals below; informative censoring at node 1, so stage B runs at node 2 with learned regressions | 1, 2 | Gauss-Legendre over $W_1$: $\beta_1 = (0.0976, 0.1678)$, $\beta_2 = (0.1283, -0.0188, 0.0459)$; 200 and 400 points agree to 7e-16 |

Law N's conditionals (all logistic):

- $A_1$: $-0.3 + 0.6W_2 + 0.5W_1$.
- $C_1$: $2 - 1.5W_2 + 1.5A_1 - W_1^2$, which retains about 81%.
- $L_2$: $-0.2 + 0.5W_2 + 0.7A_1 + 0.4W_1$.
- $A_2$: $-0.4 + 0.8L_2 + 0.5A_1 - 0.3W_2 + 0.5\sin(\pi W_1) + 0.6W_1^2$.
- $C_2$: $2.2 - 0.6L_2 - 0.4A_2 + 0.3W_1$. This is censoring at the last node, which moves no truth.
- $Y$: $-0.6 + 0.5W_2 + 0.4W_1^2 + A_1(0.4 + 0.8W_2) + A_2(0.5 - 0.6L_2 + 0.9L_2A_1 + 0.8W_2 + \sin(\pi W_1))$.

The features are $(1, W_2)$ at node 1 and $(1, L_2, A_1)$ at node 2, with weight $w = 1 + 0.5W_2$. The node-2 blip reads $\sin(\pi W_1)$, which no feature holds. The stage-B target therefore reads it too, and the best quadratic misses it by 39% of its variance (`design_numbers.sine_miss`).

### 5.3 Cells, controls and the failures they target

**Common settings.** Every gated cell has $n = 4000$, except V-cf at $n = 16{,}000$ (below). All cells use ten folds except the learned cells, which use five.

**Seed streams.** A cell is a *scene*: one sample stream of one law at one size, with the fits it runs on each draw. Each scene draws `stream_seed(STUDY, f"{stage}_sample", scene, r)` and folds on `stream_seed(STUDY, f"{stage}_fit", scene, r)`. The stage is `property` for the declared run, `pilot` or `extpilot` for the pilots, `vdiag` for a size diagnostic and `smoke` for the timing smoke, so no two stages share a draw. A paired scene reads its source's stream on purpose. SNM-S reads S-cf's draws, and SNM-P0's paired fit reads SNM-P0's. Each is a key of its own, so a failed `StructuralNestedMean` fit costs no gated row. The primary draws on `replicate_seed(STUDY, "p_crossfit", r)` under the record's publication seed. The ladder record has seeds of its own.

**Exact-model-class learners.** Unpenalized saturated logistic GLMs separate at $n = 4000$ in rare regimen-follower cells of a fold, on every finite law. So:

- The outcome and stage-B regressions use `CellMeans`, the weighted mean in each cell of the design. This is the saturated NPMLE. A cell of one label gives 0 or 1, which the targeting's shrink takes, and a cell a fold never saw predicts the overall mean.
- The treatment and censoring mechanisms use main-terms `GLM()` (binomial, or multinomial on K). This is the exact model class of every mechanism of P, Q, K, S, V and P0.
- S-cf uses the same learners. A binary outcome refuses an identity-link GLM, and a saturated fit contains the linear-probability regressions.
- `StructuralNestedMean` takes `CellMeans` for its outcome and regression nuisances, and the main-terms GLM for treatment.
- `CellMeans` is study code in `tests/studies/blip_projection.py`, not a library learner.

**The learned cells.** N-sl and the ladder fit the study Super Learner with five outer folds; Eric chose this on 2026-11-30. Its members are:

- For $\bar Q$ and the mechanisms: a main-terms logistic `GLM`; a degree-2 logistic `GLM` on the design with the square of every continuous column appended (`SquaresOfContinuous`, since `GLM(interactions=2)` forms products of distinct columns only, and law N carries $W_1^2$); and an early-stopped CatBoost.
- For stage B (`pseudo_learner`, which also fits stage A's sequential regressions): the main-terms and degree-2 linear regressions, a cubic spline (`SplineTransformer`, knots $(-1, -0.5, 0, 0.5, 1)$, then `LinearRegression`), and the same booster as a regressor.
- The booster is depth 3 with at most 300 trees at learning rate 0.08. It stops after 30 rounds without gain on a weighted 20% held-out split (stratified for a classifier), keeps its best iteration, and runs on one thread.
- CatBoost comes from the `study` extra (`catboost>=1.2`). No method imports it. The extra stays out of `dev`, because catboost caps numpy and pandas below their next major versions and would hold back the `latest` CI jobs. It takes the `torch` route of `docs/development/contributing.md`: a `study` marker, `CLEVERLY_REQUIRE_STUDY=1`, and a `study-tests` CI job that installs it. A study runner installs it with `uv sync --extra dev --extra study`, and the study's drivers refuse to start without it.

The default library was priced at about 1,070 s a fit at $n = 4000$ (section 5.6), so the learned cell takes this library. It is the adaptive arm of an estimator study: it shows the estimator in the rate regime of section 2.6 and certifies no learner. N-sl is the adaptive arm of both G66.end_of_study and G66.pre_node_censoring. It runs stage A at node 1 with no pre-node stage, and stage B at node 2. G66.survival makes no adaptive claim.

**What N-sl records.** Every N-sl and ladder row records its fit's nuisance RMSEs against law N's exact conditionals, each named by the node whose fit holds it (`NUISANCE_COLUMNS`):

- node 1's fit: $g_1$, $g_2$ on the retained rows, the node-1 retention, and the time-2 outcome regression of node 1's regimens (which hold $A_2 = 0$) on the rows following them;
- node 2's fit, on its sub-panel: its own $g_2$, and its outcome regression at $A_2 = 1$ (the arm that carries $\sin(\pi W_1)$) and at $A_2 = 0$;
- stage B at node 2: the initial regression of the components of $F$, against the closed-form target $\sum_l P(L_2 = l \mid W, A_1) F(W, A_1, l)$ (`stage_b_target`). The $b$ part and the $M$ part are each pooled over their components. The $b$ part carries stage A's error in $F$ as well as the regression's.

The summary publishes each cell's means, so a red row reads against its own node's errors. The fitted nuisances are not saved, so these columns are fixed before the cloud pilot. A design test fits cheap law-N fits with one nuisance swapped for an intercept-only fit, and shows that each column moves with its own nuisance only.

**The restored bound is a design check, not a claim.** It is rev 6.1's product-remainder bound, recomputed from committed 5-fold timing fits (`tests/studies/blip_projection_pilot/learned-bound.json`). By Cauchy-Schwarz,

$B_k = 2\lVert e_k^\top M_t^{-1}\rVert\sqrt{p_t}\max w\,E_t/(\min g_1\pi g_2 \cdot \overline{SE}_k)$,

with $E_1 = \lVert\hat Q_1 - Q_1\rVert(\lVert\hat g_1 - g_1\rVert + \lVert\hat g_2 - g_2\rVert + \lVert\hat\pi - \pi\rVert)$ from node 1's fit, and $E_2 = \lVert\hat Q_2 - Q_2\rVert\,\lVert\hat g_2 - g_2\rVert + \lVert\hat R_b - R_b\rVert\,\lVert\hat\pi - \pi\rVert$ from node 2's fit and its stage B.

At the measured errors and the law's positivity floor of 0.020, $B_k$ is 43-47 SD at node 1 and 70-77 SD at node 2. The errors are: node 1's $g_1$ 0.015, $g_2$ 0.031, retention 0.022 and outcome 0.050; node 2's $g_2$ 0.031 and outcome 0.049 ($A_2 = 1$) and 0.055 ($A_2 = 0$); stage B's $b$ part 0.063. **The bound does not hold**: it divides by the worst-case positivity product, so its size is a property of the Cauchy-Schwarz form and says nothing about N-sl. N-sl's reading therefore rests on its pilot's measured bias, the nuisance columns, and the paired oracle diagnostic of section 5.5.

| cell | law, learners | rows | reading |
| --- | --- | --- | --- |
| P-cf | P; exact-model-class learners | 5 coefficients + 1 joint Wald | calibration. Also the primary's configuration |
| P-is | P; same, `n_folds=1` | 5 + 1 | **reported, no verdict**. The in-sample SE is confirmed 3.0-3.5% low (see below) |
| Q-cf | Q at $n = 16{,}000$; exact-model-class learners | 7 + 1 | calibration (pre-node censoring) |
| K-cf | K; the same, multinomial at node 2 | 8 + 1 (node 1: 2; node 2: 2 levels × 3) | calibration (categorical) |
| S-cf | S; the same | 7 + 1 | calibration |
| V-cf | V at $n = 16{,}000$; the same | 5 + 1 | calibration (survival) |
| N-sl | N; the study Super Learner, five folds | 5 + 1 | calibration with learned nuisances, pre-node stage included |
| D-Q | P; intercept-only $\bar Q$ and sequential regressions, right mechanisms | 1 robustness (node-2 intercept) + 4 bias | bias within $\pm 0.10$ SD (99% interval) |
| D-g | P; right $\bar Q$, intercept-only treatment at every node | 1 + 4 | bias within $\pm 0.10$ SD |
| D-$\pi$ | Q; intercept-only node-1 retention, the rest right | 2 (node-2 intercept, $A_1$) + 3 (nodes 2, 3) | bias within $\pm 0.10$ SD: pre-node double robustness |
| D-R | Q; intercept-only stage-B regressions (stage B alone, through a subclass hook), the rest right | 2 + 3 (nodes 2, 3) | bias within $\pm 0.10$ SD: pre-node double robustness |
| C-later | P; P-cf's learners; the curve with later-node terms dropped (M4, a study-only variant) | 3 (node 2) | must fail as a `term_dropped_control`: SE ratio 0.10-0.11 (exact law: 0.105, 0.100, 0.100) |
| C-pre | Q; complete-case stage B (M9) | 2 (node-2 intercept, $A_1$) | must fail: bias $-0.64$ and $+0.59$ SD |
| C-V | P; stage-A regressions on $\varphi_t$ only (M3) | 1 (node-2 intercept) | must fail: the declared fit's exact limit is $(-0.45, +0.06, -0.04)$ SD, so only the intercept is declared |
| C-untargeted | P; D-Q's learners; every node's initial regression carried forward with no fluctuation (a variant of `msm.fit_regimens_msm`) | 3 (node 2) | must fail: the exact limit is $(-0.79, +0.71, +1.04)$ SD |
| SNM-S | S-cf's draws: `StructuralNestedMean` and S-cf's fit | 7 + 7 | reported: SNM's calibration on its own model, and the paired difference to `BlipProjection` |
| SNM-P0 | P0: `StructuralNestedMean` | 3 (node 2) | reported against the law module's SNM limit |
| SNM-P0 paired | SNM-P0's draws: `BlipProjection` with P-cf's learners | 3 (node 2) | bias within $\pm 0.10$ SD of the projection truth |
| L-1000, L-2000 | N at $n = 1000$ and $2000$, N-sl's fit | 5 each | the separate `reporting` record `blip-projection-ladder` |

The ladder is two-dimensional. One axis is the nuisances: exact model class (P, Q, K, S, V); misspecified (D-Q, D-g, D-$\pi$, D-R); and learned (N). The other is $n$ for the learned law: 1,000, 2,000 and 4,000.

**Which D-\* rows are robustness evidence.** Exact-law consistency is blind to a nuisance that does not enter a row: the row reaches its truth whichever nuisance is wrong. So a D-\* row is a robustness row only where the limit with *both* nuisances wrong misses the truth by at least 0.3 SD at $n = 4000$.

- With Q and g both wrong, node 2's intercept moves by $-0.67$ SD. Its L2 and $A_1$ rows move by 0.27 and 0.18 SD, and node 1's by 0.11 and 0.01 SD.
- With $\pi$ and R both wrong, node 2's intercept and $A_1$ rows move by $-0.64$ and $+0.59$ SD. Its L2 row moves by 0.03 SD, and node 3's by 0.05 and 0.00 SD.

Six rows are therefore in `double_robustness`. The other 14 are positive rows of `bias`, the same equivalence without the union band. Every single-wrong limit reaches the truth to 2e-12 or better. The design test computes each gap and asserts that the set of robustness rows is exactly the witnessed set.

**C-untargeted against D-Q.** C-untargeted pairs with D-Q: the same intercept-only outcome, untargeted against targeted. That pairing is the witness of the targeting step. With an intercept-only outcome the untargeted node-2 blip is constant, so the L2 and $A_1$ rows read 0 with no spread and fail trivially. The intercept row reads $-1.27$ SD in the pilot.

**P-is, decided 2026-11-30 on the extended pilot.** On the same 2,000 draws, P-is's reported SE is 0.965-0.970 of the cross-fitted fit's on every row. It is below 1 on every draw: the 5th to 95th percentiles are 0.951-0.977. Yet the two estimates have the same SD (ratio 0.993-0.998, correlation 0.997). The cross-fitted SE on P-is's draws reads 0.982-0.995 of P-is's own SD.

The cause is that the in-sample curve's residuals are shrunk by each observation's own weight in its `CellMeans` cell. It is not a finite-sample term of the estimator, which both curves share, and not a defect.

- P-is's rows publish their intervals with no verdict (`REPORTING_CALIBRATION`).
- G66.end_of_study's in-sample configuration ships `experimental` with this reason.
- The library's in-sample curve is unchanged. A degrees-of-freedom-corrected curve would need its own theory, tests and fresh pilot streams.

**V-cf at n = 16,000, decided 2026-11-30 on the extended pilot.** At $n = 4000$ V-cf's joint row covered 0.927 on 2,000 draws, which is a confirmed step-3 leg.

- **No defect.** Against law V's exact efficient influence curve, the mean reported SE is 1.031-1.044 of the efficient SD, never below it. The empirical SD is 1.032-1.078 of it. The exact, empirical and reported correlations agree to 0.03.
- **Cause.** The shortfall is a finite-sample variance term of the saturated fits in small cells under large inverse weights, which the first-order variance does not carry. About 8 of the 64 node-3 history cells hold fewer than 10 followers at $n = 4000$ (about 1,700 units at risk at node 3). The `CellMeans` fallback, a cell a fold never saw, is at most a contributor: re-review 2 counted about 20 fallback predictions per V-cf fit at $n = 4000$, of about 370,000, and none at 16,000. Q-cf shows the same SD excess with no fallback at all.
- **At n = 16,000** (2,000 draws on the `vdiag` stream), the SE is 1.007-1.010 of the efficient SD, the SE ratio 0.980-1.031, and the joint coverage 0.946.

So V-cf is declared at $n = 16{,}000$. This is a design change, which step 5 of section 5.4 allows; raising R is not.

**One size rule for every calibration cell** (re-review 2 major 2; fixed 2026-11-30, before the declaration). V-cf's diagnosis is written once and applied to every finite-law calibration cell (`size_rule`, `N_LARGE`, `LARGE_SCENES`).

- **The signature.** Each row of a cell's 2,000-draw extended pilot is read against the law's exact efficient influence curve. A row is flagged when its empirical SD exceeds the exact efficient SD by more than three Monte Carlo SEs, $(s/\sigma_n - 1)\sqrt{2(R-1)}\,\sigma_n/s > 3$ (about 4.8% at 2,000 draws), while its SE ratio is below 0.98. That is an excess the reported SE does not carry.
- **The rule.** A cell with a flagged row is declared at the smallest size at which a 2,000-draw size diagnostic on the `vdiag` stream flags none. Its pilot and extended pilot are rerun at that size. The candidate sizes are 8,000 and 16,000; 16,000 was the first diagnosed and closed both cells.
- **Applied:**

  | cell | largest SD excess at $n = 4000$ (MC SEs), its row's SE ratio | flagged | declared $n$ |
  | --- | --- | --- | --- |
  | P-cf | 2.46 (node-1 intercept), 0.985 | no | 4,000 |
  | K-cf | 1.87, 0.996 | no | 4,000 |
  | S-cf | 1.70, 0.992 | no | 4,000 |
  | Q-cf | 4.18 (node-2 intercept, SD 7.1% above), 0.964 | yes | 16,000 |
  | V-cf | 4.59 and 3.89 (node-2 intercept, node-1 $W$), 0.969 and 0.968 | yes | 16,000 |

  P-is is a reporting cell and N-sl's law has no finite exact curve, so neither is read by the rule. N-sl's size question is carried by its own step-3 reading.
- **Q-cf at 16,000** (2,000 draws on `vdiag`): the SE is 1.006-1.009 of the efficient SD and the SD 0.992-1.022, so no row is flagged (largest excess 1.35 MC SE). The SE ratios are 0.987-1.015 and the joint coverage 0.9385, with no leg confirmed; the plug-in with the joint row is 0.941, against 0.343 at 4,000. Its plain pilot at 16,000 reads SE ratios 0.947-1.035 and joint coverage 0.945. Its extended pilot reads SE ratios 0.992-1.031 and joint coverage 0.9505, with no leg confirmed, and step 4 over its rows does not stop ($\hat c$ 0.510). Q-cf's version of the signature comes from about 80% node-1 retention and stage B: the same small-cell variance under large inverse weights, with no `CellMeans` fallback at all.
- **Price.** Q-cf costs 6.7 CPU-s a fit at 16,000, against 1.96 at 4,000: 8.2 CPU-h at R = 4,400 (+5.8). Its pilots at 16,000 ran locally (4.5 CPU-h).

The rule's design test recomputes the flags from the committed extended pilot and from each moved cell's 16,000 diagnostic, and asserts that the moved set is exactly `LARGE_SCENES`. A cell's record n stays the primary's (section 5.4).

**Learned-law size.** N-sl stays at $n = 4000$ and the ladder at 1,000 and 2,000.

### 5.4 Replications and pass probabilities

**The families.** All of them are the shipped rules, so no study-specific verdict code exists.

- `interval_calibration`: the gated coefficient rows of P-cf, Q-cf, K-cf, S-cf, V-cf and N-sl (37), read by `calibration_verdicts`. The same family carries C-later's three `term_dropped_control` rows, P-is's five rows and SNM-S's seven, the last two `diagnostic`.
- `simultaneous_coverage`: one joint Wald row per calibration cell, P-is's `diagnostic`.
- `double_robustness`: the 6 witnessed rows, under the shared union rule. The bias is equivalent within 0.10 SD, and the SE ratio lies in (0.1, 10).
- `bias`, read by `bias_role_verdicts`: the 14 unwitnessed D-\* rows and the 3 SNM-P0 paired rows as positives, and C-pre (2), C-V (1) and C-untargeted (3) as controls.
- `structural_comparison`: SNM-S's paired differences and the SNM-P0 structural rows, reported.

`Margins(standardized_bias=0.10)` carries the $\pm 0.10$ SD band for every bias reading.

- **Calibration cells: R = 4,400, fixed.** Sizing follows `guide/studies.md` "Sizing" at SE ratio $r = 1$ and nominal coverage for every row, with $r$ the mean reported SE over the empirical SD (`tests/studies/evidence/performance.py:157`).

  The sizing was made for 49 rows: 42 coefficient rows and 7 joint Wald rows. P-is's six are now reported, so 43 rows are gated, and the 49-row sizing is conservative for them.

  - Each coefficient row is read by the SE-ratio rule (the 99% interval of the ratio inside [0.93, 1.07]) and by the coverage band.
  - Each joint row covers all its cell's coefficients ($df = 5, 7, 8, 7, 5, 5$ gated) and is read by the shipped joint rule (below).
  - The SD of the SE-ratio estimate is modelled as $\sqrt{c/R}$ with $c = 0.572$. That value reproduces the guide's R = 2,400 point and is the most conservative of its three, as `rows/X5/plan.md` 5.1 does.
  - The coverage half and the joint rows are the shipped `calibration_pass` and `joint_band_pass_probability` (`tests/studies/repeated_sizing.py:302`, `:411`).

  Pass probabilities at $r = 1$ (`design_numbers.pass_probabilities`; the design test recomputes both):

  | rows | R = 3,600 | R = 4,000 | R = 4,400 |
  | --- | --- | --- | --- |
  | all 49 | 0.885 | 0.957 | 0.985 |
  | 43 gated | | 0.962 | 0.987 |

  With the shipped normal spread $c = R/(2(R-1))$, the 49 pass with 0.997 at R = 4,400.

  The pilots cannot apply the arm-pooled predictive rule (next bullet). The guide's fallback therefore sizes each cell at target with a family product of at least 0.95, and names no smallest R. Every calibration cell runs at R = 4,400. The extra 400 keeps the product at or above 0.95 with the rest of the rows at $c = 0.572$ and up to:

  - five rows at $c \le 0.783$;
  - three rows at $c \le 0.835$;
  - one row at $c \le 0.986$.

  These limits come from `design_numbers.tolerance_limits`. Beyond them the family falls below 0.95 (three rows at 0.90 give 0.927), and step 4's per-row guard reads that case.
- **The whole study.** The design test multiplies the designed pass probability of every gated reading at its declared R:
  - calibration and joint rows at $r = 1$;
  - robustness rows, positive bias rows and the primary's five estimands at zero bias (each limit is the truth);
  - every bias control at its exact gap;
  - C-later's three rows at their exact SE ratios.

  The product is 0.985, and the test asserts at least 0.95. An unbiased row at R = 1,000 would pass a 99% interval inside 0.10 SD with only 0.442, so no gated bias reading runs below R = 4,400.
- **The pilot path, fixed now.** The pilots (R_p = 400 per cell) leave the SD of $\hat r$ at 0.038, more than half the band's half-width. The arm-pooled predictive rule cannot size the family, so the guide's fallback applies: size at target (above), extend the pilot of a cell whose plug-in pass probability is below 0.90, and diagnose a confirmed departure before the declaration. The steps:
  1. *Plug-in.* Each calibration cell's plug-in pass probability at R = 4,400 is the product over its rows of `design_numbers.se_row_pass` at the row's pilot $\hat r$ (SE/SD) and $c = 0.572$, times the shipped coverage half of `calibration_pass`. It is reported with and without the joint row's half at the pilot's joint coverage (`plug_in_with_joint`), and the joint form is the one quoted. At $r = 1$ the plug-in falls below 0.90 with probability 0.989 to 0.999 per cell (`design_numbers.pilot_path`, seed 99). The extension is therefore unconditional: every calibration cell gets it, which also gives every row a 2,000-draw estimate for step 4.

     The plain pilot also reads every row of every other gated scene: D-Q, D-g, D-$\pi$, D-R, the four controls, SNM-S, SNM-P0 and its paired fit. For each it gives the standardized bias, the own-SD gap of a control, and the designed pass probability at the declared R at the pilot's reading, with each family's product. Those plug-ins are reported, as the calibration plug-in is: a 400-draw bias has an SE of 0.05 SD, half the margin. A positive row's bias is read as departed only when its interval at the step-3 level excludes zero. The primary is P-cf's configuration, so P-cf's pilots are its pilots.
  2. *Extended pilot.* Every calibration cell is piloted once more at R_x = 2,000 on the `extpilot` stream, which gives an SD of $\hat r$ of 0.017. There is no second extension. The plug-in on the extended pilot is reported, not read: at $r = 1$ it is still below 0.90 with probability 0.56 to 0.82, because 2,000 draws cannot resolve it. The paired diagnostic of P-is ran beside it: P-cf's fit on P-is's draws, with P-is's folds seed.

     The robustness cells D-Q, D-g, D-$\pi$ and D-R were also piloted at 2,000 draws on `extpilot`, reported only (re-review 2 minor 4). With intercept-only wrong nuisances a finite-sample remainder is more plausible than under main terms, and the plain pilot's 0.05 SD bias SE could not resolve one. No positive or robustness row's bias is confirmed (SE 0.022 SD). The largest are D-$\pi$'s node-2 intercept at $-0.050$ SD and D-R's at $+0.043$ SD. The plain pilot's two largest, D-$\pi$'s node-3 intercept (+0.098) and D-Q's node-2 $L_2$ (+0.073), read +0.033 and $-0.017$. At those point readings the 14 positive rows pass together with 0.877 and the 6 robustness rows with 0.646, almost all of the loss being D-$\pi$'s node-2 intercept, which is not confirmed. R is not sized from these readings, and the declaration states them.
  3. *Confirmation, per row.* As `rows/X5/plan.md` 5.1 does, each row is read alone, never pooled, with a Bonferroni bound over every leg. There are 91 legs: each of the 42 SE-ratio rows has an SE-ratio leg and a coverage leg, and each of the 7 joint rows has a coverage leg. Each leg is at level $1 - 0.01/91$.

     An SE-ratio row is confirmed departed in either of two cases:
     - its normal interval $\hat r \pm 3.868\,\mathrm{SE}$ excludes 1. The SE is the delta-method SE of step 4, $\mathrm{sd}(\psi)/\sqrt{R_x}$ for the row. A percentile bootstrap cannot reach a two-sided tail of $5.5 \times 10^{-5}$ without about 182,000 resamples, and X5 5.1 reads its leg in bootstrap SDs the same way;
     - its exact coverage interval excludes 0.95.

     A joint row is confirmed departed when its exact coverage interval, of $1\{T \le \chi^2_{df,0.95}\}$ on the extended draws, excludes 0.95.

     At $r = 1$ the family confirms falsely with probability at most 0.01. At a uniform true $r$ (`design_numbers.confirmation_rates`):

     | true $r$ | SE-ratio row confirmed | joint row confirmed ($df = 5$ to 8) |
     | --- | --- | --- |
     | 0.97 | 0.026 | 0.14-0.32 |
     | 0.96 | 0.092 | 0.46-0.76 |
     | 0.95 | 0.247 | 0.81-0.97 |
  4. *Dispersion stops.* R does not move. The gated rows come from the calibration cells, each on its own seed stream, and are paired by replicate index $i = 1, \dots, R_x$. The cells are independent, so the paired $q_i$ below are iid. For each row and replicate $i$ the study computes the delta-method influence of $\hat r = \overline{SE}/s$,

     $\psi_i = (SE_i - \overline{SE})/s - \hat r\,((\theta_i - \bar\theta)^2 - s^2)/(2s^2)$,

     with $s$ the row's empirical SD at ddof 1. Two stops read it:
     - *Pooled.* $q_i$ is the mean of $\psi_i^2$ over the rows, $\hat c = \bar q$, and $\mathrm{SE}(\hat c) = \mathrm{sd}(q)/\sqrt{R_x}$ with $\mathrm{sd}$ at ddof 1. Averaging over rows within a replicate carries their correlation, so none is assumed. It stops when $\hat c - 2.326\,\mathrm{SE}(\hat c) > 0.6387$; the root of a family pass of 0.95 at R = 4,400 with 42 rows is 0.63873.
     - *Per row.* Each row's $\hat c_j$ is the mean of its $\psi_i^2$ over replicates. The study forms the plug-in family $\prod_j$ `se_row_pass`$(4400, \max(0.572, \hat c_j))$ times the shipped coverage and joint halves, which is X5 5.1's per-row reading. It stops when that plug-in is below 0.92. The threshold sits below 0.95 to absorb the pilot noise of $\hat c_j$: at 0.95 a correlated null stops 0.025 of the time, at 0.92 0.004.

     Both thresholds were fixed for 42 rows and are kept at 37 gated rows, where they are conservative. When cells are piloted in parts, the stops read the rows present and are flagged `partial`.

     Step 3 does not guard dispersion. It reads each row's SE ratio and coverage, and a row with high $c$ and $r = 1$ passes it. `design_numbers.dispersion_step` runs both stops end to end on simulated extended pilots with log-normal reported SEs. The rows are either perfectly correlated, the worst case for a pooled mean, or independent. Each rate is given with its Clopper-Pearson 99% upper bound:

     | case | family at 4,400 | pooled stop | per-row stop | either |
     | --- | --- | --- | --- | --- |
     | $c = 0.572$, correlated (4,000 pilots) | 0.985 | 0 (< 0.0012) | 0.0037 (< 0.0067) | 0.0037 (< 0.0067) |
     | $c = 0.572$, independent | 0.985 | 0 (< 0.0046) | 0 (< 0.0046) | 0 (< 0.0046) |
     | $c = 0.50$, correlated | 0.997 | 0 (< 0.0046) | 0 (< 0.0046) | 0 (< 0.0046) |
     | $c = 0.6387$, correlated (2,000 pilots) | 0.950 | 0 (< 0.0023) | 0.22 | 0.22 |
     | $c = 0.70$, correlated | 0.884 | 0.08 | 0.76 | 0.76 |
     | $c = 0.75$, correlated | 0.799 | 0.52 | 0.97 | 0.97 |
     | five rows at 0.75, 37 at 0.572 | 0.960 | 0 | 0 | 0 |
     | three rows at 0.90, 39 at 0.572 | 0.927 | 0 | 0.52 | 0.52 |
     | one row at 1.20, 41 at 0.572 | 0.890 | 0 | 0.88 | 0.88 |

     The pooled stop alone is conservative: at the boundary it stops less than 0.0023 of the time, and it misses concentrated dispersion entirely. The per-row stop catches most of that, catching three rows at 0.90 about half the time. Neither is a guarantee of the 0.95 product: a missed case raises the gated run's false-fail chance and cannot make a gate pass wrongly. The per-row $\hat c_j$ are reported beside the pooled value.

     The design test reruns the simulation. For the combined rule it requires a Clopper-Pearson 99% upper bound of at most 0.01 at $c = 0.572$ with rows perfectly correlated (4,000 pilots). For the pooled stop alone it requires at most 0.01 at the boundary $c = 0.6387$ (2,000 pilots). It prints the rates at 0.70 and 0.75.
  5. *Exits.* A stop at step 3 or step 4 has two exits. One is a code fix, after which the pilots and the extended pilots are rerun on fresh seed streams. The other is a design change (a learner, a law, a size or a cell), under a fresh declaration that states it. A stop is never answered by raising R, and never routed to an owner row. Both decisions of section 5.3, P-is reported and the size rule, are design changes of this kind.

     "A size" joined this list on 2026-11-30, when V-cf's joint stop was diagnosed: it was added after that pilot was seen. Every size change is made before the declaration, by the one written rule of section 5.3, and is read on the `property` stream, which no pilot has drawn. A moved cell's pilots are rerun at its new size. Those reruns use the cell's `pilot` and `extpilot` labels, so each larger draw begins with the rows of the same label's earlier draw at $n = 4000$; the `vdiag` size diagnostic is the independent check.

  The rule, the threshold 0.90, R_x, the confirmation level, the two stop thresholds and R are fixed now and do not change after a pilot is seen.
- **Joint Wald rows.** Each replicate's statistic is $T = (\hat\beta - \beta)^\top \hat V^{-1}(\hat\beta - \beta)$ over the cell's coefficients, with $\hat V$ the reported `covariance()`.
  - **How a row is written.** The study writes each row through the shipped `_judged_row` (`tests/studies/evidence/simultaneous.py:257-279`), with `statistic` $= T$, `critical` $= \chi^2_{df, 0.95}$ and `covered` $= 1\{T \le$ `critical`$\}$, which it asserts. The row has property `simultaneous_coverage` (`simultaneous.FAMILY`, `simultaneous.py:60`), role `positive` and truth 0.
  - **Truth binding.** Each Wald cell declares a law `WaldLaw(label)` in `tests/studies/blip_projection.py`, the analogue of the shipped `JointLaw` (`simultaneous.py:88-111`). Its name is `{label}__joint_wald`, unique per cell, and `truth()` returns `{"wald": 0.0}` under the declared estimand `wald`. The truth-binding gate (`tests/unit/test_method_evidence.py:2975-3010`) therefore recomputes every Wald row's truth from its law, and no `TRUTH_BOUND_ELSEWHERE` entry is needed.
  - **Verdict.** The performance summary gives the exact 99% coverage interval (`coverage_ci_lower`, `coverage_ci_upper`; `clopper_pearson`, `tests/studies/evidence/inference.py:67-80`). `simultaneous_coverage_verdicts` (`property_verdicts.py:872-935`) reads it against `Margins.calibration_coverage = (0.92, 0.98)`.
- **Controls.** Each control row is read alone, so a bias control declares only the rows whose exact limit clears the margin with power at least 0.99 at its R.
  - **C-later** (R = 1,000): at SE ratio 0.10, the ratio interval's upper end is below 0.93 with probability $> 1 - 10^{-12}$.
  - **C-pre** (R = 1,000): bias $-0.64$ and $+0.59$ SD.
  - **C-V** (R = 1,000): the intercept at $-0.45$ SD.
  - **C-untargeted** (R = 2,000): all three rows. The design test asserts power at least 0.99 at the efficient SD, and also at an own SD 10% above it.
- **Robustness and positive bias rows: R = 4,400**, fixed and not sized from the pilots. This covers the 6 robustness rows, the 14 unwitnessed D-\* rows and SNM-P0's 3 paired rows. R = 4,400 reads a bias to $\pm 0.04$ SD (99%), so a consistent row passes with probability above 0.9999.
- **SNM-S** runs at R as S-cf (4,400) on its draws. **SNM-P0** and its paired fit also run at R = 4,400.
- **Primary.** `p_crossfit` is P-cf's fit on law P at $n = 4000$ with R = 4,400. Its five estimands are each gated on bias equivalence inside 0.10 SD.
- **One n per record.** The record's n is its primary's, 4,000. A property cell declares its own n, as V-cf and Q-cf do at 16,000; `canonical_adaptive_iptw.py`'s `N_VL` is the precedent. `guide/studies.md` "Sizing" ("A study record holds one n for all rows") is read as the primary's n; a `guide/decisions.md` line saying so is proposed to the coordinator.
- **The ladder** is its own `reporting` record, `blip-projection-ladder`, with seed 20269902:
  - L-1000 is its primary, 1,000 replicates at $n = 1000$, declared in `reported_scenarios` because a 0.10 SD verdict at R = 1,000 means nothing;
  - L-2000 is its property cell: five diagnostic `interval_calibration` rows at R = 1,000.
- **Pilots**: R = 400 per scene and 2,000 per calibration cell, as above.
- **Pilot outputs.** The driver is `python -m tests.studies.blip_projection_properties --pilot pilot|extpilot --scenes ... --output DIR`, plus `--paired-is` and `--size-diagnostic SCENE N DRAWS`. It checkpoints every key under `DIR/checkpoints` and resumes.

  It writes:
  - `<stage>-rows.csv.gz`, with a `stage` column;
  - `<stage>-failures.csv`;
  - `<stage>-rows-read.csv`, which holds per-row $\hat r$, bias, coverage, $\hat c_j$, the step-3 legs and the designed pass;
  - `<stage>-cells.csv`, with the step-1 plug-ins;
  - `<stage>-run.json`, with the head, the seconds and the step-4 stops.

  `--read` recomputes the readings from written rows and refuses a `(cell, replicate)` read twice. The local pilots are committed in `tests/studies/blip_projection_pilot/`.

### 5.5 Red-cell reading (declared before the run)

**Calibration rows** follow the finite-sample reading of `guide/studies.md` "Red cells". No conservative reading is declared unless the pilots place a departure on the conservative side with no defect found. In that case it is declared for every calibration cell of the arm alike, with the designed chances the guide requires.

**Joint Wald rows.** A red joint Wald row stays red and gating, whatever the cell's SE-ratio rows read. It is the study's only test of the off-diagonal covariance, both across nodes (the stack of section 2.3) and between a node's own coefficients. A wrong correlation with right diagonals gives exactly green SE-ratio rows and a red Wald row.

- **Diagnosis.** The row is routed to diagnosis with the cell's empirical and mean reported correlation matrices of the coefficients, and with the Wald size recomputed from the empirical SDs on the diagonal of $\hat V$ and the reported correlations.
- **Uniform-scale reading.** It is allowed only when the two correlation matrices agree within Monte Carlo error and the recomputed size is nominal.

**Robustness and positive bias rows.** A red robustness row, or a red positive bias row, is a defect suspect.

**Controls.** A must-fail control that passes is a design defect: the study does not register until it is diagnosed.

**Learned rows.** A red N-sl row is read as every calibration row is. Its node's nuisance columns are read beside it, so a learner miss can be told apart from an estimator defect. While a miss is unresolved, the adaptive claim reads `experimental`.

**The paired oracle diagnostic of N-sl** is a local step after N-sl's extended pilot. It refits N-sl's 2,000 extended-pilot draws, reproduced from their seeds, on the same folds seed, with law N's exact $g$, $\pi$ and $Q$ and the closed-form stage-B target as fixed learners. It reports the paired SE ratio, SD ratio and bias against N-sl's own fits. A red learned row beside a green oracle row reads as a learner miss, and a red oracle row as an estimator question. The oracle is a diagnostic, not a gated cell, so the guide's rule against substituting an oracle does not apply. It runs at about GLM cost, about 1 CPU-h.

**Reported cells.** P-is's rows publish with no verdict and carry the reason of section 5.3. The in-sample variance correction that would give the configuration an exit is recorded as a roadmap follow-up candidate (`progress.md`, 2026-11-30); G66.end_of_study's limits name it. A red SNM-S row is a finding about `StructuralNestedMean`, routed to its owner and not a gate of this row. The SNM-P0 structural rows are descriptive.

### 5.6 Budget and where it runs

**Measured rates.** Rates are CPU-seconds per fit, measured locally on 4 vCPU with every thread variable at 1 (2026-11-30):

| cells | rate (CPU-s per fit) |
| --- | --- |
| P-cf, P-is, K-cf, S-cf | 0.81, 0.13, 0.86, 0.86 |
| Q-cf at $n = 16{,}000$ | 6.7 |
| V-cf at $n = 16{,}000$ | 1.9-2.0 |
| SNM-S key (SNM plus S-cf's refit) | 1.17 |
| D-Q, D-g, D-$\pi$, D-R | 0.48, 0.74, 1.62, 0.79 |
| C-later, C-pre, C-V, C-untargeted | 0.72, 0.34, 0.33, 0.27 |
| SNM-P0, its paired fit | 0.26, 0.31 |

The fixed-cell pilots confirm these rates: the six-cell extended pilot averaged 0.85 CPU-s a fit.

**The learned fit.** N-sl measured 60.6 s a fit at five folds with the CatBoost booster, while three other study workers shared the machine. HistGradientBoosting took 108.6 s. The ladder's fits are estimated at 46 s ($n = 1000$) and 51 s ($n = 2000$), scaled from the 10-fold smoke by the same ratio.

The cloud timing smoke of two replicates per cell, at five folds on the runner that will run the pilots, replaces every rate in the brief. A smoke rate above 1.25 times this table's sends the plan back for revision on cost before any run. Such a revision moves a shard count or the ladder's R, never a gated cell's R.

The default library was priced at about 1,070 s a fit (ladder 688 s and 800 s), which put the study at about 2,450 CPU-h. That is why the learned cells fit the study Super Learner.

| part | fits | CPU-h |
| --- | --- | --- |
| P-cf, P-is, K-cf, S-cf | 17,600 at 0.13-0.86 s | 3.2 |
| Q-cf ($n = 16{,}000$) | 4,400 × 6.7 s | 8.2 |
| V-cf ($n = 16{,}000$) | 4,400 × 2.0 s | 2.4 |
| SNM-S | 4,400 × 1.17 s | 1.4 |
| D-Q, D-g, D-$\pi$, D-R | 17,600 at 0.48-1.62 s | 4.4 |
| four controls | 3,000 + 2,000 | 0.5 |
| SNM-P0 and its paired fit | 8,800 at 0.26-0.31 s | 0.7 |
| primary (P-cf's configuration) | 4,400 × 0.81 s | 1.0 |
| N-sl | 4,400 × 61 s | 74.6 |
| ladder | 1,000 × 46 s + 1,000 × 51 s | 26.9 |
| N-sl pilot and extended pilot | 2,400 × 61 s | 40.7 |
| N-sl's paired oracle diagnostic (local) | 2,000 at about 2 s | 1.1 |
| total still to run | | 165 |
| **budget with 25% contingency** | | **206** |

The fixed cells' pilots have already run locally, about 15 CPU-h, and are not in the total. They comprise:

- the plain pilot (0.6 CPU-h) and the six-cell extended pilot (2.8);
- the P-is paired diagnostic (0.5);
- the non-calibration pilot (0.7);
- V-cf's size diagnostic (1.3) and its pilots at $n = 16{,}000$ (1.3);
- the D-\* extended pilot (1.6);
- Q-cf's size diagnostic (3.7) and its pilots at $n = 16{,}000$ (4.5).

**Placement** (`guide/studies.md`, "Where a study runs"): cloud. `rows/X99/runner-brief-nsl-pilot.md` is the brief. Each runner's two-fit timing smoke runs first. N-sl's pilot and extended pilot (41 CPU-h) follow on three 4-vCPU runners, split by replicate range (`--replicates`), about 3.4 h of fitting and 4.5 h wall each. The local slot is held until at least 2026-12-01 08:00Z. Step 3 and step 4 are then read over all 37 gated rows, the paired oracle diagnostic runs locally, and the study is declared.

**Sharding the gated run.** A shard holds the $i$-th contiguous replicate block of *every* scene, so each shard carries its share of N-sl's cost, and the primary sits in the last shard. The driver is `tests/canonical/sharded_run.py`, called through `tests/canonical/blip_projection/regenerate.py --shard i/k` and `--merge`. The ladder runs on its own record and runner (`tests/canonical/blip_projection_ladder/regenerate.py`). The main record's about 97 CPU-h go over three runners, about 8 h wall each, and the ladder's 27 CPU-h over a fourth, about 7 h. With setup this is about 14 h to a pushed result after the pilots.

## 6 Plots and assessment

**Result class, method, engine, family, estimand and key values added:** `BlipProjectionResult`;
assessment family `"blip"`, fitted method `"tmle"`. Support key, `kind="longitudinal"` as the LTMLE
key (`_support.py:1524-1543`): `engine=("blip_tmle",)`; `family` holds the outcome kind
(`end_of_study`, `survival`, `competing`, `repeated`) and the flag `blip_projection`;
`outcome=_outcome(data, q_bounds)`; `missing` by the LTMLE rule: `("complete",)`, `("censoring",)`,
or `("censoring", "eliminated")` on an `eliminate=` fit; `treatment` the level count per node;
`options=(("nodes", (...)), ("covariate_features", bool), ("pre_node_censoring", bool))`. The
`pre_node_censoring` option stays in the key beside `missing` because it selects a different
estimator of $b$ and $M$ (stage B rather than the sample mean), which `missing` does not say: a fit
censored only at or after every declared node has `missing=("censoring",)` and no stage B. The
shipped `splitting`, `weighting`, `dependence` and `qualifiers` (`known_mechanism`, `markov`) values
complete it. Estimand prefix `blip_projection`. Support rows `G66.end_of_study` (P-cf, K-cf, S-cf,
with N-sl as its adaptive arm), `G66.pre_node_censoring` (Q-cf at $n = 16{,}000$, with N-sl as its
adaptive arm at $n = 4000$) and `G66.survival` (V-cf at $n = 16{,}000$, with no adaptive claim).
Each row's `limits` carries what the study found, so a moved size never hides a reading:

- `G66.survival`: the interval evidence is at $n = 16{,}000$. At $n = 4000$, with about 1,700
  units at risk at node 3 over 64 saturated history cells, the joint Wald coverage was 0.927 and
  the SE ratios 0.968-1.012, on 2,000 draws. The shortfall is a finite-sample variance term of
  small cells under large inverse weights, and it closes with $n$.
- `G66.pre_node_censoring`: the same sentence for Q-cf. The interval evidence is at
  $n = 16{,}000$; at $n = 4000$, with about 80% of units retained at node 1, the joint Wald
  coverage was 0.9325 and the SE ratios 0.964-1.032, on 2,000 draws, the node-2 intercept's
  empirical SD 7% above the exact efficient SD. The shortfall closes with $n$.
- `G66.end_of_study`: the in-sample configuration reads `experimental`. P-is is a reporting cell
  (section 5.3), because the in-sample cell-means curve under-reads its SE by 3.0-3.5% at
  $n = 4000$, so no gated row covers it. Its exit is an in-sample variance correction, a roadmap
  follow-up candidate (`progress.md`, 2026-11-30), which the limits name.

No row keys or pins a learner class (X129): a cross-fitted row covers any learner under
the stated rate condition. An in-sample fit could read `supported` only through the shared Donsker
gate that X129 adds; the saturated `CellMeans` learner carries the Donsker marker and passes that
gate, so the in-sample label here comes from P-is's reading, not from the gate. X99 reads the gate
through the shared LTMLE support path and adds no learner rule of its own.
Competing risks, repeated outcomes, `eliminate=`, clusters and observation weights have exact-law
evidence only and read `experimental`.

**Plots** (`cleverly.plotting`, `PLOTS` in `tests/unit/test_plotting_result_matrix.py:80-91`). New
`FAMILIES` entry `"blip_projection"` (builder `fit_blip_projection` in
`tests/unit/_capability_sweep_support.py`) and an `EXPECTED` entry:

| plot | status | reason or test |
| --- | --- | --- |
| forest | supported | draws the coefficients; matrix entry `"draws"` |
| influence | supported | draws the curves; `"draws"` |
| curve | refused | `TypeError` naming that it draws a longitudinal fit's curve; a blip projection is a coefficient vector (the SNM message pattern, matrix line 1069) |
| overlap, weights, learners, calibration | refused, redirected | `CapabilityError(API_REDIRECTION)` naming `result.node_fit(t)`, a `LongitudinalResult` on which each plot draws, as its alternative (the SNM entries, `test_plotting_result_matrix.py:1066-1075`; pinned in B17 by drawing each on `node_fit(2)`) |
| balance | refused | the shipped `CapabilityError` "covariate_balance weighs the covariates by ..." |
| repeats | refused | the shipped "repeats() draws the estimate of ..." |
| bootstrap | refused | the shipped "this fit holds no bootstrap" |

**Assessment rows** (family `"blip"`, `assessment.py`):

| operation | status | detail |
| --- | --- | --- |
| support | supported | per node and cell, the cumulative-probability and truncation summary of each stage-A fit and the minimum $\hat{\bar\pi}_{t-1}$; test in `test_blip_projection_record.py` |
| nuisance_models | supported | the stage-A learner diagnostics and the stage-B regression diagnostics |
| score_equations | supported | every stacked node score of stage A and stage B, against `tol` |
| corrections | not applicable | `invalid_declaration`: "a blip projection does not use the point-treatment correction system." |
| truncation_curve | supported | refit at each declared `g_bounds` lower value (execution `refit`); B17 |
| refute | refused | `implementation_gap`, X82: "no refutation reference is derived for a blip projection; the Markov placebo of the node-t treatment, whose reference is zero for every coefficient, is not built for this result."; alternative: "Run result.node_fit(t).refute(...) on the stage-A fit, which refutes the regimen cells, not the projection." |
| marginal_bounds, omitted_confounding, contour, elements, robustness_value, benchmark | refused | `implementation_gap`, X82: "the bounds need the linear program solved for a coefficient of the projection rather than for a mean." (the `ConditionalContrast` text, roadmap X82 H) |
| evalue | refused | `different_estimand`: "a projection coefficient is a difference-scale summary of a conditional effect, not a risk ratio."; alternative: `NO_ALTERNATIVE` |
| missingness, tipping_gamma | refused | `implementation_gap`, X82: "no missingness tilt is derived for a blip projection." |
| simulated_confounding | refused | `implementation_gap`, X82: "the replay would have to refit every node's sub-panel at each strength; it is not built." |
| validate() | supported | the default battery, each item stating its row's status (the SNM pattern, `structural.py:2821-2832`) |

Capability sweep: `KINDS["blip_projection"] = _kind(fit_blip_projection, *_READ, "truncation_curve")`
and `KINDS["blip_projection_censored"]` (law-Q-like fit, stage B), beside `"snmm"`
(`_capability_sweep_support.py:3790`). The X82 edit (section 7) adds part L to own these refusals.

## 7 Docs

- New `docs/technical-reference/blip-projections.md`: what it solves, the estimand with properties
  1-3, identification, the two stages, the boxed curve with its derivation, the remainder and the
  linear-remainder verdict, refusals, assessment, validation table (B1-B20), status, sources.
- `docs/user-guide/longitudinal-estimators.md`: a section with a runnable example; the
  `StructuralNestedMean` comparison in one table.
- `docs/technical-reference/structural-dynamic-effects.md`: add a row to the "What this solves" table
  (`:9-15`) pointing to `BlipProjection` for the model-free target.
- `docs/technical-reference/msm-projections.md`: one paragraph under "The longitudinal projection"
  (`:114`) on the sub-panel use, and the [P14] Appendix B index note.
- `docs/technical-reference/evidence.md`: a row in "Longitudinal estimands outside the target
  registry" (`:517`).
- `docs/technical-reference/natural-extension-verdicts.md`: the record of section 2.7.
- `docs/technical-reference/scope-and-refusals.md`: the refusals of sections 1.2 and 6.
- `docs/technical-reference/blip-projections.md`'s status section and the generated evidence page
  carry the three `limits` texts of section 6: the $n = 4000$ readings of V-cf and Q-cf beside their
  $n = 16{,}000$ evidence, and P-is's in-sample shortfall with its follow-up.
- `docs/technical-reference/method-evidence/blip-projection.md` (new, generated) and the validation
  grid (`method-evidence/validation-grid.md`, `docs/technical-reference/index.md`).
- `docs/references.md`: [VJ]; [HA1] with the locators of section 0; [P14] additions (Sections 2.3,
  3.4, 3.5, the Appendix B index); [ZLV] as a design reference; [RHR] listed as not obtained.
- `docs/user-guide/capabilities.md`, `docs/api/methods.md`, `docs/api/object-index.rst` (`:120-121`,
  beside `StructuralNestedMean`): the new classes.
- `docs/technical-reference/validation-methods.md`: a `blip` column in the operation-by-family table
  (`:705`).
- `docs/technical-reference/inference.md`: `BlipProjection` among the estimators with simultaneous
  bands (`:832`).
- `docs/technical-reference/nuisance-learners.md`: the stage-B role of `pseudo_learner` (`:50`).
- The `_influence` docstring (`src/cleverly/longitudinal/msm.py:1027`): the [P14] Appendix B index
  note (section 3.2).
- `tests/unit/test_comparator_pending.py:27`: replace the synthetic "owner X99" with a live roadmap
  id when X99 leaves the roadmap (no validator reads it).
- Before handoff, `python -m tests.docs_impact --worktree --body-file <draft body>`, and every page it
  lists fixed or waived with a reason.
- `tests/docs_map.py`: a new area "blip projection" with `blip.py`, `_prefix.py`, `_blip_summary.py`
  and the two pages.
- `docs/roadmap.md`: delete the X99 section (`:1454-1477`) and its grid row (`:103`); remove X99 from
  the tier-5 order (`:76`); add part L to X82 ("refutation and sensitivity for `BlipProjection`: the
  node-t placebo, the coefficient linear program, the missingness tilt, the sub-panel replay of
  simulated confounding"). `docs/roadmap-delivered.md` gains the X99 entry. Release notes of the next
  version.

## 8 Order of work, PR split, dependencies

Preconditions: this plan reviewed (`rows/X99/sources-local.md` merged as plans #1055).

1. **PR 1** (cleverly-tmle): `from_node`, the `cell_terms` refactor, `blip.py` for end-of-study
   outcomes with censoring at or after each declared node (a fit with censoring before a declared
   node refuses there, `implementation_gap` naming X99 until PR 2, the one temporary refusal),
   categorical nodes, references, the stack, cross-fitting, weights, clusters, known mechanisms,
   `markov_order`, refusals, support key (no rows), assessment family, plots, B1-B7, B9-B17 (B13's
   stage-A part), B20, docs.
2. **PR 2**: stage B (`_prefix.py`), the curve's pre-node part, B8, B11's pre-node branches and
   M14-M15, B13's stage-B part, B18, B19, the PR 1 refusal removed.
3. **PR 3**: survival, competing risks, repeated outcomes, `eliminate=`, horizons; B1-B2 on V (two
   horizons), R, Rq, El, Ec and El3, and M17 and M20 (their B2 half reads "the mutation moves the
   curve", since the package mutation also moves $\kappa$). Tests live in
   `test_blip_projection_curve.py`, with B15 on El in `test_blip_subpanel.py`.
4. **PR 4a** (done): the laws module (law N included), the sizing module, the declaration (scenes,
   fits, readers, record, red reading), the design test and the local timing smoke.
5. **PR 4b** (done): N-sl on the study Super Learner, the families on the shipped rules, the property
   loop, the pilot driver, the ladder record, the sharded driver, the clause bindings, the run test
   and the plain pilot of the fixed-learner cells.
6. **PR 4c** (done): the extended pilot, the CatBoost booster (`study` extra), the learned-bound and
   nuisance-error records, the witnesses, the P-is paired diagnostic and its reporting decision, the
   non-calibration pilot, and V-cf's size diagnostic and move to $n = 16{,}000$ with its pilots.
   Then re-review 2's fixes: N-sl's per-node, per-arm and stage-B nuisance columns; the size rule
   with Q-cf at $n = 16{,}000$, its diagnostic and pilots; the D-\* extended pilot; node 3's
   pre-node witness; the `study` extra on the `torch` route; the pilot split by replicate range.
7. **PR 4d**: the cloud timing smoke (section 5.6), N-sl's pilot and extended pilot
   (`runner-brief-nsl-pilot.md`), steps 3-4 over the 37 gated rows, N-sl's paired oracle
   diagnostic (local), the declaration, the sharded gated run and the ladder run, registration,
   `G66` rows, the evidence page and the roadmap edit.

No dependency on another open row. X82 gains part L. Tier order puts X5, X2 and X7 ahead; this row
shares no code with them.

## 9 Open questions

1. *Report the reference-arm projection $\alpha_t$ with an interval?* Recommend no: it is a
   projection of a counterfactual mean, not of an effect; keep the point values in the record.
2. *Default `nodes`?* Recommend every decision node: each block is a separate fit, and a user who
   wants fewer names them.
3. *Name.* Recommend `BlipProjection` (the target) over `HistoryAdjustedMSM` (one route to it).
4. *[RHR] unread.* Recommend proceeding: it bears only on a model common over nodes, which is not
   offered; keep the request open for the docs' background paragraph.
5. *Learned-law size.* Resolved: N-sl at $n = 4000$ with the study Super Learner for every
   nuisance and five folds, and informative node-1 censoring so that stage B is learned in the
   study. A departure in N-sl's pilots exits by section 5.4 step 5, not by raising $n$ alone.
6. *A public comparison method against `StructuralNestedMean` (like `check_model`)?* Recommend not in
   this row: the study and B10 carry the comparison, and a test statistic needs its own size
   evidence.
7. *Survival blip over survivors.* The projection weight carries $1\{\text{at risk at } t\}$, so the
   blip is summarised over histories of those alive at $t$. Recommend this (it is the only $H_t$
   that exists) and say so in the docs.
