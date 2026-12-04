# X132 plan, Part B: inverse-weight calibration and tested balance for `longitudinal` fits

Rev B1, 2026-12-04 (first draft; Eric chose "Plan Parts B and C now" on 2026-12-04).

Code anchors are at cleverly-tmle `db62f9e780` (main, after Part A's merge #998). Scope:
`rows/X132/scope.md`. Part A's plan, `rows/X132/plan.md` rev 13.3, is the base: where this file
says "as Part A", that plan's section governs, and this file states only what changes over time.
Part C is `rows/X132/plan-C.md`.

The plan-time prototype is `rows/X132/prototype-B/cum.py` (numpy only, not the engine). Pilot P0-B
(section 5) re-measures its numbers through the engine before a declaration.

## 0. Sources read

| source | locator | what it gives this part |
| --- | --- | --- |
| van der Laan L., Lin, Carone and Luedtke (PMLR 275, 2025; arXiv 2411.06342v3), read first-hand for Part A | sec. 2.2 | the calibration definition for one score and one level, which each per-node member tests on its node's rows (2.1) |
| Part A plan rev 13.3 | sec. 2.1-2.12 | the binned moment, groups and floor, null variance, the exact redraw reference and its fallbacks, the family rule, clipped fits, the balance null band |
| X130 Part C plan rev C4 (`guide/learner-assessment/plan-C.md`), shipped | sec. 2.3, 2.4, 2.6 | the longitudinal calibration family of `nuisance_models()`, the history test and its family in `learners()`, and the stagewise weight readings this part leaves unchanged |
| Kennedy (2019), *JASA* 114(526), as read for X130 Part C (`guide/learner-assessment/sources-C.md`) | sec. 3, the incremental propensity score intervention | the tilted law `q_t = delta pi / (delta pi + 1 - pi)` and the weight `(delta A + 1 - A) / (delta pi + 1 - pi)`, read off the code (`ipsi.py:186-218`) and checked against the source's definition |
| this plan's own derivations | 2.1-2.6 | the per-node member on a regimen's followers, the general ratio form, the cumulative member and its martingale-difference variance, the over-time balance band |

No new paper is needed. The cumulative member's null rests on a derivation in 2.3, not on a
martingale limit theorem: units are independent, so the ordinary multivariate CLT over units
applies once the within-unit cross terms are shown to vanish.

## 1. Scope

### 1.1 What ships (one cleverly-tmle PR)

1. **Per-node inverse-weight members** in `nuisance_models().weight_calibration` and
   `inverse_weight_calibration()` on `LTMLE`, `SDR`, `IPSI` and `SurvivalDRTMLE` fits, and on
   `SurvivalCTMLE` with numbers only (1.2, R-B4). One member per node and factor of the weight the
   estimator divides by: the treatment factor at each regimen's arm (2.1, 2.2), the censoring
   factor, and on data that eliminate competing causes the competing factor (2.4).
2. **A cumulative member per regimen**: the increments of the cumulative inverse weight, pooled
   over nodes and factors, in groups of the predictable cumulative weight (2.3). This is the
   identity the clever covariate's denominator needs, and the scope's "cumulative product".
3. **Bands for `balance_over_time`** on the same fits: a null band and a redraw p-value for each
   `confounding`, `censoring` and eliminated-cause row's weighted SMD, built as Part A's band with
   the redraw at the row's own node (2.7). `feedback` rows keep their SMDs with empty bands (2.7).
   `covariate_balance(result, functions=..., draws=..., random_state=...)` on a longitudinal fit
   stops raising "carries no bands yet" (`balance.py:769-785`) and forwards `draws` and
   `random_state`; `functions=` stays refused over time (Part A 2.7), because the over-time rows
   are the history's own columns.
4. **The family.** The per-node and cumulative members join the longitudinal calibration family of
   `nuisance_models()` (X130 Part C 2.3), counted label-free as Part A 2.8. Critical values of
   longitudinal slope findings change, and the release notes say so with the new sizes.
5. **Readings and summary lines** as Part A (member lines, groups, bound shares, the reference
   line with seed and resolution), with node and regimen in each member's name, such as
   `treatment[2] arm 1 (always)` and `cumulative (always)`.
6. **Blip projections** (`assessment_family == "blip"`): each node fit is a `LongitudinalResult`
   with its own mechanism (`blip.py:1110-1122`), so the members run per node fit and the family
   counts them all, as X130 Part D's `blip_calibration_reports` does (`_learner_families.py:1500`).

### 1.2 Refusals and omissions (exact texts are written in `_weight_refusals.py`)

- **R-B1, g-computation and the parametric g-formula:** unchanged `INVALID_DECLARATION`
  (`_weight_refusals.py:91-96`).
- **R-B2, `SequentialIPW`:** unchanged `API_REDIRECTION` to `LTMLE` (`:97-98`).
- **R-B3, the shipped Part B gap** (`:99-104`) is removed; its test is rewritten to the new
  behaviour.
- **R-B4, `SurvivalCTMLE`:** the treatment mechanism at node 0 is a collaborative selection that
  reads the event hazards (`collaborative.py:1180-1222`), so its member prints numbers with no
  finding and is not counted in the family, as Part A does for a point CTMLE's collaborative
  propensity (Eric, 2026-12-03, `guide/decisions.md`). Its censoring members are tested normally
  when they are not part of the selection; the implementer checks `assemble_mechanism`
  (`collaborative.py:2406-2495`) and, if the censoring factor is also selected, gives it the same
  treatment. Its default `n_folds = 1` makes it in sample, which omits its learned members anyway
  (next item).
- **R-B5, in-sample fits** (`folds.is_single`, `_learner_longitudinal.py:230`): learned members are
  omitted, as Part A omits an in-sample learned score, with the text "the node's score was fitted on
  the rows it is read on, so no redraw reference holds; fit with n_folds > 1". Known mechanisms
  (`known_*` nodes) are tested on any fit: their scores are declared.
- **R-B6, a continuous or mixed node** (a dose, or a classifier-mixed node with `(n, 0)` stored,
  `sequential.py:1547, 1634`): `API_REDIRECTION` to the node's `ratio_balance` check of
  `diagnostics.learners()`, as Part A's continuous treatment. A modified treatment policy on a
  continuous dose is the same case. Only the affected members are omitted; the fit's other members
  run, and the cumulative member of a regimen that passes through such a node is omitted with the
  same text.
- **R-B7, held nodes** (`known_*` with no fitted model and a value held by the data) carry no
  member; the reading lists them.
- **R-B8, a Deep LTMLE joint learner or a direct Riesz representer:** the joint learner still
  stores per-node treatment and censoring probabilities through `fit_mechanism`; the implementer
  confirms and, if so, the members run. A direct `riesz_tmle` fit keeps Part A's redirection to
  `representer_frame()`.
- **R-B9, few clusters, a score at 0 or 1, a non-PSD clustered variance:** as Part A 2.2-2.3.
- **R-B10, sampling and replicate-weight designs** stay with Part C, as in Part A.
- **R-B11, an IPSI tilt at `delta = 1`:** the tilt factor is identically 1, so the tilt member is
  omitted with "the tilt is 1, so the weight does not depend on this node's propensity".

### 1.3 Out of scope

- Recalibrating any weight, or reporting adequacy (scope frame).
- A test of sequential positivity: X130 Part C 2.6's readings stay the only positivity readings.
- The history test: shipped by X130 Part C in `learners()`, unchanged (2.6 says why this part does
  not merge families with it).

## 2. Theory

### 2.1 The per-node member

Fix a regimen `r`, a node `t` and a factor of the weight. On the rows the weight divides by this
factor at node `t`, call them `R_t` (defined per factor below), the factor is a ratio `rho(Y_i, H_i)`
of a label `Y_i` observed at the node to its fitted expectation given the history. For a
deterministic arm the label is `D_i = 1{A_{t,i} = a_{t,i}}`, the score `s_i = g_hat_t(a_{t,i} | H_{t,i})`
(`Mechanism.treatment_observed[t - 1]`, read at the plan's arm column), and `rho = D/s`. Under the
null that the node's label law given the history is the fitted one,
`E[rho - 1 | H_t] = 0` for every row of `R_t`. Because `R_t` is a function of `H_t` (the earlier
treatments and the at-risk indicators), the binned moments `m_g = E[(rho - 1) 1{s in g} | rows in R_t]`
are zero, and by Part A 2.1's iterated expectation they are zero under the weaker null that `s` is
calibrated on `R_t`: `E[D | s, R_t] = s`.

That is Part A's test applied to the node's rows, with three differences:

- **The rows.** `R_t` for a regimen's treatment factor is the rows at risk at `t`
  (`_at_risk`, `_learner_longitudinal.py:517-521`) that followed the regimen through `t - 1`
  (`RegimenFit.following`). These are the rows on which the clever covariate divides by this
  factor (`_clever_covariate`, `sequential.py:4102-4150`). The learner was fitted on every row at
  risk (`fit_at`, `sequential.py:1540-1542`), so this tests the learner's calibration on the
  followers, which is what the weight uses. Calibration on all rows at risk is what X130's slope
  reads; the two differ when the learner is calibrated on average but not on the followers, and the
  docs say so.
- **The arm.** A static regimen has one arm per node. A dynamic regimen assigns `a_t(H_t)`; the
  member is split by arm, `D = 1{A_t = a}` on the followers assigned `a`, so that each member reads
  one level's score, as Part A's per-arm members do. A split arm member is the same object as a
  static regimen's member on a smaller row set, and two regimens whose members have the same node,
  arm and rows are tested once (deduplication by the row mask and arm, before the family is
  counted).
- **The reference.** Conditional on `H_t`, the labels of the rows of `R_t` are independent draws from
  the node's fitted law under the null, whatever happened at other nodes. So Part A's redraw
  (`_member_draws`, `_weight_calibration.py:867`) is exact for a fixed score node by node: draw
  `D* ~ Bernoulli(s)` on `R_t`, holding `R_t` and the groups fixed. Its fallbacks (clustered,
  above the work cap) are Part A's.

### 2.2 The general ratio form: policy nodes and IPSI tilts

Two weights are not `D/s`:

- **A stochastic policy node** (`Plan.policy[t - 1]`, an `(n, K)` density, `regimen.py:724-736`):
  the weight factor is `q(A | H) / g_hat(A | H) = sum_a q_a(H) 1{A = a} / g_hat_a(H)`. The member is
  split by arm, each arm `a` read with weight `q_a(H)` on the followers with `q_a > 0`:
  `x = q_a (1{A = a}/g_hat_a - 1)`. This is Part A's weighted member with `w = q_a`. Its null is the
  conditional one (the redraw is exact for a fixed score); under calibration alone it holds when
  `q_a` carries no information about `g - g_hat` given `g_hat`, the condition Part A 2.3 prints for
  observation weights, and the docs print it here.
- **An IPSI tilt node** (`plan.is_tilt_node(t)`): the factor is
  `delta_A / sum_k delta_k g_hat_k(H)`, with `delta_A = delta` at the treated level and 1 elsewhere
  for a binary treatment (`tilt_product_binary`, `ipsi.py:186-218`), and the general tilt's
  `tilt_factor_general` otherwise. Write `Y = delta_A` and `s~ = sum_k delta_k g_hat_k`, the fitted
  expectation of `Y`. The member is `x = Y/s~ - 1` in groups of `s~`. For a binary treatment
  `Y = 1 + (delta - 1) A` and `s~ = 1 + (delta - 1) g_hat`, so `E[Y | s~] = s~` iff
  `E[A | g_hat] = g_hat`: the null is exactly Part A's calibration. Its null variance is
  `Var(Y | H)/s~^2 = (delta - 1)^2 g_hat (1 - g_hat)/s~^2`. The redraw draws `A*` from the node's
  fitted law. At `delta = 1` the member is omitted (R-B11). Tilt nodes are excluded from the bounded
  cumulative product (`sequential.py:529`), so a tilt member prints no bound share.

The member construction is written once for the general form: a label vector, its fitted law per
row (Bernoulli or Categorical), and a ratio function `rho(label, law)` with `E_law[rho] = 1`. The
null variance per row is `E_law[rho^2] - 1`; the redraw draws the label from the law. `D/s`, the
weighted arm member and the tilt are three ratio functions. Part A's members are the `D/s` case
with the existing tests unchanged.

### 2.3 The cumulative member [derivation]

Fix regimen `r`. Order the factors of the weight in time: at node `t`, the treatment step, then the
censoring step, then the competing step (the order of `_cumulative_with_unbounded`,
`sequential.py:526-534`). Index the steps `k = 1, ..., K`. For unit `i` let `rho_{ik}` be step `k`'s
ratio (2.1, 2.2) on the rows that reach the step (followers at risk), and
`M_{ik} = prod_{j <= k} rho_{ij}`, with `M_{i0} = 1`, the unbounded cumulative inverse weight. This
is `RegimenFit.cumulative_unbounded` at node boundaries (`weights.py:53-79`), and on an IPSI fit
it also carries the tilt factors (`ipsi.py:304-337`), which the stored array omits, so the member
recomputes the product from the factors and a test pins it to the stored arrays where they agree.

The increment at step `k` is `Delta_{ik} = M_{ik} - M_{i,k-1} = M_{i,k-1} (rho_{ik} - 1)`. Let
`F_{ik}` be the history before step `k`'s label (`H_t` for the treatment step, `H_t` and `A_t` for
the censoring step, and so on). `M_{i,k-1}` is `F_{ik}`-measurable. Under the null that each step's
label law given `F_{ik}` is the fitted one, `E[Delta_{ik} | F_{ik}] = M_{i,k-1} E[rho_{ik} - 1 | F_{ik}] = 0`.

**The stratifier.** Let `Omega_{ik} = M_{i,k-1} max_y rho(y, law_{ik})`, the largest value the
cumulative weight can take after the step, which is `F_{ik}`-measurable. For a deterministic arm it
is `1 / (s_{i1} ... s_{ik})`, the inverse of the cumulative score that the clever covariate divides
by. Groups are formed on `log Omega` over all `(i, k)` pairs of the regimen, with Part A's rule
(2.2 there: ten equal-count bins, ties kept, merged low to high to the floor), where a pair's
expected-count contribution is its step's less likely label probability. Groups never read a label
at or after the pair's own step.

**The moment and its null.** `m_g = sum_i sum_k Delta_{ik} 1{Omega_{ik} in g}`. Each term has
conditional mean zero, and `1{Omega_{ik} in g}` is `F_{ik}`-measurable, so `E[m_g] = 0` for every
group. The sum over groups of all terms is `sum_i (M_{iK} - 1)`: the total says the cumulative
weight has mean 1, and the groups say it in every stratum of the weight's size.

**The variance [derivation].** Units are independent. Within a unit, take `k < l`. `Delta_{ik}` and
the indicator at step `k` are `F_{il}`-measurable, so
`E[Delta_{ik} 1_{ik} Delta_{il} 1_{il}] = E[Delta_{ik} 1_{ik} 1_{il} E[Delta_{il} | F_{il}]] = 0`.
The within-unit cross terms vanish, and

`Var(m) = sum_i E[ sum_k Delta_{ik}^2 e_{ik} e_{ik}^T ] = sum_i E[ sum_k M_{i,k-1}^2 (E_law[rho_{ik}^2] - 1) e_{ik} e_{ik}^T ]`,

with `e_{ik}` the indicator vector of the pair's group. The null-form estimate replaces the
expectation by the sum over the observed pairs: `V = sum_{i,k} M_{i,k-1}^2 (E_law[rho^2] - 1) e e^T`,
diagonal since groups are disjoint. It is Part A's null form with observation weight
`w = M_{i,k-1}`. The Wald statistic `m^T V^+ m` is asymptotically chi-square on the group count by
the ordinary CLT over the i.i.d. unit vectors `sum_k Delta_{ik} e_{ik}`, given `V / n` converges,
which needs the weights' second moment finite (sequential positivity; the docs say a reading on a
fit with near-violations has a heavy-tailed reference).

**The reference.** An exact redraw would draw every label in sequence, but a unit whose observed
label left the regimen has no observed later history under the regimen, so later labels cannot be
drawn. Two references were prototyped on an oracle three-node law, `n = 2000`, 2,000 data sets
(`prototype-B/cum.py`, 2026-12-04):

| reference | rejection at 0.05 | at 0.0125 |
| --- | --- | --- |
| chi-square on the null-form Wald | 0.0495 | 0.0130 |
| independent-increment redraw (each pair's label drawn from its law, `M_{i,k-1}` and groups held) | 0.0490 | 0.0130 |

The independent-increment redraw matches each term's conditional law and the observed predictable
variation; it ignores only that a later term's presence depends on an earlier label. P0-B measures
both on the declared laws at the family's level (Part A's 0.0125-class tail) and on a heavy-weight
law; the plan ships the redraw if its tail rate is within the declared tolerance, else the
chi-square, and the reading names the reference. Neither is called exact: the docs say "a redraw of
each step's label from its fitted law, holding the earlier weight fixed".

**Clusters and weights.** Observation weights multiply `M`. With clusters, Part A's within-cluster
cross-product is added over pairs in different units of the same cluster; pairs in one unit are
excluded, since their expectation is zero (above). The 40-cluster floor and the chi-square fallback
are Part A's.

**What it adds over the per-node members.** A per-node member weighs each node's residuals equally
within groups of the node score. The cumulative member weighs them by the earlier weight and groups
them by the cumulative weight, so a miscalibration that is small at each node but compounds along
the paths with the largest weights, the paths that dominate the estimate, is read where it acts.
The null of the cumulative member is stronger than per-node calibration: under calibration alone it
needs each node's score calibrated within groups of the cumulative weight, which a correct mechanism
satisfies. Section 4 holds an exact-law witness where every node is calibrated on its own and the
cumulative member's mean is not zero.

### 2.4 Censoring and competing factors

- **Censoring:** label `retained` (`censoring_target`, the data's uncensored indicator), score the
  censoring factor alone (`censoring_factor_observed` on data that eliminate competing causes,
  else `censoring_observed`), rows: at risk at `t` and followed the regimen through `A_t`. The
  censoring factor is the same function for every regimen, so the per-node censoring member reads
  the union of the regimens' follower rows and is tested once per node.
- **Competing:** on data that eliminate competing causes, the competing factor
  `P(D_t = 0 | H_t, C_t = 1)` enters the product (`Mechanism.competing`, `sequential.py:410-418`),
  so it gets a member: label `no competing event`, score `competing_observed`, rows the retained
  followers. X130 Part C's history test reads the same factor (`node_models`,
  `_learner_longitudinal.py:801-889`), so the row sets are taken from that code.
- Both enter the cumulative member as steps.

### 2.5 Bounds, ratio trims and cross-fitting

- **Bounds.** The cumulative weight is clipped as a prefix (`bound(running, lower, upper)`,
  `sequential.py:533`, default `g_bounds = (0.01, 1.0)`), and the per-node factors are not. Each
  member reads the unclipped score and the unclipped `M`, as Part A 2.10, and prints the share of
  its rows whose cumulative prefix the bound moved, with Part A's sentence. The cumulative member
  prints the share per group.
- **Ratio trims** (`sequential.py:499-513`) replace the raw prefix; the member reads the factors
  before the trim and names it.
- **Cross-fitting.** Node scores are out of fold when `n_folds > 1`. Part A 2.4's argument carries
  node by node: conditional on the training folds the node score is a fixed function, and the
  per-node null and the redraw are as Part A's. The cumulative member's earlier factors are also
  out-of-fold scores, so `Omega` and `M` are fixed functions of the history given the training
  folds. As in Part A, the observed labels train other folds' scores, so on a learned mechanism no
  reference is exact and the study measures the false-alarm rate.
- **Repeats:** the first repeat (`result.mechanism` is `repeats[0].mechanism`,
  `estimator.py:2432-2434`), as Part A 2.9.

### 2.6 The family, and why the history test stays separate

The members join the longitudinal calibration family of `nuisance_models()` (X130 Part C 2.3:
Bonferroni over every tested slope report of the fit). `m = m_slope + m_IW`, with `m_IW` counted
label-free (Part A 2.8): out of fold or declared, not collaborative, at least 40 clusters when
clustered, at least one group formed. The cumulative members count once per regimen.

The scope's shared-null note (X130 plan-C 1.4) asked that a per-node *inverse-weighted history
moment* join the history test's family. This part ships no such moment: its per-node members read
groups of the node score, and its balance rows read the history's columns as `balance_over_time`
prints them, in their own per-call family (Part A Q2, Eric's decision for the bands on
2026-12-03). The history test (`learners()`) regresses the unweighted residual on a spline basis of
the history window. The three read different moments of the same correct-mechanism null, each
in the family of the call that prints it, which is Part A's arrangement for point fits after X130
Part D added the history test there. Merging them would tie one call's critical values to another
call's output. Plan review is asked to confirm (open question 2).

### 2.7 Bands for `balance_over_time` [derivation]

A `confounding` row at node `t` compares the groups `A_t = a` and `A_t = a'` among the rows at
risk, within a stratum of the earlier treatments, weighted by
`1 / bound(prod_{s <= t} g_hat_s(A_s) * prod_{s < t} c_hat_s)` (`balance_time.py:893-905`). Under
the null that `A_t` given `H_t` follows the fitted law, conditional on `H_t` (which fixes the
stratum, the earlier factors and the covariates `covariates_through(t)`), the row's labels are
independent draws from `g_hat_t`. So Part A 2.7's construction applies at the node: draw
`A*_t ~ g_hat_t(. | H_t)` on the row set, recompute the own factor inside the bounded product, the
groups, the Hajek means and the spread, and read the band and the p-value from the draws. It is
exact for a fixed score; the clip is inside every draw, so a finding cannot come from the bound.

- **Censoring rows** (`balance_time.py:966-1010`): draw `retained*` from the censoring factor on the
  rows at risk, recompute the own factor `c` or `1 - c` (with `OWN_FLOOR`) and the groups. Same
  for eliminated-cause rows with the competing factor.
- **Feedback rows** compare a later covariate across an earlier treatment. A later covariate may
  depend on the earlier treatment, so its weighted SMD is not zero under a correct mechanism, and
  no null law follows from the mechanism alone. Their band columns stay empty with that reason.
- **Strata and draws.** Each exposure's rows are drawn independently of other exposures; a row's
  p-value needs only its own exposure's law. The family is every banded row of the call, Part A's
  `m`, with Part A's `B = 800 m` (at least 2,000), work cap, normal fallback above the cap and on
  clustered fits, seed rule and `BALANCE_TAG` stream, with the exposure's index folded into the
  stream (`SeedSequence([seed, BALANCE_TAG, exposure_index])`) so that a row's band does not depend
  on the order of other exposures.
- **Collaborative fits** (`COLLABORATIVE_NOTE`, `balance_time.py:62-65`): no bands, with Part A's
  reason.
- **`TimeBalanceRow`** gains `smd_null_low`, `smd_null_high`, `p_value`, `finding`, and
  `BalanceOverTime` gains `reference`, `draws`, `seed`, `family_size`, `band_note`, mirroring
  `CovariateBalance` (`balance.py`), so `plotting.balance` reads them as it does for a point table.

### 2.8 What every reading prints that it cannot show

Part A 2.12's lines, plus: "A node can be calibrated on its followers and the regimen's cumulative
weight still miscalibrated where the weights are largest; the cumulative member reads that. Neither
reads positivity: a weight can be calibrated and still too large for the estimate to be stable."

## 3. Code

- `src/cleverly/validation/_weight_calibration.py`: generalize `member()` (`:938`) to the ratio
  form (2.2) behind the existing signature for Part A's calls; add `longitudinal_members(result)`
  and `cumulative_member(result, regimen)`; route `_nuisance_diagnostics` and
  `inverse_weight_calibration` (`:1488-1576`) for longitudinal fits; the independent-increment
  redraw beside `_member_draws`; streams keyed by member name as Part A (`iw_stream`, `:773`).
- `src/cleverly/validation/_weight_refusals.py`: R-B3 removed, R-B4 to R-B11 texts.
- `src/cleverly/validation/nuisance.py` and `_learner_longitudinal.py`: the longitudinal family
  counts the members; the summary lines.
- `src/cleverly/validation/_learner_assessment.py`: `_calibration_check`'s longitudinal and blip
  branches read the members from the cached facade (Part A's arrangement for point fits).
- `src/cleverly/sensitivity/balance_time.py` and `_balance_bands.py`: the per-exposure band
  (2.7); `balance.py:769-785` forwards `draws` and `random_state`.
- No change to any estimator.

## 4. Tests (fast tier)

Each term that can vanish at the truth has a nonzero witness or a mutation control.

1. **Exact-law per-node witness:** a two-node law with a node-2 score that is a coarsening of the
   propensity within followers: every per-node member mean is 0 exactly (enumerated).
2. **Follower rows:** a law where the node-2 learner is calibrated on all rows at risk but not on
   the followers; the member's exact mean is nonzero; mutation: reading all rows at risk gives 0.
3. **Dynamic arm split and deduplication:** two regimens with identical node-1 rows give one member;
   a dynamic regimen's two arm members partition its followers.
4. **Policy weight:** exact mean of the weighted arm member on an enumerated law; mutation:
   dropping `q_a`.
5. **IPSI tilt:** the tilt member's mean and variance on an enumerated binary node match 2.2's
   formulas; at `delta = 1` the member is omitted; mutation: `D/g` in place of the tilt ratio.
6. **Cumulative member:** (a) an enumerated three-node law where every node is calibrated on its own
   followers and the cumulative moment is nonzero (2.3's witness); (b) the within-unit cross terms'
   exact expectation is 0 on an enumerated law, and a mutation that includes them in `V` changes
   it; (c) recomputed `M` equals `cumulative_unbounded` on non-tilt fits; (d) mutations: unit weights
   in place of `M_{k-1}`, grouping on the node score in place of `Omega`, the bounded prefix in
   place of the unbounded one, each changing the statistic on a fixed fit.
7. **Censoring and competing members:** label, score and rows match X130's `node_models` on a
   censored and an eliminating fit; mutation: the composite factor in place of the censoring factor
   alone on the eliminating fit.
8. **Refusals R-B1 to R-B11:** each text, pinned in `tests/unit/test_weight_calibration.py`.
9. **Family:** label-free count; a test that the count is unchanged when labels are permuted;
   collaborative and in-sample members are not counted.
10. **Bands over time:** on a fixed-score fit, the redraw reproduces the band of a hand-computed
    two-node case; feedback rows are empty with the reason; mutation: drawing `A_t` for rows outside
    the exposure's risk set changes the band; seed replay gives identical bands.
11. **Summary contract fixtures** for the longitudinal reading and the banded over-time table.

## 5. Studies

### 5.1 Laws (fixed before P0-B; P0-B may tune only the constants named as its own)

- **LB0, correct:** three nodes, binary treatment and censoring, `L_{t+1} = 0.5 L_t + 0.7 A_t + e`,
  `A_t ~ Bernoulli(expit(beta_0 + beta_1 L_t + 0.6 A_{t-1}))`, censoring logistic in `L_t` and
  `A_t`; regimens always and never.
- **LB1, miscalibrated on the followers with node slopes near 1:** the node-2 treatment law adds an
  interaction `L_2 A_1` that a main-effects learner omits, with `beta_1` chosen (P0-B constant) so
  that the node-2 slope stays inside its family interval while the low-score groups of the always
  regimen's cumulative weight are miscalibrated. P0-B checks the slope and the cumulative member's
  separation before the declaration, as Part A's P0 did for L1.
- **LB2, IPSI:** LB0 with a tilt `delta = 2` at every node; correct and LB1-type misspecified
  learners.
- **LB3, heavy weights:** LB0 with `beta_1` raised so that the 99th percentile of the always
  regimen's cumulative weight exceeds 50; size only.

### 5.2 Pilot P0-B (its own seed stream)

- (a) Size of each per-node member, the cumulative member under both references and the bands on
  oracle scores, LB0 and LB3, `n = 2000`, 10,000 data sets for the cumulative member's tail at the
  family level. Stop if the redraw's and the chi-square's rates both exceed the declared tolerance
  at LB3; the remedy is a plan revision, not a run.
- (b) LB1's slope reading and the cumulative and per-node members' detection on out-of-fold GLM
  fits at `n` in {1000, 2000, 4000}.
- (c) False-alarm rates on a correct cross-fitted GLM and on a flexible learner (information only,
  as Part A).
- (d) Per-node Bonferroni members against one pooled per-factor member over nodes, by detection on
  LB1 at the declared family size: the plan ships per-node members unless the pooled form detects
  LB1 at least 0.10 more often, decided on the measured numbers (open question 3).
- (e) Engine timing per fit and per reading, for the declaration's budget.

### 5.3 The declared study `inverse-weight-calibration-longitudinal`

Cells (rules and counts fixed after P0-B by Part A's sizing rule: the family-wise pass
probability averaged over the pilot's Jeffreys posterior at least 0.95, primaries at least 1,000):
size of the per-node and cumulative members on oracle scores (LB0, LB3); false alarm on a correct
cross-fitted GLM (LB0); detection on LB1 (per-node and cumulative); the IPSI tilt's size and
detection (LB2); band size on oracle scores and detection on LB1's confounding rows; mutation
controls (unit weights in the cumulative member; the tilt as `D/g`; the swapped arm `1/(1 - s)`
at one node); the slope's reading on LB1 as comparison. Python property evidence; no comparator
exists for these tests (Part A's position), so the docs label it Python property evidence.

## 6. Plots and assessment

`plotting.balance` draws the bands of a `BalanceOverTime` it is passed, as for a point table.
`learners()` reads the members from the cached facade (Part A's arrangement). No new plot.

## 7. Docs

- `docs/technical-reference/validation-methods.md#inverse-weight-calibration`: the longitudinal
  members, the cumulative member's identity and reference, the follower-row point, the ratio form.
- `docs/technical-reference/scope-and-refusals.md`: the X132 row's longitudinal clause replaced by
  R-B1 to R-B11.
- `docs/user-guide` balance pages: the bands over time, with the measured rates once the study
  registers.
- The method-evidence page of the new study; `docs/roadmap.md` X132 Part B paragraph.
- Release notes: the longitudinal calibration family's new size and critical values.

## 8. Order of work

1. Plan review (Opus medium), fixes. 2. Code, unit tests, implementation review. 3. P0-B brief,
runner, reading. 4. Declaration, study design review, declared run. 5. Registration, docs, PR,
merge. Part C's plan proceeds in parallel; its code waits for this part's member generalization
(2.2), which it reuses.

## 9. Open questions

1. **Rows of the per-node member** (2.1): the followers, where the weight acts, rather than every
   row at risk, where the learner was fitted. Recommendation: followers; X130's slope already reads
   every row at risk.
2. **Families** (2.6): keep the history test's family in `learners()` separate. Recommendation:
   separate, as for point fits.
3. **Per-node or pooled members** (5.2 (d)): decided by P0-B's detection numbers.
4. **The cumulative reference** (2.3): decided by P0-B's tail rates.
5. **Stochastic policy members' null under calibration alone** (2.2) needs the weight condition;
   recommendation: print it, as for Part A's observation weights.
