# X132 plan, Part C: the remaining families and designs

Rev C7, 2026-12-06. Final for implementation; blip projections are Part B's (`plan-B.md`, 1.1 item 6).

Code anchors are at cleverly-tmle `db62f9e780` (main). Scope: `rows/X132/scope.md`, Part C. Base:
Part A (`rows/X132/plan.md` rev 13.3) and Part B (`rows/X132/plan-B.md` rev B4), whose ratio form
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
- **Blocks.** The static fit runs blocks `(1, 1)`, `(1, 0)` and `(0, 0)` (`mediation.py:955`). In
  `_Clever.y` the `h` factor is `view.h[:, control]/h_clipped[rows, index]` (`:280-284`), exactly 1
  when `a' = a*`. So the `h` and compatibility members run only on blocks with `a' != a*`; on the
  equal-arm blocks `H_Y` divides by `g(a')` and `r` only, which A's `g` member and the `r` member
  read. Without a binary intermediate (`has_z = False`) there is no `q/r` factor and no `r` member.
- **`h` at arm `a'`, on blocks with `a' != a*`:** given `(M, W)`, the factor is
  `c(M, W) 1{A = a'}/h(a' | M, W)` with `c = h(a* | M, W)/g(a* | W)`. This is B 2.2's weighted arm
  member with `q = c`. The label is `1{A = a'}`, the score is `h(a' | M, W)`, the weight is `c`, read
  unclipped, and the groups are on `log(c/h(a'))`, the size of the weight `H_Y` divides by before
  `q/r`. The redraw `A ~ h(. | M, W)` is exact for a fixed score. Under calibration alone it needs
  B 2.2's condition that `c` carries no information about `h - h_hat` given the groups, and the
  reading prints it.
- **`r` per level `z`:** the factor `q(z | a', W)/r(z | a', M, W)` has conditional mean 1 given
  `(A = a', M, W)` when `r` is correct. This is B 2.2's weighted form with weight `q(z | a', W)`, on
  the rows with `A = a'`, in groups of `log(q/r)`, the size of the factor. The weight is read from
  the initial out-of-fold `q`, not the block's tilted `q~_k`, because the tilted `q` has read the
  labels. The redraw `Z ~ r` is exact.
- **The `h`-`g` compatibility member, on blocks with `a' != a*`:** `H_Y` divides by `g(a* | W)` on
  rows with `A = a'`. Under correct `h` and `g`, `E[1{A = a'} h(a*)/(h(a') g(a*)) | W] = 1` needs
  `E[h(a* | M, W) | W] = g(a* | W)`. `h` and `g` are fitted separately
  (`_mediation_nuisance.py:252-256`), so the two can disagree. The member is
  `x = h(a* | M, W)/g(a* | W) - 1`, in groups of `g(a*)`, on every row. It has no fitted law for `M`
  given `W`, so its reference is the chi-square on the empirical cluster sandwich. `x` is a
  continuous ratio, not a Bernoulli residual, so A 2.3's low-count defect (Neyman against Pearson)
  does not apply as such. Its size is gated in P0-C (5.2), with numbers only as the fallback.
- **Incremental fits.** The treatment factor is the tilt ratio `g_delta(A | W)/g(A | W)`, B 2.2's
  IPSI form with `Y = delta_A`. The `(g_delta/h) q/r` column (`_b_column`, `:751-765`) is B 2.2's
  weighted arm form, with weight `g_delta(a | W)` on `h`, computed from the initial out-of-fold `g`
  that the tilt member reads (`_b_column` computes it from the targeted `g1`), and `r` is as above. The estimator divides
  by the targeted `g`: the loop tilts it (`g_problem`, `:960-970`; estimates read `expit(state.g)`,
  `:1170`), shrink-bounded to `[0.0005, 0.9995]` (`:650`). The member reads the initial out-of-fold
  `g` because the tilted `g` solves `sum (A - g*) columns = 0` on all rows. Reading it would shrink
  the member toward its null by construction. The two differ by the `O_p(n^{-1/2})` tilt, and the
  reading names the tilt and the shrink bound.
- **Family:** the members join the calibration check's family (X130 Part D: the pseudo-regression
  slopes that `diagnostics.learners()` tests), counted label-free. `inverse_weight_calibration(result)`
  and that check read them; the `nuisance_models()` report carries no reading and points to both.
- **No bands.** A mediation balance table would be a new diagnostic, and `covariate_balance` refuses
  mediation for its own reason.

### 2.2 Continuous-time survival [derivation]

**What the estimator divides by.** The weight is `1/max(pi(a | L) S_c(u- | a, L), floor)` on the
engine's grid (`_inverse` and `_product`, `survival/engine.py:2166-2177`). `S_c` is the cumulative
product of `1 - clip(censoring_jumps)`, computed per block both in the engine's first pass over the
blocks (`:1690-1805`, which writes the record's censoring readers) and again in the walk; the
grid-level values are not kept. The
record stores `p1` (out of fold, unbounded, `:323-331`) and `retention_before` at the target times
only (`(2, n, n_targets)`, `:332-338`, `:1795-1802`). The grid is every observed time up to the last
target (`:1476`), so it has about `n` points.

**The tie convention.** An event and a censoring at one time are ordered event first, and the
censoring hazard leaves that event out of its risk set (`engine.py:14-16`; the engine shifts each
event below tied censoring times before fitting). A row's weight uses `S_c(u-)`, so the step at its
own event time is not a factor of its weight. The censoring steps of row `i` are therefore
`u_k < X_i` for an event row and `u_k <= C_i` for a censored row (both also `u_k` strictly
before the last target time), with label "not censored at `u_k`"
and law `Bernoulli(1 - lambda_k(a, L))`. Review C1's probe (`review-C1/ties.py`) found that putting
event rows back into the risk set at their own time gives `z = 4.3` per data set under the null.
Section 4 carries that mutation.

**The null.** Given the observed history at `u_k` (at risk, `A`, `L`), the step's label law is the
crude censoring hazard, which a correct censoring model estimates whether or not censoring is
independent of the event. The increments are martingale differences for the observed filtration,
so every group moment has mean zero under a correct crude-hazard model and a correct propensity.
**A flag reads the censoring model or the propensity.** Independent censoring identifies the
estimand but cannot be read from these data, and "cannot show" says so.

**The cumulative member per arm:** the treatment step, then the censoring steps strictly before the
last target time (study review P0-C-2, B1). A weight at a target time `t` divides by `S_c(t^-)`, so
a step at or after the last target time enters no weight; an administrative end of follow-up
there has a hazard near one and would decide the member by a step it never tests. It uses B 2.3's moment, null-form variance (`M_{k-1}^2 lambda_k/(1 - lambda_k)` at a censoring
step) and stratifier `Omega` (here `1/(pi S_c)` before the floor).

**Storage step (streamed sufficient statistics).** Per-pair storage is `O(n M)`. That is about
`n^2/2` pairs: `5 * 10^7` at `n = 10^4` and `5 * 10^9` at `n = 10^5`. So the engine records, per row,
only what the member needs, in two loops over the blocks:

- **First pass** (the existing one, `:1690-1805`): beside the censoring readers it already writes,
  it collects the pairs' `log Omega` values into a reservoir sample from which the equal-count group
  edges are taken, as B 2.3's edges over pairs, with A's merge rule applied to the expected counts
  of the second pass. The edges depend on labels only through B 2.3's `O(1/n)` edge effect.
- **Second loop over the blocks** (a new loop after the first pass, before the walk): per row, per
  group, an `(n, G)` array each of the moment contribution and the predictable variation
  `sum M_{k-1}^2 lambda_k/(1 - lambda_k)`, and an `(n, G, 2)` array of the entry and exit `Omega` of
  the row's run in each group. `Omega` rises along a row's censoring steps, because `S_c` falls, so
  a row passes through the groups in order, and within a run the increments telescope to
  `M_end - M_start`, so the moment is exact.
- **Per-pair values for the exact redraw**, when the pair count is at most `PAIR_CAP = 10^7`
  pairs: one `float64` per pair, the pair's `Omega_k` (`lambda_k` and `M_{k-1}` follow from
  consecutive `Omega`, and the group from `Omega`). That is 80 MB at the cap, about `n = 4,470`,
  counted in the engine's memory model (`check_max_memory_bytes`).
- **A step with `lambda_k = 1`** (`censoring_jumps` clipped to `[0, 1]`): a row at risk that is
  not censored there is a finding with `p = 0` and the row count, as A's rows at a score of 0 or 1;
  the pair is removed from the Wald and counted.
- **Why a censored row's last step is in the member** (when `C_i` is before the last target time;
  a row censored at or after it has no step there): the step at `C_i` is not a factor of its
  weight, but it is in the censoring hazard's risk set and carries the zero label, which is what
  the increments test.

**The reference** is chosen by size:

- **At or below `PAIR_CAP`:** B's independent-increment redraw. Within a run, the drawn sum is
  `A_run - sum over zero draws of Omega_k`, with `A_run = Omega_end - M_start` fixed. The zero
  draws are sampled exactly by skipping along the run's cumulative `-log(1 - lambda)`, which equals
  `log(Omega_k/Omega_start)` (review C2's `skip.py`: KS `p = 0.97` against direct draws). Each draw
  costs `O(rows * runs + zeros * log M)`, vectorized over rows. `B = max(2000, 400 m)`, with A's
  work cap.
- **Above the cap, first candidate:** the endpoint redraw. In the continuous-time limit the zero
  draws of a run are a unit-rate Poisson process in `log Omega` over `[Omega_enter, Omega_exit]`,
  each contributing `Omega` at its point, so a draw needs only the `(n, G, 2)` endpoints. Review C2
  (`endpoints.py`) found its variance ratio to the exact redraw 0.995 and 1.006 with steps of
  hazard at most 0.002 and 0.03, and 1.085 at 0.25. P0-C gates it on the heavy-weight law, with the
  maximum step hazard recorded.
- **Above the cap, second candidate:** the chi-square on the null-form Wald from the `(n, G)` sums,
  if the endpoint redraw fails its gate. If both fail, readings above the cap print numbers only
  with the measured rate, as A's large-call S1N does. P0-C forces this path by patching the cap,
  as A's S1N cells did.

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

- **Centre:** the plug-in null mean, with each arm indicator replaced by `p1` and each weighted
  known indicator `K w` replaced by its received-arm conditional mean, written in IPCW form over
  the known rows (reweighted by `K/S`), so it needs no unobserved `T`. Off the floor `K w` has
  conditional mean `1/pi` and the terms cancel as in A; on the floor they do not, and the IPCW form
  carries them.
- **SE:** the linearized Hajek SMD.
- **Variance:** the treatment part is A's null-form term, in the same IPCW form on floored rows.
  The censoring part is `sum_known K w^2 (1 - S) X^2`, with `w` the row's floored weight and `X` its
  linearized coefficient: given `(A, L, T)` and independent censoring the row's censoring variance
  is `w^2 S (1 - S) X^2`, and this is its unbiased IPCW estimate for any floor (review C2's
  `band_floor.py`: ratio 1.007 to the Monte Carlo variance, against 0.81 when floored rows are
  dropped). It is read from `retention_before` and `retention_at_time`. This variance needs
  independent censoring, unlike the member of 2.2, and the band's note says so.
- **Floored share:** the note prints the share of known rows on the floor. Above 5% the band is
  empty with "the floor binds on x% of the known rows, where the band's centre rests on the IPCW
  form only"; P0-C's band row measures size with the floor binding near that share.

P0-C compares this variance with the streamed predictable variation of 2.2 and gates the band's
size in the family-wise form (5.2). The fallback is empty bands with the measured reason. The
family is B 2.7's: the score-eligible rows after the `e_min` rule. The floored-share rule is
decided from the scores and the retention, never the labels; a row whose band is empty under it
stays out of the family, as a small-stratum row does.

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
  censoring steps in time order (the censoring steps strictly before the last target time, as
  2.2), with 2.2's reference rule. Units are independent; a cluster term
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

**Two-phase.** The design weight is `d = C * user/pi*`, where `pi*` is the sampling probability tilted
along `(1, G)/pi_n`, with every nuisance refitted at that weight (`two_phase.py:1617-1680`). The
member uses the augmented phase-two moment, the estimator's own augmentation (`:15-20`) applied to
the member:

`m = sum_cohort user_i [ (C_i/pi*_i) x_i e_i - (C_i/pi*_i - 1) G_hat(V_i) ]`, with
`G_hat(V) = E_hat[x e | V, C = 1]`, cross-fitted on phase-two rows, so that `d = C user/pi*`
multiplies `x e`. Test 4.5's expected values are computed under this form.

It has mean zero when `pi*` is correct, whether `pi` was declared or fitted, and it recovers the
efficiency of the tilt. Its variance has two terms:

- the population null term, `sum (C/pi*) user^2 (1 - s)/s e e^T`;
- the sampling term on the residual, `sum C user^2 (1 - pi*)/pi*^2 (x e - G_hat)(x e - G_hat)^T`.

Given the cohort, `E[m | cohort] = sum user x e`, so the cohort term is the null form, and
`Var(m | cohort) = sum user^2 (1 - pi)/pi (x e - G)^2`, whose IPW estimate is the sampling term.
With a fitted or tilted `pi*` and a consistent `G_hat`, estimating `pi` does not change the
first-order variance; with an inconsistent `G_hat` the formula is conservative. P0-C measures the
augmented form on a fitted sampling model.

**Case-control** (weights of van der Laan 2008, installed by `with_weights`). Sampling is
stratified on the outcome with fixed counts, so no per-row null variance exists. A prototype
(A 2.3) measured the stratified empirical sandwich over-rejecting at an expected count of 40 per
group (0.072 at 0.05). Two candidates are measured in P0-C, and the first that passes its gate
ships:

- **(i)** a bootstrap-t of the Wald statistic. Rows are resampled within outcome strata (whole sets
  in a matched design), with the score and groups held fixed. Each replicate's statistic is centred
  at the observed moment and studentized by its own sandwich. This is second-order accurate for the
  skewed low-score sums. Where the prevalence `q0` is estimated in an independent sample (design I),
  each replicate draws `q0*` from its sampling law, as the estimator's appendix variance term does
  (`two_phase.py:31-33`). A replicate whose sandwich is singular counts in the tail, as A counts
  empty-arm draws.
- **(ii)** the stratified sandwich at a floor of 80.

If neither passes, case-control members ship as numbers only, with the measured rates.

**Replicate weights.** The moment vector is computed under the full weights and under each
replicate column, with the score and groups held fixed (no refit). `V` is the design's replicate
variance, with the centre and scale per type (`mse`, `data/replicates.py:24-28`). It replaces A's
whole variance, the null-form term and the cluster term both. The reference is `F(G, nu - G + 1)`
on `W (nu - G + 1)/(nu G)` (section 0), with `nu = replicate_df` per type (`replicates.py:873-889`):
rank minus 1 for BRR and Fay, groups minus 1 for JK1, groups minus strata for JKn and the
bootstrap. Groups are merged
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
   - the incremental tilt and `g_delta`-weighted `h`, with exact values on a miscalibrated law;
   - the compatibility member's arm: reading `g(a')` for `g(a*)` has a stated nonzero mean on an
     incompatible law;
   - the `h` and compatibility members are absent on the equal-arm blocks.
   The clipped-`h` mutation runs on a witness with rows below the bound. R-C3's list of divisors is
   pinned.
2. **Continuous survival.**
   - The streamed sums equal the per-pair sums on a small enumerated grid.
   - The streamed retention rebuilds `retention_before` at the target times.
   - A tied-time witness: the mutation that puts event rows back into the censoring risk set at their
     own time has an exact nonzero mean, against 0 for the shipped rule.
   - The skip sampler's draws match independent Bernoulli draws in law (chi-square goodness of fit
     on a fixed run); the endpoint redraw matches the exact redraw's variance within a stated
     tolerance on a run with small step hazards.
   - The censoring-step mutation (label "not censored", score `lambda_k`, so `rho = Y/lambda` with
     mean `(1 - lambda)/lambda`) has an exact nonzero mean on an enumerated grid at the truth.
   - The band's IPCW variance matches a Monte Carlo over censoring draws given `(A, L, T)` on a
     fixed small law that includes floored rows; dropping the floored rows' term fails it.
3. **Continuous longitudinal:** the streamed sums rebuild the slot weight; per-visit members match
   `cl_visit_models`' rows; the tie and segment witness of 2.4.
4. **ATMLE:** the list of divisions; member rows and scores; the `cv` form reads the stored
   evaluation values; the controls-only omission.
5. **Designs.**
   - Two-phase: with a fixed `G` (oracle, or fitted once outside the loop), a Monte Carlo over
     cohort and phase two. The sampling term is checked against the fixed-cohort conditional
     variance, and the total against the full Monte Carlo, with the expected values computed for
     the augmented form in the test; the mutant that drops the population term fails the second
     check.
   - Augmentation witness: an enumerated design with a wrong `pi` and the true
     `G(V) = E[x e | V, C = 1]`: the shipped sign has mean zero, and the flipped sign and the dropped
     `G` term have stated nonzero means. The unaugmented unweighted moment has a nonzero mean on an
     outcome-dependent design.
   - Case-control: the bootstrap-t's resampling respects strata and matched sets.
   - Replicate: `V` equals a hand-computed replicate variance for JKn, bootstrap, BRR and Fay; the
     `F` degrees of freedom.
6. **Routing and refusals:** projection and EP routing; R-C1, R-C4 and R-C5 texts.

**Mutations by member kind** (used in section 4 and in the study):

| member kind | mutation (nonzero at the truth unless stated) | witness |
| --- | --- | --- |
| treatment arm | `1/(1 - s)` | as A |
| censoring step | label "not censored", score `lambda_k` (`rho = Y/lambda`) | 4.2 |
| censoring risk set | event rows back in the risk set at their own time | 4.2 tie witness |
| tilt | `delta` swapped for `1/delta` in `s~` only | 4.1 |
| weighted member | weight dropped (mean zero at the truth: exact values on a miscalibrated law, and the study cell gates the difference, as B 5.3) | 4.1 |
| compatibility arm | `g(a')` for `g(a*)` (exact value on an incompatible law) | 4.1 |
| design moment | the unweighted moment; the augmentation's sign flipped; the population term dropped | 4.5 |

Every mutation in the study mutates the observed statistic only, with the reference unchanged
(B 5.3's seam controls).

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
  - size on oracle `pi` and `S_c`, with tied times present, and on a correct cross-fitted fit;
  - detection with a censoring model that omits the treatment;
  - band size on oracle scores and on a correct learned fit;
  - band detection on a misspecified propensity;
  - the tie mutation.
- **Continuous longitudinal:**
  - size on oracle and on a correct cross-fitted fit;
  - detection with a visit treatment model that omits the last covariate;
  - detection with a censoring model that omits the treatment.
- **ATMLE:**
  - `g` and missingness size on oracle and on a correct cross-fitted fit, and detection;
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

**Gates.** A per-member gate at `0.05/m` is unattainable at a resolvable count for these family
sizes (review C2: at `R = 10,000` an exact reference passes with probability 0.30 at `m = 20`), so
gated and recorded rates are separate, as in B 5.2:

- **Family-wise gate** (A's B2 form): the rate of data sets with any finding in the family,
  on oracle scores, 99% upper Clopper-Pearson bound at most 0.075 at nominal 0.05. The counting
  unit is the data set.
- **Reference gate** for each new reference: its single member's rate at 0.0125 (A's P0-d form:
  upper bound at most `1.5 * 0.0125`, lower at least `0.4 * 0.0125`), at `R = 10,000`, where an
  exact reference passes with probability 0.997.
- **Tail gate for the approximate references** (the above-cap endpoint redraw and chi-square of
  2.2, which run B 2.3's cumulative member): their rate at `alpha' = 0.05/m` for the declared
  survival family's `m`, with `R = 2000 m`, as B 5.2 (ii); an exact reference passes with
  probability 0.982. Review B2 measured the chi-square at 0.91 times nominal at 0.0125 but 1.76
  times at 0.0025, so a 0.0125 gate alone would pass it. Single-member references with exact or
  Bernoulli redraws keep the 0.0125 gate.
- **Recorded, ungated:** each member's rate at `0.05/m`, and the bands' per-row rates.
- **Band kinds** (study review P0-C, B1): the band family holds about 30 rows (3 confounding, 9
  joint, 18 censoring), so a per-kind gate at 0.075 would pass a joint kind at four times its
  share. Each of the joint and censoring kinds is gated at `1.5 x 0.05 k/m` (`k` its tested rows,
  `m` the family, per key); the confounding rows (Part A's exact redraw) have no candidate gate.
  The stop gate reads the family that ships, per law: the confounding rows and the gated kinds'
  rows, a key's finding when any stored p-value is below 0.05 over their count, at 0.075 (study
  review P0-C-2, B2; a descriptive kind leaves the shipped family, so its level moves). The
  shipped eligibility rule (`e_min`) depends on the family size, so the shipped eligible set can
  differ slightly from the one recomputed from the stored p-values; the gate reads the stored
  p-values and is not refitted.
- **CL above the cap** (review P0-C, B2): the CL candidates are compared on the same steps rather
  than at a rejection rate. Per regime of 200 learned fits (law CT-day, `n = 1000`) the exact skip
  redraw, the endpoint redraw (30,000 draws each) and the chi-square give critical values at
  `0.05/m`, `m` the fit's family; a candidate's size is the share of exact-null draws at or above
  its critical value, and its mean over regimes must lie in `[0.4, 1.5] x 0.05/m`, with at most
  10% of regimes above `1.5 x 0.05/m`. That share reads per-regime estimates (relative sd near
  0.14 at 30,000 draws), so under a uniform inflation it binds near 1.25x: stricter than the
  mean bound, never looser. The share is recorded per regime label too. This reads
  the tail gate's quantity directly, at the learned fits' own runs, which a cap-patched oracle
  law could not reproduce.
- **Gate roles.** A *candidate* gate decides whether a form ships: the compatibility reference,
  each above-cap candidate (survival endpoint per member and family-wise, survival chi-square per
  member, CL endpoint and chi-square), each band kind. Its failure selects the fallback in the
  table and is not a failure of the pilot. A *stop* gate checks what ships whatever the decisions:
  the mediation and `cs-ties` family-wise gates, the `cs-ties` cumulative members' reference gates
  (the exact skip redraw), each band law's shipped-family gate (confounding plus gated kinds), and the timing
  fits' family size (the `cs-heavy` level `0.05/5` rests on it). A failed stop gate halts the
  declared study until the row finds its cause.

| decision | law, `n` | `R` | gates | fallback |
| --- | --- | --- | --- | --- |
| compatibility member reference (2.1) | mediation oracle, 2,000 | 10,000 | reference; mediation family-wise | numbers only |
| continuous-survival endpoint redraw, then chi-square, above `PAIR_CAP` (2.2) | heavy-weight survival law (median 99th percentile of `1/(pi S_c)` over 50), 4,000, steps dropped from the oracle record; largest step hazard recorded | `2500 m` (`m = 5`, the learned fit's family, checked on the timing fits) | endpoint: tail gate per cumulative member and family-wise; chi-square: tail gate per member | chi-square, else numbers only above the cap |
| continuous-time band variance (2.3) | survival oracle, 2,000, with the floor binding near 5% of known rows in one arm | 10,000 | per row kind at `1.5 x` its share (joint, censoring); the shipped family (confounding plus gated kinds) at 0.075 | that kind's SE alone (`_IPCW_FORM[kind]`) |
| continuous-time band variance, heavy censoring (2.3; review C MA1) | survival oracle, 2,000, censoring heavy enough that some known rows have small `S` above the floor (the 2.3 probe's law, sd of z 1.5-3.6 on arm-1 censoring rows) | 10,000 | as the row above | that kind's SE alone |
| continuous-time longitudinal above the cap (2.4; review C mi2) | 200 learned CL fits (law CT-day, 1,000), each regime's runs | 30,000 exact and endpoint draws per regime | size under the exact null in `[0.4, 1.5] x 0.05/m`, endpoint then chi-square | chi-square, else numbers only above the cap |
| two-phase augmented reference (2.6) | outcome-dependent two-phase, fitted `pi`, 4,000 cohort | 10,000 | reference; family-wise | numbers only |
| case-control candidates (i), (ii) (2.6) | unmatched and matched, 2,000 | 10,000 each | reference; family-wise; first that passes | numbers only |
| replicate `F`, floor-40 variant (2.6) | JKn with `nu = 30`, bootstrap with `nu = 60`, BRR with `nu = 16` | 10,000 | reference; family-wise | numbers only |
| design bands (2.6) | each design's law | 10,000 | family-wise over the band family | empty bands |

The two-phase row runs the shipped fit (the tilted `pi*` is part of what is measured); the other
reference rows run the member statistic on the law's scores, as A's P0-d did.

P0-C also times the storage steps and readings at `n` in {2,000, 10,000} on untied times (tied
times store at most about 116 `n` steps, below the cap by construction), and records the share of
survival readings above `PAIR_CAP`.

`R = 2500 m` (12,500) for the survival above-cap row, not B's `2000 m`, so the tail gate's
pass probability at a correct reference stays near 0.997 at `m = 5`.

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

The X130 `learner-assessment-families` study's slope cells of laws S (mediation) and CS
(continuous survival) read the calibration family that Part C's members grow, so they get the
targeted regeneration Part B gave law L1 (`tests/studies/evidence/family_regen.py`, which says
those laws keep their slopes until Part C), before the families PR merges.

That module gains stages. Stage B is Part B's rerun as installed. Stage C reruns from stage B's
installed composite, which its plan (`tests/canonical/family-regen-plan-C.json`) pins by
manifest digest, by stage B's composite entry and by its rows' digest; it refuses any other
baseline. It selects the 1,200 `history` keys of pipelines P-ok-M, P-hSL, P-hdrop (law S) and
P-ok-CS, P-gSL-CS, P-gdrop-CS (law CS); the moved cells are their `__slope` cells; the
witnesses (99 keys) follow the stage B rule and now include law L1's replaced keys, which must
replay stage B's rows. Recomputed printed columns: `c_m1_slope_rate_hdrop`, `c_m1_h_error`,
`c_m1_pseudo`, `c_m1_ok_count`, `c_s1_slope_rate_gdrop`, `c_s1_errors`, `c_s1_ok_count`,
`labels`, `family`, `rules`. Every committed S and CS slope flag is 0 (and every pseudo-slope
count), and a larger family can only clear a flag, so the rows, `properties.csv` and
`printed.csv` are expected to come back unchanged; the run's outputs are the replay, the sidecar
(each slope at the new family) and the record (study review `study-review-family-regen-C.md`).
The carried `c_m1_ratio`, `c_s1_ratio` and P-ok-M's `c_m2_se_ratio` entries read the replaced
keys' samples and are recomputed and held to the committed entries; the witnesses that stage B
replaced are held to stage B's sidecar numerically. The run uses the code P0-C's decisions
leave, re-smoked there, on a full clone so the record's audit range resolves. The
replay, the old-family flag check (old family: the slopes alone, as neither law had members
before Part C) and the splice are stage B's. The manifest moves stage B's composite entry to
`composite_history` and names stage C's record (`family_regen/record-C.json`) and sidecar
(`family_regen/slope-readings-C.parquet`); `validate` checks every installed stage and the
chain. The run waits for P0-C's decisions, since the compatibility member's reference decides
whether it counts in the mediation family.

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

## Remediation of re-review C2

| finding | where it went |
| --- | --- |
| MA1 gates unattainable | 5.2: family-wise gate, single-member reference gate at 0.0125, `0.05/m` recorded; counting unit stated; the above-cap references gated at `0.05/m` as B 5.2 (ii) (rev C4) |
| MA2 floor rule and centre | 2.3 centre in IPCW form, floored IPCW variance, floored-share rule; 4.2 floored rows; 5.2 band row |
| MA3 mutations zero at the truth | section 4 table rewritten; augmentation and compatibility-arm witnesses; tie mutation added; seam controls |
| mi1 blocks | 2.1 blocks paragraph; `has_z`; `r` groups |
| mi2 `PAIR_CAP` | 2.2: cap on pairs, one `float64` per pair, memory model, cap patched in P0-C |
| mi3 storage site | 2.2: first pass and a second loop over the blocks |
| mi4 endpoint redraw | 2.2 above-cap first candidate; 5.2 |
| mi5 edges and `lambda = 1` | 2.2: edges over pairs from the first pass; the `lambda = 1` rule |
| mi6 two-phase test values, user weights | 4.5 fixed `G`, own values; 2.6 user weights and the conservative statement |
| mi7 case-control gaps | 2.6 (i): `q0*` drawn, singular replicates |
| mi8 replicate variance and `nu` | 2.6: whole variance replaced, `nu` per type; BRR row in 5.2 |
| mi9 learned-fit size cells | 5.1 |
| n1 censored row's last step | 2.2 |
| n2 incremental `g_delta` | 2.1 |
| n3 skip cost | 2.2 |
| n4 pilot runs | 5.2 last paragraph |

## Remediation of study review P0-C

| finding | where it went |
| --- | --- |
| B1 band gate too loose | 5.2 "Band kinds": per-kind gate at `1.5 x` share, family-wise gate over the gated kinds, confounding recorded |
| B2 CL band accepts anti-conservative forms | 5.2 "CL above the cap": size under the exact null in `[0.4, 1.5] x 0.05/m`; ratios recorded |
| S1 stop list meaningless | 5.2 "Gate roles": candidate and stop gates; the brief states each outcome |
| S2 harness differs from 5.2 | 5.2 table rows rewritten; `R = 2500 m` stated; `cs-heavy` family-wise gate added |
| S3 timing on tied times | 5.2 last paragraph: untied times |
| S4 largest step hazard | `cs-heavy` records it and the paired exact-endpoint p-values |
| S5 vacuous family check | the timing fits' family size is a stop gate |
| n1-n3 | law docstring (median); brief wording; `missing` count per member rate |

## Remediation of study review P0-C-2

| finding | where it went |
| --- | --- |
| B1 the step at the last target time decides the CL cell | 2.2 and 2.4: censoring steps strictly before the last target time; library recorders and witnesses (tmle 18870f2a). Re-smoke: largest step hazard 0.018-0.035, endpoint size 0.0026-0.0041 and chi-square 0.0029-0.0038 against 0.0031 |
| B2 band `all` gate vacuous | 5.2 "Band kinds": the shipped-family stop gate from stored p-values |
| S1 CL mean hides a regime | 5.2: share of regimes above `1.5x` at most 10% |
| S2 timing step hazard | `timing_record` records it |
| S3 per-row rate at `0.05/m` | recorded |
| nits | chi-square `None` counted as `_member_rate` does; survival skip-redraw decision dropped (its gates are stop gates); two-law and stop-path tests; brief runs timing first |

## Study review of the stage C regeneration

Verdict queue after fixes (`study-review-family-regen-C.md`), no blocker. S1 wording above; S2
earlier-sidecar comparison and S5 replayed entries in `family_regen.py`; S3 and S4 in the run's
brief; S6 (the method-evidence page names stage C) at registration; nits N1-N3 fixed, N4 kept.

## Study review P0-C-3

Verdict: queue as is (`study-review-p0c-3.md`); 4 should-fix and 3 nits, fixed before the brief's
commit: engine-level step-cutoff tests on administrative ends (survival, restricted horizon, CL;
each of three mutations fails one), the planted stop-path p-value at 0.01, a CL share test, the
brief's expected CL decision, and these plan passages.
