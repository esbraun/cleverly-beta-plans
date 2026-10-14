# RM43 group C: C-TMLE and DR-TMLE (F18, F19, F22, F5)

Reviewer: rm43-C (Opus, read-only on cleverly-tmle main `bb7a0ce`). Date 2026-10-14.
Brief: `reviews/rm43/BRIEF.md` plus the coordinator addendum (verbatim refusal text with
`file:line`, search logs, step tables or the failed condition, references.md reconciliation,
id coupling, no new reason codes or statuses).

## Method and access notes

- Code read: `src/cleverly/estimators/ctmle.py`, `drtmle.py`, `composite.py`, `tmle.py`
  (natural-course and arm-indexed contracts), `_inference_status.py`, `methods.py`, `study.py`
  (`available_methods`), `sensitivity/omitted_variable.py`, `data/weighting.py`.
- Every refusal below was reproduced with `.venv/bin/python` probes in the scratchpad (no repo
  writes). Probe outputs are quoted where they disagree with the docs.
- Source access. `curl` to arxiv.org, PMC and Europe PMC returns proxy 403 (policy denial, not
  retried). Sources were read through the WebFetch tool, which renders PDF text through a summarizer
  and caps verbatim quotes at about 125 characters. Quotes below are verbatim fragments returned by
  that tool. PMC returned a captcha for PMC2898626 (van der Laan and Gruber 2010, IJB); I read the
  working-paper version instead (UC Berkeley WP 246, 2009), whose numbering differs.
- Search log (all 2026-10-14, WebSearch): (1) "collaborative targeted maximum likelihood
  post-selection inference valid confidence interval 2024 OR 2025 arXiv" (extended); (2)
  "outcome-adaptive propensity score generated regressor asymptotic variance doubly robust
  estimator 2024 2025 arXiv" (extended); (3) "collaborative targeted learning clustered data
  cluster-robust C-TMLE variable selection propensity 2024 2025"; (4) "collaborative TMLE
  data-adaptive selection inference influence function 2025 2026 arXiv stopping cross-validation
  selected propensity model"; (5) "doubly robust inference average treatment effect on the treated
  reduced-dimension regressions inconsistent nuisance Benkeser extension"; (6) Schnitzer et al.
  2020 longitudinal C-TMLE. Hits opened and judged irrelevant: arXiv:2507.04044 (balanced neural
  weighting), arXiv:2411.06342 (isotonic IPW calibration), arXiv:2402.14438 (predictive
  covariates DR). Relevant hit read at abstract level: arXiv:2411.02771v3 (van der Laan, Luedtke
  and Carone, "Doubly robust inference via calibration", v3 2026-08-20). No 2023-2026 result was
  found on post-selection inference for a C-TMLE stopping index, on clustered C-TMLE, or on a
  generated-design term for an outcome-adaptive propensity with a flexible outcome learner.

## Sources read in this review

| source | version read | locators read | status |
| --- | --- | --- | --- |
| Ju, Benkeser and van der Laan (2020), *Biometrics* 76(1) | arXiv:1806.06784v3 (2019-05-13) | Sections 2.4, 3.1-3.4, Theorem 1 (Section 3.4), Appendix 6.1 conditions A1-A6 | first-hand (tool text) |
| Benkeser, Cai and van der Laan (2020), *Stat. Sci.* 35(3) | arXiv:1901.05056v1 | Section 3 (Theorem 1, definition of $\bar G_0(\cdot\mid\bar Q_0)$), Section 3.1 Remark, Section 4.1, Section 6, Appendix C (last sentence), Appendix D, Appendix F conditions (i)-(vi) and the proof's use of (v) for $R_{24,n}$ | first-hand (tool text) |
| van der Laan (L.), Carone, Luedtke and van der Laan (M.), "Adaptive debiased machine learning using data-driven model selection techniques" | arXiv:2307.12544v2 (2026-03-18) | Sections 1, 1.1, 2.2, 4.2, 4.3 (Theorem 4, B2), 5.1 (C1-C4). The tool text stopped in Section 5.1: Theorem 5 and Corollary 1 were **not** reached | partial first-hand |
| arXiv:2501.11868v3 (the id the roadmap gives for ADML) | abs page | title only | it is *Automatic Debiased Machine Learning for Smooth Functionals of Nonparametric M-Estimands* (van der Laan, Bibaut, Kallus, Luedtke). It is not the ADML paper. See the citation defect under F18 |
| Benkeser, Carone, van der Laan and Gilbert (2017), *Biometrika* 104(4):863-880 | PMC5793673 HTML (formulas are images) | Section 2.1 (data $O=(W,A,Y)$, "is a binary treatment"), Section 3.1, Section 3.2 Theorem 1 (hypothesis "Suppose that either", conclusion "is asymptotically linear with influence function"), Section 4, Introduction | first-hand, text only; formulas not rendered |
| van der Laan and Gruber, "Collaborative Targeted Maximum Likelihood Estimation" | UC Berkeley Biostatistics WP 246 (2009), the working paper of IJB 6(1) 2010 | Sections 1.3, 2, 2.4 "Generalization", 2.6, 3.1 Theorem 1, 3.2.1 Theorem 2, 4 (assumptions) | first-hand, working-paper numbering |
| van der Laan, Luedtke and Carone, arXiv:2411.02771v3 | abs page | abstract | **abstract only, no verdict weight** |
| Schnitzer, Sango, Ferreira Guerra and van der Laan (2020), *Biometrics* 76(1):145-157, DOI 10.1111/biom.13135 | RePEc abstract page | abstract | **abstract only, no verdict weight** |

**Reconciliation with `docs/references.md`.**

- Ju et al. (2020): `references.md` line 1071 cites arXiv:1806.06784v3, Theorem 1 in Section 3.4
  ("PDF page 17"), with the curve $D - D_r$. My read agrees. The tool text carries no page numbers,
  so I cannot confirm "page 17".
- Benkeser, Cai and van der Laan (2020): `references.md` line 1084 says the article points to
  Appendix G and Supplement A labels it F. The preprint v1 text I read also says "Under the
  regularity conditions in Appendix G" while the conditions sit in Appendix F. Agrees.
  `collaborative-tmle.md` cites "the Remark on p. 10" as stating the indicator reduction: the
  preprint Remark (Section 3.1) reads "An estimate of the ATE can thus be obtained by repeating the
  entire procedure but switching the labeling of the treatment". That supports a two-arm relabeling,
  not a K-arm statement. The indicator-reduction step of the standard-step table carries K arms
  anyway, so no verdict changes.
- ADML: `references.md` line 1185 correctly cites arXiv:2307.12544v2. The roadmap F18 table cites
  "arXiv:2501.11868v3, Section 5.2, Appendix C, Theorem 5 and Corollary 1; adaptive debiased
  machine learning v2". The arXiv id is wrong. The RM43 roadmap edit should replace it with
  2307.12544v2 and keep the locators only after a full read confirms them.
- Benkeser et al. (2017): `references.md` line 784 reads the PMC version, Theorem 1 Section 3.2.
  Agrees.
- van der Laan and Gruber (2010): `references.md` line 977 reads the IJB version (PMC2898626),
  with "Section 2.4 selects candidate depth", Theorem 2 collaborative consistency, Theorem 4, and
  Section 4.3 open over-selection. My read is of WP 246, where Section 2.4 is "Generalization" and
  Theorem 2 is in Section 3.2.1. The numbering differs between versions. I cite WP 246 locators
  only, and the session should not merge them into the IJB locators.

---

## F18. Selector-path C-TMLE inference

### 1. Claim and refusal

| sub-claim | what the package does | raising code | citation in message | pinning test |
| --- | --- | --- | --- | --- |
| F18(a) an interval at one **fixed declared** partial candidate (a `discrete` fit with one candidate that is not the full set), with finite-dimensional parametric outcome and treatment learners | status `working_mechanism_plugin`; `ci`, `pvalue`, `std_error` raise | `CTMLE._inference_status` keyed by `CTMLE_SELECTOR_STRATEGIES` (`estimators/ctmle.py:359`), record `NON_INFERENTIAL["working_mechanism_plugin"]` (`_inference_status.py:176-200`) | "F18 in docs/roadmap.md reopens this when it supplies the estimator's influence curve" (`_inference_status.py:185-186`), `reopened_by="F18"` (`:200`) | `tests/unit/test_ctmle.py::TestTheWorkingMechanismDiagnosticMissesTheExactVariance` (line 1490), `TestOnlyTheDeclaredFullCandidateIsAdmitted`, `tests/unit/test_inference_status_registry.py` |
| F18(b) an interval after the shipped data-adaptive stopping-index selection (greedy, ordered, discrete with more than one candidate) | same status | same | same | same, plus `tests/unit/test_selector_path_inference_reach.py` |

Verbatim status reason (`_inference_status.py:177-187`): "The greedy, ordered and discrete
collaborative paths report no confidence interval, no p-value and no standard error. The reported
curve is the ordinary efficient influence curve at the candidate the search stopped at, and no
result shows it is this estimator's influence curve when that working mechanism is not consistent
for the treatment law. [...] F18 in docs/roadmap.md reopens this when it supplies the estimator's
influence curve."

The point estimate and the path stand. This row is an inference stop only.

### 2. Sources read (load-bearing only, per addendum item 3)

- Ju, Benkeser and van der Laan, arXiv:1806.06784v3, Section 3.4, Theorem 1: "$\psi_n^* - \psi_0 =
  \frac{1}{n} \sum \{ D(O_i \mid \bar{Q}_0, \bar{G}(\bar{Q}_0), Q_0) - D_r(O_i \mid \bar{Q}_0,
  \bar{G}_{r,0}) \} + o_p(n^{-1/2})$". OHAL "is estimating $\bar{G}(\bar{Q}_0)$ rather than
  $\bar{G}_0$", consistent for a limit that "may or may not equal the true propensity score".
  Section 3.1: "The penalty parameter $\lambda$ is selected via cross-validation." Section 3.4:
  "We say partially cross-validated since observation i was used to select the lasso tuning
  parameter." Reading: a propensity with an inconsistent limit adds the first-order term $D_r$.
  The selection of $\lambda$ is absorbed into the HAL rate conditions A2-A6, with a fixed limit
  $\bar G(\bar Q_0)$. It is a different construction from a covariate-subset stopping index.
- ADML, arXiv:2307.12544v2, Section 2.2: the framework assumes "an unknown, fixed submodel
  $\mathcal{M}_0 \subseteq \mathcal{M}$ such that $\mathcal{M}_n$ approximates $\mathcal{M}_0$",
  and for sieve selection the oracle limit is usable "provided this limit exists and is
  nonrandom." Section 5.1, C4 "Negligible model approximation error". Section 1.1 lists
  "collaborative targeted learning (Laan and Gruber, 2010; Benkeser et al., 2020)" among the
  unified methods. The procedures it works out are the lasso, adaptive lasso, SCAD, CV over sieves
  and marginal screening. A greedy covariate path is not among them in the part read.
- van der Laan and Gruber, WP 246, Section 4: the asymptotic-linearity assumptions start from
  "the selected censoring mechanism estimator gn = gnδn converges to a fixed g0δ0". The selector
  is assumed to stabilize; it is not proved for a stopping index.

### 3. Route analysis

**F18(a), fixed declared candidate, parametric learners.** With one declared candidate $S$, the
fit selects nothing. With an unpenalized GLM outcome model (coefficient $\beta$) and an unpenalized
logistic treatment model on $W_S$ (coefficient $\alpha$), the TMLE is a finite-dimensional
M-estimator: the outcome score, the treatment score, the fluctuation score for $\epsilon$, and the
plug-in equation for $\psi$. All four are smooth in finitely many parameters.

| step | standard-step row | what it carries |
| --- | --- | --- |
| stack $(\beta, \alpha, \epsilon, \psi)$ scores | a stacked estimating equation (Saul and Hudgens 2020) | the sandwich curve $D^*(Q^*, g_S) + c_Q^\top \mathrm{IF}_\beta + c_g^\top \mathrm{IF}_\alpha$ at the limits, valid whether or not $g_S$ is consistent for $g_0$ |
| arms, contrasts | an indicator reduction, a fixed-dimension stack, linearity, the delta method | `ey`, `ate`, `rr`, `or` |

$c_Q = E[(1 - g_0/g_S)\,\partial \bar Q/\partial\beta]$ is linear in $g_0$, so
$P_n[(1 - A/g_S)\,\partial \bar Q_{\hat\beta}/\partial\beta]$ estimates it without a model for
$g_0$. The shipped witness (`make_instrument(n=2000, seed=44)`: curve 0.0441 against a sampling SD
0.0538, ratio 0.844, coverage 0.92) is exactly the omitted $c_Q^\top\mathrm{IF}_\beta$ of
least-squares $\bar Q$ with an intercept-only $g$. Comparator for part of the evidence: R
`ctmle` 0.1.2 `calc_varIC(..., ICg = TRUE)` covers the $c_g$ term only
(`logistic_plugin`, `collaborative-tmle.md`). The $c_Q$ term needs an independent check.

Objection search: none found. The rule's burden applies, so the part qualifies. It is narrow: a
flexible learner breaks the stacked-equation step (no finite-dimensional score), and with $g_S$
inconsistent and a nonparametric $\bar Q$ the remainder $P_0[(1-g_0/g_S)(\bar Q_n - \bar Q_0)]$ is
of the order of the outcome learner's $L_2$ rate, slower than $n^{-1/2}$. Ju et al. (2020) handle
that case with a different construction ($D_r$ with HAL), not the shipped curve.

**F18(b), selection.** The failed condition is "no new fundamental argument". The Eligibility
failing-examples table names it: "inference after a data-adaptive selection step [...] no
established argument carries the selection". The kind is **adaptive-optimum inference**. Route
status:

- uniform expansion over candidates: needs the same deterministic curve for every candidate. Under
  F18(a) each candidate has a different curve ($c_Q$ depends on $g_S$), so the expansion is not
  uniform in general.
- ADML: needs a fixed nonrandom oracle submodel and C4. Not shown for one global depth chosen from
  nested targeted-loss folds (Section 2.2 quote above).
- van der Laan and Gruber WP 246 Section 4 assumes the selected mechanism converges to a fixed
  limit.
- no 2023-2026 source found (search log items 1 and 4).

### 4. Verdict

- F18(a): **move: natural extension**, with a comparison covering part of the evidence (R `ctmle`
  `calc_varIC` ICg term covers $c_g^\top\mathrm{IF}_\alpha$; the $c_Q$ term and the stack need
  independent checks). Confidence medium-high.
- F18(b): **keep: new argument needed** (adaptive-optimum inference). Confidence high.

### 5. Action

Proposed main-roadmap row (new id), "Fixed-candidate C-TMLE interval with parametric nuisances",
milestone B3 or after beta (owner's call), readiness **natural extension**.

- Target: `ey`, `ate`, `rr`, `or` of a `CTMLE(strategy="discrete")` fit with exactly one declared
  candidate $S$ that is not the full set; binary or categorical treatment; in sample; complete
  outcomes; unweighted or fixed weights.
- Assumptions: identification of the usual arm means; unpenalized GLM outcome model and
  unpenalized logistic or multinomial treatment model on $W_S$ (the X26 precedent: the condition
  is read off the fit's own learners); a nonsingular stacked Jacobian; positivity of $g_S$ inside
  `g_bounds`. Consistency of $\psi$ needs $\bar Q$ correct or $g_S = g_0$.
- Estimating equations: the four stacked scores above. Curve: $D^* + \hat c_Q^\top\mathrm{IF}_\beta
  + \hat c_g^\top\mathrm{IF}_\alpha$, with each $\hat c$ a sample mean that reads $A$, not $g_0$.
- Evidence: a nonzero witness where $c_Q \ne 0$ (the `make_instrument` law); a mutation control
  that drops each term; exact agreement with a numerical-derivative sandwich; a registered
  coverage study with misspecified-$g_S$ and misspecified-$\bar Q$ cells.
- Inherited conditions: the M-estimation regularity of the stack; the Theorem of the ordinary
  TMLE when $S$ is the full set (part (j) stays as is).
- Refusal change: none until the row ships. The status reason keeps citing F18 for selection.

Rescoped grid text for F18:

- missing result: "an influence function and covariance after the shipped data-adaptive
  stopping-index selection; a fixed-candidate curve for a flexible outcome or treatment learner"
- current boundary: unchanged, plus "a one-candidate `discrete` fit with parametric learners moves
  to <new row>".
- kind: adaptive-optimum inference.

Coupling (addendum item 2): F18 is a red-cell owner id (`tests/studies/evidence/red_cells.py`
lines 67-72 anchor map "F18": "f18-selector-path-c-tmle-inference", owner entry at line 142;
`docs/technical-reference/method-evidence/red-cells.md`), `reopened_by="F18"`
(`_inference_status.py:200`), and `inference.md` line 104. F18 stays, so the id, the heading
"F18. Selector-path C-TMLE inference" and its anchor must stay stable. Also fix the ADML arXiv id
in the F18 sources table. RM43 adds no status: the moved row would later reuse the ordinary
`influence_curve` status for its admitted cell through a key, as part (j) does.

---

## F19. Outcome-adaptive C-TMLE generated-design inference

### 1. Claim and refusal

| sub-claim | refusal | pinning test |
| --- | --- | --- |
| F19(a) per-arm design interval with a finite-dimensional parametric outcome model (unpenalized GLM), in sample, complete data, any arm count, fixed weights, strata | status `generated_design_plugin` (`_inference_status.py:201-231`, `reopened_by="F19"`), flag `OAT_PER_ARM_INFERENTIAL = False` (`estimators/ctmle.py:354`) | `tests/unit/test_outcome_adaptive_status.py`, `test_outcome_adaptive_per_arm.py`, `test_ctmle_oat_per_arm_study_design.py`, `tests/diagnostics/x17_generated_design/` |
| F19(b) per-arm design interval with a flexible outcome learner | same | same |
| F19(c) shared multinomial design interval | same | `test_outcome_adaptive_status.py` |
| F19(d) per-arm interval with missing outcome or missing treatment (composite factors on $q_a$) | same | `test_outcome_adaptive_per_arm_extensions.py` |
| F19(e) cross-fitted interval (either design) | same | same |
| F19(f) locally uniform coverage | not claimed anywhere | none |

Verbatim reason (`_inference_status.py:209-218`, excerpt): "That theorem needs its condition (v)
(preprint Appendix F, the remainder R24), which fails for an estimated outcome regression, so the
reported curve omits a first-order generated-design term. [...] F19 in docs/roadmap.md tracks the
generated-design term of both designs."

### 2. Sources read

- Benkeser, Cai and van der Laan, arXiv:1901.05056v1. Theorem 1 (Section 3): influence function
  "$D^*(O_i \mid \bar Q_0, Q_{0,W}, \bar G_0(\cdot \mid \bar Q_0))$" with
  "$\bar G_0(w \mid \bar Q_0) := \mathrm{pr}_{P_0}[A = 1 \mid \bar Q_0(W) = \bar Q_0(w)]$".
  Appendix F (v): "$\bar{G}_0(\cdot \mid \bar{Q}_n, \bar{Q}_0)$ is differentiable in $\bar{Q}_0$
  and" a bounded derivative; the proof: "For $R_{24,n}$, assumption (v) allows us to apply Lemma
  1." Section 4.1: "the estimated standard errors of CTMLE had poor performance, often
  underestimating the true variability of the estimator." Section 6: "because the proposed CTMLE
  is an irregular estimator, it may perform poorly for certain data generating distributions."
  Section 3: "at any fixed data distribution in M, this CTMLE will be asymptotically more efficient
  than the standard TMLE" (pointwise). Appendix D: "Here we propose a TMLE that can be used to
  directly estimate the ATE" and the CV-CTMLE outline; no theorem.
- Ju et al. (2020), as under F18: the $D_r$ correction uses reduced regressions over $\bar Q_0$,
  $\bar G_{r,1,0} = \mathrm{pr}(A=1\mid\bar Q_0)$ and
  $\bar G_{r,2,0} = E[\{A-\bar G(\bar Q_0)\}/\bar G(\bar Q_0)\mid\bar Q_0]$. When the propensity
  limit is itself $\mathrm{pr}(A=1\mid\bar Q_0)$, as in the per-arm design, $\bar G_{r,2,0}$ is
  identically zero, so this construction does not supply the generated-design term. (Medium
  confidence on the placement of the ratio in $D_r$; the tool text renders it as
  $A\,\bar G_{r,1}/\bar G_{r,2}\{Y-\bar Q\}$.)

### 3. Route analysis

**A derivation the roadmap misses.** The roadmap and `collaborative-tmle.md` ("The applied
revert") say the term $c^\top\mathrm{IF}_\beta$ "needs the full mechanism $g_0$, which the design
exists to avoid". That holds for the coefficient as written,
$c = E[(1 - g_0/G)\,\partial\bar Q/\partial\beta]$, but $c$ is linear in $g_0$. By iterated
expectation $E[1\{A=a\}h(W)] = E[g_0(a\mid W)h(W)]$, so

$$c_a = E\big[(1 - 1\{A=a\}/G_a(\bar Q_0(a,W)))\,\partial\bar Q_\beta(a,W)/\partial\beta\big],$$

which $P_n[(1 - 1\{A=a\}/G_{n,a})\,\partial\bar Q_{\hat\beta}/\partial\beta]$ estimates with no
model for $g_0$. It divides by $G_{n,a}$ only, which `g_bounds` already bounds. The x17 diagnostic
(`tests/diagnostics/x17_generated_design/run.py:91`, `c = np.mean(gradient * (1.0 - g0[:, j] /
g[:, j])[:, None], axis=0)`) uses the true $g_0$ only as a check. Its reading is the nonzero
witness: ratio 0.876 to 1.034 at $n$ = 1,500, 0.831 to 0.983 at $n$ = 6,000.

Why the term is complete for a parametric outcome model. Write $G_{\bar Q}$ for
$P(A=a\mid\bar Q(a,W))$. The remainder is $P_0[(1-g_0/G_n)(Q^*_n-\bar Q_0)]$. The update
$Q^*_n - \bar Q_n$ is a function of $\bar Q_n(a,W)$ (the measurability step in
`collaborative-tmle.md`), so against $G_{\bar Q_n}$ its term is exactly zero. What remains is
$P_0[(1-g_0/G_{\bar Q_n})(\bar Q_n-\bar Q_0)] = c^\top(\hat\beta-\beta_0) + O_P(\lVert\hat\beta-
\beta_0\rVert^2)$, provided $\beta\mapsto G_{\bar Q_\beta}$ has a bounded derivative near
$\beta_0$. That smoothness condition replaces condition (v). Condition (v) conditions on both
$\bar Q_n$ and $\bar Q_0$, which is what makes its derivative grow; the decomposition above never
conditions on both.

| step | standard-step row |
| --- | --- |
| Theorem 1's own expansion (Appendix F) with $R_{24}$ computed instead of bounded | the base result's own argument |
| the outcome-model score stacked with the per-arm targeting and plug-in equations | a stacked estimating equation (Saul and Hudgens 2020) |
| $K$ arms, one shared $\hat\beta$ | an indicator reduction per arm, a fixed-dimension stack; the joint covariance from the stacked curves, each with its $c_a^\top\mathrm{IF}_\beta$ |
| contrasts, `par`, `paf` | linearity, the delta method |
| strata | a finite partition |
| fixed weights | the chain rule with a known weight (the weight-tilted law, as part (k) already uses) |

Objection search: the source's warnings (Section 4.1, Section 6) concern the curve without the
term, which the x17 witness reproduces and the term repairs. Irregularity (Section 6) is an
objection to a **uniform** claim, not to a pointwise interval. The moved row must state a
pointwise claim only. Inherited from Theorem 1: (i) the curve equation solved; (iii) a treatment
learner consistent for $P(A=a\mid\bar Q_n(a,W))$ at $o_P(n^{-1/4})$, because with a root-$n$
$\bar Q$ a misspecified design learner makes $R_{23}$ first order; (iv) Donsker in sample; (vi).

**F19(b), flexible outcome learner.** The term $P_0[(1-g_0/G)(\bar Q_n-\bar Q_0)]$ is a linear
functional of the regression error. Its Riesz representer in the regression model is
$1\{A=a\}(1/g_0 - 1/G)$, so any debiasing reintroduces $1/g_0$, which the design exists to avoid;
and without debiasing the term is of the learner's $L_2$ rate. No standard step carries it. Kind:
**asymptotic** (a limit law for an irregular estimator with a nonparametric generated regressor).
Recorded objection: Benkeser, Cai and van der Laan (2020), Section 4.1 and Section 6 quotes above.
Keep.

**F19(c), shared design.** The decomposition above transfers formally to a vector design
$P(A=a\mid(\bar Q(b,W))_b)$, but no standard step replaces Theorem 1's scalar design by a
$K$-vector design learned by one multinomial fit, and conditions (iii) and (vi) for that fit are
unstated anywhere read. Kind: regularity. Keep. A shared-design interval with a parametric outcome
model is a candidate for a later review once the per-arm row ships.

**F19(d), composite factors on $q_a$.** The same decomposition applies to $C_a$ with the factor
product on $q_a$ (indicator reduction), so with a parametric outcome model it follows the F19(a)
steps. It is in-sample only. I fold it into the moved row as a second cell that needs its own
witness and registered cell. Medium-low confidence.

**F19(e), cross-fitted.** Appendix D outlines a proof and states no theorem; each fold has its own
$\hat\beta_v$, so the term becomes a fold sum whose cross-fitting argument is not written. Keep.
Kind: asymptotic.

**F19(f), uniformity.** Keep as an unmade claim. Kind: asymptotic (local uniformity of a
superefficient estimator). Benkeser, Cai and van der Laan (2020), Section 6, records it.

### 4. Verdict

| sub-claim | verdict | confidence |
| --- | --- | --- |
| F19(a) per-arm, parametric outcome, in sample, pointwise | move: natural extension, with a comparison covering part (R `drtmle` 1.1.2 `adapt_g = TRUE` matches the uncorrected curve to `1e-8`; the added term needs independent checks) | medium |
| F19(b) per-arm, flexible learner | keep: new argument needed (asymptotic) | high |
| F19(c) shared design | keep: new argument needed (regularity) | medium |
| F19(d) per-arm composite with parametric outcome | move with (a), as its own cell | medium-low |
| F19(e) cross-fitted | keep (asymptotic) | medium |
| F19(f) uniform coverage | keep (asymptotic) | high |

### 5. Action

Proposed row, "Per-arm outcome-adaptive C-TMLE interval with a parametric outcome model",
milestone B3 (or after beta), readiness **natural extension**.

- Target: `ey`, `ey1`, `ey0`, `ate`, `rr`, `or`, `ey_obs`, `par`, `paf` of
  `CTMLE(strategy="oat", oat_design="per_arm")`, in sample.
- Assumptions: the Theorem 1 conditions (i), (iii), (iv), (vi); an unpenalized GLM outcome model
  that is correctly specified (the per-arm point needs a consistent $\bar Q$); the bounded
  $\beta$-derivative of $P(A=a\mid\bar Q_\beta(a,W))$; positivity of the projection inside
  `g_bounds`; iid rows or fixed weights; a fixed number of strata.
- Curve: Theorem 1's curve plus $\hat c_a^\top\mathrm{IF}_\beta$ with $\hat c_a$ the $A$-based sample
  mean above; joint covariance from the stacked curves.
- Evidence: the x17 witness rerun with $\hat c$ (no true $g_0$); a mutation that drops the term
  and one that uses $g_0$ in place of $1\{A=a\}$ (they must agree in expectation); a re-declared
  `ctmle-oat-per-arm` with the parametric learner cells; the revert flag becomes a key on the
  learner, not a global `True`.
- Claim: pointwise. No uniform claim, which the row states.
- Refusal change: none in RM43. When it ships, the status reason for the admitted cells changes
  through `per_arm_design_admits`; the rest keep `generated_design_plugin` citing F19.

Also correct the sentence in roadmap F19 and `collaborative-tmle.md` "The term needs $g_0$, which
the design exists to avoid" to "the coefficient reads $g_0$ only linearly, so a sample mean over
$A$ estimates it; a flexible outcome learner remains open".

Rescoped F19 grid text: missing result "the generated-design term for a flexible outcome learner,
the shared multinomial design, the cross-fitted construction, and local uniformity"; current
boundary unchanged except "a per-arm in-sample fit with an unpenalized GLM outcome model moves to
<new row>". Kind: asymptotic (with regularity for the shared design).

Coupling: F19 is a red-cell owner (`red_cells.py` lines 67-72 anchor
"f19-outcome-adaptive-c-tmle-generated-design-inference", owner entry line 161;
`red-cells.md`), `reopened_by="F19"` (`_inference_status.py:231`), `inference.md` line 105,
`methods.py:814,834`, `composite.py:485` ("(roadmap F19)"). F19 stays: keep the id, heading and
anchor stable. The red truth rows and ladder rungs of `ctmle-oat-per-arm-strata-missing` stay
owned by F19 until the new row re-declares them.

---

## F22. Grouped cross-fitting beyond point-treatment TMLE (C-TMLE with `id=`)

### 1. Claim and refusal

| sub-claim | refusal |
| --- | --- |
| F22(a) a **point estimate** of a selector C-TMLE fit with `id=` (whole-cluster outer, selection and inner selection folds) | refused before any learner |
| F22(b) a **point estimate** of an outcome-adaptive fit (either design) with `id=` | refused |
| F22(c) an interval for any clustered C-TMLE fit | refused (and would be withheld by F18 or F19 anyway) |

Raising code: `CTMLE._resolve_estimands_for_data`, `estimators/ctmle.py:1830-1847`. Verbatim:
"C-TMLE has no clustered result. {reason}; docs/roadmap.md F22 tracks this stop. Drop id= from fit
(PointTreatment(cluster=None)), or use the ordinary TMLE (TMLE, or TMLEMethod), which has a
clustered result." Reasons: selector "The search draws selection folds and, inside each of them,
nested folds, and no reviewed result covers a grouped draw of those splits or the cluster-robust
variance of the candidate the search then stops at"; oat "No reviewed result covers clustered
inference for the outcome-adaptive mechanism". The study route repeats it without the F22 id:
`study.py:3218` ("C-TMLE has no clustered result: the search draws selection and nested folds of
its own, and no reviewed result covers a grouped draw of them"). Tests:
`tests/unit/test_fold_policy_rules.py:671` (`test_clusters_are_refused_before_a_learner_runs`)
and `test_oat_cluster_refusal_names_its_own_missing_result`; `_capability_sweep_support.py:1170`.

### 2. Sources read

No clustered C-TMLE source exists in the search log (items 3 and 4). The decisive reads are the
iid bases: van der Laan and Gruber WP 246 (the template's selection by "Likelihood based
cross-validation", Section 2.6) and the per-arm point contract
(`collaborative-tmle.md`, "what the point claims": $R_2 \to 0$ by Cauchy-Schwarz, Glivenko-Cantelli
or cross-fitted empirical term). The cluster-as-unit step is in the standard-step table and
already ships for TMLE, DR-TMLE and LTMLE (`natural-extension-verdicts.md` parts (f), (g)).

### 3. Route analysis

A point estimate is a different claim from an interval. The refusal message speaks of inference
("cluster-robust variance", "clustered inference"), but it also stops the point.

| step for F22(a)/(b) | standard-step row |
| --- | --- |
| clusters as the sampling units; whole-cluster folds at the outer, selection and inner selection layers; the selection loss summed within a cluster | a cluster as the unit |
| the iid point claim of each strategy (collaborative consistency for the selector; the per-arm $R_2$ argument; the shared-design point) applied to the clusters | the base's own argument |

Conditions: independent clusters, bounded cluster size, no interference, enough clusters per
selection fold (the training complement must hold every arm). No objection found. F22(c) is not
separable from F18/F19: an interval needs the iid result first. The one exception is a cell that
those rows move: the F18(a) fixed-candidate stack and the F19(a) parametric per-arm curve each
extend to clusters by the same step, with cluster-summed curves and the F28 finite-sample rules.

### 4. Verdict

| sub-claim | verdict | confidence |
| --- | --- | --- |
| F22(a) selector point with `id=` | move: natural extension (point estimate only; status stays `working_mechanism_plugin`) | medium-high |
| F22(b) oat point with `id=` | move: natural extension (point only; `generated_design_plugin`) | medium-high |
| F22(c) clustered interval | keep: inherits F18(b)/F19(b,c) (adaptive-optimum inference / asymptotic); the cells moved under F18(a) and F19(a) carry to clusters in their own rows | high |

### 5. Action

Proposed row, "Clustered C-TMLE point estimates", milestone B2-B3, readiness **natural
extension**. Contract: whole-cluster folds at all three split layers (and the outer folds when
cross-fitted); cluster-summed selection loss; point estimate and path only, with the existing
non-inferential status and the `plugin_std_error` diagnostic computed from the cluster-summed
curve; few-cluster rule for the diagnostic as `few_cluster_plugin` already words it. Evidence: an
exact-law witness that each split layer keeps clusters whole (a mutation that splits a cluster
must fail), a cluster-size-invariance check, and a registered point-bias study at 20 to 100
clusters. Refusal change: the message keeps "C-TMLE has no clustered *interval* result" and cites
F22 (kept for intervals) and the new row; `study.py:3218` gets the same text.

Rescoped F22 grid text: missing result "a clustered interval for the C-TMLE selector and
outcome-adaptive designs, which first needs the iid results of F18 and F19"; current boundary
"C-TMLE refuses `id=` (point estimates move to <new row>)". Kind: adaptive-optimum inference
(inherited). Coupling: F22 has no status and no red-cell owner entry; the anchor
`f22-grouped-cross-fitting-beyond-point-treatment-tmle` is cited by the message text only.

---

## F5. Other refused C-TMLE and DR-TMLE compositions

### 1. Claims, refusals, tests

The selector strategies' and shared design's intervals are F18/F19 stops, so every C-TMLE
sub-claim here is a **point-estimate** claim. The DR-TMLE sub-claims are point and interval
claims.

| id | sub-claim | raising code (`file:line`) and verbatim start | roadmap id in message | pinning test |
| --- | --- | --- | --- | --- |
| C1 | C-TMLE (all strategies) ATT, ATC | `ctmle.py:1872` "CTMLE does not support estimand(s) {conditional}: the ATT and ATC clever covariates condition on a random event, so a single collaboratively selected treatment model cannot serve them alongside the ATE." | none | `test_refusals_before_the_nuisance_fit.py` "CTMLE att" |
| C2 | selector and shared: `ey_obs`, PAR, PAF with missing outcomes (in sample and cross-fitted), and cross-fitted arm-indexed missing outcomes | `tmle.py:2187-2199` "NaturalCourseMean, PAR and PAF with missing outcomes currently support ordinary TMLE and, for point estimates, the per-arm outcome-adaptive CTMLE [...] the C-TMLE selector strategies, the shared outcome-adaptive design and DR-TMLE need separate targeting and inference results"; `tmle.py:2050-2056` "the selector strategies and the shared outcome-adaptive design [...] have no audited selection and inference result with cross-fitted arm-indexed missing outcomes"; selector criterion `ctmle.py:1888` "ey_obs, par and paf involve the observed law and require a separate collaborative derivation" | none | `test_natural_course_boundary.py` (`VARIANT_REASON`), `test_outcome_adaptive_per_arm_extensions.py:1136`, `test_refusals_before_the_nuisance_fit.py` "CTMLE no selector criterion" |
| C3 | regimes (`interventions=` with `Static`, known `Rule`, known `Stochastic`) on any CTMLE | no dedicated refusal. Probe: default estimands meet C1's ATT/ATC message; `estimands=("ey_regime",)` meets "estimand(s) ['ey_regime'] do not belong to a fit without interventions=" (a `ValueError` from `ctmle.py:1869` `resolve_estimands` called without the axis) | none | none for the regime itself |
| C4 | incremental | `ctmle.py:1823` "CTMLE and incremental= are not combined. [...] each candidate g defines a different parameter: Psi(delta) is built out of g." | none | "CTMLE incremental=" |
| C5 | shifts / modified policies (`policies=`) on a discrete treatment | probe: `CTMLE(policies=[Shift(1.0, cap=None)])` on binary `A` raises `ctmle.py:492` "CTMLE strategies require a discrete treatment." (wrong reason: the treatment is discrete) | none | `test_summary_and_message_accuracy.py:327-328` (continuous only) |
| C6 | MSMs over discrete arms | probe: default estimands meet C1's message; `estimands=("msm",)` meets the axis `ValueError` as C3 | none | none |
| C7 | mediation / CDE (`intermediate=`) | `ctmle.py:1864` "CTMLE does not compose either collaborative strategy with an intermediate outcome." | none | "CTMLE intermediate=" |
| C8 | selector and shared: missing treatment | `composite.py:480-487` "The C-TMLE selector strategies have no collaborative score for the composite indicator (roadmap F5), and the shared outcome-adaptive design (oat_design='shared') has no composite construction (roadmap F19)." | F5, F19 | `test_refusals_before_the_nuisance_fit.py` `MISSING_TREATMENT_ROWS["ctmle"]` (line 688) |
| D1 | DRTMLE ATT, ATC | `drtmle.py:1203` "DRTMLE does not support estimand(s) {outside}: the reduced-dimension regressions are derived for the counterfactual means, and the ATT and ATC clever covariates are a propensity odds conditioning on a random event" | none | `test_refusals_before_the_nuisance_fit.py:186` |
| D2 | DRTMLE `interventions=` (Static, known Rule, known Stochastic) | `drtmle.py:752-760` "DRTMLE and {keyword}= are not combined. The reduced-dimension regressions are derived for counterfactual means under static treatment treatment; [...] no theorem read here says what its reductions would be." (note the doubled "treatment treatment") | none | "DRTMLE interventions=" |
| D3 | DRTMLE `policies=` | same site | none | probe only |
| D4 | DRTMLE `incremental=` | same site | none | probe only |
| D5 | DRTMLE `msm=` (discrete arms) | same site | none | "DRTMLE msm=" |
| D6 | DRTMLE `intermediate=` | `drtmle.py:1136` "DRTMLE and intermediate= are not combined. Equations (9) and (10) are stated without a controlled intermediate" | none | "DRTMLE intermediate=" |
| D7 | DRTMLE natural-course mean, PAR, PAF with missing outcomes | `tmle.py:2194-2199` (C2's message; `drtmle` path adds ". guard=() is the ordinary TMLE; use TMLE") | none | `test_natural_course_boundary.py` |
| D8 | DRTMLE composite with `evaluation=` | `drtmle.py:1185-1193` "the composite-indicator DR-TMLE for an observational missing outcome or treatment does not take these settings. The nested construction and the evaluation companion carry one fold-free treatment mechanism. The composite mechanism has up to three factors, and neither construction carries them." (`COMPOSITE_NESTED_REFUSAL`, `composite.py:84`) | none | "DRTMLE missing outcomes, three arms, observational, evaluation=" |
| D9 | DRTMLE composite with `reduced_crossfit="nested"` | same text, but **unreachable**: probe shows the cross-fit refusal at `drtmle.py:1172` ("the published missing-outcome DR-TMLE theorem uses Donsker conditions [...] pass cross_fit=False") or the F21 missing-treatment cross-fit refusal fires first, and nested needs `cross_fit=True` | none | none reaches it |
| D10 | omitted-variable bounds on DRTMLE | `omitted_variable.py:186` "the omitted-variable bound has no nu^2 estimate for a 'drtmle' fit. [...] No derivation registered here gives nu^2, or the bound's standard error, for an estimator that does not assume a consistent treatment mechanism." | none | `test_omitted_variable_refusals.py:334` |
| D11 | omitted-variable bounds on CTMLE | `omitted_variable.py:194` "the omitted-variable bound has no nu^2 estimate for a 'collaborative_tmle' fit. The working mechanism conditions on a function V of W [...]" | none | `test_omitted_variable_refusals.py:335` |
| D12 | DRTMLE, non-empty `guard`, varying weights declared estimated | status `estimated_weight_plugin` (`drtmle.py:563-595`, record `_inference_status.py:232-260`): "F5 in docs/roadmap.md reopens this when a paper supplies that contribution." `reopened_by="F5"` | F5 | `tests/unit/test_estimated_weight_status.py`, `test_composite_missing_data.py:1349`, `test_cluster_status.py:368` |

Observation: complete-data PAR on a selector `CTMLE` fits today (probe:
`CTMLE(estimands=("ate","par"))` returns a result). The study route refuses it:
`study.py:3197-3201` admits collaborative and DR-TMLE only for `{ate, ey, ey1, ey0, rr, or}` with
"no collaborative score is evidenced for this functional". The two entry points disagree. That is
an API inconsistency, not a theory gap, and RM43 should record it for the owning row.

### 2. Sources read

- Benkeser, Carone, van der Laan and Gilbert (2017), PMC5793673. Section 2.1: $O=(W,A,Y)$ where
  $A$ "is a binary treatment". Section 3.2, Theorem 1: "Suppose that either" [$\bar Q=\bar Q_0$ or
  $g=g_0$], then the estimator "is asymptotically linear with influence function" [the corrected
  curve]. Section 4: "This is relevant for future work to derive procedures for doubly robust
  inference on other parameters admitting doubly or multiply robust estimators." Introduction: the
  advance "is likely to be critical to any extension of the methods discussed here to the setting
  of treatments defined by multiple time-point interventions." No mention of missing data.
- van der Laan and Gruber, WP 246. Section 2.4 "Generalization": "No further structure is needed
  for the above template (such as dP = Q∗ g, or CAR-censored data structure)." Section 3.2.1,
  Theorem 2: "If Ψ(Q) = Ψ(Q0), then EP0D∗(Q, G0(Q)) = 0." The collaborative-consistency property
  is stated for a parameter that is a function of $Q$.
- Benkeser, Cai and van der Laan (2020), as under F19, for the shared and per-arm designs.
- arXiv:2411.02771v3, abstract only (no weight): calibrated DML keeps asymptotic normality for
  linear functionals when one of the regression or the Riesz representer is estimated well enough.
  It is a different estimator, so it is a candidate base for DR inference on other linear
  functionals, not for the DR-TMLE construction.
- Schnitzer et al. (2020), abstract only (no weight): longitudinal C-TMLE covariate selection
  "under a fixed exposure pattern".

### 3. Route analysis, by sub-claim

**C1 ATT/ATC (C-TMLE).** The template's collaborative consistency (WP 246, Theorem 2 quote)
needs $\Psi$ to be a function of $Q$. $\Psi_{ATT}$ reads the treated covariate law, so it reads
$g$. A working mechanism chosen by a $Q$-loss then changes the target's own weighting. No standard
step carries a $g$-dependent target through collaborative selection. Kind: identification (the
collaborative target is not the ATT when the selected $g$ is inconsistent). Keep.

**C2 natural course and PAR/PAF with missing outcomes (selector, shared).** The natural-course
mean is a binary-indicator mean with $\Delta$ as the treatment and $(A,W)$ as covariates. That is
an indicator reduction ("a composite indicator [...] when identification holds"), and WP 246
Section 2.4 states the template needs no further structure for a CAR-censored structure.
PAR and PAF then follow by a fixed-dimension stack with the shipped arm mean, linearity and the
delta method. All steps are standard for the **point estimate**. The per-arm design already ships
this reduction (part (o) step (j)). The selector needs a stated selection criterion for the
natural-course target (the targeted loss of $E[Y\mid\Delta=1,A,W]$, which the template defines);
that is a design statement in the contract, not a new argument. Cross-fitted arm-indexed missing
outcomes: the point claim is the same consistency argument with fold-trained nuisances. Move
(point only). Medium.

**C3 regimes (C-TMLE).** A known `Rule` is an indicator reduction to $1\{A=d(W)\}$; a known
`Stochastic` is a finite categorical sum with known weights $q(a\mid W)$. The regime mean is a
function of $Q$ and the law of $W$ only, so Theorem 2's hypothesis holds. Point estimate: move.
Medium. The current refusal is accidental and misleading (ATT/ATC or axis message); the moved row
should first add a named pre-fit refusal.

**C4 incremental, C5 shifts/MTPs (C-TMLE).** Both targets read $g$: the incremental target is
"built out of g" (the code's own sentence), and an MTP target is
$\int\bar Q(d(a,w),w)\,g(a\mid w)\,dP(w)$. The same Theorem 2 hypothesis fails. Keep. Kind:
identification. Recommend the C-TMLE target route stays "use TMLE". C5's refusal names the wrong
reason ("require a discrete treatment" on a binary treatment); fix the message (not a verdict).

**C6 MSMs over discrete arms (C-TMLE).** The coefficient is a fixed full-rank projection of the
arm means with known projection weights (and an empirical $M$ that reads only the law of $V$). It
is a function of $Q$ and $Q_W$. Standard steps: a fixed full-rank projection; with a baseline $V$,
linearity over finitely many known-weight arm means. Point: move. Medium-low (a selection
criterion for a vector projection must be declared).

**C7 mediation / CDE (C-TMLE).** A controlled direct effect with intermediate confounding needs a
sequential regression and two mechanisms. No standard step reduces it to one binary indicator, and
a joint collaborative path over two mechanisms is not in the table. Schnitzer et al. (2020) may be
an established method but was read at abstract level only. Keep, pending a **source audit** of
Schnitzer et al. (2020) that could convert it to an established method for the point estimate.
Confidence low.

**C8 missing treatment (selector, shared).** The composite indicator $C_a$ is an indicator
reduction; the target $E[Y(a)]$ is a function of $Q$. For the selector, the candidate path must be
a path of composite mechanisms (three fitted factors); WP 246 Section 2.4 admits any candidate
sequence. Point, in sample: move. Medium-low. The shared design part stays with F19 (its message
already cites F19).

**D1 ATT/ATC (DR-TMLE).** Benkeser et al. (2017) Section 4 records other parameters as future
work. The ATT counterfactual term $E[g(W)\bar Q(0,W)]/P(A=1)$ carries a law-dependent weight, so
"the chain rule with a known weight" does not apply, and no source gives the reduced regressions
and one-wrong remainder. Kind: asymptotic. Keep. Alternative: TMLE (and, as a candidate base for
a different estimator, calibrated DML for the ratio of linear functionals; abstract-only read).

**D2 regimes (DR-TMLE).** Known `Rule`: Theorem 1 applies as stated to
$O'=(W, 1\{A=d(W)\}, Y)$ (indicator reduction; identification $Y^d\perp A\mid W$ and positivity of
$P(A=d(W)\mid W)$). Known `Stochastic`: $\sum_a E[q(a\mid W)\bar Q(a,W)]$; each term is the arm
mean under the law tilted by the known weight $q(a\mid W)$, which is the shipped fixed-weight
DR-TMLE (`data/weighting.py`, "Under doubly-robust inference"; `test_remainder_drtmle.py` checks
the tilted expansion). Steps: indicator reduction, finite categorical sum, chain rule with a known
weight, fixed-dimension stack, linearity. Objection: none (Benkeser et al. 2017 is silent; the
code's "no theorem read here" is an absence, not an objection). Move. Medium-high for `Rule`,
medium for `Stochastic`.

**D3 policies/MTPs, D4 incremental (DR-TMLE).** Both targets read $g$ (density ratio $g^d/g$, or
an intervention law that depends on $g$, with the Kennedy mechanism term). No reduced regressions
are derived; the one-wrong remainder is a new argument. Kind: asymptotic. Keep.

**D5 MSMs (DR-TMLE, discrete arms).** Identity link: $\beta = M^{-1}r$ with
$r = \sum_a E[h(a,V)\phi(a,V)\bar Q(a,W)]$. Each component of $r$ is a difference of two arm means
under known nonnegative weight tilts ($k^+$ and $k^-$ parts of $h\phi$), $M$ is an empirical mean
of known functions of $V$. Steps: chain rule with a known weight, linearity, the delta method for
$M^{-1}$ (a fixed full-rank projection when $V$ is absent). A logit or log link adds a stacked
estimating equation in $\beta$ with nuisance-free terms. Move. Medium. Continuous doses keep their
separate refusal (`refuse_unsupported("continuous")`), which is not F5.

**D6 intermediate (DR-TMLE).** Benkeser et al. (2017), Introduction: extension to multiple
time-point interventions is future work. Kind: asymptotic. Keep.

**D7 DR-TMLE natural-course mean, PAR, PAF with missing outcomes.** The four-step route of the F5
contract. Judged against the rule:

| step | standard-step row |
| --- | --- |
| $E[Y] = E[E(Y\mid\Delta=1,A,W)]$ under $Y\perp\Delta\mid A,W$ and $P(\Delta=1\mid A,W)>0$; Theorem 1 applied as stated to $O'=((A,W),\Delta,\Delta Y)$ with binary "treatment" $\Delta$ | an indicator reduction (Theorem 1's $A$ is binary, Section 2.1; $(A,W)$ is a covariate vector) |
| PAR $= E[Y]-E[Y(a_0)]$ with the shipped composite arm mean on the same rows | a fixed-dimension stack, linearity |
| PAF | the delta method, with the denominator bounded away from zero |

Objection search: Benkeser et al. (2017) mention no missing data and no caveat; the composite
contract already applies the same theorem to an indicator of observation; Díaz and van der Laan
(2017)'s rejection of a composite concerns a randomized trial's known design (already recorded in
`dr-tmle/theorem.md`), which does not apply to an observational $\Delta$. Every step is standard
and no objection exists, so the extension qualifies. The stack's joint covariance needs both
curves to be asymptotically linear on the same rows, which holds in the cases of the
case table of `dr-tmle/theorem.md#the-conditioning-terms-are-linear-in-one-error` for each estimator. In sample only (Theorem 1's Donsker condition,
as for the composite). Comparator: `drtmle` 1.1.2 in the constant-treatment form covers
`ey_obs`, after the probe the contract names; PAR/PAF covariance needs independent checks.
**Move: natural extension.** Confidence high.

**D8 `evaluation=` on the composite.** `evaluation=` is a remainder diagnostic ("no. A remainder
diagnostic", `dr-tmle/index.md:179`), not an inference claim. Evaluating the composite mechanism on
companion rows is the product of the three factor predictions, the same indicator reduction the
fit uses. No statistical claim is added. **Move: no new theory** (API gap). Confidence medium-high.

**D9 `reduced_crossfit="nested"` on the composite.** Unreachable: the composite is in-sample only,
and nested needs cross-fitting. It is a dependency of the cross-fitted composite, which F21 holds
("A cross-fitted `DRTMLE` fit with `delta=`, and any cross-fitted fit with a missing treatment,
stay refused"). Not an F5 verdict: re-home the clause to F21 and drop it from F5 text. The
`COMPOSITE_NESTED_REFUSAL` constant should lose its nested clause once D8 moves.

**D10/D11 omitted-variable bounds on DR-TMLE and C-TMLE.** The bound of Chernozhukov et al. (2026)
concerns the estimand, not the estimator: its components $\sigma^2$ and $\nu^2$ are features of
the law. A plug-in bound needs consistent $\sigma^2$ and $\nu^2$ estimates whatever estimator
produced $\hat\psi$; the continuous mapping theorem carries the plug-in. On DR-TMLE the fit's own
mechanism is a full-covariate fit, so the bound is the TMLE plug-in bound around the DR-TMLE point
**under the added condition that the mechanism is consistent**, the condition DR-TMLE was chosen
to relax. The refusal's sentence ("too narrow [...] where the fitted mechanism is wrong") states
that condition, not a theory gap. On C-TMLE the fit holds no full-covariate mechanism, so it needs a
separately fitted one; the same continuous-mapping step applies. Neither is a new argument. Both
are of limited value. Verdict: **move: natural extension, plug-in bound only**, with the
consistent-mechanism condition stated on the result and the limits left to F26/X26. Confidence
medium for D10, low for D11 (the owner may prefer to keep the refusal as a deliberate scope
choice; that would be a product decision, and the message should then stop calling it a missing
derivation).

**D12 estimated weights with a guard.** The package's ordinary reading (`data/weighting.py:72-76`)
is that the reported variance is that of an efficient estimator "in the model where the rows are
i.i.d. draws of $(O_i, w_i)$ and $w_i$ is observed rather than estimated." Under that same reading,
an estimated weight is treated as an observed row attribute, and Theorem 1 under the tilted law is
the shipped fixed-weight DR-TMLE: the reduced regressions are nuisances of $P_w$ exactly as $D^*$'s
nuisances are. The asymmetry the docstring draws ("an argument about $D^*$, and not about $Q_r$,
$g_{r,1}$ and $g_{r,2}$") has no source behind it: the conditional reading either covers both
curves or neither. Step: the chain rule with a known weight, under the conditional reading.
**Move: natural extension** (conditional on the realized weights, the same claim TMLE makes).
The unconditional first-stage contribution of a weight model is unclaimed for every estimator; it
is not an F5 matter. Confidence medium.

### 4. Verdicts

See the summary table. In short: move C2, C3, C6, C8 (point estimates), D2, D5, D7, D8, D10,
D11, D12; keep C1, C4, C5, C7, D1, D3, D4, D6; re-home D9 to F21.

### 5. Actions

**New row A, "DR-TMLE natural-course mean, PAR and PAF with missing outcomes"** (B2, natural
extension). The F5 four-step contract is already written and correct; move it as is. Add to the
contract: in sample only; the case-table reading for each one-wrong cell; PAF denominator bound;
nonzero witnesses for $D^*_Q$ and $D^*_g$ at a law where each conditioning term is nonzero; the
`drtmle` constant-treatment probe; a registered study with one-wrong and both-wrong cells.
Inherited: Theorem 1's conditions on $O'$; composite conditions (a)/(b) for the arm term.
Refusal change: the `tmle.py:2196-2199` reason drops "and DR-TMLE" and cites row A.

**New row B, "DR-TMLE regimes and MSM projections"** (B3, natural extension). Target: regime
means and contrasts for `Static`, known `Rule`, known `Stochastic`; MSM coefficients over discrete
arms with known projection weights, identity link first. Construction: one DR-TMLE per indicator
or per weight tilt, stacked. Evidence: a nonzero witness per reduction (a rule that differs from
every static arm; a non-degenerate stochastic density; an MSM with $V$); exact identity against the
arm fit for `Static` and the saturated MSM; a registered one-wrong coverage study. Refusal change:
`drtmle.py:752-760` splits: `interventions=` and `msm=` cite row B until it ships;
`policies=` and `incremental=` keep refusing and cite F5. Fix "treatment treatment".

**New row C, "C-TMLE point estimates for Q-only targets"** (B3, natural extension, point
estimates only). Covers C2 (natural course, PAR, PAF with missing outcomes; cross-fitted
arm-indexed missing outcomes), C3 (regimes), C6 (discrete-arm MSMs), C8 (selector missing
treatment, in sample). Every fit keeps `working_mechanism_plugin` or `generated_design_plugin`;
no interval. Contract states the selection criterion for each target, the indicator reduction or
finite categorical sum, and the shared design's exclusion where F19 owns it. Evidence: exact-law
point recovery with the oracle $\bar Q$; a forced-selection control per target; a registered
point-bias study. Refusal change: C3 and C6 first get named pre-fit refusals (today they meet the
ATT/ATC or axis messages), citing row C; `composite.py:483` replaces "(roadmap F5)" with row C.

**New row D, "Diagnostics and plug-in bounds on DR-TMLE and C-TMLE fits"** (B4, no new theory /
natural extension). D8 `evaluation=` on the composite (no new theory); D10/D11 plug-in
omitted-variable bounds with the consistent-mechanism condition stated, limits excluded. Refusal
change: `COMPOSITE_NESTED_REFUSAL` loses `evaluation=`; `_DRTMLE_BOUND_REFUSAL` and
`_CTMLE_BOUND_REFUSAL` cite row D until it ships.

**New row E, "DR-TMLE interval with estimated weights, conditional reading"** (B3, natural
extension). Contract: the claim conditions on the realized weights, as TMLE's does; the curve is
the fixed-weight Theorem 1 curve; no first-stage term is claimed. Evidence: the RM20 probe frame of
`test_estimated_weight_status.py` with a coverage cell under a weight model that is fitted on the
sample. Coupling: `reopened_by="F5"` (`_inference_status.py:260`), `inference.md:106`,
`scope-and-refusals.md:72`, `dr-tmle/supported-estimands.md:217`, `data/weighting.py:129`,
`drtmle.py:517` all cite F5 for this status. RM43 changes the citation to row E and changes no
status (RM42 owns statuses; the status stays until row E ships). The per-arm C-TMLE half of that
status record is subsumed by `generated_design_plugin` and stays with F19.

**Kept F5, rescoped grid text.**

- missing result: "collaborative consistency for targets that read the treatment law (ATT, ATC,
  incremental, modified policies); a two-mechanism collaborative path for controlled direct
  effects; reduced regressions and a one-wrong remainder for DR-TMLE ATT, ATC, modified policies,
  incremental interventions and controlled direct effects".
- current boundary: "named pre-fit refusals for those compositions; the moved compositions are in
  rows A to E".
- kind: identification (C-TMLE targets that read $g$); asymptotic (DR-TMLE one-wrong remainders).

Coupling for F5: F5 is cited in `_inference_status.py` (`reopened_by`), `inference.md:106`,
`composite.py:484`, `data/weighting.py:129`, `drtmle.py:517`, `test_refusals_before_the_nuisance_fit.py:688`
(asserts "roadmap F5"), `test_estimated_weight_status.py` docstring, and
`natural-extension-verdicts.md` part (e). Keep the F5 id and anchor
`f5-other-refused-c-tmle-and-dr-tmle-compositions` for the kept part. Each changed message needs a
pre-fit test that pins the new citation (RM43 acceptance), and the test at line 688 changes with
`composite.py:484`.

---

## Summary table

| row | sub-claim | verdict | confidence | deciding source |
| --- | --- | --- | --- | --- |
| F18 | (a) one declared partial candidate, parametric learners | move: natural extension, partial comparator (R `ctmle` ICg term) | medium-high | Saul and Hudgens stacked-equation step; the shipped `make_instrument` witness |
| F18 | (b) inference after stopping-index selection | keep: adaptive-optimum inference | high | ADML arXiv:2307.12544v2 Section 2.2 (fixed oracle model needed); Eligibility failing example |
| F19 | (a) per-arm, parametric outcome, in sample, pointwise | move: natural extension, partial comparator (`drtmle` `adapt_g`) | medium | Benkeser, Cai and van der Laan arXiv:1901.05056v1 Appendix F expansion; $c$ linear in $g_0$ |
| F19 | (b) per-arm, flexible outcome learner | keep: asymptotic | high | same, Sections 4.1 and 6 |
| F19 | (c) shared multinomial design | keep: regularity | medium | same, Theorem 1 is scalar |
| F19 | (d) per-arm composite cells, parametric outcome | move with (a) | medium-low | same, plus the indicator reduction |
| F19 | (e) cross-fitted | keep: asymptotic | medium | same, Appendix D outline only |
| F19 | (f) local uniformity | keep: asymptotic | high | same, Section 6 ("irregular estimator") |
| F22 | (a) selector point with `id=` | move: natural extension (point only) | medium-high | cluster-as-unit step; WP 246 Section 2.6 |
| F22 | (b) oat point with `id=` | move: natural extension (point only) | medium-high | cluster-as-unit step; per-arm point contract |
| F22 | (c) clustered interval | keep (inherits F18(b), F19(b,c)) | high | F18/F19 |
| F5 | C1 C-TMLE ATT/ATC | keep: identification | medium | van der Laan and Gruber WP 246 Theorem 2 (target a function of $Q$) |
| F5 | C2 C-TMLE natural course, PAR, PAF with missing outcomes (point) | move: natural extension | medium | WP 246 Section 2.4; indicator reduction |
| F5 | C3 C-TMLE regimes (point) | move: natural extension | medium | WP 246 Theorem 2; indicator reduction |
| F5 | C4 C-TMLE incremental | keep: identification | high | the target is built from $g$ (WP 246 Theorem 2 hypothesis fails) |
| F5 | C5 C-TMLE modified policies | keep: identification | medium-high | same |
| F5 | C6 C-TMLE discrete-arm MSMs (point) | move: natural extension | medium-low | fixed full-rank projection |
| F5 | C7 C-TMLE controlled direct effect | keep, pending source audit of Schnitzer et al. (2020) | low | abstract only |
| F5 | C8 C-TMLE selector missing treatment (point, in sample) | move: natural extension | medium-low | composite indicator reduction; WP 246 Section 2.4 |
| F5 | D1 DR-TMLE ATT/ATC | keep: asymptotic | medium-high | Benkeser et al. (2017) Section 4 (future work) |
| F5 | D2 DR-TMLE regimes (Static, known Rule, known Stochastic) | move: natural extension | medium-high | Benkeser et al. (2017) Theorem 1; indicator reduction, known-weight tilt |
| F5 | D3 DR-TMLE modified policies | keep: asymptotic | medium | Benkeser et al. (2017) Section 4 |
| F5 | D4 DR-TMLE incremental | keep: asymptotic | medium-high | same |
| F5 | D5 DR-TMLE discrete-arm MSMs | move: natural extension | medium | Theorem 1 with known-weight tilts; projection |
| F5 | D6 DR-TMLE controlled direct effect | keep: asymptotic | high | Benkeser et al. (2017) Introduction (multiple time points future work) |
| F5 | D7 DR-TMLE natural course, PAR, PAF with missing outcomes | move: natural extension, partial comparator (`drtmle` constant-treatment form) | high | Benkeser et al. (2017) Theorem 1 with $\Delta$ as the treatment |
| F5 | D8 `evaluation=` on the composite | move: no new theory | medium-high | `dr-tmle/index.md:179` (a diagnostic) |
| F5 | D9 `reduced_crossfit="nested"` on the composite | re-home to F21 (unreachable today) | high | probe; F21 contract |
| F5 | D10 OVB on DR-TMLE (plug-in) | move: natural extension with the consistent-mechanism condition | medium | continuous mapping; Chernozhukov et al. bound is about the estimand |
| F5 | D11 OVB on C-TMLE (plug-in) | move: natural extension, or keep as a product choice | low | same |
| F5 | D12 DR-TMLE estimated weights with a guard | move: natural extension (conditional reading) | medium | `data/weighting.py` conditional reading; shipped fixed-weight DR-TMLE |

Defects found on the way (not verdicts): the roadmap F18 ADML arXiv id (2501.11868v3 should be
2307.12544v2); C-TMLE regimes and MSMs reach no named refusal (ATT/ATC or axis messages); C-TMLE
`policies=` on a discrete treatment says "require a discrete treatment"; "treatment treatment" in
`drtmle.py:755`; the composite nested clause is unreachable; complete-data PAR on a selector
`CTMLE` fits through the estimator API while the study API refuses it.
