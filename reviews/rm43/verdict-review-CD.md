# RM43 verdict review: groups C and D (F18, F19, F22, F5; F21, F2, F28, F31, F7)

Reviewer: adversarial statistical reviewer (Opus), 2026-10-14. Repo read-only at `bb7a0ce`.
Inputs: `reviews/rm43/C-ctmle-drtmle.md`, `reviews/rm43/D-cvtmle-bootstrap-clusters.md`,
`docs/roadmap.md` (grid, Eligibility, F-contracts), `docs/architecture-invariants.md#theory-and-comparators`,
`docs/technical-reference/natural-extension-verdicts.md`.

## Sources and code checked first-hand in this review

| item | version / locator | what I confirmed |
| --- | --- | --- |
| Benkeser, Cai and van der Laan (2020) | arXiv:1901.05056v1, Theorem 1 (Section 3); Appendix F (i)-(vi); proof of R24; Remark in Section 3.1; Sections 4.1 and 6 | Theorem 1 cites "Appendix G" while the conditions sit in Appendix F. (iii) is "$\lVert\bar G_n(\cdot\mid\bar Q_n)-\bar G_0(\cdot\mid\bar Q_n)\rVert=o_p(n^{-1/4})$". (v) bounds $\frac{d}{dv}\mathrm{pr}[A=1\mid\bar Q_n(W)=u,\bar Q_0(W)=v]$. Proof: "For $R_{24,n}$, assumption (v) allows us to apply Lemma 1". Remark: "repeating the entire procedure but switching the labeling of the treatment". Section 6: "irregular estimator". Section 4.1: standard errors "often underestimating" |
| Benkeser, Carone, van der Laan and Gilbert (2017) | PMC5793673 (formulas are images) | Section 2.1 "is a binary treatment"; Theorem 1 wording; no cross-fitting; Section 4 "future work ... other parameters"; Section 1 multiple time-point interventions as future work |
| Díaz, Williams, Hoffman and Schenck (2023) | arXiv:2006.01366v4, Section 3, Section 5.2, Theorems 2-3 | censoring as a component $A_{2,t}$ set to 1; $\epsilon$ fit "using all the data points in the sample"; Theorem 2 assumes "that d does not depend on P"; "not generally possible for random regimes d that depend on P", citing Kennedy (2019) Example 3 (IPSI) |
| Cai and van der Laan (2020) | arXiv:1905.10299, Sections 3, 3.1, 3.3, 3.4, Theorem 4 (Section 3.6) | rows drawn iid from $P_n$; $C$ "treated as fixed"; per-replicate update $\epsilon_n^\#$; Theorem 4 conclusion as D quotes |
| Tang and Westling (2024) | arXiv:2404.03064v2, Theorem 3.4 (B1)-(B3), Section 2.3 | (B2) "$\lVert\phi_n^*-\phi_0\rVert_{L_2(P_0)}=o_{P_W^*}(1)$"; cross-fitting and sample splitting are never mentioned; "cross-validation may not perform as expected" because duplicates fall in training and test folds; TMLE is not among the four constructions of Section 4 |
| arXiv:2501.11868v3 / 2307.12544v2 | abs pages | 2501.11868v3 is "Automatic Debiased Machine Learning for Smooth Functionals of Nonparametric M-Estimands". ADML is 2307.12544v2 (2026-03-18). C's citation defect is real |
| code | `_inference_status.py:176-260`, `ctmle.py:76-122, 350-360, 488-494, 1820-1847, 1862-1890, 2440-2490`, `drtmle.py:750-760, 1166-1173`, `composite.py:478-507`, `omitted_variable.py:180-200`, `tmle.py:455-470, 550-580, 764-783, 2100-2135, 2185-2225`, `inference/bootstrap.py:1-35`, `learners/crossfit.py:295-302`, `data/weighting.py:55-250`, `dr-tmle/targeting.md:160-215`, `inference.md:394-410`, `method-evidence/full-refit-bootstrap-and-derived-contrasts.md:8-15`, `tests/diagnostics/x17_generated_design/{run.py,reading.txt}`, `tests/studies/oat_per_arm_laws.py:82-97` | every file:line and message quoted in the dossiers that a verdict relies on matches, with the notes below. Probe: `CTMLE(policies=[Shift(1.0, cap=None)])` on a binary treatment raises "CTMLE strategies require a discrete treatment" (C5's wrong-reason defect confirmed) |

## Verdict table

| row | sub-claim | dossier verdict | classification | reason |
| --- | --- | --- | --- | --- |
| F18 | (a) one declared partial candidate, parametric learners | move: natural extension, partial comparator | AGREE-WITH-CHANGE | the stacked M-estimation step carries it and I verified $c_Q$ is estimable without $g_0$. Changes: state that coverage of $\psi_0$ needs $\bar Q$ correct or $g_S=g_0$ (otherwise the interval covers the pseudo-true limit), require fixed or inactive `g_bounds`, give each of $c_Q$ and $c_g$ its own nonzero witness law (see M-3) |
| F18 | (b) inference after the stopping-index selection | keep: adaptive-optimum inference | AGREE | Eligibility failing example; ADML needs a fixed oracle submodel; correctly scoped |
| F19 | (a) per-arm, parametric outcome, in sample | move: natural extension | AGREE-WITH-CHANGE (HIGH-1) | the $c$ identity is right, but the curve "Theorem 1 curve + $\hat c_a^\top\mathrm{IF}_\beta$" is complete only when the design learner is consistent for the projection (Appendix F (iii)). The package's own design learner (`cubic_logit_learner`, used by x17 and the study) is parametric and in general misspecified, which leaves a first-order $\epsilon$ term. Re-base the cell on a fully parametric stack, or keep (iii) and refuse parametric design learners |
| F19 | (b) per-arm, flexible outcome learner | keep: asymptotic | AGREE | the term's Riesz representer is $1\{A=a\}(1/g_0-1/G)$; no table step carries it |
| F19 | (c) shared multinomial design | keep: regularity | AGREE-WITH-CHANGE (MEDIUM-1) | scope the keep to non-parametric design or outcome learners. A shared fit with an unpenalized GLM outcome and an unpenalized multinomial design on the $K$ prediction columns is a finite-dimensional M-estimator, the same step as F18(a) |
| F19 | (d) per-arm composite cells, parametric outcome | move with (a) | AGREE-WITH-CHANGE | the identity $E[C_a h(W)]=E[P(C_a=1\mid W)h(W)]$ holds because every factor is regressed on $q_a$ (`ctmle.py:87-90`, verdict (o)). It inherits HIGH-1 |
| F19 | (e) cross-fitted | keep: asymptotic | AGREE | Appendix D states no theorem |
| F19 | (f) local uniformity | keep: asymptotic | AGREE-WITH-CHANGE (MEDIUM-2) | for the moved parametric cells the corrected curve is a gradient in the model where $\bar Q$ follows the declared GLM, so the estimator is regular there. State "regular in the declared outcome model; no claim over the nonparametric model", not only "pointwise" |
| F22 | (a) selector point with `id=` | move: natural extension (point only) | AGREE-WITH-CHANGE | the cluster-as-unit step carries the point. Inherit WP 246 Section 4's fixed-limit assumption for the selected mechanism, and the conditions of verdicts (f) and (g) |
| F22 | (b) oat point with `id=` | move: natural extension (point only) | AGREE-WITH-CHANGE | as (a). Inherit verdict (o)'s point conditions |
| F22 | (c) clustered interval | keep (inherits F18(b), F19) | AGREE-WITH-CHANGE (LOW-1) | the clustered versions of the F18(a) and F19(a) cells must appear in those rows' contracts, or be deferred explicitly |
| F5 | C1 C-TMLE ATT/ATC | keep: identification | AGREE-WITH-CHANGE (LOW-2) | keep is right (no table step: the clever covariate $g/(1-g)$ and the treated covariate law read $g$). The ATT is identified, so the kind is regularity/asymptotic, not identification |
| F5 | C2 C-TMLE natural course, PAR, PAF (point) | move | AGREE-WITH-CHANGE (MEDIUM-3) | the contract must fix where $\pi(A,W)$ sits. The shipped selector keeps the missingness model full-covariate and off the path (`ctmle.py:2450-2475`). With that design the natural-course estimate is an ordinary TMLE stacked beside a C-TMLE arm mean, and no collaborative derivation is needed. Putting $\pi$ on the path needs the separate derivation that `ctmle.py:1888` names |
| F5 | C3 C-TMLE regimes (point) | move | AGREE | target is a function of $Q$ and $Q_W$; indicator reduction and finite categorical sum |
| F5 | C4 C-TMLE incremental | keep: identification | AGREE | each candidate $g$ defines a different parameter (`ctmle.py:1823-1826`) |
| F5 | C5 C-TMLE modified policies | keep: identification | AGREE | same; message defect confirmed by probe |
| F5 | C6 C-TMLE discrete-arm MSMs (point) | move | AGREE | fixed full-rank projection of arm means; a declared selection criterion is needed |
| F5 | C7 C-TMLE controlled direct effect | keep, pending source audit | AGREE-WITH-CHANGE (MEDIUM-4) | the keep is correct by the rule (a two-mechanism collaborative path is no table step). Schnitzer et al. (2020) is a likely established method for the point (a two-time-point fixed exposure pattern). The synthesis must read it first-hand before it fixes the verdict |
| F5 | C8 C-TMLE selector missing treatment (point) | move | AGREE-WITH-CHANGE | state that both observation factors stay full-covariate and off the path, as the shipped selector does for a missing outcome. Otherwise C8 needs the joint path that C7's keep rejects |
| F5 | D1 DR-TMLE ATT/ATC | keep: asymptotic | AGREE | the weight $g(W)/P(A=1)$ reads the law; the chain rule with a known weight does not apply |
| F5 | D2 DR-TMLE regimes | move: natural extension | AGREE | verified: Theorem 1 applies to $(W,1\{A=d(W)\},Y)$; a known stochastic policy is a known $W$-tilt per arm; the shipped fixed-weight DR-TMLE carries it |
| F5 | D3 DR-TMLE modified policies | keep: asymptotic | AGREE | |
| F5 | D4 DR-TMLE incremental | keep: asymptotic | AGREE | Díaz et al. (2023) exclude $P$-dependent regimes |
| F5 | D5 DR-TMLE discrete-arm MSMs | move: natural extension | AGREE | each tilt $k(V)$ reads $W$ only, so it leaves $\bar Q_0$ and $g_0$ unchanged |
| F5 | D6 DR-TMLE CDE | keep: asymptotic | AGREE | |
| F5 | D7 DR-TMLE natural course, PAR, PAF | move: natural extension | AGREE | indicator reduction with $\Delta$ as the treatment, verified against Theorem 1's binary-treatment data structure; in sample only |
| F5 | D8 `evaluation=` on the composite | move: no new theory | AGREE | a remainder diagnostic, not an inference claim |
| F5 | D9 `reduced_crossfit="nested"` on the composite | re-home to F21 | AGREE-WITH-CHANGE (cross-row X-2) | nested is the construction that removes the open term [B] (`targeting.md:180-200`). Re-home it to F21(d), and treat it there as the candidate route, not as a dependency |
| F5 | D10 OVB on DR-TMLE (plug-in) | move: natural extension | AGREE-WITH-CHANGE (LOW-3) | not a theory stop. It is the shipped TMLE plug-in bound recentred on a consistent point, under a consistent mechanism. Label it "no new theory; owner's scope choice", not "natural extension". If it moves, the result states the condition |
| F5 | D11 OVB on C-TMLE (plug-in) | move, or keep as a product choice | AGREE-WITH-CHANGE (LOW-3) | as D10. A product refusal belongs in the refusal taxonomy, not in the grid |
| F5 | D12 DR-TMLE estimated weights with a guard | move: natural extension (conditional reading) | AGREE-WITH-CHANGE (MEDIUM-5) | agree. The status text claims "the argument ... concerns the efficient influence curve". The package's own conditional and two-phase arguments (`weighting.py:205-247`) do not use efficiency, so they cover the fixed-weight DR-TMLE curve as well. One `reopened_by` serves two estimators (see the finding) |
| F21 | (a) fold-specific targeting, MAR | move: natural extension | AGREE | $\epsilon_v$ is fit on validation rows (`tmle.py:565-569`), not the failing training-row update. Each fold's estimator is asymptotically linear conditional on its training complement (one-dimensional fluctuation), and the average is linear. X11(h) already gives published support for the complete-outcome case |
| F21 | (b) repeated-split median, MAR | move: natural extension | AGREE (verified) | the median bound holds for any fixed $S$ without independence between draws. The split-dispersion term is $o_P(n^{-1})$, so the variance is asymptotically the single-split variance (see M-6) |
| F21 | (c) cross-fitted missing treatment, `TMLE` | move: natural extension | AGREE | a product of fold-local factors estimates $P(C_a=1\mid W)$; indicator reduction into the shipped stacked contract |
| F21 | (d) cross-fitted `DRTMLE`, `delta=` or missing treatment | move, conditional on the shipped cross-fitted DRTMLE | DISAGREE (HIGH-2) | a conditional move is not a verdict. The base is the package's own argument [A]+[B]+(E), not a published result. The package says [B] "is the whole of the open question" and "no cross-fitting lemma reaches it". Keep (kind asymptotic). Name the nested reduced construction (only [A]) as the candidate for a later natural-extension reading |
| F21 | (e) shift, tilt, incremental, regime, MSM, CDE, cross-fitted MAR | move; source audit per target | AGREE-WITH-CHANGE (MEDIUM-7) | split by axis. Shift, regime, CDE: Díaz et al. (2023) Theorem 3 with $(A,\Delta)$ as the exposure (natural extension). MSM: plus the projection. Incremental and risk-ratio tilt: Theorem 2 assumes "d does not depend on P", so the base is Kennedy (2019) or Kim et al. (2021), which nobody re-read. Readiness "pending source read" |
| F21 | (f) four stacked follow-ups | move (not theory stops) | AGREE | already "outside this hard stop" in the contract |
| F2 | (a) the shipped full-refit bootstrap | not a stop; leaves the grid | DISAGREE (BLOCKER-1) | the shipped point bootstrap is licensed as inference for every learner and every split (`tmle.py:469, 783`). Its own evidence page says "The bootstrap has no source for this estimator" and "No result covers a data-adaptive nuisance". Rescope F2 to that gap and keep it in the grid; do not delete it |
| F2 | (b) the full-refit bootstrap on natural course, PAR, PAF with missing outcomes (and the arm-indexed `tmle.py:2130-2134`) | evidence-only: move | DISAGREE in part (BLOCKER-1) | evidence-only holds only for in-sample fits with finite-dimensional nuisances (bootstrap of a smooth M-estimator; Tang and Westling Theorem 3.4). For cross-fitted or data-adaptive fits, Tang and Westling do not treat cross-fitting, (B2) is unverified for general learners, and duplicated rows reach both training and validation folds. That part stays a theory stop. The arm-indexed contract is cross-fitted only |
| F2 | (c) HAL-TMLE bootstrap | move: established method (API gap) | AGREE | verified Theorem 4, the fixed $C$ and the per-replicate update. Inherit: in sample, HAL learner, $C$ fixed at the selected value |
| F2 | (c) Coyle and van der Laan targeted bootstrap | move: pending source read | AGREE-WITH-CHANGE (LOW-4) | an abstract-only read carries no verdict weight. Record "pending source read" as the readiness, not as an "established method" verdict |
| F28 | 1-7 floors, df rule, fold variance, fold point, DRTMLE variance, learners | evidence-only: move | AGREE | the shipped $t_{J-2}$ is itself a recommendation with no derivation. The $J\to\infty$ cluster-as-unit theory is the same at 4 clusters as at 10. Note X-3 for item 6 |
| F28 | 8 another small-sample reference | evidence-only: move | AGREE | any reference that tends to the normal adds no limit theorem |
| F28 | 9 at $J=3$ / $J\le 2$ | evidence / keep | AGREE | $J\le 2$ leaves no independent-cluster argument. Within-cluster asymptotics with per-cluster estimates are a different estimator (search lead only, not read) |
| F31 | (a), (b) | keep: non-regular rare-event regime | DISAGREE in part (HIGH-3) | at a fixed law with interior hazards, a zero-event node has exponentially vanishing probability, so the shipped theorem gives fixed-$P$ validity to any interval that differs from the ordinary one only on that event. What is missing is a construction and a registered study, the same class as F28.5. Keep only the rare-event (local, $h_n\to 0$) claim |
| F7 | (a), (b) dependent calendar series | keep: serial dependence | AGREE-WITH-CHANGE (LOW-5) | correct by the rule (no table step carries mixing). "Serial dependence (mixing)" is not one of the plan's queue kinds. Add it to the kinds or map it, and state the label |

## Findings by severity

### BLOCKER

**BLOCKER-1 (F2(a), F2(b)): the evidence-only move would extend an evidence-only bootstrap
licence to cross-fitted fits, and deleting F2 erases the only record of the gap.**
- Code: `POINT_BOOTSTRAP_INFERENTIAL = True` (`tmle.py:469`). `_bootstrap_inferential` returns it
  for every point-treatment fit and every learner, cross-fitted or not (`tmle.py:764-783`).
  `full-refit-bootstrap-and-derived-contrasts.md:12-15` says "The bootstrap has no source for this
  estimator", and that the study uses correctly specified nuisances. "No result covers a
  data-adaptive nuisance" (also `inference.md:403-404`).
- Theory: Tang and Westling (2024) Theorem 3.4 covers an in-sample asymptotically linear
  estimator under (B1)-(B3). It never treats cross-fitting, and Section 2.3 records that duplicated
  rows fall in training and test folds. `bootstrap.py:20-23`: a cross-fitted replicate "draws its
  own split" over resampled rows, so a duplicated row can train and validate one fold.
  `crossfit.py:298-302` already refuses `split_plan` with `n_bootstrap` for that reason.
- Under Theory and comparators, a registered study cannot replace missing theory. D's action
  ("in sample first, then stacked") and its arm-indexed recitation (a cross-fitted-only contract)
  would license a cross-fitted bootstrap interval on evidence alone.
- Correct verdicts:
  - F2(b), in sample with finite-dimensional nuisances: evidence-only. The base is the bootstrap of
    a smooth finite-dimensional M-estimator, or Tang and Westling Theorem 3.4.
  - F2(b), cross-fitted or with data-adaptive nuisances: keep. The kind is asymptotic (bootstrap
    consistency with learned or cross-fitted nuisances).
  - F2(a): keep a rescoped F2 row, "full-refit bootstrap consistency with data-adaptive or
    cross-fitted nuisances; a targeted bootstrap for non-HAL learners".
  - Pre-existing defect: the shipped licence covers cases that its own evidence page disclaims.
    RM43 changes no behaviour, so record it for the owner (RM42 or a remediation row). Do not
    hide it by removing the grid row.

### HIGH

**HIGH-1 (F19(a), (d)): the proposed curve omits a first-order term when the design learner is
parametric, and the package's design learner is parametric.**
- The derivation of $c_a$ is correct. $c$ is linear in $g_0$, and
  $E[1\{A=a\}h(W)/G]=E[g_0 h/G]$. I also checked the update-term cancellation against
  $G=P(A=a\mid\bar Q_n(a,W))$.
- The cancellation needs the fitted design to converge to that projection. That is Appendix F
  (iii), which I confirmed verbatim.
- The x17 diagnostic, and `ctmle-oat-per-arm`, use `cubic_logit_learner()`. That learner is an
  unpenalized cubic logistic model in logit $q$ (`oat_per_arm_laws.py:82-97`). It converges to its
  own limit $G^*\neq G$ in general.
- Then $E[(1-g_0/G^*)f(q)]\neq 0$, so $\epsilon_n=O_P(n^{-1/2})$ contributes a first-order term.
  The design coefficients $\gamma$ add another. The x17 ratios 1.034 and 0.983
  (`reading.txt`) show that the omission is small on that law, not that it is zero.
- Fix: base the cell on the fully parametric stack (Saul and Hudgens): $(\beta,\gamma,\epsilon,\psi)$,
  with the design a GLM in $\bar Q_\beta(a,W)$. The sandwich then supplies every term, $c$
  included, with no condition (v) and no (iii). Consistency needs a correctly specified GLM
  outcome model.
- Alternatively, keep the dossier's form for a flexible one-dimensional design learner. Then
  state (iii) and the smoothness of $\beta\mapsto P(A=a\mid\bar Q_\beta(a,W))$ (a single-index
  derivative, needing a continuous index density). Refuse parametric design learners in that cell.
- Evidence: add a mutation that drops the $\epsilon$/$\gamma$ terms at a law where $G^*\neq G$.

**HIGH-2 (F21(d)): a conditional move is not a verdict, and its base is not published.**
- The dossier itself flags that the cross-fitted `DRTMLE` rests on the package's own [A]+[B]+(E)
  argument. `dr-tmle/targeting.md:174-190`: "Cross-fitting is not in the theorem". [B] "is the
  whole of the open question ... no cross-fitting lemma reaches it".
- The natural-extension rule needs a published base with an exact locator, and condition (E) is
  not a table step. Correct verdict: keep, kind asymptotic.
- Record that `reduced_crossfit="nested"` removes [B], leaving the ordinary conditional
  cross-fitting term [A]. That construction is the candidate for a later reading (this ties to
  F5 D9).
- Whether the shipped complete-outcome cross-fitted `DRTMLE` itself has an accepted basis is a
  question for the owner outside RM43. RM43 should not stack a new claim on it.

**HIGH-3 (F31): the keep blocks a fixed-law claim that the shipped theorem already supports.**
- At a fixed $P$ with $h>0$ at every node, $P(\text{zero events at a node})\le(1-h)^{\text{risk set}}\to 0$
  exponentially. If the true hazard is 0, the node's influence term is 0 at the truth, so the
  plug-in variance is correct there.
- Any interval that equals the ordinary Wald interval off the zero-event event is therefore
  asymptotically valid at every fixed law under the shipped `LTMLE` theorem. One example: a
  positive node variance from a one-sided exact bound.
- The non-regular regime ($h_n\sim 1/n$) is a local-uniformity claim. The package makes that
  claim nowhere else (compare F19(f)).
- D's own F28 reasoning, where finite-$J$ honesty is an evidence question, applies here in the
  same way.
- Correct verdict: split.
  - F31(a)/(b) at fixed laws: evidence-only with a declared construction, as F28.5 is: a
    declared node-variance construction plus a registered study at laws where zero-event nodes
    are common.
  - The rare-event local regime: keep (asymptotic).
- Monotonicity of the parameter in the node hazard is needed only for a finite-sample guarantee
  of a Bonferroni construction. Asymptotic validity does not need it.

### MEDIUM

- **MEDIUM-1 (F19(c)).** The keep cites the missing vector Theorem 1. A fully parametric shared fit
  (GLM outcome, unpenalized multinomial design on the $K$ prediction columns, fixed bounds) needs no
  Theorem 1: the stacked equation that moves F18(a) carries it. Scope the keep to
  non-parametric learners, or record why the stack fails. The current text conflicts with F18(a).
- **MEDIUM-2 (F19(f) and the moved F19 cells).** I checked that the corrected curve
  $D^*(\bar Q_0,G)+c^\top\mathrm{IF}_\beta$ satisfies $E[\varphi s]=\dot\psi(s)$ for every score of the model
  where $\bar Q$ follows the GLM. That covers $W$-scores, $g$-scores, mean-restricted $Y$-scores and
  mean-preserving $Y$-scores. So the corrected estimator is regular in that model (van der Vaart
  1998, Lemma 25.23), and the uncorrected curve is not a gradient. The moved row can say "regular
  in the declared outcome model". It must not claim uniformity over the nonparametric model,
  where Section 6's irregularity stands.
- **MEDIUM-3 (F5 C2).** State in the contract where the natural-course mechanism sits. The selector
  fits `missingness` full-covariate off the path (`ctmle.py:2450-2475`). With that design, C2 needs
  no collaborative derivation. If the design puts $\pi(A,W)$ on the path, C2 needs the derivation
  that `ctmle.py:1888` names, and it fails the rule.
- **MEDIUM-4 (F5 C7).** The keep is right by the rule. An established method is possible:
  Schnitzer et al. (2020) treat longitudinal C-TMLE "under a fixed exposure pattern", and a CDE is
  a two-time-point fixed pattern. That read is abstract-only. The synthesis should read it
  first-hand, or record the open read, before it publishes C7 as a research-queue item.
- **MEDIUM-5 (F5 D12).** I agree with the move. The asymmetry sentence in
  `_inference_status.py:236-241`, `weighting.py:121-127` and `supported-estimands.md:217` has no
  source. The conditional reading ("treat the weights as part of the data") is not about $D^*$.
  The two-phase conservativeness argument (`weighting.py:211-224`) projects a weighted full-data
  influence function. That argument does not need efficiency, so it applies to the DR-TMLE curve
  too. Coupling: `estimated_weight_plugin` has one `reopened_by` for two estimators. The per-arm
  C-TMLE half cannot be reached, because `generated_design_plugin` precedes it in
  `NON_INFERENTIAL` order. So re-pointing it to row E is safe, but the reason text must drop the
  per-arm sentence when RM42 edits statuses.
- **MEDIUM-6 (F21(b), implication).** The median argument is elementary:
  $|\mathrm{med}_r\hat\psi_r-(\psi_0+P_nD)|\le\max_r|\hat\psi_r-\psi_0-P_nD|=o_P(n^{-1/2})$ for fixed $S$.
  It needs no independence between draws, and it does not need the Corollary 3.3 read. It needs
  the same deterministic nuisance limits on every draw. Because $(\hat\psi_r-\tilde\psi)^2=o_P(n^{-1})$,
  the split-dispersion variance is asymptotically the single-split variance. It is a finite-sample
  inflation, not a first-order correction, so its benefit is an evidence claim. Say this in the
  contract. The roadmap's "dependence created by targeting" is not an obstacle.
- **MEDIUM-7 (F21(e)).** I confirmed that Díaz et al. (2023) Theorem 2 assumes $d$ does not depend on
  $P$, and that the paper names IPSI as such a regime. So the incremental and risk-ratio-tilt axes
  cannot take Díaz et al. as their base. Give those two axes "pending source read" (Kennedy 2019;
  Kim et al. 2021 under dropout; verdicts (r) and (s)). Give shift, regime and CDE "natural
  extension" on Theorem 3 with $(A,\Delta)$ as the exposure, and MSM the projection on top.

### LOW

- **LOW-1 (F22(c)).** The clustered F18(a) and F19(a) cells are promised in F22, but neither row's
  contract carries them. Add "with `id=`: cluster as the unit, the F28 rules" to each, or defer.
- **LOW-2 (F5 C1, and the C4/C5 kind).** The ATT is identified. Its gap is an estimation argument
  (collaborative consistency for a clever covariate that reads $g$), so the kind is
  regularity/asymptotic. The plan's queue column merges "identification, regularity or
  asymptotic" into one kind, so this changes no column, but the verdict-page prose should be exact.
- **LOW-3 (F5 D10, D11).** Use "no new theory; scope choice" rather than "natural extension". The
  refusal text (`omitted_variable.py:186-200`) is a correct statement that the bound is too narrow
  when the mechanism is wrong. That is equally true for TMLE, where the bound ships. If the owner
  keeps the refusal, reword `_NO_NU2_DERIVATION` so that it states the scope choice and stops
  claiming a missing derivation. Do not keep the refusal in the grid.
- **LOW-4 (F2(c) Coyle).** A move cannot rest on an abstract. "Pending source read" is a readiness
  label on a main-roadmap row, which is acceptable, but the verdict table must not call it
  established.
- **LOW-5 (F7).** "Serial dependence (mixing)" is a defensible kind, but it is not in the plan's
  list. Add it to the queue kinds explicitly. The refusals do not cite F7 (`crossfit.py:1485-1504`),
  so citing F7 is optional and needs a pre-fit test if added.
- **LOW-6 (F18(a), F19(a)).** The stacked step needs a smooth equation. The contract must require
  `g_bounds` inactive at the limit. "auto" resolves from $n$ only (`tmle.py:3227-3258`), so it is
  deterministic, and that is acceptable. The contract must also read the parametric condition off
  the fit's own learners (the X26 precedent).

## Locators and quotes

| item | status |
| --- | --- |
| roadmap F18 table "arXiv:2501.11868v3 ... adaptive debiased machine learning v2" | wrong id. Confirmed: ADML is arXiv:2307.12544v2. C's Theorem 5 / Corollary 1 locators were not reached in C's read either, so keep them only after a full read |
| Benkeser, Cai and van der Laan (2020) "Appendix G" | the article's own mislabel; conditions sit in Appendix F (confirmed) |
| C's "Remark on p. 10" as a K-arm indicator reduction | the Remark is a two-arm relabeling (confirmed). The indicator-reduction table step carries $K$ arms, so no verdict changes |
| D's x17 "ratio 0.876 to 1.034 at 1,500; 0.831 to 0.983 at 6,000" | correct numbers but ambiguous: each pair is uncorrected to corrected, not a range (`reading.txt`) |
| D's brief note: Cai and van der Laan as arXiv:1909.10039 | wrong in the brief; 1905.10299 confirmed (Theorem 4, Section 3.6) |
| D's Chernozhukov et al. Corollary 3.3, not re-read | not needed: MEDIUM-6 proves the step directly |
| D's Wang et al. (2024) Remark 3 cluster counts | not checked by me; the synthesis must check it before it edits verdict (g) or F28 |
| C's `drtmle.py:755` "treatment treatment" | confirmed (`drtmle.py:755-756`) |
| C's C5 wrong-reason message | confirmed by probe |
| D's `scope-and-refusals.md:53` "no published result covers one" | confirmed; contradicts X11(h) (`roadmap.md:1106, 1114-1116`); fix in RM43 |

## Cross-row consistency

- **X-1 (F18(a) vs F19(a)/(c)).** One step, the stacked parametric M-estimator, should decide
  all three. Today F18(a) uses it, F19(a) uses a hybrid of Theorem 1 and the stack (HIGH-1), and
  F19(c) ignores it (MEDIUM-1). Unify them on the fully parametric stack, and treat
  flexible-learner cells as keeps.
- **X-2 (F5 D9, F21(d), F28.6).** All three touch the standing of the cross-fitted `DRTMLE`.
  - D9 re-homes nested to F21.
  - F21(d) depends on [B].
  - F28.6 records a cross-fitted `DRTMLE` cluster SE that is 12-19% too large.
  Treat them as one open question about the pooled reduced cross-fit, kind asymptotic. Name the
  nested construction as the candidate route.
- **X-3 (F28 vs F31).** D uses "finite-sample honesty is evidence" for F28 and "new argument"
  for F31. One principle should govern both (HIGH-3).
- **X-4 (F2 vs the shipped bootstrap).** F2(a) "leaves the grid", but the shipped licence
  exceeds its theory (BLOCKER-1). The grid should keep the gap.
- **X-5 (F22 vs F18/F19).** The clustered intervals for the moved cells need their rows (LOW-1).
- **X-6 (F21(a) vs `scope-and-refusals.md:53`, `tmle.py:565-566`).** "No published result
  covers" fold targeting conflicts with X11(h) and with the F21(a) move. Update the sentence when
  F21(a) moves.
- **X-7 (F5 C7 vs C8).** Both are consistent only if C8 keeps its observation factors off the
  path (C8 row above).
- **X-8 (F21 learned rule).** I agree with D: `learned.py:400-406` should cite X11 or F27, not
  F21. It needs a pre-fit test pin.
