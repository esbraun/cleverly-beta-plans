# X132 Part C plan review, C1

Reviewed: `rows/X132/plan-C.md` rev C1 (2026-12-04), against Part A (`plan.md` rev 13.3), Part B
(`plan-B.md`, only where Part C depends on its 2.2 ratio form and 2.3 cumulative member), the scope,
and cleverly-tmle `db62f9e780` (main). Probes are in `rows/X132/review-C1/` (`ties.py`,
`twophase.py`; numpy/scipy, each under a minute).

## Verdict: rework

The rework is targeted. Sections 1.2, 2.4, 2.5, 2.7, 3, 6 and 7 need only amendments. Sections 2.1
(mediation), 2.2 and 2.3 (continuous survival), 2.6 (designs) and 5 (study and pilot) need
rewriting before implementation. The main problems are these:

- The mediation members do not test the weight that `H_Y` divides by.
- The continuous-survival cumulative member needs grid-level censoring values that the record does
  not store. Storing them, or reading them per pair, costs O(n·M).
- The censoring-step risk set contradicts the engine's tie convention. Under the null this alone
  gives a near-certain finding (probe).
- A shipped family (`blip`) is missing.
- The test the plan writes for the two-phase variance accepts the mutant it is meant to catch
  (probe).
- The case-control reference that the plan chooses is one that Part A's own prototype already
  measured as over-rejecting.

The numbered findings follow. Each is graded major, minor or nit.

---

## Major

### M1. Mediation (2.1): the members test the pieces of `H_Y`, not the weight it divides by

**Problem.** The `b`-tilt clever covariate (`_Clever.y`, `_mediation_targeting.py:269-284`) is

`H_Y = 1{A = a'} · q(Z | a', W)/r(Z | a', M, W) · h(a* | M, W) / ( h(a' | M, W) · g(a* | W) )`.

Its weight is a ratio with two stochastic numerators, `q` and `h(a*)`. It divides by `g` at the
*other* arm `a*`, on rows with `A = a'`. The plan gives three members, and each one misreads part of
this weight:

- **`h`.** The plan reads an unweighted member `1{A = a}/h_a − 1` on every row and calls
  `h(a* | M, W)` "a numerator only … not tested here". Given `(M, W)`, the factor that `H_Y`
  carries is `c(M, W) · 1{A = a'}/h(a' | M, W)`, with `c = h(a* | M, W)/g(a* | W)`. This is exactly
  B 2.2's stochastic-policy shape, `q_a (1{A = a}/ĝ_a − 1)`, with `q_a = c`. The plan already uses
  that shape for the incremental `g_δ/h` column. The static column needs it too. The unweighted
  member weighs every residual equally. It is not grouped on the weight's size `c/h(a')`, so it
  reads `h`'s calibration where the `H_Y` weight is small as heavily as where it is large. That is
  the failure the row exists to fix (scope, "Why").
- **`r`.** The weight's factor is `q(Z | a', W)/r(Z | a', M, W)`, whose conditional mean given
  `(A = a', M, W)` is `Σ_z q(z) = 1`. This is again B 2.2's ratio form, with `q_z = q(z | a', W)`
  as the policy weight. The plan's member (label `1{Z = z}`, score `r`, unweighted, "`q` is a
  numerator only") is a correct calibration test of `r`, but it is not the identity of the weight.
- **`g(a*)`.** `H_Y` divides by `g(a* | W)` on rows with `A = a'`. Under correct `h` and `g`,
  `E[1{A = a'} h(a*)/(h(a') g(a*)) | W] = ∫ p(M | a*, W) dM = 1`. This needs `h` correct *and*
  compatible with `g`, that is `E[h(a* | M, W) | W] = g(a* | W)`. `h` and `g` are fitted
  separately (`_mediation_nuisance.py:252-256`, `g` on `W` and `h` on `[M, W]`), so this
  compatibility is a real failure mode. A's arm member at `a*`, read on rows labelled
  `1{A = a*}`, tests `g`'s calibration but not this product.

**Evidence.** `_mediation_targeting.py:276-284`. The module docstring (`:14-16`) writes `H_Y` with
`h(a*)/(g(a*) r h(a'))`, and the incremental `_b_column` (`:751-762`) is the plan's correctly
weighted case.

**Fix.** Write the static members in B 2.2's ratio form:

- the `h` member for block `(a', a*)`: arm `a'`, weight `c = h(a* | M, W)/g(a* | W)`, read
  unclipped. Group on `log(c/h(a'))`, the weight `H_Y` divides by (before `q/r`). The redraw of
  `A ~ h(· | M, W)` is exact for a fixed score.
- the `r` member per level: weight `q(z | a', W)`, read from the initial out-of-fold `q`, not the
  block's tilted `q̃_k` (say why: the tilted `q̃` has read the labels). Rows are `A = a'`. The redraw
  of `Z ~ r` is exact.
- state the compatibility condition `E[h(a* | M, W) | W] = g(a* | W)` as one that A's `g` member
  at `a*` reads only through `1{A = a*}` (which equals `h(a*)` in expectation when `h` is correct).
  Either add a member `x = h(a* | M, W)/g(a* | W) − 1`, grouped on `g(a*)` (no fitted law, so an
  empirical variance with Part A's floor caveats), or print the condition under "cannot show".

State B 2.2's weight condition under calibration-only for both weighted members, as the plan already
does for the incremental member. Add exact-law witnesses (section 4.1) where the unweighted `h`
member has mean zero and the weighted one does not.

### M2. Continuous survival (2.2, 2.3): the censoring steps are not in the record, and computing them is O(n·M)

**Problem.** 2.2 reads "`S_c` (`record.retention_before`, `(2, n, K)` on the grid) stored
unbounded" and builds the cumulative member from "the censoring steps on the engine's grid". But
`retention_before` is `(2, n, n_target_times)`, at the target times only (`engine.py:332-338`,
`:1795-1802`). The grid-level censoring jumps are computed per block inside the walk
(`_product`, `:2170-2177`, from `hazards.censoring_jumps`) and dropped. The record's
`censoring: HazardSelection` holds only the selected learner refitted on every row
(`cox.py:840-858`), not the out-of-fold fold models. So the member's steps cannot be formed from a
saved fit. The plan's storage table (1 and 2.4) gives a storage step to continuous *longitudinal*
only.

Storing the steps naively is not an option either. The grid is every observed time up to the last
target (`grid = np.unique(T[last >= T])`, `:1476`), so `M ≈ n`. Per-row grid arrays are O(n²)
memory, which is why the engine streams blocks under a memory model. The pair count of B 2.3's
member is about `n·M/2`: 5·10⁷ at `n = 10⁴`, and 5·10⁹ at `n = 10⁵`. At Part A's measured
5.5 ns per drawn indicator (A 2.3), one independent-increment redraw at `n = 10⁵` is about 27 s,
so `B = 2,000` is out of reach. Section 2.4's continuous-longitudinal storage step has the same
`(rows, M)` problem (`longitudinal.py:1083-1086`).

**Fix.** Add a storage step to 2.2 for continuous survival, and redesign both storage steps as
*streamed sufficient statistics* computed inside the walk, where the out-of-fold jumps exist:

- Groups. Form them on `log Ω` with edges fixed from a first pass, as the engine already makes two
  passes for its counts (`_counted`, `:2147-2163`). Use quantiles of `Ω` from a reservoir sample
  of pairs, or decile edges of `1/(π S_c)` at the target times.
- Per-row per-group sums. Store the moment contributions and the predictable-variation sums
  `Σ M_{k−1}² λ_k/(1 − λ_k)`, an `(n, G)` array. Within a maximal run of steps in one group, the
  increments telescope to `M_end − M_start`, so the sum is exact.
- Reference. That gives the chi-square reference on the null-form Wald. The independent-increment
  redraw needs per-pair draws. Either drop it for these families, or bound its cost with a work
  cap and fallback, as A 2.3 does. State the cost model and the cap.

The record then keeps `(n, G)` arrays, not `(n, M)` arrays. Section 4.2's "steps rebuild
`retention_before`" test then runs on the streamed values at the target times.

For the 2.3 bands, note that a record-only null variance exists. Given `(A, L, T)` under
independent censoring, `Var(K/S_c(τ⁻)) = (1 − S)/S` with `τ = min(T, h)`, and
`Σ_known K (1 − S)/S²` is its unbiased IPCW estimate from `retention_before` and
`retention_at_time`. Either use it, or read the streamed predictable variation. Say which, and have
P0-C compare them.

### M3. Continuous survival (2.2): the censoring-step risk set contradicts the engine's tie convention

**Problem.** 2.2 makes a row at risk for the censoring step at `u_k` when its "observed time [is]
at least `u_k`", with label "not censored at `u_k`". It cites `censoring_before`,
`survival/longitudinal.py:291-304`, which is the continuous-*longitudinal* module's helper. The
survival engine's convention is in its own docstring (`engine.py:14-16`): "an event and a censoring
at one time are ordered event first, and the censoring hazard leaves that event out of its risk
set." So a row with an event at `u_k` is not in the censoring risk set at `u_k`. Its weight uses
`S_c(u_k⁻)`, so that step is not a factor of its weight either. Under the plan's rule, every event
row adds a spurious `M_{k−1} λ_k/(1 − λ_k) > 0` at its own event time.

**Evidence.** `review-C1/ties.py`, a discrete grid of 8 times with an oracle event hazard of 0.15
and a censoring hazard of 0.10, `n = 2,000`, 2,000 data sets. The member total has mean −0.4
(sd 35.9) with the engine's risk set, and mean 161 (sd 37.7) with the plan's. That is a
per-data-set z of 4.3 under the null, so the plan's rule gives a finding almost surely.

**Fix.** Define the censoring step's rows from the engine's code: at risk at `u_k`, excluding
every row that exits (any cause) at `u_k`. The steps of a row's weight are `u_k < X_i` for an event
row, and `u_k ≤ C_i` for a censored row. For continuous longitudinal (2.4), derive the
corresponding rule from its own code, where an exit or a visit at `u_k` precedes censoring and a
visit opens a new segment with `weight[grid ≤ entry] = 0` (`:1086`). Add a tied-time witness and a
deliberate mutation to section 4.2 that puts event rows back into the risk set, and a study
mutation cell for it.

### M4. Continuous survival (2.2): the member cannot detect a failure of independent censoring, and the reading says it can

**Problem.** 2.2 says "A flag says the censoring curve, the propensity, or the
independent-censoring assumption fails … the reading says all three." The step's label law given
the *observed* history (at risk, `A`, `L`) is the crude censoring hazard. That is what a correct
censoring model estimates, with or without independent censoring. The increments are martingale
differences with respect to the observed filtration (events and censorings), so every `m_g` has
mean zero under a correct crude-hazard model whatever the dependence between `T` and `C`.
Independent censoring identifies the estimand. It is not testable from the observed data.

**Fix.** The reading names the censoring model and the propensity only. "Cannot show" gains: "a
correct censoring model satisfies this identity whether or not censoring is independent of the
event given the covariates; that assumption cannot be read from the data." Correct the derivation
sentence ("Under the fit's own assumption … the step's label law … is that Bernoulli"). The
Bernoulli law holds without the assumption. The assumption matters for the 2.3 bands' variance
(`K` given the latent `T`), so say it there.

### M5. Scope (1): the `blip` family is missing

**Problem.** `_weight_refusals.py:111-114` routes `mediation, continuous_survival,
continuous_longitudinal, augmented_trial, effect_modification (the EP learner), blip and
exposure_ranking` to `_part_c`, and Part A's refusal table lists `blip` for Part C. Plan C removes
`_part_c` and never mentions `blip` (`longitudinal/blip.py:1971`, a TMLE: the pooled working-model
TMLE of `msm` on node panels). After the change, a `BlipProjection` result would fall through to
the point-fit path. It is not a point fit.

**Fix.** Add a row. A blip result holds `node_fits`, which are longitudinal TMLE fits, so Part B's
members apply per node fit. Name them by node, as `blip_calibration_reports` does
(`_learner_families.py:1499-1510`). The pre-node retention weight `1/π̄_{t−1}` (`blip.py:1115`) is
fitted on the full panel, and X130 omits it (`BLIP_RETENTION_OMISSION`). Either give it the
in-sample omission with that reason, or add a storage step. Add the family, a refusal or omission
text, a test, and a study cell, or an explicit statement that Part B's cells cover it with the
reason.

### M6. Designs (2.6): the case-control reference that the plan chooses is already measured to over-reject; the replicate reference has no fallback; pilot tolerance is undefined

**Problem.** The case-control variance is "the stratified empirical sandwich … the floor is raised
to an expected count of 40 per group … P0-C measures the size". Part A's prototype (A 2.3) measured
the empirical form at 0.301, 0.158, 0.100 and **0.072** at the 0.05 level, at expected counts 5,
10, 20 and 40 per bin. So the chosen floor is known to over-reject by about 45% at 0.05, and by
more in the Bonferroni tail (0.0125-class) where the family reads it. The replicate variance is
also an empirical (design-based) variance of the same moments, with the same Neyman-type defect in
low-score groups, and the Hotelling `F` corrects only the variance estimate's degrees of freedom,
not the skewness. For replicates the plan gives no fallback ("P0-C measures its size"). Nowhere
does it state the tolerance, the level, or the draw count of the decision. A's P0 gated the 99%
upper bound of the member-level rate at 0.0125 (≤ 0.01875) with stated `R`.

**Fix.**

- State each decision as a gate in A's form: the member-level rate at the family's level, the 99%
  upper bound, `R`, and the law. Use the same for the two-phase `V`, the replicate `F`, the
  case-control reference and the 2.3 band.
- Give every design reference the fallback that A uses: numbers only, the measured rate printed,
  no finding.
- Measure a better candidate beside the sandwich. For case-control (and matched sets), a bootstrap-t
  of the Wald statistic, resampling rows within outcome strata (sets within the matched design),
  with the score and groups held fixed and centred at the observed moment. It is second-order
  accurate for the skewed low-score sums. For replicates, compare the `F` reference with a
  groups-merged-to-a-higher-floor variant.
- If nothing passes, ship case-control and replicate members as numbers only by design, rather than
  after a failed pilot.

### M7. Two-phase (2.6): fitted or tilted `π` treated as known is not the best choice, and the claim is unmeasured

**Problem.** The fit's design weight is `C · user / π*`, where `π*` is the sampling probability
*tilted* along `(1, G)/π_n` and all nuisances are refitted at that weight (`two_phase.py:1617-1680`).
It is not a declared or simply fitted `π`. The plan says "a fitted `π` is treated as known, which
is conservative". That holds asymptotically only when `π` is fitted by (an MLE-like) projection in
a correct model, and it is never checked: the study measures two-phase size "on oracle scores"
only. Even where it holds, it is the cheaper option, not the best one. Under outcome-dependent
sampling with small `π` (case-cohort non-cases), the known-`π` sampling term
`Σ x²(1 − π)/π` can dominate `V`. That costs power exactly where the design is used.

**Fix.** Use the augmented phase-two moment
`Σ_cohort [ (C/π) x e − (C/π − 1) Ĝ_x(V) ]`, with `Ĝ_x(V) = Ê[x e | V, C = 1]` cross-fitted on
phase-two rows. This is the estimator's own augmentation (`two_phase.py:15-20`) applied to the
member's moment. Its variance is the population null term plus the sampling term on the residual
`x e − Ĝ_x`. It keeps mean zero if `π` is correct, whether `π` is known or fitted, and recovers the
efficiency the tilt gives the estimate. Name `π*` and the user weights as `d_i`. Add study cells
with a fitted sampling model (size and detection), not only oracle `π`.

### M8. Tests (4.5): the two-phase Monte Carlo test accepts the mutant it should reject

**Problem.** Section 4.5 checks "two-phase `V` against a Monte Carlo over Poisson phase-two draws on
a fixed cohort", and lists "the population term dropped from `V`" as a mutation. On a fixed cohort
the Monte Carlo variance is the *conditional* sampling variance `Σ x²(1 − π)/π`. That is exactly
the mutant's expectation, while the correct `V` exceeds it by the population term.

**Evidence.** `review-C1/twophase.py` (an outcome-dependent law, `n = 4,000`):

- On one fixed cohort, the conditional variance is 135,018, the mutant's expectation is 135,018,
  and the correct `V`'s expectation is 164,321.
- Over cohort and phase-two draws (4,000), the variance is 164,378 against a mean `V` of 164,199.

So the plan's formula is right, and the plan's test fails it.

**Fix.** Use a Monte Carlo over cohort *and* phase two, and check the two terms separately: the
sampling term against the fixed-cohort conditional variance, and the total against the full
Monte Carlo. The mutant then fails the second check.

### M9. Refusals (1.2): R-C4 is compatibility code that CLAUDE.md forbids

**Problem.** R-C4 ("a continuous-time longitudinal fit saved before the storage step … refit with
this version") exists only for artifacts written by an older version. CLAUDE.md: "Do not write
migration code … or refusals that exist only to name a removed keyword"; "`cleverly.load()` …
emit[s] `VersionMismatchWarning` and load[s] the artifact as saved. That warning is the whole
cross-version contract." The existing `_cl_rows` message "refit it with this version"
(`_learner_families.py:1380-1383`) is a precedent the plan should not extend.

**Fix.** Delete R-C4, along with its test and its text. The storage step adds the field with no
default, and an old artifact fails as any old artifact does.

### M10. Study (5): the pilot decision rules are too vague to be sound, and controls are undefined for several families

**Problem.**

- P0-C "decides the continuous-time band and the case-control reference" against an unnamed
  tolerance (see M6). It also decides B's redraw-or-chi-square choice for the continuous-time
  cumulative member, which M2 makes infeasible at large `n` regardless.
- "The shared mutation `1/(1 − s)` at one member per family" is undefined for:
  - a censoring step (swap `S_c` for `1 − S_c`?);
  - a tilt member (`Y/s~`);
  - the weighted `h` member;
  - designs.
- The size cells are on oracle scores only for designs and bands, so the learned-fit false alarm
  of the two-phase (fitted `π*`), case-control and band references is never measured.

**Fix.** Write P0-C as Part A's P0 is written: per decision, the law, the level, `R`, the
statistic, the gate and the fallback. Define the mutation per member kind:

- a treatment arm: `1/(1 − s)`;
- a censoring step: label "censored", score `λ_k`;
- a tilt: `δ` and `1/δ` swapped;
- a weighted member: weight dropped.

Each mutation needs a nonzero witness in section 4. Add learned-fit size cells for every new
reference. Missing cells are in m7.

---

## Minor

### m1. 2.6 stratified fixed-size phase two: not a shipped design, and the stated factor is wrong

The estimator models phase two as independent (Poisson) sampling given `V`. "Sampling without
replacement is not covered by the sources" (`two_phase.py:24-25`), and declared strata are refused
with a sampling design (`data.has_strata` → `OPTION_REFUSAL`, `:1032`). The plan's "per-stratum
without-replacement factor in place of `1 − π_i`" is also not the without-replacement variance,
which centres on the stratum mean (`N_h²(1 − f_h) S_h²/n_h`). Remove the bullet, or say that no
such design ships.

### m2. 2.5 ATMLE: the `cv` description is reversed; settle the source mechanisms now; controls-only

- In `form="cv"`, evaluation rows use the ordinary V-fold out-of-fold values
  (`_unit(data, evaluation, _take(cross_fitted, evaluation), …)`, `atmle.py:2342-2350`), which are
  the stored raw arrays. The pair fits (`:2292-2320`) feed the *training* units. Those divide by
  their own `g` (`_fluctuated(train, …)` → `source_covariates`, `:2670-2673`) and `g_δ` (pseudo
  responses in `refit_unit`), and those values are not stored. State it that way. The members read
  the evaluation divisors, and the training-row divisors are not stored and not read.
- I listed every division in `atmle.py`. The estimator divides by `g`, by `1 − g` (`:1048-1049`),
  by `g_δ` (`:993`), and otherwise only by the scalar share `p` (`:1092`, `:1428`). There is no
  division by `π(W)` or `Π(W, a)`. Write that into the plan, keep the pinning test, and drop
  open question 3.
- With external controls only, `k1 = 0` (`:1049`), so no division by `g(1 | W)` occurs. The arm-1
  member is omitted, with that reason.

### m3. 2.1 incremental: the estimator divides by the *targeted* `g`, so "as A does" is the wrong justification

The incremental loop tilts `g` (`g_problem`, `:960-970`), and the estimates read `expit(state.g)`
(`:1170`). `g` is only shrink-bounded to `[0.0005, 0.9995]`; "`g` is not truncated" (`:650`). Part
A reads the initial score because the point clever covariate uses it. Here the divisor moves. Give
the actual reason: the tilted `g` solves `Σ(A − g*)·columns = 0` on all rows, so reading it would
shrink the member toward its null. The initial out-of-fold `g` is the label-free score, and the
two differ by the `O_p(n^{-1/2})` tilt. The reading names the tilt and the shrink bound.

### m4. R-C5 and 2.6: the PSU floor contradicts the replicate `F` reference; the replicate construction is underspecified

- R-C5 omits below 40 "clusters, PSUs or matched sets". Typical replicate designs have
  `ν = 15`-`60`, and the `F(G, ν − G + 1)` reference exists to serve them. Exempt replicate
  designs from the 40 floor, and keep only `G ≤ ν − 10`.
- State that the score and the groups are held fixed across replicate columns (no refit).
- State that the replicate variance *replaces* Part A's within-cluster term, rather than adding
  to it.
- State the centre (`mse` per type, `replicates.py:24-28`).

### m5. 2.3 bands: the floor and the centre

The joint and censoring weights are floored (`balance_time.py:1150-1170`). The linearized
perturbation is zero where the floor binds, and the variance should use the floored weight's
derivative, or it overstates. State it. State the band family (every banded row of the call, as
B 2.7).

### m6. Families unspecified

2.2 and 2.4 do not say which calibration family the continuous-survival and continuous-longitudinal
members join. The candidates are X130's families at `_learner_families.py:1085` and `:1375`. 2.1 and
2.5 say it for theirs. Add it.

### m7. Study (5) missing cells

- `blip` (M5).
- Mediation: detection for `r` and `g(a*)`/compatibility (M1), and the weighted `h` member's
  calibration-only weight condition.
- ATMLE: controls-only, `form="cv"`, and a missingness law.
- Continuous survival: tied times (M3), a band detection cell, and learned-fit band size.
- Continuous longitudinal: censoring-model detection, not only the visit treatment model.
- Two-phase: a fitted sampling model (M7).
- Replicates: BRR and Fay as well as the jackknife and bootstrap (they differ in `ν` and scale).
- EP: the missingness product `g · m` (`ep.py:1213-1218`).

### m8. Tests (4)

- 4.1: "a mutation using the clipped `h`" can fail only on a witness with `h < bound` rows. Say so.
- R-C3's pin of "every division by `g`, `h` or `r`" must account for `D_δ²` (`:1192`, `:1199`) and
  the `v` weight `1/g(a*)` (`:580-588`). List the allowed divisors.
- 4.3: add the tie-convention case of M3 for continuous longitudinal.

### m9. 2.7 EP

The EP weight is `1/(g_bounded · m)` at the EP's own `g_bounds` and `missingness_bound`
(`ep.py:1207-1218`). These can differ from the nuisance fit's. The routed reading's bound share
should use the EP's bounds, and say that the product `g · m` is the divisor.

### m10. Sources (0)

The `F` reference is the Korn and Graubard (1990) correction of a design-based Wald test. Read and
cite it, or cite the Hotelling argument in full. Section 0 says the survey texts were not read,
while 2.6 makes claims that depend on them (design degrees of freedom, Wishart behaviour of
replicate variances).

### m11. Docs (6)

Also list:

- `continuous-time-longitudinal.md`'s refusal table (the scope cites it);
- the mediation and `adaptive-tmle.md` technical references;
- the two-phase/case-control page;
- `blip-projections.md`.

The new study module joins `tests/tiers.py`, and any new module joins `tests/docs_map.py`
(CLAUDE.md).

---

## Nits

- n1. 2.2 cites `censoring_before` (`survival/longitudinal.py`) for the survival engine's
  convention. Cite `engine.py:14-16` and `:2170-2177`.
- n2. 2.5 "`missingness_raw` … clipped to `[low, 1]`, `:1868`": correct, but also note that `g` is
  clipped on both sides (`:1766`), and `1 − g` is a divisor.
- n3. R-C1: each kept fit's reading carries its own family, and the ranking's comparison across
  candidates is not corrected by it. One sentence in the docs.
- n4. 1 table, `continuous_survival` balance bands: `covariate_balance` forwards survival fits to
  `balance_over_time` (`balance.py:1224`, `:1247-1252`), so the bands cover both calls. Say so.

---

## Spot-check record (anchors confirmed)

- The `_weight_refusals.py` line numbers match.
- The `balance.py:1224-1229` mediation refusal matches.
- The `engine.py:2166-2180` division matches.
- The `TreatmentRows` and `_treatment_rows` anchors in `longitudinal.py` match.
- The `atmle.py` `source_covariates` and `g_δ` divisions match.
- The `ep.py:1207-1226` division matches.
- `submodel.py:468` and `:625` divide by `g · pi · pz` with no design weight.
- `_nuisance.py` fits the propensity with `data.weights`.
- `replicates.py` has `replicate_df`, which counts PSUs minus strata for JKn and bootstrap.
- `KEEP_FITS_REFUSAL` exists.

The plan's 2.6 two-phase variance formula is correct (unbiased over cohort and phase two, as
`twophase.py` shows). Its test is not (M8). Part B's 2.2 and 2.3 forms are used correctly where the
plan uses them. M1 asks for them in two more places.
