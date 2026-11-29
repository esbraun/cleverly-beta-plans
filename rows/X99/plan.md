# X99 plan: history-dependent treatment effects by targeted estimation

Rev 1, 2026-11-29

This plan is meant to stand alone. A reviewer and then an implementer read it with no other
context. Code anchors are `file:line` at cleverly-tmle commit `0950da67`. Paths under `src/` and
`tests/` are in cleverly-tmle; `rows/`, `guide/` and `TRACKER.md` are in cleverly-beta-plans.
Design numbers quoted in sections 2 and 5 come from `rows/X99/design_numbers.py`
(numpy and scipy only; it runs in about two minutes). Marks used below:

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
| [vdLG] | van der Laan and Gruber (2012), *Int J Biostat* 8(1) | as recorded in `docs/references.md:899` row 6 | Theorem 2, p. 13: the double robustness of the longitudinal EIF that section 2.6 rewrites as a sum of products |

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
always included. The projection weight is $w_t(H_t) \ge 0$: uniform by default, or a callable of
the node and its history frame declared `weights_kind="known"`.

### 1.2 What is refused, with the text

Every refusal fires before any learner, raises `CapabilityError` with the reason code shown, and is
pinned by a test (section 4, B16).

| request | code | text (condition; alternative) |
| --- | --- | --- |
| `link="logit"` or `"log"` | `different_estimand` | "a logit or log working model over the two arm means is not a projection of the blip: the arm-mean contrast of a nonlinear link is a contrast of two projections, each on its own scale. BlipProjection fits the identity-link projection, whose contrast is the projection of the blip (docs/technical-reference/blip-projections.md)."; alternative: "For a working model of the arm means on a link scale, fit LTMLE(regimens, msm=MSM(..., link='logit')) on the cells you want." |
| `msm=` or `regimens=` | `api_redirection` | "BlipProjection builds its own two-cell working model at each node, with the same features and the same weight in both cells, so it takes no working model and no regimens."; alternative: "Declare features= and weights=; for a working model over regimens fit LTMLE(regimens, msm=MSM(...))." |
| a weight that differs between the two arms (a `weights=` callable whose signature takes a level) | `different_estimand` | "a projection weight that differs between the arms makes the fitted contrast a difference of two differently weighted projections rather than the projection of the blip."; alternative: "Pass weights=lambda node, history: ..., one weight per history, shared by the arms." |
| a continuous or mixed node at $t$ or later | `different_estimand` | "the blip at node {t} holds node {s} at a fixed dose, and a static dose on a continuous treatment is not pathwise differentiable (Díaz et al. 2023, Section 4), so no regular estimator of the projection exists."; alternative: "Fit a modified treatment policy with LTMLE, or declare the node categorical." (mirrors `src/cleverly/longitudinal/regimen.py:2060-2072`) |
| a design whose treatment is held over the nodes (`treatment="A"`) | `api_redirection` | "a held design has one decision at node 1 and no later decision to hold at the reference, so its only blip is the effect of the baseline decision given the baseline."; alternative: "Fit LTMLE({'treat': 1, 'control': 0}, msm=MSM(design=..., design_kind='known')) with the modifiers in the design." |
| a horizon $h < t$ on a survival or repeated outcome | `invalid_declaration` | "the blip at node {t} is an effect on an outcome after node {t}; horizon {h} is measured before the treatment it would measure." (no alternative; the code needs none) |
| a feature that reads $A_t$ or later, or a covariate after $t$ | `invalid_declaration` | the shipped parser texts, `structural.py:417-438` |
| `weights=` callable without `weights_kind="known"` | `invalid_declaration` | the shipped declaration text of `MSM(weights=...)` (`src/cleverly/msm.py:556-645`) |
| $M_t$ singular on the realized rows | `invalid_declaration` | the shipped rank text of `check_projection_rank` (`src/cleverly/msm.py:188-216`), naming the node |
| a cell whose followers all hold one outcome value | `invalid_declaration` | the shipped pooled-fluctuation text (`msm.py:667-693`), naming the node |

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
   Otherwise it depends on $w_t$ (law P: $\beta_2 = (0.214, -0.025, 0.063)$ at $w = 1 + 0.5W$ and
   $(0.191, -0.027, 0.076)$ at $w = 1$).
2. **It depends on the treatment mechanism before $t$.** $\gamma_t$ is a function of the whole
   history; the projection averages it over the law of $H_t$, which contains
   $\bar A_{t-1}$ drawn from the observed mechanism. A different mechanism before $t$ gives a
   different $\beta_{t,a}$ unless $\gamma_t \in \mathrm{span}\,\varphi_t$. [HA1] pp. 13-15 state
   this for history-adjusted MSMs with $V(j)$ a strict subset of the past; [ZLV] Section 2.2 repeats
   it. The parameter is "the best $\varphi$-summary of the node-$t$ effect in the population as
   treated before $t$".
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
that functional at each of the 212 support points: largest gap $5.7 \times 10^{-14}$. The fast tier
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
3. Observation weight $\omega_i = w^{\mathrm{obs}}_i\,/\,\hat{\bar\pi}_{t-1,i}$, with
   $\hat{\bar\pi}_{t-1}$ the full-panel censoring mechanism (out of fold above one fold), bounded
   below by the lower `g_bounds` value. Without censoring before $t$, $\omega = w^{\mathrm{obs}}$.
4. Cells: one per level of $A_t$, regimen ("$c$" at sub-node 1, reference after). Working model:
   the design of section 2.2, evaluated once from the SNM feature evaluator (`structural.py:558-562`)
   on the full panel at the sub-panel rows, with $h = w_t$ in every cell, identity link, passed as
   `MSM(design=..., weights=..., design_kind="known", weights_kind="known")`.
5. Fit `LTMLE(cells, msm=..., q_bounds=<full-panel scaler bounds>, simultaneous=False)` on the
   sub-panel with `_frozen_folds` set to the full split restricted to the sub-panel rows
   (`src/cleverly/longitudinal/estimator.py:5756`, `:9811-9833`). This is the shipped lockstep pass:
   one stacked fluctuation per node over every follower of every cell, loss weight
   $\omega\,h\,/\hat{\bar\lambda}$, design $\varphi$ per cell block ([P14] Section 3.5; above one fold,
   untargeted fold recursions stitched and one pooled update, [DWHS] Section 5.2). Each node's
   stacked score solves $P_n\,\omega\,w\varphi\,(I/\hat{\bar\lambda})(\bar Q^{*}_{s+1} - \bar Q^{*}_s) = 0$
   per cell block. Calling the public `LTMLE.fit` inside another estimator has a precedent:
   `StructuralNestedMeanResult.check_model` (`structural.py:2789-2810`).
6. Read $\bar Q^{*c}_t$ and the per-cell residual sums from the result (the refactor of section 3.2).

**Stage B (nodes $t-1, \dots, 1$), only when some unit is censored before $t$.** Targets: the
$q_t = p_t(J_t-1) + p_t(p_t+1)/2$ components of $F_n = (w\varphi\hat\gamma^{*}_{t}, \mathrm{vech}(w\varphi\varphi^\top))$,
each known on the sub-panel rows after stage A. For $s = t-1, \dots, 1$: regress $R^{*}_{s+1}$ on
`history_design(s, include_current=True)` among rows with $\bar C_s = 1$ (out of fold above one
fold, by the shipped `untargeted` pattern); then one stacked logistic fluctuation over the $q_t$
components on all rows, design the component indicators, loss weight $w^{\mathrm{obs}}/\hat{\bar\pi}_s$
on rows with $\bar C_s = 1$, each component scaled to $[0,1]$ by its own observed range (the shipped
`OutcomeScaler` rule). The solve is `solve_fluctuation` (`src/cleverly/fluctuation/iterative.py:558`),
the solver the pooled pass uses. Then $b_n$ and $M_n$ are the weighted means of $R^{*}_1$, and
$\beta_{t,n} = M_n^{-1}b_n$. Without censoring before $t$ stage B is skipped and $b_n$, $M_n$ are the
sample means over the $n$ rows, which is what stage B would return (its node scores with
$\hat{\bar\pi} \equiv 1$ preserve the mean); B8 checks both.

**Why stage B rather than IPCW alone.** Solving the projection on the $\omega$-weighted sub-panel
(stage A's own coefficients) is the analogue of [ZLV]'s projected TMLE (Lemma 2): consistent only
when the pre-node censoring mechanism is right, and its curve needs the derivative of the estimated
$\hat{\bar\pi}_{t-1}$. Stage B makes the pre-node part doubly robust (section 2.6) and its curve is
the boxed one. The cost is $q_t$ small regressions per earlier node.

**The curve.** Assembled from the stored pieces: stage A's per-cell residual sums times
$\bar C_{t-1}/\hat{\bar\pi}_{t-1}\,w\varphi$, plus $D_{\mathrm{pre}}$ from stage B's targeted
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
density ratios, a fixed number of cells and a full-rank realized $M_t$. $(P_n - P_0)$ of the
difference between the estimated and the limiting curve is controlled as in the shipped
construction (`docs/technical-reference/msm-projections.md:150-160`): each fold's initial fit is
fixed given its training rows and the targeting adds a fixed-dimension index (one $\varepsilon$ per
term per node, the $q_t$ stage-B fluctuations, and $\beta$). In sample, a Donsker condition on the
nuisance classes replaces that argument, as for the shipped in-sample LTMLE. [P14] Section 3.7 states
its variance only for a parametric $g$; the data-adaptive claim here rests on cross-fitting and on
the registered study (section 5), not on [P14].

**Linear-remainder verdict: not of the linear-remainder form.** $w_t$ and $\varphi_t$ are known
functions of $H_t$. No step regresses on an estimated index: the fluctuation designs are
$\varphi_t$ times cell indicators (stage A) and component indicators (stage B); $\hat\lambda$,
$\hat{\bar\pi}$ and $\omega$ enter only as loss weights and in the curve; the stage-B regressions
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

New method `LongitudinalData.from_node(self, time: int, *, weights: FloatArray | None = None,
features: Sequence[tuple[str, FloatArray]] = ()) -> tuple[LongitudinalData, BoolArray]`. It returns
the sub-panel of section 2.5 step 2 and the row mask of the full panel it holds.

- Rows: `uncensored_through(time - 1)` and, on a survival outcome, `event_free_through(time - 1)`
  (`data.py:3055`, `:3162`); built with `subset` (`data.py:2515-2585`) and then re-indexed with
  `dataclasses.replace`.
- Baseline: `window_covariates`-free full history: `baseline`, `time_varying[:time]` and the earlier
  treatment blocks, in the order and encoding of `history_design(time)` (`data.py:3477-3571`), with
  names `{column}` for a binary node and `{column}[{level}]` for an indicator; a repeated outcome's
  earlier $Y_s$ arrive through `time_varying` as they do today.
- Node arrays (`treatment`, `uncensored`, `time_varying[time:]` with an empty first block,
  `event`, `cause_event`, `retained`, `repeated`, `component_values`) sliced from `time - 1`; shared
  per-node fields (`treatment_names`, `treatment_levels`, `node_kinds`, `treatment_components`,
  `component_levels`, `censoring_names`, `event_names`, `dose_supports`, `dose_atoms`,
  `repeated_names`, `time_varying_names`) sliced; `known_mechanisms` re-indexed by a new
  `KnownNodeMechanisms.from_node` (`src/cleverly/data/known_mechanism.py:884`); `time_grid` sliced;
  `markov_order` kept; `panel` and `unit_ids` subset.
- `weights`, when given, replaces the observation weights (renormalised to mean one as `subset`
  does, scale folded into `weight_spec`).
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

### 3.2 `src/cleverly/longitudinal/msm.py`: expose the cell terms

Factor the first half of `_influence` (`msm.py:1006-1057`) into
`cell_terms(data, steps, scaler) -> tuple[FloatArray, FloatArray]` returning the raw $\bar Q^{*}_1$
`(n, C)` and the unscaled per-cell residual sums `(n, C)`; `_influence` calls it. Result-neutral: the
committed MSM studies do not move (declare nothing; it is a refactor). `MSMRegimenFit` gains no field;
`BlipProjection` calls `cell_terms(fit.data, [f.steps for f in msm_fit.fits], result.scaler)` with
the scaler the result already keeps (`estimator.py:2199`).

### 3.3 `src/cleverly/longitudinal/blip.py` (new)

- `BlipProjection.__init__(nodes=None, *, features=None, weights=None, weights_kind=None,
  reference=None, horizons=None, outcome_learner=None, pseudo_learner=None, treatment_learner=None,
  censoring_learner=None, competing_learner=None, n_folds=10, learner_folds=5,
  g_bounds=DEFAULT_LTMLE_G_BOUNDS, q_bounds=None, alpha=0.9995, max_iter=20, tol=1e-10,
  alpha_sig=0.05, simultaneous=True, n_multiplier=DEFAULT_N_REPLICATES,
  multiplier_kind=DEFAULT_KIND, band_scale=DEFAULT_BAND_SCALE,
  band_reference=DEFAULT_BAND_REFERENCE, random_state=None, run_id=None, n_jobs=1, **refused)`.
  `nodes` lists nodes (counted from one) or treatment names; `None` is every decision node.
  `reference` maps a node to a level label. `refused` holds `link`, `msm`, `regimens` (section 1.2)
  and otherwise goes to `refuse_unsupported` (`estimator.py:1409`).
- `BlipProjection.fit(data, *, outcome, treatment, baseline, time_varying, censoring, id, weights,
  weights_type, weights_estimated, family, continuous_treatment, treatment_probabilities,
  censoring_probabilities, mechanism_law, eliminate)`: prepares with `_SequentialEstimator._prepare`
  as `StructuralNestedMean.fit` does (`structural.py:1525-1538`), parses features with
  `_parse_blip_features` (`structural.py:462-503`, moved to a shared private module so both
  estimators import it), runs the refusals, classifies (section 6), draws one split
  (`_folds`, as `estimator.py:9864-9884`), fits the full-panel censoring mechanism when stage B is
  needed (`Mechanism`, `src/cleverly/longitudinal/sequential.py:308`), then per node stage A and stage
  B (`_prefix.py` below), assembles the curves and the estimates (`make_estimate`), bands
  (`simultaneous_bands`), status (`supplies_inference`, the shipped longitudinal status rules), and
  records warnings: every warning an inner fit raises is re-raised once with its node named.
- `blip_projection(data, **kwargs)`: the one-call form, as `snmm` (`structural.py`, `__all__`).
- Names: `blip_projection[{treatment}:{level}:{feature}]`, the level as `_node_levels` writes it
  (`structural.py:385-388`), so a `StructuralNestedMean` name maps by its prefix; on a curve outcome
  the shipped infixes (`estimator.py:1038-1044`, `_index` at `:1074-1083`) add the horizon and cause.

### 3.4 `src/cleverly/longitudinal/_prefix.py` (new): stage B

`target_prefix(data, folds, mechanism, targets: FloatArray (n, q), rows: BoolArray, time, *,
learner, g_bounds, alpha, max_iter, tol) -> PrefixFit` with fields `means (q,)`,
`curve (n, q)`, `nodes: tuple[Fluctuation, ...]`, `learner_diagnostics`. In-sample and
cross-fitted paths as section 2.5; the regression learner is `pseudo_learner` (default
`outcome_learner`), as for every pseudo-outcome regression.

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
  modelled on `G42` (`_support_rows.py:5954-6008`), added with the registered study (PR 4).
- `src/cleverly/assessment.py`: family `"blip"` in `_FAMILY_METHODS` (`assessment.py:350-363`) with
  method `"tmle"`, and its capability rows (section 6), modelled on the structural rows
  (`assessment.py:668-760`).

## 4 Tests

Exact-law module `tests/discrete_law_blip.py` (new): laws P, Q, K, S, V, R and Mk (section 5.2 gives
P, Q, K, S, V; R is P with a repeated outcome; Mk is P with node-3 nuisances that read only
$(W, L_3, A_2)$, for `markov_order=1`). It shares no code with `src/`: the functional of section 2.1
from the trajectory table, the boxed curve, the remainder of section 2.6 and the `StructuralNestedMean`
limit, by enumeration, as `rows/X99/design_numbers.py` does. Fits on an exact law lay the support out
as rows with probability weights and saturated `GLM`s, the pattern of
`tests/unit/test_structural_nested_mean.py` (W1).

New modules: `tests/unit/test_blip_projection_exact.py` (B1-B11), `test_blip_projection_stack.py`
(B12-B14), `test_blip_subpanel.py` (B15), `test_blip_projection_refusals.py` (B16),
`test_blip_projection_record.py` (B17-B18), `tests/e2e/test_blip_projection.py`. Each joins the tier
list of `tests/tiers.py` that its subject requires and stays inside `tests/ci-budget.json`.

| id | check | the failure it exists to see |
| --- | --- | --- |
| B1 | on P, Q, K, S, V, R and Mk, every reported coefficient at every declared node equals the enumerated projection to 1e-9, in sample and at five folds (exact laws are fold-invariant) | the estimand, the sub-panel and both stages |
| B2 | the reported curve equals the complex-step Gateaux derivative of the B1 functional at every support point, `rtol=0`, `atol=1e-10`, at oracle nuisances and at a nonzero fluctuation (an initial $\bar Q$ off by `logit + 0.3` at node $t+1$ with $g_0$: the targeted fit is exact and every stacked score is below `tol`) | a sign or a block of the curve; a counterfactual block at $\varepsilon = 0$ is seen through the nonzero-$\varepsilon$ variant |
| B3 | **one nonzero witness per history feature.** Law P is built so that each feature column of each node has a coefficient of magnitude at least 0.02 and an IC column with variance at least 0.5: node 1 $W$; node 2 $L_2$, $A_1$ and the product $L_2{*}A_1$ (law P2, the same law with that term declared); node 3 $L_3$ (law Q). Mutations: **M1** earlier treatment read at its reference instead of its observed value (`_phi` with `overrides`, `structural.py:558-562`, and the sub-panel baseline built from the reference) moves the $A_1$ coefficient by more than 1e-3; **M2** $L_t$ read from block $t-1$ moves the $L_2$ coefficient; **M3** stage-A regressions on $\varphi_t$ only (not all of $H_t$; [P14] Section 3.4) fails B1 on P, where $W$ drives $Y$ but is not a feature | a feature that vanishes or reads the wrong column; regressions on $V$ only |
| B4 | **M4, the later-node terms dropped**: residuals of nodes $s > t$ set to zero in the curve. On P at node 2 the exact curve SD falls to 0.10-0.11 of the truth per coefficient (`design_numbers.py`), so B2 fails by more than 0.1 at some support point. **M5** drops the node-$t$ residual and fails B2 likewise | the later-node terms of the roadmap's acceptance |
| B5 | **M6, the [P14] Appendix B index**: each residual weighted through the next node ($I^a_{t:s+1}/\bar\lambda^a_{t:s+1}$) fails B2 on P. Added also to `tests/unit/test_influence_gateaux_longitudinal_msm.py` for the shipped `LTMLE(msm=)` | the printed index error |
| B6 | **M7, cell-specific weight**: $w$ applied to the treated cell and 1 to the reference cell fails B1 on P (the exact coefficients move from 0.214 to a value the law module prints; at least 0.01); on S the same mutation leaves B1 passing, which is the property-1 witness (S's blip is in the span) | the equal-weight condition of section 2.2 |
| B7 | **M8** later nodes left natural instead of at the reference fails B1 on P (A3 moves Y); **M8b** the node-2 reference taken as level 2 on K moves both level coefficients; **M8c** a declared `reference=` equals the fit of the recoded data bit for bit | the continuation and the reference |
| B8 | pre-node stage on Q: **M9** complete case (stage B replaced by the sub-panel mean) fails B1 by the exact bias (intercept $-0.036$, $A_1$ $+0.028$ at node 2); **M10** $D_{\mathrm{pre}}$ dropped from the curve fails B2; **M11** $\bar\pi_{s-1}$ in place of $\bar\pi_s$ fails B2. Reductions: with no censoring before $t$, stage B run anyway equals the skipped path to `tol`, and the curve equals the shipped `_influence` $\beta$ block bit for bit | the pre-node terms and their index |
| B9 | node 1 equals `LTMLE({c: (c, r, ..., r)}, msm=MSM(<same design>))` bit for bit, estimate and curve, in sample and at five folds, on P with censoring | the reduction to the shipped estimator |
| B10 | on S, every node's coefficients equal `StructuralNestedMean(blip_features=<same>)` to 1e-9 for $w = 1$ and $w = 1 + 0.5W$; on P they differ by the law module's closed form; at the last node of P, `BlipProjection` with $w = g_K(1 - g_K)$ (the law's known $g$, as a known weight) equals the SNM limit to 1e-9 (at the last node the orthogonal moment of [LS] solves $E[g(1-g)\varphi(\gamma - \varphi^\top\psi)] = 0$) | the related comparison of part (b) on exact laws |
| B11 | remainder: on P, $g_0$ with a wrong $\bar Q$ (main-terms logistic) and $\bar Q_0$ with a wrong $g$ are each exact to 1e-9; with both wrong (fixed logit perturbations $\delta$), the error equals $M^{-1}(\mathcal R_{\mathrm{post}} + \mathcal R_{\mathrm{pre}} + \mathcal R_\times)$ from the law module to 1e-9 on Q, and halving $\delta$ divides it by $4 \pm 0.3$ | a first-order term hiding inside the remainder |
| B12 | stack: `covariance()` equals the empirical covariance of the stacked curves; the node-1/node-2 covariance on P is nonzero (at least 0.05 in correlation); a block-diagonal mutation fails | the joint covariance |
| B13 | cross-fitting: each sub-panel split is the full split restricted (a fresh draw fails); no fold solves a fluctuation (inherited, `tests/unit/test_cross_fitted_longitudinal_msm.py`); stage B's pooled score is solved on all rows, and a fold-local stage-B fluctuation leaves it unsolved by more than 1e-4 | the [DWHS] construction in both stages |
| B14 | weights and clusters: B1 under observation weights; with `id=` the variance sums the curve within clusters, and dropping the cluster changes it by more than 10% on a law with a shared cluster effect (the W8 pattern of `StructuralNestedMean`) | the curve's unit |
| B15 | `from_node`: every field has a rule; known mechanisms re-indexed equal the declared node-$t$ factors; a repeated $Y_{t-1}$ sits in the sub-panel baseline; on V the rows with an event before $t$ are out, and **M12** keeping them with $H_t$ filled fails B1; the earlier-treatment encoding equals `history_design(t)` column for column | the container |
| B16 | each refusal of section 1.2 fires before any learner with its code and text | refusals |
| B17 | support key, label and status per configuration; `save`/`load` round trip; summary and repr snapshot; `truncation_curve` at the fit's own bound reproduces the fit | the record |
| B18 | on Q with observation weights, the curve's scaling back to $n$ rows: **M13** scaling stage A's curve by $n_t/n$ fails B2 | the sub-panel weight normalisation |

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

All are exact finite laws except N. Binary nodes unless stated; $W \sim$ Bernoulli(0.5); logistic
conditionals as in `rows/X99/design_numbers.py` (`make`): $A_1 \mid W$; $C_1$; $L_2 \mid W, A_1$;
$A_2 \mid W, A_1, L_2$; $C_2$; $L_3 \mid L_2, A_2, A_1$; $A_3 \mid L_3, A_2$; $C_3$; and
$\mathrm{logit}\,P(Y = 1) = -0.6 + 0.5W + 0.6L_3 + 0.4A_1 + A_2(0.5 + 0.9L_2A_1 - 0.6L_2 + 1.5W)
+ A_3(0.3 + 0.5L_3)$. Features: node 1 $(1, W)$; node 2 $(1, L_2, A_1)$; node 3 $(1, L_3)$. Weight
$w = 1 + 0.5W$ at every node.

| law | what differs | declared nodes | truth (node 2) |
| --- | --- | --- | --- |
| P | no censoring at node 1; censoring at nodes 2 and 3 (after or at $t$ for $t \le 2$) | 1, 2 | $\beta_2 = (0.2144, -0.0247, 0.0631)$, $\beta_1 = (0.0903, -0.0038)$; the blip is not in the span ($W$ drives it) |
| Q | P plus informative censoring at node 1, $P(C_1 = 1) = \mathrm{expit}(2 - 2W + 1.5A_1)$ (80% retained) | 1, 2, 3 | $\beta_2$ as P; complete-case $\beta_2$ biased by $(-0.036, 0.004, 0.028)$, $(-0.64, 0.06, 0.44)$ SD at $n = 4000$ |
| K | P with $A_2$ three-level (multinomial logistic), reference level 0 | 1, 2 | two level blocks, from the law module |
| S | linear-probability conditionals for $L_2, L_3, Y$ chosen so every blip is exactly linear in its features; no censoring (SNM refuses censoring) | 1, 2, 3 | the SNM coefficients; the design test asserts that changing $w$ moves no coefficient beyond 1e-12 |
| V | survival version of P: $Y_s$ absorbing after $C_s$, report the risk at node 3 | 1, 2 | from the law module |
| N | $W_1 \sim U(-1, 1)$ continuous with $W_2$ binary, $K = 2$, $\sin(\pi W_1)$ and $W_1^2$ terms in $Y$ and $A_2$; features node 1 $(1, W_2)$, node 2 $(1, L_2, A_1)$ | 1, 2 | Gauss-Legendre over $W_1$ (200 points, exact to 1e-12) |

### 5.3 Cells, controls and the failures they target

Every cell has its own named seed stream (`tests/studies/evidence/seeds.py`). $n = 4000$ for every
gated row (one $n$ per study record), ten folds.

| cell | law, learners | rows | reading |
| --- | --- | --- | --- |
| P-cf | P; saturated logistic `GLM`s (exact model class) | 5 coefficients + 1 joint Wald | calibration |
| P-is | P; same, `n_folds=1` | 5 + 1 | calibration (the in-sample configuration needs its own row) |
| Q-cf | Q; saturated `GLM`s | 7 + 1 | calibration (pre-node censoring) |
| K-cf | K; saturated `GLM`s, multinomial at node 2 | 8 + 1 (node 1: 2; node 2: 2 levels × 3) | calibration (categorical) |
| S-cf | S; identity-link linear `GLM`s for $Y$, logistic mechanisms | 7 + 1 | calibration; and the SNM comparison below |
| V-cf | V; saturated `GLM`s | 5 + 1 | calibration (survival) |
| N-sl | N; Super Learner (main-terms GLM, degree-2 logistic, shallow regularized booster: depth 2, 100 iterations, early stopping) for $\bar Q$; degree-2 logistic mechanisms (`guide/studies.md`, Design rules) | 5 + 1 | calibration with learned nuisances |
| D-Q | P; main-terms logistic $\bar Q$ (wrong), saturated $g$ | 5 | bias within $\pm 0.10$ SD (99% interval): double robustness, $g$ right |
| D-g | P; saturated $\bar Q$, main-terms logistic $g$ without $L_2$ (wrong) | 5 | bias within $\pm 0.10$ SD: $\bar Q$ right |
| C-later | P; P-cf learners; curve with later-node terms dropped (M4, a study-only variant) | 3 (node 2) | must fail: predicted SE ratio 0.10-0.11 |
| C-pre | Q; complete-case stage B (M9) | 2 (node 2 intercept, $A_1$) | must fail: bias $-0.64$ and $+0.44$ SD |
| C-V | P; stage-A regressions on $\varphi_t$ only (M3) | 3 (node 2) | must fail: bias from the law module (the design test asserts at least 0.3 SD on one row) |
| C-untargeted | P; D-Q learners, initial plug-in $\varphi$-projection of $\bar Q_n$ without fluctuation | 3 (node 2) | must fail: bias from the main-terms limit (design test asserts at least 0.3 SD) |
| SNM-S | S; `StructuralNestedMean` on the S-cf draws, its declared GLMs | 7 | related comparison: calibration of SNM on its own model, and paired difference to `BlipProjection` within $\pm 0.05$ SD |
| SNM-P | P; `StructuralNestedMean` on the P-cf draws | 3 (node 2) | descriptive: its mean equals the law module's SNM limit, which differs from the projection truth (the gap is reported, not gated) |
| L-1000, L-2000 | N at $n = 1000$ and $2000$ | 5 each | reporting (separate records): bias $\times\sqrt n$ and SE ratio across the ladder |

The ladder is two-dimensional: of nuisances (exact model class P/Q/K/S/V, misspecified D-Q/D-g, learned
N) and of $n$ for the learned law (1,000, 2,000, 4,000).

### 5.4 Replications and pass probabilities

- **Calibration cells: R = 4,000.** The SE-ratio rule needs the 99% interval of the ratio inside
  [0.93, 1.07]. With the guide's anchors (0.80 at 1,600, 0.95 at 2,400, `guide/studies.md`
  "Sizing"), a calibrated row passes with probability 0.9996 at R = 4,000 (normal approximation fitted
  to those anchors; the design test recomputes it by bootstrap of the pilot draws). There are 49
  calibration rows; the family-wise pass probability at perfect calibration is 0.98 (rows treated as
  independent) and at least 0.95 by the arm-pooled predictive rule, the smallest multiple of 400 that
  reaches it (3,600 reaches 0.94 and is not enough). The design test fails if the pilot-based
  family figure is below 0.95 at R = 4,000, and the declaration then raises R.
- **Controls: R = 1,000.** C-later: predicted SE ratio 0.10, the ratio interval's upper end is below
  0.93 with probability $> 1 - 10^{-12}$. C-pre: bias $-0.64$ SD on the intercept; the 99% bias
  interval excludes zero when $|z| > 2.58$ with mean $z = 0.64\sqrt{1000} = 20$: power $\approx 1$.
  C-V and C-untargeted: the design test computes power from the exact bias and the efficient SD and
  requires at least 0.99.
- **Robustness cells: R = 4,000**, which reads a bias to $\pm 0.04$ SD (99%); the declared band is
  $\pm 0.10$ SD, so a consistent estimator passes with probability $> 0.999$ per row.
- **Primaries** (truth tests): every gated row's bias test at R = 4,000 (the guide's floor is 1,000).
- **Pilots**: R = 400 per calibration cell at $n = 4000$ before the declaration, to read dispersion
  and the per-fit rate.

### 5.5 Red-cell reading (declared before the run)

The finite-sample reading of `guide/studies.md` "Red cells" for every calibration row; no
conservative reading is declared unless the pilots place a departure on the conservative side with
no defect found, in which case it is declared for every calibration cell of the arm alike, with the
designed chances the guide requires. A must-fail control that passes is a design defect: the
study does not register until it is diagnosed. A red SNM-S row is a finding about
`StructuralNestedMean`, routed to its owner and not a gate of this row.

### 5.6 Budget and where it runs

Rates measured in this cloud container (4 vCPU) on 2026-11-29: a two-node `LTMLE(msm=)` pass at
$n = 4000$, ten folds, GLM learners: 0.17 s; the same with bare shallow boosters: 10.8 s. A
`BlipProjection` fit at three nodes does about three node-passes plus stage B: budgeted at 2 s (GLM)
and 60 s (law N's Super Learner, whose booster sits on $\bar Q$ only).

| part | fits | CPU-h |
| --- | --- | --- |
| six GLM calibration cells | 24,000 × 2 s | 13.3 |
| D-Q, D-g | 8,000 × 2 s | 4.4 |
| four controls | 4,000 × 2 s | 2.2 |
| SNM-S, SNM-P | 5,000 × 2 s | 2.8 |
| N-sl | 4,000 × 60 s | 66.7 |
| ladder | 1,000 × 15 s + 1,000 × 30 s | 12.5 |
| pilots | 2,400 × 2 s + 400 × 60 s | 8.0 |
| total | | 110 |
| **budget with 25% contingency** | | **140** |

Placement (`guide/studies.md`, "Where a study runs"): cloud. The local slot is held by Study queue
item 63 (X6 bootstrap, due about 2026-12-01 and slower if the laptop sleeps), so the local estimate
is at least two days plus 110 CPU-h at the local rate. Cloud: four runners sharded by cell (N-sl
split in two shards, the GLM cells and the ladder in the other two), about 35 CPU-h each, about 9 h
wall each on 4 vCPU plus an hour of setup: about 10 h to a pushed result. A smoke of two replicates
per cell on the cloud replaces the per-fit rates above in the brief.

## 6 Plots and assessment

**Result class, method, engine, family, estimand and key values added:** `BlipProjectionResult`;
assessment family `"blip"`, fitted method `"tmle"`; support-key `engine=("blip_tmle",)`;
`family` holds the outcome kind (`end_of_study`, `survival`, `competing`, `repeated`), the flag
`blip_projection`, and `pre_node_censoring` when stage B runs; `treatment` the level count per node;
`options=(("nodes", (...)), ("covariate_features", bool))`; the shipped `splitting`, `weighting`,
`dependence` and `qualifiers` (`known_mechanism`, `markov`, `eliminated`) values. Estimand prefix
`blip_projection`. Support rows `G66.end_of_study` (P-cf, P-is, K-cf, S-cf), `G66.pre_node_censoring`
(Q-cf), `G66.survival` (V-cf), `G66.learned` (N-sl). Competing risks, repeated outcomes,
`eliminate=`, clusters and observation weights have exact-law evidence only and read `experimental`.

**Plots** (`cleverly.plotting`, `PLOTS` in `tests/unit/test_plotting_result_matrix.py:80-91`). New
`FAMILIES` entry `"blip_projection"` (builder `fit_blip_projection` in
`tests/unit/_capability_sweep_support.py`) and an `EXPECTED` entry:

| plot | status | reason or test |
| --- | --- | --- |
| forest | supported | draws the coefficients; matrix entry `"draws"` |
| influence | supported | draws the curves; `"draws"` |
| curve | refused | `TypeError` naming that it draws a longitudinal fit's curve; a blip projection is a coefficient vector (the SNM message pattern, matrix line 1069) |
| overlap, weights, learners, calibration | refused, redirected | `ValueError` naming `result.node_fit(t)`, a `LongitudinalResult` on which each plot draws (pinned in B17 by drawing each on `node_fit(2)`) |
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
  linear-remainder verdict, refusals, assessment, validation table (B1-B18), status, sources.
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
- `docs/technical-reference/method-evidence/blip-projection.md` (new, generated) and the validation
  grid (`method-evidence/validation-grid.md`, `docs/technical-reference/index.md`).
- `docs/references.md`: [VJ]; [HA1] with the locators of section 0; [P14] additions (Sections 2.3,
  3.4, 3.5, the Appendix B index); [ZLV] as a design reference; [RHR] listed as not obtained.
- `docs/user-guide/capabilities.md`, `docs/api/methods.md`: the new class.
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
   `markov_order`, refusals, support key (no rows), assessment family, plots, B1-B7, B9-B17, docs.
2. **PR 2**: stage B (`_prefix.py`), the curve's pre-node part, B8, B18, the PR 1 refusal removed.
3. **PR 3**: survival, competing risks, repeated outcomes, `eliminate=`, horizons; B1-B2 on V and R.
4. **PR 4**: the study declaration, laws module, design test, pilots, then the cloud run, the
   registered artifacts, `G66` rows, the evidence page, the roadmap edit.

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
5. *Learned-law size.* Recommend $n = 4000$ with degree-2 logistic mechanisms, per the guide's
   booster rule; raise to 10,000 only if the pilots show a mechanism-driven departure.
6. *A public comparison method against `StructuralNestedMean` (like `check_model`)?* Recommend not in
   this row: the study and B10 carry the comparison, and a test statistic needs its own size
   evidence.
7. *Survival blip over survivors.* The projection weight carries $1\{\text{at risk at } t\}$, so the
   blip is summarised over histories of those alive at $t$. Recommend this (it is the only $H_t$
   that exists) and say so in the docs.
