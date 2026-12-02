# X5 plan: natural and interventional mediation effects

Rev 9.0, 2026-12-02 (IPSI calibration route amended after the ipsi-1 pilot, 5.1, 5.4 and 5.6)

This plan is meant to stand alone. A reviewer and then an implementer read it with no other
context. Code anchors are `file:line` at cleverly-tmle commit 305c37ce. Notation follows Díaz,
Hejazi, Rudolph and van der Laan (2021), cited as [1]. Hejazi, Rudolph, van der Laan and Díaz
(2023), on stochastic interventional effects, is cited as [2]. `rows/X5/sources.md` lists the
sources. [1] locators are arXiv:1912.09936v2 locators, marked "(arXiv)".
`rows/X5/sources-published.md` maps every [2] locator to the published *Biostatistics* 24(3)
text (for example arXiv Theorem 2 is published Theorem 3.1, arXiv Lemma 3 is Lemma 3.4, arXiv
Theorems 3 and 4 are Theorems 4.1 and 4.2) and found no difference of substance; the code and
docs cite the published numbers. The published *Biometrika* text of [1] could not be read
anywhere (no access), so [1] keeps its arXiv locators.

## 0 Sources read

- `rows/X5/sources.md`: the source list, locators, and sources.md's own concerns about [1] and [2].
- `rows/X5/sources-published.md`: the published locators of [2] that this plan cites.
- [1] (arXiv), including the main text: section 2 (the parameter and identification), section 3
  (the EIF, terms (5)-(7), and the binary-Z form (12)-(14)), section 4.1 (the one-step), and
  section 4.2 (the cross-fitted TMLE, Steps 1-6, p.10-11). The last paragraph of section 4.2
  (p.11) is the remark on a non-binary Z. Also the supplement: Lemma 1 (the u regression), Lemma
  2 (robustness configurations), Theorem 2 (asymptotics), Theorem 3 (the TMLE, with its proof),
  and Theorem 4 (the second-order remainder).
- [2], published numbering: Section 2.3 (Assumptions A2-A6, including A3, mediator positivity),
  Theorem 2.1 (identification), Theorem 3.1 (the EIF, eqs. (3.9)-(3.12)), Lemma 3.3 (the
  exponential-tilt score), Lemma 3.4 (the binary-A IPSI score, eq. (3.17)), Lemma 3.7 (multiple
  robustness under tilting), Theorem 4.1 (one-step, conditions C1-C4), Theorem 4.2 (TMLE),
  eq. (4.21) (the substitution estimator), supplement S4 (the TMLE algorithm with its g-tilt
  covariates M_D and M_I), and supplement Lemma S2 (the remainder).
- Avin, Shpitser and Pearl (2005), as [1] cites it: natural effects are not identified when a
  mediator-outcome confounder Z is itself affected by treatment.
- `rows/X5/sources-riesz.md` (R1 source audit) D4: the R1 (Riesz) row refuses mediation; `docs/roadmap.md:2010` lists it.
- `docs/references.md:2850-2854` (Díaz et al.) and `:2951-2955` (Hejazi et al.). The first lists
  a Biometrika correction, 111(2):723-726, doi 10.1093/biomet/asae009. That correction is not in
  sources.md and was not read (open question 1).
- Plans repo guides: `guide/science.md`, `guide/linear-remainder-audit.md`, `guide/studies.md`
  (sizing, design rules, red-cell reading), `guide/process.md`, `guide/decisions.md`,
  `guide/step-prompts.md`, the section 6 format of the X81 plan, and `TRACKER` (the next free ids
  are X128 and F43).
- `rows/X5/plan-review.md` and `rows/X5/plan-review-2.md` to `rows/X5/plan-review-8.md` (reviews
  of revs 1 to 8), with their scripts (`rows/X5/scripts/review2/` to `rows/X5/scripts/review8/`).
- The PR 1 implementation record: `rows/X5/progress.md`, `impl-review-1.md`, `impl-review-2.md`,
  `design-review-static-1.md` to `design-review-static-5.md`, and the cleverly-tmle branch
  `claude/project-thread-6opwy9` at 875a173 (`_mediation_targeting.py`, and
  `tests/studies/mediation_static_*.py`, whose sizing rules 5.1 restates).
- The static-1 pilot and its diagnosis: `rows/X5/pilots/static-1/` (`classify.txt`, the pilot
  tables, `diagnosis.md`, `diagnosis-review.md`, `remedy.md`, `route.md`), with their scripts
  (`rows/X5/scripts/diag1/`, `rows/X5/scripts/diag1-review/`, `rows/X5/scripts/route/`).
- The study harness rules that section 5 sizes against: `standardized_bias_verdict`
  (`tests/studies/evidence/inference.py:168`, the scale is the cell's own empirical SD,
  `np.std(errors, ddof=1)` at 188), `BiasVerdict.equivalent` and `.discriminated` (153-161), and
  `bias_discriminated_probability` (`tests/studies/repeated_sizing.py:198`). Also the shipped
  solver `_newton_logistic` (`fluctuation/iterative.py:1395`), whose Newton step backtracks on the
  quasi-log-likelihood.
- cleverly-tmle at 305c37ce: every anchor in section 3, and the CDE exact-law and study files that
  sections 4 and 5 copy (`tests/discrete_law_cde.py`, `tests/unit/test_influence_gateaux_cde.py`,
  `tests/unit/test_remainder_cde.py`, `tests/studies/canonical_cde_tmle.py`).
- Comparators, pinned as decided: medoutcon `307b576790e52c70d05fef8af00e9a88a2147e06` (static
  effects; `fit_nuisance_u` at `R/fit_mechanisms.R:596`, EIF re-centred at the TML estimate at
  `R/estimators.R:996-998`) and medshift `0ae0572fc5e37a8595b798909057afbc48304236` (IPSI without
  Z only).

Five results come from computation, and appendix A says how each was obtained.

1. The typeset Theorem 4 remainder of [1]'s supplement is wrong (2.4). One configuration of
   Lemma 2(i) is not robust, and Theorem 2(ii) needs one more rate product.
2. The S4 g-tilt covariates of [2] leave out the g-score of θ1,0 (2.5).
3. The pooled multi-column TMLE submodel under-covers on law S with correct h and r, and a
   weighted per-block submodel with the same scores does not (2.3, from the static-1 diagnosis).
4. The full robustness tables (2.4, 2.5) and every predicted study number of section 5 come
   from exact enumeration on a finite law, from the large-n limit of the estimator on a
   quadrature grid of law S, and from a Monte Carlo pilot of each study cell's own SD.
5. Under the weighted submodel with correctly specified nuisances, S iie and iie_rr cover about
   0.94 at n = 2000 (3,500 draws), with a heavy-tailed IC (5.1).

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
- Shipping intervals: binary and bounded continuous Y for two-level static, natural and IPSI
  effects, each measured in section 5. Three-arm static effects and `cross_fit=False` read
  experimental (open question 5).

Out of scope, and refused with a named reason (section 3.8):

- Non-binary Z. This is a different algorithm (the closing remark of [1] section 4.2, p.11
  (arXiv)), held in a new roadmap entry F43.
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

IPSI effects, from [2] Theorem 2.1, for binary A. Let gδ(1 | w) = δ g(1 | w) / D_δ(w), with
D_δ(w) = δ g(1 | w) + 1 − g(1 | w), be the shifted propensity with odds multiplier δ. This
matches `Incremental(delta)` in cleverly (`interventions/incremental.py:161`), and δ / D_δ² is
`IPSISet.binary_derivative` (`interventions/incremental.py:548`). Mapping [2]'s letters to [1]'s:
m → b, b(l | a, w) → q, d → r, e → h, [2]'s z → M, and l → Z. Then:

- θ1,δ: treatment drawn from gδ, with both Z and M following it: Σ_a ∫ b q p(m | a, w) gδ(a | w).
- θ2,δ: treatment drawn from gδ, but M drawn from its natural marginal p(m | w).
- θ1,0: the same functional at δ = 1. It equals E[Y] only when there is no Z, and the plan does
  not use E[Y] as its estimate (mutation M16).

[2] reports ψ_D = θ1,0 − θ2,δ and ψ_I = θ2,δ − θ1,δ. cleverly reports the
intervention-minus-natural sign, consistent with its other incremental effects:

- de_ipsi = θ2,δ − θ1,0
- ie_ipsi = θ1,δ − θ2,δ
- te_ipsi = θ1,δ − θ1,0 = de_ipsi + ie_ipsi

These are the negatives of [2]'s ψ, and a polarity witness pins the sign (M15). With no Z, θ1,δ
equals Kennedy's IPSI mean, an identity witness against the existing `ey_ipsi`; on law S0 the two
agree to 1e-10 (appendix A). The identification needs the no-confounding conditions above and
[2]'s Assumption A3 (published Section 2.3): 0 < g(1 | w) < 1, p(m | a, w) > 0 and
p(m | a, z, w) > 0 wherever p(m | w) > 0. The odds shift keeps the intervention inside the
treatment support, so δ itself adds no positivity condition, but the mediator part of A3 is what
bounds H2 = (gδ / h)(q / r) below. `_mediation_identification` lists A3 for IPSI and the
positivity condition above for static effects.

### 2.2 Efficient influence functions

Static. [1] gives the EIF as terms (5) to (7), using h(a | m, w) = P(A = a | M = m, W = w) and
r(z | a, m, w) = P(Z = z | A = a, M = m, W = w). For binary Z, (12) to (14) give

```
D_θ(a',a*)(O) = H_Y {Y − b(a', Z, M, W)}
              + 1{A = a'} / g(a' | W) · Δu(W) · {Z − q(1 | a', W)}
              + 1{A = a*} / g(a* | W) · {Ỹ − v(a*, W)}
              + v(a*, W) − θ(a', a*)
H_Y  = 1{A = a'} / g(a* | W) · q(Z | a', W) h(a* | M, W) / {r(Z | a', M, W) h(a' | M, W)}
Δu(W) = E[b(a', 1, M, W) − b(a', 0, M, W) | A = a*, W]
Ỹ    = Σ_z b(a', z, M, W) q(z | a', W),   v(a, W) = E[Ỹ | A = a, W]
```

IPSI. [2] Theorem 3.1 with Lemma 3.4 gives the EIF. In [1]'s letters, write u(m, a, w) =
Σ_z b(a, z, m, w) q(z | a, w); ū(a, w) = E[u(M, a, W) | A = a, W]; Δv(a, w) = E[b(a, 1, M, W) −
b(a, 0, M, W) | A = a, W]; Δs(a, w) = E[b(a, 1, M, W) − b(a, 0, M, W) | W]; q1(w) = ū(1, w) −
ū(0, w); q2(w) = E[u(M, 1, W) − u(M, 0, W) | W]; and J_δ(a, w) = gδ(a | w) / g(a | w). Then

```
D_θ1,δ = J_δ(A,W) q(Z|A,W)/r(Z|A,M,W) {Y − b(A,Z,M,W)} + J_δ(A,W) Δv(A,W) {Z − q(1|A,W)}
       + J_δ(A,W) {u(M,A,W) − ū(A,W)} + δ q1(W) {A − g(1|W)} / D_δ(W)²
       + Σ_a ū(a,W) gδ(a|W) − θ1,δ
D_θ2,δ = gδ(A|W)/h(A|M,W) · q(Z|A,W)/r(Z|A,M,W) {Y − b(A,Z,M,W)} + J_δ(A,W) Δs(A,W) {Z − q(1|A,W)}
       + δ q2(W) {A − g(1|W)} / D_δ(W)² + Σ_a u(M,a,W) gδ(a|W) − θ2,δ
D_θ1,0 = D_θ1,δ at δ = 1 (J = 1, δ / D² = 1)
```

Both families were checked against a numerical Gateaux derivative on a finite law (appendix A.1):
the largest gap over the three static and five IPSI blocks is 1.8e-10.

### 2.3 The estimators

#### Static: [1] section 4.2 (arXiv p.10-11), cross-fitted

For each fold j, with training set T_j and validation set V_j:

1. Fit g, h, q, r and b on T_j. These are the fold-j initial models.
2. Fit u_j by regressing the fold-j plugged difference b̂_j(a', 1, M_i, W_i) − b̂_j(a', 0, M_i,
   W_i) on (A_i, W_i) for i ∈ T_j, and evaluate it at A = a*. At the truth this is [1]'s u
   ((9) of [1]): E[b(a', z, M, W) | A = a*, W] = ∫ b(a', z, m, w) p(m | a*, w) dm. Unlike [1]'s
   Lemma 1 construction (a c-weighted regression on (Z, A, W)), it is bounded, has no inverse
   weights, and is consistent when b is, so a wrong q alone does not bias the estimate (2.4).
3. Tilt q, one single-column weighted tilt per building block k: a logistic submodel for
   q(1 | A, W) with offset logit q̂, no intercept, the column 1{A = a'_k} sign(Δû_k(W)) and the
   regression weight |H_Z^(k)|, where H_Z^(k) = 1{A = a'_k} / g(a'_k | W) Δû_k(W). The weighted
   score Σ_i |H_Z^(k)| 1{A_i = a'_k} sign(Δû_k) (Z_i − q̃_k) equals the clever-covariate score
   Σ_i H_Z^(k) (Z_i − q̃_k), so the submodel solves the same equation as a tilt along H_Z^(k). What
   changes is the path: the column is bounded by 1, and the covariate's magnitude enters as a
   weight, so a row's share of the tilt's information moves from H_i² / Σ H² to |H_i| / Σ |H|
   (`pilots/static-1/remedy.md`). Each block has its own q̃_k. The weight reads g and û only,
   which do not move, so one solve, run to convergence, solves the score exactly. A row with
   Δû_k = 0 has column and weight 0, and a block with no Z has no q tilt. Every tilt in this plan
   is solved by the shipped backtracking Newton of `_newton_logistic`
   (`fluctuation/iterative.py:1395`). An undamped Newton step can diverge on a strong logit error,
   so the design test asserts that every tilt score of every predicted cell is below 1e-10 before
   it reads a prediction.
4. Tilt b, one single-column weighted tilt per block: logistic, offset logit b̂, no intercept, the
   column 1{A = a'_k} and the weight H_Y^(k) ≥ 0, read at that block's q̃_k. Its score
   Σ_i H_Y^(k) (Y_i − b̃_k) is the clever-covariate score, and b̃_k = expit(logit b̂ + β_b,k) at
   A = a'_k, for both values of z. H_Y does not read b, so one converged solve again solves the
   score exactly. In the order q → b no iteration is needed, and [1]'s Step 4 stopping rule is moot.
   The order b → q leaves the b-score unsolved once q moves (mutation M8).
5. û is not recomputed after b moves. It stays fixed, as in [1] and medoutcon, and D uses the same
   û. Using û rather than one recomputed from b̃ changes the remainder only by a term that is
   nonzero when b and q are both wrong, a pair that already fails.
6. Fit ṽ_j by regressing Ỹ_{j,i} = Σ_z b̃_j(a'_k, z, M_i, W_i) q̃_j(z | a'_k, W_i) on (A_i, W_i) for
   i ∈ T_j, and predict on V_j. Here b̃_j and q̃_j are the fold-j initial models with block k's
   pooled tilt coefficients β_q,k and β_b,k. Those coefficients are fitted on every validation row,
   V_j included, so ṽ_j does depend on V_j, but only through them, a vector of fixed dimension (two
   per block). The conditional argument of [1] Theorem 3 has exactly this form: given the pooled
   coefficients, fold j's pseudo-regression is a function of T_j alone, and the empirical process
   term is controlled over the finite-dimensional family indexed by them. The fold-dependency test
   of 4.1 checks this form. Building Ỹ_i from each row's own out-of-fold models would let ṽ_j read
   V_j through b̂_k, k ≠ j, at every row (mutation M10). The same rule fixes step 2, where û_j reads
   only the initial fold-j models and so does not depend on V_j at all.
7. Tilt each block's ṽ, one single-column weighted tilt on its own pseudo-outcome rescaled to
   [0, 1]: the column 1{A = a*_k} and the weight 1 / g(a*_k | W). Its score is the clever-covariate
   score Σ_i 1{A_i = a*_k} / g(a*_k | W_i) (Ỹ_k,i − ṽ_k), and the update is
   ṽ̃_k = expit(logit ṽ_k + ε_k) at a*_k. The estimate is θ_k = mean over i of ṽ̃_k(a*_k, W_i).
8. All blocks share one fold draw and one set of initial nuisances. Each block has its own three
   tilts, one coefficient each for q, b and v: a stack of fixed dimension. ide + iie = ite holds
   exactly, because every effect is a difference of block estimates, and the joint covariance
   comes from the stacked block ICs. medoutcon cross-fits each contrast separately (a documented
   difference).
9. Every static tilt is a single column, so the static fit needs no rank-revealed basis: a tilt
   whose weighted column is zero on every row is skipped (coefficient 0, score identically 0).
   Two blocks no longer share a tilt, so the iie-null law's coincident H_Z columns (θ(1,1) and
   θ(1,0) when p(m | 1, w) = p(m | 0, w)) pose no solve problem. The rank-revealed basis, its
   tolerance and the replicate-37 fixture of 4.1 keep their job in the IPSI loop, whose g, ū and q
   tilts are multi-column (below).
10. The reported influence curve is D at the targeted nuisances. medoutcon re-centres the
    initial EIF at the TML estimate (a documented difference, read in the comparator phase,
    5.5). Contrasts take differences of the same rows' ICs.

The weighted submodel leaves [1] Theorem 3 (arXiv) untouched. Its proof (supplement S4) uses two
facts: the last fit solves the summed scores of (12) to (14), and, given the training folds, the
empirical-process term is controlled over a finite-dimensional family of tilts. Both hold. Each
weighted score equals its clever-covariate score, so P_n D_k(η̃_k) = 0 for every block: on the
finite law of A.1, over every single and pairwise misspecification, the largest |P D_k| at the
weighted targeted nuisances is 8.5e-16 (`check_weighted.py`), and over the engine fits of the remedy
check the largest |mean IC| is 1.7e-12 (`remedy.md`). The family is indexed by two pooled
coefficients per block plus the v tilt's one, so step 6's conditional argument carries over. The
remainder of 2.4 and its rate conditions are properties of D and of the nuisance limits, not of the
submodel, so every consistency verdict of 2.4 stands, and so does the efficiency claim. What the
submodel does move is the TMLE limit of a failing configuration, which depends on the path the tilt
takes (2.4's table and the limits of 5.3 are computed under the weighted submodel). The change is
finite-sample: on law S with oracle h and r at n = 2000, the pooled multi-column submodel lets the
few rows with the largest density-ratio weights absorb the tilt (one row carries a median 13% of the
b tilt's information), and S iie covers at 0.910 with an SE ratio of 0.945; the weighted submodel
covers at 0.948 with 0.993, θ(1,0) at 0.950 with 1.016, ide at 0.945 with 1.003 and iie_rr at 0.950
with 0.999, on the same 2,000 draws and fits (`diagnosis-review.md`, `remedy.md`,
`scripts/diag1-review/`). On S0, Sv and S-cont (400 draws each, the static-1 pilot's spline
learners) no coverage gets worse by more than 2 paired MC SE (the largest fall is Sv iie, −0.0075
with paired MC SE 0.0043), and the paired SE ratios of S0 and Sv move down by 0.005 to 0.045, the
direction of their static-1 over-estimates (S0 nie 1.053, about 1.03 after). medoutcon also moves
the inverse weight 1/g' into case weights.

#### IPSI: [2] supplement S4, with the completed g covariates

The nuisances are g, h, q, r and b as above, plus the pseudo-regressions ū, Δv, Δs and q2 of 2.2.
Each pseudo-regression follows step 2 and step 6's rule: fold j trains on its own models'
pseudo-outcomes on T_j (Δv_j on b̂_j(A_i, z, M_i, W_i); Δs_j on b̂_j(a, z, M_i, W_i) for each a;
q2_j on û_j(M_i, 1, W_i) − û_j(M_i, 0, W_i); ū_j on û_j(M_i, A_i, W_i)), and predicts on V_j.
Here û_j(M, a, W) = Σ_z b̂_j(a, z, M, W) q̂_j(z | a, W) is the plug-in u of fold j's initial
models. The ū tilt then uses ũ(M, a, W) = Σ_z b̃(a, z, M, W) q̃(z | a, W), the plug-in at the
current tilted b̃ and q̃, as its pseudo-outcome. ũ enters only that pooled tilt, which reads every
validation row by construction, as the q and b tilts do; no fold-j fit is trained on ũ.

Fixed at their initial fold-j fits for the whole loop: h, r, Δv, Δs and q2. D uses those same
fits, so the solved scores are the scores of D. The finite-law and law-S computations of 2.5
use exactly this construction. The objects that move are g̃, q̃, b̃, ū̃, and everything computed
from them: ũ, J̃_δ, D̃_δ and q̃1 = ū̃(1) − ū̃(0).

Tilt columns per block, with one θ1,δ and one θ2,δ block per declared δ:

| nuisance | θ1,0 | θ1,δ | θ2,δ |
| --- | --- | --- | --- |
| g (logit g(1 &#124; W)) | q̃1(W) | δ q̃1(W) / D̃_δ(W)² | δ q2(W) / D̃_δ(W)² |
| ū (logit ū(A, W), pseudo-outcome ũ(M, A, W)) | intercept | J̃_δ(A, W) | none |
| q (logit q(1 &#124; A, W)) | Δv(A, W) | J̃_δ(A, W) Δv(A, W) | J̃_δ(A, W) Δs(A, W) |
| b (logit b) | q̃(Z &#124; A, W) / r(Z &#124; A, M, W) | J̃_δ(A, W) q̃ / r | g̃δ(A &#124; W) / h(A &#124; M, W) · q̃ / r |

The loop is: tilt g (along its columns at the current g̃ and ū̃), tilt ū (with ũ recomputed from the
current b̃ and q̃), tilt q, tilt b, and repeat until every score column passes the package
"relative" rule (`fluctuation/_score.py:158`) at `Targeting.tol` (default 1e-10), or until
`max_iter` passes have run. Each tilt within a pass is a full backtracking Newton solve with the
other nuisances held at their current values: `_newton_logistic` for ū, q and b, at its own cap of
50 Newton steps (`fluctuation/iterative.py:1395`), and the line search of `solve_mechanism` for g.
An inner solve that stops at its cap or with an exhausted line search is not a refusal: the next
pass resumes from where it stopped, and only the loop's score check decides convergence. An inner
solve with a non-finite step refuses. An unconverged loop refuses the fit, as dose response refuses
an unsolved pair (`estimators/dose_response.py:1696`).

The g, ū and q tilts are multi-column, one column per block. Each is solved in a rank-revealed
basis: an SVD of the columns that keeps the directions whose singular value exceeds
max(n, k) · ε · s_max, with ε the machine epsilon and k the column count (numpy's `matrix_rank`
default, about 4e-13 of the largest at n = 2000). The tolerance is at rounding level, so it drops
exactly zero and exactly coincident columns only. With intercept-only pseudo-regressions (p1),
ū(1, W) = ū(0, W) at the first pass, so q1 and both δ q1 / D² columns of the g tilt are exactly
zero, and the basis drops them before the solve (the largest dropped singular value is 7e-17 of
the largest over 2,000 p1 fits, `step9_tol.py`). A looser tolerance would also drop near-collinear
directions that are not dependent, and leave their score unsolved: on S0 p1 replicate 37's
second-pass g tilt (smallest singular value 8.5e-7 of the largest) a tolerance of 1e-6 drops one
direction and leaves a score of 2.4e-9 on the original columns, above the 1e-10 assertions of 8
PR 2 step 4, while the rounding-level basis keeps all five and solves them to 3.9e-13
(`r6_drop37.py` of review 6, re-run). Over 1,000 fits each of S p1 and S0 p1, the rounding-level
basis solves the first two g tilts with every score on the original columns below 1.2e-12
(`step9_tol_S.txt`, `step9_tol_S0.txt`).

The weighting of the static tilts is not needed for g, ū or q. Their columns are bounded with no
density ratio: |q̃1| ≤ 1 and |q2| ≤ 1 because ū and u lie in [0, 1], δ / D_δ² ≤ max(δ, 1/δ), J̃_δ
lies in [min(1, δ), max(1, δ)] for a = 1 and is 1/D_δ for a = 0, and |Δv|, |Δs| ≤ 1. The leverage
that the static diagnosis found needs a heavy-tailed column, so the g tilt keeps its multi-column,
unweighted form. The b columns are different: q̃ / r and g̃δ / h · q̃ / r carry the same r and h
density ratios as the static H_Y. PR 2's design test therefore runs the IPSI truth cell on law S at
n = 2000 with oracle h and r, 2,000 draws, and the one-step estimator on the same fits, before its
engine pilot. If any IPSI row's TMLE coverage (the 5 blocks and the 6 effects, since the blocks are
gated rows and a shared error can cancel in a contrast; design review btilt-1) falls below the
one-step's by more than 3 paired MC SE, the b tilt becomes one weighted tilt per block, and the
engine pilot runs on that form. The one-step arm is computed from the initial fits whether or not the
loop converges; the rule is read on the kept draws and again with each refused loop counted as a
TMLE miss, and fires if either reading fires. Because the rule is relative, the same harness runs a
positive control fixed with it: static law S, cell oracle_hr, 2,000 draws, the pooled multi-column
tilts (M20) against the static one-step on the same fits. A firing check row decides "weighted"
whatever the control shows. "Unweighted" needs no check row firing and the rule firing on the
control's iie in both readings; with nothing firing and the control missed, the decision is
"weighted", the conservative branch, with no rerun (design reviews btilt-1 and btilt-2,
`tests/studies/mediation_incremental_btilt.py`). Unlike
the static H_Y, an IPSI block's b column H_b,k (the table's b row) is nonzero in both arms, so a
single 1{A = a} column would leave the other arm's rows out of the solved score. The weighted b tilt
of block k therefore has the column 1 on every row and the weight H_b,k ≥ 0 (each b column is a
product of q̃, 1/r, J̃_δ, g̃δ and 1/h, all non-negative, so no sign column is needed): b̃_k =
expit(logit b̂ + β_k), whose weighted score Σ_i H_b,k (Y_i − b̃_k) is the clever-covariate score,
for any β_k, so P_n D = 0 holds as for the static tilts. Each block then has its own b̃_k and ũ_k,
and the ū and q tilts that read them run per block. If the rule fires, every IPSI TMLE limit,
prediction and kind of 5.4 and 2.5 is recomputed under that form, and the cells re-chosen by the
rules of 5.1, before the engine pilot, as rev 8 did for the static tilts (whose limits moved by up
to a factor of 4.5, h+b). That rule is fixed now.

The loop needs far more passes than `Targeting`'s default `max_iter = 20` (`methods.py:830`). The
plan's pilot loop (`gap_pilot.py`, `gap_maxpass.txt`, law S, R = 1,000 per cell, one seed, a cap of
2,000) takes, at the truth and n = 2000, a median of 9 passes, p99 29 and at most 73; at the truth
and n = 500, median 16, p99 92, at most 318; with the g error g_t of 5.4 at t = 1 and n = 2000,
median 17, p99 136, at most 1,251; at t = 0.84 and n = 500, median 22, p99 196, at most 971. Between
2.5% (truth, n = 2000) and 59% (g, n = 500) of fits need more than 20 passes. The pilot's bar is an
absolute score of 1e-10. The engine's relative rule divides each column's score by mean(|h|), 0.11
to 0.27 for these columns (`r4_colscale.py` of review 4), so it is 4 to 9 times stricter; on the
same draws it moves the median and p99 by at most one pass and raises the largest count by 7
(`r4_relrule.py`; the n = 500 cells re-run here, `rerun_r4_relrule_n500.txt`), because the last
passes converge fast. The engine solver gives the same counts (`gap5_maxpass.txt`). With a cap of
2,000 none of those 4,000 fits stayed unconverged; with a cap of 500, 3 would have.

So the mediation IPSI loop resolves a `max_iter` left at the `Targeting` default to 2,000 passes, as
survival DRTMLE resolves it to its drift loop's cap (`methods.py:2283`, `SURVIVAL_DRIFT_MAX_ITER`).
A value the user sets is honored; as in that precedent, an explicit 20 is read as the default. Every
study of 5.4 runs at the resolved 2,000. A refused fit (an unconverged loop, or a fit refused for a
non-finite inner step) counts against the study's failure bound of 0.01, which the harness applies
per cell: a cell may lose floor(0.01 R) replicates, and a cell that lost any must still pass every
verdict leg with the failed values set to each split of the surviving range (`failures.py:147-160`
and its module docstring). The consistent family's pass probability includes both that leg and the
chance that a cell's refusals exceed floor(0.01 R) (5.1).

The design test's engine pilot reports each cell's pass distribution and refused share, and no cell
is declared with a refused share above 0.005 in that pilot or in an extended pilot of 5.1. A cell
above it has its refused fits replayed at a larger cap. If the fits that converge there bring the
share to 0.005 or less, the study declares an explicit `Targeting(max_iter=N)` for that cell's
family at the cap they needed; the engine's resolved default stays 2,000, and changing it is an
engine change with its own evidence, not a study setting. If the share stays above 0.005, the
stalled fits are diagnosed, and the cell is fixed or redesigned before declaration, not declared
with them. On the plan's pilots with the engine solver (`own6_*.txt`) every cell refuses at most one
fit of 1,000.

The one refused fit of S0 p1 (replicate 148) is a drift of g̃ toward 1 across passes, not a failure
of one inner solve. Every g score is below 1e-13 through pass 17, while the largest logit g̃ climbs
from 1.59 at pass 0 to 13.1 at pass 14 and 17.0 at pass 17; at pass 18 sixteen rows reach g̃ = 1 in
floating point and the g step is non-finite, after which every score is NaN and the pilot ran it to
the cap (`r5_nan148.py` of review 5, re-run in `rerun_r5_nan148.txt`; `stall_nan.py`,
`stall_nan_S0_p1.txt`). With p1, q2 is a constant and q1 starts at zero, so at the first pass the g
tilt has only the δ q2 / D² directions; the replay shows the drift that follows, and the plan claims
no finer cause. The pilot passes logit g̃ to the solver unclipped; the engine shrinks offsets with
`submodel_alpha` (Bounds) and `solve_mechanism` clips g at `_LOGIT_GUARD`. Clipping only the g
offset at that guard still fails at pass 18 in the replay, so the non-finite value enters through
the script's own unclipped update. How the engine ends this draw (`nonfinite_step`, a bounds
refusal, or the cap) is not predicted here; it is a refusal in each case, and the design test reads
the code it reports. The other slow p1 fit, replicate 958, converges in 1,170 passes. The S0 h1+p1
refused fit, also non-finite from some pass on, was not replayed.

The engine-solver pilots also record each inner solve and its failure code (`engine_diag.py`,
`engine_diag.txt`): over 1.5 million inner solves in the IPSI and static pilots at R = 1,000, at the
engine's inner cap of 50, the largest Newton step count is 9, no solve reaches the cap, and no line
search is exhausted. Non-finite steps occur only in the two refused fits above. `singular_hessian`
is returned 7,026 times, in two groups. 7,000 are the first-pass g tilt, once per fit in every cell
with p1 (S p1, h1+p1, r1+p1, b1+p1; S0 p1, h1+p1, b4+p1): with p1 its q1 and δ q1 / D² columns are
exactly zero (column RMS on S p1 0, 0, 0.15, 0, 0.15; `r5_singular.py` of review 5, re-run), and the
pilots solved it through `_solve_step`'s `pinv` fallback. The other 26 are 13 converged fits in each
of S0 p1 and S0 h1+p1, the same 13 replicates in both (37, 151, 219, 289, 470, 519, 539, 604, 658,
763, 953, 961, 995), all at the second-pass g tilt. Its five columns are nonzero but near-collinear
in every S0 p1 fit: the smallest singular value is 3e-7 to 1.4e-6 of the largest in the 13 fits that
carry the code, and the Hessian condition at the solved coefficient has a median of 2.3e10 over
1,000 fits and exceeds the engine's 1e12 threshold in 12 of the 13 (the code is set at any Newton
iteration whose condition exceeds it) (`r6_pass1_cond.py` and `r6_sing_all.py` of review 6;
`step9_tol_S0.txt`, and for S0 h1+p1 `rerun_r6_sing_S0_h1p1.txt`). The two refused fits carry one
code each, at the first pass. The rank-revealed basis above drops the exactly zero columns and keeps
the near-collinear ones, so the second group still returns `singular_hessian` on a converged solve
with every score below 1e-12; 3.4 says how that code is recorded. So the inner cap of 50 is kept,
and the design test reports all four codes for the engine with its learners.

On law S the population loop converges for every declared cell of 5.4 (in 0 to 218 passes),
including the strong q error q2 (logit + 2(2A − 1)), which converges in one pass. With undamped
steps the same loop stalls on q2 (max score 2.4e-2 after 199 passes); that is a defect of the
undamped step, not of the loop. A second hazard is the line search itself. The plan's own solver
(`pop.tilt`) compares log-likelihoods written as y·η − log(1 + e^η), and in the IPSI g1+b1
population cell it rejects every halving and leaves the b-score at 1.9e-4. An acceptance of any step
that lowers the largest score repairs that cell but is unsafe: on two seed-21 draws of the q2 pilot
it accepted steps that drove the q coefficients to about 1e11, and the loop stalled at a q-score of
9.5e-3 for 500 passes (`stall_q2.py`, `stall_q2b.py`). The engine's `_newton_logistic` (relative
slack `_LINE_SEARCH_SLACK = 1e-11`, `fluctuation/iterative.py:187`, log-likelihood from clipped
probabilities, `fluctuation/_score.py:165`, no score-based acceptance) solves both: the captured
g1+b1 b tilt to 6e-17 and the captured q2 tilt to 4e-14, and the g1+b1 population loop converges in
20 passes with every tilt routed through it (`g1b1_engine_solver.py`, `diag_g1b1_engine.py`). So the
engine solver is used as it is, with no score-based acceptance, and every R = 1,000 pilot of section
5 was rerun with it (`POP_TILT=engine`, `own6_*.txt`; the means agree with the script's own solver
to three decimals wherever that solver converged, appendix A). The targeting unit test of 4.1 runs
the g1+b1 population nuisances and a stalled q2 draw through the engine and requires every score
below 1e-10.

The estimates are the substitution eq. (4.21) of [2]: θ1,0 = mean of Σ_a ū̃(a, W_i) g̃(a | W_i);
θ1,δ = mean of Σ_a ū̃(a, W_i) g̃δ(a | W_i); θ2,δ = mean of Σ_a ũ(M_i, a, W_i) g̃δ(a | W_i), at
the observed M_i.

#### Bounds

- Static: every denominator, g, h and r, is truncated at the lower bound that `resolve_g_bounds`
  resolves (`utils/bounds.py:123`; auto = 5 / (√n log n)).
- IPSI: g is not truncated. J_δ lies in [min(1, δ), max(1, δ)] for a = 1 and is 1/D_δ for a = 0,
  and the g columns δq/D² are bounded. h and r are truncated, which bounds H1 and H2.
- q and gδ are never truncated.
- Offsets pass through `shrink_probabilities` (`utils/bounds.py:89`) with `submodel_alpha`.

There is no weight stabilization. Scaling a covariate by a constant leaves the solved score
unchanged, and an identity test pins that. A stabilized-EIF mutation (M11) is witnessed off the
truth, because at the truth the stabilization factor is 1.

### 2.4 Static remainder and robustness

Write g' = g(a' | W), g* = g(a* | W), use the subscript 1 for limits, and let κ = q h* / (r h').
Checking the typeset supplement Theorem 4 of [1] (arXiv) by enumeration gives this corrected
second-order remainder R = P D(η1) − θ:

```
R =  (v1 − v)(1 − g*/g1*)
   + (g'/g1*) ∫ (κ1 − κ)(b − b1) q p(m | z, a')
   + (g*/g1*) ∫ (u − u1)(q1 − q)
   + (g'/g1*) ∫ κ (b1 − b)(q1 − q) p(m | z, a')
   + (g*/g1* − g'/g1') ∫ u1 (q1 − q)
```

The integrals run over (z, m) given W, and P averages over W. On two independent finite laws the
enumeration equals the corrected form and not the typeset one (this plan's law: 0.0025665558
against typeset 0.0029731969; the reviewer's law: 0.0630590199 against 0.0646775446). The two
differences are:

- The third term's weight is g*/g1*, not the typeset g'/g1*. The supplement's (S4) already
  writes g(a')/g1(a*) for the mean of term (6), which should be g(a')/g1(a'); the error enters
  there.
- The last term is missing from the typeset theorem. It is a product of the g error and the q
  error, and it vanishes for natural effects, which have no q.

The docs call this a defect of the arXiv supplement and do not cite the Biometrika correction
unread. sources.md doubts the second term's weight g(a') / g1(a*); that weight is correct
((1/g1') c1 = κ1 / g1*).

With the plan's u, terms 3 and 4 cancel to (g*/g1*) ∫ (∫ b1 p* − u1)(q1 − q), a pseudo-error times
a q-error, so q alone is not a problem. With b right, R = ∫ u (q1 − q)(1 − g'/g1'), so g with q
fails. The full table, every single and pairwise misspecification, comes from the finite law of
appendix A.1 (W with 8 levels, M with 6). "p" means every pseudo-regression wrong at once (u and
v). Values are max over blocks of |bias|: the one-step limit P D(η1) − θ and the TMLE limit under
the weighted submodel of 2.3 (`check_weighted.py`, `check_weighted.txt`; the pooled multi-column
submodel gives other failing values, all above 1e-4 as well, and the same consistent cells).

| wrong | one-step | TMLE | verdict |
| --- | --- | --- | --- |
| none, g, q, h, r, b, p (each alone) | ≤ 1e-16 | ≤ 3e-16 | consistent |
| g+h, g+r, q+h, q+r, h+r, h+p, r+p, b+p | ≤ 1e-16 | ≤ 3e-16 | consistent |
| g+q | 1.38e-3 | 1.61e-3 | fails |
| g+b | 5.16e-3 | 4.73e-3 | fails |
| g+p | 2.40e-2 | 1.87e-2 | fails |
| q+b | 7.78e-3 | 4.19e-3 | fails |
| q+p | 9.79e-3 | 5.12e-3 | fails |
| h+b | 1.26e-2 | 4.83e-3 | fails |
| r+b | 5.48e-3 | 5.86e-3 | fails |

The reviewer's independent enumeration reproduces the same seven failing pairs with the plan's
u. Lemma 2(i)'s typeset configuration "(b, u, v) right" fails when g and q are both wrong
(−0.01250 on the reviewer's law, 0.00964 on this plan's).

`tests/unit/test_remainder_mediation.py` pins the corrected closed form, the typeset mismatch,
and this whole table: every cell's per-block signed value, with each consistent cell below a
named absolute floor of 1e-12 and each failing cell above 1e-4.

Rate conditions for root-n inference (static): each product in R is o_P(n^{-1/2}):
||v̂ − v|| ||ĝ − g||, ||κ̂ − κ|| ||b̂ − b||, ||û − u|| ||q̂ − q||, ||b̂ − b|| ||q̂ − q||, and the new
||ĝ − g|| ||q̂ − q||. Positivity bounds every ratio.

### 2.5 IPSI: covariates, remainder, robustness

S4 of [2] gives the g-tilt covariates M_D = −[gδ(1 − gδ) / (g(1 − g))] q2 and M_I = [·](q2 − q1),
where [·] = δ / D². They span {δq1/D², δq2/D²}. θ1,0 has the g-score q1(W)(A − g(1 | W)), and its
q1 part lies outside that span. The plan tilts g along one column per block (2.3 table). On a
finite law at δ = 2, after the S4 tilt E[q1(A − g̃)] = −1.12e-3, and after the plan's tilt it is
0 (`ipsi_span.py` of the review). Mutation M13 pins this. The weighted static submodel of 2.3 does
not reach the g tilt: its columns are bounded and carry no density ratio, so it stays multi-column
and unweighted, and the IPSI b tilt is weighted only if PR 2's declared check of 2.3 (IPSI) calls
for it. Nothing in this section depends on that choice, since the remainder is a property of D.

The remainder is [2]'s Lemma S2. Its typeset form is not trusted, given 2.4; the table below
comes from enumeration on the same finite law (W 8 levels, δ ∈ {0.5, 2}), with "p" meaning ū,
Δv, Δs and q2 all wrong.

| wrong | one-step | TMLE | verdict |
| --- | --- | --- | --- |
| none, q, h, r, b, p (each alone) | ≤ 2e-16 | ≤ 1e-16 | consistent |
| q+h, q+r, h+r, h+p, r+p, b+p | ≤ 2e-16 | ≤ 1e-16 | consistent |
| g | 3.79e-4 | 1.51e-4 | fails |
| g+h, g+r | 3.79e-4 | 1.51e-4 | fails |
| g+q | 6.39e-4 | 1.03e-3 | fails |
| g+b | 6.55e-4 | 2.97e-4 | fails |
| g+p | 3.70e-3 | 5.24e-4 | fails |
| q+b | 4.29e-3 | 1.69e-3 | fails |
| q+p | 7.85e-3 | 4.91e-3 | fails |
| h+b | 7.82e-3 | 2.27e-3 | fails |
| r+b | 2.40e-3 | 2.67e-3 | fails |

This agrees with [2] Lemma 3.7 (every configuration needs g1 = g). The table is pinned in
`test_remainder_mediation.py` like the static one. With W at 3 levels the g tilt has as many
columns as W has levels and fits g exactly, so the g cells read 0; the IPSI exact-law test uses
at least 8 W levels.

The g failure is small after targeting. On law S, the wrong propensity g1 of 5.3 (logit g − 2 W1 W2,
inside the static truncation bound at n = 2000) biases the one-step estimate of the block θ1,δ by up
to 0.33 SD (δ = 2) and the TMLE estimate of the same block by 0.03 SD, because the g tilt removes
the error along the directions D reads. At the effect level the TMLE bias is at most 0.08 SD
(te[0.5], 5.4). The TMLE's g bias is second order as the error vanishes. Along g_t = expit(logit g −
t · 2 W1 W2), bias / t² for θ1,δ at δ = 0.5 is −0.0019 for t ≤ 0.1; it is not constant beyond that
range and falls in magnitude to −0.0010 at t = 0.4, so the bias grows more slowly than t² there.
Without the g tilt, bias / t² grows like 1/t, that is, bias / t is about constant: first order
(appendix A.3). These are limits, with the pseudo-regressions at their true values. A fitted
pseudo-regression is not, and the g tilt's columns are built from it, so a g cell also carries the
g+p product of the table above, sized by the pseudo-regressions' estimation error, which a limit
with true pseudo-regressions cannot show. Section 5.4 measures it and sizes the g cells from pilots,
not from limits.

The interval needs [2] Theorem 4.1's conditions C1 (bounded EIF), C2 (the three product rates) and
C4: P{∫(ĝ − g) dκ}² = o_P(n^{-1/2}). The contract states them. No study of section 5 measures C4.
The condition is carried by [2] Theorem 4.1, by the exact-law t² test of 4.1, which pins the
second-order behaviour of the g-only TMLE bias as t → 0, and by the no-g-tilt control of 5.4 (M12),
which shows the g error entering at first order once the tilt is removed. The reason no study
measures C4 is computed (appendix A.3), along the single direction 2 W1 W2 of the g error. The IPSI
estimator does not truncate g (Bounds), so the ladder borrows a positivity limit from the static
bound: g stays inside 5/(√n log n) on the continuous W support. With the largest such error at a
ladder's smallest n (t = 0.84 at n = 500), the rate r = 1/5, which violates C4, predicts a largest
bias of 0.11 SD at n = 8000 and reaches the detection threshold of 0.38 SD only between n = 512,000
(0.34) and n = 2,048,000 (0.43). The rate r = 1/3, which satisfies C4, stays at or below 0.09 SD at
every n. A larger constant does not help along this direction: beyond t ≈ 0.4 the g-tilt bias
saturates (0.084 SD at t = 1, n = 2000), and a larger t leaves the positivity limit. Other
directions of g error were not computed. So a ladder that separates the rates needs n near 10^6,
more than a hundred times the largest n of any study here (8000), and its outcome is the population
value that the exact computation already gives. The g_slow ladder of 5.4 is a slow-g robustness
check and makes no claim about C4.

### 2.6 Linear-remainder verdict

**No linear remainder.** Per `guide/linear-remainder-audit.md`, an estimator has a linear
remainder term when a nuisance is fitted on an estimated index, or a plug-in stage regresses on a
quantity whose own error enters at first order. Here:

- Every term of the corrected R in 2.4 is a product of two nuisance errors.
- The IPSI remainder is second order: the TMLE's g bias scales as t² as t → 0 (2.5), and every
  cell of the 2.5 table that is consistent reads below 1e-15.
- u, v, s, ū, q2 and h regress generated or observed outcomes on fixed covariates (A, W), W or (M,
  W); Δs and q2 are the W-only fits, pooled over arms (5.4). None regresses on an estimated index.
  The error of a generated outcome enters R multiplied by another error.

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
  effects; A3 and C4 for IPSI), required nuisances (g, h, q, r, b and the pseudo-regressions),
  the `dr_condition` from the tables of 2.4 and 2.5, references, and model restrictions.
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
    riesz_tmle is refused because R1 refuses mediation (`rows/X5/sources-riesz.md` (R1 source audit) D4).
- Estimation dispatch (7548), `planned_fits` (7624), and `_checked_method` (7642) gain a
  mediation branch: `_mediation_estimator` and `_estimate_mediation`, modelled on 7728 and 7745.

### 3.2 Methods (`src/cleverly/methods.py`)

- `ModelSpec` (457) gains `mediated_treatment_learner` (h, defaulting to `treatment_learner`)
  and `mediated_intermediate_learner` (r, defaulting to `intermediate_learner`).
  `intermediate_learner` fits q, and `pseudo_learner` fits u, v, ū, Δv, Δs and q2. Every other
  engine refuses the two new fields when they are set.
- New `mediation_estimator_kwargs(method)` beside `dose_response_estimator_kwargs` (2777). It
  accepts only `TMLEMethod` (1463).
- Accepted settings: `CrossFitting` (607) with enabled, n_folds and learner_folds. `Targeting`
  (692) with fluctuation="logistic", g_bounds, submodel_alpha, max_iter, tol, and
  stopping="relative". For the IPSI loop, a `max_iter` left at the default of 20 resolves to
  2,000 passes; an explicit value is honored (2.3).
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
  fits on T_j with `fit_on_rows` (1538), following the fold rule of 2.3 step 6.
- `_mediation_targeting.py`: the static q → b → v solves, per block, as single-column weighted
  tilts with `_newton_logistic` (`fluctuation/iterative.py:1395`, which takes case weights), each
  block with its own q̃_k, b̃_k and ṽ̃_k (2.3 steps 3, 4 and 7). This replaces the pooled
  multi-column q and b tilts of `target_static`, `_Columns` and `_apply` on the PR 1 branch. The
  IPSI loop uses `solve_mechanism` (`fluctuation/mechanism.py:438`) for the g tilt, with its
  columns passed in the rank-revealed basis of 2.3 (IPSI). `solve_mechanism` copies `detail.failure`
  into its result even when the solve converged (`mechanism.py:471-476`), and `NewtonDetail.observe`
  sets `singular_hessian` at any iteration whose Hessian condition exceeds 1e12. The reduced basis
  removes the rank-deficient case; a converged solve that is full rank but ill-conditioned (the 26
  S0 second-pass g tilts of 2.3) still carries the code. The loop refuses only a non-converged
  solve, a non-finite step or an unconverged loop. Every inner code is recorded, as a count per code
  and per tilt, in the fit's targeting diagnostics (`MediationResult.diagnostics()`), and the design
  test totals them. The fit's `failure` holds only the refusal that ended it, so a converged fit
  reports no failure. That differs on purpose from the shipped IPSI loop, which reports the last
  mechanism solve's code as the fit's failure (`estimators/targeting.py:1141`), so that there a
  converged fit whose last solve was ill-conditioned reports `singular_hessian`. Score checks use
  `score_columns` (`_score.py:123`), `score_scale` (147) and `relative_score` (158). IPSI levels
  come from `IPSISet` (311), `evaluate` (400), `at()` (462) and `binary_derivative` (548).
- `_mediation_summary.py`: estimates via `make_estimate` (`inference/influence.py:2752`), ratios
  via `ratio_estimates` (4568), contrasts via `smooth_contrast` (`inference/results.py:457`).
- `MediationResult`, with `assessment_family="mediation"` and `fitted_method="tmle"`. It
  satisfies the `CausalResult` protocol: estimates, identified_effect, method, parameter_keys,
  provenance, assessment_cache, psi, influence_curves, covariance, contrast, ratio, summary,
  to_frame, save, diagnostics, validate, assess, sensitivity and replayability. `contrast` and
  `ratio` follow `TMLEResult.contrast` (`base.py:961`) and `ratio` (1049).
- `serialize.py`: `_check_result` (53-71) accepts `MediationResult`.
- Support labels follow the dose-response pattern, and none reads a learner: a cross-fitted fit
  reads `supported` whatever learners fill its slots, the default Super Learner included, and the
  label's limit text says the interval is validated with correctly specified nuisances and holds
  under [1] Theorem 3's rate conditions, which the user checks for their own learners (5.3).
  `MEDIATION_MEASURED` and `mediation_support()`
  in `mediation.py`, modelled on `DOSE_RESPONSE_MEASURED` (`dose_response.py:1071`) and
  `dose_response_support` (1089). There is no `SupportKey`. The studies get entries in
  `EXEMPT_STUDIES` (`src/cleverly/_support_rows.py:7201`, with the dose-response entry at 7307).
  There is no `FAMILY_THEORY` entry, as dose response has none:
  `tests/unit/test_sweep_coverage.py:132` adds every FAMILY_THEORY key to the sweep universe,
  `covered()` (162-180) finds a family only through `config.support_key`, which mediation does not
  have, and `tests/unit/test_support_rows.py:703-706` pins the anchors without an evidence row.
  No new `_inference_status` record is needed.

### 3.5 Assessment (`src/cleverly/assessment.py`)

- `_FAMILY_METHODS` (351) gains `"mediation": ("tmle",)`.
- `ASSESSMENT_CAPABILITIES` (542) gains the mediation rows of section 6, beside the dose-response
  rows (about 1031-1110). X130 covers `MediationTMLE` as its own `mediation` result family (X130
  Part D), and X130's contract test requires every family to declare a `learners` row. If X5 merges
  after X130 Part A, the mediation rows include `learners`, refused `IMPLEMENTATION_GAP` with
  roadmap X130 and the text "the learner tools for mediation are Part D of X130"; if X5 merges
  first, X130 Part A adds that row. X132 Part C covers mediation's g and gδ.
- `DiagnosticsFacade` (3599) and `SensitivityFacade` (6315; its rows at 7021-7246) gain a
  mediation branch, modelled on `_dose_response_sensitivity_rows` (6255) and
  `family_simulated_refusal` (6286).
- `VALIDATION_OPERATIONS` = (score_equations, support, nuisance_models) is unchanged; validate
  runs all three.

### 3.6 Plotting

`plot` gains a mediation branch for overlap draws (g, and gδ for IPSI). Section 6 lists every
plot.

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
| IPSI targeting loop unconverged at max_iter | the dose-response unsolved-score refusal | the unsolved columns, the largest relative score, the passes run, and `Targeting(max_iter=...)` as the setting to raise |

## 4 Tests

Every exact-law test uses a finite law whose probabilities are multiples of 1/N, as
`tests/discrete_law_cde.py` does (N = 1024).

### 4.1 New modules

- `tests/discrete_law_mediation.py`: the finite law over (W, A, Z, M, Y), with W at 8 levels and
  M two-dimensional (one binary, one three-level). It also has a no-Z variant, a three-arm
  variant, and an iie-null variant (p(m | a, w) = p(m | w)). It provides θ(a', a*), θ1,δ, θ2,δ
  and θ1,0 by enumeration, the EIFs of 2.2, and Gateaux derivatives.
- `tests/unit/test_mediation_exact.py`: the estimator on the law's exact nuisances returns the
  enumerated truth; the targeted scores are zero to tolerance; ide + iie = ite holds exactly.
- `tests/unit/test_influence_gateaux_mediation.py`: the EIF equals the Gateaux derivative along
  three random paths, for every block. The binary-Z form (12)-(14) equals the general form.
  With no Z, θ1,δ equals `ey_ipsi`, and θ(a, a) equals `ey_a`.
- `tests/unit/test_remainder_mediation.py`:
  - the corrected closed form of 2.4 equals P D(η1) − θ;
  - a pinned mismatch for the typeset Theorem 4;
  - the full static and IPSI robustness tables of 2.4 and 2.5, one-step and TMLE limit, every
    cell's signed per-block value, consistent cells below 1e-12 and failing cells above 1e-4;
  - t² scaling: along η_t = η + t(η1 − η), R(t)/t² converges as t → 0, for both families; for
    IPSI, the g-only TMLE bias / t² converges while the untilted bias / t does;
  - the plan-u against Lemma-1-u contrast for q alone (zero against nonzero).

  These pins are the whole evidence for each pair that theory says fails but that no study cell can
  detect after targeting at n = 2000 (5.3, 5.4): the static g+q and q+p pairs, and the IPSI pairs g,
  g+h, g+r, g+q, g+b and q+p. The static Lemma-1-u contrast for q alone also rests on its pin alone
  (M19): under the weighted submodel no study cell detects it (5.3). Each such pair has a failing
  cell above 1e-4 here, a reading cell in its study, and a contract line "not robust in theory; the
  study cannot see the failure at n = 2000".
- `tests/unit/test_mediation_targeting.py`: one converged solve per block and step in the order q →
  b; each static weighted score equals its clever-covariate score to 1e-12 at the solved
  coefficient, per block, at perturbed q, b and g (a nonzero witness: at the truth both scores
  vanish whatever the submodel); every tilt uses the backtracking step, and a strong q error (logit
  + 2(2A − 1)) is solved to 1e-10 in the static fit and converges in the IPSI loop, where an
  undamped step stalls (a nonzero witness for the damping); the b tilt of the IPSI g1+b1 population
  cell, where a log-likelihood comparison written in η stalls the line search (2.3), is solved below
  1e-10, and so is the q tilt of a fixed q2 draw on which a score-based acceptance diverges; the
  IPSI loop converges under the relative rule; on a fixed draw of the ladder's n = 500 g cell (pilot
  median 22 passes) that needs more than 20 passes (the test asserts the reported pass count),
  `Targeting()` converges, which it cannot do with an unresolved cap of 20, so the draw witnesses
  the resolution to 2,000; on the same draw `max_iter=5` refuses with the 3.8 text, which witnesses
  that an explicit cap is read; scaling a static tilt's weight, or an IPSI tilt's column, by a
  constant leaves the solved score unchanged; no truncation at the truth; on the iie-null law every
  static block solves its own q tilt to 1e-10; for the IPSI loop, on a fixed S p1 draw, whose
  first-pass g tilt has three exactly zero columns, the g tilt converges with no failure code (a
  nonzero witness for a basis that drops zero columns: without the reduction the same solve returns
  `singular_hessian`); and a tolerance witness on a committed fixture,
  `tests/unit/mediation_fixtures/s0_p1_rep37_gtilt.npz` in cleverly-tmle (the offset, the five
  columns, A and the weights of the second-pass g tilt of the plan's S0 p1 replicate 37, 92 kB,
  written by `make_rep37_fixture.py`). The tilt is full rank with a smallest singular value of
  8.5e-7 of the largest. The test runs the IPSI rank-revealed basis (2.3) and the solve on the
  arrays directly: five directions are kept, every score on the original columns is below 1e-10, and
  the inner code recorded is `singular_hessian`. A mutation of the tolerance to a relative 1e-6
  drops one direction and leaves a score of 2.4e-9, above 1e-10, which the test also asserts
  (`make_rep37_fixture.txt`). A cleverly draw would not reproduce that tilt, and only about 1.3% of
  S0 p1 draws carry the code, so the fit-level rule (the code goes to `diagnostics()`, never to the
  fit's `failure`) is asserted on the loop's recording step, fed the fixture's converged solve.
- `tests/unit/test_mediation_crossfit.py`: the fold dependency test that witnesses M10, in the
  form of the conditional argument of 2.3 step 6. Use a deterministic GLM learner set and a fixed
  fold draw, perturb Y and M on V_j, and refit. Every comparison evaluates fold j's fitted
  functions on fixed inputs (the T_j rows, and the V_j rows at their unperturbed values), never at
  the perturbed V_j data: û_j(M, a, W) reads M, so its values at a perturbed M_i change even
  when the function does not. Two assertions:
  - The fitted functions û_j, Δv_j, Δs_j, q2_j and the initial ū_j (fitted on û_j) read only
    fold j's initial models. On the fixed inputs they are bitwise unchanged.
  - ṽ_j reads each block's pooled q and b coefficients, which a correct engine refits on V_j too.
    Through a test-only hook, pin every β_q,k and β_b,k to its value on the unperturbed data. Then
    ṽ_j is bitwise unchanged on the fixed inputs. (The ū tilt is itself pooled and has no fold-j
    fit; the ū half of M10 is witnessed by the first assertion.)

  Under the M10 mutation (pseudo-outcomes on T_j built from each row's own out-of-fold models),
  the second assertion must fail with the coefficients pinned, because ṽ_j then reads V_j's rows
  through b̂_k and q̂_k, k ≠ j. A control without the pin, which must show ṽ_j moving, confirms
  that the perturbation reaches the pooled coefficients, so the pinned check is not vacuous.
- `tests/unit/test_mediation_refusals.py`: every row of 3.8.
- `tests/unit/test_mediation_result.py`: the protocol members, save and load round trip, the
  joint covariance, contrast, and ratio.
- `tests/unit/test_mediation_registry.py`: the bidirectional gate of section 7, between the
  evidence.md section, `MEDIATION_PARAMETERS`, and the law's functional branches.
- `tests/e2e/test_mediation.py`: the public path from CausalStudy to the summary, for each
  family.
- `tests/unit/test_slow_g_coverage.py`: the `slow_g_coverage` family of 5.4 on synthetic
  summaries. A rung passes at `coverage_ci_lower` equal to the floor and fails just below it; the
  family writes no slope row; and the contract's slow-g sentence is generated only when every
  r = 1/3 rung passes, with one red rung as the nonzero witness that the condition is read.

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
| M5 | the b weight H_Y^(k) read at the counterfactual z, not the observed Z | b-score unsolved at perturbed b (the fit's final score check refuses) |
| M6 | the q column without sign(Δû_k) (column 1{A = a'_k}, weight &#124;H_Z^(k)&#124;) | q-score unsolved at a perturbed b under which Δû_k takes both signs (the test asserts both occur) |
| M7 | the u in D differs from the u in H_Z | IC mean nonzero after targeting |
| M8 | tilt order b → q, per block | b-score unsolved after one pass, at perturbed q and b |
| M9 | fluctuation fitted on the training fold | cross-fitted score unsolved on V_j |
| M10 | pseudo-outcomes on T_j from each row's own out-of-fold models | the fold dependency test of 4.1 fails |
| M11 | stabilized IC | SE differs at perturbed g (off the truth) |
| M12 | no g tilt (IPSI) | g-score unsolved; on law S the bias of 5.4's no-g-tilt cell |
| M13 | the S4 typeset M_D | θ1,0 g-score unsolved |
| M14 | ū tilt without an intercept | ū-score of θ1,0 unsolved |
| M15 | IPSI sign of [2] | de_ipsi has the wrong sign on a law where it is positive |
| M16 | θ1,0 taken as E[Y] | wrong with Z; equal without Z (both asserted) |
| M17 | natural taken as interventional with Z | refusal asserted; the two functionals differ on the law with Z |
| M18 | ũ held at its initial value û in the ū tilt | the θ1,δ ū-score P_n J̃(ũ − ū̃) and the substitution identity P_n D(η̃) = 0 both fail at perturbed b |
| M19 | Lemma-1 u in place of the plan's u | the q-only TMLE limit is nonzero on the finite law (4.98e-3; it is zero under the plan's u, `check_weighted_l1u.txt`) |
| M20 | the pooled multi-column q and b tilts, with the clever covariate as the column and no weight | on the finite law the g+b TMLE limit moves off its pinned weighted value 4.73e-3 (to 6.19e-3); on law S, 5.3's `submodel_witness` two-arm verdict: the shipped arm's S iie coverage interval lies inside (0.92, 0.98) (about 0.95) and the mutation arm's does not (about 0.91) |

## 5 Studies

Every robustness and control prediction below is stated in the unit the harness judges: the
cell's own empirical SD. `standardized_bias_verdict` (`tests/studies/evidence/inference.py:168`)
divides the mean error by `np.std(errors, ddof=1)` of the cell's own estimates (188), not by the
efficient SD at the truth. A prediction is built from two computations (appendix A.2, A.4):

- the large-n limit of the estimator (population TMLE on a quadrature grid of the law, with the
  shipped backtracking solver and the truncation bound 5/(√n log n) = 0.0147 at n = 2000), minus
  the truth, in efficient SD at n = 2000. The tables print this as "limit";
- the ratio of the cell's own SD to the efficient SD, from a Monte Carlo pilot of the cell
  (`ownsd.py` at n = 2000, nuisances held at their declared limits, pseudo-regressions fitted in
  sample, no cross-fitting). The tables print it as "own/eff".

The prediction is limit ÷ own/eff, except for the IPSI g cells, whose limit is not a prediction
(2.5, 5.4). The pilot's own finite-n mean error, also in own SD, is printed beside it as "pilot".
IPSI pilots run at R = 1,000 on seed 21 with the engine solver (2.3), with the truth cell on the
same draws, for every IPSI consistent cell and the truth cells; the other IPSI cells were piloted
at R = 300. Every static cell was piloted at R = 400 on seed 1 under the weighted submodel of 2.3
(`own8_*.txt`). The design test recomputes all three with the engine itself,
cross-fitting included, at R_p = 1,000 per cell with a truth cell on the same draws, before the
declaration commit. Its numbers move a cell only in the directions that 5.1 names. Calibration,
rate, efficiency, type-I and power numbers use the efficient SD at the truth, as before.

### 5.1 Sizing

From `guide/studies.md`, the SE-ratio rule passes when the 99% interval of the SE ratio lies
inside (0.93, 1.07). Model the SD of the SE-ratio estimate as √(c / R). The guide's three points
are not reproduced by one c: c = 0.508, 0.527 and 0.572 reproduce R = 800, 1,600 and 2,400. The
plan uses c = 0.572, which reproduces the guide's R = 2,400 point (0.95) and is the most
conservative of the three; each row's c is max(0.572, ĉᵢ), where ĉᵢ is the dispersion of the row's
own pilot SE ratio, which the design test estimates. At c = 0.572:

| R | one row | 12 rows | 22 rows | 27 rows |
| --- | --- | --- | --- | --- |
| 3,600 | 0.9971 | 0.966 | 0.938 | 0.924 |
| 4,000 | 0.9990 | 0.988 | 0.977 | 0.972 |

The guide's rule is the smallest multiple of 400 with a family-wise pass of at least 0.95. At SE
ratio 1 exactly, both calibration families (27 static rows, 22 IPSI rows) need R = 4,000, and at R
= 4,000 the coverage rule (a 99% interval inside (0.92, 0.98)) passes with probability about 1.
Neither family runs at that R. The static family runs at R = max(8,000, the need at the rows' c),
the need being the smallest multiple of 400 at which the 27-row family passes at each row's c;
8,000 covers every row c up to 1.21 (`r8000_c.txt` of review 9). The IPSI family is sized on its
own figures by the same form of rule (5.4).

The static calibration family is screened, row by row, before its declaration, by a rule fixed
before any pilot is read (`tests/studies/mediation_static_sizing.py`, `calibration_decision`, and
design reviews static-1 to static-5):

- R = 8,000, declared now. The family-wise predictive rule cannot size this family at R_p = 1,000,
  because a per-row SD of 0.024 in the SE ratio caps it near 0.91, and with 27 rows and 4,000-draw
  pilots it refuses 0.14 of nominal families (`route_predict.txt`, route P). The guide's fallback,
  each row sized at target at max(0.572, ĉᵢ), gives 4,000, but that is sized at SE ratio 1
  exactly: at a true between-row spread of 0.01 its family pass is 0.72, and a row at 0.965 passes
  with 0.64 (`route.md` section 3). At R = 8,000 the same rows pass with 0.94 to 1.00
  (`screen_vs_gate.txt`). R is set prospectively, before the fresh pilot, and a larger R narrows
  every interval, so the gate is stricter on a row outside the band, not looser (a row at 0.92 is
  caught more often). Rows are never pooled.
- Stage 1. An extended truth-cell pilot of the gated arm, with the correctly specified h and r
  below, always runs, 4,000 draws per law at n = 2000 on its own stream (the static-1 pilot's was
  `x5s-calpilot`), 16,000 fits, about 4.1 CPU-hours at 5.3's rate. (The engine pilot's truth cell,
  the reference of the robustness flags, uses the same correctly specified nuisances, as every cell
  does, 5.3.) A row whose SE ratio lies beyond 3.56 bootstrap SD of 1 (the Bonferroni bound over the
  27 rows), or whose coverage lies beyond 3.56 binomial SD of 0.95 (0.0123 at 4,000), is a confirmed
  departure. A row between 2.576 and 3.56 SD on either leg (0.0089 to 0.0123 for coverage) sends its
  law to stage 2.
- Stage 2. The law's replicates 4,000 to 15,999 run, and all its rows are re-read on the 16,000
  pooled draws. A row beyond 3.56 SD there is confirmed, and every other row is cleared. A stage
  counts only when every row of each of its laws has draws plus refusals equal to 4,000 or 16,000.
  A follow-up costs about 3.1 CPU-hours a law at 5.3's rate.
- Refusal. A confirmed departure refuses the declaration (`ready()`) only when its confirming
  stage places it, with its family-wise interval (the reading ± 3.56 SD), wholly in the region
  where the run more likely than not reads the row a defect suspect. With the row's c and the run's
  R, that region is an SE ratio below 0.93 + 2.576 √(c / R) (0.952 at c = 0.572 and R = 8,000), an
  SE ratio above 1.07 + 2.576 √(c / R) (1.092), or a coverage below the value at which the run's
  exact 99% Clopper-Pearson lower end reaches 0.92 (0.9279 at R = 8,000). Its exits are a code fix,
  with the pilots re-run, or a learner change under a fresh declaration and a fresh pilot. It never
  becomes an owner row. Every other confirmed departure is diagnosed before declaration
  (`guide/studies.md`, "Sizing": diagnose a confirmed departure) and goes to the run, which reads
  it by the rules below. Each diagnosis, of a refusing departure or not, is an entry of `DIAGNOSED`
  keyed by law, calibration cell and row, and `ready()` refuses while a confirmed calibration
  departure has no entry, or an entry is empty or names a row the screen did not confirm, as it
  already does for flagged robustness rows (`mediation_static_pilot.py:693-719` and
  `mediation_static.py:312` at 3dbe7311b, where a calibration key is today always stale). The
  declaration commit message repeats the notes. The screen stops before the run only a row whose
  family-wise interval lies wholly past the run's own boundary, and the run's band and coverage
  rules are unchanged.
- At the run a row reads, in this order: calibrated when it passes the band rules; conservative
  (below); a finite-sample red only when the 99% interval of its SE ratio contains 1, the upper end
  of its coverage interval is at or above 0.95, and the diagnosis finds no defect; and otherwise a
  defect suspect. At every R that the rules of 5.1 and 5.4 pick, for every row c, no
  anti-conservative failure meets that condition: an SE ratio failing below 0.93 has an interval
  that cannot contain 1, because a 22- or 27-row pass of at least 0.95 forces twice the interval's
  half-width to 0.064 or less (0.064, 0.063, 0.064 and 0.064 at c = 1.24, 2, 3 and 5, `check83.txt`
  of review 11), below the band's half-width of 0.07, and the exact coverage interval just below the
  floor is [0.920, 0.941] at R = 4,000 and [0.9200, 0.9350] at 8,000 (15 thousandths wide), so its
  upper end cannot reach 0.95 (`boundaries.txt` of review 10). Every SE-ratio failure below 0.93 and
  every coverage failure below the floor is therefore a defect suspect, and the finite-sample red
  exists only through over-coverage. For `mediation-incremental` one exception was amended after
  the ipsi-1 pilot (5.6, "IPSI calibration route").
- `ready()` also refuses on a flagged consistent robustness row or a confirmed calibration
  departure without a diagnosis, an owed extended or follow-up pilot, any cell (truth cells
  included) refusing above 0.005, a missing calibration R, or an empty or stale diagnosis note.

The screen's operating characteristic, for one row at c = 0.572 with coverage 2Φ(1.96 r) − 1 on
the anti-conservative side and 0.95 on the conservative side (`screen_exact82.py`, review 9's
independent recompute with the boundaries above, `screen_exact82.txt`):

| true SE ratio | refused | confirmed, sent to the run | the run reads it a defect suspect |
| --- | --- | --- | --- |
| 0.90 | 0.79 | 0.21 | 1.00 |
| 0.92 | 0.18 | 0.82 | 1.00 |
| 0.93 | 0.04 | 0.96 | 0.995 |
| 0.94 | 0.005 | 0.99 | 0.92 |
| 0.96 | 0.000 | 0.91 | 0.17 |
| 1.00 | 0.000 | 0.001 | 0.000 |
| 1.09 | 0.000 | 1.00 | 0.41 |
| 1.12 | 0.12 | 0.88 | 1.00 |

A row confirmed at stage 1 never reaches stage 2, and its 4,000-draw family-wise interval (±0.043)
lies wholly below 0.952 only when it reads below about 0.909. So the screen refuses only rows far
outside the band, and a clean family passing `ready()` with 1.000 follows from the rule; it is not
evidence of calibration. The run decides every other row: it reads a row at a true SE ratio of 0.93
or below a defect suspect with at least 0.995. A confirmed departure that does not refuse is
predicted in almost every family (1.000 with the readings taken as the truth, 0.75 to 0.84 halfway
to nominal, gated arm), and each owes the diagnosis that `ready()` reads. The design test recomputes
these rates through the changed `calibration_decision` at R = 8,000 (8 PR 1 step 5).

The calibration cell and its learners, declared here before the fresh pilot (review 8, major 1;
`pilots/static-1/route.md`):

- The 27 rows gate at n = 2000 on S, Sv, S0 and S-cont with correctly specified h and r: a logistic
  regression whose one feature is the true logit, expit(a + b · logit h), and the same for r, with
  the two parameters fitted by maximum likelihood on each fold (`calib_correct_hr.py`, `TrueLogit`).
  It is an oracle-feature parametric h and r: the oracle up to a fitted two-parameter recalibration,
  whose estimation error is O_p(n^-1/2), so the arm is asymptotically equivalent to oracle h and r.
  g, q and b are the correct GLMs on observed covariates that they already are, and u and ṽ are the
  oracle-feature pseudo-regressions of 5.3. The claim it supports is that the Wald interval is
  calibrated when the nuisances are consistent at a parametric rate. That is [1] Theorem 3's
  condition: its interval is calibrated under consistent nuisances, and with h̃ → h_lim ≠ h the
  remainder keeps a term ∫(b̃ − b)(h_lim − h), of order n^-1/2 and linear in b̃ − b, that the
  IC-based SE leaves out, so the theorem does not cover a class that excludes the true h and r. A
  cell that gates such a class measures something the theory does not promise, which "Red cells"
  calls a design bug; the fix goes under a fresh declaration that records why. The precedent is the
  CDE study's calibration cell (`canonical_cde_tmle.py:100, 146-150` at 3dbe7311b: the
  `correctly_specified` row, with exact oracle nuisances and no cross-fitting, a stronger choice);
  the same row name is used in `canonical_cvtmle.py:71`, `canonical_ctmle_oat.py:47` and
  `canonical_categorical_incremental.py:154`. The arm is also what the library's learner policy asks
  of an estimator study (`guide/decisions.md`, 2026-11-30, decided 2026-11-29, X129 Path B with B2):
  a correctly specified arm isolates the estimator, and no X5 cell certifies or reads a nuisance
  learner class. The h and r choice postdates the static-1 pilots and the declaration says so; it
  does not make the gate easier, since on the same readings the spline arm passed more often (no
  defect suspect 0.80 to 0.82 against 0.25 to 0.34 at R = 4,000, and 0.999 against 0.92 at R =
  8,000; `route_predict_review9.txt`, `screen_exact82.txt`). The u and ṽ change is policy-driven,
  with no pilot yet drawn under it. The study has no default-library arm (5.3).
- Readings, with no colour and each with a prediction (5.6): law S at n = 8000 on the 1,000 n =
  8000 draws of `root_n_and_efficiency`, predicted from review 9's paired draws at an SE ratio of
  about 1.00 to 1.02 and coverage about 0.95 on iie, θ(1,0) and iie_rr.
- S under-covers at n = 2000, a documented finite-sample limitation. Under the weighted tilts S iie
  covers 0.936 with correctly specified h and r, 3.4 binomial SD below 0.95, and iie_rr 0.937 (3,500
  disjoint fresh draws, route's 2,000 and review 9's 1,500, `pool_state.txt`; the pooled S iie SE
  ratio is 0.974). The correctly specified arm carries a heavy-tailed IC (`tail_check.txt`): one
  draw at 7.9 SD, its S iie SE ratio reads 0.886 and 0.987 on the two halves of the 1,500 fresh
  draws, and dropping its single largest draw moves that SE ratio from 0.930 to 0.944. It is the
  heavy-tailed IC that `diagnosis.md` found on law S: correctly specified h and r keep the extreme
  density ratios of law S. The pure-IC Wald interval covers (`diagnosis-review.md` section 1), so no
  defect is known behind the shortfall. It lies inside the band, not at nominal: the run's rules
  pass a row at 0.974 and 0.936 at R = 8,000, and S iie is the third likeliest defect suspect below
  (0.005 to 0.007). It is a reading: the run's S iie and iie_rr coverage is read against the
  prediction of 0.936 to 0.937 beside the gate, which is unchanged. S's stage-1 reading of its gated
  rows is volatile: the fresh S iie c is about 0.73, above the floor, and one draw moves its SE
  ratio by about 0.015, so a confirmed departure on S is likely; it is diagnosed, not refused,
  unless its interval lies wholly in the region above. These readings were drawn with per-arm spline
  least squares for u and ṽ; the static-1 diagnosis found flexible u and v change nothing on S iie
  (`diagnosis.md`), and the design test re-reads them with the pseudo-regressions of 5.3.
- The evidence page states the limitation of law S: S iie and iie_rr cover about 0.94 at n =
  2000, inside the band and below nominal, with the heavy-tailed IC as its cause; the calibrated
  claim is published with that coverage, not as nominal.
- Conservative reading, declared under `guide/studies.md` (Red cells, the conservative reading) for
  every gated row alike. The diagnosis places the S0 and Sv departures on the conservative side with
  no defect found (h and r estimation noise entering the IC variance, SE/eff 1.02 to 1.06 on the
  static-1 pilot, `diagnosis-review.md` section 2, `route.md` section 2, an excess of about 0.01 to
  0.03 with correctly specified h and r). A row that
  fails the band rules reads conservative when the 99% interval of its SE ratio lies wholly above 1
  with its lower end at or below 1.07 and the lower end of its exact 99% coverage interval is at or
  above 0.92. It publishes as "conservative, by up to about 10%", never as calibrated (5.6).
  Designed chances at R = 8,000 and c = 0.572 (SE-ratio SD 0.0085; the static-1 extended pilot's c
  is 0.46 to 0.60, the fresh S iie c about 0.73, and each row's c is max(0.572, ĉᵢ)): at a true SE
  ratio of 1.00 a row reads calibrated with 1.000; at 1.03 with 0.984; at 1.05, calibrated 0.42 and
  conservative 0.58; at 1.07, 0.005 and 0.990; and a true ratio of 1.10 reads conservative with 0.17
  and a defect suspect with 0.83 (`ready_predict8.py --run-r 8000`, `ready_predict8_r8000.txt`).

What the evidence predicts, on review 9's pooled state (`review9_state.json`: 2,000 fresh weighted
draws per law, with law S at 3,500): with correct h and r at R = 8,000 and the refusal
above (route B8), `ready()` passes with 1.000 in every state. The run ends with no defect suspect
with 0.91 to 0.92 when the readings are taken as the truth, which counts Monte Carlo noise as
departure (`route_predict.py`, `route_predict_review9.txt`; 0.922 to 0.923 in the independent
recompute, `screen_exact82.txt`), and with 1.000 when they are shrunk toward nominal by empirical
Bayes or halfway to nominal. The likeliest defect suspects are S-cont ide (0.054), S-cont θ(1,1)
(0.016) and S iie (0.005 to 0.007).

The fresh pilot of 8 PR 1 runs on fresh seed roots, recorded in its declaration, and applies these
rules as declared; if `ready()` refuses, the cycle of 8 PR 1 step 7 follows. No threshold, stage,
region, learner, reading or exit changes after the fresh pilot is read.

Robustness cells, the control cells of 5.3 and 5.4, and the g_slow ladder run at R = 2,000, with the
consistent families sized as below. The two bias rules, both in own SD with margin 0.25 and z =
2.5758 (`sizing3.py`):

- equivalent (a consistent cell passes): the 99% bias interval lies inside ±0.25. Pass
  probability Φ(√R(0.25 − b) − z) − Φ(−√R(0.25 + b) + z) at true bias b.
- discriminated (a must-fail cell fails as it should): the 99% interval lies wholly outside
  ±0.25 (`BiasVerdict.discriminated`, `inference.py:159`). Probability
  Φ(√R(|b| − 0.25) − z) (`bias_discriminated_probability`, `repeated_sizing.py:198`).

| R | P(equivalent) at b = 0.05 / 0.10 / 0.15 | largest b with P(equivalent) ≥ 0.999 | smallest &#124;b&#124; with P(discriminated) ≥ 0.90 / ≥ 0.999 |
| --- | --- | --- | --- |
| 1,000 | 0.99991 / 0.985 / 0.72 | 0.071 | 0.372 / 0.429 |
| 2,000 | 1.00000 / 0.99998 / 0.971 | 0.123 | 0.336 / 0.377 |

Every robustness cell runs at R ≥ 2,000. The floor is 2,000 rather than 1,000 because of the
must-fail threshold: the static g2+b1 cell on law S predicts iie −0.40 and its pilot's one-sided 95%
lower bound is 0.39 (drawn with the spline pseudo-regressions), detectable at R = 2,000 and not at R
= 1,000, where the threshold is 0.43. The cell is marginal at the engine pilot: it stays must fail
only if its R_p = 1,000 |mean| reaches 0.377 + 0.052 = 0.429, with chance 0.15 at the prediction
under the class of 5.3 (`retention86.txt`), and 0.89 at the R = 400 pilot (0.468) and 0.75
predictively over that pilot, both drawn with the spline pseudo-regressions (`g2b1_retention.txt` of
review 8). The engine pilot decides either way. The floor does not rest on the cell's outcome: it is
the threshold rule at the declared R, fixed now, and it stays 2,000 if the engine pilot demotes the
cell. The truth cells themselves are near 0: on seed 21 at R = 1,000 they read at most 0.04 own SD
(static S and S0, IPSI S and S0), and pooled over every seed piloted the largest offsets are about
−0.06 (IPSI ie[2], law S, 3,600 draws) and −0.04 (static iie).

The consistent cells of a study form one family, and its R is sized from the pilots with their Monte
Carlo error, the same way the flag reads it. Every effect row of a consistent cell is a declared
row, except a row whose 99% upper bound b_u = |pilot mean| + 2.5758/√R_p reaches 0.25: that row is
handled as a flagged row is (below), whether or not it is flagged, and after its diagnosis becomes a
reading. The family pass at R is the product of two factors. The first is the product over the
declared rows of each row's P(equivalent), with a row whose pilot mean is more than 3 Monte Carlo SE
from zero taken predictively (its true bias integrated over N(mean, 1/R_p)) and every other row at
its mean. Each row's bias is shifted by the harness's failure leg: with k refused fits, every
verdict leg must still pass when the failed values take any split of the surviving range
(`failures.py`), which moves the mean by up to k × 3.5 / R own SD, with k = ⌈s R⌉. The second is the
probability that every cell's refusals stay within the harness allowance floor(0.01 R), with
refusals Binomial(R, s). Both factors use one share, s = max(0.003, the largest per-cell refused
share in the design test's pilots). Each pilot's share is read alone, never pooled: an engine pilot
contributes its refused fits over its 1,000, and an extended pilot (below) its refused fits over its
4,000. The floor 0.003 is three times the largest share in the plan's pilots (one fit of 1,000). The
limit of 2.3 applies to every pilot, the extended ones included: a pilot above 0.005 has its refused
fits replayed at a larger cap, and if that does not bring it to 0.005 or less, the cell is diagnosed
and fixed or redesigned before declaration. So s is at most 0.005. R is the smallest multiple of
400, at least 2,000 and at most R_max, at which the family pass is at least 0.95 (the guide's
family-wise rule for the calibration families).

Each family has a ceiling, declared here, before any engine pilot: R_max = 5,600 for the IPSI family
and 4,000 for the static family. Both follow one rule: R_max is the larger of the R that the family
needs on the plan's pilots at s = 0.005, the most the declaration limit admits, and 4,000, the R_p
of the fixed path's extended pilots. The first part means a family whose rows read as the plan's
pilots do never exceeds its ceiling. The floor of 4,000 is a declared floor, set equal to the
extended pilots' R_p; the fixed path does not depend on it. The IPSI family needs 5,600 at s =
0.005. The static family needs 2,000 at s = 0.003 and 2,400 at 0.005 (`family7.py`), so its ceiling
is 4,000. When no R up to R_max passes, the design test takes one fixed path:

1. Drivers, at s = 0.005, the declaration limit, whatever the engine pilot's s. The declared row
   with the smallest P(equivalent) at R_max is a driver, ties broken by law, cell and effect-row
   order; drivers are added in that order until the family without them passes at R_max.
2. Extended pilot. Each driver's cell is piloted again at R_p = 4,000 with the correctly specified
   learners of 5.3, on its own seed stream (`x5s-extpilot`, `x5i-extpilot`), and the driver rows are
   re-read on it (b_u = |mean| + 2.5758/√4,000, the 3 MC SE test and the predictive integral at R_p
   = 4,000). The cell's other rows keep their engine-pilot values. A driver whose b_u now reaches
   0.25 is diagnosed and read as above.
3. Readings. If the family still fails at R_max at the share s after the extended pilots, the
   re-read drivers still declared are read in the order of step 1, not re-ranked, until it passes.
   Each such row is diagnosed against the remainder (5.6) before it is read, and the contract states
   the reason: its declared reading needs R above R_max. Its cell stays declared on its other rows.

The family pass falls as s rises (the failure-leg shift ⌈s R⌉ · 3.5 / R grows and the allowance
factor shrinks), so a family that passes at s = 0.005 without the drivers passes at every s up to
0.005. Reading every driver therefore always passes at R_max, and the path ends within R_max by
construction, whatever share the extended pilots bring. Review 7's case (the cliff row at 0.150 and
three h-cell ie rows read 0.03 higher, with s moving from 0.003 to 0.005) fails at R_max when step 1
runs at 0.003 (0.929, `r7_share_update.py` of review 7, re-run); with step 1 at 0.005 it takes four
drivers, reads one, and runs at 5,200 (`family7.py`). The family then runs at the smallest R of the
rule. The threshold 0.25, the rule, R_max and this path are fixed now. None of them changes after an
engine pilot or an extended pilot is seen; a change would be the relabelling that `guide/studies.md`
(Red cells, "Never game") forbids, and would need a fresh declaration that states it. The extended
pilot follows the guide's path for calibration arms ("Calibration budgets across arms": extend the
pilot of an arm whose pass probability is low, then decide), applied to a bias row.

On this plan's pilots the static family declares all 111 rows and passes with 0.996 at R = 2,000
under the weighted submodel (`family8_static.py`). The R = 400 static pilots cannot apply the b_u
rule (their half-width is 0.13), so the engine pilot decides it there. The IPSI family has one row
with b_u ≥ 0.25, S h1+r1 ie[2] (−0.185 ± 0.032, b_u 0.266), read after diagnosis; on its other 161
rows it passes with 0.78 at R = 2,000, 0.949 at 4,000 and 0.957 at 4,400 at s = 0.003 (`family6.py`,
`family6_ipsi.txt`), so it runs at R = 4,400; at s = 0.004 it needs 4,800 and at 0.005, 5,600
(`family7.py`). The design test re-sizes both families from its engine pilot by the same rule,
within R_max. Must-fail and reading cells run at 2,000.

The rule without a ceiling has a cliff below b_u = 0.25: a row just under it is declared, read
predictively, and needs a large R. With S h1+r1 ie[2] set to an engine-pilot |mean| b and the other
161 rows as piloted (s = 0.003; `r6_threshold.py` of review 6, re-run, and `family7.py`), the
unbounded R and the fixed path's outcome, with the extended pilot assumed to read the same b, are:

| b (b_u at R_p = 1,000) | R without a ceiling | fixed path |
| --- | --- | --- |
| 0.185 (0.266), 0.170 (0.251) | 4,400 | read by b_u; R = 4,400 |
| 0.168 (0.249) | 22,000 | driver, still forces R > 5,600 at R_p = 4,000, read; R = 4,400 |
| 0.165 (0.246) | 17,200 | the same |
| 0.160 (0.241) | 12,400 | driver, declared after the extended pilot; R = 5,200 |
| 0.150 (0.231) | 8,000 | the same; R = 4,800 |
| 0.140 (0.221) | 6,000 | the same; R = 4,400 |
| 0.130 (0.211) | 5,200 | no driver; R = 5,200 |

At R_p = 4,000 the row stays declared within R_max up to |mean| 0.164 at s = 0.003 and 0.146 at
0.005. The extended pilot cannot be run before the engine exists, so the table only shows where
the path lands. The path ends within R_max by construction, and 5.4 budgets its worst case.

Each robustness cell is declared by these rules, whose thresholds are taken at R = 2,000. The design
test applies them to its engine pilot, R_p = 1,000 per cell, whose Monte Carlo SE is 1/√R_p = 0.032
own SD:

- consistent: theory says the configuration is robust (2.4, 2.5) and the limit is 0 to 0.01. The
  engine pilot flags a declared row when the 99% interval of its pilot mean (mean ± 2.5758/√R_p)
  lies wholly outside ±0.123, the largest |b| with P(equivalent) ≥ 0.999 at R = 2,000, or when the
  same interval of its pilot minus the truth cell's pilot on the same draws does. A row with no bias
  is flagged with probability below 0.005. A flagged row is diagnosed against the remainder before
  declaration, and an engine defect the diagnosis finds is fixed first. Otherwise its bias is a
  finite-n term of a configuration that theory says is robust, and the flag moves the row in one of
  two directions, by the 99% upper bound b_u of its |pilot mean|. If b_u < 0.25, the row stays
  declared and the family's R is re-sized by the rule above. If b_u ≥ 0.25, the bias may exceed the
  margin itself, so no R makes the equivalence rule a test of robustness; the row becomes a reading,
  the cell stays declared on its other rows, and the contract records the row's finite-n bias at n =
  2000. An unflagged row whose b_u reaches 0.25 takes the same path: diagnosis, then a reading. A
  row that the fixed path above reads, because its declared reading needs R above R_max, is the
  only other move. On this plan's R = 1,000 pilots no row is flagged, and one, S h1+r1 ie[2] (b_u
  0.266), reaches 0.25 (5.4);
- must fail: P(discriminated) ≥ 0.999 on some effect at both the prediction and the one-sided 95%
  lower bound of the pilot mean, |mean| − 1.645/√R (both ≥ 0.377). For an IPSI g cell, whose limit
  is not a prediction (5.4), the pilot bound alone decides. A must-fail cell whose engine pilot
  bound falls below 0.377 becomes a reading, and its pair falls back to the exact-law pin below;
  that is the only direction a must-fail cell moves;
- reading, with no gate: every other cell, including every configuration that theory says fails
  but whose prediction or pilot bound lies below 0.377. Its prediction is recorded and its value
  read against it (5.6). Readings have no gate, so they have no lower bound. A reading is not
  promoted to must fail by the engine pilot: its kind was fixed before that pilot, by a
  prediction or pilot bound below the threshold.

Each pair that theory says fails has either a must-fail cell or, when no cell of the pair reaches
0.377 after targeting, an exact-law pin (4.1) plus a reading cell, and the contract states the pair
as "not robust in theory; the study cannot see the failure at n = 2000" (open question 13). No
perturbation is enlarged until a cell fails; a larger perturbation is declared only when it stays
inside the truncation bound (for IPSI, the positivity limit borrowed from it, 2.5) and is checked
once (5.4 records one such check, which did not reach detection).

Type-I and power cells run at R = 1,000. The type-I rule (the 99% upper bound of the rejection
rate below 0.10) passes with probability about 1 at true size 0.05. The power rule (the 99%
lower bound of the rejection rate above 0.80) passes with probability 1.000000 at the smallest
declared power, 0.912 (`sizing3.py`).

### 5.2 Laws

Law S, confounded:

| component | specification |
| --- | --- |
| W | W1, W2 ~ U(−1, 1); W3 ~ Bern(0.5) |
| A | logit = −0.2 + 0.8 W1 − 0.6 W2 + 0.4 W3 |
| Z | logit = −0.4 + 1.0 A + 0.6 W1 + 0.3 W3 |
| M1 | logit = −0.3 + 0.9 A + 0.8 Z − 0.5 W2 |
| M2 | N(0.5 A + 0.6 Z + 0.4 M1 + 0.3 W1, 1) |
| Y | logit = −0.8 + 0.5 A + 0.6 Z + 0.5 M1 + 0.4 M2 + 0.3 A·M2 + 0.4 W1 − 0.3 W2 + 0.2 W3 |

Variants:

- Sv: S with no Z term in M2 (Z acts on M2 only through M1).
- S0: S with every Z term removed (natural effects).
- S-cont: S with Y | · ~ Beta with mean b and precision 4 (variance b(1 − b)/5), a bounded
  continuous outcome.
- null-iie: S with A removed from Z, M1 and M2, so p(m | a, w) = p(m | w), and iie = ie_ipsi = 0.
- null-ide: S with A and A·M2 removed from Y and A removed from Z, so ide = de_ipsi = 0.

Truths come from Gauss–Legendre quadrature (16 × 16 nodes) over W1 and W2, exact sums over the
binary variables, and 20-node Gauss–Hermite quadrature over M2: 81,920 weighted cells. On that
grid:

| law | θ(1,1) | θ(1,0) | θ(0,0) | ide (SD) | iie (SD) | ite (SD) |
| --- | --- | --- | --- | --- | --- | --- |
| S | 0.76679 | 0.65659 | 0.50148 | 0.15511 (0.03030) | 0.11020 (0.01867) | 0.26531 (0.02332) |
| Sv | 0.72369 | 0.62347 | 0.47807 | 0.14540 (0.02602) | 0.10022 (0.01412) | 0.24562 (0.02259) |
| S0 | 0.63577 | 0.52797 | 0.40548 | 0.12248 (0.02449) | 0.10780 (0.01294) | 0.23028 (0.02271) |
| S-cont | as S | | | 0.15511 (0.01383) | 0.11020 (0.01041) | 0.26531 (0.01241) |
| null-iie | 0.62936 | 0.62936 | 0.50148 | 0.12788 (0.02332) | 0 (0.00775) | 0.12788 (0.02456) |
| null-ide | 0.57494 | 0.50148 | 0.50148 | 0 (0.02835) | 0.07346 (0.01480) | 0.07346 (0.02480) |

SDs are efficient SDs at n = 2000. For IPSI, with SD in brackets:

| law | θ1,0 | de[0.5] | ie[0.5] | te[0.5] | de[2] | ie[2] | te[2] |
| --- | --- | --- | --- | --- | --- | --- | --- |
| S | 0.63063 | −0.02944 (0.00639) | −0.01133 (0.00565) | −0.04077 (0.00362) | 0.02100 (0.00734) | 0.02043 (0.00616) | 0.04142 (0.00365) |
| S0 | 0.52062 | −0.02817 (0.00511) | −0.00749 (0.00387) | −0.03566 (0.00353) | 0.01410 (0.00506) | 0.02156 (0.00401) | 0.03566 (0.00354) |
| null-iie | 0.56517 | −0.01980 (0.00367) | 0 (0.00066) | −0.01980 (0.00379) | 0.01984 (0.00365) | 0 (0.00160) | 0.01984 (0.00382) |
| null-ide | 0.53777 | 0 (0.00559) | −0.01135 (0.00442) | −0.01135 (0.00383) | 0 (0.00614) | 0.01143 (0.00479) | 0.01143 (0.00385) |

On the null-iie law the ie influence curve is nearly degenerate (SD 0.00066 at δ = 0.5), so the
type-I cell there is read at pilot size before the declaration (5.6).

### 5.3 Study `mediation-static` (PR 1)

Learners. Every cell's correct nuisances are correctly specified, under the library's learner policy
(`guide/decisions.md`, 2026-11-30, decided 2026-11-29, X129 Path B with B2: an estimator study fits
a correctly specified arm, and no cell certifies or reads a nuisance learner class). g, q and b are
the correct GLMs, fitted by exact IRLS. h and r are the oracle-feature logistic regressions of 5.1.
u and ṽ are nuisance learners under the policy, since they are fitted through the `pseudo_learner`
slot that a user fills, so they are correctly specified too: per-arm least squares on the vector of
the law's true pseudo-regressions, computed by the law's mediator and Z quadrature as functions of
(A, W): (1, u_1, v_1, u_0, v_0) on a law with Z and (1, v_1, v_0) on S0, the subscript the arm a' of
the block. On null-ide the columns duplicate, and minimum-norm least squares solves them.  The class
has fixed dimension and contains every true pseudo-regression, so with b and q consistent at a
parametric rate the fit is consistent at that rate, and its error enters the remainder only in
products of order 1/n. The q3 Lemma-1 arm (M19, `lemma1_blocks`) regresses b(a', z, M, W) c(z)
within the rows with A = a' and Z = z, where c is built from the fit's own g, q, h and r, so in the
q3 cell it carries q3(z | a', W) / q(z | a', W). That target is outside the span above, so the arm
has its own class: per block (a', a*) and z, since c(z) depends on a* through h(a*)/g(a*), least
squares on 1 and E[b(a', z, M, W) c(z) | A = a', Z = z, W]
taken at the cell's nuisance limits (the true g, h, r and b, and the cell's declared q version, q3,
a fixed perturbed oracle), computed by the law's mediator quadrature. The static class is fixed at
the truth because its cells' pseudo-outcomes converge to the true pseudo-regressions; this arm's
target does not, and the arm contrasts two u constructions, so each must be a consistent regression
of its own target, and a class fixed at the truth would add a class error to the contrast. Its limit
is then the exact (−0.02, +0.03, −0.00) (`lemma1_class.txt` of review 13), against (+0.43, +0.03,
+0.57) with the feature at the true nuisances and (+0.24, +0.00, +0.32) with the pseudo-learner's
class. The truth cell, the calibration, rate, efficiency, type-I and power families and the correct
versions of the robustness cells all use this set; a robustness cell replaces only its declared
wrong versions. Theory conditions stay: every study fit is cross-fitted, the design [1] Theorem 3
analyses, and the in-sample and three-arm fits stay experimental (open question 5).

The label does not depend on the learners. A cross-fitted fit reads `supported` whatever learners
fill its slots, the default Super Learner included (3.4), because the library tracks only the
fundamental parts of an estimator and not its nuisance estimators (`guide/decisions.md`, 2026-11-30,
decided 2026-11-29). The claim is conditional on the nuisances: the interval is validated with
correctly specified nuisances and holds under [1] Theorem 3's rate conditions, which a user checks
for their own learners. It is not a claim about adaptive learners, so the decision row's clause for
a claim that covers adaptive fits does not apply, and the study has no default-library arm. For the
record, the shipped default (a Super Learner of histogram gradient boosting, a random forest and the
lasso with five inner folds for every empty slot; `resolve_learner`, `default_library`) costs about
395 CPU-s an n = 2000 fit on law S (`default_lib_time.py`, `default_lib_time.txt`). The library
checks a mediation fit's learners only through `nuisance_models`, the out-of-fold fits of g, h, q, r
and b (section 6). Nothing in the library checks the pseudo-regressions or the rate condition; the
user picks and validates the learners, the pseudo-regressions included, with X130's validation
tools, which are planned, not built.

Families, following `tests/studies/canonical_cde_tmle.py`:

- `interval_calibration`, R = 8,000, n = 2000, correctly specified h and r (5.1): S, Sv, S0 and
  S-cont each give 6 rows (3 blocks, 3 effects), and S gives 3 ratio rows (ide_rr, iie_rr, ite_rr):
  27 gated rows, family pass above 0.999 at SE ratio 1, each read calibrated, conservative,
  finite-sample red or defect suspect (5.1, 5.6). The limitation of law S (5.1) is published with
  it. A ratio row is read on the log scale, where its SE lives: estimate log ψ, truth log ratio, and
  the efficiency bound of the log ratio; the design test asserts that a ratio row's estimate and SE
  share a scale. Plus a `shrunken_se_control` and a `noise_control`, which must fail. The
  calibration screen of 5.1 runs before declaration.
- `submodel_witness`, R = 4,000, n = 2000, law S, oracle h and r, the other learners as calibration:
  the nonzero witness for the weighted submodel (M20). Two arms on the same draws, from the
  `x5s-witness` stream: the shipped submodel and the pooled multi-column submodel. Its verdict is a
  two-arm verdict, new code in the study harness with its own unit tests: it passes when the shipped
  arm's 99% S iie coverage interval lies inside (0.92, 0.98) and the mutation arm's does not, with
  the mutation arm's coverage below the shipped arm's. On 2,000 fresh draws the arms read 0.948 and
  0.910 (`remedy.md`); predictively over those readings the shipped arm passes with 0.998 and the
  mutation arm leaves the band with 0.998 at R = 4,000, against 0.976 and 0.999 at 2,000
  (`witness8.py`), so the verdict passes with at least 0.996. It is not a `COVERAGE_CONTROLS` entry:
  the harness's controls are directional and pass only when the whole interval clears the band floor
  (`property_verdicts.py:1195-1225`), which at a true 0.910 happens with 0.42 at R = 4,000, 0.62 at
  8,000 and 0.70 at 12,000 (`witness_directional.txt` of review 8), and the SE-ratio form (0.945)
  never clears 0.93. Leaving the band without clearing it is evidence here only because the shipped
  arm passes on the same draws, which shows the study resolves the band; that is what the two-arm
  verdict reads. Its unit tests: the same arm given twice fails, a mutation arm above the shipped
  arm fails, and a shipped arm outside the band fails. Oracle h and r are what the witness needs:
  with a ridge spline h and r the two submodels differ by only 0.003 to 0.005 in coverage, because
  the penalty shrinks the extreme weights, and the exact oracle keeps them all.
- `mediation_robustness`, R = 2,000, n = 2000. Each wrong version of a nuisance is either the
  large-n limit of a declared wrong learner or an oracle with a fixed logit perturbation (a
  perturbed oracle, open question 12). The perturbed oracles exist because, with the
  dropped-covariate learners alone, the targeting step removes most of the product terms, and most
  failing pairs predict below detection. Every perturbed g stays inside the truncation bound at
  n = 2000: on the continuous W support g1 ∈ [0.083, 0.973] against the bound 0.0147, with E_W[g/g1
  + (1 − g)/(1 − g1)] = 2.25 against 2 at the truth, so g1 alone keeps the own SD within a factor
  of 1.4 of the efficient SD (S and S0 g1 cells: 1.14 to 1.36 in the weighted pilots below). With a
  second wrong nuisance a g1 cell reaches more: S0 g1+b4 1.54, g1+q3 1.59 and g1+r1 1.86, where the
  r error carries most of it (r1 alone 1.39 to 1.54). A perturbed
  oracle enters through the learner interface: a declared learner that returns the perturbed truth
  at the rows it predicts, on every fold, so the fold path and the cross-fitted targeting run as for
  any learner. The versions:

  | version | definition |
  | --- | --- |
  | g1 | logit g − 2 W1 W2 |
  | g2 | logistic GLM without W1 |
  | q1 | logit q(1 &#124; a, W) − 1.5 (2a − 1) |
  | q2 | logit q(1 &#124; a, W) + 2 (2a − 1) |
  | q3 | logit q(1 &#124; a, W) − 3 (2a − 1) W1 |
  | h1 | logistic GLM of A on W only |
  | h2 | logistic GLM without M1 |
  | r1 | logit r(1 &#124; a, M, W) + 1.5 (2 M1 − 1) |
  | b1 | logit b + 2 (Z − 0.5) W1 |
  | b2 | logistic GLM on (A, Z, W) only |
  | b3 | logistic GLM without M2 and A·M2 |
  | b4 (S0) | logit b + (M2 − 0.7) W1 |
  | p1 | intercept-only pseudo-regressions |
  | p2 | main-effects pseudo-regressions (linear u and ṽ on A, W1, W2, W3; one pseudo-learner slot fits both) |

  Law S cells, for (ide, iie, ite): the limit in efficient SD, the prediction and the pilot mean
  in own SD (5 intro), and the kind under the rules of 5.1. Every number is under the weighted
  submodel of 2.3 (`final3.py` with `POP_STATIC_TILT=weighted`, `f8_*_static_w*.txt`; the R = 400
  seed-1 own-SD pilots `own8_*.txt`; `classify8.py`). P is P(discriminated) at R = 2,000 on the
  effect named, at the prediction and at the pilot's one-sided 95% lower bound, mean − 0.082
  (5.1).

  | cell | limit | prediction | pilot | kind |
  | --- | --- | --- | --- | --- |
  | g2+b1 | (+0.33, −0.44, +0.08) | (+0.31, −0.40, +0.08) | (+0.32, −0.47, +0.03) | must fail (iie; P 1.000, 0.9998) |
  | g2+p1 | (+0.01, +1.82, +1.48) | (+0.01, +1.61, +1.51) | (+0.04, +1.56, +1.49) | must fail (iie; 1.000, 1.000) |
  | q1+b1 | (−2.17, +0.18, −2.68) | (−2.13, +0.20, −2.19) | (−2.23, +0.19, −2.31) | must fail (ide; 1.000, 1.000) |
  | h1+b2 | (+3.64, −5.90, −0.00) | (+4.50, n/a, −0.00) | (+4.48, n/a, −0.03) | must fail (ide; 1.000, 1.000) |
  | r1+b2 | (−0.55, +1.59, +0.56) | (−0.29, +0.83, +0.37) | (−0.22, +0.70, +0.34) | must fail (iie; 1.000, 1.000) |
  | g1+q3 | (+0.20, −0.09, +0.18) | (+0.13, −0.06, +0.13) | (+0.14, −0.01, +0.17) | reading (g+q) |
  | h2+b3 | (−0.21, +0.35, −0.00) | (−0.20, +0.38, −0.00) | (−0.15, +0.25, −0.03) | reading (iie; pilot bound 0.16) |
  | q3 with the Lemma-1 u (M19 arm) | (−0.02, +0.03, −0.00) | (−0.02, +0.03, −0.00) | (−0.03, +0.01, −0.03) | reading |
  | g1+b1 | (−0.13, +0.14, −0.06) | (−0.11, +0.11, −0.05) | (−0.06, −0.03, −0.11) | reading |
  | q3+p1 | (+0.12, +0.09, +0.22) | (+0.09, +0.07, +0.19) | (+0.14, +0.00, +0.19) | reading (q+p) |
  | g1, g2, q1, q2, q3, h1, h2, r1, b1, b2, b3, p1, p2, g1+h1, g1+r1, q1+h1, q1+r1, q3+h1, q3+r1, h1+r1, h1+p1, r1+p1, b1+p1, b2+p2 | 0.00 | 0.00 | within 0.12 (largest: b3, iie −0.115) | consistent |

  What carries each failing pair of 2.4: g+b, g+p, q+b, h+b and r+b each have a must-fail cell
  (g2+b1, g2+p1, q1+b1, h1+b2, r1+b2). g2+b1 is marginal: it stays must fail at the engine pilot
  with chance 0.15 at its prediction under the class of 5.3, and 0.75 predictively over its R =
  400 pilot (drawn with the spline pseudo-regressions; 5.1). If the
  engine pilot demotes it, by the one direction 5.1 allows, it becomes a reading, g+b is carried on
  S by the exact-law pin of 4.1 and that reading, and in the study by S0 g2+b4 (prediction 1.00); no
  other S g+b candidate comes close (largest other limit 0.14, g1+b1 iie, `limits86_S.txt`). g+q and
  q+p have none, and are carried by the exact-law pins of 4.1 and the reading cells g1+q3 and q3+p1;
  the contract states each as "not robust in theory; the study cannot see the failure at n = 2000".
  The weighted q column 1{A = a'} sign(Δû) spans a constant logit shift in arm a' wherever Δû keeps
  one sign, so the q versions q1 and q2, which are constant shifts ± (2a − 1), are removed by the q
  tilt itself: g1+q1 has limit 0.00 (every effect), and so does g1+q2. The removal is exact on every
  draw, not only in the limit: the MLE of the tilt coefficient does not depend on a constant
  starting shift, so q̃ from q1 or q2 is the q̃ from the true q. The consistent cells q1 and q2
  therefore read the same row (+0.023, −0.079, −0.032), q1+h1 equals h1 and q1+r1 equals r1 to three
  decimals (`own8_S_static_c1.txt`, `c2.txt`, `c3.txt`). They stay declared, and the contract and
  evidence page name them as duplicates of the truth, h1 and r1 cells, not as evidence of robustness
  to q error. The q error that survives the tilt is q3, so q+h and q+r each get a cell in which q
  stays wrong: q3+h1 and q3+r1, limit 0.00 by 2.4 (`f8_S_static_w_q3hr.txt`), declared before any
  engine pilot (R = 400 pilot: ide, iie, ite +0.003, −0.028, −0.005 and +0.051, −0.055, +0.025,
  `own8_S_static_c4.txt`). Only q3, whose error varies with W1, survives the tilt, and g1+q3's limit
  reaches 0.20 on ide. With every pseudo-regression wrong, the u and v tilts absorb the q error:
  q2+p2 and q1+p1 read 0.00, and q3+p1 predicts 0.19.

  The limits are those of the correctly specified pseudo-regression class of the Learners paragraph
  above, fitted on the grid (`limits86.py`, `limits86_S.txt`, `limits86_S0.txt`; A.2); the
  population mode of cleverly-tmle 4f325646d gives the same values to three decimals. Against the
  exact conditional mean they move only where b or q is wrong: S g2+b1 iie −0.456 → −0.437, g1+b1
  (−0.12, +0.02, −0.14) → (−0.13, +0.14, −0.06), g1+q3 (+0.16, −0.00, +0.20) → (+0.20, −0.09,
  +0.18), and g2+q3, g1+b2, g1+b3, q1+b1 and q3+b1 by at most 0.02; S0 g2+b4 nie +1.48 → +1.22,
  g1+b4 (+0.04, −0.57, −0.28) → (−0.01, +0.28, +0.15), and g2+b3, g1+b2, g1+b3 and g2+b2 stay at or
  below 0.08. Every consistent cell stays 0.00, and no cell changes kind. The predictions are the
  new limit over the cell's own/eff from its own-SD pilot, and the pilot column is unchanged (drawn
  with the spline pseudo-regressions; the engine pilot re-reads every cell).

  The cells were chosen on these limits, before any engine pilot of the weighted submodel, from the
  declared versions: g2+b1, g2+p1 and r1+b2 carry g+b, g+p and r+b, where g2+b3, g1+p1 and r1+b1
  predict at most 0.10, 0.37 and 0.27, and g1+q1 predicts 0.00 for g+q.
  No perturbation was enlarged. Under the weighted submodel a wrong g or r costs efficiency in the
  pilots: own/eff is 0.96 to 1.36 in the consistent g cells without a wrong r (the h-cell iie rows
  aside) and 1.39 to 1.90 in the consistent r cells (largest q3+r1 iie 1.90, g1+r1 iie 1.86),
  against 0.85 to 1.01 and 0.88 to 0.99 in the same cells under the pooled submodel (`own_*.txt`,
  `own8_*.txt`). The consistency verdicts do not depend on it (2.3), and at correct g and r the
  submodel changes no efficient SD. The contract states the cost in one sentence, generated by the
  study module from the consistent g and r cells' own SD / efficient SD readings at the run (their
  largest value, rounded down to 0.1): "With a wrong treatment or mediator-density model the
  targeted estimate stays consistent, but its SD at n = 2000 reached <x> times the efficient SD in
  the study's cells." The generator has a unit test on synthetic readings, like the slow-g
  sentence (4.1).

  In h1+b2, h and b both ignore M, and at fixed nuisance limits the iie estimate barely varies
  across draws (pilot own/eff 0.001 on S and below 0.001 on S0), so its own-SD value says nothing.
  The cell is declared on ide (nde on S0), whose own SD is near the efficient SD (own/eff 0.81 and
  0.92).

  The q3 cell runs twice on the same draws: with the plan's u it is consistent, and with the
  Lemma-1 u it is a reading. Under the weighted submodel the q tilt absorbs the Lemma-1 u's bias on
  law S (limit −0.02, +0.03, −0.00), so the documented difference from medoutcon has no study cell
  that detects it. It is carried by the exact-law pin of M19 (4.98e-3 on the finite law) and by the
  reading.

  Law S0 cells (no q, r), for (nde, nie, nte):

  | cell | limit | prediction | pilot | kind |
  | --- | --- | --- | --- | --- |
  | g2+b4 | (−0.05, +1.22, +0.64) | (−0.05, +1.00, +0.67) | (−0.01, +1.09, +0.79) | must fail (nie; 1.000, 1.000) |
  | g2+p1 | (−0.07, +2.52, +1.36) | (−0.07, +2.12, +1.44) | (−0.00, +2.01, +1.43) | must fail (nie; 1.000, 1.000) |
  | h1+b2 | (+4.40, −8.33, −0.00) | (+4.78, n/a, −0.00) | (+4.80, n/a, +0.02) | must fail (nde; 1.000, 1.000) |
  | h2+b3 | (−0.34, +0.65, +0.00) | (−0.33, +0.79, +0.00) | (−0.30, +0.77, +0.02) | must fail (nie; 1.000, 1.000) |
  | g1+b4 | (−0.01, +0.28, +0.15) | (−0.01, +0.18, +0.13) | (+0.12, −0.45, −0.20) | reading (nie; prediction 0.18; pilot drawn with the spline pseudo-regressions) |
  | g1, g2, h1, h2, b2, b3, b4, p1, p2, g1+h1, h1+p1, b2+p2, b4+p1 | 0.00 | 0.00 | within 0.11 (largest: g1+h1, nie −0.109) | consistent |

  On S0, g+b, g+p and h+b each have a must-fail cell.

  The consistent cells form one family: 24 S cells and 13 S0 cells, 111 effect rows, all declared.
  No pilot flags a row (at R = 400 the 99% interval half-width is 0.13, and the largest |mean| is
  0.115), and no row is more than 3 MC SE from zero. With the failure leg and the allowance factor
  at s = 0.003 (5.1), the family passes with 0.996 at R = 2,000 (`family8_static.py`, on the
  weighted own-SD pilots; 0.999 without refusals). The iie rows of the h cells (h1, g1+h1, q1+h1,
  h1+r1, h1+p1; own/eff 0.42 to 0.74) stay declared: they are the study's gated finite-sample
  evidence that iie is robust to h error. The static pilots used the script's own solver (appendix
  A). The design test's engine pilot, at R_p = 1,000, includes the learner estimation error that
  these pilots leave out, and its flags, b_u values and sizing decide, within the family's R_max of
  4,000 and by the fixed path of 5.1. The static-1 engine pilot, under the pooled submodel with the
  static-1 pilot's spline learners, flagged 21 consistent rows and read 17 of them by b_u, most in
  the b cells: S b2 and b3 iie −0.50 to −0.56 own SD, S0 b2 and b3 nie −0.74 to −0.91
  (`pilots/static-1/classify.txt`). With b wrong, consistency rests on κ̂ = q̂ ĥ* / (r̂ ĥ') through
  the second term of 2.4's remainder. With correctly specified h and r that term's limit is 0, and
  the static-1 pilot's spline h and r moved the b-wrong limits by at most 0.025 efficient SD (design
  review static-2, `hrlimit.py`), twenty times less than these readings, so the readings are
  finite-n bias at n = 2000, not a term in the limit; the second term of the remainder at the
  estimated h and r, rather than at their limit, is the candidate. A paired check on the static-1
  pilot's own first 400 draws of each cell (`bcell8.py`, `bcell8.txt`; the engine at 875a173 against
  the weighted tilts of `remedy.py` on the same fits, the static-1 pilot's spline learners) gives,
  in own SD, pooled → weighted:

  | cell | S: ide, iie | S0: nde, nie |
  | --- | --- | --- |
  | b2 | +0.34 → +0.31, −0.62 → −0.55 | +0.48 → +0.15, −0.98 → −0.37 |
  | b3 | +0.32 → +0.30, −0.57 → −0.53 | +0.37 → +0.14, −0.80 → −0.36 |

  (MC SE 0.05; ite and nte stay within 0.06.) The weighted submodel removes most of the S0 bias,
  consistent with the b-tilt leverage it removes, and little of S's. These readings used the spline
  h and r of the static-1 pilot, and the fresh pilot fits the correctly specified h and r of 5.3,
  whose estimation error is O_p(n^-1/2), so its b-cell bias may read lower. The expected reading of
  the fresh pilot (a prediction only; the rules of 5.1 stay as declared): S b2 and b3 ide and iie,
  and S0 b2 and b3 nie, are flagged and read by b_u (six rows); S0 b2 and b3 nde stay declared with
  b_u near 0.23 and are likely drivers of the fixed path; the other b-cell rows that static-1 read
  (S b2+p2, S0 b4, b2+p2 and b4+p1) and the q and h rows were not re-checked. The fresh pilot
  re-reads every row under the rules of 5.1 as they stand: flag, diagnosis against the remainder,
  then a reading by b_u or the fixed path. No rule changes after it.
- `root_n_rate`: n ∈ {500, 2000, 8000}, R = 1,000, law S, gated on the correctly specified h and r
  of 5.1: the code derives the rate rows from the `root_n_and_efficiency` ladder
  (`property_verdicts.py:453`), whose nuisances are those of 5.3. Paired draws of the gated arm
  exist only at n = 2000 and 8000, and its heavy tail may be worse at n = 500, so the engine pilot's
  reading of the n = 500 rung gives that rung's prediction; a lone red n = 500 rung reads as a
  finite-sample limit (`mediation_static.py:155`).
- `root_n_and_efficiency`: the SE against the efficient SD of 5.2 at the truth. It claims root-n
  behaviour and SE calibration, not the bound, and its law S fits use the correctly specified
  nuisances (SE/eff about 0.97 to 0.99, `route.md`, review 9's `paired_read.txt`). Its gate is the
  coverage lower end at or above 0.90, the SE ratio in (0.8, 1.2), and bias equivalence
  (`property_verdicts.py:378-382`). Its 1,000 n = 8000 draws are also the
  S-at-n = 8000 readings of the calibration cell (5.1).
- `type_i_error`, R = 1,000: iie on null-iie and ide on null-ide.
- `power`, R = 1,000, n = 2000: ide and iie on law S, exact-law power 0.999 and 1.000 against a
  floor of 0.80; nde and nie on S0, 0.999 and 1.000.
- `targeting_necessity`: b3 wrong, untargeted plug-in against TMLE. Predicted plug-in bias (+2.61,
  −4.38, −0.11) SD on S and (+3.07, −5.79, +0.01) on S0 (under the pseudo-regression class of 5.3;
  `plugin86.py`, `plugin86.txt`, matching cleverly-tmle 4f325646d); the TMLE's is 0.00.

Seed streams (`guide/studies.md`, "Design rules"), each drawing its own samples: `x5s-calibration`,
`x5s-robustness`, `x5s-witness`, `x5s-rate`, `x5s-typei`, `x5s-power`. The shrunken-SE and noise
controls are derived from the calibration rows and use the harness's noise stream, so they have no
stream of their own. The pilots have their own streams: the engine pilot (`x5s-pilot`), the extended
pilots of 5.1's fixed path (`x5s-extpilot`) and the calibration screen (`x5s-calpilot`), each with
its `-fit` stream; static-1 used these names, so the fresh pilot runs them under the fresh seed
roots its declaration records. A control arm that shares its parent cell's draws (q3 with the
Lemma-1 u, the untargeted plug-in, the mutation arm of `submodel_witness`) reads a second estimator
on the same data, which the comparison needs; every other check or control cell has its own stream.

Comparator: medoutcon at the pinned commit, on S and S0, in a later local phase (5.5).

Cost, at one measured rate for the central case, the worst case and the budget: 0.92 CPU-s an n =
2000 fit with targeting, the largest per-fit rate the static-1 pilot measured for any law or cell
(Sv's truth cell; S 0.6, S0 0.29, S-cont 0.85, and S's engine-pilot cells at most 0.92, on a 4-core
runner, `mediation_static_pilot.py`; the correctly specified set of 5.3 is cheaper, about 0.2 to
0.27 CPU-s on S and 0.1 on S0 at cleverly-tmle 4f325646d, and 0.19 to 0.22 and 0.09 in
`fit_time.txt` of review 12), with an n = 8000 fit counted as four n = 2000 fits, the cost linear in
n that the rate cells also assume (measured 1.64 against 0.57 CPU-s for S's truth cell,
`fittime8.txt`, so the count is conservative). The study runs 104,000 robustness fits (52 cells ×
2,000, the q3 Lemma-1 arm included), 32,000 gated calibration fits (4 laws × 8,000), 3,000 rate fits
on law S (about 5,250 equivalents), 2,000 type-I and 2,000 power fits, 4,000 plug-in arms, 8,000
`submodel_witness` fits, and the calibration screen's first stage, which always runs (4,000 draws
for each of the four laws: 16,000): about 173,250 n = 2000 equivalents, or 44 CPU-hours. Oracle
cells cost less, which this count ignores. The worst case adds the fixed path of 5.1, the 37
consistent cells at R_max = 4,000 (74,000 more fits) after an extended pilot of every one of them
(148,000 fits at R_p = 4,000), and every follow-up of the screen (12,000 draws for each law:
48,000): 443,250 equivalents, or 113 CPU-hours. Budget: 150 CPU-hours, which covers that worst case.
The engine pilot (R_p = 1,000 per cell, about 58,000 fits, 15 CPU-hours) and the cycle after a
refused declaration are budgeted in 8. The declaration replaces the rate with a cloud smoke rate, as
`guide/studies.md` ("Measure throughput") requires. Runs on cloud.

### 5.4 Study `mediation-incremental` (PR 2)

Laws S and S0, δ ∈ {0.5, 2} in one fit, the correctly specified learners of 5.3, with ū and Δv
fitted through the pseudo-learner by the per-arm construction of 5.3 on the static features. Δs
and q2 condition on W only, so they have no arm: each is pooled least squares on a W-only design
whose features are 1, the true Δs(0, W), Δs(1, W) and q2(W), computed by the law's quadrature with
the true g. A per-arm fit would target E[· | A, W], a different function wherever M depends on A,
and the static features do not span these g-weighted mixtures (with them, S g1+q1 te[2] reads
+0.104 against +0.018, `ipsi_limits_S_wstatic.txt` of review 12). Under this class every
consistent IPSI cell's limit is 0.000 (`limits86_ipsi_S.txt`, `limits86_ipsi_S0.txt`). The design
test asserts that each fitted class reproduces its own truth on the grid (PR 2).

- `interval_calibration`, n = 2000: per law, 5 blocks (θ1,0 and θ1,δ, θ2,δ at each δ) and 6 effects:
  22 rows. Plus the shrunken-SE and noise controls. The rows gate with the correctly specified h and
  r of 5.1. The screen of 5.1 runs with the same stages and counts, the Bonferroni bound over its 22
  rows (z = 3.506, `r8000_c.txt` of review 9), and each row's own c, max(0.572, ĉᵢ), in its region
  at IPSI's R. It refuses only a row confirmed in the run's defect-suspect region, and the
  conservative reading applies to every gated row. R is sized on IPSI's own figures, never copied
  from the static study (`guide/studies.md`, "Sizing"): R is the need over both legs, the smallest
  multiple of 400, at least 8,000, at which the 22 rows' SE and coverage legs together pass with at
  least 0.95, evaluated at each row's max(0.572, ĉᵢ) and at each row's screened coverage, both from
  the screen's last stage on the row's law. The coverage part is capped at 15,600, inside what the
  budget covers, so a noisy screened coverage near 0.928 cannot drive R past the budget; the SE part
  has no cap. The R rule never refuses: for every true coverage above 0.92 the coverage leg only
  rises with R. Its basis in IPSI's own terms (`ipsi_r_size.py`, `ipsi_r_size.txt`, `ipsi_r83.py`,
  `ipsi_r83.txt`): at c = 0.572 the 22-row SE leg passes with 1.000, 0.995 and 0.894 at R = 8,000
  for a between-row spread of the true SE ratios of τ = 0.005, 0.01 and 0.015, against 0.947, 0.768
  and 0.398 at 4,000, and 8,000 covers every row c up to 1.24. The coverage leg is steep just below
  the 0.936 that S iie covers at n = 2000 (standard error about 0.004): at R = 8,000 six rows at
  0.936, 0.934, 0.932 and 0.930 pass it with 0.990, 0.920, 0.650 and 0.224 (`check83.txt` of review
  11). With 22 rows at c = 0.572 the joint need is 8,000 for six rows screened at 0.936, 8,800 at
  0.934, 12,000 at 0.932 and the cap of 15,600 at 0.930; for two such rows it is 8,000, 8,000,
  10,000 and 14,400 (`ipsi_r83.txt`). At the cap, the leg's family pass at the rows' screened
  coverage is the designed chance of a coverage defect suspect, and the design test records it. The
  reading rules of 5.1 apply at IPSI's R. At 8,000 their regions and the conservative reading's
  designed chances are those of 5.1. At a larger R the design test computes and records them at the
  R used; at 12,000, for example, the regions are an SE ratio below 0.948 or above 1.088 and a
  coverage below 0.9264, and a row reads calibrated with 0.999 at a true SE ratio of 1.03,
  conservative with 0.37 at 1.05, and conservative with 0.04 and a defect suspect with 0.96 at 1.10
  (`boundaries.txt` of review 10). All of it is fixed now, before any IPSI pilot, except the
  calibration route of 5.6, amended after the ipsi-1 pilot by Eric's decision (2026-12-02).
- `mediation_robustness`, the versions of 5.3, under the rules of 5.1: R = 4,400 for the consistent
  family on the plan's pilots (at most R_max = 5,600, by the fixed path of 5.1) and 2,000 for every
  other cell. For each cell the table gives the effect with the
  largest prediction: its limit in efficient SD, its prediction and pilot mean in own SD, and
  P(discriminated) at R = 2,000 at the prediction and at the pilot's one-sided 95% lower bound
  (5.1). Pilots marked * ran at R = 1,000 on seed 21 (bound: mean − 0.052); the others at R = 300
  (bound: mean − 0.095). For a cell with a wrong g the limit is for reference, the prediction is the
  pilot, and P is given at the pilot bound only (see below).

  Law S:

  | cell | effect | limit | prediction | pilot | P | kind |
  | --- | --- | --- | --- | --- | --- | --- |
  | q1+b1 | te[2] | −2.17 | −1.93 | −1.89 | 1.000, 1.000 | must fail |
  | r1+b1 | te[2] | −0.56 (weighted −0.43) | −0.66 (weighted −0.32) | −0.67 | 1.000, 1.000 | must fail; **weighted tilt (2.3): reading (r+b)** |
  | g1+p1 | te[2] | +1.64 | pilot | +1.65 | 1.000 | must fail |
  | h1+b2 | de[2] | +2.78 | +5.76 | +5.67 | 1.000, 1.000 | must fail |
  | g2+b3 | te[2] | +0.28 | pilot | +0.33 | 0.000 | reading (g+b) |
  | g1+b1 | te[2] | +0.26 | pilot | +0.21 | 0.000 | reading (g+b) |
  | g1+q1 | te[2] | +0.02 | pilot | +0.18 | 0.000 | reading (g+q) |
  | g1 | te[0.5] | −0.08 | pilot | −0.21 | 0.000 | reading (g) |
  | g1+h1, g1+r1 | te[0.5] | −0.08 | pilot | not piloted | | reading (g+h, g+r); limits equal g1's |
  | g2 | te[0.5] | −0.04 | pilot | not piloted | | reading (g) |
  | q1+p1 | ie[2] | +0.00 (weighted de[2] −0.91) | +0.00 (weighted −0.96) | −0.17 | 0.000, 0.000 | reading (q+p); **weighted tilt (2.3): must fail on de[2]** |
  | q1, q2, h1, h2, r1, b1, b2, b3, p1, p2, q1+h1, q1+r1, h1+r1, h1+p1, r1+p1, b1+p1, b2+p2 | all | 0.00 | 0.00 | within 0.19* (largest: h1+r1, ie[2] −0.185); none flagged | | consistent; h1+r1 ie[2] (b_u 0.266) read after diagnosis |

  Law S0:

  | cell | effect | limit | prediction | pilot | P | kind |
  | --- | --- | --- | --- | --- | --- | --- |
  | g1+p1 | te[2] | +1.52 | pilot | +1.48 | 1.000 | must fail |
  | h1+b2 | de[2] | +4.27 | +6.30 | +6.28 | 1.000, 1.000 | must fail |
  | g1+b4 | te[2] | +0.22 | pilot | +0.37 | 0.07 | reading (g+b) |
  | g2+b3 | te[2] | +0.19 | pilot | +0.32 | 0.000 | reading (g+b) |
  | g1, g1+h1 | te[0.5], te[2] | −0.08, +0.08 | pilot | −0.19, +0.24 | 0.000 | reading (g, g+h) |
  | h1, h2, b2, b3, b4, p1, p2, h1+p1, b2+p2, b4+p1 | all | 0.00 | 0.00 | within 0.12* (largest: h1+p1, ie[2] −0.115); none flagged | | consistent |

  **After the weighted b tilt (2.3, b-tilt check fired, 2026-12-02).** Every limit was recomputed
  under the shipped weighted per-block tilt (`pilots/ipsi-weighted-limits/`) and each control's
  own/eff measured by a Monte Carlo of the shipped engine with the study's learners (1,000 draws a
  cell, `ownsd_engine.py`, `ownsd.txt`). Kinds re-chosen by 5.1's prediction rule before the engine
  pilot: q1+b1 te[2] (limit −2.93, own/eff 1.27, prediction −2.31) and h1+b2 de[2] stay must-fail;
  r1+b1 becomes a reading (largest prediction te[2] −0.32 < 0.377; carried by the IPSI r+b exact-law
  pin, `test_uncovered_errors_miss_the_truth[rb]`, and the contract line "not robust in theory; the
  study cannot see the failure at n = 2000"); q1+p1 becomes must-fail on de[2], its largest
  prediction (limit −0.91, own/eff 0.94, prediction −0.96; ie[0.5] predicts +0.92), so q+p now has a
  must-fail cell. M12 stays on te[0.5] (limit +0.71 S, +0.74 S0; own/eff 0.97, 0.95). The b3 plug-in
  gates de and ie at both δ on both laws (predictions 0.55 to 21.5; te at most 0.14). The engine
  pilot (`tests/studies/mediation_incremental_pilot.py`) only demotes these.

  The h1+b2 cells are declared on de, because ie's own SD collapses at fixed nuisance limits
  (own/eff 0.06 to 0.10 on S, 0.04 on S0), as in 5.3.

  What carries each failing pair of 2.5. g+p, q+b, h+b and r+b each have a must-fail cell. g alone,
  g+h, g+r, g+q and g+b have none: the g tilt removes the g error along the directions D reads, and
  after it no g cell short of g+p reads more than 0.37 own SD in its pilot (S0 g1+b4, lower bound
  0.28). q+p has none either: q1+p1's limit is 0.00 to two decimals, against 4.9e-3 on the finite
  law. Each of these six pairs is carried by its exact-law pin (4.1), a reading cell here, and the
  contract line "not robust in theory; the study cannot see the failure at n = 2000" (open question
  13). One larger declared perturbation was checked once for g+b, with g at logit g − 1.30 · 2 W1 W2
  (the largest t whose g stays inside the static bound at n = 2000 on the continuous W support) and
  b1x = logit b + 4 (Z − 0.5) W1. Its te[2] limit is +0.42 SD, but its pilot (R = 1,000, seed 21, a
  cap of 2,000 passes, the engine solver) reads +0.34, with a lower bound of 0.29 (P 0.23). Its
  pilot bound is below 0.377, so it is not declared, and g+b stays a reading.

  The g pilots read a larger finite-n bias than their limits (S g1: te[2] +0.25 against +0.08; S0
  g1: +0.24 against +0.08). The pseudo-regressions cause the gap. With the pseudo-regressions set to
  their true values (`OWN_PSEUDO=oracle` in `ownsd.py`, `gap_pilot.py`, R = 1,000, minus the truth
  cell on the same draws), the g1 cell at t = 1 reads te[2] +0.06 at n = 2000 and +0.14 at n = 8000,
  which is the limit (+0.08 efficient SD at n = 2000) growing like √n, as a fixed bias does in SD
  units. With the plan's pilots' in-sample 22-column cubic pseudo-regressions it reads +0.30 and
  +0.32 on two seeds at n = 2000, and +0.44 at n = 8000. The difference is the g+p product of 2.5:
  the g tilt removes the g error only along columns built from the fitted ū and q2, so their error
  times the fixed g error stays in the estimate. The part of their error that matters is estimation
  error, not the cubic basis. With the same basis held at coefficients fitted once on 400,000 draws,
  the gap is the oracle's: te[2] +0.072 against +0.065 at n = 2000 (R = 1,000), and +0.142 against
  +0.136 at 8000 (`r4_gap_basis.py` of review 4; re-run on a fresh seed, te[2] basis +0.065, oracle
  +0.066, in-sample fit +0.317, R = 300, `rerun_r4_gap_basis_n2000.txt`). Cross-fitting the
  pseudo-regressions over two folds does not remove the term; it raises it, to te[2] +0.36 against
  +0.30 in sample at n = 2000 (`r4_gap_xfit.py`; on a fresh seed, +0.376 against +0.317, R = 300,
  `rerun_r4_gap_xfit_n2000.txt`), and to +0.62 against +0.46 at n = 8000. How the term scales with n
  is not settled by these runs. The engine's cross-fitted pseudo-regressions carry a term of the
  same kind, sized by their own estimation error, which no limit computation gives, and the plan's
  g-cell pilots used the cubic basis. The study now fits the five-feature parametric class of 5.3,
  whose estimation error is closer to the oracle arm's, so the engine pilot is expected between the
  oracle and the cubic readings. So for every IPSI cell with a wrong g (g1, g2, alone or paired) the
  limit is shown for reference only, the prediction column is the pilot, and the design test's
  engine pilot, with the study's pseudo-learner, classifies the cell by the pilot-bound rule of 5.1.
  Every such cell in the tables above is a reading on that rule except g1+p1, whose pilot bound is
  far above 0.377 on both laws.

  The consistent cells form one family: 27 cells, 162 effect rows, every one piloted at R = 1,000 on
  seed 21 with the engine solver (`own6_S_ipsi.txt`, `own6_S0_ipsi.txt`). No row is flagged. One row
  has b_u ≥ 0.25: S h1+r1 ie[2], −0.185 ± 0.032 own SD (b_u 0.266), which is −0.063 efficient SD,
  small in efficient SD and large in own SD because ie's own SD at fixed h and r limits is 0.34 of
  efficient. It is diagnosed against the remainder before declaration (5.1, 5.6) and, with no defect
  found, read; the cell stays declared on its other five rows. On the other 161 rows, with the
  failure leg and the allowance factor at s = 0.003, the family passes with 0.78 at R = 2,000, 0.949
  at 4,000 and 0.957 at 4,400 (`family6.py`, `family6_ipsi.txt`), so it runs at R = 4,400. The row
  sits 0.016 above the cliff of 5.1: an engine pilot that read it at |mean| 0.168 or less would
  declare it, and without a ceiling the family would need up to 22,000. The fixed path of 5.1 caps
  that at R_max = 5,600 and decides the row by an extended pilot. The other h-cell ie rows (q1+h1
  −0.125, h1+p1 −0.118, S0 h1+p1 −0.115) take the same path if their engine pilots read them higher.
- `g_targeting_necessity`: g1 with and without the g tilt (M12). Both arms run on the same draws,
  from the `x5i-gtilt` stream: the untilted arm reads a second estimator on the with-tilt arm's
  data, which the comparison needs. With the tilt, the arm is the g1 configuration, a reading
  (theory says g alone fails, 2.5): limit (−0.03, −0.02, −0.08; +0.03, +0.02, +0.08) for (de, ie,
  te) at δ = 0.5, then δ = 2. Without the tilt, it must fail on te[0.5]: limit +0.71, own/eff 0.85,
  limit ÷ own/eff +0.84, pilot +0.83 (R = 300; lower bound 0.74, which classifies this g cell, as
  for every g cell), P(discriminated) 1.000; the full limit is (+0.36, +0.05, +0.71; −0.06, −0.20,
  −0.45). Law S0 without the tilt: te[0.5] limit +0.74, limit ÷ own/eff +0.87, pilot +0.86 (bound
  0.77), must fail. The control reads bias, not the SE ratio: with a correct GLM for g the predicted
  SE ratio of the untilted fit is 1.0000 to 1.0006, so an SE-ratio control could not fail.
- `g_slow` ladder, law S, R = 2,000, registered as its own study (below): a slow-g robustness
  check. It makes no claim about C4
  (2.5). ĝ = expit(logit g − t_n · 2 W1 W2), t_n = 0.84 (n / 500)^{−r}. The constant 0.84 is the
  largest t whose g stays inside the positivity limit 5/(√n log n) borrowed from the static bound
  (2.5) at the smallest rung: 0.036 at n = 500, with g_t ∈ [0.111, 0.964] on the continuous W
  support. Every later rung has a smaller t and a looser limit (A.3). The n = 500 rung is shared,
  since both rates give t = 0.84 there. Each rung's limit, in efficient SD at that n (12 × 16
  grid, `gslow4.py`), and its pilot (`gap_pilot.py`, R = 1,000, the plan's pseudo-regressions,
  largest effect, own SD, minus the truth cell on the same draws):

  | r | n | t | limit | pilot | kind |
  | --- | --- | --- | --- | --- | --- |
  | both | 500 | 0.840 | −0.040 (te[0.5]) | +0.14 (te[2]) | bias read; coverage verdict (r = 1/3) |
  | 1/3 | 2000 | 0.529 | +0.060 (te[2]) | +0.18 (te[2], t = 0.535) | bias read; coverage verdict |
  | 1/3 | 8000 | 0.333 | +0.080 (te[2]) | +0.14 (te[2], t = 0.337) | bias read; coverage verdict |
  | 1/5 | 2000 | 0.637 | +0.067 (te[2]) | not piloted | reading |
  | 1/5 | 8000 | 0.482 | +0.112 (te[2]) | not piloted | reading |

  Every rung reads its bias; none gates on the bias rule, because a g cell's finite-n bias carries
  the g+p term above, which the plan cannot predict and the engine pilot only estimates. The
  reviewer's pilot on fresh draws (`r3_gslow_pilot.py`, seed 7) reads +0.23 and +0.16 at the two r =
  1/3 rungs, of the same size.

  The r = 1/3 rungs carry a coverage verdict: the 99% Clopper-Pearson lower end of coverage at or
  above the floor of 0.90 (`coverage_ci_lower >= coverage_floor`, as the positive rung of
  `contraction_verdicts`, `property_verdicts.py:611-619`, reads it;
  `coverage_floor_pass_probability`, `repeated_sizing.py:224`, sizes it). The ladder does not reuse
  the `double_robust_contraction` family, which also publishes a gated slope row per scenario
  (`_contracts`, 622-690) and needs a control scenario. It registers as its own study,
  `mediation-incremental-slow-g`, with `publication_policy="reporting"` (`registry.py:277-280`), and
  a new property family `slow_g_coverage` whose rows are the rungs: each publishes its bias and the
  coverage verdict above, computed by code, and no slope row. A reporting study publishes red
  verdicts and never gates publication on them, so a red rung blocks nothing. The contract's slow-g
  sentence ("with g learned at the n^{−1/3} rate along the declared direction, the intervals keep
  coverage at or above 0.90 at n ≤ 8000") is generated from those verdicts: it is stated only when
  every r = 1/3 rung's verdict passes (5.6).

  At bias 0.23 own SD and an SE equal to the own SD, coverage is Φ(1.96 − 0.23) − Φ(−1.96 −
  0.23) = 0.944, and the verdict passes at R = 2,000 with probability above 0.9999. That figure
  holds at SE ratio 1 only, and with a wrong g the IC SE need not equal the own SD. Through the
  harness's own probability (`r4_coverage.py` of review 4, re-run), at bias 0.18 the pass is 0.997
  at SE ratio 0.95, 0.954 at 0.93 and 0.52 at 0.90; at bias 0.23, 0.988, 0.884 and 0.33. The design
  test's engine pilot of each r = 1/3 rung measures its coverage and SE ratio, and the declaration
  claims the slow-g sentence only when every such rung's predictive pass at R = 2,000 is at least
  0.99: the pass probability averaged over the pilot's sampling error in its bias and SE ratio (the
  SE ratio's 99% interval is about ±0.06 at R_p = 1,000), not read at the pilot's point values,
  since the pass falls from 0.997 to 0.52 between SE ratio 0.95 and 0.90. Otherwise the rungs still
  run and publish their verdicts, and the contract makes no slow-g statement. The r = 1/5 rows read:
  their bias limit rises with n, but at n ≤ 8000 it stays far below detection, and the r = 1/3 rows
  are of similar size, so the ladder cannot tell the rates apart (2.5). The SE-ratio rule is not
  used at R = 2,000.
- `type_i_error`, R = 1,000: ie on null-iie and de on null-ide, both δ.
- `power`, R = 1,000, n = 2000: de[0.5] (0.996) and ie[2] (0.912) on S, and de[0.5] (1.000) and
  ie[2] (1.000) on S0, against a floor of 0.80. The other effects' power is recorded and not
  declared: ie[0.5] on S is 0.519.
- `targeting_necessity`: b3 wrong, untargeted plug-in, on the b3 cell's draws; predicted (−0.64,
  +0.81, +0.13; +2.28, −2.77, −0.10) SD on S and up to −4.11 SD on S0.

Seed streams: `x5i-calibration`, `x5i-robustness`, `x5i-gtilt`, `x5i-gslow`, `x5i-controls`,
`x5i-typei`, `x5i-power`; the b-tilt check of step 3 draws `x5i-btilt` and its control
`x5i-btilt-control` (each with a `-fit` stream), hashed under the static record's seed until the
incremental study has its own record.

Comparator: medshift at the pinned commit, on S0 only (it has no Z), in a later local phase.

Cost, at about 2.5 s a fit (the extra pseudo-regressions and the loop): 16,000 calibration fits (2
laws × 8,000, the rule's R when every row c is at most 1.24 and at most six rows screen as low as
0.936); 154,800 robustness fits (27 consistent cells × 4,400, and S: 4
must-fail and 8 reading cells, S0: 2 and 4, 18 cells × 2,000); 8,000 g_targeting fits (2 arms × 2
laws); 4,000 plug-in arms; 10,000 g_slow fits at n = 500 to 8000 in the reporting study (about
20,500 n = 2000 equivalents); 2,000 type-I fits (null-iie and null-ide, both δ in each fit) and
2,000 power fits; and the calibration screen's first stage, 8,000 fits (4,000 a law). That is about
215,300 n = 2000 equivalents, or 150 CPU-hours, on the plan's pilots. That is the central case, not
a bound. At R_max = 5,600 the study costs 247,700 equivalents (172 CPU-hours). The worst case adds
an extended pilot of every one of the 27 consistent cells by the fixed path of 5.1 (108,000 fits at
R_p = 4,000, `family7.py`) and both of the screen's follow-ups (24,000 fits), for 379,700
equivalents, or 264 CPU-hours, at R = 8,000. A larger calibration R adds 2 × (R − 8,000) fits: the
budget covers R up to 19,600 (402,900 equivalents, 280 CPU-hours), which covers every row c up to
3.04, over five times the floor (`ipsi_r83.txt`); at the coverage cap of 15,600 the worst case is
394,900 equivalents, or 274 CPU-hours. A need above that still runs at the need; the design
test states its cost, and the budget is restated at declaration with the cloud rate. The engine
pilot (R_p = 1,000 per cell, about 47 cells, 47,000 fits or about 33 CPU-hours) is budgeted in 8. A
loop that needs hundreds of passes costs more than 2.5 s; the design test measures the cost per fit
at the resolved cap of 2,000. Budget: 280 CPU-hours, which covers the worst case at any calibration
R up to 15,600, replaced by a cloud smoke rate at declaration. Runs on cloud. Rev 9.0 adds the S
n = 8000 calibration reading (5.6, 4,000 draws): about 1.1 CPU-hours at the pilot's measured 1.0 s
a fit, or about 16,000 equivalents (11 CPU-hours) on this paragraph's scale, which would put the
worst case at about 286 CPU-hours; the declared run's measured cost is about 22 CPU-hours.

### 5.5 Comparator phases

Both comparator phases run later, locally, and do not block. Until they land, the evidence reads
"Python property evidence, comparator runs pending". The phases compare point estimates, and
compare SEs with cleverly's IC re-centred the way medoutcon centres its EIF (initial EIF at the
TML estimate), per the guide's centring rule. medoutcon's u is Lemma 1's, so its q-only cell is
expected to differ from cleverly's; that and the separate per-contrast cross-fitting are
documented differences, not disagreements. medshift's sign is [2]'s, the negative of cleverly's.

### 5.6 Red-cell reading and placement

Per `guide/studies.md`:

- A red calibration cell blocks the shipping interval for its family and scenario. The implementer
  reads the failing rule (SE ratio, coverage, or bias) against the remainder of 2.4 or 2.5 before
  changing anything. A wider band is never the fix. Before declaration, the screen of 5.1 reads each
  gated row: a departure it confirms wholly in the run's defect-suspect region refuses the
  declaration, and its exits are a code fix with the pilots re-run, or a learner change under a
  fresh declaration and pilot, never an owner row; any other confirmed departure is diagnosed and
  goes to the run. At the run a gated row reads calibrated; conservative, under the conservative
  reading of 5.1, published as "conservative, by up to about 10%" with no green calibration row, and
  a conservative-SE shortfall row owned by `X5-conservative-se` in the roadmap's Red-cell owners
  table (work: the rows read conservative; acceptance: a row re-declared by a rule stated before its
  run reads calibrated), added with its claim in `red_cells.CLAIMS` in the PR that registers the
  result, as for `X5-slow-g` below; a finite-sample red on the full condition of "Red cells" (5.1),
  with an owner row; or a defect suspect. Law S at n = 8000 is a reading
  (5.1): it has no colour, and the evidence page states their limitation.
- IPSI calibration route (amendment, rev 9.0). It was declared after the ipsi-1 pilot, at design
  review ipsi-1 M1, by Eric's decision (2026-12-02), and re-reviewed in ipsi-2. The pilot read law
  S's `de` and `ie` rows at SE ratios of 0.953 to 0.974 on 16,000 draws (a heavy-tailed influence
  curve; the IC SE estimates the efficient SD), so the chance that no S row reads a defect suspect
  at R = 8,000 was only 0.35 to 0.39. A gated S `de` or `ie` row of `mediation-incremental` at n =
  2000 that is red only through its SE-ratio interval's lower end, with its coverage interval inside
  the band and its SE-ratio interval not wholly below the run's boundary of 0.952, is that
  diagnosed finite-sample shortfall, not a defect. The summary's `calibration_route` column marks
  it, computed by code and pinned by a design test; the row stays red. It is admitted by an
  `ACCEPTED_BY_EXCEPTION` entry owned by `X5-ipsi-finite-se`, granted by that decision, whose
  `replicates_sha256` the registering PR fills in, with the owner row added to the roadmap's
  Red-cell owners table (work: the routed rows; acceptance: a row re-declared by a rule stated
  before its run reads calibrated) and its claim in `red_cells.CLAIMS`. The contract claims no
  calibrated interval for that effect on S at n = 2000; the evidence page states an SE short by
  about 3 to 5% and coverage about 0.94. Any other red calibration row is a defect suspect. The S
  n = 8000 readings (4,000 draws) decide nothing. Designed chances at R = 8,000: P(red) 0.004,
  0.19, 0.08 and 0.47 for `de[0.5]`, `ie[0.5]`, `de[2]` and `ie[2]`, each taken by the route with
  at least 0.99 given red (about 0.97 for `ie[2]` averaged over the pilot's error); with the route,
no S `de` or `ie` row reads a defect suspect with about 0.98 to 0.996. A routed row's
`calibration_route` overrides its shared `calibration_reading`, which reads defect suspect because
its SE-ratio interval cannot contain 1.
- `submodel_witness` (5.3): a failed two-arm verdict (the shipped arm's coverage interval outside
  the band, or the mutation arm's inside it or above the shipped arm) means the weighted
  submodel's evidence is missing. It is diagnosed like a red
  calibration cell, and the study does not ship without it.
- A consistent row whose b_u reaches 0.25 at the engine pilot, flagged or not, is diagnosed
  against the remainder as 5.1 requires; an engine defect is fixed first, and otherwise the row
  becomes a reading before declaration, the contract records its finite-n bias at n = 2000, and
  the cell stays declared on its other rows.
- A consistent row that 5.1's fixed path reads, because after its extended pilot its declared
  reading still needs R above R_max, is diagnosed the same way before it is read. The contract
  records its finite-n bias and the reason (its reading would need R above R_max), and the cell
  stays declared on its other rows.
- A red consistent robustness cell means the claimed configuration is wrong, or the pilot
  finite-n bias exceeds its prediction. The claim is withdrawn from the contract, not the cell.
- A must-fail control that passes means the design cannot detect the failure. It is redesigned
  from a recomputed prediction; the study does not ship without it.
- A pair that theory says fails and that no cell can detect is never made a must-fail cell by
  enlarging its perturbation. It keeps its exact-law pin and its reading cell, and the contract
  says the study cannot see it (open question 13).
- A reading cell has no colour. Its value is recorded against its prediction.
- A g_slow rung below its coverage floor is published red by its reporting study
  (`mediation-incremental-slow-g`, 5.4), and the contract's slow-g sentence is then not stated. The
  red rung is diagnosed first, as `docs/roadmap.md` ("Red-cell owners") requires of every red
  verdict: a defect (in the engine, the estimator or the design) is fixed and the study re-runs
  under a fresh declaration. A red rung with no defect stays red under `reporting` and gets an
  owner, `X5-slow-g`, named like the dedicated owner rows `X13-finite-sample` and
  `X54-cluster-floor`. Its row in the roadmap's Red-cell owners table gives the work (the red
  `slow_g_coverage` rungs of `mediation-incremental-slow-g`) and the acceptance: the owner closes
  when a rung is re-declared with its n and R chosen before its run by a stated rule, and that rung
  passes its coverage floor; a larger run that happens to pass does not close it, and until then
  each rung stays published red under `reporting`. The claim goes in `red_cells.CLAIMS`
  (`tests/studies/evidence/red_cells.py:255`, flattened into `OWNERS`), and the ledger page
  (`docs/technical-reference/method-evidence/red-cells.md`) is regenerated with `python -m
  tests.studies.evidence.red_cells`, never edited by hand (`tests/unit/test_red_cell_ledger.py:281`
  checks it). These are added in the PR that registers the result, not in advance:
  `test_red_cell_ledger.py` fails on a red row with no owner, on an owner whose row is not red, and
  on an owner id that the roadmap table does not list (`red_cells.py:1488-1495`). The bias of every
  rung is a reading.
- The null-iie type-I cell for IPSI is read at pilot size first (its IC SD is 0.00066); a
  rejection rate above the floor there is diagnosed before declaration, not narrated.
- A red comparator cell is read against the documented differences of 5.5. Only an unexplained
  difference blocks.
- Study cost and rerun time never justify a weaker option or a new roadmap row.

The Python studies run on cloud. The R comparator phases run locally later.

## 6 Plots and assessment

Every plot and every assessment row gets a mediation entry. Plots, matching `PLOTS` and
`OTHER_INPUTS` (`test_plotting_result_matrix.py:79-100`):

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

Assessment rows, each with one status and its refusal text:

| row | status | refusal |
| --- | --- | --- |
| support | supported | (the A3 / positivity floors of each block's clever covariates) |
| score_equations | supported | (each tilt column's score against the package threshold; an unsolved loop refused the fit) |
| nuisance_models | supported | (out-of-fold fits of g, h, q, r and b) |
| learners (only if X5 merges after X130 Part A; otherwise X130 Part A adds it, 3.5) | UNAVAILABLE, IMPLEMENTATION_GAP X130 | "the learner tools for mediation are Part D of X130" |
| corrections | NOT_APPLICABLE, INVALID_DECLARATION | "a mediation fit solves one logistic fluctuation per nuisance and building block, and no doubly-robust correction system." |
| truncation_curve | UNAVAILABLE, IMPLEMENTATION_GAP X5 | "the truncation curve is not built for a mediation fit yet: a static fit truncates g, h and r at one bound, and refitting it at other bounds needs the fit's configuration kept (X5)." |
| refute | UNAVAILABLE, IMPLEMENTATION_GAP X82 part L | "no refutation test is derived for mediation effects: the placebo, common-cause and subset references of refute are written for a contrast of a point treatment, and the result keeps no estimator to refit." |
| omitted_confounding, robustness_value, elements, benchmark, contour, evalue, marginal_bounds | UNAVAILABLE, IMPLEMENTATION_GAP X82 part L | "no sensitivity bound is derived for a mediation effect, whose identification has three no-confounding conditions (and a cross-world one for natural effects)." |
| simulated_confounding | UNAVAILABLE, IMPLEMENTATION_GAP X66 part (m) | through `family_simulated_refusal`: "no simulated-confounding replay is derived for a mediation fit: it needs a declared latent law for each of the three no-confounding conditions and a replay of the fit (X66 part (m))." |
| missingness, tipping_gamma | NOT_APPLICABLE, INVALID_DECLARATION | "this fit has no missing outcome, so no observation mechanism exists to tilt; the estimator does not accept one (X5)." |

validate runs support, score_equations and nuisance_models.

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

- `docs/technical-reference/mediation.md` (statistician): estimands, identification with A3 and
  the cross-world condition, the EIFs, the corrected remainder as a defect of the arXiv
  supplement with the enumeration evidence, both robustness tables, the rate conditions, the
  weighted per-block static submodel (why, with the static-1 evidence, and its efficiency cost
  when g or r is wrong), and the documented differences from medoutcon and medshift.
- Two method-evidence pages, one per study, under `docs/technical-reference/method-evidence/`. Each
  names its perturbed-oracle cells, says they test declared nuisance limits and claim nothing about
  detecting realistic learner misspecification, and lists the pairs that are "not robust in theory;
  the study cannot see the failure at n = 2000" with their exact-law pins. The static page also
  states the calibration claim and the limitations of 5.1: gated with the oracle-feature parametric
  h and r, calibrated when the nuisances are consistent at a parametric rate; S iie and iie_rr
  covering about 0.94 at n = 2000, inside the band and below nominal, with the heavy-tailed IC as
  its cause; that the interval is validated with correctly specified nuisances and holds under [1]
  Theorem 3's rate conditions, which users check for their own learners, so the label reads
  `supported` for any cross-fitted fit and no default-library arm was needed; that the library
  checks the out-of-fold fits of g, h, q, r and b (`nuisance_models`) but not the pseudo-regressions
  or the rate condition, and that the user picks and validates the learners, the pseudo-regressions
  included, with X130's validation tools, which are planned; and any row read conservative, as
  "conservative, by up to about 10%". The page also names q1, q2, q1+h1 and q1+r1 as duplicates of
  the truth, h1 and r1 cells, and gives the efficiency-cost sentence of 5.3.
- A section of `docs/technical-reference/evidence.md`, "Mediation estimands outside the target
  registry", gated by `tests/unit/test_mediation_registry.py`. `TARGETS` is the Qbar/submodel
  registry, and mediation does not fit it.
- Rows in the `docs/technical-reference/index.md` matrix and in
  `docs/technical-reference/method-evidence/validation-grid.md` (gated by
  `test_method_evidence.py:3273`), where a shipped method is validated.
- A user-guide mediation page (data scientist), which opens with the three principles of
  `guide/decisions.md` (2026-11-30): the user picks the six learners, `pseudo_learner` included,
  owns their validation, and uses X130's validation tools (planned) to do it, plus entries in
  `docs/user-guide/estimands.md` and `docs/user-guide/data-design.md`.

Edits:

- `docs/technical-reference/natural-extension-verdicts.md`: the mediation verdicts.
- `docs/technical-reference/scope-and-refusals.md`: the refusals of 3.8.
- `docs/user-guide/plots.md`, `assessment.md`, `sensitivity.md` and `refutation.md`: the
  mediation rows of section 6.
- `docs/architecture-invariants.md:209`: remove mediation from the placeholder list.
- `docs/user-guide/capabilities.md:145`.
- `docs/technical-reference/hard-stop-review.md:144`: the F6 mediation-under-a-tilt row.
- `docs/development/method-benchmarking.md:381`: the medoutcon row, plus a medshift row.
- `docs/references.md:2850-2854` and `2951-2955` (the published [2] citation), plus Tchetgen
  Tchetgen and Shpitser (2012).
- `docs/roadmap.md`: lines 76, 156 and 757-769 (the X5 rewrite, which keeps the mediation
  truncation curve of section 6 as an X5 part), a new F43 entry, a new X82 part L, "refutation
  and sensitivity checks for mediation effects", which the refute and sensitivity-bound refusals
  of section 6 name, and a new X66 part (m), "a mediation fit", which the simulated-confounding
  refusal names. Dose response routes its simulated confounder to X66 part (l) the same way
  (`docs/development/example-notebooks.md:331`); (l) is X66's last part letter (`docs/roadmap.md`
  X66 table).
- `tests/docs_map.py`: the new modules.

A tutorial is a separate, later thread (open question 10).

## 8 Order of work and dependencies

R1 (Riesz) refuses mediation, so X5 does not wait for it.

PR 1, static and natural effects:

1. The exact-law law and tests of 4.1, with the mutation hooks M1-M11, M16, M17 and M19, before
   any engine code.
2. Design, estimands, data container, and refusals (3.1, 3.3, 3.8).
3. Engine: nuisances with the fold rule, static targeting, summary, result (3.4).
4. Methods, assessment, plots and sweep entries (3.2, 3.5, 3.6, 6).
5. Engine change: the per-block single-column weighted static tilts of 2.3 steps 3, 4 and 7 to 9 in
   `_mediation_targeting.py`, replacing the pooled multi-column q and b tilts. The same commit
   updates the tests of 4.1 and 4.2: the weighted-score identity, M5, M6 and M8 re-pointed, M20
   added, the fold-dependency test pinning each block's coefficients, and the exact-law pins re-run
   (consistent cells stay below 1e-12; failing cells move to the weighted values of 2.4). The design
   test recomputes every limit of 5.3 under the weighted submodel and the correctly specified
   pseudo-regression class, with every tilt score below 1e-10, and the `submodel_witness` cell is
   added to the study module with its two-arm verdict and that verdict's unit tests (5.3). The same
   step changes the calibration route of 5.1 in `_mediation_static_law.py`, `mediation_static.py`,
   `mediation_static_sizing.py`, `mediation_static_pilot.py`, `mediation_static_properties.py`
   (which builds the families and the rate fits) and `tests/unit/test_mediation_static_design.py`
   (its spline-arm tests at c139caff0, 560-583 and 864-883, `S_iie__spline`, `calibration_spline`
   and `rate_spline`, go), with the conservative-reading verdict in
   `tests/studies/evidence/property_verdicts.py` and its reading in
   `tests/studies/evidence/red_cells.py` (the `X5-conservative-se` claim itself lands only when a
   row reads conservative, 5.6): the correctly specified learners of 5.3 for every cell (the
   true-logit logistic regression for h and r, and per-arm least squares on the law's true
   pseudo-regressions for u and ṽ, which replaces the spline least squares, with `learners(...,
   population=True)` fitting the same class on the grid by cell-mass weighted least squares and
   `GroupMean` kept only where a p1 or p2 comparison needs it; a design test asserts that
   `TruePseudoRegression` reproduces the true u and v on the grid and that a spline or `GroupMean`
   swap fails it; p2 maps to linear u and ṽ, as 5.3's table says; the spline h and r arm and its
   readings are removed), R = 8,000, law S at n = 8000 as a reading (rows `S_<label>__n_8000`),
   `lemma1_blocks` fitting its own class per block (a', a*) and z at the cell's nuisance limits
   (5.3), with a design-test control that the q3+L1u limit pin fails when the true-nuisance feature
   is swapped in (it then reads +0.43 and +0.57 against −0.02 and −0.00), the mediation `learners`
   assessment row of 3.5 when X5 merges after X130 Part A, the screen's refusal regions with their
   exact boundaries (with `departures` kept as the diagnosis trigger), `ready()` reading a
   `DIAGNOSED` entry for every confirmed calibration departure, and the conservative reading as a
   verdict with unit tests at the band edges (a row inside the band reads calibrated, not
   conservative; an SE-ratio interval wholly above 1.07, or a coverage interval reaching below 0.92,
   never reads conservative; an interval wholly below 1 keeps the band test), with the designed
   rates of 5.1 recomputed through the changed `calibration_decision` at R = 8,000.
6. Implementation review of step 5, and its remediation, before any pilot runs.
7. Fresh pilots, under a fresh declaration that records the change and its evidence
   (`pilots/static-1/`): the engine pilot of every cell at R_p = 1,000 (c, each cell's own SD and
   finite-n bias with its 99% interval, and the truth cell on the same draws), the extended
   truth-cell pilot and any follow-up the calibration screen calls for, and the extended pilots of
   5.1's fixed path, on fresh seed roots, every cell with the correctly specified learners of 5.3.
   The `static-2` seed root declared at c139caff0 was never drawn, so it stays fresh and the fresh
   pilot runs under it. The static-1 pilot ran under the pooled submodel, and nothing in it is read
   for the declaration. Then `classify` and `ready()`: classify every cell by the rules of 5.1,
   which move a cell only in the directions they name; size the consistent family within its R_max
   of 4,000; and fix the declared margins. If `ready()` refuses, the refusal is diagnosed under
   5.1's rules as they stand, with no rule changed. A defect is fixed, or a learner change is
   declared under a fresh declaration, and the pilots of this step run once more on new seed roots:
   the engine pilot (about 58,000 fits) and the screen (up to 64,000 fits, both stages on every
   law), about 122,000 fits or 31 CPU-hours at 5.3's rate, budgeted here once. A second refusal goes
   back to the coordinator with its diagnosis; no third cycle is run on this plan.
8. Register and run `mediation-static` on cloud. The PR opens only after its Python studies pass.
9. Docs (7) for static and natural effects.

PR 2, IPSI:

1. The IPSI exact-law tests, the IPSI robustness table, and M12-M15 and M18.
2. The IPSI loop, keys and summary, with the rank-revealed basis of its multi-column tilts and the
   replicate-37 fixture of 4.1.
3. The b-tilt check of 2.3 (IPSI): the IPSI truth cell on law S at n = 2000 with oracle h and r,
   2,000 draws, TMLE against the one-step on the same fits. If the declared rule there fires, the
   b tilt becomes the per-block weighted tilt of 2.3 (IPSI) before any engine pilot, with its own
   implementation review, and every IPSI limit, prediction and kind of 2.5 and 5.4 is recomputed
   under it, with the cells re-chosen by the rules of 5.1.
4. The design test of `mediation-incremental` (5.4): the limits of 5.4 recomputed by the design test
   under the b-tilt form that step 3 settled, with every tilt score below 1e-10; the engine pilot of
   every cell at R_p = 1,000 on fresh seed roots (about 47 cells, 47,000 fits or 33 CPU-hours at
   5.4's rate; c, own SD and finite-n bias with its 99% interval, and the truth cell on the same
   draws); the calibration screen of 5.1 on the IPSI calibration family and its R by the rule of
   5.4; `classify` and `ready()` by the rules of 5.1; plus: each cell's pass distribution (median,
   p90, p99, maximum), its inner Newton steps and failure codes, and its refused share at the
   resolved `max_iter` of 2,000, with a cell above 0.005 handled as 2.3 says; the inner codes
   recorded per 3.4; the consistent family sized within its R_max of 5,600 by 5.1's fixed path; and
   the g cells classified by their engine pilot (5.4). The `slow_g_coverage` property family and the
   reporting study `mediation-incremental-slow-g`, with the engine pilot of each g_slow rung
   (coverage, SE ratio, predicted pass at R = 2,000). Then register and run on cloud. The PR opens
   only after its gated studies pass. If a slow-g rung is red and its diagnosis finds no defect, the
   same PR adds its owner (5.6): the claim in `red_cells.CLAIMS`, the `X5-slow-g` row in the
   roadmap's Red-cell owners table, and the ledger page regenerated with `python -m
   tests.studies.evidence.red_cells`.
5. Docs for IPSI.
6. Roadmap: rewrite X5 to hold the remaining compositions and the mediation truncation curve
   (the X91 precedent), add F43, X82 part L and X66 part (m).

Later PRs: the medoutcon and medshift comparator registrations, run locally and non-blocking.

## 9 Open questions

1. Read the Biometrika correction (asae009) through the local research thread and reconcile it
   with 2.4. Recommendation: proceed meanwhile; two independent enumerations agree with the
   corrected form, and the docs call the defect one of the arXiv supplement and do not cite the
   correction unread.
2. Confirm the counterfactual-regression u of 2.3 step 2. Recommendation: yes. It is [1]'s u, it
   removes the q-alone failure. Under the weighted submodel the q3 Lemma-1 arm reads about 0 SD
   on law S, so the difference is carried by the M19 exact-law pin (4.98e-3) and that reading.
3. Confirm the completed IPSI g covariates of 2.5. Recommendation: yes, with M13 as the witness.
4. Should stopping rules other than "relative" be refused? Recommendation: yes; the static solve
   is exact and the IPSI loop needs one rule.
5. Three-arm static effects and in-sample fits (cross_fit=False). Recommendation: they stay
   experimental. Three arms use the same functional with a level selection, and Theorem 3 of [1]
   needs cross-fitting or a Donsker class. Bounded continuous Y is now measured (S-cont).
6. Add a proportion-mediated estimand? Recommendation: no. Its denominator can be near zero, and
   no source in sources.md gives its inference.
7. Confirm the class names (MediatedTreatment, InterventionalMediation, NaturalMediation,
   IncrementalMediation) and the parameter keys. Recommendation: accept them as given.
8. Rewrite X5 for the remaining parts, or open a new row? Recommendation: rewrite X5 (the X91
   precedent).
9. Reserve F43 for non-binary Z. Recommendation: yes; it is the next free F id in TRACKER.
10. Ship a tutorial with X5? Recommendation: no; a separate, later thread.
11. Wait for R1? Recommendation: no; R1 refuses mediation.
12. The study robustness cells use perturbed oracles for most failing pairs. Recommendation:
    accept, under four conditions, each of which the plan meets:
    1. The oracle enters through the learner interface and the fold path, so the cell exercises
       the cross-fitted targeting (a declared learner that returns the perturbed truth on each
       fold).
    2. Every prediction is computed with the shipped backtracking solver and the truncation
       bound, in own-SD units under `bias_discriminated` (5 intro, 5.1).
    3. Every perturbed g stays inside the truncation bound on the continuous W support at the n
       where it runs: g1 at n = 2000 (5.3), and the g_slow ladder at each rung (5.4), where the
       IPSI estimator, which does not truncate g, borrows the static bound as a positivity limit
       (2.5). So the own SD does not swamp the bias.
    4. The evidence page names the perturbed-oracle cells and claims nothing about detecting
       realistic learner misspecification.

    A perturbed oracle is a fixed, declared wrong nuisance limit with no estimation error. That
    makes it a legitimate wrong nuisance for both consistent and must-fail cells, declared before
    any run, and not the "substituting an oracle" that `guide/studies.md` forbids.
13. How is a pair handled that theory says fails but that no cell detects after targeting at n =
    2000 (static g+q and q+p; IPSI g, g+h, g+r, g+q, g+b and q+p)? Recommendation: an exact-law pin
    (4.1) plus a reading cell, with the contract line "not robust in theory; the study cannot see
    the failure at n = 2000". No perturbation is tuned until a cell fails. One larger declared
    perturbation, inside the bound, was checked for IPSI g+b (5.4) and did not reach detection.
14. Which route takes the static calibration family past a departure with no code defect (5.1)?
    Decided: the route 5.1 declares, which `pilots/static-1/route.md` recommends and Eric picked.
    The 27 rows gate at n = 2000 with correctly specified h and r at R = 8,000, a screen refuses
    only a row confirmed in the run's defect-suspect region, the conservative reading applies, and
    law S at n = 8000 is a reading. Every cell uses the correctly specified nuisances of 5.3.

## Appendix A: how the numbers were computed

The scripts are in `rows/X5/scripts/plan/`; the design tests re-implement them. The finite law:
`disc.py`, `check_disc.py`, `robust_disc.py`. The law-S grid and population TMLE: `pop.py`,
`lawS.py`, with the predictions in `final3.py` (static and IPSI limits), `nog3.py` (the g tilt
necessity and the block-level g bias), `gslow3.py` and `gslow4.py` (the g_slow ladder and the
rate-separation calculation of 2.5), and `gscale.py` (A.3). The own-SD pilot: `ownsd.py`
(`OWN_PSEUDO=oracle` sets the IPSI pseudo-regressions to their true values, `OWN_MAXPASS` sets the
pass cap, `OWN_GK` the g error's t; it reports fits at the cap and fits at 500 passes or more
separately). `gap_pilot.py <n> <t> [R] [seed]` runs the truth and a g cell on the same draws at any
n and t and prints the difference and the pass distribution (5.4, 2.3). `reptime.py` times each
replicate of one cell. Solver diagnosis: `stall_q2.py` and `stall_q2b.py` (the q2 draws on which the
score-based acceptance diverges), `g1b1_engine_solver.py` (the g1+b1 b tilt captured under a
likelihood-only line search and solved by the engine, `g1b1_engine_solver.txt`),
`diag_g1b1_engine.py`, `stall_nan.py` (the first non-finite tilt of a replicate) and
`engine_diag.py` (inner steps and all four failure codes of engine-solver pilots: at the cap, line
search exhausted, non-finite step, singular Hessian). Sizing and classification: `sizing2.py` (c),
`sizing3.py` (the bias rules), `classify3.py` (the kinds from the R = 300 and 400 pilots),
`consist4.py` (the interval rule and pilot-bound rule of 5.1), `family4.py` (plug-in family pass),
`family6.py` and `family6_static.py` (the family sizing of 5.1: the b_u rule, predictive rows, the
failure leg and the allowance factor), and `family7.py` (the share s, the ceilings R_max, the fixed
path, the cliff sweep of 5.1 and the worst-case costs of 5.3 and 5.4). `step9_tol.py <law> [R]`
solves the first two g tilts of a p1 cell on the rounding-level basis of 2.3 (IPSI).
`POP_STATIC_TILT=weighted` switches `pop.py` and `ownsd.py` to the weighted per-block static tilts
of 2.3; the limits of 5.3 come from `final3.py` in that mode (`f8_S_static_w*.txt`,
`f8_S0_static_w*.txt`, with the candidate pairs in `f8_*_cand.txt`), the own-SD pilots from
`ownsd.py` in that mode (`own8_*.txt`), and the kinds from `classify8.py` (`classify8.txt`).
`check_weighted.py` gives 2.4's TMLE column and the P_n D check of 2.3, `check_weighted_l1u.py` the
M19 values, `family8_static.py` the static family pass of 5.3, `witness8.py` the `submodel_witness`
sizing and `coverage_screen8.py` the coverage leg of 5.1's calibration screen. `bcell8.py` is the
paired weighted-against-pooled check of the static-1 b-cell flags (5.3, `bcell8.txt`), `n8000_8.py`
the same pairing on law S's calibration rows at n = 8000 (`n8000_8.txt`, writing `s8000_state.json`;
those draws have no correctly specified arm, so 5.1 does not compare arms on them),
`ready_predict8.py` the predicted `ready()` pass and run reading (`ready_predict8.txt`; built on
review 8's `ready_predict.py`), and `fittime8.py` the CPU time of an engine fit at n = 2000 and 8000
(`fittime8.txt`). These four run the engine and the study modules of cleverly-tmle at 875a173 from a
clean export of that commit (`git archive`), on `PYTHONPATH`; `bcell8.py` and `n8000_8.py` take the
weighted tilts from `scripts/diag1-review/remedy.py`. `f8_S_static_w_q3hr.txt` and
`own8_S_static_c4.txt` are `final3.py` and `ownsd.py` in weighted mode on q3+h1 and q3+r1 (5.3).
`limits86.py` and `limits86_ipsi.py` (review 12's `oracle_limits.py` and `oracle_limits_ipsi.py`,
copied) give the static and IPSI limits under the correctly specified pseudo-regression class of 5.3
and 5.4 (`limits86_S.txt`, `limits86_S0.txt`, `limits86_ipsi_S.txt`, `limits86_ipsi_S0.txt`; review
12's outputs reproduced), `retention86.py` g2+b1's retention (`retention86.txt`), and `plugin86.py`
the b3 plug-in limits of `targeting_necessity` under the class and the exact mean (`plugin86.txt`).
`default_lib_time.py` times one fit with the package default learners against true-logit h and r
with the spline u and ṽ (0.37 CPU-s; not the set of 5.3) (5.3, `default_lib_time.txt`).
`calib_correct_hr.py` compares correctly specified against spline h and r on the calibration rows
(`calib_correct_hr.txt`); the route of 5.1 and its prediction come from `scripts/route/`
(`route_read.py`, `pool8000.py`, `screen_vs_gate.py`, `route_predict.py`, with
`pilots/static-1/route.md`), `route_predict.py` re-run as `rerun_route_predict.txt` (identical) and
on review 9's pooled state as `route_predict_review9.txt` (run from `scripts/route/` with
`PYTHONPATH=../plan`), `screen_exact82.py` (review 9's `screen_recompute.py` with the exact refusal
boundaries of 5.1, `screen_exact82.txt`), `ipsi_r_size.py` (the 22-row SE-leg pass by spread τ, R
and c, part of the basis of 5.4's calibration R, `ipsi_r_size.txt`), `ipsi_r83.py` (the row c each R
covers, the worst-case cost by R, and the joint SE and coverage need of 5.4, `ipsi_r83.txt`), and
`ready_predict8.py --run-r 8000` gives the conservative reading's designed chances at R = 8,000
(`ready_predict8_r8000.txt`). Review 9's paired fits of law S and their readings (`paired_read.txt`,
`tail_check.txt`, `pool_state.txt` with `review9_state.json`, and `r8000_c.txt`) are in
`rows/X5/scripts/review9/`. `make_rep37_fixture.py` writes the 4.1 tolerance fixture
(`s0_p1_rep37_gtilt.npz`) and checks it at both tolerances (`make_rep37_fixture.txt`). `family5.py`
and `family5_static.py` read an own-SD collapse rule that the plan does not use, and are kept only
for the record. Outputs are kept beside them (`f3_*.txt`, `own_*.txt`, `own3_*.txt` to `own6_*.txt`,
`gap_*.txt`, `gap5_*.txt`, `gslow4*.txt`, `nog3.txt`, `family6_*.txt`, `family7.txt`,
`step9_tol_S.txt`, `step9_tol_S0.txt`, `engine_diag.txt`, `rerun_r4_*.txt`, `rerun_r5_nan148.txt`
(both replays of review 5's `r5_nan148.py 25`, unclipped and clipped) and
`rerun_r6_sing_S0_h1p1.txt`). Earlier scripts in the folder (`final.py`, `nog.py`, `nog2.py`,
`gslow.py`) used an undamped tilt and no truncation, and are kept only for the record.

Two solvers produced the pilots, and they are not to be read as one. `pop.py`'s default solver has
the score-based acceptance that 2.3 calls unsafe; `POP_TILT=engine` routes every tilt through the
engine's `_newton_logistic` at its inner cap of 50. The R = 300 and 400 pilots (`own_*.txt`,
`own3_*.txt`), the `own4_*.txt` and `own8_*.txt` pilots and the population limits used the default
solver (the weighted limits of 5.3 agree with the engine solver to three decimals on the four cells
checked, `f8_S_static_w_engine.txt`);
`own5_*.txt` (the cells where it stalled, at an inner cap of 200), `own6_*.txt` (every R = 1,000
pilot cell of section 5) and `gap5_*.txt` used the engine. Where both ran and the default solver
converged, they agree: identically for every S IPSI consistent cell and the static R = 1,000 cells,
to three decimals for the g+b check, and by 0.001 for S0 p1, through its one non-finite replicate.
The tables of 5.3 and 5.4 quote the engine-solver numbers wherever both exist.

### A.1 Finite law

W has 3 or 8 levels, M = (M1 binary, M2 three levels) has 6, and Z, A and Y are binary; the law
is drawn with seed 20261129. Wrong nuisances are random perturbations of each table on
(−0.15, 0.15), clipped to [0.03, 0.97]; a wrong pseudo-regression is the main-effects projection
on (A, a W code). The functionals are enumerated from the joint table. The Gateaux check perturbs
the joint along a random mean-zero score and E(Y | ·) along a random direction, and compares the
central difference (step 1e-6) with E[D · score].

The static check of the typeset Theorem 4 on the first law gives: enumeration 0.0025665558,
typeset 0.0029731969, corrected 0.0025665558. Its core:

```python
c = G(ap,w)*Q(z,ap,w)*H(as_,m,w)/(G(as_,w)*R(z,ap,m,w)*H(ap,m,w))
t5 = (a==ap)/G(ap,w)*c*(y-B(ap,z,m,w))
t6 = (a==ap)/G(ap,w)*(U(z,ap,w)-sum(U(zz,ap,w)*Q(zz,ap,w) for zz in (0,1)))
t7 = (a==as_)/G(as_,w)*(sum(B(ap,zz,m,w)*Q(zz,ap,w) for zz in (0,1))-V(as_,w))
D = t5+t6+t7+V(as_,w)
extra = sum(pw[w]*(g(as_,w)/G1(as_,w)-g(ap,w)/G1(ap,w))
            *sum(U1(z,ap,w)*(Q1(z,ap,w)-q(z,ap,w)) for z in (0,1)) for w in (0,1))
```

### A.2 Law S grid and the population TMLE

The grid of 5.2 is a weighted set of cells (w, a, z, m1, m2 node) with E[Y | cell] = b. A correct
pseudo-regression is the weighted least-squares fit over cells, with cell masses as weights, of the
correctly specified class of 5.3 (per-arm on the true features; for IPSI Δs and q2, pooled on the
W-only features of 5.4): its limit is the projection onto the true-feature span, which equals the
exact conditional mean wherever b and q are correct, since the pseudo-outcomes' conditional means
are then the true pseudo-regressions. Where b or q is wrong (the b-wrong and q3 cells, consistent or
not) the limit is the projection, not the conditional mean, and the limits of 5.3 and 5.4 are taken
there (`limits86.py`, `limits86_ipsi.py`). The q3 Lemma-1 arm's u is the one-feature fit of 5.3, per
block (a', a*) and z, at the cell's nuisance limits, whose limit is the exact conditional mean of
its target; a wrong learner's limit is its weighted fit over cells. The population TMLE runs the
estimator of 2.3 on the grid without cross-fitting. Each tilt solves its weighted score by Newton in
an lstsq basis with backtracking on the quasi-log-likelihood, as `_newton_logistic` does, and every
reported cell has every tilt score below 1e-10. The static denominators g, h and r, and the IPSI
denominators h and r, are truncated at 5/(√n log n) = 0.0147 (n = 2000). The IPSI loop runs full
solves per pass until every score is below 1e-10. The estimate is the substitution of 2.3. Its limit
minus the truth, over the efficient SD at n = 2000, is each "limit" of section 5. The SD is √(E[Dno²
+ H² Var(Y | ·)] / 2000) at the truth, where D = Dno + H (Y − b). Power is Φ(|ψ|/SD − 1.96) +
Φ(−|ψ|/SD − 1.96). Every limit of 5.3 and 5.4 uses the 16 × 20 grid (W1, W2 nodes × M2 nodes); the g
cells' IPSI loops take up to 218 passes there. The g_slow ladder and the rate-separation table of
A.3 use a 12 × 16 grid.

The own-SD pilot (`ownsd.py`) draws R data sets of n = 2000 from the closed-form law, sets each
nuisance to its declared limit (the truth, the perturbed truth, or the wrong GLM's grid limit),
fits the pseudo-regressions in sample (a 22-column polynomial basis when correct, main effects
for p2, an intercept for p1), and runs the same targeting with the same solver and bounds. It
returns, per effect, the mean error over its own SD and the own SD over the efficient SD. Without
cross-fitting and with fixed nuisance limits it leaves out learner estimation error, so the
design test repeats it with the engine.

### A.3 IPSI g scaling

With g = expit(logit g − t · 2 W1 W2) on law S (grid 12 × 16): with the g tilt, bias / t² for
θ1,δ at δ = 0.5 is −0.00190, −0.00187, −0.00178, −0.00153 and −0.00099 at t = 0.025, 0.05, 0.1,
0.2 and 0.4; without it, bias / t² is −0.119, −0.058, −0.027, −0.012 and −0.004, so bias / t is
about constant (first order).

Rate separation (`gslow4.py`, `GS_T0=0.84`), along the single direction 2 W1 W2. The largest t
whose g stays inside the bound 5/(√n log n) on the continuous W support is 0.84 at n = 500
(bound 0.036) and 1.30 at 2000 (`r3_g1range.py` of the review); the quadrature nodes alone give
0.85 and 1.35, which is why the support is used. With t_n = 0.84 (n/500)^{−r}, the largest IPSI
effect bias, in efficient SD at n:

| n | 500 | 2,000 | 8,000 | 32,000 | 128,000 | 512,000 | 2,048,000 | 8,192,000 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| r = 1/5 | −0.040 | +0.067 | +0.112 | +0.177 | +0.257 | +0.342 | +0.425 | +0.508 |
| r = 1/3 | −0.040 | +0.060 | +0.080 | +0.085 | +0.076 | +0.062 | +0.049 | +0.039 |

### A.4 Sizing

p(R) = 2Φ(0.07 / √(c/R) − 2.5758) − 1. A family of k rows passes with probability p(R)^k. The bias
rules at true bias b in own SD and R replications (`sizing3.py`): equivalent with probability
Φ(√R(0.25 − b) − 2.5758) − Φ(−√R(0.25 + b) + 2.5758), and discriminated with probability
Φ(√R(|b| − 0.25) − 2.5758), as `bias_discriminated_probability` computes. A family of k
consistent rows passes with the product of its rows' probabilities.
