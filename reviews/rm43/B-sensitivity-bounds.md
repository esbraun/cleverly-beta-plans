# RM43 group B: sensitivity bounds (F25, F26, F16)

Reviewer: rm43-B subagent, 2026-10-14. Repo read at cleverly-tmle `bb7a0ce` (read-only).
Brief: `reviews/rm43/BRIEF.md` plus the coordinator addendum (verbatim refusal text, search log,
step table, references reconciliation, split sub-claims, citation-pinning tests, no RM42 objects).

Access notes for every row. arXiv 2112.13398v6 could not be read in this session: the v6 PDF
returned no machine-readable text and the v6 HTML rendering stops partway through Theorem 1. I
read v5 (stamped "arXiv:2112.13398v5 [econ.EM] 26 May 2024") instead. In v5 the scores sit in
Section 4, "Lemma 2", and the limits in "Theorem 4". The repository cites v6 as "Lemma 3" and
"Theorem 4". The content matches; the lemma number differs between versions. The Biometrika
version of Tan (2025) is paywalled (DOI redirect to an OUP abstract page), so I read arXiv
2308.15725v1, whose section numbers differ from the published ones the repo cites. PubMed and PMC
pages for two sources returned a reCAPTCHA page; I used the arXiv versions named below.

---

## F25. E-value for a controlled direct effect

### 1. Claim and refusal

Refusal text, `src/cleverly/sensitivity/evalue.py:102-107` (`_DIRECT_EFFECT_REFUSAL`):

> "this package has no implemented E-value bound for the fitted controlled direct effect and its
> confounding model. Applying the ordinary E-value conversion does not establish sensitivity to
> unmeasured treatment-outcome or intermediate-outcome confounding for this target.
> docs/roadmap.md F25 tracks this support gap"

Raised by `evalue.py:_select_evalue` (lines 376-377, `if declares_intermediate(result): raise
_EValueRefusal(AssessmentStatus.UNAVAILABLE, _DIRECT_EFFECT_REFUSAL)`), before the estimand
resolves. A continuous-treatment fit meets the earlier check at line 366-369 and reads
`not_applicable` ("an E-value requires a discrete arm contrast"). Status: refusal (capability row
`unavailable`), not an inference status.

Pinning tests: `tests/unit/test_evalue_direct_effect_refusals.py` (whole module: the `REQUESTS`
table of 11 requests over 5 branches, the nonzero witness class `TestTheRefusalBlocksANumber`, the
mutation class `TestTheMutationsFailTheWitness` M0-M5);
`tests/unit/test_post_fit_assessment_battery.py:1505-1507`;
`tests/unit/test_documentation_links.py:335-338` asserts the citation list is exactly `["F25"]`.

The target (`src/cleverly/estimators/direct_effect.py`, module docstring): $O=(W,A,Z,\Delta,\Delta
Y)$, $\Psi_{a,z}=E[\bar Q(a,z,W)]$, CDE at $z$ = $\Psi_{1,z}-\Psi_{0,z}$; identification by
assumption 2 ($Y(a,z)\perp A\mid W$) and assumption 3 ($Y(a,z)\perp Z\mid A,W$); "Nothing else
is measured between $A$ and $Z$". The fit reports `ate`, `rr`, `or`, and on Gaussian fits `att`
and `atc`, per level $z$ (the `REQUESTS` table names each branch).

Sub-claims:

| id | claim stopped | branches |
| --- | --- | --- |
| F25a | an E-value for the CDE risk ratio $\Psi_{1,z}/\Psi_{0,z}$, its point estimate and its confidence limit | `reported_rr`, `derived_rr`, `fixed_baseline_ate` |
| F25b | the approximate E-values the package ships for non-CDE fits (odds ratio, the square-root common-outcome conversion, and the Gaussian standardized-difference conversion), applied to the CDE | `reported_or`, `gaussian_difference` (ate, att, atc) |

### 2. Sources read

| source, version read | locators | load-bearing quote |
| --- | --- | --- |
| VanderWeele (2010), *Epidemiology* 21(4):540-551, DOI 10.1097/EDE.0b013e3181df191c, author manuscript PMC4231822 (full text; equations partly garbled in extraction) | section "Sensitivity analysis for controlled direct effects", Theorem 1, Corollary 1, Appendix 1 (risk-ratio formula), Figures 1 and 2 | the naive estimator is "Σc{E[Y\|a, m, c] − E[Y\|a*, m, c]}P(c)"; the Theorem 1 bias weights $E[Y\mid a,m,c,u]$ by $P(u\mid a,m,c)-P(u\mid a,c)$, one term for each arm. Corollary 1's simplification "would be violated if U affected A as well as M as is the case in Figure 2" |
| Ding and VanderWeele (2016), "Sensitivity analysis without assumptions", arXiv 1507.03984v1 (= *Epidemiology* 27(3)) | Section 2, Result 1, Eq. (1); eAppendix 1, Lemmas A.1-A.2; eAppendix 2.2, Propositions A.1-A.2; eAppendix 2.5 | Eq. (1): "$RR^{true}_{ED} \ge RR^{obs}_{ED}/\{RR_{EU}RR_{UD}/(RR_{EU}+RR_{UD}-1)\}$". Section 2: the results "could be applied comparing any two levels of E". Proposition A.2: "$\mathrm{CRR}_{ED+}\le BF_U$, $\mathrm{CRR}_{ED-}\le BF_U$, and $\mathrm{CRR}_{ED}\le BF_U$". Its proof bounds a ratio $\int r\,dF_1/\int r\,dF_0$ by reduction to two points and Lemma A.2; it uses only $\sup dF_1/dF_0$ and $\sup r/\inf r$ |
| Ding and VanderWeele (2016), "Sharp sensitivity bounds for mediation under unmeasured mediator-outcome confounding", arXiv 1601.05155v1 (= *Biometrika* 103(2)) | Section 2, Section 4, Theorem 1, Eq. (10), Appendix D.4 | U is "a set of unmeasured baseline covariates not affected by the exposure"; Theorem 1 bounds the natural direct effect only. The paper does not mention the controlled direct effect |
| VanderWeele and Ding (2017), *Annals of Internal Medicine*, DOI 10.7326/M16-2607, Harvard DASH manuscript `EValue_FinalSubmission.pdf` (version not stated on the file) | Methods, Table 1; appendix sections "E-Values for Non-Null Hypotheses" and "E-Values and the Bias Formula" | "E-value=RR+sqrt{RR×(RR-1)}"; for the interval, the limit "closest to the null"; the appendix sets $RR_{UD}=RR_{EU}=E$ and solves "0 = E^2 – 2RR*E + RR" |
| Smith, Mathur and VanderWeele (2021), "Multiple-bias sensitivity analysis using bounds", arXiv 2005.02908v1 (= *Epidemiology*, DOI 10.1097/EDE.0000000000001380) | main text "The multiple-bias bound", Result 1; eAppendix eq. (7), §1b, §4 eq. (11) | the bound is $RR^{obs}/RR^{true}\le BF_m\times BF_s\times BF_c$; the multi-bias E-value: "set all of the parameters that make up the terms in the bounds equal to each other, then solve for that value"; applied to the limit: "Repeating the calculation with the lower limit of the confidence interval"; "the factorization of the bound implies an ordering of the biases" |
| Gilbert, Fong, Kenny and Carone (2023), *Biostatistics* 24(4):850, open publisher page | Section 2.1 (estimand), Section 4.1, Eqs. (4.8)-(4.10) | the controlled risk $r_C(a,s)$ sets "all trial participants" to $A=a$ and $S=s$; the E-value compares marker levels within the vaccine arm, with $B(1,s,s')$ and an anchor $s^{cent}$. No E-value for the arm contrast $CVE(s,s)$ |
| Smith and VanderWeele (2019), "Mediational E-values", *Epidemiology*, DOI 10.1097/EDE.0000000000001064 | abstract and search-result metadata only (this session) | abstract-only here; carries no verdict weight. The repo's earlier read (`validation-methods.md` E-value table) records it as natural-effect only |
| Sjölander and Waernbaum (2024), *J. Causal Inference* 12(1):143-155, DOI 10.1515/jci-2023-0070 | DOAJ abstract only | abstract-only: bounds and Cornfield conditions for natural direct and indirect effects. No verdict weight |
| Ohnishi and Li (2026), arXiv 2605.18724 (12 June 2026, version not shown) | Sections 2, 3.1, 4, 5, Appendix A | the term "controlled direct effect" does not appear; NDE/NIE only |

### 3. Route analysis

The earlier reading tried to map the composite exposure $(A,Z)$ onto Ding and VanderWeele (2016,
*Epidemiology*). That mapping fails as the roadmap says: Proposition A.1 writes the total-population
effect as a weighted average of the exposed and unexposed versions, and with four $(A,Z)$ cells
the population law of $U$ mixes cells outside the two compared levels. This review uses a
different route, per arm, which does not need that mapping.

**F25a: the per-arm product route.** For each arm $a\in\{1,0\}$ and the fixed level $z$, let
$F^{obs}_a=P(U\mid A=a,Z=z,W)$ and $F^{\star}_a=P(U(a)\mid W)$, the law of $U$ under the
intervention on $A$. With a baseline $U$, $F^\star_a=P(U\mid W)$. With $U$ affected by $A$ and
$A$ unconfounded given $W$, $F^\star_a=P(U\mid A=a,W)$, which is the reference VanderWeele (2010)
Theorem 1 uses. Let $r_a(u)=P(Y=1\mid A=a,Z=z,W,U=u)$. Then, under assumptions 2 and 3 given
$(W,U)$:

$$\frac{\mu^{obs}_a(W)}{\mu^{true}_a(W)}=\frac{\int r_a\,dF^{obs}_a}{\int r_a\,dF^\star_a},
\qquad \frac{RR^{obs}(W)}{RR^{true}(W)}=\frac{\mu^{obs}_1/\mu^{true}_1}{\mu^{obs}_0/\mu^{true}_0}.$$

This is the ratio-scale form of VanderWeele (2010) Theorem 1 and Appendix 1, one factor per arm.
Each factor is bounded by the argument of Ding and VanderWeele Proposition A.2:
$\mu^{obs}_1/\mu^{true}_1\le BF(\sup dF^{obs}_1/dF^\star_1,\ RR_{UY\mid 1})$ and
$\mu^{true}_0/\mu^{obs}_0\le BF(\sup dF^\star_0/dF^{obs}_0,\ RR_{UY\mid 0})$. The bound on the
CDE ratio is the product $B_1B_0$, as in Smith, Mathur and VanderWeele (2021) Result 1. The
population target averages $\mu_a(W)$ over $W$. A pointwise bound $\mu^{obs}_a(w)\le
B_a\mu^{true}_a(w)$ with $B_a$ the supremum over $w$ survives the average, so standardization
needs no extra condition (it is easier than Ding and VanderWeele's ratio standardization in
eAppendix 2.5, because each factor is a mean, not a ratio).

With the four parameters set equal to $e$: $\{e^2/(2e-1)\}^2\ge RR$, so the CDE E-value is the
ordinary E-value of $\sqrt{RR}$: $e=\sqrt{RR}+\sqrt{\sqrt{RR}(\sqrt{RR}-1)}$, the closed form of
the Smith et al. (2021) equal-parameter rule. The limit uses the limit closest to the null
(VanderWeele and Ding 2017; Smith et al. 2021 apply the multi-bias E-value to a limit). The
shipped `rr` interval supplies that limit; no new sampling claim is made.

A numerical check written for this review (scratch script, not a source;
`scratchpad/cde_bf.py`, `cde_bf2.py`): over 200,000 random finite laws each, with $U$ independent
of $A$ and with $U$ confounding $A$ too, the product bound held on every law (minimum slack 1.0000,
so it is nearly attained). A single bounding factor at the largest of the four parameters, which is
what the ordinary conversion implies, was exceeded by a factor up to 3.05. So the refusal's claim
that the ordinary conversion does not establish sensitivity for this target is correct, and the
product is needed.

Step table (F25a):

| step | what it carries | standard-step row or base argument |
| --- | --- | --- |
| 1. per-arm factorization of the CDE ratio bias | the identity above | VanderWeele (2010) Theorem 1 and Appendix 1, the base result's own argument |
| 2. bound of each arm factor | $\int r\,dF^{obs}/\int r\,dF^\star\le BF$ | Ding and VanderWeele (2016, *Epidemiology*) Proposition A.2 proof and Lemma A.2, the base result's own argument with $(F_1,F_0)$ renamed |
| 3. standardization over $W$ | a pointwise bound kept under a mean | linearity (a fixed linear functional, applied to an inequality) |
| 4. product of the two arm factors | the joint bound $B_1B_0$ | Smith, Mathur and VanderWeele (2021) Result 1, the base result's own factorization |
| 5. inversion at equal strengths, and the limit | $e=E(\sqrt{RR})$; E-value of the limit nearest the null | VanderWeele and Ding (2017) appendix "E-Values and the Bias Formula"; Smith et al. (2021) §4 |

Objection search: no source records a defect of steps 1-5. VanderWeele (2010) limits its scope to
designs where "none of the mediator-outcome confounders are affected by A" when those confounders
are *measured*; it says such designs "require non-standard methods". The package already excludes
a measured intermediate confounder (direct_effect.py: "Nothing else is measured between A and Z"),
so that remark does not apply to an unmeasured $U$. The sharpness of the product is not claimed;
validity is. Comparator: R `EValue` 4.1.4 has `multi_bias()` / `multi_evalue()` for the product
form (not read in this session; earlier repo read records no mediation API). A comparator would not
decide the verdict.

**F25b: the approximate conversions.** The shipped odds-ratio and Gaussian branches convert an
estimate to an approximate risk ratio and then apply the E-value (validation-methods.md, E-value
paths: VanderWeele (2017) square-root rule, Chinn's relation). On a CDE fit, the conversion is
applied to the CDE contrast, then the F25a product inversion is applied. Each step is F25a's plus
the same approximation the package already ships and labels. For `att`/`atc` the reference law is
$P(U\mid A=c, W)$ for the conditioning arm $c$, and the average is over $W\mid A=c$: step 2 with
another reference law, step 3 with known conditioning weights. No new step. These branches stay
approximate, as on non-CDE fits.

### 4. Verdict

| sub-claim | verdict | confidence |
| --- | --- | --- |
| F25a | move: natural extension (definitional: a bounded adaptation of published bounds defines the law) | medium-high |
| F25b | move: natural extension, keeping the shipped approximation label of each branch | medium |

The missing piece was a definition, not theory: the per-arm product with stated sensitivity
parameters. No comparator implements the CDE form; no comparison is needed for the verdict.

### 5. Action

Proposed main-roadmap row "Controlled-direct-effect E-value", milestone **after beta**, readiness
**natural extension**. Dependency: the shipped CDE estimator and E-value branches. A status label
for the approximate branches is RM42's; this row adds no reason code or status.

Contract (draft):

- Target: $RR^{CDE}_z=\Psi_{1,z}/\Psi_{0,z}$ at each fitted level $z$, in the population that
  $W$ (and observation weights) describe; for `att`/`atc`, the conditioning arm's population.
- Assumptions: a latent $U$ such that assumptions 2 and 3 of `direct_effect.py` hold given
  $(W,U)$; $U$ either baseline or affected by $A$ with $A$ unconfounded given $W$ (the reference
  law $F^\star_a$ names which); no measured variable between $A$ and $Z$ (as shipped).
- Construction: $B_a=BF(RR_{ZU\mid a},RR_{UY\mid a})$ per arm with $RR_{ZU\mid1}=\sup
  dF^{obs}_1/dF^\star_1$, $RR_{ZU\mid0}=\sup dF^\star_0/dF^{obs}_0$; bound $RR^{true}\ge
  RR^{obs}/(B_1B_0)$; E-value $=E(\sqrt{RR})$, reciprocal for $RR<1$.
- Inference: none new. The limit E-value reads the shipped `rr` interval.
- Reading: the strength is that of $U$ with the intermediate level within each arm (relative to
  its law under the intervention), and with the outcome within each arm. It is not the ordinary
  E-value's treatment-outcome strength. The documentation states this.
- Evidence: an exact finite law with a binary $U$ that confounds $Z$ and $Y$ only, where the
  ordinary single-factor E-value is anti-conservative (this review's check found ratio 3.05) and
  the product bound holds; mutation controls that fail: (i) a single bounding factor, (ii) the
  reference law $P(U\mid W)$ where $U$ is affected by $A$, (iii) the wrong arm's factor, (iv) the
  level $z$ swapped. No registered study: no repeated-sampling claim is new.

Inherited conditions: the E-value's own (a risk-ratio scale; positive outcome means; the conversion
conditions of each approximate branch); the shipped CDE identification and positivity conditions;
for the limit, the shipped `rr` interval conditions.

Refusal change: `_DIRECT_EFFECT_REFUSAL` keeps its failed condition ("the ordinary E-value
conversion does not establish sensitivity ... for this target") and cites the new row in place of
F25, until the row ships. `tests/unit/test_documentation_links.py:338` must change from
`["F25"]` to the new ID; `test_evalue_direct_effect_refusals.py` pins the message and needs no
behaviour change. F25 leaves the grid. Update `scope-and-refusals.md:94`,
`validation-methods.md:1573` and `:1626`.

References reconciliation: VanderWeele (2010) (references.md:1790), both Ding and VanderWeele
(2016) papers (:1799, :1803), Smith and VanderWeele (2019) (:1794), VanderWeele and Ding (2017)
(:1788) and Mathur et al. (2018) (:1811) are listed. **New**: Smith, Mathur and VanderWeele (2021);
Sjölander and Waernbaum (2024) and Ohnishi and Li (2026) only as search-log entries. Gilbert et al.
(2023) is cited in validation-methods.md but has no references.md entry (`grep -c Gilbert` hits are
other papers); add it if the verdict page cites it. The repo's table says VanderWeele (2010) full
text "could not be retrieved"; this review read it (PMC4231822), so that row can be updated.

Search log (F25): WebSearch "E-value controlled direct effect unmeasured mediator-outcome
confounding bounding factor" (extended); "Sjölander Waernbaum sensitivity analysis bounds direct
effect unmeasured confounding Journal of Causal Inference"; "VanderWeele Ding 2017 introducing the
E-value full text appendix"; "Smith Mathur VanderWeele multiple-bias sensitivity analysis using
bounds". Checked: the nine sources above, Sjölander and Waernbaum full text (diva-portal, robots
blocked), PMC9930160 (reCAPTCHA). No source found that states an E-value for the population CDE at
fixed $z$; the route above does not need one.

---

## F26. Confidence limits of the plug-in omitted-variable bound

### 1. Claim and refusal

Refusal text, `src/cleverly/sensitivity/omitted_variable.py:227-236` (`_PLUGIN_LIMITS_REFUSAL`):

> "no derivation in a source this package cites gives the standard error of a bound built on the
> plug-in nu^2. E_n[alpha_hat^2] squares the fitted Riesz representer, so it moves at first order
> with the fitted treatment mechanism, and its curve alpha_hat^2 - nu^2 has no term for that fit.
> Lemma 3 and Theorem 4 of Chernozhukov, Cinelli, Newey, Sharma and Syrgkanis (2026) give the
> limits for the doubly robust estimator only. The bias-adjusted bounds, rv, max_bias, benchmark()
> and contour() remain available. docs/roadmap.md F26 tracks this stop, and docs/roadmap.md X26
> tracks the limits for a fit whose own treatment learner is a declared unpenalized logistic or
> multinomial model"

Raised through `SensitivityBounds._limit_refusal` (`omitted_variable.py:1095-1108`) as
`CapabilityError(f"{operation} is not defined under nu2_estimator='plugin': <text>")`, for
`ci_lower`, `ci_upper`, `robustness_value_ci` and the three `plugin_interval_*` names; `rva` is
absent from `robustness_value()`; `_elements_for` (`:780-787`) stores `psi_nu2=None`. Not an
inference status; the inference status is checked first.

Pinning tests: `tests/unit/test_omitted_variable_refusals.py`, class `TestThePluginLimitsRefuse`
(lines 921-1124: each accessor, a fitted mechanism, summary, `to_dict`, the mutation control at
1078-1098); `tests/unit/test_sensitivity_multi_arm.py:343`; `tests/unit/test_documentation_links.py:347-350`
asserts the citation list is exactly `["F26", "X26"]`.

Sub-claims:

| id | claim stopped |
| --- | --- |
| F26a | limits of the bound at the plug-in $\hat\nu^2=E_n[\hat\alpha^2]$ for an arbitrary mechanism learner (the row's main claim) |
| F26b | the same limits on a fit whose data declares the treatment mechanism known (`CausalData.known_treatment`), where $\hat\alpha=\alpha(g_0)$ exactly |
| F26c (the brief's question) | limits of the same bound for arbitrary learners through the orthogonal $\nu^2$ score |

### 2. Sources read

| source, version read | locators | load-bearing quote |
| --- | --- | --- |
| Chernozhukov, Cinelli, Newey, Sharma and Syrgkanis, arXiv 2112.13398v5 (26 May 2024); DOI 10.1162/REST.a.1705 listed on the v6 abstract page (v6, 21 Sep 2026, not readable here) | Section 4, Definition 1, the score list, Lemma 2, Theorem 4 | "Eα²s = 2Em(Ws,αs) − Eα²s =: ν²s, where the latter parameterization is Neyman-orthogonal"; score "ψν2(Z;ν²,α) := (2m(Ws,α)−α²)−ν²"; Lemma 2: "the rate of learning η0 in the L2(PWs) norm needs to be oP(n^−1/4)"; Theorem 4: "Under the conditions of Lemma 2, the plug-in estimator θ̂± is also asymptotically linear and Gaussian". "Plug-in" there means plugging the DML estimates into the bound formula, not $E_n[\hat\alpha^2]$. The only $\nu^2$ estimator the section defines is the DML one |
| Chernozhukov, Chetverikov, Demirer, Duflo, Hansen, Newey and Robins, arXiv 1608.00060v7 (3 Nov 2024) (= *Econometrics Journal* 2018) | Section 1.1, Eqs. (1.3)-(1.4), (1.8); Definition 2.1, Eq. (2.3) | a non-orthogonal plug-in "will generally have a slower than 1/√n rate of convergence"; "Term b is the regularization bias term, which is not centered and diverges in general"; orthogonality: "the moment conditions used to identify θ0 are locally insensitive to the value of the nuisance parameter" |
| DoubleML for Python, `doubleml/irm/irm.py` and `doubleml/double_ml.py` on `main` (fetched 2026-10-14; commit not resolvable without GitHub API access) | `DoubleMLIRM._sensitivity_element_est`; `DoubleML._validate_sensitivity_elements` | IRM: `nu2_score_element = np.multiply(2.0, m_alpha) - np.square(rr)`. Fallback: `if np.any(nu2 <= 0):` warns "Re-estimation based on riesz representer (non-orthogonal)." and sets `psi_nu2 = np.power(riesz_rep, 2)` (uncentred) |
| van der Laan, Benkeser and Cai, arXiv 1908.05607v2 | abstract only | abstract-only: undersmoothed spline-HAL "yields an asymptotically efficient estimator of any smooth feature". No verdict weight |
| Saul and Hudgens (2020), *JSS* 92(2) | not re-read here; X26 already rests on it | n/a |

### 3. Route analysis

The plug-in's error: $E[\hat\alpha^2]-\nu^2_0 = 2E[\alpha_0(\hat\alpha-\alpha_0)] +
E[(\hat\alpha-\alpha_0)^2]$. The first term is linear in the mechanism error. For a learner at
the Lemma 2 rate $o_P(n^{-1/4})$, it is not $o_P(n^{-1/2})$, which is the "regularization bias"
of Chernozhukov et al. (2018) Section 1.1. The roadmap's exact-law check (curve versus Gateaux
derivative, up to 21.3 for the ATE) is the package's own witness of a nonzero first-order term.
The one-step correction of the plug-in, $E_n[\hat\alpha^2]+E_n[2m(\hat\alpha)-2\hat\alpha^2]$,
equals $E_n[2m(\hat\alpha)-\hat\alpha^2]$, the doubly robust estimator. So:

**F26a.** No argument can give the plug-in itself a root-n limit for an arbitrary learner: its
bias is first order. A source records the defect (Chernozhukov et al. 2018 §1.1, for the
non-orthogonal class; DoubleML labels this exact fallback "non-orthogonal"). Learner-specific
exceptions exist: a correctly specified parametric model (X26, stacked equation), and in
principle a sieve or an undersmoothed HAL plug-in (abstract-only here). These need a
learner-specific regularity argument (an undersmoothing rule), which no standard step carries.
Failed natural-extension condition: "no new fundamental argument" (a regularity/asymptotic
argument per learner class), and the "objection" condition (a source records the defect).
Comparator: DoubleML computes limits from the uncentred $\hat\alpha^2$ after its fallback. That
is a comparator defect, and per the Eligibility rule it cannot justify the claim.

**F26b.** With a declared known mechanism, the fit uses `KnownPropensity`
(`estimators/_nuisance.py:1291-1295`) and truncation of a known mechanism is refused
(point-treatment-tmle.md, "Bounds"). Then $\hat\alpha=\alpha(g_0)$ and $E_n[\alpha^2]$ is a
sample mean of a known function, with curve $\alpha^2-\nu^2$ exactly. For the ATT/ATC the
representer divides by the estimated share $P(A=c)$; the shipped
`_conditioning_share_influence` term covers that by the delta method. This is the degenerate case
of X26's stack (no mechanism parameter, so no score and no Jacobian term).

| step | standard-step row |
| --- | --- |
| $E_n[\alpha(g_0)^2]$ is a sample mean of a known function | linearity |
| ATT/ATC share $1/P(A=c)$ | the delta method (the shipped share term) |
| observation weights, clusters | the chain rule with a known weight; a cluster as the unit (both as shipped for the DR $\nu^2$) |
| into the bound $\theta\pm|\rho|C_YC_D\sqrt{\sigma^2\nu^2}$ | the delta method (Theorem 4's own) |

Objection search: none. Scientific value is small: with a known design mechanism, $A\perp U\mid W$
by design, so the treatment-side strength is zero in the true model (the package's own benchmark
refusal says "A known design mechanism leaves no omitted confounder of the treatment to calibrate
against", `omitted_variable.py:1681-1686`). The doubly robust limits are also available on such a
fit.

**F26c.** The orthogonal score is an established method for arbitrary learners: v5 Section 4,
Lemma 2 and Theorem 4 cover any learner of $(g_s,\alpha_s)$ at $o_P(n^{-1/4})$. It estimates the
same bound with a different $\nu^2$ estimator. The package **already ships it** as
`nu2_estimator="doubly_robust"` (the default through `"auto"`), with the conditioning-share term
the paper omits (validation-methods.md, "Standard error of the omitted-variable bound";
`tests/unit/test_omitted_variable_standard_error.py`). Nothing moves. The only gap it leaves: when
the DR estimate is not positive, `_elements_for` raises (`omitted_variable.py:760-775`), and the
user is left with the plug-in, which has no limits. A targeted (TMLE) estimator of $\nu^2$ would
be a plug-in that solves the same orthogonal score and stays positive. I did not find a source that
states it for $\nu^2$; it is a possible later proposal, not part of F26.

### 4. Verdict

| sub-claim | verdict | confidence |
| --- | --- | --- |
| F26a | keep: new argument needed. Kind: regularity/asymptotic, and a source records the general case as a defect, not an open question | high |
| F26b | move: natural extension (fold into X26 as its known-mechanism case) | high on theory; low value |
| F26c | no action: established method, already shipped | high |

### 5. Action

F26a, rescoped grid text:

- missing result: "none expected for an arbitrary learner. The plug-in $E_n[\hat\alpha^2]$ has a
  first-order bias in the fitted mechanism (Chernozhukov et al. 2018, Section 1.1). A limit needs a
  learner-specific regularity result, such as an undersmoothing rule"
- current boundary: "the plug-in bounds, `rv`, `max_bias`, `benchmark()` and `contour()`. The
  limits and `rva` refuse for every mechanism learner except those X26 covers. The doubly robust
  $\nu^2$ (the default) gives the limits for any learner at the Theorem 4 rates"
- kind: regularity/asymptotic. Recommend the queue mark F26 "closed by a recorded defect" so it is
  not read as pending research.

Refusal text: keep the failed condition. Add the alternative explicitly: "Use
nu2_estimator='doubly_robust' for limits." Keep the F26 and X26 citations, so
`test_documentation_links.py:350` (`["F26", "X26"]`) does not change. If F26 leaves the grid
instead, the citation and that test change together.

F26b: extend X26's contract with one line: "a declared known mechanism is the degenerate case: no
mechanism score, curve $\alpha(g_0)^2-\nu^2$ plus the shipped share term". Evidence: an exact-law
witness that the plug-in curve equals the Gateaux derivative of $\nu^2$ in the known-mechanism
model, and a mutation control that applies it to a fitted mechanism and fails. The X26 coverage
study gains a known-mechanism arm. The refusal text names "a declared known mechanism" beside the
logistic and multinomial models once X26 ships it.

References reconciliation: Chernozhukov et al. (2026) (references.md:1757, :2207), DoubleML
(:1783-1785), Saul and Hudgens (:1766), Chernozhukov et al. (2018) (:217) are listed. The v5
"Lemma 2" versus v6 "Lemma 3" numbering should be noted on the verdict page. **New**: van der
Laan, Benkeser and Cai (abstract-only; do not cite for a claim).

Search log (F26): WebSearch "omitted variable bias sensitivity analysis dynamic treatment regimes
longitudinal Riesz representer long story short extension sequential" (extended; returned the OVB
paper, NBER w30302, an average-derivative sensitivity paper, no plug-in inference result). arXiv
2112.13398 v5 and v6 (abstract, HTML, PDF); 1608.00060v7; 1908.05607 abstract; DoubleML `irm.py`
and `double_ml.py`. No source found giving an influence function for $E_n[\hat\alpha^2]$ with a
generic learner.

---

## F16. Longitudinal sensitivity-bound estimation

### 1. Claim and refusal

Refusal texts (no roadmap citation in either):

- `src/cleverly/sensitivity/omitted_variable.py:176` (`_LONGITUDINAL_BOUND_REFUSAL`): "no
  longitudinal sensitivity derivation is registered". Raised by `_refuse_longitudinal` (`:321-330`),
  the first rule of `_FIT_WIDE_BOUND_RULES`, for any `assessment_family != "point"`.
- `src/cleverly/sensitivity/evalue.py:361-365`: "no longitudinal sensitivity derivation is
  registered for an E-value" (`AssessmentStatus.UNAVAILABLE`).
- The missingness tilt and simulated confounding have their own longitudinal rules (rule 1 of
  `fit_wide_tilt_refusal`; F13).

Pinning tests: `tests/unit/test_omitted_variable_refusals.py:484-492` (literal);
`tests/unit/test_assessment_contract.py:411-416` (every `run_all()` item `UNAVAILABLE`, and the
match); `tests/e2e/test_ltmle.py:1061-1066`. No test pins an F16 citation, since none exists.
Docs naming F16: `longitudinal-tmle.md:820`, `scope-and-refusals.md:64`,
`validation-methods.md:796`, `:1737`, `references.md:1854`, `:2230`.

Sub-claims (per the addendum, split by claim):

| id | claim stopped |
| --- | --- |
| F16a | a sample point estimate of Tan's (2025) sharp or conservative bounds for a binary, static longitudinal strategy on an `LTMLE`/`SDR` fit |
| F16b | an interval (sampling inference) for that bound |
| F16c | the point-treatment operations (omitted-variable bound, E-value) on a longitudinal fit |

### 2. Sources read

| source, version read | locators | load-bearing quote |
| --- | --- | --- |
| Tan, "Sensitivity models and bounds under sequential unmeasured confounding in longitudinal studies", arXiv 2308.15725v1 (30 Aug 2023; the only arXiv version). Published *Biometrika* 112(1), DOI 10.1093/biomet/asae044: abstract page only (paywall) | v1 Section 2; Section 3.1 (after Proposition 1); Sections 3.2-3.3; Section 4.1. The v1 PDF text ends inside Section 4.2, so v1's Sections 5-6 were not read | Sample analogues "can be computed via convex optimization" if the q-functions are linearly parameterized and "either the ICE or IPW functional can be consistently estimated"; "We leave further development of estimation methods with sample data to future work." Under misspecification "the computed upper bounds remain valid (or more precisely, conservative)"; "each optimization step above amounts to finding conditional quantiles through weighted quantile regression"; Section 3.3: "In general, there may not exist an exact representation" of the product-model bound |
| Shen, Bacak and Kennedy, "Sensitivity analysis for incremental effects ...", arXiv 2601.17779v1 | Section 5.2, Propositions 3-5; Algorithm 1, Theorem 1 (single time point) | "currently we only establish identification of the sharp bounds, and a practical estimator is not yet available." "We leave this to future work." Cites Tan (2025) for the longitudinal marginal sensitivity model |
| Bonvini, Kennedy, Ventura and Wasserman, "Sensitivity analysis for marginal structural models", arXiv 2210.04681v2 (11 Oct 2022) | Section 6 ("Time Series"), 6.1, 6.2; Section 4.4-4.6; Propositions 3, 4, 10; Section 7.2 | Section 6.1: the static methods "apply here as well with $W_T$ replacing $W$ and $v_T$ replacing $v$"; "enforcing (17) appears more challenging and we leave it for future work". No time-varying theorem; Section 7.2 reports bounds without intervals |
| Bruns-Smith and Zhou, "Robust fitted-Q-evaluation and iteration under sequentially exogenous unobserved confounders", arXiv 2302.00662v3 (28 Oct 2025); PDF text ended inside Section 5 | Definition 1 (memoryless confounding), Assumption 3, Proposition 4-5, Algorithm 1, Section 3.4 | target is a robust MDP value over observed states; "Sharpness holds for \|A\| = 2 actions"; orthogonalized pseudo-outcome. No asymptotic normality or interval in the text read. Structure (Markov, memoryless confounding) differs from the package's full-history static regime |
| Sium, arXiv 2602.24261 (no date shown) | whole text | E-value bias factors for an always- vs never-treated MSM risk ratio, bootstrap CI, no theorem. Not a base (no derivation) |
| Martin, Santacatterina and Díaz, arXiv 2409.18782v1 | abstract and theorem list | not a sensitivity paper; search-log entry only |

### 3. Route analysis

**F16a (point estimate).** Tan's population bounds are a published identification result. The
sample estimator is the step. The paper sketches sample analogues under linear parameterization of
the quantile functions and a consistent ICE or IPW functional, and says the bound stays
conservative under misspecification. It then leaves estimation to future work. The K-period
procedure is nested: each period's weighted quantile regression produces the pseudo-outcome of the
next. Consistency of that nested sample program, with generated pseudo-outcomes at every period, is
the missing argument. It is not one of the standard steps (they carry asymptotically linear
estimates; they do not carry consistency of a nested convex program with estimated inputs). Two
sources record it as open: Tan v1 §3.1 and Shen, Bacak and Kennedy (2026) §5.2 (for the
incremental analogue). Bonvini et al. (2022) offer a relaxed, conservative route for static
time-varying regimes by treating the whole history as one treatment, but they leave the
period-wise constraint (17) to future work and state no time-varying theorem.

| step | carried by | status |
| --- | --- | --- |
| population sharp/conservative bound | Tan (2025), identification | published |
| sample analogue with linear quantile models, K periods | Tan v1 §3.1 sketch | recorded as future work by the source |
| consistency of the nested program with generated pseudo-outcomes | none | fails "an established argument" and "no new fundamental argument"; objection: Tan v1 §3.1, Shen et al. §5.2 |

**F16b (interval).** No read source gives sampling inference for any longitudinal sensitivity
bound of this kind. The bound functionals involve conditional quantiles and optima, which are
non-smooth; single-time results (e.g. Shen et al. Theorem 1) need their own margin and rate
arguments. Missing: an asymptotic (and regularity) argument for the bound estimator. Bonvini et al.
give none for the time-varying case; Bruns-Smith and Zhou give rates for a different (Markov)
target, not an interval.

**F16c (point-treatment operations on a longitudinal fit).** The omitted-variable bound needs a
representer for a nested g-formula functional with a latent at each time. The g-formula mean is
linear in the outcome regression, but the map involves the unknown covariate laws, so it is not the
"known $m$" form of Chernozhukov et al. Section 4 (v5). The Ding-VanderWeele bound is for a point
exposure with baseline confounders. No read source adapts either to time-varying confounding
affected by treatment. Sium (2026) applies the E-value to an MSM risk ratio without a derivation;
it cannot serve as a base. Missing: identification of the bias under a time-indexed latent law
(the same law F13 lacks).

### 4. Verdict

| sub-claim | verdict | kind | confidence |
| --- | --- | --- | --- |
| F16a | keep: new argument needed | asymptotic (consistency of a nested sample program with generated pseudo-outcomes) | medium |
| F16b | keep: new argument needed | regularity and asymptotic (inference for non-smooth bound functionals over periods) | high |
| F16c | keep: new argument needed | identification (a time-indexed latent law and its bias representation) | medium |

None of the three is an evidence-only gap.

### 5. Action

Rescoped grid text:

| sub-claim | missing result | current boundary |
| --- | --- | --- |
| F16a | a consistency result for a sample estimator of Tan's (2025) bounds over K periods, with estimated quantile models at each period | no longitudinal sensitivity bound. Tan's population bounds are not computed |
| F16b | an asymptotic distribution, or another valid interval, for that estimator | as F16a |
| F16c | a time-indexed latent law that identifies the bias of a sequential g-formula target, for the omitted-variable bound and the E-value | the point-treatment bound and E-value refuse every longitudinal fit |

Refusal change: neither longitudinal message cites a row. Recommend appending "docs/roadmap.md F16
tracks this stop" to `_LONGITUDINAL_BOUND_REFUSAL` and to the E-value sentence at `evalue.py:364`.
This is a citation-only change. `tests/unit/test_assessment_contract.py` matches the literal
facade reason (see the comment at `omitted_variable.py:172-175`), and
`test_omitted_variable_refusals.py:491`, `test_assessment_contract.py:415`, `:1982` and
`tests/e2e/test_ltmle.py:1066` match it as a prefix or literal; update them, and add a
`test_documentation_links.py` assertion of `["F16"]`, if the citation is added. Do not label the
keeps "later beta work"; the owner's plan placement is a scheduling note, not a verdict.

References reconciliation: Tan (2025) is listed (references.md:2215) with the published section
numbers (3.2, 6.3). This review read arXiv v1, whose equivalent passage is §3.1; the verdict page
should name the version for each locator. **New** (search-log or objection citations): Shen, Bacak
and Kennedy (2026) (objection for F16a), Bonvini et al. (2022), Bruns-Smith and Zhou (2025 v3).

Search log (F16): WebSearch "Tan sequential unmeasured confounding longitudinal sensitivity bounds
arXiv"; "Bonvini Kennedy Ventura Wasserman sensitivity analysis marginal structural models
time-varying treatment arXiv"; "sequential marginal sensitivity model longitudinal sharp bounds
estimation asymptotic normality debiased 2024 2025" (extended); "Bruns-Smith Zhou robust fitted-Q
evaluation sequentially exogenous unobserved confounders orthogonalized sharp bounds";
"time-varying treatments marginal sensitivity model bounds doubly robust estimator confidence
intervals longitudinal 2025 arXiv" (extended). Checked and not relevant to a longitudinal
estimator: 2411.02231v3 (single continuous treatment), 2409.18782v1 (no sensitivity),
2504.08301 and 2505.13868 (titles only; cross-sectional per titles, not read), 2404.00099v2 (robust
MDP; title only, not read). PubMed 40822298 (Tan) returned a reCAPTCHA page.

---

## Summary

| row | sub-claim | verdict | confidence | deciding source |
| --- | --- | --- | --- | --- |
| F25 | a: CDE risk-ratio E-value, point and limit | move: natural extension (definitional) | medium-high | VanderWeele (2010) Theorem 1 with Ding and VanderWeele (2016, *Epidemiology*) Prop. A.2 and Smith, Mathur and VanderWeele (2021) Result 1 |
| F25 | b: approximate OR and Gaussian branches on a CDE fit | move: natural extension, approximation label kept | medium | as F25a, plus the shipped conversions |
| F26 | a: plug-in limits, arbitrary learner | keep: regularity/asymptotic; recorded defect, recommend closing as not pending | high | Chernozhukov et al. (2018), arXiv 1608.00060v7, §1.1 |
| F26 | b: plug-in limits, declared known mechanism | move: natural extension, fold into X26 | high (theory), low value | linearity and the delta method; Chernozhukov et al. v5 Theorem 4 |
| F26 | c: orthogonal $\nu^2$ for arbitrary learners | no action: established and already shipped (`doubly_robust`) | high | Chernozhukov et al., arXiv 2112.13398v5, §4 Lemma 2 and Theorem 4 |
| F16 | a: sample point estimate of Tan's bounds | keep: asymptotic | medium | Tan, arXiv 2308.15725v1, §3.1 ("future work"); Shen, Bacak and Kennedy (2026) §5.2 |
| F16 | b: interval for that bound | keep: regularity and asymptotic | high | Bonvini et al. (2022) §6.1; Tan v1 |
| F16 | c: OV bound and E-value on a longitudinal fit | keep: identification | medium | Ding and VanderWeele (2016, *Epidemiology*) §2 (point exposure); Chernozhukov et al. v5 §4 (known $m$) |
