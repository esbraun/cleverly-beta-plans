# X132 plan, Part B: inverse-weight calibration and tested balance for `longitudinal` fits

Rev B6, 2026-12-04 (applies the repeat P0-B design review, `rows/X132/study-review-p0b-2.md`:
LB4's node-2 learner is main terms, LB4's ladder gains `c = -2.5`, LB5's retention reads `A_t` at
-1.5 and its detection is claimed through the cumulative member; section 5.1 only). Rev B5,
2026-12-04 (applies the P0-B study design review, `rows/X132/study-review-p0b.md`:
LB4's learner, gate (ii) at the learned family with 2,500 keys per member, the regularized
flexible learner, LB5's competing factor read in 5.3, records added; section 5 only). Rev B4,
2026-12-04 (applies short check `rows/X132/plan-check-B3C3.md`: B-1 to B-6; final for
implementation). Rev B3 (remediates re-review B2, `rows/X132/plan-review-B2.md`: 4 major, 6 minor, 3
nits, all adopted; second table at the end). Rev B2 (remediates plan review B1, `rows/X132/plan-review-B1.md`: 5 major, 12 minor, 5
nits, all adopted; table at the end). Rev B1: first draft, after Eric chose "Plan Parts B and C
now" on 2026-12-04.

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
4. **The family, and the shipped rules it moves.** The per-node and cumulative members join the
   longitudinal calibration family of `nuisance_models()` (X130 Part C 2.3), counted label-free as
   Part A 2.8. That moves the critical value of every longitudinal and blip slope finding in
   `nuisance_models()` and in `learners()`'s calibration check (`NuisanceDiagnostics._family_size`,
   `nuisance.py:849-860`). The registered cells whose rule moves are regenerated in this part's PR:
   - X130 Part C's `__slope` cells, which read the critical value: `longitudinal_slope`
     (P-ok-SDR, P-ok-SL, P-overfit (gated), P-ok-SDR-SL, P-overfit-last, the K3 control) and
     `longitudinal_history` (`P-ok__slope`, `P-gSL__slope`, `P-gdrop__slope`), with the
     `c1_*_slope_*` summary rates. The `oracle__family` cells are the history family and do not
     move;
   - the point fits' L1 `__slope` cells of `learner-assessment-families`
     (`_learner_assessment_families_cells.py:94`) and the matching line of
     `_learner_assessment_cells.py:94`, which Part A left stale: on a point fit the library has
     used `slopes + members` since Part A (`_learner_assessment.py:941-944`);
   - blip's family has no registered cell; its unit tests
     (`test_learner_assessment_families.py:1083, 1095`) are rewritten in this PR.
   The harnesses read the family size from the check's `values` (exposed by this part) rather than
   recounting it. `property-replicates.parquet` keeps only `rejected`, so the affected keys are
   refit (P-ok-SDR's 4,000 SDR fits included), and the regenerated replicates now store each slope
   and its SE, so a later family change recomputes flags without refits. The measured rates are
   0.000 to 0.005 or 1.000, so the gate risk is low; the brief gives the cost and recomputes the
   design test's pass probabilities at the new critical values, and its cells are listed in the PR
   body.
   The release notes give the new family sizes and critical values.
   **Runtime changes:** `nuisance_models()` and `covariate_balance` on a longitudinal fit now run
   redraws by default; P0-B (e) times both, and the docs give the cost and `draws=0`.
5. **Readings and summary lines** as Part A (member lines, groups, bound shares, the reference
   line with seed and resolution), with node and regimen in each member's name, such as
   `treatment[2] arm 1 (always)` and `cumulative (always)`.
6. **Blip projections** (`assessment_family == "blip"`), moved here from Part C (the scope and Part
   A's refusal table placed them there; `_weight_refusals.py:113` changes with this part, and
   `plan-C.md` drops them). Each node fit is a `LongitudinalResult` with its own mechanism
   (`blip.py:1110-1122`), so the members run per node fit and the family counts them all, as X130
   Part D's `blip_calibration_reports` does (`_learner_families.py:1500`). The projection also
   divides by the pre-node retention `1/pi_bar_{t-1}` (`_prefix.py:92-128`, the factor
   `BLIP_RETENTION_OMISSION` names, `_learner_families.py:1484-1488`): it is tested as censoring
   members on the full panel's censoring steps before the node, with B 2.3's cumulative member over
   those steps. Node fits carry observation weights `w_t kappa` (`blip.py:1112-1119`), so Part A's
   weighted-member condition is printed.

### 1.2 Refusals and omissions (exact texts are written in `_weight_refusals.py`)

- **R-B1, g-computation and the parametric g-formula:** unchanged `INVALID_DECLARATION`
  (`_weight_refusals.py:91-96`).
- **R-B2, `SequentialIPW`:** unchanged `API_REDIRECTION` to `LTMLE` (`:97-98`).
- **R-B3, the shipped Part B gap** (`:99-104`) is removed; its test is rewritten to the new
  behaviour.
- **R-B4, `SurvivalCTMLE`:** the collaborative step selects the pair of treatment and censoring
  models, per arm and per horizon, reading the event hazards (`collaborative.py:12-16, 1180-1222`).
  Its treatment, censoring and cumulative members print numbers only, with no finding, out of the
  family, as Part A does for a point CTMLE's collaborative propensity (Eric, 2026-12-03,
  `guide/decisions.md`). They read each arm's selected candidate from `treatment[0][label]` and
  `censoring[k][label]`, which hold that arm's selection on every row, never `treatment_observed`
  or `censoring_observed`, which `assemble_mechanism` stitches by the level each row received
  (`:2459-2475`), so that a score read there depends on its own label. Members are named by arm and
  by the diagnostic (last) horizon whose selection they read. Its default `n_folds = 1` makes the
  learned members in sample in any case (R-B5).
- **R-B5, in-sample fits** (`folds.is_single`, `_learner_longitudinal.py:230`): learned members are
  omitted, as Part A omits an in-sample learned score, with the text "the node's score was fitted on
  the rows it is read on, so no redraw reference holds; fit with n_folds > 1". Known mechanisms
  (`known_*` nodes) are tested on any fit: their scores are declared.
- **R-B6, a continuous dose, or a classifier-mixed node** (`(n, 0)` stored,
  `sequential.py:1634`): `API_REDIRECTION` to the node's `ratio_balance` check of
  `diagnostics.learners()`, as Part A's continuous treatment. A modified treatment policy on a
  continuous dose is the same case. Only the affected members are omitted; the fit's other members
  run, and the cumulative member of a regimen through such a node is omitted with the same text.
  A **mixed node on the density route** stores a categorical cell factor in the bounded denominator
  (`parts.cell_probabilities`, `sequential.py:1607`), which X130 reads (`_mixed_factor`,
  `_learner_longitudinal.py:822`): it is tested as a categorical member on that factor.
- **R-B6b, a modified treatment policy on a categorical node:** its numerator is read from the
  fitted multinomial (`regimen.py:1138-1145`), so the policy weight `q_a` is a function of the
  tested score and 2.2's weight condition fails by construction. Its members print numbers only,
  with that reason, out of the family; the cumulative member of such a regimen likewise.
- **R-B7, held nodes** (`is_held_node`: `treatment_held and t > 1`, `data.py:2241-2254`) are identity
  factors and carry no member; the reading lists them. `no_censoring_nodes`, `no_competing_nodes`
  and constant-target nodes carry no member of that factor, with X130's omission texts. Rows of a
  fold that scores retention exactly 1 (`no_censoring_folds`) are removed from the censoring member
  and counted, as Part A's rows at a score of 1; a censored such row is a finding with `p = 0`,
  as there.
- **R-B8, a Deep LTMLE joint learner:** its heads arrive as supplied out-of-fold factors at binary
  nodes (`sequential.py`, the `supplied` branch), so the members run. A direct `RieszLTMLE` stores
  a mechanism of NaNs (`_unavailable_mechanism`, `riesz/longitudinal.py:897-901`): `API_REDIRECTION`
  to `representer_frame()`, detected on the longitudinal result's own route field (the implementer
  names it in the refusal test), not Part A's point attribute. The analytic Riesz route fits the
  shipped mechanism, and its members run.
- **R-B9, few clusters, a score at 0 or 1, a non-PSD clustered variance:** as Part A 2.2-2.3.
- **R-B10, sampling and replicate-weight designs** stay with Part C, as in Part A.
- **R-B11, an IPSI tilt whose factors are all equal** (`delta = 1`, or a K-level tilt vector,
  `regimen.py:816-838`, with equal entries): the tilt factor is identically 1, so the member is
  omitted with "the tilt is 1, so the weight does not depend on this node's propensity".
- **R-B12, `SurvivalDRTMLE`:** members run on the initial out-of-fold mechanism
  (`result.mechanism`, `drift.py:1992`), and every reading carries Part A's line: "the reading is of
  the initial out-of-fold mechanism, which the drift correction fluctuates" (`drift.py:10-16`).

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
  counted). A deduplicated member's name is canonical (node, factor, arm, and the sorted names of
  the regimens it serves), so its redraw stream does not depend on regimen order.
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
censoring step, then the competing step. `_cumulative_with_unbounded` (`sequential.py:526-534`)
multiplies the treatment factor and the stored composite `censoring`, which on eliminating data
already holds the competing factor (`:412-414`); the member splits the composite into its two
steps. Index the steps `k = 1, ..., K`. For unit `i` let `rho_{ik}` be step `k`'s
ratio (2.1, 2.2) on the rows that reach the step (followers at risk), and
`M_{ik} = prod_{j <= k} rho_{ij}`, with `M_{i0} = 1`, the unbounded cumulative inverse weight. This
is `numerator / cumulative_unbounded` on followers at node boundaries (`RegimenFit`;
`cumulative_unbounded` is the cumulative probability, without the policy numerator). The member
recomputes `M` from the factors. A test pins `M = numerator / cumulative_unbounded` on followers for
untrimmed, non-tilt fits without a hazard parametrization; on hazard fits the stored array holds
`g(A) G_k(A)` at the observed level (`sequential.py:966-967`), on trimmed fits the implied
cumulative (`:487-494`), and on IPSI the tilt factors are outside it (`ipsi.py:304-337`), so there
the member's own product is pinned to the estimator's clever weight instead. On SDR, where the
member reads the fold mechanisms (2.5), it is pinned in the same way, against the transform's own
weight.

The increment at step `k` is `Delta_{ik} = M_{ik} - M_{i,k-1} = M_{i,k-1} (rho_{ik} - 1)`. Let
`F_{ik}` be the history before step `k`'s label (`H_t` for the treatment step, `H_t` and `A_t` for
the censoring step, and so on). `M_{i,k-1}` is `F_{ik}`-measurable. Under the null that each step's
label law given `F_{ik}` is the fitted one, `E[Delta_{ik} | F_{ik}] = M_{i,k-1} E[rho_{ik} - 1 | F_{ik}] = 0`.

**The stratifier.** Let `Omega_{ik} = M_{i,k-1} max_y rho(y, law_{ik})`, the largest value the
cumulative weight can take after the step, which is `F_{ik}`-measurable. For a deterministic arm it
is `1 / (s_{i1} ... s_{ik})`, the inverse of the cumulative score that the clever covariate divides
by. Groups are formed on `log Omega` over all `(i, k)` pairs of the regimen, with Part A's rule
(2.2 there: ten equal-count bins, ties kept, merged low to high to the floor), where a pair's
expected-count contribution is its step's less likely label probability. Each pair's `Omega` is a
function of labels before its step only. The equal-count edges are quantiles over all pairs, and
which pairs reach step `k + 1` depends on step-`k` labels, so a pair's group depends on its own label
through the edges by an `O(1/n)` amount; both references hold the edges fixed, as Part A holds its
groups, and the effect is asymptotically negligible. At a K-level policy or tilt step, a pair's
expected-count contribution is the smallest probability of the step's fitted label law.

**The moment and its null.** `m_g = sum_i sum_k Delta_{ik} 1{Omega_{ik} in g}`. Each term has
conditional mean zero, and `1{Omega_{ik} in g}` is `F_{ik}`-measurable, so `E[m_g] = 0` for every
group. The sum over groups of all terms is the stopped sum `sum_i (M_{i,K_i} - 1)`, with `K_i` the unit's
last step: the total says the cumulative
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
drawn. Two references were prototyped (`prototype-B/cum.py`, three nodes, `n = 2000`) and
re-probed by review B1 on a heavier law (`review-B1/probe_heavy.py`, median 99th percentile of
the cumulative weight 22, 4,000 data sets, 799 draws):

| reference | mild law, 0.05 | 0.0125 | heavier law, 0.05 | 0.0125 | 0.0025 (MC se 0.0008) |
| --- | --- | --- | --- | --- | --- |
| chi-square on the null-form Wald | 0.0495 | 0.0130 | 0.0447 | 0.0130 | 0.0055 |
| independent-increment redraw (each pair's label drawn from its law, `M_{i,k-1}` and groups held) | 0.0490 | 0.0130 | 0.0428 | 0.0095 | 0.0010 |

Review B2 measured both on more data sets (`review-B2/probe_tail.py`, `probe_lb3.py`; rate over
nominal, 99% intervals where given):

| law | alpha | chi-square | redraw |
| --- | --- | --- | --- |
| steep scores (`beta_0 = -0.3`, `beta_1 = 2.5`), 20,000 data sets | 0.05 | 0.84 | 0.78 |
| | 0.0125 | 0.91 | 0.58 |
| | 0.005 | 1.33 (1.05-1.66) | 0.41 (0.26-0.61) |
| | 0.0025 | 1.76 (1.32-2.30) | 0.50 (0.28-0.82) |
| heavy weights from a low intercept (`beta_0 = -1.5`, `beta_1 = 1.2`, 99th percentile about 80), 12,000 | 0.05 | 1.02 | 0.94 |
| | 0.0125 | 1.28 | 0.98 |
| | 0.0025 | 1.67 (1.12-2.37) | 0.87 (0.49-1.41) |

Findings are decided at `alpha/m` with `m = m_slope + m_IW`, typically 15 to 30, so the tail that
matters is near 0.002. The chi-square is liberal there on both laws. The redraw is near nominal on
heavy weights and conservative, at about half the nominal rate, where scores approach 0 and 1: it
keeps every observed later pair, including the large-weight pairs that exist only because a
low-probability label was observed, so its spread exceeds the statistic's. Conservative is valid;
liberal is not. **The redraw is the reference**, with Part A's draw count rule at the family level
(`B = max(2000, 400 m)`) and Part A's work cap. Above the cap the chi-square runs, the reading
names it, and it prints the measured rate. The docs say: "a redraw of each step's label from its fitted law,
holding the earlier weight fixed; it is conservative where the node scores approach 0 or 1", with
the study's measured number. Detection cells are sized at the redraw's measured power (5.3).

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
- **The score the estimator divided by.** On SDR and IPSI a held-out row's transform reads
  `fold_mechanisms[k].mechanism` (`sdr.py:48-51`, `ipsi.py:575-578`), while the member reads
  `result.mechanism`. `fit_fold_mechanisms` refits each outer fold's mechanism on its training rows (`sdr.py:453-470`),
  so the two agree on held-out rows only for a deterministic learner. The member reads the fold
  mechanisms' held-out predictions on SDR and IPSI, the score the transform divided by. Test 4.11
  covers a seeded randomized learner.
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
call's output. This departs from the scope's shared-null note, which was pending Eric; the choice is on a
decision card to Eric (2026-12-04), and the plan proceeds on the recommended separate families.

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
- **The family and the work.** The family is the set of score-eligible per-stratum rows of the
  call (below), Part A's `m`. A row exists per stratum of earlier treatments and covariate
  (`_cells`, `balance_time.py:607-667`), so `m` reaches about 200 on a three-node fit with five
  baseline and two time-varying covariates per node. Each row reads only its own stratum's rows
  (`inside = read & (strata == stratum)`), so one draw at exposure `e` costs `6 K_e n_e p_e`
  multiply-adds, with `K_e` the contrasts and `p_e` the covariate count, not `6 n m`. The work count
  is `sum_e 6 B K_e n_e p_e`, against Part A's work cap, with Part A's draw rule
  (`B = max(2000, 800 m)`, at least `200 m` or the fallback). On the example (`m = 207`,
  `sum_e n_e p_e = 2000 * 54 = 108,000` at `n = 2000`), the work is about `1.07e11` at the full `B`,
  and the cap allows `B` of about 92,600, above `200 m = 41,400`, so redraws run; at `n = 1000` the
  full `B` fits. P0-B records the family size and the share of calls that fall back, on LB0 and
  LB1 at `n` in {1000, 2000, 4000}.
- **The normal fallback over time [derivation].** Above the cap and on clustered fits, Part A's
  plug-in centre and linearized SE are rebuilt for the over-time weights: for each row of the
  exposure, a per-arm weight table `omega_i(a) = 1/bound(prefix_{<t,i} g_t(a | H_{t,i}))` (confounding)
  or `1/(bound(prefix_i) floor(own_i(y)))` with `own(y)` the censoring factor `c` or `1 - c`
  (censoring and eliminated-cause rows); the centre replaces each group indicator by its fitted
  probability, and the SE is the null-form linearization of the per-stratum Hajek SMD with these
  tables. 5.3 carries a band cell on that path unconditionally.
- **Small strata.** Before any draw, a row whose stratum's expected count in either group under the
  fitted law (the sum of the group probabilities) is below `e_min` is left out of the family with
  the note "too few rows in this stratum for a band". `e_min` is the smallest expected count at
  which a group of fewer than two rows has Poisson probability below `0.05/(4m)` (about 12 to 15 at
  `m = 200`), so every row in the family can reach a finding. It is decided from the scores, never
  the labels. A draw that still leaves a group with fewer than two rows counts in both tails, as
  Part A's empty-arm draws. A row in the family whose observed group is too small for an SMD stays
  in the family with no finding (Part A counts rows with a finite SMD, which over time would
  depend on the labels).
- **Streams.** The point stream stays `SeedSequence([seed, BALANCE_TAG])`, so Part A's registered
  band replays do not move. An over-time exposure draws from
  `SeedSequence([seed, BALANCE_TAG, crc32(exposure name)])`, so a row's band does not depend on
  which other exposures exist.
- **Averages.** `BalanceOverTime.average()` (`balance_time.py:540-580`) averages per-stratum rows
  by stabilized person-time, whose numerator depends on the node's labels; the averaged summaries
  carry no band, and the family counts per-stratum rows only.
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

Each term that can vanish at the truth has a nonzero witness, and every mutation control asserts
an exact enumerated value that differs from the shipped form's, never only that a statistic
changes. The enumerated laws are in `review-B1/witness_cumulative.py`, which the implementer
copies into the test module.

1. **Per-node witness:** a two-node law with a node-2 score that is a coarsening of the propensity
   within followers: every per-node member mean is 0 exactly (enumerated).
2. **Follower rows:** a law where the node-2 learner is calibrated on all rows at risk but not on
   the followers; the member's exact mean is nonzero; the mutation reading all rows at risk has
   exact mean 0.
3. **Dynamic arm split and deduplication:** two regimens with identical node-1 rows give one member
   with its canonical name; a dynamic regimen's two arm members partition its followers.
4. **Policy weight:** on an enumerated law that is miscalibrated with `q_a` varying within groups
   of `g_hat`, the exact means of the weighted arm member and of the mutation dropping `q_a`, which
   differ.
5. **IPSI tilt:** on a miscalibrated enumerated binary node, the tilt member's exact mean and the
   mutation `D/g`'s exact mean, which differ; on a correct node, the variances
   `(delta - 1)^2 g(1 - g)/s~^2` and `(1 - g)/g`; omission when all tilt factors are equal.
6. **Cumulative member** on the review's enumerated law (`g1 = (0.3, 0.7)`, `g2 = (0.2, 0.8)` by
   `L`, node-2 score the follower mean 0.62):
   - (a) every per-node member is exactly 0 and the cumulative moments are exactly
     {0, +0.1452, 0, -0.3387};
   - (b) the indicator-weighted within-unit term `E[Delta_k 1_k Delta_l 1_l]` is exactly 0, and under
     the post-label stratifier it is not;
   - (c) `M` pinned as 2.3 states, per case;
   - (d) mutations with their exact moments: unit weights {0, +0.1016, 0, -0.1016}; node-score
     groups, their exact values on the same law; the bounded prefix at a lower bound of 0.25, which
     binds on the `L = 0` path; for both, the test computes the exact moments from the enumerator
     and asserts that they differ from {0, +0.1452, 0, -0.3387}; and, at the truth, the
     post-label stratifier (groups of `M_k` after the label) with moments
     {-1.0, 0.15, 0.10, 0.35, 0.40}, nonzero where the shipped form is 0.
7. **Censoring and competing members:** label, score and rows match X130's `node_models` on a
   censored and an eliminating fit; the mutation reading the composite factor on the eliminating
   fit has a different exact mean on an enumerated law with a nonzero competing hazard.
8. **Refusals R-B1 to R-B12:** each text, pinned in `tests/unit/test_weight_calibration.py`;
   `SurvivalCTMLE`'s members never read `treatment_observed` (a fit whose arms select different
   candidates).
9. **Family:** label-free count, unchanged when labels are permuted; collaborative, in-sample and
   R-B6b members are not counted.
10. **Bands over time:** on a fixed-score two-node case small enough to enumerate (`2^rows`
    assignments), a seam that enumerates the draws gives a band and p-value equal to the exact
    conditional law's; the Monte Carlo path matches it within a stated tolerance at `B = 20,000`.
    Mutations that move the band systematically, each asserted against the exact law: holding the
    observed own factor (not recomputing the bounded weight per draw), redrawing an earlier node
    (strata and prefix not held), holding the observed spread. Feedback rows empty with the
    reason; seed replay identical; a point table's bands unchanged by the new stream rule; the
    small-strata rule's `e_min` at two family sizes.
11. **Score identity on SDR and IPSI** (2.5): the member reads the fold mechanisms' held-out
    predictions, on a seeded randomized learner where they differ from `result.mechanism`.
12. **Summary contract fixtures** for the longitudinal reading and the banded over-time table.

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
- **LB3, heavy weights:** LB0 with `beta_0` lowered (P0-B constant; `beta_0 = -1.5` gives a 99th
  percentile of the always regimen's cumulative weight near 80, review B2) so that the 99th
  percentile exceeds 50; size only. Raising `beta_1` cannot reach it (it tops out near 23).
- **LB3s, steep scores:** LB0 with `beta_1 = 2.5`; the redraw's size recorded without a gate.
- **LB4, cumulative only:** node 2's true propensity also reads the lagged `L_1` with coefficient
  `c` (P0-B constant, chosen for a target power of 0.8 for the cumulative member at the declared
  `n`; `c = -2` gives about 0.998 at `n = 2000`, review B2's `lb4_lagged.py`; the ladder is
  `c` in -1, -1.5, -2, -2.5). The node-2 learner omits `L_1`, so it approximates the projection
  `E[g_2 | L_2, A_1]` and is calibrated on the followers in every group of its score, while the
  cumulative weight is miscalibrated through `M_1 = 1/g_1(L_1)`. X130's history test will flag
  this law; LB4 claims only that the per-node members read at size and the cumulative member
  separates. P0-B (b) checks the per-node members' size on the learned projection. The learner
  (rev B6) is a main-terms logistic in `W`, `L_2` and `A_1` on node 2's design only; every other
  node keeps the main-terms logistic on its full design. A main-terms GLM on the full history is
  the true model of this law (study review finding 1). A spline of `L_2` by `A_1` (rev B5) was
  rejected: its variance on node 2's narrow logit spread made the per-node treatment members
  reject at 0.11 (repeat review finding 1). With main terms, at `c = -2`, `n = 2000`, 40 keys:
  cumulative detection 38 of 40, per-node treatment findings 0 of 40, node-2 slope median 0.95,
  inside its family interval on all 40.
- **LB5, censoring and competing:** LB0 with retention reading `A_t` at -1.5 (LB0: +0.5), a
  censoring model that omits `A_t` (detection) and an
  eliminated competing cause with a logistic competing factor. The engine takes no declared
  competing factor, so the competing member's size is read in 5.3 on a correct cross-fitted GLM,
  not on oracle scores, and P0-B records the censoring detection only (rev B5). The censoring
  member pools the regimens' followers, over which a learner without `A_t` stays calibrated
  within its score groups, so it cannot detect this law by construction; the claim is made
  through the cumulative member, which reads the per-regimen effect, and P0-B records both (rev
  B6, repeat review finding 8). At 0.5 neither member read the omission (0 of 10); at -1.5, 30
  keys: cumulative 30 of 30, censoring 2 of 30.
- **LB6, stochastic policy:** LB0 with a stochastic policy node at node 2 (size on oracle scores).

### 5.2 Pilot P0-B (its own seed stream)

**Gates.** What is gated and what is recorded are separate, because a per-member gate at
`0.05/m` cannot be met at a resolvable count (review B2: an exact reference passes Part A's form at
10,000 data sets with probability 0.50 at `m = 15` and 0 at `m = 30`).

- **Gated:** (i) the family-wise rate under the shipped rule (any finding in `nuisance_models()`'s
  calibration family), on oracle scores, LB0 and LB3, `R = 10,000`, by the upper bound alone (A's B2
  form): the 99% upper Clopper-Pearson bound at most 0.075. Bonferroni over correlated members keeps
  the family-wise rate at or below 0.05, not at it, so no lower bound applies. (ii) Each cumulative
  member's rate (always and never) at `alpha' = 0.05/m` with `m = 23`, the family a learned fit of
  these laws carries (12 slopes and 11 members; an oracle fit's family is the 11 members), built
  with that family's redraws, with `R = 2500 m = 57,500` (expected count 125), on LB0 and LB3: the
  99% upper bound at most `1.5 alpha'` and the lower bound at least `0.4 alpha'`, and at least
  `2000 m` tested replicates. An exact reference passes each (ii) gate with probability 0.996 and
  each (i) gate with probability about 1, so the six pass together with probability about 0.98
  (study review finding 2; rev B4 counted four gates at `R = 2000 m`, 0.93 jointly). The fit
  groups record their family, and the summary checks that it is 23.
- **Recorded without a gate:** each per-node member's rate (and the cumulative members' rate at the
  oracle family), each member's statistic and df, the bands' per-row rates, the redraw on LB3s,
  LB5's cumulative and censoring detection, LB6's policy members on oracle scores, and the always regimen's 99th
  weight percentile per replicate.
- Oracle-score cells run the member code on the law's true scores without engine fits, so the
  large `R` costs redraws, not fits.

- (a) The gated and recorded rates above, `n = 2000`. If a gated rate fails, the redraw ships as
  numbers only for the failing kind (cumulative members, or every inverse-weight member of the
  longitudinal family, not X130's slopes, when the family-wise gate fails), with the measured rate printed; no rerun.
- (b) LB1's and LB4's slope readings and the cumulative and per-node members' detection on
  out-of-fold GLM fits at `n` in {1000, 2000, 4000}.
- (c) False-alarm rates on a correct cross-fitted GLM and on a flexible learner (information only,
  as Part A). The flexible learner is a shallow regularized booster (depth 2, learning rate 0.05,
  at least 50 rows a leaf, early stopping): a bare booster is miscalibrated below 10,000 rows
  (`guide/studies.md`), and its cell would read only that (study review finding 4).
- (d) Per-node Bonferroni members against one pooled per-factor member over nodes, by size on LB0
  and detection on LB1 and LB4 at the declared family size: the plan ships per-node members unless
  the pooled form passes the size tolerance and detects at least 0.10 more often on both laws.
- (e) Engine timing per fit and per reading (`nuisance_models()` and `covariate_balance` with their
  default draws), the over-time family size, and the share of band calls on the fallback (2.7), on
  LB0 and LB1 at each `n` (20 keys a cell beside the 500-key size cells).
- **Budget.** Measured on the smoke at the brief's commit (`brief-p0b.md`): oracle about 60 CPU-h
  (115,000 keys at about 1.6 s, 24,000 full readings at 1.0 s more), balance about 8, fits about 6:
  about 73 CPU-h on four cloud runners. (f), the regenerated X130 keys, runs separately under its
  own brief.
- (f) The regenerated X130 cells' pass probabilities at the new critical values (1.1 item 4).

### 5.3 The declared study `inverse-weight-calibration-longitudinal`

Cells (rules and counts fixed after P0-B by Part A's sizing rule: the family-wise pass
probability averaged over the pilot's Jeffreys posterior at least 0.95, primaries at least 1,000):

- size of the per-node and cumulative members on oracle scores (LB0, LB3, LB5, LB6);
- false alarm on a correct cross-fitted GLM (LB0);
- detection on LB1 (per-node and cumulative) and on LB4 (cumulative; the per-node members' rate
  printed beside it, expected near size);
- the IPSI tilt's size and detection (LB2); LB5's omitted `A_t` through the cumulative member
  (the censoring member's rate printed beside it);
- band size on oracle scores and detection on LB1's confounding rows;
- seam controls, each mutating the observed statistic only, with the reference unchanged (Part
  A's seam control): the swapped arm `1/(1 - s)` at one node, and the post-label stratifier; each
  rejects on LB0;
- unit weights in the cumulative member on LB4, as a descriptive comparison: unit weights are a
  valid test at the truth, and on LB4 its noncentrality is lower (review B2: 17 against 54 at
  `c = -2`), so the cell prints both rates and gates nothing;
- a band cell on the normal fallback path at the declared `n`, unconditionally, because clustered
  over-time fits take that reference at every `n` (Part A's B2C);
- detection cells sized at the redraw's measured power;
- the slope's reading on LB1 and LB4 as comparison.

Python property evidence; no comparator exists for these tests (Part A's position), so the docs
label it Python property evidence.

## 6. Plots and assessment

`plotting.balance` draws the bands of a `BalanceOverTime` it is passed, as for a point table.
`learners()` reads the members from the cached facade (Part A's arrangement). No new plot.

## 7. Docs

- `docs/technical-reference/validation-methods.md#inverse-weight-calibration`: the longitudinal
  members, the cumulative member's identity and reference, the follower-row point, the ratio form.
- `docs/technical-reference/scope-and-refusals.md`: the X132 row's longitudinal clause replaced by
  R-B1 to R-B12.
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
   row at risk, where the learner was fitted. Decided on merit: followers; X130's slope already
   reads every row at risk.
2. **Families** (2.6): separate, on a decision card to Eric (2026-12-04), because it departs from
   the scope's shared-null note.
3. **Per-node or pooled members** (5.2 (d)): decided by P0-B on LB0, LB1 and LB4.
4. **The cumulative reference** (2.3): the redraw, confirmed by P0-B at the family's tail.
5. **Stochastic policy members' null under calibration alone** (2.2) needs the weight condition;
   printed, as for Part A's observation weights. Categorical MTP nodes, where it fails by
   construction, are numbers only (R-B6b).

## Remediation of plan review B1

| finding | where it went |
| --- | --- |
| M1 SurvivalCTMLE stored scores | R-B4 rewritten: per-arm `treatment[0][label]`, `censoring[k][label]`; all members numbers only; test 4.8 |
| M2 over-time bands | 2.7: per-exposure work count, fallback derivation, small-strata rule, streams, averages; 5.2 (e), 5.3 fallback cell |
| M3 controls that cannot fail | section 4 rewritten with exact enumerated values; post-label stratifier added; 4.10 mutations replaced |
| M4 pilot tail, tolerance, controls, isolating law | 2.3 reference table and choice of the redraw; 5.2 tolerance at `0.05/m`, two-sided; LB4; controls with expected verdicts |
| M5 shipped rules move | 1.1 item 4: X130 Part C and Part D cells regenerated in this PR; runtime changes; 5.2 (f) |
| m1 SurvivalDRTMLE line | R-B12 |
| m2 R-B6, R-B7 | R-B6 density-route mixed node, R-B6b categorical MTP, R-B7 rewritten (held nodes, no-censoring folds) |
| m3 R-B8 | resolved from the code |
| m4 blip | 1.1 item 6: moved from Part C, pre-node retention tested, weight condition printed; plan-C updated |
| m5 stratifier measurability | 2.3: `O(1/n)` edge dependence stated; K-level expected count defined |
| m6 families to Eric | decision card; 2.6 and 9.2 |
| m7 SDR and IPSI score identity | 2.5 and test 4.11 |
| m8 test 4.6 (c) target | 2.3 states `M = numerator / cumulative_unbounded` per case |
| m9 seed streams | 2.7 streams |
| m10 missing laws | LB5, LB6 |
| m11 pilot rule | 5.2 tolerance and (a) |
| m12 averaged rows | 2.7 averages |
| nits | node 1 (R-B4 rewritten); R-B11 equal factors; stopped sum; prototype docstring fixed; canonical names |

## Remediation of re-review B2

| finding | where it went |
| --- | --- |
| M1 pilot tolerance | 5.2 gates: family-wise at 0.05, cumulative at `0.05/m` with `R` 40,000 to 60,000; per-member rates recorded |
| M2 redraw conservative on steep scores; LB3 | 2.3 table with review B2's numbers, redraw kept (conservative is valid), docs line; LB3 by `beta_0`; LB3s recorded; 5.2 (a) fallback stated |
| M3 LB4 | LB4 lagged with `c`; unit-weights cell descriptive |
| M4 over-time work count | 2.7 per-stratum count and recomputed example; unconditional fallback band cell |
| m1 regeneration list | 1.1 item 4 rewritten: `__slope` cells, Part A's stale L1 cells, no blip cells, refits, slopes stored |
| m2 small strata | 2.7 `e_min` from `m` |
| m3 seam controls | 5.3 |
| m4 bounded-prefix mutation | 4.6 (d) at a lower bound of 0.25 |
| m5 budget | 5.2 budget |
| m6 test 4.10 | enumeration seam plus Monte Carlo tolerance |
| n1 composite factor | 2.3 |
| n2 indicator-weighted term | 4.6 (b) |
| n3 fold mechanisms | 2.5 reads the fold mechanisms; 4.11 |
