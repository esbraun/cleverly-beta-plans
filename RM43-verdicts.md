# RM43 consolidated verdicts (rev 1, 2026-10-14)

Inputs: dossiers `reviews/rm43/{A,B,C,D,E}-*.md`; Opus high verdict reviews
`reviews/rm43/verdict-review-ABE.md` and `verdict-review-CD.md`. Every review finding is adopted
below. This ledger is the single source of facts (IDs, scopes, citations) for the implementation.
Where it and a dossier differ, this ledger wins.

## 1. New main-roadmap rows (IDs X47-X57; reserve in TRACKER)

| ID | title | milestone | readiness | moved sub-claims |
| --- | --- | --- | --- | --- |
| X47 | Simulated-confounding laws for point-treatment fits | after beta | natural extension | F8a; F9a, F9b, F9c; F10a, F10b; F11 (hold weights fixed); F12a, F12b; F15b, F15c; F23 (logit law; normal-score option lower confidence) |
| X48 | Longitudinal simulated-confounding replay with a time-fixed latent | B5 | natural extension | F13a narrowed |
| X49 | E-value for a controlled direct effect | after beta | natural extension | F25a, F25b |
| X50 | Further DR-TMLE compositions | after beta | natural extension (D8, D10: no new theory) | F5 D2 regimes; D5 discrete-arm MSMs; D7 natural course, PAR, PAF with missing outcomes (the four-step route in the old F5 contract); D8 `evaluation=` on the composite; D10 omitted-variable bound (owner scope choice); D12 estimated weights with a guard |
| X51 | C-TMLE point estimates for further targets | after beta | natural extension (D11: no new theory) | F5 C2 (mechanism off the path), C3 regimes, C6 discrete-arm MSMs, C8 selector missing treatment (factors off the path); F22a, F22b points with `id=`; D11 omitted-variable bound on C-TMLE |
| X52 | Parametric C-TMLE intervals | after beta | natural extension | F18a; F19a, F19d, F19c (fully parametric shared design); with `id=` under F28 rules |
| X53 | Missing-outcome CV-TMLE variants | after beta | natural extension; pending source read for the incremental and tilt axes | F21a fold targeting; F21b repeated-split median; F21c cross-fitted missing treatment on TMLE; F21e by axis; F21f the four stacked follow-ups |
| X54 | Small-sample evidence for clustered intervals and boundary nodes | after beta | no new theory | F28 items 1-8 (evidence-only); F31 at a fixed law (declared node-variance construction + registered study) |
| X55 | Bootstrap extensions | after beta | published support (HAL); pending source read (Coyle) | F2b in sample with finite-dimensional nuisances; F2c HAL-TMLE bootstrap (Cai and van der Laan 2020, Theorem 4); Coyle and van der Laan targeted bootstrap (pending source read) |
| X56 | Competing-event intervention targets | after beta | published support for (a); source audit for (b), (c) | F3a eliminated competing events (Young et al. 2020); F3b separable effects, baseline covariates; F3c separable effects, time-varying common causes |
| X57 | Joint intervention axes and tilt compositions | after beta | natural extension | F17a, F17b (with the MSM-score steps for effect modifiers), F17b', F17c; F6a, F6a' point curve with plug-in spread; F6b redirection to the shipped two-node `IPSI` plan |

Into existing rows: F26b (known mechanism) into X26; F17d (learned rule beside another axis)
into X11 (c); F27 items 3, 6, 7, 8, 9, 11a, 11b into X11 as new parts; F6 mediation under a
tilt into X5.

### Row contracts (key content; the implementation writes them in STE)

- **X47.** Each law is a declaration with a stated reading, not an estimator claim.
  - F8a: a declared pairwise contrast $a$ vs $b$; the DoWhy binary tail flip applied to the two
    arms only: $g'_a=(1-s)g_a+s g_b$. Label-invariant by construction. Witness: swapping arm codes
    gives identical cells. A $K\times K$ transition is not adopted (no reading).
  - F9: the caller declares `latent_level` ("row", "cluster", or mixed with declared $\rho$). Row
    level is refused when the treatment is cluster-constant. `treatSens` multilevel code is a
    design precedent for the default level, not a base.
  - F10: block calibration over all encoded columns of one logical covariate, fitted unpenalized
    (or a full one-hot block). The shipped helper's default L2 penalty breaks reference
    invariance, so the contract changes the fit. Witness: relabelling the reference level gives
    the same strength.
  - F11: hold the supplied weights fixed for every estimated-weight fit; each cell targets the
    fit's weighted population (probability weights: $E[w\,h(W,A',Y')]$). Regenerating weights is
    not adopted (defines no population). Readiness: no new theory.
  - F12a/b: outcome-axis cells, and a declared $W$-only response mechanism
    ($\Delta\perp(A',Y')\mid W$, so MAR holds given $(A',W)$).
  - F15b/F15c: outcome-axis cells; an intermediate-axis law that flips or shifts $Z$ in the latent
    tail and shifts $Y$ with $A$ held ($g_{Z'}=(1-s)g_Z+s(1-g_Z)$). Witness: $A$ unchanged; a
    mutation that flips $A$ fails.
  - F23: shift the outcome on the logit scale of the declared `q_bounds`; values stay inside;
    identity at zero strength; report the share of rows at a bound (they never move).
  - No interval claim; RM42 may label the surface.
- **X48.** One time-fixed latent shared by every treatment node, the DoWhy law per node, on
  uncensored terminal-outcome fits whose panel has no time-varying covariate after the first
  treatment node. Censoring, survival outcomes, post-treatment covariates and time-varying
  latents stay in F13 (identification).
- **X49.** Target: the package's CDE risk ratio between arms $a, a'$ at fixed $Z=z$. Bias of the
  ratio splits into one factor per arm (an identity). Each factor is bounded by the Ding and
  VanderWeele (2016, *Epidemiology*) bounding factor (eAppendix Proposition A.2), with strengths
  defined as suprema over $w$; the cell ratio $\sup_u P(u\mid A=a,Z=z,W)/P(u\mid W)$ mixes $U$-$A$
  and $U$-$Z$ association and is named as such. Smith, Mathur and VanderWeele (2021) Result 1
  ($BF_s$, a per-arm product) is the structural precedent. Inversion with equal strengths: the
  ordinary E-value of $\sqrt{RR}$. OR and Gaussian conversions keep their approximation label.
  Witness: a nonzero finite law where a single bounding factor fails and the product holds; a
  wrong-arm control.
- **X50.** Base: Benkeser, Carone, van der Laan and Gilbert (2017), Theorem 1, in sample. D2: the
  indicator reduction to $1\{A=d(W)\}$, a known stochastic policy as a known $W$-tilt per arm. D5:
  a fixed full-rank projection of the arm or regime means. D7: Theorem 1 with $\Delta$ as the
  treatment and $(A,W)$ as covariates, then a stack, linearity for PAR and the delta method for
  PAF; the four steps and the `drtmle` constant-treatment comparison of the old F5 contract; one-
  wrong cells declared from the case table. D8: a diagnostic only. D10: the shipped plug-in bound
  recentred on the DR-TMLE point, stated under a consistent mechanism; an owner scope choice.
  D12: the conditional reading of weights does not use efficiency, so it covers the fixed-weight
  DR-TMLE curve; reopens `estimated_weight_plugin` for `DRTMLE`.
- **X51.** Points only; every fit keeps `working_mechanism_plugin` or `generated_design_plugin`.
  C2 and C8 keep the observation factors full-covariate and off the selection path, as the shipped
  selector does; putting them on the path is out of scope. C3 indicator reduction, C6 projection.
  F22a/b: a cluster as the unit with whole-cluster folds, inheriting the fixed-limit assumption
  for the selected mechanism (van der Laan and Gruber, WP 246, Section 4) and verdict (o).
- **X52.** Base: a stacked estimating equation (Saul and Hudgens 2020) over every parameter of a
  fully parametric fit: the GLM outcome $\beta$, the design or candidate mechanism $\gamma$, the
  fluctuation $\epsilon$ and $\psi$. The sandwich supplies the generated-design term $c$ and every
  other term; no condition (v) or (iii). Conditions: unpenalized parametric learners read off the
  fit's own learners (X26 precedent); `g_bounds` inactive at the limit; coverage of $\psi_0$ needs
  the outcome GLM correct (or the candidate mechanism equal to $g_0$); otherwise the interval
  covers the pseudo-true limit. Regular in the declared outcome model; no claim over the
  nonparametric model. Witnesses: separate nonzero laws for the $c_Q$ and $c_g$ terms; a mutation
  that drops the $\epsilon$/$\gamma$ terms at a law where the design limit differs from the
  projection. Registered study needed. Clustered version: a cluster as the unit, F28 rules.
- **X53.** (a) fold targeting: Zheng and van der Laan (2010), WP 273, Theorem 1 with the
  composite-indicator reduction; the coefficient is fit on validation rows. (b) median over a
  fixed number of splits: each draw is $\psi_0+P_nD+o_P(n^{-1/2})$ with common deterministic
  nuisance limits, so the median is too (no independence between draws needed); the split-
  dispersion term is $o_P(n^{-1})$, so its benefit is a finite-sample evidence claim. (c) a
  product of fold-local factors for a missing treatment. (e) shift, regime and CDE: Díaz,
  Williams, Hoffman and Schenck (2023), Theorem 3, with $(A,\Delta)$ as the exposure; MSM adds the
  projection; incremental and risk-ratio tilt: pending source read (Kennedy 2019; Kim et al.
  2021), because Díaz et al. Theorem 2 assumes $d$ does not depend on $P$. (f) the four stacked
  follow-ups of the old F21 contract, each with its own contract and evidence.
- **X54.** No new limit theorem: the cluster-as-unit theory is the same at 4 clusters as at 10.
  Registered measurements reopen: intervals at 4-9 clusters (4-19 for `LTMLE`, in sample and
  cross-fitted); a fold-evaluated degrees-of-freedom rule at 40+ clusters; another small-sample
  reference; the fold-evaluated variance at few clusters per fold; a fold-evaluated point at
  informative unequal sizes; a calibrated cross-fitted `DRTMLE` cluster variance; complex learners
  at about 20 clusters. F31 at a fixed law: a zero-event node has exponentially small probability
  at any law with interior hazards, so an interval that differs from the ordinary one only on that
  event is valid at every fixed law under the shipped theorem; X54 needs a declared node-variance
  construction and a registered study where zero-event nodes are common.
- **X55.** (b) the natural-course, PAR and PAF bootstrap with missing outcomes, in sample, with
  finite-dimensional nuisances: the bootstrap of a smooth M-estimator (Tang and Westling 2024,
  Theorem 3.4), plus a registered study. (c) the HAL-TMLE bootstrap: Cai and van der Laan (2020),
  arXiv:1905.10299, Theorem 4, Section 3.6, in sample, HAL learner, $C$ fixed at the selected
  value, per-replicate update; an API gap behind a missing HAL learner. Coyle and van der Laan
  (2018): pending source read; the abstract carries no verdict.
- **X56.** (a) Young, Stensrud, Tchetgen Tchetgen and Hernán (2020), Sections 5, 6.1 (Eq. 23) and
  8.1: the competing event is a censoring event; the shipped censored `LTMLE` on a composite
  censoring indicator $1\{C_t=1,D_t=0\}$ placed after $D_t$ in the node order. (b), (c) Stensrud
  et al. (2022) identification (Section 5.2 formula (5); Section 7.2 Eq. (19) of arXiv:2004.14824v2
  for time-varying common causes) with the Wang et al. (2025) estimator under $Z_t:=D_t$ or
  $Z_t:=(L_{A_D,t},D_t)$; source audit checks: node order, the user-declared partition of $L_t$
  (dismissible components (15)-(18) cannot be checked from data), and the EIC.
- **X57.** F17: separately targeted fits on the same rows, one per axis; a fixed-dimension stack
  gives the joint curve and covariance; linearity gives cross-axis contrasts. An incremental axis
  must not share $g^*$ with a regime axis. MSM over declared regimes, shifts or tilts: the shipped
  MSM score with the arm indicator replaced by $1\{A=d(W)\}$ (indicator reduction) or $q(a\mid W)$
  (finite categorical sum); a tilt adds its mechanism term per declared $\delta$; effect
  modifiers $V$ are carried by that score, not by the finite projection step. Each composition
  reduces exactly to each standalone fit. F6a/a': the MNAR tilt's point curve
  $E[\bar Q_\gamma(d(A,W),W)]$ on a shift and on an incremental fit; at $\gamma\neq0$ the spread
  columns use the existing `plugin_std_err`/`plugin_interval_*` names (no interval claim). F6b: a
  CDE under a tilt is a two-node `IPSI` plan (tilt node, then label node $Z=z$), shipped under
  verdict (s); the refusal redirects there.
- **X11 additions.** Under C3 in its fixed-limit form (van der Laan and Luedtke 2015, Theorem 6):
  `repeats > 1` reporting the mean (not the median), by linearity over a common limit; `weights=`
  by the chain rule with a known weight (say whether the rule learner reads the weights); `id=`
  by a cluster as the unit (F28 rules); `strata=` by a finite partition after X28;
  `intermediate=` as a two-time-point rule (source audit, with X11 (b)); the omitted-variable bound
  of frozen fold rules after X9 (limits need $\sigma^2$, $\nu^2$ asymptotically linear under C3,
  or ship the point bound only); simulated confounding and `refute` with frozen fold rules through
  a new fold-evaluated replay path (reading: confounding of the value of these fixed rules).

## 2. Kept rows (the research queue) and their scoped stops

| row | kept claim | kind |
| --- | --- | --- |
| F12 | a replay of the stored estimator when the response or treatment-observation mechanism reads the treatment (an auxiliary-variable refit that reads the original $A$ would identify the perturbed law, but it is a different estimator) | identification |
| F13 | censoring or survival outcomes; panels with a time-varying covariate after the first treatment node; a time-varying latent with treatment feedback (Tan 2025 gives bounds, no law) | identification |
| F15 | the treatment axis on a fit with an intermediate (the flip makes the latent a $Z$-$Y$ confounder through misclassified $A$) | identification |
| F26 | confidence limits of the plug-in $E_n[\hat\alpha^2]$ for a learned mechanism other than X26's declared model; the shipped orthogonal `nu2_estimator="doubly_robust"` is the alternative | regularity |
| F2 | full-refit bootstrap consistency with data-adaptive or cross-fitted nuisances; a targeted bootstrap for non-HAL learners | asymptotic |
| F16 | (a) a sample estimate of Tan's bounds (Tan, arXiv:2308.15725v1, Section 3.1, "future work"); (b) its interval; (c) an omitted-variable bound or E-value on a longitudinal fit (needs a per-period latent law) | asymptotic; regularity; identification |
| F5 | C-TMLE ATT, ATC, incremental, modified treatment policies (the clever covariate reads $g$, so collaborative consistency fails), CDE (two-mechanism path; Schnitzer et al. 2020 not read first-hand: record as the open read); DR-TMLE ATT, ATC, modified treatment policies, incremental, CDE (Benkeser et al. 2017, Section 4 and Introduction, future work) | regularity/asymptotic |
| F18 | inference after the stopping-index selection | adaptive-optimum inference |
| F19 | flexible outcome learner (the term's Riesz representer reads $1/g_0$); a non-parametric shared multinomial design; the cross-fitted construction (Appendix D states no theorem); local uniformity over the nonparametric model | asymptotic; regularity |
| F21 | cross-fitted `DRTMLE` with `delta=` or a missing treatment, and `reduced_crossfit="nested"` on the composite: the pooled reduced cross-fit term [B] (`dr-tmle/targeting.md`); the nested construction is the candidate route | asymptotic |
| F22 | clustered C-TMLE intervals beyond the X52 parametric cells; needs F18 and F19 first | asymptotic |
| F7 | blocked-temporal and rolling-origin folds for a dependent calendar series (Ballinari and Wehrli 2024 give DML, not TMLE, under mixing) | serial dependence |
| F27 | an interval at an exceptional law; the full-refit bootstrap; a continuous treatment (not pathwise differentiable); a fold-evaluated `DRTMLE` learned rule; an E-value for a learned-rule contrast (no E-value of a regime contrast ships: `evalue.py:403-406`). F27 stays the owner of every red cell of `learned-rule-cvtmle-boundary`; the `weak_blip` cell is finite-sample with published support | adaptive-optimum inference; asymptotic; regularity |
| F28 | an interval below 4 clusters | arbitrary dependence (a fixed number of units) |
| F31 | the rare-event local regime ($h_n\to0$) | asymptotic |

Rows that leave the grid entirely: F8, F9, F10, F11, F23, F25, F3, F6, F17. F11c and F3d are
recorded as "not a claim of this row". F8b is recorded as not adopted.

## 3. Shipped-claim finding

`POINT_BOOTSTRAP_INFERENTIAL = True` (`tmle.py:469, 764-783`) licenses the point-treatment
full-refit bootstrap interval for every fit, cross-fitted included. Its registered study measured
in-sample fits with correctly specified nuisances, and its page says no source covers the
bootstrap here. The `LTMLE` side licenses only `end_of_study/in_sample` and `survival/in_sample`.
Decision card posted to Eric 2026-10-14 (recommended: narrow to in-sample fits in RM43; a
cross-fitted point bootstrap prints as a diagnostic). F2 records the data-adaptive learner gap.

## 4. Code and citation changes (each with a pre-fit text pin)

- Every refusal or status that cites a moved F ID re-cites the new row and keeps its failed
  condition and alternative: simulated-confounding rules F8, F9, F11, F12 (b part), F13, F15;
  `evalue.py` F25 to X49 (`test_documentation_links.py` expects `["X49"]`); F26 adds the
  `nu2_estimator="doubly_robust"` alternative and keeps `["F26","X26"]`; F6 tilt refusals
  (`missingness.py:158-189`) cite X57; the incremental-intermediate refusal (`tmle.py`) redirects to
  the two-node `IPSI` plan and cites X57; F17 refusals (`tmle.py`, `interventions/base.py`,
  `learned.py`) cite X57 (learned-rule axis: X11); F21 citations for moved targets cite X53; the
  F2 refusal at `tmle.py:2219-2223` cites X55; `learned.py:400-406` cites F27 or X11 instead of F21;
  F27 citations for moved items cite X11; DRTMLE natural-course/PAR/PAF refusal (F5) cites X50;
  C-TMLE regimes/MSM wrong-reason messages cite X51; `CTMLE(policies=[Shift])` wrong-reason message
  fixed; "treatment treatment" at `drtmle.py:755`.
- New citations where none exist: F10 categorical refusal cites X47; F16 on the two longitudinal
  refusals (`omitted_variable.py:176`, `evalue.py:361-365`); F23 stays a per-cell failure (the
  proposal of a pre-latent refusal is X47's work, not RM43's); `_MISSING_TREATMENT_REFUSAL` gets a
  text pin.
- `reopened_by`: `few_cluster_plugin` F28 to X54; `constant_node_plugin` F31 to X54;
  `estimated_weight_plugin` F5 to X50. `inference.md` table matches.
- Red-cell owner ids stay: F18, F19, F27, F28 (F28 keeps its label in the Red-cell owners table,
  with X54 named as the work).
- Docs: roadmap ADML id arXiv:2501.11868v3 to arXiv:2307.12544v2; `scope-and-refusals.md:53`
  conflict with X11(h); references.md entries for new sources; remove the RM43 row and anchor.
