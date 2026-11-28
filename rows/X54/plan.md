# X54 plan, parts (j) and (k): the stacked-family redeclaration and the arm-mean cells

Rev 2.6, 2026-11-28, cleverly-tmle base `415fca9` (main). Revs 2 to 2.4 answer
`plan-review.md` to `plan-review-5.md` (section 10); review 5 found no blocker or major. Rev 2.5
records the implementation's departures that `impl-review.md` m4 found unrecorded; rev 2.6 records
the S-k changes from `design-review.md` and `design-review-2.md`. The earlier X54 row (parts (a) to (i))
closed on 2026-11-25; its plan is archived (`git show a591619:rows/X54/plan.md`), and this plan
cites it as "plan A" with its section numbers. Roadmap: `docs/roadmap.md` X54, rows (j) and (k),
and the owner rows `X54-cluster-floor` and `X54-stacked-d5-redeclaration`.

## Summary

Part (j) redeclares the stacked cross-fitted `TMLE` floor family. The red that sent it to
redeclaration (the five-covariate estimated configuration's IID control at 10 clusters, SE ratio
1.158 [1.062, 1.390]) is a study-design defect, not a property of the shipped interval: every
estimated mechanism in `few-cluster-floor-tmle` ran with the exact-propensity bounds
`(1e-9, 1 - 1e-9)` on a fitted GLM, and on near-separated training folds the fitted propensity
reaches 1e-9, so the influence curve carries weights near 1e9. The same defect class was found and
fixed once before in `clustered-unequal-cvtmle` (its module docstring, lines 24-28). A new study,
`few-cluster-floor-stacked`, fits every stacked configuration with the package's default bounds
for a fitted mechanism, gates the floor on all four configurations (the five-covariate ones
included), reads the SE tail it was asked to read, and decides the stacked jackknife by the part
(c) rule. Part (k) adds the arm-mean cells: `few-cluster-arm-means` (every point floor family,
stacked included, and in-sample `LTMLE`) and `few-cluster-arm-means-cross-fitted-ltmle`. On the
ATE laws the untreated arm carries almost no cluster dependence, so no IID control can be
licensed for `ey0` there (review F1); the arm-mean cells therefore add one declared law per size
law in which each arm carries a cluster effect, gate the controls there, and gate the positives
on every law. The package gains per-estimand floors for the arm means; every other estimate keeps the
default floor. No new theory: the cluster-as-unit argument is the same at every count (plan A 2.1).

## 0. Sources read

No new source. Plan A section 0 (Wang, Park, Small and Li 2024, PMC11795269; the cluster
influence-curve references) covers the theory; this row adds measurements only. Code read at
`415fca9`, cited below.

## 1. Scope

### 1.1 Diagnosis of the red (done before this plan; `diag/`)

- `tests/studies/few_cluster_floor_tmle.py:150` sets `G_BOUNDS = (1e-9, 1 - 1e-9)` for every
  TMLE fit, and `fit_point` (lines 518-569) passes it to estimated configurations too, which fit
  `GLM(family="binomial")`. The comment at line 148 cites `clustered-unequal-cvtmle`, whose own
  docstring calls this pairing with a fitted regression a study defect.
- Refitting the committed draws (`diag/tail_repro.py`): `d5_estimated` `unequal_informative` J10
  replicate 4650 reads SE 83.8 (empirical SD 0.191) at `1e-9`, 2.56 at `(0.01, 0.99)` and 0.345
  at `"auto"`; J6 replicate 1193 reads 1.66e7, 1.83 and 0.256.
- Committed `property-replicates.parquet`, `d5_estimated` `t_reference`: median SE/SD 1.03 at
  J10 but maximum 438, and the mean-based SE ratio reads 472.6, 131.4, 11,377, 1.31, 1.22, 5.42, 1.16
  at J4 to J10. The tail drives both the J10 clause 2 red and the paired-ratio reds below 10.
- Bounds pilot (`diag/bounds_pilot.py`, output `diag/bounds-pilot-output.txt`; 1,000
  `pilot`-stream draws per count, the three bounds on the same draws):

  | d5 estimated | `1e-9` | `(0.01, 0.99)` | `"auto"` |
  | --- | --- | --- | --- |
  | J6 SE ratio [99%] / max SE/SD / coverage | 5.93 [1.80, 14.3] / 1,678 / 0.968 | 1.37 [1.25, 1.53] / 24.6 / 0.968 | 1.09 [1.01, 1.17] / 2.7 / 0.959 |
  | J8 | 1.21 [1.10, 1.34] / 32.7 / 0.955 | 1.18 [1.09, 1.26] / 8.9 / 0.955 | 1.08 [1.00, 1.15] / 2.9 / 0.948 |
  | J10 | 1.10 [1.04, 1.18] / 3.9 / 0.960 | 1.10 [1.05, 1.18] / 3.9 / 0.960 | 1.07 [1.01, 1.14] / 2.6 / 0.954 |
  | J15 | 1.02 [0.95, 1.08] / 2.0 / 0.954 | same | 1.01 [0.95, 1.08] / 1.8 / 0.953 |

  The two-covariate estimated configuration reads 0.97 to 1.07 at every bound from J6. Coverage
  does not move. At J10 the red is the `1e-9` tail alone: the pilot reads `1e-9` and
  `(0.01, 0.99)` the same there, while the committed 6,000 draws hold the 438-SD draw. Below 10
  the two fixed bounds also differ from `"auto"` in the bulk, not only the tail: the median
  SE/SD of d5 estimated is 1.11, 1.12, 1.08, 1.08 at J6 to J9 under `(0.01, 0.99)` against 1.04,
  1.07, 1.05, 1.06 under `"auto"` (review F4). `"auto"` changes the estimator's variance there, which
  is legitimate because it is the estimator that ships; it is not the removal of a defect below 10.
- The true propensity of the informative law lies in [0.062, 0.951] (`informative_propensity`;
  20,341 rows): `(0.01, 0.99)` never binds it. `"auto"` (`resolve_g_bounds`,
  `src/cleverly/utils/bounds.py:123`, `5 / (sqrt(n) log n)` at each draw's row count) binds 6.8%
  of rows at J4, 1.5% at J6, 0.19% at J10 and 0.008% at J20, and some row on 85%, 54%, 17% and
  1.6% of draws (review m1, 3,000 draws per J). Paired on the pilot draws, `"auto"` moves the d5
  estimate by -0.030 SD (se 0.006) at J6 and -0.019 SD at J7 against `(0.01, 0.99)`; the total
  standardized bias of the stacked fit is 0.15 to 0.21 SD at every bound, inside G2's 0.25 SD
  margin but near it at small J.

### 1.2 What ships

1. **Part (j), the stacked floor.** `CLUSTER_INTERVAL_FLOORS["tmle_stacked"]`
   (`src/cleverly/_inference_status.py:173-182`) becomes the floor `few-cluster-floor-stacked`
   measures under 5.1's rule, or stays 10. The comment at lines 169-171 is rewritten either way.
2. **Part (j), the stacked jackknife.** By plan A 5.7 rules 1, 4 and 5 on the new draws:
   `cluster_variance="jackknife"` on a stacked `TMLE` becomes an opt-in option (experimental
   label, as the two `LTMLE` options ship; plan A rev 3.8 "support rows") when admissible, or is
   refused with the measured reason. Either way the `tmle_stacked` entry of
   `JACKKNIFE_FAMILY_REFUSALS` (`src/cleverly/inference/cluster_jackknife.py:132-157`) is replaced
   or removed, and `SHIPPED_JACKKNIFE` and `JACKKNIFE_DEPARTURES`
   (`tests/studies/few_cluster_floor.py:1591-1609`) lose the deferral. (B) is not re-decided:
   the stacked part (c) result stands (P3).
3. **Part (k), per-estimand floors.** A new mapping `ARM_MEAN_INTERVAL_FLOORS:
   Mapping[str, int]` in `_inference_status.py`: for each floor family, one measured floor for
   its two arm means (`ey1`, `ey0` for the point families, `ARM_MEAN_POINT_ESTIMANDS`;
   `ey_regimen[always]`, `ey_regimen[never]` for the two `LTMLE` families, on the measured design
   only, `MEASURED_LONGITUDINAL_DESIGNS`). A family's arm-mean floor is one number for both arms
   (5.2). It may lie below the default (a lowered floor) or above it (a measured failure at the
   default, 5.4), in which case an arm mean takes `few_cluster_estimand_plugin` up to that floor.
   An arm mean below its floor takes `few_cluster_estimand_plugin` as today. Every other estimate
   (ATT, ATC, `rr`, `or`, other regimens, curves, coefficients, other designs, the
   policy-weighted variance) keeps the default floor. `floor_table()`
   (`_inference_status.py:318-350`) prints the arm-mean floor where it differs from the default.
4. **Stacked floor and user-set truncation.** If S-j's gated fixed-bounds arm (5.1) is red where
   the default-truncation configurations pass, the lowered stacked floor holds only for a fit
   with a declared mechanism or `g_bounds="auto"`: `point_floor_family`
   (`_inference_status.py:224-265`) takes the resolved bound specification, and an estimated
   stacked fit with user-set bounds keeps 10. If the arm passes, the floor holds for bounds at
   least as wide as `(0.01, 0.99)` (the measured bound and, on the pilot's `1e-9` coverage, the
   wider ones); an estimated stacked fit with a bound narrower than 0.01 keeps 10, because its
   truncation bias is unmeasured (review 2 m3). Either way, whenever the stacked floor falls
   below 10, `point_floor_family` (`_inference_status.py`, now 252-282) takes the resolved bound
   specification (3.1, 4).
5. **Status text, support labels.** `MEASURED_CONTRASTS` gains the arm-mean clause where a
   floor ships; the t-tier support rows that read `CLUSTER_INTERVAL_FLOORS` read the new map for
   arm means. The three new studies join `EXEMPT_STUDIES` (`src/cleverly/_support_rows.py`, as
   plan A rev 3.8 did for the floor studies): they set floors that the t-tier rows read, and
   their reds are held.

### 1.3 Refused, with text

- The stacked jackknife, if (C) is not admissible: "cluster_variance='jackknife' is refused for
  a stacked cross-fitted TMLE. The registered few-cluster-floor-stacked study finds it not
  non-inferior to the influence-curve interval at {count} clusters: the 99% lower end of the
  paired all-draw coverage difference is {x}, below the declared margin of -0.03" (or the pooled
  clause's text), owner F28. The final wording takes the measured clause.
- Nothing else new is refused. Estimates the studies do not measure keep the default floor under
  `few_cluster_estimand_plugin` (shown interval, experimental label), as today.

### 1.4 Out of scope

- The registered floors of the other five families (their ATE and `LTMLE` contrast). Their
  estimated configurations also ran at `1e-9`, but they passed, the tail only widens intervals,
  and their in-sample and fold-evaluated fits read two covariates, where the pilot sees no tail
  (0.97 to 1.07). They are not rerun (decisions 2026-11-10 and 2026-10-23). The docs record
  that their estimated cells used the exact-propensity bounds (7). S-k refits those families'
  estimated configurations at `"auto"` on the ATE laws, and its ATE rows there are declared the
  transfer check (5.2, 5.4): a red at or above a shipped floor is a defect suspect for that floor
  unless it agrees with the committed cell of the same fit, law and count on every condition that
  failed (rev 2.6, design reviews B1 and B2), in which case it reads chance at the registered
  margin (review m8).
- X54 (h)'s residual (adaptive learners outside the measured ground) and F31.
- ATT, ATC, ratios, other `LTMLE` contrasts and designs (roadmap (k) names them as left
  unmeasured; a later study names its cells there).

## 2. Theory

- Estimands: the ATE and the arm means $E[Y^1]$, $E[Y^0]$ of a point treatment; the
  always-treat and never-treat regimen means and their difference for `LTMLE`. Identification,
  influence curves and the cluster-sum variance are those of the shipped estimators (plan A 2.1).
- Linear-remainder verdict: unchanged from plan A 2.1. TMLE and `LTMLE` have the second-order
  product remainder (H1 holds for the influence-curve interval of a TMLE), DR-TMLE's linear
  remainder vanishes only under a declared mechanism (H2), which is why its floor family is the
  declared-mechanism one. An arm mean is a component of the same fit; its remainder is the arm's
  term of the ATE remainder, so the same verdict holds term by term.
- Bounds (new remark, the reason for 1.1's fix). With a fitted mechanism $\hat g$ truncated at
  $\delta$, the clever covariate is at most $1/\delta$. At $\delta = 10^{-9}$ the cluster IC
  variance is unbounded in practice on a near-separated fold; at the default
  $\delta_n = 5/(\sqrt n \log n)$ it is bounded by $\delta_n^{-2}$ times the outcome range. The
  truncation is part of the estimator, so measuring the default is measuring what ships; the
  truncation bias, where the bound binds the truth (1.1, last bullet), is read by the bias gate
  against the untruncated truth, so the cells charge it to the estimator rather than hide it.
- Slack (roadmap's "slack at J15/J20"). With an estimated $g$ and a misspecified $\bar Q$ (both
  laws: the cluster latent enters $\bar Q$), the IC variance exceeds the variance of the
  estimator by the projection of the IC on the score of $g$ (plan A 2.6, remark 1), so an SE ratio
  above 1 for the estimated configuration, and not the known one, is expected. 5.2 reads it as
  the paired ratio of the estimated to the known configuration's mean SE on the same draws.

## 3. Code

### 3.1 Package (one cleverly-tmle PR at the end)

- `src/cleverly/_inference_status.py`: `CLUSTER_INTERVAL_FLOORS["tmle_stacked"]` per 5.1;
  new `ARM_MEAN_INTERVAL_FLOORS` (empty until registration) and a reader
  `estimand_interval_floor(family, *, arm_mean, longitudinal)` returning the arm-mean floor or
  the default; `floor_table()` text. This part, the per-name point status and the per-level
  `LTMLE` status, began before plan review 2, on cleverly-tmle `claude/project-thread-9wjk78`
  (commit `X54 (k): arm-mean floor map ...`), with the map empty so nothing changes.
- `src/cleverly/_inference_status.py` `point_floor_family` and `src/cleverly/_support.py`
  `point_fit_floor_family` / `floor_family`: required when S-j's floor is below 10. An estimated
  stacked fit reads `tmle_stacked` only with `g_bounds="auto"` or bounds at least as wide as
  `(0.01, 0.99)` (or, if the fixed-bounds arm is red, `"auto"` only); otherwise it keeps the
  default point floor (1.2 item 4). The support key carries the bound class so the dependence
  tier and the stamped status agree.
- `src/cleverly/inference/cluster.py:751` `unmeasured_estimand_status` takes the floor to read
  (the caller resolves it from family and estimand) and compares the positive-mass count, in
  total and per stratum, with it.
- `src/cleverly/estimators/tmle.py:6821-6830`: today one `general` status serves every non-ATE
  name. It becomes a per-name status: `ey0` and `ey1` read the family's arm-mean floor, every
  other name the default. The family is resolved as `point_interval_floor`
  (`_support.py:1134-1164`) resolves it.
- `src/cleverly/longitudinal/estimator.py:4931-5008`: today one `general` status per fit serves
  every level. It becomes a per-level status: the always and never static levels of a measured
  design (`measured_design`, 5111) on an outcome that is not a curve read the family's arm-mean
  floor; every other level, and the `_policy_estimates` branch (4937-4947), keep the default.
- `src/cleverly/inference/results.py:1588-1633`: the bootstrap summary of a labelled estimate
  stamps `cluster_floor` with the estimate's own floor (arm-mean or default), not always the
  default. `sensitivity/marginal.py:544` and `assessment.py:6870` docstrings follow.
- `tests/studies/few_cluster_floor.py:1664-1677` `estimand_floor` reads `ARM_MEAN_INTERVAL_FLOORS`
  for arm means (it backs `primary_owners`; 5.5 says how S-a's committed primary row is held once
  it moves).
- `src/cleverly/inference/cluster_jackknife.py:132-157`: the `tmle_stacked` entry per 1.2 item 2.
  If the option ships, the R5 pre-fit check (each fold holds at least 2 clusters, so
  $J \ge 2V$) stays; below the stacked floor the jackknife is refused as for the `LTMLE`
  options (read the LTMLE path in the same file and mirror it). Under `"auto"` each refit
  re-resolves the bound from its own row count (`tmle.py:3910-3923`; at J10 the bound moves from
  0.109 to about 0.117). That is the delete-one-cluster jackknife of the estimator as it ships, a
  data-dependent tuning included, so it is kept and the evidence page says the (C) cells measured
  it so (review m4).
- `src/cleverly/_support_rows.py`: `EXEMPT_STUDIES` entries for the three slugs, with the
  declared reason; the S-a entry (7218-7225) loses its `X54-stacked-d5-redeclaration` sentence;
  the t-tier rows that name the floor read the per-estimand floor.
- `tests/studies/evidence/red_cells.py:626-636, 714-719`: the owner keys of 5.5.

### 3.2 Studies (cleverly-tmle, declared before their runs)

- `tests/studies/few_cluster_floor_stacked.py` (new driver and `StudyRecord`) and
  `few_cluster_floor_stacked_properties.py`, reusing `tests/studies/few_cluster_floor.py`
  (`reference_readings`, `arm_row`, `few_cluster_rule(shown_only=True)`, the candidate rows and
  pooled clause, `control_pass_probability`, `declared_route`) and `few_cluster_floor_tmle.py`'s
  `draw`, `with_noise` and fit construction. New: a `MECHANISM_BOUNDS` table (known: the
  exact bounds, which move no declared value; estimated: `"auto"`), the per-draw tail columns
  (5.1); the ATE only (the stacked arm means are S-k cells).
- `tests/studies/few_cluster_arm_means.py` (+ `_properties.py`): every point floor family
  (in-sample, stacked with its d5 configurations, fold-evaluated, DR-TMLE) and in-sample
  `LTMLE`, from `few_cluster_floor_tmle.py`'s fits with `estimands=("ey0", "ey1", "ate")`
  (point; the ATE row is reported) and the `LTMLE` regimen means. The arm-mean laws of 5.2 are a
  new keyword of `clustered_unequal_laws.informative_mean` and `draw_informative`, the main
  latent coefficient (today the literal 0.6 at line 110), default 0.6 so every registered draw is
  unchanged (a test pins that), with exact truths from the same one-dimensional integrals. Estimated point configurations use `"auto"`, DR-TMLE keeps its declared
  `(0.01, 0.99)` (`DRTMLE_G_BOUNDS`, line 151; its mechanism is declared, the bound acts on the
  reduced regression).
- `tests/studies/few_cluster_arm_means_ltmle.py` (+ `_properties.py`): the cross-fitted
  `LTMLE` arms from `few_cluster_floor_ltmle.py` (`subject`, `draw`).
- Each module: a pilot entry point writing `pilot-*.csv` as plan A 5.1 (M4), seeds on new named
  streams (`stream_seed(STUDY, ...)`, new study slugs so no draw is shared with a registered
  study), `DIFFERENTIAL_BUDGET` and `differential_cells()`, `SYNTHETIC_MODULES` /
  `UNCOMMITTED_MODULES` registration, and `tests/docs_map.py` areas for new modules.
- `tests/studies/few_cluster_floor.py`: `REDECLARED_REDS` and the `X54-stacked-d5-redeclaration`
  owner (lines 1610-1625) are rewritten per 5.5; `declared_route` for `tmle_stacked` reads
  "redeclared: few-cluster-floor-stacked" so its post-run test compares
  `CLUSTER_INTERVAL_FLOORS["tmle_stacked"]` with the new study's outcome, not S-a's.
  `declared_route` gains a `redeclaration=False` mode for the new studies (review m2): a red at
  or above the anchor with no committed counterpart reads `support withdrawn: {counts}` rather
  than `redeclaration: {counts}`, tested on a constructed summary with the mutation that leaves
  the redeclaration branch on.
- `tests/studies/few_cluster_floor.py`, new `arm_mean_floor(cells, *, family, anchor,
  contrast_floor, ladder, owner, prefix, clause_one_laws) -> Route` for S-k and S-k2 (review 3 major 1,
  review 4 major 1). It takes the summary rows (the `cells` mapping `declared_route` takes), not
  folded booleans, so it recomputes each control's clause split itself. Its `cells` key is
  `(configuration, law, estimand, count)`, one positive/control pair per gated arm mean (`ey0`,
  `ey1`, or the two `LTMLE` static levels); a count passes only when every arm mean's pair
  passes (review 5 m2). `prefix` is the family prefix of the owner names, the slug under which
  S-k and S-k2 publish their red rows, not S-a's `FAMILY` (review 5 m3). `family_floor` (603-617) never raises a floor
  above its anchor; this function does. It returns the smallest ladder count $F$, at least the
  contrast floor, from which every count passes; when the highest red is at or above the anchor,
  $F$ is the smallest ladder count above that red from which every count passes, and a red at
  the top count (39) returns `FEW_CLUSTER_THRESHOLD` (40, `_inference_status.py:113`). Its route
  reads `lowered: {F}`, `kept` or `raised: {F}`. It returns a full `Route` (family, floor, route,
  owners) and never reads chance. Its owners loop holds every red below $F$ under `owner` (the
  study's `RED_OWNER`, `X54-estimand-floor` for S-k and S-k2) with the four readings
  (`red_reading` for a positive, `CONTROL_READING` for a control); it holds a control red whose
  only failing condition is clause 1 on a law outside `clause_one_laws` at every count, reading
  `control unpowered by law`; and it leaves every other red at or above $F$ as `None`, which
  `red_owners` raises on (no S-k red reaches that branch as the floor rule stands; it guards a
  later rule change). S-k and S-k2 do not call `declared_route`. The function is run on
  registered rows only after the diagnosis of every red at or above the default is recorded
  (5.4, last row); a recorded defect blocks registration of the affected cells rather than
  feeding the function (review 4 m2). The recorded diagnoses are the `diagnosis` column of the
  study's committed `reds.csv` (`no defect` or a defect description), which registration reads
  before calling the function (review 5 N1). Tests on constructed summaries: a red at 10 only gives 15, reds at
  10 and 20 give 30, a red at 39 gives 40, reds only below 8 with every count from 8 passing give
  8 (or the contrast floor if higher); a mutation that restores the anchor cap turns the first
  case into 10 and fails. Owners: with reds at 10 and 20 and $F = 30$, both rows are owned by
  `X54-estimand-floor`; a control at 30 failing only clause 1 on an ATE law is held as `control
  unpowered by law`, with a mutation that sends it to `None` and fails; a case where only `ey0`
  is red at 10 gives 15; a mutation that holds reds only below
  the anchor leaves the 20 row unowned and fails. The post-run test compares `ARM_MEAN_INTERVAL_FLOORS` with this
  function's output on the committed rows, an entry being written whenever $F$ differs from the
  default.
- The per-law clause split (review 3 m1) lives in `declared_route` (S-j and S-a) and
  `arm_mean_floor` (S-k and S-k2), not in `count_passes`, which receives one boolean per cell (620-641). From the rows they recompute
  each control's verdict: clause 1 (the control row's `paired_se_ratio_ci_upper` below 0.80)
  only on `clause_one_laws`, clause 2 (the positive's shown-only SE-ratio upper end at most
  1.20) on every law, and the "fewer than two shown draws" condition (`CONTROL_READING`,
  1200-1203) on every law. The constructed-summary test includes an ATE-law control with fewer
  than two shown draws, which still turns its count red.

## 4. Tests (fast tier)

- `tests/unit/test_few_cluster_floor_stacked_design.py`, `..._arm_means_design.py`,
  `..._arm_means_ltmle_design.py`: R per family recomputed from the committed pilot tables,
  predicted reds, control power under both clauses, budget projection, ladders and arms, and
  the declared red readings (as `test_few_cluster_floor_design.py` does).
- Bounds witness: a fixed near-separated draw (J10 replicate 4650 of the S-a property stream, or
  a constructed one) on which the study's estimated configuration at `1e-9` reads SE above 10
  SD and at the declared bounds below 3 SD. Mutation: setting `MECHANISM_BOUNDS["estimated"]`
  back to `G_BOUNDS` fails the witness.
- Known-mechanism guard: the known configurations keep bounds that move no declared value. The
  refusal (`tmle.py:3553-3573`) fires only on a draw where a known value lies outside the bound,
  so the test pins a constructed draw on which it binds and asserts the refusal there (review m6).
- Law pin: `informative_mean` and `draw_informative` at the default latent coefficient reproduce
  a committed S-a draw bit for bit; the arm-mean law's truths match a Monte Carlo of 10^6 rows
  within 4 MC SE; a mutation that drops the latent term from the untreated arm fails the
  arm-mean law's per-arm ICC check.
- Per-estimand status: an in-sample TMLE fit at the arm-mean floor minus one reads
  `few_cluster_estimand_plugin` for `ey1` and not for `ate` (when the contrast floor is lower);
  at the floor, neither. A mutation that reads the contrast floor for arm means fails it. ATT on
  the same fit keeps the default floor. An arm-mean floor above the default labels an arm mean at
  the default. `LTMLE`: an arm mean on an unmeasured design (two nodes, in sample), a
  policy-weighted fit and a curve keep 20. A bootstrap summary of a labelled arm mean names the
  arm-mean floor in `cluster_floor`, with a mutation that reads the default (review F5).
- `floor_table()` text, `test_inference_status` pins, and the jackknife refusal or option text.
- If S-j's floor is below 10: an estimated stacked fit at $F \le J < 10$ with
  `g_bounds=(0.05, 0.95)` reads the stacked floor 10, one at `(0.01, 0.99)` or `"auto"` reads $F$
  (or `"auto"` only, by 1.2 item 4); a mutation that ignores the bound fails (review 3 m3).
- Post-run (after registration): `declared_outcome` recomputed from the committed rows of each
  study equals the shipped `CLUSTER_INTERVAL_FLOORS["tmle_stacked"]`, `ARM_MEAN_INTERVAL_FLOORS`
  and the stacked jackknife status; every red is owned (5.5), any other red raises.
- If the stacked jackknife ships: its sweep kind in `KINDS`
  (`tests/unit/_capability_sweep_support.py`) and the plot result matrix (section 6). If refused:
  the refusal text and owner in `tests/unit/test_cluster_jackknife.py`.

## 5. Studies

Common: the rule of every gated cell is `few_cluster_rule(shown_only=True)` (G1: all-draw
coverage, exact 99% lower end at least 0.90, withheld and lost draws as misses; G2: bias
equivalence) and the two-clause IID control of Fix-4 (clause 1: paired IID-to-cluster SE ratio
upper end below 0.80; clause 2: the positive's shown-only SE-ratio upper end at most 1.20), all
unchanged. No threshold, margin or rule moves. R per family by the arm-pooled predictive rule
(`guide/studies.md`, Sizing) from each study's own 400-draw pilot, computed in the design test;
where the pilot leaves the predictive SD near half the band, the per-arm fallback of that
section. Primaries at 1,000 replications with `failure_bound=0.01`.

### 5.1 S-j: `few-cluster-floor-stacked` (part (j))

- **Laws**: `equal10` and `unequal_informative` (plan A 5.1), truths exact; d5 adds three N(0, 1)
  noise columns (`with_noise`), on `unequal_informative` only, as before.
- **Configurations** (one stacked floor family): `stacked_known`, `stacked_estimated` on both
  laws; `stacked_d5_known`, `stacked_d5_estimated` on `unequal_informative`. Estimated
  mechanisms: `GLM(family="binomial")` main terms, `g_bounds="auto"` (the shipped default,
  `tmle.py:1500`). Known: the exact propensity, bounds `G_BOUNDS` (inert). Change from S-a: d5 is
  inside the floor rule, because the floor is a claim about every stacked fit, and a fit with
  more covariates is the harder case for a fitted mechanism.
- **Fixed-bounds arm** (`stacked_estimated_fixed_bounds`, `stacked_d5_estimated_fixed_bounds`):
  the estimated configurations refitted on the same draws at `(0.01, 0.99)`, the bound
  convention of `clustered-unequal-cvtmle` and the canonical DR-TMLE study. G1 and G2 are gated
  at every count (review F4): the floor is read for any fit whatever its bounds
  (`point_interval_floor`, `_support.py:1134-1164`), and a user who narrows the truncation falls
  under it. Clause 2 does not apply to this arm: it licenses the instrument, which the
  default-bounds configurations license; this arm reads the interval only. Its SE-ratio,
  median and tail readings are reported. Consequence: 1.2 item 4.
- **Ladder**: J = 4 to 10, 15, 20, 30, 39, the ATE. V = min(5, J). The stacked arm means are
  S-k's cells (5.2).
- **Arms**: as S-a (`t_reference` positive, `iid_t_control` control, `normal_reference`,
  `t_j_minus_1_reference`, `shown_only` reported), and (C) `cluster_jackknife` with (A)'s copy
  on the first 2,000 draws at J of 10 and above (R5: two clusters per fold).
- **Tail readings (reported, per cell; the roadmap's list)**: mean, median and 10%-trimmed SE
  ratio, with 99% bootstrap intervals; the largest SE over the empirical SD and the 99th and
  99.9th percentiles; the share of draws on which any training fold's fitted propensity reached a
  bound (from the result's support diagnostics, `result.diagnostics.support()`; the
  implementation confirms the accessor), with the shown-only coverage and SE ratio split by it
  (near separation); the paired estimated-to-known mean-SE ratio on the same draws (the slack of
  section 2); and the paired `"auto"`-minus-fixed-bounds estimate in SD units (the truncation
  part of the bias, review m1). These are columns of the property rows, read by no verdict. The
  design test notes that the stacked standardized bias of 0.15 to 0.21 SD sits near G2's 0.25 SD
  margin at small J and computes G2's pass probability there from the pilot.
- **Floor**: plan A 5.8's rule. $F = \min\{J : \text{every count} \ge J \text{ passes}\}$ over
  every gated default-bounds configuration and law, counts never interpolated (the fixed-bounds
  arm is gated by G1 and G2 on its positive and reported beside F, not part of it, as 5.4 row 2
  reads);
  10 and every count above it must pass. `declared_route` runs with `redeclaration=False` (3.2): a
  red at or above 10 is a defect suspect, held only by a recorded no-defect diagnosis and
  agreement with the committed two-covariate known cell of `clustered-few-cluster-tmle` where one
  exists (`agrees_with_committed`); d5, estimated and fixed-bounds cells have none, so a red there
  with no defect found reads `support withdrawn`, the floor stays 10, and the docs say the family
  is not certified at that count for that configuration.
- **Jackknife decision**: plan A 5.7's rules. Rule 2 is not re-run: S-a's stacked winner (A)
  stands (P3), so rule 4 reduces to "option" when (C) is admissible (review m3). Admissibility
  count $\max(F, 10)$; clause (i) per cell (99% lower end of the paired gain at least -0.03, S7
  `coverage_gain_clause`) and clause (ii) pooled per configuration (at least -0.01), conjunction
  over the default-bounds configurations, d5 included. Admissible: option (experimental label,
  no support row, as the `LTMLE` options). Not: refused (1.3). Calibration counts and lengths are
  reported; no (B). (C)'s refits re-resolve `"auto"` (3.1).
- **Expected from the pilot**: S-a's d2 cells pass from 7 (IID controls red to 6). Under `"auto"`
  the bounds pilot reads d5 estimated SE ratio 1.07 to 1.11 with upper ends 1.14 to 1.19 at
  R = 1,000 from J6, which tightens at the declared R. The design test computes the predicted
  floor and every predicted red from S-j's own pilot.
- **Primary**: stacked d5 estimated at 10 clusters on `unequal_informative`, 1,000 replicates,
  ATE, `failure_bound=0.01`, no comparator (none of the pinned R packages cross-fits with cluster
  sums, `docs/development/method-benchmarking.md`). Its G1 pass probability at the pilot's
  coverage is computed in the design test; it must reach 0.90.
- **Budget**: the bounds pilot measured about 0.03 CPU-s per stacked fit (36,000 fits in 263 s
  on 4 processes). 11 counts, 6 default-bounds plus 3 fixed-bounds fits per draw over the two
  laws, R up to 6,000: about 6 CPU-h. (C) at J of 10 and above: $\sum J = 114$ refits by 6
  configurations by 2,000 draws at about 0.03 s, about 11 CPU-h. Pilot about 1. **Declared 25
  CPU-h**; the smoke re-measures, and a projection above 31 (1.25 times) returns to this thread.

### 5.2 S-k: `few-cluster-arm-means` (part (k), point fits and in-sample LTMLE)

- **Why a new law (review F1).** In both ATE laws the latent enters the outcome logit as
  $0.6\,w_3 + m\,a\,w_3$ (`clustered_unequal_laws.py:101-114`), with $m = 8$ on `equal10`
  (`clustered_few_cluster_properties.py:127-130`) and $m = 0$ on `unequal_informative`, whose
  cluster dependence comes mostly from the size terms. The untreated arm's paired IID-to-cluster
  SE ratio reads 0.90 to 0.95 on `equal10` and about 0.80 on `unequal_informative` (review
  `armiid.txt`, 150 draws, in-sample TMLE at J6 and J10), so clause 1 (upper end below 0.80) fails
  for `ey0` at any R: the control has no cluster dependence to detect, and an arm with weak
  dependence is also the easy case for a coverage claim. The arm-mean floor needs a law on which
  each arm carries a cluster effect, so the control can show the failure it targets.
- **Arm-mean laws** (declared before the pilot): `equal10_arms` and `unequal_arms`, the two ATE
  laws with the main latent coefficient $c$ (today the literal 0.6) set so that both arms carry
  the latent: `equal10_arms` $c = -4$, $m = 8$ (arm coefficients -4 and +4);
  `unequal_arms` $c = 3$, $m = 0$, with the size terms of `unequal_informative`. A 150-draw probe
  (in-sample known TMLE, J6 and J10) must read each arm's paired ratio at most 0.70 on each law
  before the pilot; if not, $|c|$ rises by 1 and the probe repeats, each probe recorded in
  `diag/`. Truths exact from the same one-dimensional integrals as the ATE laws.
- **Probe result** (`diag/review2/`): at
  $c = -4, m = 8$ and $c = 3, m = 0$ each arm's paired ratio reads 0.51 to 0.58 at J4 to J30, so
  no probe step is needed. The rule above stays declared for the pilot's own reading.
- **Laws per cell** (review 2 major 1): positives are gated on all four laws (the two ATE laws
  and the two arm-mean laws), because a floor must hold where the arm's cluster dependence is
  weak too. The control's clause 2 (the positive's shown-only SE-ratio upper end at most 1.20)
  reads the positive's calibration and is powered on every law, so it is gated on all four.
  Clause 1 (paired IID-to-cluster ratio upper end below 0.80) is gated on the arm-mean laws only;
  on the ATE laws it is reported with its computed power, read `control unpowered by law`. The
  verdict composition is a keyword,
  `clause_one_laws` (the laws whose clause 1 gates; default every law, so S-a and S-b are
  unchanged) on `declared_route` and `arm_mean_floor` (3.2), with a constructed-summary test and
  two mutations: one that drops clause 2 on an ATE law, one that gates clause 1 there.
- **Fits and counts** (contrast floor to the default, plus counts above it, review F2):

  | family | configurations | J |
  | --- | --- | --- |
  | `tmle_in_sample` | known, estimated (`"auto"`) | 6 to 10, 15, 20, 30, 39 |
  | `tmle_stacked` | known, estimated (`"auto"`); d5 known and estimated on the unequal laws | 4 to 10, 15, 20, 30, 39 |
  | `tmle_fold_evaluated` | known, estimated; equal-size laws only (Fix-4 refusal) | 8 to 10, 15, 20, 30, 39 |
  | `drtmle_known` | declared mechanism, `DRTMLE_G_BOUNDS` | 8 to 10, 15, 20, 30, 39 |
  | `ltmle_in_sample` | the S-a construction (oracle mechanism, study GLM) | 6 to 20, 30, 39 |

  The stacked ladder starts at 4 because S-j's floor is not known before the run; its arm-mean
  floor is read from $\max(F_{S\text{-}j}, 4)$. Counts above the default exist because no study
  has measured an arm mean at or above the default: the anchor is a first measurement, and an
  anchor red needs a count above it to say where the arm mean is certified. The ladders reach 39
  (review 2 major 2): the probe reads in-sample known TMLE arm-mean t-coverage 0.903 to 0.93 at
  J10 (`unequal_arms` `ey1` 0.903; the ATE law `unequal_informative` `ey1` 0.910) and 0.919 to
  0.927 at J20 and J30 on `unequal_arms`, so a red at the default is the likelier outcome, and a
  floor above it must be read from measured counts, not from "labelled below 40" with nothing
  measured between 21 and 39.
- **Arms**: per arm-mean estimand, `t_reference` (positive) and `iid_t_control` (control), plus
  S-a's reported arms. The ATE (point) and the always-versus-never contrast (`LTMLE`) of the same
  fit are reported rows; on the two ATE laws they are the transfer check of 1.4 for the
  estimated configurations at `"auto"`.
- **Floor per family**: $F_m$ is the smallest count from which every count of the ladder passes
  for **both** arms, every configuration and law, and never below the family's contrast floor
  (the fit's status is read there first, 1.2 item 3). One number per family: a user reads the two
  arms together, and two floors that differ by one count would be a chance reading of the same
  interval. With a powered control on each arm's law (above), the controls no longer force the
  floor to the default.
- **Anchor and above (review F2)**: no committed cell measures an arm mean at the point anchor
  10, or at the `LTMLE` anchor 20 except in-sample `LTMLE` on `unequal_informative`
  (`clustered_few_cluster_tmle.py`'s primary). S-k and S-k2 read their routes and owners from
  `arm_mean_floor` (3.2), which never reads chance, so the chance reading is never available to
  an arm-mean cell, that J20 cell included (review 2 m1). `declared_route`'s
  `redeclaration=False` mode serves S-j only (review 4 major 1).
  A red at or above the default with no defect found is never read as chance: $F_m$ is set above
  the default to the smallest count above the red from which every count passes
  (`arm_mean_floor`, 3.2), and
  `ARM_MEAN_INTERVAL_FLOORS` ships it, so those arm means take `few_cluster_estimand_plugin` up to
  it (1.2 item 3). A red at the top count leaves no certified count below 40: the entry is
  `FEW_CLUSTER_THRESHOLD`, the arm mean is labelled below 40, and the docs say so.
- **The known hard cell (review F3)**: S-a's in-sample `LTMLE` primary read `ey_regimen[never]`
  at 10 clusters coverage 0.914 [0.889, 0.935]. At that coverage G1 passes with probability 0.117
  at R = 1,000, 0.666 at 4,000 and 0.870 at 6,000 (`few_cluster_floor.g1_pass_probability`), so
  the property cell can pass while a 1,000-draw primary at the same cell fails. The design test
  computes that cell's G1 and G2 pass probabilities at the declared R from S-k's pilot and
  records the prediction. The primary moves to a cell expected to pass (below).
- **Prediction**: the design test predicts $F_m$ per family from the pilot (each count's G1, G2
  and clause pass probabilities at the declared R) and records it beside the predicted reds; the
  expected outcome is an arm-mean floor above the default for at least the in-sample families.
- **Primary** (declared rule, review 2 major 2): in-sample TMLE known on `equal10_arms`, the
  first of `ey1` at J10, `ey1` at J20, `ey1` at J39 whose pilot-predicted G1 pass probability at
  3,000 replicates (rev 2.6, design review S2) reaches 0.90; if none does, the ATE of the same fit
  at J10 (the contrast whose floor of 6 S-a registered). `failure_bound=0.01`. The design test
  applies the rule and pins the chosen cell (`ey1` at J20 after the pilot: plug-in G1 pass 0.987, predictive 0.765). A primary red below
  its estimand's floor is consistent with that floor and held by `X54-estimand-floor` as the
  primary below the arm-mean floor; a primary red at or above it is a defect suspect (design
  review 2 S5).
- **Budget**: S-a measured DR-TMLE at about 20 CPU-h for 11 counts (4 to 39) by 2 laws at
  R = 4,000, with the counts 15 to 39 about half of it; 7 counts (8 to 10, 15, 20, 30, 39) by 4
  laws at R up to 6,000 is about 55; the other point families about 12 (stacked includes d5,
  fold-evaluated on the equal laws only); in-sample `LTMLE` 18 counts by 4 laws about 4. Pilot
  about 4. **Declared 80 CPU-h**, run as three shards (DR-TMLE J of 20 and above; DR-TMLE below
  20; everything else) on three runners. The smoke and the pilot re-measure it per family, and a
  projection above 100 CPU-h (1.25 times) returns to this thread (review 3 N2).

### 5.3 S-k2: `few-cluster-arm-means-cross-fitted-ltmle`

- Fit of S-b (`few_cluster_floor_ltmle.py`: five whole-cluster folds capped at J, known
  mechanisms, `QuasiBinomialGLM`) on `equal40` and `unequal40`. The same F1 question: a 150-draw
  probe at J4 and J10 reads each regimen mean's paired ratio on these laws. If an arm reads above
  0.70, an arm-mean variant of the longitudinal law is declared by 5.2's rule (its latent
  coefficient on the untreated path) before the pilot, positives gated on all laws and controls
  on the laws where they are powered.
- Counts 4 to 20 and 30. Arms per `ey_regimen[always]` and `ey_regimen[never]`; the contrast
  reported. Floor and anchor rules of 5.2. Primary: `ey_regimen[always]` at 10 clusters on
  `equal40`, 1,000 replicates, G1 pass probability at least 0.90 from the pilot. Budget: 18
  counts by up to 4 laws by R up to 6,000 at about 0.05 s, about 6 CPU-h; **declared 10 CPU-h**.

### 5.4 Declared consequences (fixed before the runs)

| study | outcome | ships | docs |
| --- | --- | --- | --- |
| S-j | $F < 10$, fixed-bounds arm passes | `CLUSTER_INTERVAL_FLOORS["tmle_stacked"] = F` | inference floor tables and F28's measured-limit row; point-treatment-tmle.md; the S-j evidence page; the S-a page notes the stacked floor moved to S-j |
| S-j | $F < 10$ for the default-bounds configurations, fixed-bounds arm red at some count at or above $F$ | the lowered floor for a known mechanism or `g_bounds="auto"` only (1.2 item 4); user-set bounds keep 10 | the same pages say the floor holds at the default truncation, with the fixed-bounds reading |
| S-j | $F = 10$ | none | the S-j page records each failing count and its cause; F28's stacked row cites S-j |
| S-j | a red at or above 10, no defect found | floor stays 10; `support withdrawn` for that configuration and count | the page and F28 state the reading; no page calls the family certified there |
| S-j | (C) admissible | stacked jackknife option, experimental label, refused below $\max(F, 10)$ | inference.md's jackknife paragraph gains the stacked row |
| S-j | (C) not admissible | refused, 1.3's text | the same paragraph, as refused |
| S-k, S-k2 | $F_m$ below the default for family $f$ | `ARM_MEAN_INTERVAL_FLOORS[f] = F_m` | floor tables gain the arm-mean column; longitudinal-tmle.md "Clusters"; the evidence pages; roadmap (k) row deleted |
| S-k, S-k2 | $F_m$ equals the default | no entry | the pages record the failing counts and causes; F28's table gains the row |
| S-k, S-k2 | a red at or above the default, no defect found | `ARM_MEAN_INTERVAL_FLOORS[f] = F_m` above the default (5.2), or `= FEW_CLUSTER_THRESHOLD` (40) when 39 is red | the pages and F28 state the measured failure at the default |
| S-k | an ATE transfer-check row red at or above its shipped floor that disagrees with the committed cell (S-a's, or S-j's for the stacked family, which registers first) on a failing condition | defect suspect for that shipped floor; diagnose first; with no defect found the family's `CLUSTER_INTERVAL_FLOORS` entry returns to the default (no mechanism-keyed floor exists for those families, review 2 m3) | the family's evidence page and F28 |
| any | a defect found | fix it, redeclare the affected cells, rerun them only | per the fix |

### 5.5 Red readings and owners

- S-j: reds below the floor are held by `X54-cluster-floor` under its existing readings
  (`below floor (availability)`, `below floor (finite-sample)`, `control power`,
  `candidate not non-inferior`); its owner row gains S-j's slug. Reds at or above 10: 5.1.
- S-k, S-k2: a new owner `X54-estimand-floor` with the same four readings, scoped to the cells
  of the two studies below each family's arm-mean floor (`RED_OWNER` in their modules, asserted
  in `owner_ids()`), plus the reading `control unpowered by law` for clause 1 of a control row on an ATE law
  (5.2), declared with its computed power. That reading holds a red control whose only failing
  condition is clause 1 on an ATE law at every count, above the floor included (review 3 m2);
  the owners loop assigns it there, and a test pins that. Any other red at or above the floor is
  not held (5.2, 5.4).
- The committed S-a red that `X54-stacked-d5-redeclaration` holds stays in S-a's artifacts as a
  standing record. This plan declares now, before S-j runs, that on S-j's registration that
  owner row is replaced by a reading of `X54-cluster-floor`, `superseded (study defect)`, for
  exactly that one cell: the cell measured the exact-propensity bounds on a fitted mechanism,
  which 1.1 found to be a study defect at J10, and S-j re-measures the family.
  `REDECLARED_REDS` becomes `SUPERSEDED_REDS` naming that cell and S-j; any other unowned red of
  S-a still raises. The roadmap owner rows and `red_cells.py` are written in the declaration
  commit (review m5).
- S-a's committed primary red `cleverly/floor_unequal_informative_j10/ey_regimen[never]`
  (`red_cells.py:632-636`) is held today as "below the arm-mean floor of 20". Once
  `estimand_floor` reads the new map: if in-sample `LTMLE`'s $F_m$ stays above 10 the reading
  stands, with the floor's value updated in its text (review 2 N1); if $F_m \le 10$, the row is held by `X54-estimand-floor` as `primary sizing`
  only when S-k's property cell for in-sample `LTMLE` `ey_regimen[never]` at J10 on
  `unequal_informative` (fresh draws, R at least 4,000) passes and agrees with S-a's primary by
  the two-sample 99% interval of the coverage difference holding 0; otherwise it is a defect
  suspect and $F_m$ is not lowered to or below 10. This condition is an input to
  `arm_mean_floor` for in-sample `LTMLE` (`contrast_floor` is passed as 15 when it fails), so the
  post-run comparison with the function alone stays the one rule (review 5, outside scope).

### 5.6 Where the runs go

Estimates per `guide/studies.md` "Where a study runs", recorded again in each brief: about 115
CPU-h declared. Cloud: S-j one runner (about 6 h), S-k three shards on three runners (about 7 h
each), S-k2 one runner (about 2.5 h), each about 4 cores, plus about an hour each to set up and
push; five runners in parallel (more than the default four, so the brief asks the coordinator),
about 8 h to the last result; with four runners S-k2 follows S-j on its runner, about 10 h.
Local: the queue holds item 62 to about 19:00 to 21:00Z on 2026-11-28, then item 63 (446 CPU-h,
about 28 h at the measured rate) starts by itself, so a local start waits about 40 h. Cloud.

## 6. Plots and assessment

No new estimator, engine, target or estimand. Two things change what an operation reads:

- The per-estimand floor changes only the parameter status of an arm mean (labelled or not); the
  interval is shown either way. Plots and assessment operations that read the status text
  (`summary`, the forest and estimate plots' "experimental" marker, `assessment.py:6870`'s
  unavailable sentence for a bootstrap below the floor, the bootstrap summary's `cluster_floor`)
  are covered by the existing `few_cluster_estimand_plugin` tests, which section 4's per-estimand
  test extends with an arm mean on each side of its floor and the bootstrap stamp. Unchanged
  otherwise.
- If the stacked jackknife ships as an option, it adds the sweep kind `tmle_stacked_jackknife`
  to `KINDS` (`tests/unit/_capability_sweep_support.py`, beside the `ltmle_jackknife*` kinds at
  3275-3288) and its plot-matrix entry, and answers each plot and each refute, validate and
  sensitivity operation as the `LTMLE` jackknife option does (read its entries; the option
  changes only the variance and reference). If refused, the refusal is a pre-fit raise, covered by
  `tests/unit/test_cluster_jackknife.py` (review m7).

## 7. Docs

- `docs/user-guide/inference.md` (floor text at 190-200; it has no "Few clusters" heading) and
  `docs/technical-reference/inference.md` "Few clusters": floor tables with the arm-mean floors
  and the stacked floor, what a floor certifies (the measured estimand only), and the
  truncation sentence for estimated mechanisms.
- `docs/user-guide/data-design.md:65-70` and `docs/user-guide/longitudinal.md:371-383` (both
  state floors).
- `docs/technical-reference/point-treatment-tmle.md`, `longitudinal-tmle.md` "Clusters",
  `cv-tmle.md` (fold-evaluated arm means), the DR-TMLE page.
- New evidence pages `method-evidence/few-cluster-floor-stacked.md`, `few-cluster-arm-means.md`,
  `few-cluster-arm-means-cross-fitted-ltmle.md`; the validation grid rows; `evidence.md`;
  `method-evidence/few-cluster-floor-tmle.md` (15, 1556: the stacked paragraph points to S-j and
  records that its estimated cells used the exact-propensity bounds);
  `method-evidence/red-cells.md:144-145`; `tests/canonical/few_cluster_floor_tmle/README.md:25`.
- `docs/roadmap.md`: X54 (j) and (k) rows deleted (X54 keeps (h)); the owner rows (609-610) and
  owner prose (501-523) per 5.5; F28's measured-limit row (224) and table;
  `roadmap-delivered.md` gains (j) and (k).
- Notebooks: `docs/examples/cross-fitting.ipynb:1146` links the floor page; check it, and the
  two others that cite few-cluster pages (`discharge-to-readmission.ipynb`,
  `learner-choice.ipynb`), against the new floors. A notebook edit waits for the 0.2.9 release
  thread's go-ahead.
- Prose ledger and docs-impact per CLAUDE.md.

## 8. Order of work

1. Plan review (Opus medium), remediation, repeat until clean.
2. Implementation on `claude/x54-jk` in cleverly-tmle: the law keyword and its pin, the
   arm-mean law probes (recorded in `diag/`), the three study modules with pilots and design
   tests, the bounds witness, the `declared_route` mode, the owner rows, then the package
   per-estimand floor machinery (with `ARM_MEAN_INTERVAL_FLOORS` empty, so it lands with no
   behaviour change until the floors are filled).
3. Run the three pilots here in the cloud (about 5 CPU-h), copy their readings into the modules,
   design review (Opus medium) and remediation, smoke.
4. Implementation review of the code so far, remediation.
5. Four cloud runner briefs; the coordinator starts the runners.
6. Read, register, fill the floors and the jackknife status, docs, post-run tests.
7. Docs review, one cleverly-tmle PR for (j) and (k) together (they share
   `_inference_status.py`, the floor table and the docs pages), merge on green. X54 (h)'s residual
   stays in the roadmap, so the row closes with (j) and (k) delivered.

No dependency on another open row. The 0.2.9 release thread is told before any notebook edit
merges.

## 9. Open questions, with recommended answers

1. **Bounds for the estimated mechanisms.** Recommend `"auto"` for the gated configurations and
   the instrument, with `(0.01, 0.99)` gated on G1 and G2 (5.1). The justification below 10 is
   "measure the estimator that ships", not "remove a defect": `(0.01, 0.99)` has no defect there,
   but it carries bulk slack (median SE/SD 1.08 to 1.12 at J6 to J9 against 1.04 to 1.07 under
   `"auto"`), which would hold clause 2 red for a variance no default fit has. At J10 the red is
   the `1e-9` tail alone, which is a defect. Truncation bias under `"auto"` is published (5.1);
   G2 cannot resolve it (0.03 SD against a 0.25 SD margin), so it is reported, not claimed tested.
2. **d5 inside the floor rule?** Yes (5.1).
3. **One arm-mean floor per family, or one per arm?** One per family, now that each arm has a
   powered control on the arm-mean laws (5.2). The probe points to arm-mean floors above the
   default for the in-sample families, not below it: the study may label arm means that today
   carry no label, which is the point of measuring them.
4. **Rerun the other families' estimated cells at the corrected bounds?** No; S-k's ATE rows on
   the ATE laws are the transfer check (1.4, 5.4).
5. **Owner of the superseded S-a red?** A `superseded (study defect)` reading under
   `X54-cluster-floor` for that one cell, declared now (5.5), and S-a's primary row by 5.5's last
   bullet.
6. **One PR or two?** One (8, step 7).

## 10. Remediation of `plan-review.md` (rev 1 to rev 2)

| finding | fix |
| --- | --- |
| F1 (blocker): `ey0`'s IID control cannot pass on the ATE laws | arm-mean laws with a cluster effect in each arm, probed before the pilot; positives and clause 2 gated on all laws, clause 1 on the arm-mean laws, `control unpowered by law` declared for clause 1 on the rest (5.2, 5.3, 5.5; rev 2.1) |
| F2: no committed arm-mean counterpart at the anchors | stated; counts above the default added; an anchor red sets $F_m$ above the default, shipped through the map; `redeclaration=False` route (5.2, 5.4, 3.2) |
| F3: the `ey_regimen[never]` cell asserted, primary and property can disagree | pass probabilities stated and computed in the design test; the primary moves to a cell expected to pass; `estimand_floor` reads the map; S-a's primary row reading declared (3.1, 5.2, 5.5) |
| F4: the fixed-bounds arm ungated | G1 and G2 gated on it; a red scopes the lowered floor to `"auto"` or a known mechanism (1.2 item 4, 5.1, 5.4); 9.1 rewritten |
| F5: package sites missing | `tmle.py:6821`, `estimator.py:4931-5008` (per-level, policy branch keeps the default), `results.py:1588-1633`, `estimand_floor` listed, with the bootstrap-stamp test (3.1, 4) |
| m1 | binding shares corrected; paired truncation shift reported; G2 margin note (1.1, 5.1, 9.1) |
| m2 | `declared_route(redeclaration=False)` named and tested (3.2) |
| m3 | rule 2 not re-run; rule 4 reduces to option (5.1) |
| m4 | re-resolved bounds in refits kept as the shipped jackknife, stated (3.1) |
| m5 | registry and docs sites added (3.1, 7) |
| m6 | the guard test pins a binding draw (4) |
| m7 | the non-existent kind removed; refusal test named (6) |
| m8 | S-k's ATE rows declared the transfer check, with a consequence (1.4, 5.4) |
| N1, N2 | corrected |

### Rev 2.1: `plan-review-2.md` (0 blockers, 2 majors)

| finding | fix |
| --- | --- |
| major 1: gating controls only on the arm-mean laws dropped clause 2 on the ATE laws | clause 2 gated on every law, clause 1 on the arm-mean laws; `clause_one_laws` keyword with two mutations (5.2) |
| major 2: arm-mean positives sit at G1's threshold at the default; primary at 0.925 | ladders to 30 and 39; declared primary rule with a fallback; $F_m$ predicted in the design test; 9.3 rewritten; budget 45 to 80 CPU-h and three shards (5.2, 5.6) |
| m1: the one committed counterpart | `counterparts={}` for S-k, never chance (5.2) |
| m2: per-law verdict code | `clause_one_laws` named and tested (5.2) |
| m3: "every bound"; mechanism-keyed transfer consequence | scoped to bounds at least as wide as `(0.01, 0.99)`; the transfer consequence returns the family's entry to the default (1.2 item 4, 5.4) |
| m4, N1 | corrected (1.1, 5.5) |
| N2 | the plan names `ARM_MEAN_INTERVAL_FLOORS` and the reader's signature as the code does, and records the early start (1.2 item 3, 3.1) |

### Rev 2.2: `plan-review-3.md` (0 blockers, 1 major)

| finding | fix |
| --- | --- |
| major 1: no named code raises $F_m$ above the default | `arm_mean_floor` with its tests and anchor-cap mutation; the post-run test compares the map with it (3.2, 5.2) |
| m1: `clause_one_laws` on `count_passes` | the clause split lives in `declared_route` and `arm_mean_floor`, keeping the two-shown-draws condition, tested (3.2, 5.2) |
| m2: clause-1 reds on the ATE laws unheld above the floor | `control unpowered by law` holds them at every count, tested (5.5) |
| m3: `point_floor_family` change needed whenever $F < 10$ | listed in 3.1 with a fit test and mutation (1.2 item 4, 3.1, 4) |
| N1 | `FEW_CLUSTER_THRESHOLD` named as the map value (5.2, 5.4) |
| N2 | S-k re-projection rule at 1.25 times (5.2) |
| N3 | reworded (5.2) |

### Rev 2.3: `plan-review-4.md` (0 blockers, 1 major)

| finding | fix |
| --- | --- |
| major 1: S-k's raised floor has no owners; two routes for one family | `arm_mean_floor` takes the rows and returns a `Route` with its own owners loop (reds below $F$ under `X54-estimand-floor`, clause-1-only ATE-law control reds at every count, others `None`), tested with an owners case and a below-anchor mutation; 5.2's "`declared_route` runs with `redeclaration=False` and `counterparts={}`" sentence for S-k is replaced, and that mode serves S-j only (3.2, 5.2) |
| m1: `verdicts` argument and 5.2's `count_passes` sentence | `arm_mean_floor` takes `cells`; the `count_passes` mention is deleted (3.2, 5.2) |
| m2: "defect diagnosed" branch has no input | the function runs only after every red at or above the default has a recorded diagnosis; a recorded defect blocks registration of those cells (3.2) |
| N1 | this row names the owners loop and the replaced 5.2 sentence |

### Rev 2.4: `plan-review-5.md` (0 blockers, 0 majors)

| finding | fix |
| --- | --- |
| m1: the "red at 30 is `None`" test cannot be built | replaced by the clause-1-only ATE control at 30 with a mutation to `None` (3.2) |
| m2: `cells` key lacks the estimand | key is `(configuration, law, estimand, count)`, with an `ey0`-only case (3.2) |
| m3: owner prefix hard-coded | `prefix=` argument (3.2) |
| N1: diagnoses have no structure | the `diagnosis` column of `reds.csv` (3.2) |
| outside scope: 5.5's in-sample `LTMLE` condition vs the post-run test | the condition feeds `arm_mean_floor` as its contrast floor, so the function stays the one rule (5.5) |

### Rev 2.5: implementation departures (`impl-review.md` m4)

| departure | reading |
| --- | --- |
| sizing uses the M5 plug-in rule (4,000 in steps of 400 to 6,000, target 0.95) the committed floor studies use, not the arm-pooled predictive rule of 5.2, which is reported beside it | an optimistic size only adds chance reds, which raise $F_m$: the conservative direction (impl review) |
| S-k2 keeps S-b's laws though the 5.3 probe read regimen-mean ratios 0.64 to 0.81 (above 0.70) | the longitudinal law has no untreated-path latent coefficient to raise; both means read as much dependence as the contrast S-b certified with the same control; clause 1 stays gated on both laws, so a weak control raises the floor (`diag/k2probe/`) |
| 5.1's floor sentence counted the fixed-bounds arm in $F$ | corrected above: it gates its own positive and is reported, as 5.4 row 2 and the code read |

### Rev 2.6: S-k design reviews (`design-review.md`, `design-review-2.md`)

| finding | change |
| --- | --- |
| B1, B2: a transfer red at a shipped floor was a defect suspect on noise (S-a's J8 fold-evaluated control passes with probability 0.65) | a transfer red agreeing with the committed cell on every failing condition (coverage, bias, paired ratio, SE ratio; the two-sample 99% interval holding 0) reads chance; a disagreeing red is a defect suspect (1.4, 5.4). Fewer than two shown draws never agrees; the bias comparison uses SE $\sqrt{1/R + 1/R_c}$. Power at R 6,000 (design review 3): against a 0.02 coverage drop a red is held as chance at most 0.078 (two J6 in-sample cells, 0 elsewhere); against a 0.25 SD bias shift, 0 |
| S1: R sized only from the expected floor | every family sized from the anchor: R 6,000 each, 44.6 CPU-h projected |
| S2: J39 primary weakly informative | 3,000 primary replications; the rule picks `ey1` J20 (5.2) |
| S3: stacked transfer threshold read at call time | S-k registers after S-j, and the stacked transfer cells compare with S-j's (5.4) |
| S5: primary red below the floor had no reading | held by `X54-estimand-floor` as the primary below the arm-mean floor (5.2) |
| N9: 5.5 omitted the chance reading | a transfer red agreeing with its committed cell on every failing condition is held by `X54-estimand-floor` as chance at the registered margin (5.5, by this row) |
