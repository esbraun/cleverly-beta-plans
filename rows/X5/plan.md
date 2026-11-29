# X5 plan: natural and interventional mediation effects

Rev 1, 2026-11-29

This plan is meant to stand alone. A reviewer and then an implementer read it with no other
context. Code anchors are `file:line` at cleverly-tmle commit 305c37ce. Literature locators are
arXiv locators, and the plan marks each one "(arXiv)". Notation follows Díaz, Hejazi, Rudolph and
van der Laan (2021), cited as [1]. Hejazi, Rudolph, van der Laan and Díaz (2023), on stochastic
interventional effects, is cited as [2]. `rows/X5/sources.md` lists the sources.
`rows/X5/sources-published.md` maps every [2] locator to the published *Biostatistics* 24(3)
text (for example arXiv Theorem 2 is published Theorem 3.1, arXiv Lemma 3 is Lemma 3.4, arXiv
Theorems 3 and 4 are Theorems 4.1 and 4.2) and found no difference of substance; the code and
docs cite the published numbers. The published *Biometrika* text of [1] could not be read
anywhere (no access), so [1] keeps its arXiv locators.

## 0 Sources read

- `rows/X5/sources.md`: the source list, locators, and sources.md's own concerns about [1] and [2].
- [1] (arXiv), including the main text: section 2 (the parameter and identification), section 3
  (the EIF, terms (5)-(7), and the binary-Z form (12)-(14)), section 4.1 (the one-step), section
  4.2 (the cross-fitted TMLE, Steps 1-6, p.10-11), and section 4.3 (non-binary Z, p.11-12). Also
  the supplement: Lemma 1 (the u regression), Lemma 2 (robustness configurations), Theorem 2
  (asymptotics), Theorem 3 (the TMLE, with its proof), and Theorem 4 (the second-order
  remainder).
- [2] (arXiv), including the main text: the estimands θ1,δ and θ2,δ, ψ_D and ψ_I, the odds
  multiplier δ, the substitution estimator eq (21), conditions C1-C4, Theorem 3, Lemma 6
  (robustness, p.10), and the supplement: S4 (the TMLE with its g-tilt covariates M_D and M_I),
  and Lemma S2 (the remainder).
- Avin, Shpitser and Pearl (2005), as [1] cites it: natural effects are not identified when a
  mediator-outcome confounder Z is itself affected by treatment.
- `rows/R1/sources.md` D4: the R1 (Riesz) row refuses mediation.
- `docs/references.md:2850-2854` (Díaz et al.) and `:2951-2955` (Hejazi et al.). The first lists
  a Biometrika correction, 111(2):723-726, doi 10.1093/biomet/asae009. That correction is **not**
  in sources.md and was not read (open question 1).
- Plans repo guides: `guide/science.md`, `guide/linear-remainder-audit.md`, `guide/studies.md`
  (sizing and red-cell reading), `guide/process.md`, `guide/decisions.md`, `guide/step-prompts.md`
  (this template), the format of section 6 in the X81 plan, and `TRACKER` (the next free ids are
  X128 and F43).
- cleverly-tmle at 305c37ce: every anchor in section 3, and the CDE exact-law and study files that
  section 4 and 5 copy (`tests/discrete_law_cde.py`, `tests/unit/test_influence_gateaux_cde.py`,
  `tests/unit/test_remainder_cde.py`, `tests/studies/canonical_cde_tmle.py`).
- Comparators, pinned as decided: medoutcon `307b576790e52c70d05fef8af00e9a88a2147e06` (static
  effects) and medshift `0ae0572fc5e37a8595b798909057afbc48304236` (IPSI without Z only).

Two findings came from checking the sources by enumeration. Section 2.4 and the appendix give the
details.

1. The typeset Theorem 4 remainder of [1]'s supplement is wrong. Its third term carries the
   wrong weight, and it omits a product term in the g error and the q error. One configuration
   of Lemma 2(i) is therefore not robust, and Theorem 2(ii) needs one more rate product.
2. The S4 g-tilt covariates of [2] leave out the g-score of θ1,0, the natural-treatment block.
   Section 2.5 completes the set.

## 1 Scope

X5 ships cross-fitted TMLE for three families of mediation effects, with intervals backed by
registered studies. The families are interventional (stochastic) direct and indirect effects with
an optional binary mediator-outcome confounder Z affected by treatment ([1]), natural direct and
indirect effects as the no-Z case of the same functional, and incremental propensity score
interventional (IPSI) direct and indirect effects for binary treatment ([2]).

In scope:

- Data O = (W, A, Z, M, Y). W is the baseline covariates. A is treatment: discrete for static
  effects (levels a' and a*), binary for IPSI. Z is an optional, binary intermediate confounder.
  M is the mediator, possibly multivariate, of any type. Y is the outcome: binary, or bounded and
  rescaled to [0, 1].
- Static effects: the building blocks θ(a', a*) = E[ Σ_z ∫ b(a', z, m, W) q(z | a', W)
  p(m | a*, W) dm ] for (a', a*) ∈ {(1,1), (1,0), (0,0)}, generalised to (treated, control). Their
  contrasts, on the difference scale, and on the ratio scale when Y is binary.
- Natural effects: the same functional with no Z, under cross-world sequential ignorability.
- IPSI effects: θ1,0, θ1,δ and θ2,δ of [2], for each Incremental(δ) in a list, and their
  contrasts.
- Influence-curve intervals; a joint covariance across blocks and effects; ratio intervals by the
  delta method; summaries, plots, assessment and saving, all through the common result protocol.

Out of scope, and refused with a named reason (section 3.8):

- Non-binary Z. This is a different algorithm ([1] section 4.3, p.11-12 (arXiv)), held in a new
  roadmap entry F43.
- A natural effect with Z declared. It is not identified (Avin, Shpitser and Pearl 2005, as cited
  in [1]).
- Every other engine (one-step as a public method, C-TMLE, DR-TMLE, SDR, g-computation, IPW,
  Riesz). The one-step appears only inside the TMLE, as an internal auxiliary for checks.
- Missing outcomes, weights, clusters, strata, repeated cross-fitting, bootstrap, simultaneous
  bands, linear fluctuation, other stopping rules, and multi-level IPSI. Each refuses with
  IMPLEMENTATION_GAP X5 or the shared refusal named in section 3.8.
- A proportion-mediated estimand (open question 6).

## 2 Theory

### 2.1 Identification

Static (interventional) effects, from [1] section 2 (arXiv). Write g(a | w) = P(A = a | W = w),
q(z | a, w) = P(Z = z | A = a, W = w), and b(a, z, m, w) = E(Y | A = a, Z = z, M = m, W = w). The
building block θ(a', a*) is identified under the following conditions:

- No unmeasured confounding of A with (Z, M, Y), given W.
- No unmeasured confounding of M with Y, given (A, Z, W).
- No unmeasured confounding of A with M, given W.
- Positivity: g(a' | w) > 0 and g(a* | w) > 0, and p(m | a*, w) > 0 implies p(m | a', z, w) > 0.

The effects are:

- ide = θ(a', a*) − θ(a*, a*), the interventional direct effect.
- iie = θ(a', a') − θ(a', a*), the interventional indirect effect.
- ite = ide + iie = θ(a', a') − θ(a*, a*).

ite is not the ATE when Z is present, because the draw of M from p(m | a, W) breaks the
dependence of M on Z. The contract states this.

Natural effects (no Z) take the same formula. With the same three no-confounding conditions plus
the cross-world condition Y(a, m) ⟂ M(a*) | W, the natural direct effect is nde = θ(a', a*) −
θ(a*, a*), the indirect effect is nie = θ(a', a') − θ(a', a*), and nte = nde + nie is the ATE. The
cross-world condition cannot be checked in data and cannot be ensured by randomization. The
contract names it. When Z is declared, the natural effect is not identified, and the request
refuses with INVALID_DECLARATION naming InterventionalMediation as the alternative.

IPSI effects, from [2] (arXiv), for binary A. Let gδ(w) = δ g(1 | w) / (δ g(1 | w) + 1 − g(1 | w))
be the shifted propensity, with odds multiplier δ. This matches `Incremental(delta)` in cleverly
(`interventions/incremental.py:161`). Mapping [2]'s letters to [1]'s: m → b, b(l | a, w) → q,
d → r, e → h, [2]'s z → M, and l → Z. Write Aδ ~ Bern(gδ(W)). Then:

- θ1,δ: treatment drawn from gδ, with both Z and M following it. It equals ∫ b q p(m | a, w) under
  gδ.
- θ2,δ: treatment drawn from gδ, but M drawn from its natural marginal p(m | w).
- θ1,0: the natural treatment. It equals E[Y] only when there is no Z, and the plan does not use
  E[Y] as its estimate (mutation M16).

[2] reports ψ_D = θ1,0 − θ2,δ and ψ_I = θ2,δ − θ1,δ. cleverly reports the
intervention-minus-natural sign, consistent with its other incremental effects:

- de_ipsi = θ2,δ − θ1,0
- ie_ipsi = θ1,δ − θ2,δ
- te_ipsi = θ1,δ − θ1,0 = de_ipsi + ie_ipsi

These are the negatives of [2]'s ψ. A polarity witness pins the sign (M15). With no Z, θ1,δ equals
Kennedy's IPSI mean, which is an identity witness against the existing `ey_ipsi`. The
identification needs the same no-confounding conditions as the static effects, and positivity in
the form 0 < g(1 | w) < 1. The odds shift keeps the intervention inside the support, so there is
no positivity condition on δ.

### 2.2 Efficient influence function

Static. [1] gives the EIF as terms (5) to (7), using h(a | m, w) = P(A = a | M = m, W = w) and
r(z | a, m, w) = P(Z = z | A = a, M = m, W = w), and

- c(z, m, w) = g(a') q(z | a') h(a* | m) / { g(a*) r(z | a', m) h(a' | m) } = p(m | a*, w) /
  p(m | a', z, w);
- u(z, a, w) = ∫ b(a, z, m, w) p(m | a*, w) dm;
- v(a, w) = E{ Σ_z b(a', z, M, W) q(z | a', W) | A = a, W }.

For binary Z, this gives (12) to (14), with term (13) equal to 1{A = a'} / g(a') {u(1) − u(0)}
{Z − q(1 | a')}. The plan encodes the EIF in the general (5)-(7) form, for one Z level contrast,
and tests the binary specialisation against the general form.

IPSI. [2] gives the EIF of θ1,δ and θ2,δ (arXiv, main text section on efficiency). The g-score of
each block enters through the derivative of gδ with respect to g. That is δ / D², with D =
δ g + 1 − g, which is `IPSISet.binary_derivative` (`interventions/incremental.py:548`).

### 2.3 The estimator

Static: [1] section 4.2 (arXiv p.10-11), cross-fitted. For each fold j with training set T_j and
evaluation set V_j:

1. Fit g, h, q, r and b on T_j.
2. Fit u by regressing the counterfactual-plugged difference b̂(a', 1, M, W) − b̂(a', 0, M, W) on
   (A, W) and evaluating at A = a*. This replaces [1]'s Lemma 1 construction, a c-weighted
   regression on (Z, A, W). Reasons: the fit is bounded and has no inverse weights; its
   consistency needs only b; and that makes the (b, u) configuration of Lemma 2 reachable from b
   alone. A misspecified q alone therefore does not break consistency, unlike [1]'s simulation
   and medoutcon. The study records this as a documented difference (section 5.4). Open question
   2 asks for confirmation.
3. Build pseudo-outcomes for fold j from the fold-j models' predictions on T_j. Keeping the
   pseudo-regression's inputs inside T_j preserves the cross-fitting independence.
4. Tilt q: a logistic submodel for q(1 | A, W), with offset logit q̂, no intercept, and covariate
   H_Z = 1{A = a'} / g(a' | W) {û(1, a', W) − û(0, a', W)}. H_Z depends only on g and û, which do
   not move, so one Newton solve solves the q-score exactly.
5. Tilt b: logistic, with offset logit b̂, no intercept, and covariate H_Y = 1{A = a'} /
   g(a* | W) × q̃(Z | a', W) h(a* | M, W) / { r(Z | a', M, W) h(a' | M, W) }, using the tilted q̃.
   H_Y does not depend on b, so one solve again solves the b-score exactly. In the order q → b,
   no iteration is needed, so [1]'s Step 4 stopping rule ({√n log n}^{-1} × SD) is moot. The
   order b → q leaves the b-score unsolved once q moves, and mutation M8 witnesses that.
6. u is not recomputed after b moves. It stays fixed, as in [1] and medoutcon.
7. Form Ỹ = Σ_z b̃(a', z, M, W) q̃(z | a', W). Fit ṽ by a cross-fitted regression of Ỹ on (A, W).
   Tilt ṽ along H_M = 1{A = a*} / g(A | W) with a logistic submodel, after rescaling Ỹ ∈ [0, 1].
   The estimate is θ = mean over i of ṽ(a*, W_i).

Theorem 3's proof treats the tilt class as finite-dimensional in β, conditional on the training
folds, so the multi-column fluctuation in step 8 keeps its argument.

8. Joint targeting. All building blocks share one fold draw and one set of initial nuisances.
   Each tilt is multi-column, one column per block's covariate. That gives a stack of fixed
   dimension, makes DE + IE = TE hold exactly, and gives a valid joint covariance. medoutcon
   instead cross-fits each contrast separately (a documented difference).
9. The reported influence curve is D at the targeted nuisances. (medoutcon instead re-centres
   the initial EIF.) Contrasts take differences of the same rows' ICs.

IPSI ([2] S4, arXiv supplement): this uses the same nuisances plus the pseudo-regressions
v-diffs E[b(a, z, M, W) | A = a, W], s-diffs E[b(a, z, M, W) | W], q2 = E[u(M, 1, W) −
u(M, 0, W) | W] and ū(a, w) = E[u(M, A, W) | A, W]. Each is fitted by the counterfactual-plug
regression of step 2. Repeat the following loop until every score column passes the package
"relative" rule (`fluctuation/_score.py:158`), up to `max_iter`:

- Tilt g with `solve_mechanism` (`fluctuation/mechanism.py:438`), along the completed covariate
  set of 2.5.
- Tilt ū with an intercept plus J = gδ / g columns, and with the pseudo-outcome ũ recomputed from
  b̃ and q̃.
- Tilt q.
- Tilt b.

The estimates are the substitution estimator eq (21) of [2] (arXiv), which uses the observed
M_i.

Truncation and bounds:

- Static: every denominator, g, h and r, is truncated at the lower bound that `resolve_g_bounds`
  resolves (`utils/bounds.py:123`; auto = 5 / (√n log n)).
- IPSI: g is not truncated, because gδ / g is bounded; h and r are.
- q and gδ are never truncated.
- Offsets pass through `shrink_probabilities` (`utils/bounds.py:89`) with `submodel_alpha`.

There is no weight stabilization. Scaling a covariate by a constant leaves the solved score
unchanged, and an identity test pins that. A stabilized-EIF mutation (M11) is witnessed off the
truth, because at the truth the stabilization factor is 1.

### 2.4 Remainder, robustness and rates (static)

Write g' = g(a' | W), g* = g(a* | W), and use the subscript 1 for the limits or estimates. Let
κ = q h* / (r h'). Checking the typeset supplement Theorem 4 of [1] (arXiv) by enumeration
(appendix A) gives this corrected second-order remainder R = P D(η1) − θ:

```
R =  (v1 − v)(1 − g*/g1*)
   + (g'/g1*) ∫ (κ1 − κ)(b − b1) q p(m | z, a')
   + (g*/g1*) ∫ (u − u1)(q1 − q)
   + (g'/g1*) ∫ κ (b1 − b)(q1 − q) p(m | z, a')
   + (g*/g1* − g'/g1') ∫ u1 (q1 − q)
```

The integrals run over (z, m) given W, and P averages over W. On a random binary law with every
nuisance perturbed, enumeration gives R = 0.0025665558. The typeset theorem gives 0.0029731969;
the corrected expression gives 0.0025665558. The two differences are:

- The third term's weight is g*/g1*, not the typeset g'/g1*.
- The last term is missing from the typeset theorem. It is a product of the g error (through
  g*/g1* − g'/g1') and the q error, so it is second order. It vanishes when q1 = q or g1 = g, so
  it vanishes for natural effects, which have no q.

sources.md doubts the second term's weight g(a') / g1(a*). That weight is correct, and
enumeration confirms it.

Consequences:

- Lemma 2(i) lists three configurations that are consistent when v is right. The case "(b, u)
  right, with v right" fails when g and q are both wrong: enumeration gives P D − θ = 0.00964,
  where every other configuration gives about 1e-16. That case needs g or q right too.
- Theorem 2(ii) needs the extra rate product ||ĝ − g|| · ||q̂ − q|| = o_P(n^{-1/2}), beside the
  typeset products.
- The Biometrika correction (asae009) may already state this. It is unread (open question 1).
  The plan rests on the enumeration and the exact-law test, which do not depend on it.

The robustness the plan claims for static effects (to be pinned by the exact-law configurations
in section 4 and measured in section 5) is: consistent if any of the following holds, with v
always estimated by regression on the targeted Ỹ.

- g, q, h and r right.
- b and q right, with u following from b by step 2.
- b and g right.
- b right and Z absent (natural effects), or b right with g or q right.

Single misspecifications of q, h, r, b, g or the pseudo-regressions are therefore consistent. The
must-fail pairs are b with q, and b with h.

Rate conditions for root-n inference (static): each product of two errors in R is o_P(n^{-1/2}).
The products are ||v̂ − v|| ||ĝ − g||, ||κ̂ − κ|| ||b̂ − b||, ||û − u|| ||q̂ − q||, ||b̂ − b||
||q̂ − q||, and the new ||ĝ − g|| ||q̂ − q||. Positivity bounds every ratio.

### 2.5 IPSI: covariates, remainder, robustness

S4 of [2] (arXiv supplement) gives the g-tilt covariates M_D = −[gδ(1 − gδ) / (g(1 − g))] q2 and
M_I = [·](q2 − q1), where [·] = δ / D². θ1,0 has the g-score q1(W)(A − g(W)), with q1 = ū(1) −
ū(0), and that covariate is not in their span. The plan tilts g along one covariate per building
block:

- q1 · 1 for θ1,0
- δ q1 / D² for θ1,δ
- δ q2 / D² for θ2,δ

Mutation M13 shows that S4's typeset M_D leaves the score of θ1,0 unsolved. Open question 3 asks
for confirmation.

Remainder and robustness: Lemma 6 of [2] (arXiv p.10) lists configurations that all need g1 = g.
The estimator is not robust to g. Lemma S2 has squared (c1 − c) terms. The typeset form may have
errors like [1]'s, so it is tested by enumeration and by the t² scaling of 4.4. The robustness
claims are:

- predicted consistent: single errors in b, q, h, r, or the pseudo-regressions (to be confirmed
  from the remainder at the limits before the study is registered);
- must fail: g wrong, and g with b wrong.

The interval needs condition C4, ∫(ĝ − g)² = o_P(n^{-1/2}), beside C1 and C2 of Theorem 3. The
contract states this, and the g_slow ladder of 5.3 measures it.

### 2.6 Linear-remainder verdict

**No linear remainder.** Per `guide/linear-remainder-audit.md`, an estimator has a linear
remainder term when a nuisance is fitted on an estimated index, or a plug-in stage regresses on a
quantity whose own error enters at first order. Here:

- Every term of the corrected R in 2.4 is a product of two nuisance errors.
- Lemma S2 is second order in its (c1 − c) and g terms.
- u, v, s, ū and q2 regress generated outcomes (functions of b̂, q̂ fitted on the same training
  fold) on fixed covariates (A, W) or W. They do not regress on an estimated index. The error of
  the generated outcome enters R multiplied by another error (the (u − u1)(q1 − q) and (v1 − v)
  (1 − g*/g1*) terms).

The intervals ship under the product-rate conditions of 2.4 and C1, C2 and C4 of 2.5, stated in
the contract.

## 3 Code

Anchors are at 305c37ce.

### 3.1 Design and estimands (`src/cleverly/study.py`)

- New design class `MediatedTreatment`, beside `PointTreatment` (534). Fields: `outcome`,
  `treatment`, `mediators` (a non-empty tuple), `adjustment=()`, `intermediate_confounder=None`,
  `randomized=False`, `outcome_family="auto"`. Also missingness, weights, cluster and strata
  fields that refuse any non-None value with IMPLEMENTATION_GAP X5. A separate class avoids
  colliding with `PointTreatment(intermediate=)` (674), which is the CDE mediator held fixed.
- Cross-redirections, all API_REDIRECTION:
  - a non-mediation estimand on `MediatedTreatment` → `PointTreatment`;
  - a mediation estimand on `PointTreatment` → `MediatedTreatment`;
  - `ControlledDirectEffect` (3471) on `MediatedTreatment` → `PointTreatment(intermediate=)`.
  The CDE refusals at 5809-5842 show the pattern.
- New estimands beside `IncrementalMean` (3326), `IncrementalEffect` (3351) and
  `DoseResponseCurve` (3418), in the `PointEstimand` union (3522):
  - `InterventionalMediation(treated=1, control=0, scale="difference" | "ratio")`
  - `NaturalMediation(treated=1, control=0, scale=...)`
  - `IncrementalMediation(interventions: Sequence[Incremental])`
- Parameter keys, `ParameterKey` (4053), with `axis="mediation"`:
  - blocks: `ey_med[a=<a>,m=<m>]` for θ(1,1), θ(1,0) and θ(0,0);
  - static effects: `ide`, `iie`, `ite`, and `ide_rr`, `iie_rr`, `ite_rr` on the ratio scale;
  - natural effects: `nde`, `nie`, `nte` (and `_rr`);
  - IPSI blocks: `ey_med_ipsi[natural]` (θ1,0), `ey_med_ipsi[<L>]` (θ1,δ), `ey_med_ipsi[<L>|natural
    mediator]` (θ2,δ), where L is the Incremental label;
  - IPSI effects: `de_ipsi[<L>]`, `ie_ipsi[<L>]`, `te_ipsi[<L>]`.
  The ratio scale needs a binary outcome. Odds ratios through `result.ratio(kind="or")` read
  experimental.
- New record `MediationFunctional`, modelled on `BackdoorMeanContrast` (3782), with fields for
  outcome, treatment, mediators, confounder, levels, interventions and the family.
- New `_mediation_identification` modelled on `_dose_response_identification` (5457). It returns
  an `Identification` with the assumptions of 2.1 (the cross-world condition for natural
  effects; C4 for IPSI), required nuisances (g, h, q, r, b and the pseudo-regressions), the
  `dr_condition` of 2.4 / 2.5, references, and model restrictions.
- `ExplicitAdjustmentProvider.identify` (5530) gains a mediation branch at its dispatch (5546),
  beside `_identify_dose_response` (5558).
- `StudyDesign` (5983) and the design union of `CausalStudy.__init__` (6031) take
  `MediatedTreatment`. `identify` (6095) routes it.
- `IdentifiedEffect` (6255):
  - `assess_score` (6374) and `targeting_curve` (6581) refuse on a mediation identification
    (NOT_APPLICABLE);
  - `available_methods` (6759, dispatch 6783) gains `_mediation_methods`, modelled on
    `_dose_response_methods` (6972). tmle is available. collaborative_tmle, drtmle, sdr, ipsi,
    gcomp, ipw, parametric_gformula, ep, atmle and adaptive_iptw are refused with reasons.
    riesz_tmle is refused because R1 refuses mediation (`rows/R1/sources.md` D4).
- Estimation dispatch (7548), `planned_fits` (7624), and `_checked_method` (7642) gain a
  mediation branch: `_mediation_estimator` and `_estimate_mediation`, modelled on 7728 and 7745.

### 3.2 Methods (`src/cleverly/methods.py`)

- `ModelSpec` (457) gains `mediated_treatment_learner` (h, defaulting to `treatment_learner`)
  and `mediated_intermediate_learner` (r, defaulting to `intermediate_learner`).
  `intermediate_learner` fits q, and `pseudo_learner` fits u, v, s, ū and q2. Every other
  engine refuses the two new fields when they are set.
- New `mediation_estimator_kwargs(method)` beside `dose_response_estimator_kwargs` (2777). It
  accepts only `TMLEMethod` (1463).
- Accepted settings: `CrossFitting` (607) with enabled, n_folds and learner_folds. `Targeting`
  (692) with fluctuation="logistic", g_bounds, submodel_alpha, max_iter, tol, and
  stopping="relative".
- Refused, IMPLEMENTATION_GAP X5: linear fluctuation, one_step, other stopping rules,
  step_bound, iterate, targeting_scheme="fold", fold_evaluation, repeats > 1, simultaneous=True.
  `n_bootstrap` refuses with INFERENCE_GAP F2. A non-default `stratify_by` takes the shared F32
  refusal.
- `cross_fit=False` reads experimental.

### 3.3 Data (`src/cleverly/data/mediation_data.py`, new)

`MediationData`: the base `CausalData` plus mediators (n, p), with the same encodings as the
covariates, plus the confounder, encoded with `encode_binary` (`data/validate.py:102`). A
non-binary Z refuses here, pre-fit, with IMPLEMENTATION_GAP F43.

### 3.4 Engine (`src/cleverly/estimators/`)

- `mediation.py` (new): `MediationTMLE`, exported like `DoseResponseTMLE`. Its docstring follows
  `direct_effect.py`'s pattern and evidence list.
- `_mediation_nuisance.py`: folds from `make_folds` (`learners/crossfit.py:1211`), fits with
  `cross_fit_predictions(..., models=)` (`estimators/_nuisance.py:1139`), and the pseudo-outcome
  fits on T_j with `fit_on_rows` (1538).
- `_mediation_targeting.py`: the static q → b → v solves, using `_newton_logistic`
  (`fluctuation/iterative.py:1395`), and the IPSI loop using `solve_mechanism`
  (`fluctuation/mechanism.py:438`). Score checks use `score_columns` (`_score.py:123`),
  `score_scale` (147) and `relative_score` (158). IPSI levels come from `IPSISet` (311),
  `evaluate` (400), `at()` (462) and `binary_derivative` (548).
- `_mediation_summary.py`: estimates via `make_estimate` (`inference/influence.py:2752`), ratios
  via `ratio_estimates` (4568), contrasts via `smooth_contrast` (`inference/results.py:457`).
- `MediationResult`, with `assessment_family="mediation"` and `fitted_method="tmle"`. It
  satisfies the `CausalResult` protocol: estimates, identified_effect, method, parameter_keys,
  provenance, assessment_cache, psi, influence_curves, covariance, contrast, ratio, summary,
  to_frame, save, diagnostics, validate, assess, sensitivity and replayability. `contrast` and
  `ratio` follow `TMLEResult.contrast` (`base.py:961`) and `ratio` (1049).
- `serialize.py`: `_check_result` (53-71) accepts `MediationResult`.
- Support labels follow the dose-response pattern: `MEDIATION_MEASURED` and `mediation_support()`
  in `mediation.py`, modelled on `DOSE_RESPONSE_MEASURED` (`dose_response.py:1071`) and
  `dose_response_support` (1089). There is no `SupportKey`. Entries go in `EXEMPT_STUDIES`
  (`_support_rows.py:7201`, with the dose-response entry at 7307) and in `FAMILY_THEORY` (7457).
  No new `_inference_status` record is needed.

### 3.5 Assessment (`src/cleverly/assessment.py`)

- `_FAMILY_METHODS` (351) gains `"mediation": ("tmle",)`.
- `ASSESSMENT_CAPABILITIES` (542) gains mediation rows, beside the dose-response rows (about
  1031-1110). Section 6 lists each row.
- `DiagnosticsFacade` (3599) and `SensitivityFacade` (6315) gain a mediation branch, modelled on
  `_dose_response_sensitivity_rows` (6255) and `family_simulated_refusal` (6286).
- `VALIDATION_OPERATIONS` = (score_equations, support, nuisance_models) is unchanged; validate
  runs all three.

### 3.6 Plotting

`plot` gains a mediation branch for overlap (g) draws. Section 6 lists every plot.

### 3.7 Docs map

`tests/docs_map.py`: the new modules join the estimators area (section 7).

### 3.8 Refusal table

| request | reason code | names |
| --- | --- | --- |
| Z not binary | IMPLEMENTATION_GAP | F43 |
| NaturalMediation with Z | INVALID_DECLARATION | InterventionalMediation |
| IPSI with non-binary A | INVALID_DECLARATION | binary treatment |
| static effect with continuous A | INVALID_DECLARATION | discrete levels |
| ratio scale, non-binary Y | INVALID_DECLARATION | difference scale |
| Y outside [0, 1] after the declared rescaling | INVALID_DECLARATION | bounds |
| missingness, weights, cluster, strata | IMPLEMENTATION_GAP | X5 |
| linear fluctuation, one_step, other stopping, step_bound, iterate, fold targeting, fold_evaluation, repeats > 1, simultaneous, multi-level IPSI | IMPLEMENTATION_GAP | X5 |
| n_bootstrap | INFERENCE_GAP | F2 |
| non-default stratify_by | shared F32 refusal | F32 |
| any method other than tmle | per `_mediation_methods` | reason per method |
| mediation estimand on PointTreatment, or the reverse; CDE on MediatedTreatment | API_REDIRECTION | the other design |

## 4 Tests

Every exact-law test uses a finite law whose probabilities are multiples of 1/N, as
`tests/discrete_law_cde.py` does (N = 1024).

### 4.1 New modules

- `tests/discrete_law_mediation.py`: the finite law over (W, A, Z, M, Y), with M two-dimensional
  (one binary, one three-level). It also has a no-Z variant and a three-arm variant. It provides
  the functionals θ(a', a*), θ1,δ, θ2,δ and θ1,0 by enumeration, the EIF in the general (5)-(7)
  form, and Gateaux derivatives.
- `tests/unit/test_mediation_exact.py`: the estimator on the law's exact nuisances returns the
  enumerated truth; the targeted scores are zero to tolerance; DE + IE = TE holds exactly.
- `tests/unit/test_influence_gateaux_mediation.py`: the EIF equals the Gateaux derivative along
  three random paths, for every block. The binary-Z form (12)-(14) equals the general form.
  With no Z, θ1,δ equals `ey_ipsi`, and θ(a, a) equals `ey_a`.
- `tests/unit/test_remainder_mediation.py`:
  - the corrected closed form of 2.4 equals P D(η1) − θ;
  - a pinned mismatch for the typeset Theorem 4;
  - every configuration of Lemma 2 at about zero, with the failing one (b, u, v right; g and q
    wrong) asserted nonzero;
  - t² scaling: along η_t = η + t(η1 − η), R(t)/t² converges, for both families;
  - Lemma S2 tested by enumeration.
- `tests/unit/test_mediation_targeting.py`: one solve per step in the order q → b; the IPSI loop
  converges under the relative rule; covariate scaling leaves the solved score unchanged; no
  truncation at the truth (the truncation assertion).
- `tests/unit/test_mediation_refusals.py`: every row of 3.8.
- `tests/unit/test_mediation_result.py`: the protocol members, save and load round trip, the
  joint covariance, contrast, and ratio.
- `tests/e2e/test_mediation.py`: the public path from CausalStudy to the summary, for each
  family.
- `tests/unit/test_mediation_registry.py`: the bidirectional gate of 7, between the evidence.md
  section, `MEDIATION_PARAMETERS`, and the law's functional branches.

Existing modules to extend: `tests/unit/_capability_sweep_support.py` (`_kind` 3130, `_READ`
3160, `KINDS` 3199, the dose kinds at 3644 show the pattern), `tests/unit/test_sweep_coverage.py`
(`UNSWEPT` 75, universe 116), `tests/unit/test_plotting_result_matrix.py` (`PLOTS` 77,
`FAMILIES` 419, `EXPECTED` 593, the dose rows at 1016), and `tests/unit/test_registry.py`
(`EVIDENCE` 569, `TestEvidenceManifest` 605).

### 4.2 Mutation controls

Each mutation is a deliberate change to the engine, applied through a test-only hook or a
monkeypatch. Each must fail its named witness. Where the term vanishes at the truth, the witness
uses perturbed nuisances (a nonzero witness), per CLAUDE.md.

| id | mutation | witness |
| --- | --- | --- |
| M1 | drop term (13) | Gateaux identity fails; q-error slope nonzero in the remainder at perturbed q |
| M2 | drop the q/r factor of c | remainder at perturbed r and b is first order |
| M3 | drop the h factors of c | same, at perturbed h and b |
| M4 | swap the a' / a* polarity | θ(1, 0) ≠ the enumerated truth on the asymmetric law |
| M5 | covariates at the counterfactual z, not the observed Z | q-score unsolved |
| M6 | the 1{A = a'} mask applied to counterfactual columns | b-score unsolved |
| M7 | the u in D differs from the u in H_Z | IC mean nonzero after targeting |
| M8 | tilt order b → q | b-score unsolved after one pass |
| M9 | fluctuation fitted on the training fold | cross-fitted score unsolved on V_j |
| M10 | pseudo-outcomes from models fitted on V_j | a leakage witness: a fold-label permutation test changes the estimate |
| M11 | stabilized IC | SE differs at perturbed g (off the truth) |
| M12 | no g tilt (IPSI) | g-score unsolved; the no-mechanism-tilt study control |
| M13 | the S4 typeset M_D | θ1,0 g-score unsolved |
| M14 | ū tilt without an intercept | ū-score unsolved |
| M15 | IPSI sign of [2] | de_ipsi has the wrong sign on a law where it is positive |
| M16 | θ1,0 taken as E[Y] | wrong with Z; equal without Z (both asserted) |
| M17 | natural taken as interventional with Z | refusal asserted; the two functionals differ on the law with Z |

## 5 Studies

### 5.1 Sizing

From `guide/studies.md`, the SE-ratio rule passes when the 99% interval of the SE ratio lies
inside (0.93, 1.07). Fitting the standard deviation √(c / R) to the guide's numbers gives c =
0.55. The pass probability at a true SE ratio of 1 is then:

| R | P(pass), one row | 12 rows |
| --- | --- | --- |
| 2400 | 0.9595 | 0.61 |
| 2800 | 0.9844 | 0.83 |
| 3200 | 0.9943 | 0.934 |
| 3600 | 0.998 | 0.976 |
| 4000 | 0.9993 | 0.992 |

The primary calibration rows run at R = 3600, n = 2000. At R = 3600, the coverage rule (a 99%
interval inside (0.92, 0.98)) passes with probability about 1. At R = 1000, so does the type-I
rule (rejection rate below 0.10 at 99%), and the robustness rule (a 99% bias interval inside
±0.25 SD) passes with probability 0.9999 at a true bias of 0.05 SD and 0.985 at 0.10 SD. Every must-fail control is designed with a predicted bias
of at least 0.5 SD beyond the design test's limit, and then fails with probability about 1.

### 5.2 Study `mediation-static` (PR 1)

Law S, confounded:

| component | specification |
| --- | --- |
| W | W1, W2 ~ U(−1, 1); W3 ~ Bern(0.5) |
| A | logit = −0.2 + 0.8 W1 − 0.6 W2 + 0.4 W3 |
| Z | logit = −0.4 + 1.0 A + 0.6 W1 + 0.3 W3 |
| M1 | logit = −0.3 + 0.9 A + 0.8 Z − 0.5 W2 |
| M2 | N(0.5 A + 0.6 Z + 0.4 M1 + 0.3 W1, 1) |
| Y | logit = −0.8 + 0.5 A + 0.6 Z + 0.5 M1 + 0.4 M2 + 0.3 A·M2 + 0.4 W1 − 0.3 W2 + 0.2 W3 |

A variant of S has Z act on M2 only through M1. Law S0 is S without Z (natural effects). Truths
come from Gauss–Hermite quadrature over M2 and Gauss–Legendre quadrature over W1 and W2, with
exact sums over the binary variables, at a tolerance well below the bias margin.

Learners: correct GLMs for g, q and b. Additive cubic-spline logistic regressions for h and r,
with M1 interactions; no bare gradient boosting. Spline least squares for the pseudo-regressions.
A misspecified learner drops the relevant terms (W1 from g; A from q; M2 and A·M2 from b; M1 from
h and r; the spline basis from the pseudo-regressions).

Families, following `tests/studies/canonical_cde_tmle.py`:

- `interval_calibration`: 6 rows per scenario (S, S variant, S0; ide, iie, ite, or nde, nie,
  nte), at R = 3600, n = 2000. Plus a `shrunken_se_control` and a `noise_control`, which must
  fail.
- `mediation_robustness`, confounded (S): consistent cells for all-correct, and q, h, r, b, g or
  pseudo wrong alone; must-fail cells b+q wrong and b+h wrong, each with a predicted bias at
  least 0.5 SD beyond the limit. R = 1000.
- `mediation_robustness`, unconfounded (S0): consistent cells for h, b, g or pseudo wrong;
  must-fail cells b+h and g+pseudo. R = 1000.
- `root_n_rate`: n ∈ {500, 2000, 8000}, R = 1000.
- `root_n_and_efficiency`: the SE against the EIF standard deviation at the truth.
- `type_i_error`: a null law with M ⟂ A | W (A removed from M1 and M2 and, so the path through Z
  is cut, from Z), so iie = 0; and a null law with A removed from Y and from Z, so ide = 0.
  R = 1000.
- `power`: law S at n = 2000.
- `targeting_necessity`: b wrong, with the untargeted plug-in shown to be biased and the TMLE not.

Comparator: medoutcon at the pinned commit, on S and S0. The comparator is run with its own u
construction, so the q-wrong cell is a documented difference, not a disagreement. Until the R runs
land, the evidence reads "Python property evidence, comparator runs pending".

Cost: about 10.6 CPU-hours estimated, from the CDE study's per-fit time scaled by the number of
nuisances. Budget: 20 CPU-hours. Runs on cloud.

### 5.3 Study `mediation-incremental` (PR 2)

Laws S and S0, with δ ∈ {0.5, 2}.

- `interval_calibration`: 12 rows (two laws, two δ, three effects), R = 3600, n = 2000. Plus a
  no-mechanism-tilt control (M12) whose SE ratio or coverage must fail, and the shrunken-SE and
  noise controls.
- `mediation_robustness`: consistent cells b, q, h, r or pseudo wrong (to be confirmed from the
  remainder at the limits before registration); must-fail cells g wrong, and g with b wrong.
- `g_slow` ladder for C4: g estimated at a deliberately slow rate n^{-1/5} and n^{-1/3}, across
  n ∈ {500, 2000, 8000}. The n^{-1/3} rows must calibrate; the n^{-1/5} rows are a reading of the
  condition's boundary, not a gate.
- `type_i_error`, `power`, `targeting_necessity`, as for static.

Comparator: medshift at the pinned commit, on S0 only (it has no Z). Evidence reads pending until
the R runs land.

Cost: about 21 CPU-hours estimated (the IPSI loop and the extra pseudo-regressions). Budget: 40
CPU-hours. Runs on cloud.

### 5.4 Red-cell reading and placement

Per `guide/studies.md`:

- A red calibration cell blocks the shipping interval for its family and scenario. The
  implementer reads the failing rule (SE ratio, coverage, or bias) against the remainder of 2.4
  or 2.5 before changing anything. A wider band is never the fix.
- A red consistent robustness cell means the claimed configuration is wrong. The claim is
  withdrawn from the contract, not the cell.
- A must-fail control that passes means the design cannot detect the failure. The control is
  redesigned with a larger predicted bias; the study is not shipped without it.
- A red comparator cell is read against the documented differences (the u construction, the
  separate cross-fits, the IC centring, the sign of [2]). Only an unexplained difference blocks.
- Study cost and rerun time never justify a weaker option or a new roadmap row.

The Python studies run on cloud. The R comparator phases run locally later and are non-blocking.

## 6 Plots and assessment

Every plot and every assessment row gets a mediation entry. Plots:

| plot | mediation behaviour |
| --- | --- |
| forest | draws, one row per block and effect |
| influence | draws |
| overlap | draws g, a new branch; for IPSI, g and gδ |
| calibration | draws |
| learners | draws, or the generic ValueError when no learner record is kept |
| curve | CapabilityError (no curve) |
| weights | existing refusal message |
| balance | existing refusal message |
| repeats | existing refusal message |
| bootstrap | refuses: "this fit holds no bootstrap" |
| sensitivity, confounding, targeting, zipper | unchanged behaviour for an unsupported family |

Assessment:

| row | mediation behaviour |
| --- | --- |
| support | supported |
| score_equations | supported |
| nuisance_models | supported |
| validate | runs the three above |
| corrections | NOT_APPLICABLE / INVALID_DECLARATION |
| truncation_curve | IMPLEMENTATION_GAP X82 |
| refute | IMPLEMENTATION_GAP X82 |
| omitted_confounding, robustness_value, elements, benchmark, contour, simulated_confounding, evalue, marginal_bounds | IMPLEMENTATION_GAP X82 |
| missingness, tipping_gamma | NOT_APPLICABLE / INVALID_DECLARATION |

Sweep kinds in `KINDS` (`_capability_sweep_support.py:3199`), each `_kind(fit, *_READ)`:
mediation_interventional, mediation_natural, mediation_three_arm, mediation_continuous_outcome,
mediation_incremental, mediation_incremental_natural.

Plot-matrix families (`test_plotting_result_matrix.py:419`): mediation_interventional and
mediation_incremental. The matrix adds the result class `MediationResult`, the method
mediation/tmle, and the family "mediation" in `_FAMILY_METHODS`.

## 7 Docs

Per `.claude/rules/documentation.md`, each page is written for its reader. Run
`python -m tests.prose` and `python -m tests.docs_impact --worktree --body-file <draft>` before
each PR.

New pages:

- `docs/technical-reference/mediation.md` (statistician): estimands, identification, the EIF, the
  corrected remainder with the enumeration evidence, the robustness table, the rate conditions,
  and the documented differences from medoutcon and medshift.
- Two method-evidence pages, one per study.
- A section of `docs/technical-reference/evidence.md`, "Mediation estimands outside the target
  registry", gated by `tests/unit/test_mediation_registry.py`. `TARGETS` is the Qbar/submodel
  registry, and mediation does not fit it.
- Rows in the `docs/technical-reference/index.md` matrix.
- A user-guide mediation page (data scientist), plus entries in the user guide's
  `estimands.md`, `data-design.md`, and `natural-extension-verdicts.md`.

Edits:

- `docs/architecture-invariants.md:209`: remove mediation from the placeholder list.
- `docs/user-guide/capabilities.md:145`.
- `docs/technical-reference/hard-stop-review.md:144`: the F6 mediation-under-a-tilt row.
- `docs/development/method-benchmarking.md:381`: the medoutcon row, plus a medshift row.
- `docs/references.md:2850-2854` and `2951-2955`, plus Tchetgen Tchetgen and Shpitser (2012).
- `docs/roadmap.md`: lines 76, 156 and 757-769, and a new F43 entry (section 8).
- `tests/docs_map.py`: the new modules.

A tutorial is a separate, later thread (open question 10).

## 8 Order of work and dependencies

R1 (Riesz) refuses mediation, so X5 does not wait for it.

PR 1, static and natural effects:

1. The exact-law law and tests of 4.1, with the mutation hooks M1-M11 and M16-M17, before any
   engine code.
2. Design, estimands, data container, and refusals (3.1, 3.3, 3.8).
3. Engine: nuisances, static targeting, summary, result (3.4).
4. Methods, assessment, plots and sweep entries (3.2, 3.5, 3.6, 6).
5. Register and run `mediation-static` on cloud. The PR opens only after its Python studies pass.
6. Docs (7) for static and natural effects.

PR 2, IPSI:

1. The IPSI exact-law tests, the remainder checks of Lemma S2, and M12-M15.
2. The IPSI loop, keys and summary.
3. Register and run `mediation-incremental` on cloud. The PR opens only after its studies pass.
4. Docs for IPSI.
5. Roadmap: rewrite X5 to hold the remaining compositions (the X91 precedent) and add F43.

Later PRs: the medoutcon and medshift comparator registrations, run locally and non-blocking.

## 9 Open questions

1. Read the Biometrika correction (asae009) and reconcile it with 2.4. Recommendation: proceed
   meanwhile, because the corrected remainder is verified by enumeration and pinned by a test.
2. Confirm the counterfactual-regression u construction of 2.3 step 2. Recommendation: yes. It is
   bounded, needs no inverse weights, and makes the b-alone configuration consistent.
3. Confirm the completed IPSI g covariates of 2.5 against S4. Recommendation: yes, with M13 as the
   witness.
4. Should stopping rules other than "relative" be refused? Recommendation: yes; the static solve
   is exact and the IPSI loop needs one rule.
5. Multi-arm static effects, continuous outcomes, and in-sample fits (cross_fit=False).
   Recommendation: they stay experimental until a study measures them, or add scenarios to
   `mediation-static` if the reviewer wants them shipped.
6. Add a proportion-mediated estimand? Recommendation: no. Its denominator can be near zero, and
   no source in sources.md gives its inference.
7. Confirm the class names (MediatedTreatment, InterventionalMediation, NaturalMediation,
   IncrementalMediation) and the parameter keys. Recommendation: accept them as given.
8. Rewrite X5 for the remaining parts, or open a new row? Recommendation: rewrite X5 (the X91
   precedent).
9. Reserve F43 for non-binary Z. Recommendation: yes; it is the next free F id in TRACKER.
10. Ship a tutorial with X5? Recommendation: no; a separate, later thread.
11. Wait for R1? Recommendation: no; R1 refuses mediation.

## Appendix A: the enumeration check of the remainder

The check builds a random law over binary (W, A, Z, M, Y), seed 3, with a' = 1 and a* = 0. It
derives h and r from the joint law and computes u, v and θ exactly. It then perturbs every
nuisance by uniform noise on (−0.15, 0.15), and evaluates P D(η1) − θ by summing over the 16 cells
of (w, a, z, m), with E(Y) from b. It compares the result with the typeset Theorem 4, and with the
corrected form of 2.4.

Output:

```
P D_eta - theta at truth:            -5.6e-17
remainder by enumeration              0.0025665558318753723
typeset Thm 4 (term3 g'/g1*)          0.0029731969048883942
term3 g*/g1* + extra                  0.002566555831875426
Lemma 2(i) (b,u,v) right, g,q wrong:  0.009641024601655723
Lemma 2(ii) (g,b,u) right:           -1.1e-16
(i) v,q,h,r right; g,b,u wrong:      -5.6e-17
(i) v,b,q right; g,h,r,u wrong:       0.0
(i) v,b,u right; g wrong, q right:   -5.6e-17
(ii) g,q,h,r right; b,u,v wrong:     -1.1e-16
(ii) g,b,q right:                    -5.6e-17
```

The essential code. `D` is (5)-(7) with c in the form g' q h* / (g* r h'):

```python
c = G(ap,w)*Q(z,ap,w)*H(as_,m,w)/(G(as_,w)*R(z,ap,m,w)*H(ap,m,w))
t5 = (a==ap)/G(ap,w)*c*(y-B(ap,z,m,w))
t6 = (a==ap)/G(ap,w)*(U(z,ap,w)-sum(U(zz,ap,w)*Q(zz,ap,w) for zz in (0,1)))
t7 = (a==as_)/G(as_,w)*(sum(B(ap,zz,m,w)*Q(zz,ap,w) for zz in (0,1))-V(as_,w))
D = t5+t6+t7+V(as_,w)
# extra term missing from the typeset Theorem 4:
extra = sum(pw[w]*(g(as_,w)/G1(as_,w)-g(ap,w)/G1(ap,w))
            *sum(U1(z,ap,w)*(Q1(z,ap,w)-q(z,ap,w)) for z in (0,1)) for w in (0,1))
```

`tests/unit/test_remainder_mediation.py` is to carry this check.

## Appendix B: sizing

The pass probability of the SE-ratio rule is p(R) = 2Φ(0.07 / √(c/R) − 2.5758) − 1, with c =
0.55 fitted so that p(800), p(1600) and p(2400) match the guide's 0.16, 0.80 and 0.95. A family
of k rows passes with probability p(R)^k. The coverage rule at R = 3600 and true coverage 0.95,
and the type-I rule at R = 1000 and true size 0.05 each pass with probability above 0.999. The
robustness rule at R = 1000 passes with probability 0.9999 at a true bias of 0.05 SD and 0.985 at
0.10 SD; a consistent cell whose finite-n bias exceeds 0.05 SD is read before registration.
