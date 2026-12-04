# X132 plan, Part C: the remaining families and designs

Rev C1, 2026-12-04 (first draft; Eric chose "Plan Parts B and C now" on 2026-12-04).

Code anchors are at cleverly-tmle `db62f9e780` (main). Scope: `rows/X132/scope.md`, Part C. Base:
Part A (`rows/X132/plan.md` rev 13.3) and Part B (`rows/X132/plan-B.md`), whose ratio form (B 2.2)
and cumulative member (B 2.3) this part reuses. Where this file says "as A" or "as B", that plan's
section governs.

## 0. Sources read

Part A's and Part B's sources, and this plan's derivations (2.1-2.7). The continuous-time
censoring identity (2.2) is the counting-process form of B 2.3's cumulative member on the engine's
time grid and needs no new source. Not cited because not read: survey-sampling texts on design
degrees of freedom and replicate variance; where 2.6 needs them, it states the construction and
P0-C measures its size.

## 1. Scope: one decision per family

| family | members (weights the estimator divides by) | balance bands | decision |
| --- | --- | --- | --- |
| `mediation`, static (`MediationTMLE`) | `g` per arm; `h` per arm (a treatment classifier on `M, W`); `r` per level of `Z` at the row's arm (2.1) | none: `covariate_balance` refuses mediation for its own reason (`balance.py:1224-1229`), which stays | covered |
| `mediation`, incremental | the tilt ratio `g_delta / g` (B 2.2's IPSI form); `h` with weight `g_delta(a \| W)` (B 2.2's weighted arm form); `r` as static (2.1) | none (same reason) | covered |
| `continuous_survival` | treatment `p1` per arm (A); a cumulative member per arm: the treatment step then the censoring steps on the engine's grid (2.2) | confounding rows: exact redraw bands (A 2.7); joint and censoring rows: normal bands with the censoring martingale's variance (2.3) | covered |
| `continuous_longitudinal` | per decision visit, treatment per arm (B 2.1); a cumulative member per regime over decision and censoring steps (2.4), after a storage step | none: the family has no balance table | covered after storage |
| `augmented_trial` (`ATMLE`) | pooled `g` per arm; the missingness mechanism at the row's own `(S, A)`; the source mechanisms only where the code divides by them (2.5) | none: `refuse_augmented_trial` stays | covered |
| `effect_modification` projections and `EPMethod` curves | Part A's members on the projection fit, and on an EP curve's `nuisance_fit` (2.7) | the projection fit's `covariate_balance`, as A | covered |
| `exposure_ranking` | none on the ranking object: each candidate is a point `TMLE` fit | none | `API_REDIRECTION` to `ranking.fits[name]` (2.7) |
| two-phase and case-control samples | Part A's members with the design-weighted moment and a design variance (2.6) | normal bands with the design variance (2.6) | covered |
| replicate-weight designs | Part A's members with the replicate variance and the design's degrees of freedom (2.6) | normal bands with the replicate variance (2.6) | covered |

The shipped refusals that this part removes are `_part_c` (`_weight_refusals.py:111-114, 156-160`),
the effect-modification branch (`:118-119`) and the design gaps (`:122-136`). Remaining refusals
(1.2) are written in that module with tests.

### 1.2 Refusals that stay or are added

- **R-C1, exposure ranking:** `API_REDIRECTION` naming `ranking.fits[name].diagnostics.nuisance_models()`
  and, when `keep_fits=False`, saying to refit with `keep_fits=True` (`KEEP_FITS_REFUSAL`).
- **R-C2, in-sample fits** of any family: learned members omitted, as A and B.
- **R-C3, a mediator-density weight:** none exists today (the mediator ratio is expressed through
  `h`, `_mediation_targeting.py:268-283`), so no refusal; a test pins that every division in the
  clever covariates is by `g`, `h` or `r`, so a future density weight fails it.
- **R-C4, a continuous-time longitudinal fit saved before the storage step:** the record lacks the
  censoring steps, so the cumulative member is omitted with "refit with this version"; the per-visit
  treatment members run from `treatment_rows`.
- **R-C5, few clusters, PSUs or matched sets:** below 40, omitted, as A. A replicate design with
  fewer design degrees of freedom than groups plus 10 merges groups to fit, else omits (2.6).
- **R-C6, a replicate design beside a sampling design:** already refused at fit time
  (`REPLICATES_REFUSAL`); nothing to add.

## 2. Theory

### 2.1 Mediation

- **`g`** (`MediationNuisance.oof.g`, out of fold, unclipped; clipped at use by
  `np.maximum(view.g, bound)`, `_mediation_targeting.py:262-263`): A's treatment member per arm on
  every row. The clever covariates divide by `g(a' | W)` and `g(a* | W)` (`:264-283`, `:588`).
- **`h`** (`oof.h`, `P(A = a | M, W)`, a classifier on `[mediators, covariates]`,
  `_mediation_nuisance.py:254-256`): `H_Y` divides by `h(a' | M, W)` on rows with `A = a'`. Under
  calibration of `h` as a score for `A` given `(M, W)`, `E[1{A = a}/h_a - 1 | h_a] = 0`: A's member
  with `h` as the score, on every row. The numerator `h(a* | M, W)` is unclipped at use and is not a
  divisor; it is not tested here.
- **`r`** (`P(Z = 1 | a, M, W)`, only with a binary intermediate `Z`): `H_Y` divides by
  `r(Z | a', M, W)` on rows with `A = a'`. Member per level `z` on the rows with `A = a'`, label
  `1{Z = z}`, score `r(z | a', M, W)`, as A's intermediate member. `q` is a numerator only.
- **Incremental fits.** `g_delta` is not stored; it is recomputed from the out-of-fold `g` by
  `_shifted` (`_mediation_targeting.py:709-715`), and the treatment factor is the tilt ratio
  `g_delta(A | W)/g(A | W)`, which is B 2.2's IPSI form with `Y = delta_A`. The test reads the
  initial out-of-fold `g`, not the targeted state, as A does. Where the clever covariate divides by
  `h` with numerator `g_delta` (`(g_delta/h) q/r`, `_b_column`, `:751-765`), the factor is
  `sum_a g_delta(a | W) 1{A = a}/h(a | M, W)`, whose conditional mean given `(M, W)` is 1 when `h`
  is correct: B 2.2's weighted arm member with `q_a = g_delta(a | W)`, which carries B's printed
  weight condition under calibration alone.
- **Family:** the members join the mediation calibration family of `nuisance_models()` (X130 Part
  D's `mediation_nuisance_report` plus its pseudo-regression slopes), counted label-free.
- **No bands.** A mediation fit's weights combine `g`, `h` and `r`, and `covariate_balance` refuses
  it for that reason before X132 is consulted. A balance table for mediation is a new diagnostic,
  not a band on an existing one; this part leaves it.

### 2.2 Continuous-time survival [derivation]

The weight is `1/max(pi(a | L) S_c(t- | a, L), floor)` (`survival/engine.py:2166-2180`), with `pi`
(`record.p1`) and `S_c` (`record.retention_before`, `(2, n, K)` on the grid) stored unbounded.

- **Treatment member** per arm on `p1` against `record.arm`: A's member, exact redraw.
- **The censoring factor as steps.** On the engine's grid `u_1 < ... < u_K`, the censoring
  retention is a product of one-step retentions `1 - lambda_k(a, L) = S_c(u_k | a, L)/S_c(u_{k-1} | a, L)`.
  A row at risk at `u_k` (observed time at least `u_k`, with the engine's convention that censoring
  at `u_k` comes after the exits, `censoring_before`, `survival/longitudinal.py:291-304`) has label
  `not censored at u_k` with fitted law `Bernoulli(1 - lambda_k)`. Under the fit's own assumption,
  censoring independent of the event given `(A, L)`, the step's label law given the observed
  history is that Bernoulli, so the steps are B 2.3's steps, and
  `1{C >= u}/S_c(u- | A, L) - 1` telescopes into their increments.
- **The cumulative member per arm:** the treatment step, then the censoring steps up to the last
  target time, with B 2.3's stratifier (`1/(pi S_c)` before the floor), moment, null-form variance
  (`M_{k-1}^2 lambda_k/(1 - lambda_k)` at a censoring step), and reference (independent-increment
  redraw or chi-square, decided by P0-C as P0-B decides for B). A flag says the censoring curve, the
  propensity, or the independent-censoring assumption fails where the weights are large; the reading
  says all three.
- **Relation to X131.** X131's censored PIT tests the censoring curve's calibration over the
  covariates on its own reading (`survival/_pit.py`); this member tests the inverse of the joint
  product where the weight is large. Different moments, different calls, separate families (B 2.6).

### 2.3 Bands for continuous-time `balance_over_time` [derivation]

The table (`balance_time.py:1052-1218`) has three kinds of row, all on baseline covariates:

- **Confounding** (`1/floor(pi)`): A 2.7's exact redraw of the arm from `p1`, unchanged.
- **Joint** (per horizon `h`, rows whose status at `h` is known, weight `1/floor(pi S_c)`) and
  **censoring** (known against all within an arm, weight `1/max(S_c, floor)`). An exact redraw would
  draw each row's censoring time, but a row censored before `min(T, h)` does not show `T`, so its
  redrawn status cannot be formed. The band uses A's normal reference with a variance derived here:
  linearize the Hajek SMD in the row weights; a row's weight perturbation from censoring is
  `-(1/pi) integral_0^{min(X, h)} dM_c(u)/S_c(u)`, a sum of B 2.3 increments, whose null variance is
  the predictable variation `sum_k M_{k-1}^2 lambda_k/(1 - lambda_k)` over the row's steps; the
  treatment part keeps A's null-form term. The centre is A's plug-in null mean with each label
  replaced by its fitted expectation. Every reading names it "normal (censoring martingale
  variance)". P0-C measures its size on oracle curves; if it fails the tolerance, the rows ship
  with empty bands and the measured reason.

### 2.4 Continuous-time longitudinal

- **Storage step (no estimator change).** `ContinuousLongitudinalRecord.treatment_rows` keeps each
  decision visit's out-of-fold `p1`, arm and window (`survival/longitudinal.py:140-170, 2037-2050`).
  The slot weight also divides by `S_c(u- )` on the pooled grid (`:377-393, 1083-1086`); the
  record gains the per-unit censoring step hazards on the grid that the weight was built from (or
  the retention matrix), written where the weight is computed, so the member reads the numbers the
  estimator used.
- **Members:** per decision visit, treatment per arm on the units at risk that followed the regime
  so far (B 2.1, with `cl_visit_models`' visit index, `_learner_families.py:1414`, and its
  minimum-rows omission); a cumulative member per regime over the decision steps and censoring
  steps in time order (B 2.3 with 2.2's censoring steps). Units are the clusters of the history test
  already (`cl_propensity_report`, `:1387`); the member's units are independent, so no cluster term
  is needed unless the data declare clusters above units.

### 2.5 Augmented trial

- **`g`** (`AdaptiveTMLEFit.treatment_probability`, pooled, cross-fitted, unbounded; bounded at use,
  `atmle.py:1763-1800`): the source covariate divides by `g(1 | W)` and `g(0 | W)`
  (`source_covariates`, `:1023-1050`): A's arm members on the pooled rows.
- **Missingness** (`missingness_raw`, `P(Delta = 1 | S, W, A)` at the row's own `(S, A)`; the
  correction divides by `g_delta`, `:966`, clipped to `[low, 1]`, `:1868`): A's response member.
- **Source mechanisms** `pi(W)` and `Pi(W, a)` enter as residuals `(S - Pi)` and through the
  working models (`:1188-1256`). The implementer lists every division in `atmle.py`'s targeting by a
  source probability; each one found gets A's member, and a test pins the list. If none, they stay
  with X130's slopes, and the reading says they are not inverse weights here.
- **`cv` form:** each evaluation row's nuisances come from pair fits on the other folds
  (`:2292-2320`); the stored raw arrays are those values, so the members read them. Working models
  do not enter the members.
- **Family:** X130 Part D's `atmle_nuisance_report` family, counted label-free.

### 2.6 Sampling and replicate-weight designs [derivation]

The point fit's propensity is fitted with the design weights (`estimators/_nuisance.py:2979-2987`),
and the clever covariate divides by `g` with no design weight (`fluctuation/submodel.py:468, 625`).
Under outcome-dependent sampling, the treatment given the covariates in the sample is not the
population's, so A's per-row null fails in the sample, and only the design-weighted population
moment `sum_i d_i (D_i/s_i - 1) 1{s_i in g}` has mean zero (`d_i` the design weight).

- **Two-phase, Poisson sampling with known or fitted `pi_i`:** with `S_i` the phase-two indicator,
  the moment is `sum_{cohort} (S_i/pi_i) x_i e_i`. Conditional on the cohort its sampling variance
  is `sum x_i^2 (1 - pi_i)/pi_i`, and the population variance under the null is
  `sum E[(1 - s)/s] e e^T`. Both have unbiased phase-two estimates:
  `V = sum_{S_i = 1} [ (1 - s_i)/(s_i pi_i) + x_i^2 (1 - pi_i)/pi_i^2 ] e_i e_i^T`. A fitted `pi`
  is treated as known, which is conservative for a Horvitz-Thompson sum with estimated
  probabilities fitted on the cohort; the docs say so. Stratified fixed-size phase two uses the
  per-stratum without-replacement factor in place of `1 - pi_i`, from the declared strata.
- **Case-control** (weights of van der Laan 2008, installed by `with_weights`): sampling is
  stratified on the outcome with fixed counts, so no per-row null variance exists. The variance is
  the stratified empirical sandwich of the weighted terms (per outcome stratum, with-replacement
  form), with matched sets as clusters in a matched design. A's prototype showed the empirical form
  over-rejects in small groups, so the floor is raised to an expected count of 40 per group for this
  reference, and P0-C measures the size; if it exceeds the tolerance, the case-control members ship
  as numbers only with that reason.
- **Replicate weights:** the moment vector is computed under the full weights and under each
  replicate column; `V` is the design's replicate variance (scale factors from
  `data/replicates.py`). The reference is `F` with the design's degrees of freedom `nu` (PSUs minus
  strata), `W (nu - G + 1)/(nu G) ~ F(G, nu - G + 1)`, the Hotelling form for a variance estimate
  on `nu` degrees of freedom; groups are merged until `G <= nu - 10`, else the member is omitted
  (R-C5). P0-C measures its size.
- **Bands:** A's normal reference (centre and linearized SE) with the same design variance in
  place of the null form. Exact redraws are not available on any design.

### 2.7 Effect modification, EP and exposure ranking

- A projection fit (`parameter_axis="effect_modification"`) is a point `TMLEResult` whose
  `nuisance.propensity` is A's; its members and bands are A's unchanged, and the refusal at
  `_weight_refusals.py:118-119` goes.
- An `EPMethod` curve (`EffectCurveResult`, `fitted_method="ep"`) divides by
  `g_bounded * missingness` from its `nuisance_fit` (`ep.py:1207-1226`), a projection TMLE. Its
  reading routes to that fit, as X130's `curve_route` does (`_learner_families.py:589`), and says
  so. This places the EP learner: covered through the fit whose weights it uses. The placement is
  clear-cut, so it is not relayed to Eric.
- Exposure ranking: R-C1.

## 3. Code

- `_weight_calibration.py`: family readers for mediation, continuous survival, continuous
  longitudinal, augmented trial and the projection and EP routes; the design variances (2.6) beside
  A's null form; reuse of B's ratio form and cumulative member.
- `_weight_refusals.py`: `_part_c` and the design gaps removed; R-C1 to R-C5.
- `survival/longitudinal.py`: the storage step of 2.4, with a test that the stored steps rebuild
  the slot weight.
- `sensitivity/balance_time.py`, `_balance_bands.py`, `balance.py`: continuous-time bands (2.3)
  and design bands (2.6).

## 4. Tests (fast tier)

1. Mediation: exact-law witnesses for `g`, `h` and `r` members; a mutation using the clipped `h`;
   the incremental tilt ratio and the `g_delta`-weighted `h` member's exact means; R-C3's pin of
   every division.
2. Continuous survival: the steps rebuild `retention_before`; the cumulative member's increments
   telescope to `1{C >= u}/S_c - 1` on an enumerated grid; a mutation that drops the censoring
   steps; the normal band's variance matches a Monte Carlo of the censoring draws on a fixed small
   law to a declared tolerance.
3. Continuous longitudinal: the stored steps rebuild the slot weight; per-visit members match
   `cl_visit_models`' rows.
4. ATMLE: the list of divisions; member rows and scores; `cv` form reads per-fold values.
5. Designs: two-phase `V` against a Monte Carlo over Poisson phase-two draws on a fixed cohort;
   case-control stratified variance on an enumerated design; replicate `V` against a hand-computed
   replicate variance; the `F` reference's degrees of freedom; mutations: unweighted moment on a
   two-phase sample (its mean is nonzero on an outcome-dependent design), the population term
   dropped from `V`.
6. Projection and EP routing; R-C1 to R-C5 texts.

## 5. Study `inverse-weight-calibration-families`

One registered study with cells per family, sized after pilot P0-C by A's rule (family-wise pass
probability averaged over the pilot posterior at least 0.95; primaries at least 1,000):

- mediation (static and incremental): size on oracle `g`, `h`, `r`; false alarm on correct
  cross-fitted GLMs; detection on an `h` that omits a mediator-covariate interaction;
- continuous survival: the cumulative member's size on oracle `pi` and `S_c` and detection on a
  censoring model that omits the treatment; the continuous-time bands' size (2.3);
- continuous longitudinal: per-visit and cumulative size on oracle and detection with a visit
  model that omits the last covariate;
- ATMLE: `g` and missingness size and detection;
- designs: two-phase Poisson and stratified, case-control (unmatched and matched), replicate
  (jackknife or bootstrap columns) size on oracle scores, and detection on a misspecified score;
  mutation controls: the unweighted moment and the dropped population term;
- the shared mutation `1/(1 - s)` at one member per family.

P0-C reads the same cells at small counts first, measures each new reference's tail at the family
level, times the fits, and decides the continuous-time band and the case-control reference (2.3,
2.6). Python property evidence; no comparator.

## 6. Docs

`validation-methods.md#inverse-weight-calibration` gains a section per family; the refusal table
row in `scope-and-refusals.md` drops the families now covered; the roadmap's X132 Part C paragraph;
the method-evidence page of the new study; release notes for every family whose calibration
family grows.

## 7. Order of work

Part C's code builds on Part B's branch (the ratio form and the cumulative member) and ships in
one PR after Part B's merges, or in two (families; designs) if review finds the change too large
for one review. Plan review first (Opus medium), then implementation, P0-C, declaration, study
design review, run, registration.

## 8. Open questions

1. **Case-control reference** (2.6): the stratified empirical sandwich at a floor of 40, else
   numbers only. Decided by P0-C's size.
2. **Continuous-time joint and censoring bands** (2.3): normal with the martingale variance, else
   empty with the reason. Decided by P0-C.
3. **Source mechanisms of ATMLE** (2.5): members only where the code divides by them.
4. **One PR or two** (7).
