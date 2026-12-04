# X132 plan, Part C: the remaining families and designs

Rev C2, 2026-12-04. Reworks rev C1 after plan review C1 (`rows/X132/plan-review-C1.md`: verdict
rework; 10 major, 11 minor, 4 nits, all adopted; table at the end). Blip projections moved to Part
B (`plan-B.md` rev B2, 1.1 item 6).

Code anchors are at cleverly-tmle `db62f9e780` (main). Scope: `rows/X132/scope.md`, Part C. Base:
Part A (`rows/X132/plan.md` rev 13.3) and Part B (`rows/X132/plan-B.md` rev B2), whose ratio form
(B 2.2) and cumulative member (B 2.3) this part reuses. "As A" and "as B" mean that plan's section
governs.

## 0. Sources read

Part A's and Part B's sources, and this plan's derivations. Two results are stated with their
derivation instead of a citation:

- **The censoring steps (2.2)** are the counting-process form of B 2.3's cumulative member on the
  engine's grid. Each increment is a martingale difference for the observed filtration, so no
  independent-censoring assumption enters the member's null (M4).
- **The replicate reference (2.6)** is Hotelling's: if `m ~ N(0, Sigma)` and `nu V ~ Wishart(nu, Sigma)`
  independently, then `(nu - G + 1)/(nu G) m^T V^{-1} m ~ F(G, nu - G + 1)`. That a replicate
  variance is close to a scaled Wishart on the design's `nu` degrees of freedom is an assumption.
  The plan does not cite a survey text for it, because none was read (Korn and Graubard 1990 is the
  usual source). P0-C measures the reference's size, and the reading prints the assumption.

## 1. Scope: one decision per family

| family | members (weights the estimator divides by) | balance bands | decision |
| --- | --- | --- | --- |
| `mediation`, static | `g` per arm (A); `h` at arm `a'` weighted by `h(a*)/g(a*)`; `r` per level weighted by `q`; the `h`-`g` compatibility member (2.1) | none: `covariate_balance` refuses mediation for its own reason (`balance.py:1224-1229`) | covered |
| `mediation`, incremental | the tilt ratio `g_delta/g` (B 2.2); `h` weighted by `g_delta(a \| W)` (B 2.2); `r` as static (2.1) | none (same reason) | covered |
| `continuous_survival` | treatment `p1` per arm (A); a cumulative member per arm over the treatment step and the censoring steps, after a streamed storage step (2.2) | confounding rows: exact redraw (A 2.7); joint and censoring rows: normal band with the IPCW null variance (2.3); `covariate_balance` forwards survival fits to `balance_over_time` (`balance.py:1224, 1247-1252`), so both calls carry them | covered |
| `continuous_longitudinal` | per decision visit, treatment per arm (B 2.1); a cumulative member per regime over decision and censoring steps, after the same streamed storage step (2.4) | none: the family has no balance table | covered |
| `augmented_trial` (`ATMLE`) | `g` per arm, as `g` and `1 - g`; the missingness mechanism at the row's own `(S, A)` (2.5) | none: `refuse_augmented_trial` stays | covered |
| `effect_modification` projections and `EPMethod` curves | A's members on the projection fit, and on an EP curve's `nuisance_fit`, with EP's own bounds and the product `g m` (2.7) | the projection fit's `covariate_balance`, as A | covered |
| `exposure_ranking` | none on the ranking object | none | `API_REDIRECTION` to `ranking.fits[name]` (2.7) |
| two-phase samples | A's members with the augmented phase-two moment and its variance (2.6) | normal band with the same variance (2.6) | covered |
| case-control samples | A's members with a within-strata bootstrap-t or the stratified sandwich, gated (2.6) | normal band with the gated variance (2.6) | covered, or numbers only if no reference passes its gate |
| replicate-weight designs | A's members with the replicate variance and the `F` reference, gated (2.6) | normal band with the replicate variance | covered, or numbers only if the reference fails its gate |
| `blip` | moved to Part B (B 1.1 item 6) | Part B | Part B |

The shipped refusals this part removes are `_part_c` (`_weight_refusals.py:111-114, 156-160`), the
effect-modification branch (`:118-119`) and the design gaps (`:122-136`). Part B removes the blip
route.

### 1.2 Refusals and omissions

- **R-C1, exposure ranking:** `API_REDIRECTION` to `ranking.fits[name].diagnostics.nuisance_models()`.
  When `keep_fits=False`, it says to refit with `keep_fits=True` (`KEEP_FITS_REFUSAL`). The docs add
  that each kept fit's reading has its own family, and that the ranking's comparison across
  candidates is not corrected by it.
- **R-C2, in-sample fits** of any family: learned members are omitted, as A and B.
- **R-C3, divisions pinned:** a test lists every division in the mediation clever covariates and
  pins the allowed divisors: `g`, `h`, `r`, `g(a*)` in the `v` weight (`_mediation_targeting.py:580-588`),
  and `D_delta^2` (`:1192`, `:1199`). A future density weight fails it.
- **R-C4, ATMLE with external controls only:** `k1 = 0` (`atmle.py:1049`), so nothing divides by
  `g(1 | W)`. The arm-1 member is omitted, with that reason.
- **R-C5, few clusters or matched sets:** below 40, omitted, as A. Replicate designs are exempt from
  the 40 floor. They keep only `G <= nu - 10`, merging groups to fit, and otherwise omit (2.6).
- **R-C6, a replicate design beside a sampling design:** already refused at fit time
  (`REPLICATES_REFUSAL`); nothing to add.
- **R-C7, stratified fixed-size phase two:** no such design ships. The estimator models phase two
  as Poisson sampling given `V` (`two_phase.py:24-25`), and declared strata are refused with a
  sampling design (`:1032`). Nothing to add.
- **No refusal names an older artifact.** The storage steps add record fields with no default.
  An artifact saved before them loads with `VersionMismatchWarning`, and the field is missing as it
  is for any old artifact (CLAUDE.md, Compatibility).

## 2. Theory

### 2.1 Mediation [derivation]

The static `b`-tilt clever covariate (`_Clever.y`, `_mediation_targeting.py:269-284`; docstring
`:14-16`) is

`H_Y = 1{A = a'} q(Z | a', W)/r(Z | a', M, W) * h(a* | M, W)/( h(a' | M, W) g(a* | W) )`.

Each member reads a factor of this weight, in B 2.2's ratio form, from the unclipped out-of-fold
`MediationNuisance.oof` views (clipped at use, `:262-263`, `:277`; the bound is
`result.targeting.bound`).

- **`g`:** A's member per arm on every row. The clever covariates divide by `g(a' | W)` (`H_Z`,
  `:264-266`) and by `g(a* | W)` (`:588`).
- **`h` at arm `a'`, for each block `(a', a*)`:** given `(M, W)`, the factor is
  `c(M, W) 1{A = a'}/h(a' | M, W)` with `c = h(a* | M, W)/g(a* | W)`. This is B 2.2's weighted arm
  member with `q = c`. The label is `1{A = a'}`, the score is `h(a' | M, W)`, the weight is `c`, read
  unclipped, and the groups are on `log(c/h(a'))`, the size of the weight `H_Y` divides by before
  `q/r`. The redraw `A ~ h(. | M, W)` is exact for a fixed score. Under calibration alone it needs
  B 2.2's condition that `c` carries no information about `h - h_hat` given the groups, and the
  reading prints it.
- **`r` per level `z`:** the factor `q(z | a', W)/r(z | a', M, W)` has conditional mean 1 given
  `(A = a', M, W)` when `r` is correct. This is B 2.2's weighted form with weight `q(z | a', W)`, on
  the rows with `A = a'`. The weight is read from the initial out-of-fold `q`, not the block's
  tilted `q~_k`, because the tilted `q` has read the labels. The redraw `Z ~ r` is exact.
- **The `h`-`g` compatibility member:** `H_Y` divides by `g(a* | W)` on rows with `A = a'`. Under
  correct `h` and `g`, `E[1{A = a'} h(a*)/(h(a') g(a*)) | W] = 1` needs `E[h(a* | M, W) | W] = g(a* | W)`.
  `h` and `g` are fitted separately (`_mediation_nuisance.py:252-256`), so the two can disagree. The
  member is `x = h(a* | M, W)/g(a* | W) - 1`, in groups of `g(a*)`, on every row. It has no fitted
  law for `M` given `W`, so its reference is the chi-square on the empirical cluster sandwich. `x`
  is a continuous ratio, not a Bernoulli residual, so A 2.3's low-count defect (Neyman against
  Pearson) does not apply as such. Its size is gated in P0-C (5.2), with numbers only as the
  fallback.
- **Incremental fits.** The treatment factor is the tilt ratio `g_delta(A | W)/g(A | W)`, B 2.2's
  IPSI form with `Y = delta_A`. The `(g_delta/h) q/r` column (`_b_column`, `:751-765`) is B 2.2's
  weighted arm form, with weight `g_delta(a | W)` on `h`, and `r` is as above. The estimator divides
  by the targeted `g`: the loop tilts it (`g_problem`, `:960-970`; estimates read `expit(state.g)`,
  `:1170`), shrink-bounded to `[0.0005, 0.9995]` (`:650`). The member reads the initial out-of-fold
  `g` because the tilted `g` solves `sum (A - g*) columns = 0` on all rows. Reading it would shrink
  the member toward its null by construction. The two differ by the `O_p(n^{-1/2})` tilt, and the
  reading names the tilt and the shrink bound.
- **Family:** the members join the mediation calibration family of `nuisance_models()` (X130 Part
  D's `mediation_nuisance_report` with its pseudo-regression slopes), counted label-free.
- **No bands.** A mediation balance table would be a new diagnostic, and `covariate_balance` refuses
  mediation for its own reason.

### 2.2 Continuous-time survival [derivation]

**What the estimator divides by.** The weight is `1/max(pi(a | L) S_c(u- | a, L), floor)` on the
engine's grid (`_inverse` and `_product`, `survival/engine.py:2166-2177`). `S_c` is the cumulative
product of `1 - clip(censoring_jumps)`, computed per block inside the walk, and it is not kept. The
record stores `p1` (out of fold, unbounded, `:323-331`) and `retention_before` at the target times
only (`(2, n, n_targets)`, `:332-338`, `:1795-1802`). The grid is every observed time up to the last
target (`:1476`), so it has about `n` points.

**The tie convention.** An event and a censoring at one time are ordered event first, and the
censoring hazard leaves that event out of its risk set (`engine.py:14-16`; the engine shifts each
event below tied censoring times before fitting). A row's weight uses `S_c(u-)`, so the step at its
own event time is not a factor of its weight. The censoring steps of row `i` are therefore
`u_k < X_i` for an event row and `u_k <= C_i` for a censored row, with label "not censored at `u_k`"
and law `Bernoulli(1 - lambda_k(a, L))`. Review C1's probe (`review-C1/ties.py`) found that putting
event rows back into the risk set at their own time gives `z = 4.3` per data set under the null.
Section 4 carries that mutation.

**The null.** Given the observed history at `u_k` (at risk, `A`, `L`), the step's label law is the
crude censoring hazard, which a correct censoring model estimates whether or not censoring is
independent of the event. The increments are martingale differences for the observed filtration,
so every group moment has mean zero under a correct crude-hazard model and a correct propensity.
**A flag reads the censoring model or the propensity.** Independent censoring identifies the
estimand but cannot be read from these data, and "cannot show" says so.

**The cumulative member per arm:** the treatment step, then the censoring steps up to the last target
time. It uses B 2.3's moment, null-form variance (`M_{k-1}^2 lambda_k/(1 - lambda_k)` at a censoring
step) and stratifier `Omega` (here `1/(pi S_c)` before the floor).

**Storage step (streamed sufficient statistics).** Per-pair storage is `O(n M)`. That is about
`n^2/2` pairs: `5 * 10^7` at `n = 10^4` and `5 * 10^9` at `n = 10^5`. So the walk records, per row,
only what the member needs:

- **Group edges.** These are fixed before the walk from the deciles of `log(1/(pi S_c))` at the
  target times, with A's merge rule applied to the per-group expected counts that the walk returns.
  They depend on labels only through the `O(1/n)` edge effect that B 2.3 states.
- **Per row, per group** (an `(n, G)` array each): the moment contribution and the predictable
  variation `sum M_{k-1}^2 lambda_k/(1 - lambda_k)`. `Omega` rises along a row's censoring steps,
  because `S_c` falls, so a row passes through the groups in order. Within a run of steps in one
  group the increments telescope to `M_end - M_start`, so the moment is exact.
- **For the redraw, when `n M <= PAIR_CAP = 10^7`:** per pair, the step's `lambda_k`, `M_{k-1}` and
  its group, in `float32`/`int16`. That is about 100 MB at the cap, which is `n` near 4,500.

The record gains these as fields written where the weight is computed (`_weight`, `:2147-2163`). The
existing two-pass count (`_counted`) gives the edge pass. **The reference** is chosen by size:

- **At or below `PAIR_CAP`:** B's independent-increment redraw. Within a run, the drawn sum is
  `A_run - sum over zero draws of M_{k-1}/(1 - lambda_k)`. `A_run`, the run's
  `sum M_{k-1} lambda_k/(1 - lambda_k)`, is fixed. The zero draws are sampled exactly by skipping
  along the run's cumulative `-log(1 - lambda)`, so each draw costs `O(rows * runs * (1 + zeros))`
  rather than `O(pairs)`. `B = max(2000, 400 m)`, with A's work cap.
- **Above the cap:** the chi-square on the null-form Wald from the `(n, G)` sums. P0-C gates it at
  the family's level on a heavy-weight law (5.2). If it fails, readings above the cap print numbers
  only with the measured rate, as A's large-call S1N does.

**Family:** the members join X130 Part D's continuous-survival calibration family
(`cs_propensity_report`, `_learner_families.py:1085-1096`), counted label-free.

**Relation to X131.** X131's censored PIT tests the censoring curve's calibration over the
covariates on its own reading (`survival/_pit.py`). This member tests the inverse of the joint
product where the weight is large. They are different moments read in different calls, so the
families stay separate (B 2.6).

### 2.3 Bands for continuous-time `balance_over_time` [derivation]

The table (`balance_time.py:1052-1218`) has three kinds of row on baseline covariates:

- **Confounding** (`1/floor(pi)`): A 2.7's exact redraw of the arm from `p1`.
- **Joint** (per horizon `h`, the rows whose status at `h` is known, `K = 1{C >= min(T, h)}`, weight
  `1/floor(pi S_c(tau-))` with `tau = min(T, h)`).
- **Censoring** (known against all, within an arm, weight `1/max(S_c, floor)`).

An exact redraw is impossible for the last two, because a row censored before `tau` does not show
`T`. The band uses A's normal reference:

- **Centre:** the plug-in null mean, with `K` replaced by `S_c(tau-)` and the arm by `p1`.
- **SE:** the linearized Hajek SMD.
- **Variance:** the treatment part is A's null-form term. The censoring part uses the record-only
  null variance. Given `(A, L, T)` and independent censoring, `Var(K/S_c(tau-)) = (1 - S)/S`, and
  `sum_known K (1 - S)/S^2` estimates it without bias by IPCW, read from `retention_before` and
  `retention_at_time`. This variance needs independent censoring, unlike the member of 2.2, and the
  band's note says so.
- **Floor:** where the floor binds, the weight does not move with `K`, so those rows' linearized
  perturbation is zero and their censoring term is dropped. Keeping it would overstate the variance.

P0-C compares this variance with the streamed predictable variation of 2.2 and gates the band's
size (5.2). The fallback is empty bands with the measured reason. The family is every banded row of
the call, as B 2.7.

### 2.4 Continuous-time longitudinal

- **Storage step:** the streamed sufficient statistics of 2.2, written where the slot weight is
  computed (`survival/longitudinal.py:377-393, 1083-1086`), beside the existing `treatment_rows`
  (`:140-170, 2037-2050`).
- **Tie and segment rules:** an exit or a visit at `u_k` precedes censoring (`censoring_before`,
  `:291-304`). A visit opens a new segment with `weight[grid <= entry] = 0` (`:1086`). The censoring
  steps of a slot are the grid times in its segment that the slot's weight carries, read from that
  code. A tied-time witness pins them.
- **Members:** treatment per arm at each decision visit, on the units at risk that have followed the
  regime so far (B 2.1). These use `cl_visit_models`' visit index and minimum-rows omission
  (`_learner_families.py:1414`). There is also a cumulative member per regime, over the decision and
  censoring steps in time order, with 2.2's reference rule. Units are independent; a cluster term
  is added only when the data declare clusters above units.
- **Family:** X130 Part D's continuous-longitudinal family (`cl_propensity_report`, `:1375-1387`),
  counted label-free.

### 2.5 Augmented trial

- **Divisions.** Review C1 listed every division in `atmle.py`: by `g` and `1 - g`
  (`source_covariates`, `:1048-1049`), by `g_delta` (`:993`), and otherwise only by the scalar share
  `p` (`:1092`, `:1428`). Nothing divides by `pi(W)` or `Pi(W, a)`, so the source mechanisms get no
  member and stay with X130's slopes. A test pins this list.
- **`g`** (`treatment_probability`, pooled, cross-fitted, unbounded; clipped on both sides at use,
  `:1766`): A's arm members on the pooled rows. The arm-1 member is omitted with controls only
  (R-C4).
- **Missingness** (`missingness_raw` at the row's own `(S, A)`; `g_delta` clipped to `[low, 1]`,
  `:1868`): A's response member.
- **`cv` form.** Evaluation rows use the ordinary out-of-fold values (`atmle.py:2342-2350`), which
  are the stored raw arrays, so the members read them. The pair fits (`:2292-2320`) feed the training
  units, which divide by their own `g` and `g_delta` (`:2670-2673`, `refit_unit`). Those values are
  not stored and not read, and the reading says so.
- **Family:** X130 Part D's `atmle_nuisance_report` family, counted label-free.

### 2.6 Sampling and replicate-weight designs [derivation]

The point fit's propensity is fitted with the design weights (`estimators/_nuisance.py:2979-2987`).
The clever covariate divides by `g` with no design weight (`fluctuation/submodel.py:468, 625`).
Under outcome-dependent sampling, the treatment's law given the covariates in the sample is not the
population's. So A's per-row null fails in the sample, and only a design-weighted population moment
has mean zero. Write `d_i` for the fit's design weight and `x_i e_i` for A's per-row moment.

**Two-phase.** The design weight is `C * user/pi*`, where `pi*` is the sampling probability tilted
along `(1, G)/pi_n`, with every nuisance refitted at that weight (`two_phase.py:1617-1680`). The
member uses the augmented phase-two moment, the estimator's own augmentation (`:15-20`) applied to
the member:

`m = sum_cohort [ (C_i/pi*_i) x_i e_i - (C_i/pi*_i - 1) G_hat(V_i) ]`, with
`G_hat(V) = E_hat[x e | V, C = 1]`, cross-fitted on phase-two rows.

It has mean zero when `pi*` is correct, whether `pi` was declared or fitted, and it recovers the
efficiency of the tilt. Its variance has two terms:

- the population null term, `sum (C/pi*) (1 - s)/s e e^T`;
- the sampling term on the residual, `sum C (1 - pi*)/pi*^2 (x e - G_hat)(x e - G_hat)^T`.

Review C1's probe (`review-C1/twophase.py`) confirmed that the unaugmented form of this two-term
variance is unbiased over cohort and phase-two draws. P0-C measures the augmented form on a fitted
sampling model.

**Case-control** (weights of van der Laan 2008, installed by `with_weights`). Sampling is
stratified on the outcome with fixed counts, so no per-row null variance exists. A prototype
(A 2.3) measured the stratified empirical sandwich over-rejecting at an expected count of 40 per
group (0.072 at 0.05). Two candidates are measured in P0-C, and the first that passes its gate
ships:

- **(i)** a bootstrap-t of the Wald statistic. Rows are resampled within outcome strata (whole sets
  in a matched design), with the score and groups held fixed. Each replicate's statistic is centred
  at the observed moment and studentized by its own sandwich. This is second-order accurate for the
  skewed low-score sums.
- **(ii)** the stratified sandwich at a floor of 80.

If neither passes, case-control members ship as numbers only, with the measured rates.

**Replicate weights.** The moment vector is computed under the full weights and under each
replicate column, with the score and groups held fixed (no refit). `V` is the design's replicate
variance, with the centre and scale per type (`mse`, `data/replicates.py:24-28`). It replaces A's
within-cluster term; it is not added to it. The reference is `F(G, nu - G + 1)` on
`W (nu - G + 1)/(nu G)` (section 0), with `nu = replicate_df` (PSUs minus strata). Groups are merged
until `G <= nu - 10`. P0-C also measures a variant merged to a floor of 40. If neither passes,
replicate members are numbers only.

**Bands:** A's normal reference (centre and linearized SE) with the design variance in place of
the null form: the augmented two-term variance, the gated case-control variance, or the replicate
variance with `t(nu)` critical values. Exact redraws are not available on any design.

### 2.7 Effect modification, EP and exposure ranking

- **Projection fits** (`parameter_axis="effect_modification"`) are point `TMLEResult`s whose
  `nuisance.propensity` is A's, so A's members and bands apply unchanged. The refusal at
  `_weight_refusals.py:118-119` goes.
- **`EPMethod` curves** divide by `g_bounded * m` (`ep.py:1207-1226`), at EP's own `g_bounds` and
  `missingness_bound`, read from the curve's `nuisance_fit`. The reading routes to that fit, as
  X130's `curve_route` does (`_learner_families.py:589`). It names `g m` as the divisor, and the bound
  shares use EP's bounds. A missingness member runs when EP's `m` is not 1. This places the EP
  learner: covered through the fit whose weights it uses. The placement is clear-cut, so it is not
  relayed to Eric.
- **Exposure ranking:** R-C1.

## 3. Code

- `_weight_calibration.py`: family readers; the weighted mediation members and the compatibility
  member; the design references (augmented two-phase, case-control candidates, replicate `F`);
  the skip-sampling redraw for streamed runs; reuse of B's ratio form and cumulative member.
- `_weight_refusals.py`: `_part_c`, the effect-modification branch and the design gaps removed;
  R-C1, R-C4 and R-C5 added.
- `survival/engine.py` and `survival/longitudinal.py`: the streamed storage steps of 2.2 and 2.4,
  with a cost model in the docstring (memory `O(n G)`, plus `O(n M)` only below `PAIR_CAP`).
- `sensitivity/balance_time.py`, `_balance_bands.py`, `balance.py`: continuous-time bands (2.3) and
  design bands (2.6).
- The new study module joins `tests/tiers.py`. Any new source module joins `tests/docs_map.py`.

## 4. Tests (fast tier)

Every mutation control asserts an exact enumerated value or a Monte Carlo value with a declared
tolerance that differs from the shipped form's.

1. **Mediation.** Exact-law witnesses:
   - the unweighted `h` member has mean zero and the weighted one does not;
   - the `r` member with `q` weights has a nonzero mean where the unweighted one is zero;
   - the compatibility member has a nonzero mean when `E[h(a*) | W] != g(a*)` with each fitted
     separately;
   - the incremental tilt and `g_delta`-weighted `h`.
   The clipped-`h` mutation runs on a witness with rows below the bound. R-C3's list of divisors is
   pinned.
2. **Continuous survival.**
   - The streamed sums equal the per-pair sums on a small enumerated grid.
   - The streamed retention rebuilds `retention_before` at the target times.
   - A tied-time witness: the mutation that puts event rows back into the censoring risk set at their
     own time has an exact nonzero mean, against 0 for the shipped rule.
   - The skip sampler's draws match independent Bernoulli draws in law (chi-square goodness of fit
     on a fixed run).
   - Dropping the censoring steps changes the exact mean on a law with a miscalibrated censoring
     curve.
   - The band's IPCW variance matches a Monte Carlo over censoring draws given `(A, L, T)` on a
     fixed small law.
3. **Continuous longitudinal:** the streamed sums rebuild the slot weight; per-visit members match
   `cl_visit_models`' rows; the tie and segment witness of 2.4.
4. **ATMLE:** the list of divisions; member rows and scores; the `cv` form reads the stored
   evaluation values; the controls-only omission.
5. **Designs.**
   - Two-phase: Monte Carlo over cohort and phase two. The sampling term is checked against the
     fixed-cohort conditional variance, and the total against the full Monte Carlo. The mutant
     that drops the population term fails the second check (review C1's probe values: conditional
     135,018 against total 164,321).
   - The augmented moment keeps mean zero with a fitted `pi*` on an enumerated design. The
     unaugmented unweighted moment has a nonzero mean on an outcome-dependent design.
   - Case-control: the bootstrap-t's resampling respects strata and matched sets.
   - Replicate: `V` equals a hand-computed replicate variance for JKn, bootstrap, BRR and Fay; the
     `F` degrees of freedom.
6. **Routing and refusals:** projection and EP routing; R-C1, R-C4 and R-C5 texts.

**Mutations by member kind** (used in section 4 and in the study):

| member kind | mutation | nonzero witness |
| --- | --- | --- |
| treatment arm | `1/(1 - s)` | as A |
| censoring step | label "censored", score `lambda_k` | 4.2 |
| tilt | `delta` and `1/delta` swapped | 4.1 |
| weighted member | weight dropped | 4.1 |
| design moment | the unweighted moment; the population term dropped | 4.5 |

## 5. Study `inverse-weight-calibration-families`

### 5.1 Laws and cells

One registered study with cells per family, sized after P0-C by A's rule: the family-wise pass
probability, averaged over the pilot's Jeffreys posterior, is at least 0.95, and primaries have at
least 1,000 data sets.

- **Mediation (static and incremental):**
  - size on oracle `g`, `h`, `r`;
  - false alarm on correct cross-fitted GLMs;
  - detection with an `h` that omits a mediator-covariate interaction;
  - detection with an `r` that omits `M`;
  - compatibility detection with `g` fitted on a reduced `W`;
  - the weighted `h` member's rate under calibration alone, as information.
- **Continuous survival:**
  - size on oracle `pi` and `S_c`, with tied times present;
  - detection with a censoring model that omits the treatment;
  - band size on oracle scores and on a correct learned fit;
  - band detection on a misspecified propensity;
  - the tie mutation.
- **Continuous longitudinal:**
  - size on oracle;
  - detection with a visit treatment model that omits the last covariate;
  - detection with a censoring model that omits the treatment.
- **ATMLE:**
  - `g` and missingness size and detection;
  - the controls-only design;
  - `form="cv"`.
- **Designs:**
  - two-phase size and detection on oracle `pi` and on a fitted sampling model;
  - case-control, unmatched and matched, size and detection;
  - replicate (JKn, bootstrap, BRR, Fay) size and detection;
  - learned-fit size for every design reference;
  - band size per design.
- **EP:** size of the routed members, including the missingness product.
- **Mutation controls:** the table in section 4, one per family, each with its expected verdict.

### 5.2 Pilot P0-C (its own seed stream)

The gate is A's form. At level `alpha'`, a reference passes when the 99% upper Clopper-Pearson
bound of its member-level rejection rate is at most `1.5 alpha'` and the 99% lower bound is at least
`0.4 alpha'`. `alpha'` is `0.05/m` for the family size the declared laws produce, and also 0.05.
Each decision states its law, `n` and `R`:

| decision | law, `n` | `R` | pass | fallback |
| --- | --- | --- | --- | --- |
| compatibility member reference (2.1) | mediation oracle, 2,000 | 10,000 | gate | numbers only |
| continuous-survival chi-square above `PAIR_CAP` (2.2) | heavy-weight survival law (99th percentile of `1/(pi S_c)` over 50), 4,000 | 10,000 | gate | numbers only above the cap |
| continuous-time band variance (2.3) | survival oracle, 2,000 | 4,000 | gate at 0.05 and `alpha'` | empty bands with the reason |
| two-phase augmented reference (2.6) | outcome-dependent two-phase, fitted `pi`, 4,000 cohort | 10,000 | gate | numbers only |
| case-control candidates (i), (ii) (2.6) | unmatched and matched, 2,000 | 10,000 each | first that passes | numbers only |
| replicate `F`, floor-40 variant (2.6) | JKn with `nu = 30`, bootstrap with `nu = 60` | 10,000 | gate | numbers only |
| design bands (2.6) | each design's law | 4,000 | gate at 0.05 and `alpha'` | empty bands |

P0-C also times the storage steps and readings at `n` in {2,000, 10,000}, and records the share of
survival readings above `PAIR_CAP`.

## 6. Docs

- `validation-methods.md#inverse-weight-calibration`: a section per family.
- `scope-and-refusals.md`: the X132 row drops the families now covered.
- `continuous-time-longitudinal.md`'s refusal table.
- The mediation and `adaptive-tmle.md` technical references.
- The two-phase and case-control page.
- The roadmap's X132 Part C paragraph.
- The method-evidence page of the new study.
- Release notes for every family whose calibration family grows.

## 7. Order of work

Part C's code builds on Part B's branch (the ratio form and the cumulative member). It ships after
Part B merges, in two PRs: families (2.1-2.5, 2.7), then designs (2.6). The designs need their own
variance work and pilot cells. Plan review comes first (Opus medium), then implementation, P0-C,
the declaration, study design review, the run, and registration.

## 8. Open questions

None for Eric. The pilot's gates decide the references (5.2). The family question for Part B is on
Eric's card and applies here the same way.

## Remediation of plan review C1

| finding | where it went |
| --- | --- |
| M1 mediation weights | 2.1 rewritten: weighted `h` and `r`, the compatibility member; 4.1; 5.1 |
| M2 survival storage and cost | 2.2 streamed storage step, `PAIR_CAP`, skip-sampling redraw, chi-square above the cap gated; 2.4 the same |
| M3 tie convention | 2.2 tie rule from `engine.py:14-16`; 2.4 its rule; 4.2 and 4.3 witnesses; 5.1 tie mutation |
| M4 independent censoring | 2.2 null and "cannot show"; 2.3 band says it needs the assumption |
| M5 blip | moved to Part B (B 1.1 item 6) |
| M6 case-control and replicate references | 2.6 candidates with gates and fallbacks; 5.2 |
| M7 two-phase | 2.6 augmented moment with `pi*`; fitted-`pi` cells |
| M8 two-phase test | 4.5 Monte Carlo over cohort and phase two, two checks |
| M9 R-C4 compatibility refusal | deleted; 1.2 last item |
| M10 pilot rules and mutations | 5.2 table with gates and fallbacks; mutation table in section 4; learned-fit cells |
| m1 stratified fixed-size | R-C7 |
| m2 ATMLE | 2.5 divisions listed, `cv` corrected, controls-only R-C4 |
| m3 incremental targeted `g` | 2.1 incremental reason |
| m4 PSU floor and replicate construction | R-C5; 2.6 replicate paragraph |
| m5 band floor and family | 2.3 |
| m6 families | 2.2, 2.4 |
| m7 missing cells | 5.1 |
| m8 tests | 4.1, R-C3, 4.3 |
| m9 EP bounds | 2.7 |
| m10 sources | section 0, the Hotelling argument stated with its assumption |
| m11 docs | section 6, section 3 |
| nits | engine citation (2.2); clips on `g` (2.5); R-C1 docs sentence; bands across both calls (section 1) |
