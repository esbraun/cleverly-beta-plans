# RM43 group D: CV-TMLE variants, bootstrap, clusters, boundary nodes, time order

Rows: F21, F2, F28, F31, F7. Repository read: cleverly-tmle main at `bb7a0ce`, read-only.
Review date: 2026-10-14. The coordinator's addendum (verbatim refusal text, search logs, step
tables, reconciliation with `docs/references.md`, F28 split and coupling, F7 scope, no RM42 items)
is applied to every section.

## Access log (applies to every "not read" below)

| page | outcome |
| --- | --- |
| arXiv:1608.00060 v1, v5, v6, v7 PDF (Chernozhukov et al. 2018) | read through Section 3.2 and Theorem 3.2 (v7 p. 27). The fetch tool truncates the PDF text at about 78,000 to 80,000 characters, so Section 3.4, Definition 3.3, equation (3.14) and Corollary 3.3 were **not re-read** in this review |
| OUP journal page and PDF, Wiley DOI page for ectj.12097; ar5iv HTML | front matter only, or a fetch error |
| PMC (pmc.ncbi.nlm.nih.gov) for PMC9722979 (Montoya et al. 2023) and PMC5436729 (Benkeser et al. 2018) | a reCAPTCHA interstitial; no text |
| Europe PMC REST full text for PMC9722979 | HTTP 429 from the fetch proxy; not retried |
| link.springer.com book page 978-3-319-65303-7 | HTTP 429; not retried. The chapter page `10.1007/978-3-319-65304-4_28` loaded, abstract only (paywalled) |
| cowles.yale.edu d1153.pdf (Andrews 1997/1999) | fetch error; the RePEc abstract page loaded |

The brief names arXiv:1909.10039 for Cai and van der Laan. That identifier is "Contributions of the
LAGO Collaboration to the 36th ICRC" (read: abstract page). The correct preprint is
arXiv:1905.10299, which `docs/references.md` line 1223 already uses.

---

## F21. Other missing-outcome CV-TMLE variants

### 1. Claims and refusals

| sub-claim | raising code and verbatim text | citation | pinning test |
| --- | --- | --- | --- |
| F21.a fold-specific targeting, arm-indexed MAR means and contrasts (and PAR/PAF, joint `ey_obs`, which meet this contract) | `src/cleverly/estimators/tmle.py:2110-2114`, `_refuse_off_arm_indexed_contract`: `_ARM_INDEXED_CONTRACT` (`tmle.py:383-386`, "Cross-fitted TMLE of arm-indexed means and contrasts with missing outcomes supports one audited stacked CV-TMLE contract; ") + "no direct interval result covers fold-specific targeting (F21). Set targeting_scheme='pooled' (CrossFitting(targeting_scheme='pooled'))" | F21 | `tests/unit/test_arm_indexed_stacked_mar.py` row `fold-targeting` (lines 180-185) via `test_each_engine_refusal_row_fires_before_any_learner` (l. 267) and the public variant (l. 406) |
| F21.a' fold-specific targeting, scalar natural-course mean | `tmle.py:2205-2206`, `_resolve_natural_course_contract`: "NaturalCourseMean, PAR and PAF with missing outcomes currently support ordinary TMLE and, for point estimates, the per-arm outcome-adaptive CTMLE under their audited implementation contracts; the cross-fitted estimator requires targeting_scheme='pooled'" | none in the message | `tests/unit/test_natural_course_crossfit.py:109` |
| F21.b repeated splits, arm-indexed | `tmle.py:2105-2109`: same prefix + "no direct interval result covers the repeated-split report after CV-TMLE targeting (F21). Set repeats=1 (CrossFitting(repeats=1))" | F21 | `test_arm_indexed_stacked_mar.py` row `repeats` (l. 174-179) |
| F21.b' repeated splits, natural course | `tmle.py:2203-2204`: natural-course prefix + "set repeats=1" | none | `test_natural_course_crossfit.py:108` |
| F21.c cross-fitted fit with a missing treatment (`treatment_delta=`), `TMLE` and `DRTMLE` | `src/cleverly/estimators/composite.py:501-507`, `missing_treatment_refusal`: `_message` prefix ("{A} is missing on {k} row(s). A missing treatment is supported for arm means and their contrasts ... through the composite indicator Delta_A * Delta * 1{A = a}. ") + "The composite construction uses the in-sample (Donsker) theorem. The cross-fitted missing-data variants are open (roadmap F21). Pass cross_fit=False (CrossFitting(enabled=False) on a method)." | F21 | `tests/unit/test_refusals_before_the_nuisance_fit.py:679-680` (`("roadmap F21", "cross_fit=False")`); `tests/unit/test_drtmle_fit.py:1048` |
| F21.d cross-fitted `DRTMLE` with `delta=` | `src/cleverly/estimators/drtmle.py:1168-1173`: "the published missing-outcome DR-TMLE theorem uses Donsker conditions and does not establish its cross-validated extension; pass cross_fit=False (CrossFitting(enabled=False) on DRTMLEMethod)" | none (the docstring at `drtmle.py:464-465` gives the reason) | `test_refusals_before_the_nuisance_fit.py:199` |
| F21.e shift (`policy`), risk-ratio tilt, incremental, regime, MSM, CDE targets, cross-fitted with `delta=` | `tmle.py:1949-1965`, `_refuse_cross_fitted_missing_off_contract`: `_CROSS_FITTED_MISSING_CONTRACTS` (`tmle.py:406-410`) + "no audited result covers {axis} targets under cross-fitting with missing outcomes (F21 in docs/roadmap.md). To estimate them, fit in sample with cross_fit=False on the engine (CrossFitting(enabled=False))". Axis names from `_OFF_CONTRACT_AXIS_NAMES` (`tmle.py:413-419`): policy, risk-ratio tilt, incremental, regime, MSM; plus "controlled-direct-effect". The continuous-treatment `DataError` at `tmle.py:2856-2863` repeats the F21 citation | F21 | `tests/unit/test_cross_fitted_missing_off_contract.py:155-164`; `tests/unit/test_summary_and_message_accuracy.py:308-322` |
| F21.f the four stacked-contract follow-ups (fold-evaluated construction; supplied split plans; bounded-continuous stacked natural course; stacked arm targets/PAR/PAF with strata) | arm-indexed: `tmle.py:2072-2076` ("the fold-evaluated construction has no review of its fold plug-in and variance law. Set cv_evaluation=False ..."), `tmle.py:2100-2104` (split plan), `tmle.py:2125-2129` (strata); natural course: `tmle.py:2207-2213`, `2232-2237` | none (the roadmap text calls them "outside this hard stop") | `test_arm_indexed_stacked_mar.py` rows `fold-evaluation`, `split-plan`, `baseline-strata`; `test_natural_course_crossfit.py` |
| side note | `src/cleverly/interventions/learned.py:400-406` cites F21 for a learned rule with `delta=` | F21 | `tests/unit/test_learned_rule_refusals.py:135` |

No F21 sub-claim is an inference status; all are pre-fit `CapabilityError` refusals (F21.e also a
`DataError` hint).

### 2. Sources read

| source | version read | locators | quote (load-bearing) |
| --- | --- | --- | --- |
| Zheng and van der Laan (2010), *Asymptotic theory for cross-validated targeted maximum likelihood estimation*, UC Berkeley Biostatistics WP 273 | bepress full text, article 1276 | §2 pp. 3-5 (definition: one common $\epsilon$, point $E_{B_n}\Psi(\hat Q^*(P^0_{n,B_n}))$); Theorem 1 pp. 7-10, condition A2 p. 8; Theorem 3 p. 23; split vector p. 4 | A2: "For each sample split Bn, condition on P0n,Bn and define the class of functions"; Thm 1: "Then Ψ( ˆ Pn) is asymptotically linear"; Thm 3: $\epsilon_n$ in "a closed bounded set K"; $B_n$ "uniformly distributed over a finite support". No MAR section in the WP (the MAR reduction the package uses is documented in `docs/references.md` for the 2011 version) |
| Hubbard, Kherad-Pajouh and van der Laan (2016), *Int J Biostat* 12(1):3-19, DOI 10.1515/ijb-2015-0013 | publisher PDF (degruyterbrill) | §2 p. 5-6 (estimator = average of fold-specific estimators on estimation samples), Theorem 1 p. 6, §2.1 p. 7, §3.2 p. 9 | Thm 1 premise "Assuming V-fold cross-validation, and for a given split"; conclusion "converges to a mean zero normal distribution with variance" $(1/V)\sum_v\sigma^2_v$; §3.2 "we focus on TMLE"; §2.1 "In the special case that ICυ = IC does not depend on the split" |
| Chernozhukov, Chetverikov, Demirer, Duflo, Hansen and Newey (2017), *AER P&P* 107(5) | MIT-hosted PDF | Section III "Accounting for Uncertainty Due to Sample-Splitting", pp. 3-4 | "the sample median of the estimates obtained across the S replications"; "we propose a median deviation defined as" (unnumbered); no formal result |
| Chernozhukov et al. (2018), *Econometrics Journal* 21(1):C1-C68 | arXiv:1608.00060v7, read to Theorem 3.2 | Definitions 3.1-3.2 pp. 23-24; Theorem 3.1 p. 27 | Thm 3.1 premise "Suppose that Assumptions 3.1 and 3.2 hold"; conclusion "approximately linear and centered Gaussian". **Section 3.4, Definition 3.3, (3.14), Corollary 3.3 not re-read** (access log) |
| Díaz, Williams, Hoffman and Schenck (2023), *JASA*, LMTP | arXiv:2006.01366v4 (2021-07-06); the package cites the JASA pages, numbering can differ | §3 (censoring as a component of the exposure), §5.2 (TMLE with cross-fitting), Theorem 3 | censoring coded as $A_t=(A_{1,t},A_{2,t})$ with $A^d_t = (d\{\cdot\},1)$: "we could be interested in a hypothetical world in which there is no loss-to-follow-up"; §5.2 $\epsilon$ estimated "using all the data points in the sample"; Thm 3: the variance "is the non-parametric efficiency bound" under $\sum_t\lVert\hat r_t-r_t\rVert\lVert\tilde m_t-m_t\rVert=o_P(n^{-1/2})$ and bounded $r_t,\hat r_t$ |
| Montoya, van der Laan, Skeem and Petersen (2023), *Int J Biostat* 19(1):239-259 | **not re-read** (PMC captcha, Europe PMC 429, DOI page front matter only). The DOI page confirms reference [27] is Zheng and van der Laan (2010) | — | relied on only through `docs/references.md` lines 612-624 and roadmap X11 (h), which record a first-hand read of §3.2 Step 2(c): the update is fit "on persons in the validation set". Carries no new weight here |

Search log (2023-2026 results that could supply or object): searched "cross-validated TMLE fold-specific
fluctuation validation fold" and "CV-TMLE performance" (found PMC12270713, *Performance of
cross-validated TMLE*, 2025, behind the PMC captcha: not read, no weight); "repeated cross-fitting
median TMLE"; "sample splitting median aggregation targeted". No source found that records
fold-specific validation-fold targeting or the median over splits as defective for a TMLE.

Reconciliation with `docs/references.md`: Zheng and van der Laan is cited there as "(2011),
Sections 2 and 2.1" and "Theorem 2 with the (W, T_a, U) reduction". The 2010 WP read here has the
same definitions but numbers its theorems 1-4 (Theorem 2 is "partial targeting"). The verdict page
must name which version each locator refers to. Hubbard et al. (2016) is not in `references.md`;
add it. Chernozhukov et al. (2017 AER P&P) is not in `references.md`; add it as the read source for
the median rule's statement.

### 3. Route analysis

**F21.a fold-specific targeting (validation-fold update), MAR.** Not the failing example of
Eligibility: that example fits the fluctuation on each fold's *training* rows (`lmtp` `9996b04`).
Here each $\epsilon_v$ is fit on the validation rows of fold $v$, which the package already ships
for complete outcomes (`targeting_scheme="fold"`, registered study
`fold-targeted-point-treatment-cv-tmle`, ATE coverage 0.9569, SE ratio 1.0030) and which roadmap
X11 (h) labels "published support".

| step | argument | standard-step row |
| --- | --- | --- |
| 1 per-fold TMLE conditional on the training complement: initial $\bar Q_v,g_v$ fixed, $\epsilon_v$ finite-dimensional in a compact set, fitted on $P^1_{n,v}$ | Zheng and van der Laan (2010), Theorem 1 proof: A2 is already stated "for each sample split", so indexing $\epsilon$ by split changes only the parameter of a per-split parametric class; Theorem 3 compact $K$ | the base result's own argument |
| 2 average of fold estimates | Hubbard et al. (2016), Theorem 1 with a fixed target (IC not split-dependent, §2.1); stacked evaluation weights $n_v/n$ differ from $1/V$ by $O(1/n)$ (package Levy note) | linearity |
| 3 MAR | $1\{A=a\}\to\Delta\,1\{A=a\}$ for arm means; $\Delta$ as the treatment for the natural-course mean | an indicator reduction |
| 4 several arms, `ey_obs` beside arms | stacked curves on the same rows | a fixed-dimension stack |
| 5 PAR, PAF, contrasts, RR/OR on the log scale | | linearity; the delta method |

Objection search: no source records a validation-fold update as open or defective. The only
contrary statements are the package's own (`docs/technical-reference/scope-and-refusals.md:53`
"Fold targeting needs a fold-local update, and no published result covers one"; `tmle.py:563-566`
"not the algorithm those sources define"). These are absences, not objections, and X11 (h)
already contradicts the first. Burden rule: qualifies.

**F21.b repeated-split median after targeting, MAR.** The roadmap text asks for a result covering
"the dependence created by targeting". The median argument does not need independence between
draws: for a fixed $S$, if each draw satisfies $\hat\psi_r=\psi_0+P_nD+o_P(n^{-1/2})$ with the same
$D$, then $|\operatorname{median}_r\hat\psi_r-(\psi_0+P_nD)|\le\max_r|\hat\psi_r-\psi_0-P_nD|$, and
each draw's own expansion already contains its targeting. The split-adjusted variance is consistent
because each $\hat\sigma^2_r$ is and $(\hat\psi_r-\tilde\psi)^2=o_P(n^{-1})$. The package already
ships this rule for complete-outcome stacked CV-TMLE, including `ey_obs`, PAR and PAF
(`repeated-cross-fitting` study, all cells pass), with Chernozhukov et al. (2018), Definition 3.3,
(3.14) and Corollary 3.3 as the cited base. The MAR case changes only the per-draw estimator.

| step | argument | standard-step row |
| --- | --- | --- |
| 1 each draw is the shipped stacked MAR estimator, asymptotically linear with curve $D$ | the shipped stacked contracts (Zheng and van der Laan, with the reduction) | an indicator reduction (already shipped per draw) |
| 2 $S$ draws on the same rows, fixed $S$ | | a fixed-dimension stack |
| 3 median point and median variance | Chernozhukov et al. (2018) Corollary 3.3's own argument (not re-read here); the inequality above | the base result's own argument |
| 4 log scale for RR/OR | | the delta method |

Objection search: no source found. The coordinatewise-median caveat (identities among estimands)
is already handled by the shipped refusal of joint covariance, contrasts and bands on repeated fits
(`cv-tmle.md` "Variations"); keep it. Burden rule: qualifies.

**F21.c cross-fitted missing treatment, `TMLE`.** The composite indicator
$C_a=\Delta_A\Delta1\{A=a\}$ with mechanism $\pi_A\,g(a\mid\Delta_A=1,W)\,\pi(a,W)$ is the law of
total probability, so a fold-local product of three training-fold fits is a fold-local estimate of
$P(C_a=1\mid W)$. Steps: an indicator reduction into the shipped stacked arm-indexed contract;
linearity and the delta method for contrasts. The refusal's stated reason, "uses the in-sample
(Donsker) theorem", records the absence of a written cross-fitted record, not a defect. Qualifies.

**F21.d cross-fitted `DRTMLE` with `delta=` or a missing treatment.** The composite route is the same
indicator reduction applied to the shipped cross-fitted complete-outcome `DRTMLE`. But
`docs/technical-reference/dr-tmle/targeting.md:174` states "**Cross-fitting is not in the
theorem.**" The shipped complete-outcome cross-fit rests on the package's own decomposition
[A] + [B] and condition (E) (`targeting.md:189-205`), not on a published cross-fitted theorem. The
F21 step itself is standard; the remaining question is the one the shipped cross-fitted `DRTMLE`
already carries. The randomized route (Díaz and van der Laan 2017, Theorem 2) adds a reduced
regression for $g_\Delta$ under the same [A]/[B] argument. Verdict follows the shipped construction:
if RM43 accepts the shipped cross-fitted `DRTMLE`, the composite route qualifies; it adds nothing
of a new kind. Flag for synthesis: this is a consistency question about the shipped cross-fitted
`DRTMLE`, which is outside F21.

**F21.e other axes, cross-fitted, MAR.** Díaz et al. (2023) code loss to follow-up as a component
of the exposure that the intervention sets to 1, and their §5.2 TMLE pools $\epsilon$ over all rows
with cross-fitted nuisances, under Theorem 3. A point-treatment shift or deterministic regime with
a missing outcome is the $\tau=1$ case with exposure $(A,\Delta)$; a CDE with a missing outcome is
$\tau=2$ with exposures $(A,\cdot)$ then $(Z,\Delta)$. The package already ships cross-fitted
`LTMLE` and `SDR` from Theorem 3 (verdicts (f), (p)). MSM: a fixed full-rank projection over the
cross-fitted cells, as verdict (l). Incremental: Kennedy (2019) and Kim, Kennedy and Naimi (2021),
Theorem 5.1 under dropout (cited by verdict (r); **not re-read here**). The risk-ratio tilt reads
the observed mechanism, so it keeps the derivative term (verdict (s), Lemma 3); censoring adds only
the observation factor. Each target is a base result applied to a recoded exposure, so the steps
are "the base result's own argument" plus the chain rule with the observation factor. The roadmap
already asks for a per-target source audit. Verdict: move with readiness "source audit".

**F21.f follow-ups.** Fold-evaluated construction: published support (Zheng and van der Laan 2010,
§2 point estimate and Theorem 1) plus an indicator reduction. Supplied split plans: no new theory;
the base assumes $B_n$ uniform on a finite support and independent of the data, which the
package's generator-record check enforces elsewhere (`cv-tmle.md` "Reusable outer split plans").
Bounded-continuous stacked natural course: the shipped arm-indexed bounded-continuous transform,
by an indicator reduction ($\Delta$ as the treatment). Strata: a finite partition. None needs theory.

### 4. Verdicts

| sub-claim | verdict |
| --- | --- |
| F21.a fold-specific targeting, MAR | move: natural extension |
| F21.b repeated-split median, MAR | move: natural extension (confidence lowered because Corollary 3.3 was not re-read here) |
| F21.c cross-fitted missing treatment, `TMLE` | move: natural extension |
| F21.d cross-fitted `DRTMLE` with `delta=` / missing treatment | move: natural extension of the shipped cross-fitted `DRTMLE`, conditional on that construction's own standing |
| F21.e shift, tilt, incremental, regime, MSM, CDE, cross-fitted, MAR | move: natural extension; readiness source audit per target |
| F21.f four follow-ups | move: published support / no new theory / natural extension (not theory stops) |

Comparator: zEpid 0.9.1 covers the complete-outcome fold-targeted construction at two folds and
the median aggregation layer; `lmtp` 1.5.4 covers part of F21.e but fits a training-fold
fluctuation, so it compares a different construction. Neither decides a verdict.

### 5. Action

Proposed main-roadmap row **"Missing-outcome CV-TMLE variants"**, milestone after beta (B5 if a
beta analysis needs it), readiness "natural extension" (F21.a-d, f) and "source audit" (F21.e).
Contract:

- Target: the shipped MAR arm means, contrasts, `ey_obs`, PAR, PAF; for (e) the in-sample MAR
  targets of each axis.
- Assumptions: MAR given $(A,W)$ (and $W$ for $\Delta_A$); composite positivity per fold; training
  fits consistent in $L_2(P_0)$; product-rate remainder per fold; $V$ and $S$ fixed; folds drawn
  independently of the data.
- Estimating equations: (a) $P^1_{n,v}[\Delta1\{A=a\}/(g_v\pi_v)\,(Y-\bar Q_v(\epsilon_v))]=0$ in each
  fold; (b) the shipped per-draw equation, median point, median of $\hat\sigma_r^2+(\hat\psi_r-\tilde\psi)^2$;
  (c, d) the composite $g_{c,a}$ as the product of fold-local factors; (e) Díaz et al. (2023) §5.2 with
  exposure $(A,\Delta)$.
- Inference: stitched-curve variance (a); split-adjusted median variance (b); joint covariance,
  contrasts and bands stay refused for $S>1$.
- Evidence: nonzero witnesses that fail when (a) a pooled $\epsilon$ replaces $\epsilon_v$, (b) the
  displacement term is dropped, (c) the $\pi_A$ factor is dropped; a registered cell for each of
  (a), (b), (c) and for each axis of (e); (d) inherits the cross-fitted `DRTMLE` evidence plus a
  composite cell.

Inherited conditions: those of the stacked contracts (`docs/references.md` lines 430-470) and of
verdict-page parts (a), (b), (f), (l), (p), (r) as each step uses them.

Refusal changes: `tmle.py:2105-2114`, `composite.py:505`, `tmle.py:1962`, `tmle.py:2861` cite the
new row and keep their remedy ("Set repeats=1", "targeting_scheme='pooled'", "Pass cross_fit=False").
`drtmle.py:1170` gains the row citation. Separately, `learned.py:404` should cite X11 or F27, not
F21, because a learned rule with missing outcomes is a learned-rule question.

---

## F2. Targeted bootstrap inference

### 1. Claims and refusals

| sub-claim | raising code and verbatim text | test | status |
| --- | --- | --- | --- |
| F2.a the ordinary full-refit bootstrap (`n_bootstrap=`) | none; shipped. `src/cleverly/inference/bootstrap.py:1-13` docstring: "a targeted bootstrap is a distinct construction, which docs/roadmap.md F2 holds open"; `base.py:1655` comment | — | percentile interval licensed by `POINT_BOOTSTRAP_INFERENTIAL` (`tmle.py:465-469`) and `LICENSED_BOOTSTRAP_DESIGNS`; diagnostic kinds under the `X20-bootstrap` red-cell owner (roadmap l. 503, 559) |
| F2.b the full-refit bootstrap on `NaturalCourseMean`, PAR, PAF with missing outcomes, **in sample and cross-fitted** | `tmle.py:2219-2223`, `_resolve_natural_course_contract`: prefix "NaturalCourseMean, PAR and PAF with missing outcomes currently support ordinary TMLE and, for point estimates, the per-arm outcome-adaptive CTMLE under their audited implementation contracts; " + "set n_bootstrap=0; no audited bootstrap result covers this fit (F2 in docs/roadmap.md)". The check has no `cross_fit` guard. `scope-and-refusals.md:141` cites F2 for both columns | `tests/unit/test_natural_course_boundary.py:108-114` | refusal |
| F2.b' the same on the cross-fitted arm-indexed contract | `tmle.py:2130-2134`: "no audited result covers bootstrap inference. Set n_bootstrap=0 (Inference(n_bootstrap=0))" | `test_arm_indexed_stacked_mar.py` | refusal, no F2 citation |
| F2.c a targeted bootstrap: resampling from a targeted estimate of the law, or retargeting per replicate with tuning held fixed | no request reaches it | — | none |

### 2. Sources read

| source | version | locators | quote |
| --- | --- | --- | --- |
| Coyle and van der Laan (2018), "Targeted Bootstrap", ch. 28, pp. 523-539, *Targeted Learning in Data Science* | **abstract only** (paywalled); no verdict weight | abstract | "One setting in which it fails to work in the manner it is typically applied is in the framework of targeted learning"; "designed to be consistent for the first two moments of the sampling distribution" |
| Cai and van der Laan (2020), *Int J Biostat* 16(2), DOI 10.1515/ijb-2017-0070 | arXiv:1905.10299 (dated 2020-02-12) | §3, §3.1, §3.3, Theorem 4, §3.6 | rows are "n i.i.d. draws from the empirical measure"; "in the bootstrap distribution the choice $C = C_{n,cv}$ ... is treated as fixed"; retargeting "with score $D^*(Q_n^{\#}, G_n^{\#})$ at $\epsilon = 0$"; Thm 4: "the standardized bootstrapped TMLE converges to $N(0, \sigma_0^2)$" conditional on $P_n$ |
| Tang and Westling (2024), *Consistency of the bootstrap for asymptotically linear estimators based on machine learning* | arXiv:2404.03064v2 | §2.3, Theorem 3.4 (B1-B3), §3.3, §3.4.1 Theorem 3.9, §3.4.2 Theorem 3.12 | "Condition (B2) requires conditional weak consistency of the bootstrap nuisance estimator"; covers percentile and percentile-t; on Coyle and van der Laan: "it is sufficient that means of products or squared differences" of influence functions be consistent; cross-fitting is not treated; "cross-validation may not perform as expected" under the empirical bootstrap |

Search log: "targeted bootstrap van der Laan Coyle" (chapter page, Tang and Westling); "Jeremy Coyle
dissertation targeted bootstrap" (found Chaffee 2012 dissertation instead: no bootstrap chapter);
no open copy of chapter 28 found.

Reconciliation: `references.md` line 1220 cites Cai and van der Laan correctly from
arXiv:1905.10299. Coyle and van der Laan (2018) and Tang and Westling (2024) are not in
`references.md`; add both (the first labelled abstract-only).

### 3. Route analysis

| sub-claim | analysis |
| --- | --- |
| F2.a | shipped; not a stop. The grid row should not describe it. |
| F2.b | the request is the shipped full-refit bootstrap applied to a shipped fit. It adds no construction; what is missing is a registered measurement for this target, as `POINT_BOOTSTRAP_INFERENTIAL` and `LICENSED_BOOTSTRAP_DESIGNS` require for every other kind. The citation to F2 is a misattribution: no targeted bootstrap is requested. Evidence-only gap. Tang and Westling (2024), Theorem 3.4, gives general conditions for an in-sample estimator's bootstrap (not cross-fitted); the stacked cross-fitted case is still covered only by the package's evidence rule, as for every shipped cross-fitted bootstrap kind |
| F2.c | published constructions exist. Cai and van der Laan (2020) specify exactly what is fixed (the HAL norm bound), resampled (rows), refitted (HAL under that bound), retargeted (the TMLE update) and the sampling law (Theorem 4) for HAL-based TMLE. The package has no HAL learner (grep of `src/` finds none), so this is an established method behind an API gap. Coyle and van der Laan (2018) is a published construction the review could not read. Neither is a missing-theory case. |

### 4. Verdicts

| sub-claim | verdict |
| --- | --- |
| F2.a | not a stop; leaves the grid |
| F2.b | evidence-only gap: move to an evidence row (not a theory stop) |
| F2.c HAL-TMLE bootstrap | move: established method (Cai and van der Laan 2020), behind a HAL learner |
| F2.c Coyle-van der Laan targeted bootstrap | move: readiness "pending source read" (the chapter is the published construction; not open access) |

### 5. Action

- Delete F2 from the grid.
- F2.b: re-cite `tmle.py:2221-2222` and `scope-and-refusals.md:141` to the `X20-bootstrap` owner or a
  new evidence row "Full-refit bootstrap for missing-outcome natural-course targets" (after beta,
  "no new theory"): a registered cell for `ey_obs`, PAR, PAF with missing outcomes, in sample first,
  then stacked. Message keeps its remedy "set n_bootstrap=0". The arm-indexed refusal `tmle.py:2132`
  should cite the same row.
- F2.c: one main-roadmap row "Targeted bootstrap" (after beta, "published support; pending source
  read"), with two parts: (i) the HAL-TMLE bootstrap of Cai and van der Laan, contingent on a HAL
  learner; (ii) the Coyle and van der Laan procedure after a first-hand read. Contract: the fixed
  tuning, the resampling law, the per-replicate retargeting, the standardized percentile interval of
  Theorem 4, and a registered study. The `bootstrap.py` docstring and `base.py:1655` comment cite the
  new row.

---

## F28. Finite-sample limits of clustered intervals

### 1. Claims and coupling

The status: `few_cluster_plugin` (`src/cleverly/_inference_status.py:262-291`, `reopened_by="F28"`).
Verbatim reason (excerpt, l. 264-277): "A clustered fit reports no confidence interval, no p-value
and no standard error when it reads fewer than 10 clusters with positive weight mass, in the fit or
in one reported baseline stratum, or fewer than 20 on a longitudinal fit. ... F28 in
docs/roadmap.md owns fits below their floor and the open small-sample work." Constants:
`FEW_CLUSTER_THRESHOLD = 40` (l. 65), `MINIMUM_INTERVAL_CLUSTERS = 10` (l. 71),
`MINIMUM_LONGITUDINAL_INTERVAL_CLUSTERS = 20` (l. 76). Pinned by
`tests/unit/test_few_cluster_reference.py:204, 286`, `test_cluster_status.py`,
`test_longitudinal_cluster_status.py`, `test_inference_status_registry.py`. A `CapabilityError` on
`ci`/`pvalue`/`std_error` follows from the status (inference.md l. 107).

Coupling to update together: `docs/technical-reference/inference.md:107` (status table, links F28)
and `:306`; `cv-tmle.md:439`; `longitudinal-tmle.md:907`; the red-cell owner `F28` in
`tests/studies/evidence/red_cells.py:475`, `docs/technical-reference/method-evidence/red-cells.md:100,
129-137`, and roadmap "Red-cell owners" l. 48 and l. 82 (9 cells: the fold-evaluated covariate pair
of `clustered-unequal-cvtmle`, three `tmle_cv_evaluation__unequal_informative` bias cells, four
`drtmle_crossfit` `iid_t_control` cells). Renaming or splitting F28 must move `reopened_by`, the
status table link, and the red-cell owner id in one change. RM43 adds no status and no reason code
(RM42 owns those).

| sub-claim | kind |
| --- | --- |
| F28.1 intervals at 4-9 clusters (point), 4-19 (`LTMLE` in sample) | registered measurement |
| F28.2 cross-fitted `LTMLE` at 4-19 clusters | registered measurement |
| F28.3 fold-evaluated df rule $t(\min(J-2,J-V))$ at $J\ge40$ | registered measurement (red-cell pair) |
| F28.4 calibration of the centered fold cluster variance at 2-6 clusters per fold | registered measurement |
| F28.5 fold-evaluated point at informative unequal sizes, few clusters per fold | estimator design plus measurement (3 red cells) |
| F28.6 calibrated cross-fitted `DRTMLE` cluster variance, or a redesigned IID control | measured miscalibration plus study design (4 red cells) |
| F28.7 complex nuisance learners at about 20 clusters | registered measurement |
| F28.8 a small-sample reference other than $t_{J-2}$ | see below |
| F28.9 intervals below 4 clusters | see below |

### 2. Sources read

| source | version | locators | quote |
| --- | --- | --- | --- |
| Nugent, Marquez, Charlebois, Abbott and Balzer (2024), *Biostatistics* 25(3):599-616 | arXiv:2208.09508 (August 2022; version number not printed) | §2.2; Introduction; §3.1 Discussion | "we recommend using the Student's t distribution with N-2 degrees of freedom as a finite sample approximation", for "CRTs with fewer than 40 clusters randomized (N < 40)", citing Hayes and Moulton (2009); no derivation; treatment is cluster-level ("whether the cluster was randomized to the intervention") |
| Benitez, Petersen, van der Laan, Santos, Butrick and Balzer (2023), *Stat Med* 42(19) | arXiv:2110.09633v3 (2022-11-01) | §3.1.2, §3.2.1, §2 | "we recommend using the t-distribution with J − 2 degrees of freedom"; "a finite sample approximation to the normal distribution"; no derivation, no lower limit; treatment cluster-randomized |
| Wang, Park, Small and Li (2024), *JASA*, DOI 10.1080/01621459.2023.2289693 | arXiv:2210.07324v3 (2023-07-19) | Remark 3 (§4.2); §5.1; Assumption 1(b) | Remark 3 in full: "the efficiency gain typically requires at least a moderate number of clusters"; "This finite-sample bias can be potentially alleviated by using parsimonious parametric working models"; §5.1 uses variance $\times m/(m-5)$ and $t_{m-5}$, after MacKinnon and White (1985); simulations at $m=30$ and $m=100$ |
| Fang, Wang, Hu and Li (2025), *Estimands and doubly robust estimation for CRTs with survival outcomes* | arXiv:2510.08438 (HTML, 2025-10-10) | §3.3, §1 | "we employ the cluster jackknife method, a resampling approach that iteratively omits one cluster"; justified by citation to Bell and McCaffrey (2002) and by simulation; cluster-level treatment |

Search log: "small-sample bias-corrected variance doubly robust cluster randomized few clusters TMLE
2024 2025" (extended); found Fang et al. (2025, read), PMC10425901 (three-level CRT, behind the PMC
captcha: not read), PMC4268228 (bias-corrected sandwich for GEE, not read). No source derives a
small-sample reference for a TMLE curve with a row-level treatment.

Reconciliation with the package: `natural-extension-verdicts.md` part (g) says "Wang, Park, Small and
Li (2024), Remark 3, recommend machine learning at about 100 clusters and parsimonious parametric
models at about 20"; F28's table says "caution against complex working models at $m = 20$". Remark 3
in arXiv v3 names no cluster count, and the simulations use $m=30$ and $m=100$. Check the published
JASA text; if it matches v3, correct both sentences to quote Remark 3 without counts.

### 3. Route analysis

F28.1-F28.7: the shipped $t_{J-2}$ rule is itself a recommendation in both sources, with no derivation
and no lower bound, adopted by the package on its registered evidence. The cluster-as-unit step is
shipped (verdict (g)). Extending the same construction to 4-9 (or 4-19) clusters, or adding a df
rule at $J\ge40$, or recalibrating a variance, uses no new argument; each needs only its registered
study. F28.5 is a different point construction (a size-weighted fold average), which is linearity
with known weights plus a study; the stacked report is the remedy today. F28.6 is a measured
miscalibration of a shipped variance; the red-cell owner already holds it. None is a theory stop.

F28.8: any finite-sample reference is asymptotically equivalent to the normal as $J\to\infty$, so
choosing one needs no new limit theorem. The shipped $t_{J-2}$ has no derivation either. A jackknife
or CR2-type variance with a $t$ reference (Fang et al. 2025, §3.3) is a published heuristic for DR
estimators in CRTs. Acceptance is an evidence question: a registered study at the cluster counts
claimed. Not a theory stop.

F28.9: at $J\le3$ the $J-2$ reference has at most 1 df; at $J=2$ the centered cluster variance has 1
df and $t_0$ does not exist. With a fixed handful of independent clusters and arbitrary dependence
inside each, no independent-cluster limit argument applies. That is the Eligibility failing example
"arbitrary dependence between units" (and an asymptotic argument with a fixed number of units). At
$J=3$ a $t_1$ interval is a construction plus a measurement; at $J\le2$ a new argument is needed.

### 4. Verdicts

| sub-claim | verdict |
| --- | --- |
| F28.1-F28.4, F28.7 | evidence-only gap: move to an evidence row |
| F28.5, F28.6 | evidence-only (with a declared design change): move to an evidence row; red cells stay with their owner |
| F28.8 | evidence-only: move (a candidate reference plus a registered study) |
| F28.9, $J=3$ | evidence-only |
| F28.9, $J\le2$ | keep: new argument needed (arbitrary dependence; fixed number of units) |

### 5. Action

Main-roadmap row **"Few-cluster interval evidence"** (after beta, "no new theory"): registered
studies for (1) $t_{J-2}$ at 4-9 clusters for `TMLE`/`DRTMLE` and 4-19 for `LTMLE` in sample and
cross-fitted, with the conditioning on runnable draws declared before the run (the 4-cluster probe
lost 0.25% to 9% of draws); (2) the fold-evaluated df rule at $J\ge40$; (3) the fold cluster variance
at 2-6 clusters per fold; (4) a size-weighted fold-evaluated point; (5) a cross-fitted `DRTMLE`
cluster variance or a redesigned IID control; (6) a data-adaptive learner arm at 20 to 30
clusters; (7) optionally a jackknife reference beside $t_{J-2}$. Each study is its own cell family;
each passes before its floor moves. `few_cluster_plugin` keeps `reopened_by` pointing at this row,
and the red-cell owner id moves with it.

Grid text for the kept part: missing result "an inference argument with two or fewer independent
clusters"; current boundary "`few_cluster_plugin` below the registered floor". Kind: arbitrary
dependence.

---

## F31. Inference at a boundary node estimate

### 1. Claims and refusal

Status `constant_node_plugin` (`_inference_status.py:293-320`, `reopened_by="F31"`;
`CONSTANT_NODE_STATUS` l. 326). Verbatim reason (l. 295-306): "A longitudinal parameter reports no
confidence interval, no p-value and no standard error when a node regression of its recursion read
a constant target, such as a grid node at which no follower of the regimen had the event. ... The
node's term of the influence curve is then identically zero, although the true hazard there can be
positive, so the plug-in standard error leaves that node's variance out. ... F31 in docs/roadmap.md
reopens this when a result supplies an interval at a boundary node estimate." Pinned by
`tests/unit/test_event_free_node.py:165-174`, `test_inference_status_registry.py`,
`tests/e2e/test_point_survival.py`. Coupled to `inference.md:108` and `longitudinal-tmle.md:554`.

| sub-claim | |
| --- | --- |
| F31.a an interval for a parameter whose recursion reads a node fitted as constant 0 or 1 | |
| F31.b a simultaneous band that includes such a parameter | |

### 2. Sources read

| source | version | locators | quote |
| --- | --- | --- | --- |
| Andrews (1997/1999), *Estimation when a parameter is on a boundary*, Cowles DP 1153; *Econometrica* 67(6):1341-1384 | **abstract only** (RePEc page; the PDF fetch failed); no verdict weight beyond its stated premise | abstract | the asymptotic distribution of extremum estimators "when the true parameter lies on the boundary of the parameter space" |
| Benkeser (2015), UW dissertation (survtmle's theory) | UW ResearchWorks PDF, Chapters 1-2 only | §1.5, §1.6.3, §2.2, §2.4 | only the influence-curve Wald interval; "If estimators perform erratically when events are rare, we may expect the enforcement of bounds to decrease the variance"; nothing on a zero hazard estimate |

Search log: "targeted maximum likelihood zero events confidence interval hazard estimated zero";
"Benkeser Carone Gilbert improved estimation cumulative incidence rare outcomes" (PMC5436729
behind the captcha: not read, no weight); "Andrews estimation when a parameter is on a boundary".
No `ltmle` or `survtmle` publication found that constructs an interval at a zero-event node; the
roadmap already records that `survtmle` reads such a node the same way.

### 3. Route analysis

Two regimes, neither carried by a standard step:

- Truth interior (hazard $h>0$ fixed). The probability of a zero-event node decays exponentially in
  the risk-set size, so the shipped first-order interval is asymptotically valid. The withheld
  interval is a finite-sample defect of the plug-in variance, not an asymptotic gap.
- Rare events with $h_n\to0$ at rate $1/n$ (the regime where zero-event nodes persist). The node's
  count has a Poisson limit, the estimator is not asymptotically normal, and the recursion composes
  that non-normal term with normal terms. Andrews' boundary theory assumes the *true* parameter is on
  the boundary, which is not this case.

A hybrid interval (an exact one-sided Clopper-Pearson bound at the node combined with the curve of
the other nodes) needs a joint coverage argument for a nonlinear recursion. No standard step (the
delta method needs a smooth function of asymptotically normal inputs; a stack needs asymptotic
linearity) carries it. Failed condition: "no new fundamental argument" (an asymptotic argument of a
new kind, for a non-regular rare-event regime). A conservative Bonferroni-type construction would
still need monotonicity of the parameter in the node hazard through the targeted recursion, which
no source states.

### 4. Verdicts

| sub-claim | verdict |
| --- | --- |
| F31.a | keep: new argument needed (asymptotic, non-regular rare-event regime) |
| F31.b | keep: same |

### 5. Action

Rescoped grid text: missing result "an interval construction, with a coverage argument, for a
longitudinal TMLE parameter when a node's event count is zero, in a rare-event regime where the
node estimate is not asymptotically normal"; current boundary unchanged (`constant_node_plugin`).
Kind: regularity/asymptotic. Note in the contract that the fixed-hazard asymptotics already hold and
that the stop is about finite-sample honesty; an evidence row could later license a conservative
construction only together with its argument.

---

## F7. Time-respecting cross-fitting

### 1. Claim and refusal

Scope per the owner's plan (addendum item 4): dependent calendar series, where rows are not
exchangeable units. Customer trajectories as iid units are not F7; their longitudinal folds split
units (`crossfit.py` blocked message).

| sub-claim | raising code and verbatim text | test |
| --- | --- | --- |
| F7.a blocked temporal folds | `src/cleverly/learners/crossfit.py:1485-1495`, `refuse_scheme`: "blocked temporal folds are not implemented. A contiguous-in-time split is perfectly expressible as a fold assignment -- what is missing is the ordering it would need. CausalData declares an outcome, a treatment, baseline covariates and a cluster, and no node carries a time index; ..." | `tests/unit/test_learners.py:440-442` |
| F7.b rolling-origin folds | `crossfit.py:1496-1504`: "rolling-origin folds are not implemented, and not for want of a time index. Their training sets are nested prefixes ... A rolling origin needs a different storage contract, not a different splitter." | `test_learners.py:444-449` |

Neither message cites F7. `docs/user-guide/methods-learners.md:182-185` and
`scope-and-refusals.md:69` describe them. No inference status.

### 2. Sources read

| source | version | locators | quote |
| --- | --- | --- | --- |
| van der Laan and Malenica (2018), *Robust estimation of data-dependent causal effects based on observing a single time-series* | arXiv:1809.00734v1 | §2.1, §4.1, Theorem 1 (§3), §5.2 | the target is data-dependent: "is a data dependent target parameter since its value depends on the realized" contexts; proof: "By the martingale central limit theorem"; "conditional (strong) stationarity assumption"; initial fits by online super learner and a "recursive, hybrid, or rolling cross-validation scheme" |
| Ballinari and Wehrli (2024), *Semiparametric inference for impulse response functions using DML* | arXiv:2411.10009v2 (HTML dated 2024-11-18) | §3.3 Procedure 2, §3.4.1, Assumptions 1, 3, 5, Theorems 4-5 | "removing a block of $k_T$ coordinates between them"; Assumption 3(i) "weakly stationary" with $\alpha$-mixing; Theorem 5 Newey-West variance; no TMLE |
| Semenova, Goldman, Chernozhukov and Taddy, *Estimation and inference on heterogeneous treatment effects in high-dimensional dynamic panels under weak dependence* | arXiv:1712.09988v6 (2022-12-11) | Definition 2.1, Example 5, Theorems 3.1, 3.3 | K-fold splitting by time blocks, nuisances "using only $I_k^c$"; weak dependence "under plausible $\beta$-mixing conditions"; variance by "White cluster-robust estimator" over independent panel units |

Search log: "Ballinari Wehrli DML time series"; van der Laan and Malenica arXiv; Semenova et al.
Reconciliation: none of the three is in `references.md`; add them if the grid cites them.

### 3. Route analysis

- For exchangeable units, a time-ordered fold assignment is a data-independent partition and needs no
  theory; it also buys nothing, so it is not a capability gap. It is out of F7's scope.
- For a dependent calendar series, published results exist for related estimators: DML with gapped
  blocks under stationarity and mixing (Ballinari and Wehrli 2024, Theorem 4), DML on panels with
  independent units and time blocks (Semenova et al.), and a single-series TMLE of a data-dependent
  context-specific target under a martingale CLT (van der Laan and Malenica 2018, Theorem 1).
  None covers the package's targets (population means under iid sampling) on a dependent series: the
  first changes the estimator (DML, not a targeted plug-in) and the variance (HAC), the third changes
  the target. Carrying any of them to the package needs a new data model (a time index, stationarity,
  mixing), a gapped split, a long-run variance, and an argument that the targeting step's pooled
  $\epsilon$ is negligible under mixing. "A cluster as the unit" does not apply (one series), and no
  other standard step carries dependence. Failed condition: "no new fundamental argument"; kind:
  dependence. These are mixing results, not arbitrary dependence, so the research-queue label should
  read "serial dependence (mixing)".
- F7.b is also an engineering gap: nested training windows break the one-fold-per-row storage
  contract. That part is not theory.

### 4. Verdict

Keep: new argument needed (dependence). Confidence high. The panel case with many independent units
and time-blocked folds (Semenova et al.) reduces to a cluster as the unit and is already the
`id=` path; note it, do not open a row.

### 5. Action

Rescoped grid text: missing result "a TMLE result for a dependent calendar series: the time-indexed
data model, a gapped split, the targeting step under mixing, and a long-run variance; Ballinari and
Wehrli (2024) give the DML analogue"; current boundary "iid and grouped cross-fitting only; customer
trajectories split by unit". Kind: serial dependence. Placement: later beta work per the owner's
plan. The two refusal messages may cite F7.

---

## Summary

| row | sub-claim | verdict | confidence | deciding source |
| --- | --- | --- | --- | --- |
| F21 | a fold-specific targeting, MAR | move: natural extension | medium-high | Zheng and van der Laan (2010) WP 273, Thm 1 cond. A2 p. 8; Hubbard et al. (2016) Thm 1 |
| F21 | b repeated-split median, MAR | move: natural extension | medium | Chernozhukov et al. (2018) Cor. 3.3 (not re-read; AER 2017 §III read) |
| F21 | c cross-fitted missing treatment, `TMLE` | move: natural extension | high | shipped stacked contract + composite indicator (verdict (a)) |
| F21 | d cross-fitted `DRTMLE` `delta=` / missing treatment | move, conditional on the shipped cross-fitted `DRTMLE` | low-medium | `dr-tmle/targeting.md:174` ("Cross-fitting is not in the theorem") |
| F21 | e shift, tilt, incremental, regime, MSM, CDE cross-fitted MAR | move: natural extension; source audit per target | medium | Díaz et al. (2023) arXiv v4 §3, §5.2, Thm 3 |
| F21 | f four stacked follow-ups | move (not theory stops) | high | Zheng and van der Laan (2010) §2 |
| F2 | a full-refit bootstrap | not a stop | high | `bootstrap.py` docstring |
| F2 | b natural-course `n_bootstrap` refusal | evidence-only gap: move | high | `POINT_BOOTSTRAP_INFERENTIAL` rule |
| F2 | c HAL-TMLE bootstrap | move: established method (API gap) | high | Cai and van der Laan (2020) Thm 4 |
| F2 | c Coyle-van der Laan targeted bootstrap | move: pending source read | medium | Coyle and van der Laan (2018), abstract only |
| F28 | 1-7 floors, df rule, fold variance, fold point, `DRTMLE` variance, learners | evidence-only: move | high | Nugent et al. (2024) §2.2 (a recommendation, no derivation) |
| F28 | 8 other small-sample reference | evidence-only: move | medium | Fang et al. (2025) §3.3 |
| F28 | 9 at $J=3$ / $J\le2$ | evidence / keep (arbitrary dependence) | medium | Eligibility failing example |
| F31 | a, b | keep: new argument (non-regular rare-event regime) | medium | none found; Andrews abstract shows boundary theory assumes the truth on the boundary |
| F7 | a, b dependent calendar series | keep: new argument (serial dependence) | high | Ballinari and Wehrli (2024) Thm 4 is DML, not TMLE |
