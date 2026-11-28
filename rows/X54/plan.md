# X54 plan, parts (j) and (k): the stacked-family redeclaration and the arm-mean cells

Rev 1, 2026-11-28, cleverly-tmle base `415fca9` (main). The earlier X54 row (parts (a) to (i))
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
(c) rule. Part (k) adds the arm-mean cells: `few-cluster-arm-means` (in-sample, fold-evaluated
and declared-mechanism DR-TMLE point fits, and in-sample `LTMLE`) and
`few-cluster-arm-means-cross-fitted-ltmle`. The stacked arm means come from the (j) study's own
fits. The package gains per-estimand floors for the arm means; every other estimate keeps the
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
  J10 but maximum 438, and the mean-based SE ratio reads 472, 104, 11,393, 1.31, 1.22, 5.42, 1.16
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
  does not move: the tail is conservative. What it breaks is the instrument: clause 2 of the IID
  control (positive SE-ratio upper end at most 1.20) and the paired ratio of clause 1 are means,
  and a handful of SEs of 1e3 to 1e7 dominate them.
- The true propensity of the informative law lies in [0.062, 0.951] (`informative_propensity`;
  20,341 rows): `(0.01, 0.99)` never binds it; `"auto"` (`resolve_g_bounds`,
  `src/cleverly/utils/bounds.py:123`, `5 / (sqrt(n) log n)` at the row count) binds 5.0% of rows
  at J4 (bound 0.214), 0.66% at J6 (0.158), 0.13% at J10 (0.109) and none from J20 (0.067).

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
3. **Part (k), per-estimand floors.** A new mapping `ESTIMAND_INTERVAL_FLOORS:
   Mapping[str, Mapping[str, int]]` in `_inference_status.py`: for each floor family, the
   arm-mean estimands and their measured floor (`ey1`, `ey0` for the point families;
   `ey_regimen[always]`, `ey_regimen[never]` for the two `LTMLE` families, on the measured design
   only, `MEASURED_LONGITUDINAL_DESIGNS`). A family's arm-mean floor is one number for both arms
   (5.4). `unmeasured_estimand_status` (`src/cleverly/inference/cluster.py:751`) and the `LTMLE`
   counterpart (`longitudinal/estimator.py:5087-5140`) read it: an arm mean at or above its
   floor takes no few-cluster label; below it, `few_cluster_estimand_plugin` as today. Every
   other estimate (ATT, ATC, `rr`, `or`, other regimens, curves, coefficients, other designs)
   keeps the default floor. `floor_table()` (`_inference_status.py:322-350`) prints the arm-mean
   floor where it differs from the default.
4. **Status text, support labels.** `MEASURED_CONTRASTS` gains the arm-mean clause where a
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
  that their estimated cells used the exact-propensity bounds (7).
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
  new `ESTIMAND_INTERVAL_FLOORS` and a reader `estimand_interval_floor(family, estimand,
  *, longitudinal)` returning the arm-mean floor or the default; `floor_table()` text.
- `src/cleverly/inference/cluster.py:751` `unmeasured_estimand_status` takes the estimand name
  and family (today it takes only the cluster labels and the status) and compares the
  positive-mass count, in total and per stratum, with `estimand_interval_floor`. Its callers
  (`grep unmeasured_estimand_status src`) pass them; `results.py:1566`,
  `sensitivity/marginal.py:544` and `assessment.py:6870` docstrings follow.
- `src/cleverly/longitudinal/estimator.py:5087-5140` (`measured_contrast`, `measured_design`):
  an arm mean of the always or never static plan, on the measured design, reads the `LTMLE`
  family's arm-mean floor.
- `src/cleverly/inference/cluster_jackknife.py:132-157`: the `tmle_stacked` entry per 1.2 item 2.
  If the option ships, the R5 pre-fit check (each fold holds at least 2 clusters, so
  $J \ge 2V$) stays; below the stacked floor the jackknife is refused as for the `LTMLE`
  options (read the LTMLE path in the same file and mirror it).
- `src/cleverly/_support_rows.py`: `EXEMPT_STUDIES` entries for the three slugs, with the
  declared reason; the t-tier rows that name the floor read the per-estimand floor.

### 3.2 Studies (cleverly-tmle, declared before their runs)

- `tests/studies/few_cluster_floor_stacked.py` (new driver and `StudyRecord`) and
  `few_cluster_floor_stacked_properties.py`, reusing `tests/studies/few_cluster_floor.py`
  (`reference_readings`, `arm_row`, `few_cluster_rule(shown_only=True)`, the candidate rows and
  pooled clause, `control_pass_probability`, `declared_route`) and `few_cluster_floor_tmle.py`'s
  `draw`, `with_noise` and fit construction. New: a `MECHANISM_BOUNDS` table (known: the
  exact bounds, which move no declared value; estimated: `"auto"`), the per-draw tail columns
  (5.2), and `estimands=("ey0", "ey1", "ate")` so the arm means come from the same fit.
- `tests/studies/few_cluster_arm_means.py` (+ `_properties.py`): the in-sample, fold-evaluated
  and DR-TMLE point fits and in-sample `LTMLE`, from `few_cluster_floor_tmle.py`'s fits with
  `estimands=("ey0", "ey1", "ate")` (point; the ATE row is reported, not gated) and the
  `LTMLE` regimen means. Estimated point configurations use `"auto"`, DR-TMLE keeps its declared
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

## 4. Tests (fast tier)

- `tests/unit/test_few_cluster_floor_stacked_design.py`, `..._arm_means_design.py`,
  `..._arm_means_ltmle_design.py`: R per family recomputed from the committed pilot tables,
  predicted reds, control power under both clauses, budget projection, ladders and arms, and
  the declared red readings (as `test_few_cluster_floor_design.py` does).
- Bounds witness: a fixed near-separated draw (J10 replicate 4650 of the S-a property stream, or
  a constructed one) on which the study's estimated configuration at `1e-9` reads SE above 10
  SD and at the declared bounds below 3 SD. Mutation: setting `MECHANISM_BOUNDS["estimated"]`
  back to `G_BOUNDS` fails the witness.
- Known-mechanism guard: the known configurations keep bounds that move no declared value (a
  test that `"auto"` there raises the package's bound refusal, so the table cannot drift).
- Per-estimand status: an in-sample TMLE fit at the arm-mean floor minus one reads
  `few_cluster_estimand_plugin` for `ey1` and not for `ate` (when the contrast floor is lower);
  at the floor, neither. A mutation that reads the contrast floor for arm means fails it. ATT on
  the same fit keeps the default floor. `LTMLE`: an arm mean on an unmeasured design (two nodes,
  in sample) keeps 20.
- `floor_table()` text, `test_inference_status` pins, and the jackknife refusal or option text.
- Post-run (after registration): `declared_outcome` recomputed from the committed rows of each
  study equals the shipped `CLUSTER_INTERVAL_FLOORS["tmle_stacked"]`, `ESTIMAND_INTERVAL_FLOORS`
  and the stacked jackknife status; every red is owned (5.5), any other red raises.
- If the stacked jackknife ships: its sweep kind in `KINDS`
  (`tests/unit/_capability_sweep_support.py`) and the plot result matrix (section 6).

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
- **Configurations** (all gated, one stacked floor family): `stacked_known`, `stacked_estimated`
  on both laws; `stacked_d5_known`, `stacked_d5_estimated` on `unequal_informative`. Estimated
  mechanisms: `GLM(family="binomial")` main terms, `g_bounds="auto"`. Known: the exact
  propensity, bounds `G_BOUNDS` (inert). Change from S-a: d5 is inside the floor rule, because
  the floor is a claim about every stacked fit, and a fit with more covariates is the harder case
  for a fitted mechanism.
- **Reported tail arm** (`stacked_d5_estimated_fixed_bounds` and
  `stacked_estimated_fixed_bounds`, not gated): the estimated configurations refitted on the same
  draws at `(0.01, 0.99)`, the bound convention of `clustered-unequal-cvtmle` and the canonical
  DR-TMLE study. It shows what a user who narrows the truncation gets.
- **Ladder**: J = 4 to 10, 15, 20, 30, 39 for the ATE; arm means at 4 to 10 (below the
  default floor plus the anchor). V = min(5, J).
- **Arms**: as S-a per estimand (`t_reference` positive, `iid_t_control` control,
  `normal_reference`, `t_j_minus_1_reference`, `shown_only` reported), and (C)
  `cluster_jackknife` with (A)'s copy on the first 2,000 draws at J of 10 and above (R5: two
  clusters per fold), for the ATE.
- **Tail readings (reported, per cell; the roadmap's list)**: mean, median and 10%-trimmed SE
  ratio, with 99% bootstrap intervals; the largest SE over the empirical SD and the 99th and
  99.9th percentiles; the share of draws on which any training fold's fitted propensity reached
  a bound (the result's support diagnostics: the fraction of rows truncated, per fold, from
  `result.diagnostics.support()`; the implementation confirms the accessor) and the shown-only
  coverage and SE ratio split by it (near separation); the paired estimated-to-known mean-SE
  ratio on the same draws (the slack of section 2), at every count. These are columns of the
  property rows, read by no verdict.
- **Floor**: plan A 5.8's rule. $F = \min\{J : \text{every count} \ge J \text{ passes}\}$ over
  every gated configuration and law, counts never interpolated; the anchor 10 and every count
  above it must pass. A red at or above 10 is a defect suspect (no further redeclaration route:
  this study is the redeclaration), held only by a recorded no-defect diagnosis and agreement
  with the committed two-covariate known cell of `clustered-few-cluster-tmle` where one exists
  (`agrees_with_committed`); d5 cells and the estimated cells have none, so a red there with no
  defect found withdraws the stacked floor's support at that count, the floor stays 10, and the
  docs say so.
- **Jackknife decision**: plan A 5.7 rules 1, 4 and 5 for the stacked family, admissibility
  count $\max(F, 10)$, clause (i) per cell (99% lower end of the paired gain at least -0.03,
  S7 `coverage_gain_clause`) and clause (ii) pooled per configuration (at least -0.01),
  conjunction over configurations, d5 included. Admissible: option. Not: refused (1.3).
  Calibration counts and lengths are reported; no (B).
- **Expected from the pilot**: d2 cells pass from 7 in S-a (IID controls red to 6); with the
  tail gone the d5 estimated configuration should read SE ratio about 1.07 to 1.10 from J6, so
  the expected floor is 7, and 6 is possible. The design test records the predicted reds.
- **Primary**: stacked d5 estimated at 10 clusters on `unequal_informative`, 1,000 replicates,
  ATE, no comparator (none of the pinned R packages cross-fits with cluster sums,
  `docs/development/method-benchmarking.md`).
- **Budget**: the bounds pilot measured about 0.03 CPU-s per stacked fit (36,000 fits in 263 s
  on 4 processes). 11 counts, 6 gated plus 3 reported fits per draw over the two laws, R up to
  6,000: about 6 CPU-h. (C) at J of 10 and above: $\sum J = 114$ refits by 6 configurations by
  2,000 draws at about 0.03 s, about 11 CPU-h. Pilot about 1. **Declared 25 CPU-h**; the smoke
  re-measures, and a projection above 31 (1.25 times) returns to this thread.

### 5.2 S-k: `few-cluster-arm-means` (part (k), point fits and in-sample LTMLE)

- **Fits and counts** (contrast floor to default, the anchor included):

  | family | configurations | laws | J |
  | --- | --- | --- | --- |
  | `tmle_in_sample` | known, estimated (`"auto"`) | `equal10`, `unequal_informative` | 6 to 10 |
  | `tmle_fold_evaluated` | known, estimated | `equal10` (Fix-4 refusal on unequal sizes) | 8 to 10 |
  | `drtmle_known` | declared mechanism | both | 8 to 10 |
  | `ltmle_in_sample` | the S-a construction (oracle mechanism, study GLM) | both | 6 to 20 |

- **Arms**: per arm-mean estimand, `t_reference` (positive) and `iid_t_control` (control), plus
  the reported arms of S-a. The ATE (point) and the always-versus-never contrast (`LTMLE`) of
  the same fit are reported rows, a cross-check against the registered floors, not gated.
- **Floor per family**: the arm-mean floor is the smallest count from which every count up to
  the anchor passes for **both** arms, every configuration and law. One number per family: a
  user reads the two arms together, and two floors that differ by one count would be a chance
  reading of the same interval. It cannot be below the contrast floor (the fit's status is read
  there first, 1.2 item 3).
- **The known hard cell**: S-a's in-sample `LTMLE` primary read `ey_regimen[never]` at 10
  clusters coverage 0.914 [0.889, 0.935], SE ratio 0.887. The design expects a red there, and
  the floor for in-sample `LTMLE` arm means may stay 20. That is a registered result, not a
  failure of the row.
- **Anchors** (10 point, 20 `LTMLE`): an anchor red is read as S-a's (plan A 5.8, rev 3.7): a
  defect suspect, held as `finite-sample (plug-in sizing)` only with a recorded no-defect
  diagnosis and agreement with the committed arm-mean cell of `clustered-few-cluster-tmle` at
  the same family, law and count (it fits `ey0`, `ey1` and the ATE,
  `clustered_unequal_cvtmle.py:86`), otherwise the default floor loses its support for that
  estimate and the docs say so.
- **Controls**: the IID control's power for arm means is unknown (the cluster effect on one arm
  can differ from the effect on the difference); the pilot gives it under both clauses, and a cell
  whose power cannot reach 0.90 is a predicted red with reading `control power`.
- **Primary**: in-sample `LTMLE` `ey_regimen[never]` at 10 clusters, `unequal_informative`,
  1,000 replicates, on this study's stream (fresh draws of the S-a primary's cell).
- **Budget**: S-a measured DR-TMLE at about 20 CPU-h for 11 counts by 2 laws at R = 4,000, so
  3 counts at R up to 6,000 is about 8; in-sample and fold-evaluated about 3; in-sample `LTMLE`
  15 counts by 2 laws at about 0.03 s, about 2. Pilot about 1.5. **Declared 20 CPU-h**.

### 5.3 S-k2: `few-cluster-arm-means-cross-fitted-ltmle`

- Law, sizes and fit of S-b (`few_cluster_floor_ltmle.py`: `equal40`, `unequal40`, five
  whole-cluster folds capped at J, known mechanisms, `QuasiBinomialGLM`). Counts 4 to 20.
  Arms per `ey_regimen[always]` and `ey_regimen[never]`; the contrast reported. Primary 10
  clusters `equal40`, 1,000 replicates. Budget: 17 counts by 2 laws by R up to 6,000 at about
  0.05 s, about 3 CPU-h; **declared 5 CPU-h**.

### 5.4 Declared consequences (fixed before the runs)

| study | outcome | ships | docs |
| --- | --- | --- | --- |
| S-j | $F < 10$ | `CLUSTER_INTERVAL_FLOORS["tmle_stacked"] = F` | inference.md floor table and the measured-limit row of F28; point-treatment-tmle.md; the S-j evidence page; the S-a evidence page notes the stacked floor moved to S-j |
| S-j | $F = 10$ | none | the S-j page records each failing count and its cause; F28's stacked row cites S-j |
| S-j | a red at or above 10, no defect found | floor stays 10 without a certified anchor for the failing configuration | the page and F28 state the reading; no page calls the family certified from 10 |
| S-j | (C) admissible | stacked jackknife option, experimental label, refused below $\max(F, 10)$ | inference.md "Cluster jackknife" gains the stacked row |
| S-j | (C) not admissible | refused, 1.3's text | the same row, as refused |
| S-k, S-k2 | arm-mean floor $F_m <$ default for family $f$ | `ESTIMAND_INTERVAL_FLOORS[f] = {arms: F_m}` | inference.md floor table gains the arm-mean column; longitudinal-tmle.md "Clusters"; the evidence pages; roadmap (k) row deleted |
| S-k, S-k2 | $F_m$ = default | no entry | the pages record the failing counts and causes; F28's table gains the row |
| any | a defect found | fix it, redeclare the affected cells, rerun them only | per the fix |

### 5.5 Red readings and owners

- S-j: reds below the floor are held by `X54-cluster-floor` under its existing readings
  (`below floor (availability)`, `below floor (finite-sample)`, `control power`,
  `candidate not non-inferior`); its owner row gains S-j's slug. Reds at or above 10: 5.1.
- S-k, S-k2: a new owner `X54-estimand-floor` with the same four readings, scoped to the
  arm-mean cells of the two studies (`RED_OWNER` in their modules, asserted in `owner_ids()`).
- The committed S-a red that `X54-stacked-d5-redeclaration` holds stays in S-a's artifacts as a
  standing record. On registration of S-j, that owner row is replaced by a reading of
  `X54-cluster-floor`, `superseded (study defect)`, for exactly that one cell: the cell measured
  the exact-propensity bounds on a fitted mechanism, which 1.1 found to be a study defect, and
  S-j re-measures the family. `REDECLARED_REDS` becomes `SUPERSEDED_REDS` naming that cell and
  S-j; any other unowned red of S-a still raises.

### 5.6 Where the runs go

Estimates per `guide/studies.md` "Where a study runs", recorded again in each brief: total about
50 CPU-h declared. Cloud: one runner per study, about 4 cores each, S-j about 6 h, S-k about 5
h, S-k2 about 1.5 h, plus about an hour each to set up and push; all three in parallel, about 7 h
to the last result. Local: the queue holds item 62 to about 19:00-21:00Z on 2026-11-28, then item
63 (446 CPU-h, about 28 h at the measured rate) starts by itself, so a local start waits about
40 h. Cloud.

## 6. Plots and assessment

No new estimator, engine, target or estimand. Two things change what an operation reads:

- The per-estimand floor changes only the parameter status of an arm mean (labelled or not); the
  interval is shown either way. Plots and assessment operations that read the status text
  (`summary`, the forest and estimate plots' "experimental" marker, `assessment.py:6870`'s
  unavailable sentence for bootstrap below the floor) are covered by the existing
  `few_cluster_estimand_plugin` tests, which the per-estimand floor test (4) extends with an
  arm mean on each side of its floor. Unchanged otherwise.
- If the stacked jackknife ships as an option, it adds the sweep kind
  `tmle_stacked_jackknife` to `KINDS` and its plot-matrix entry, and answers each plot and each
  refute, validate and sensitivity operation as the in-sample `LTMLE` jackknife option does
  (read its entries; the option changes only the variance and reference). If refused, the
  existing `tmle_jackknife_refit_withheld` kind and the refusal kind cover it.

## 7. Docs

- `docs/user-guide/inference.md` and `docs/technical-reference/inference.md` "Few clusters":
  floor table with the arm-mean floors and the stacked floor, what a floor certifies (the
  measured estimand only), and a sentence that the estimated-mechanism cells of the stacked
  family use the default truncation, with the tail reading for narrowed bounds.
- `docs/technical-reference/point-treatment-tmle.md`, `longitudinal-tmle.md` "Clusters",
  `cv-tmle.md` (fold-evaluated arm means), the DR-TMLE page.
- New evidence pages `method-evidence/few-cluster-floor-stacked.md`,
  `few-cluster-arm-means.md`, `few-cluster-arm-means-cross-fitted-ltmle.md`; the validation
  grid rows; `evidence.md`; the S-a page's stacked paragraph points to S-j and records that its
  estimated cells used the exact-propensity bounds.
- `docs/roadmap.md`: X54 (j) and (k) rows deleted (X54 keeps (h)); the two red-owner rows per
  5.5; F28's measured-limit table; `roadmap-delivered.md` gains (j) and (k).
- Notebooks: `docs/examples/cross-fitting.ipynb:1146` links the floor page; check it, and the
  two others that cite few-cluster pages, against the new floors. A notebook edit waits for
  the 0.2.9 release thread's go-ahead.
- Prose ledger and docs-impact per CLAUDE.md.

## 8. Order of work

1. Plan review (Opus medium), remediation, repeat until clean.
2. Implementation on `claude/x54-jk` in cleverly-tmle: the three study modules with pilots and
   design tests, the bounds witness, then the package per-estimand floor machinery (behind the
   current values, so it lands with no behaviour change until the floors are filled).
3. Run the three pilots here in the cloud (about 3.5 CPU-h), copy their readings into the
   modules, design review (Opus medium) and remediation, smoke.
4. Implementation review of the code so far, remediation.
5. Three cloud runner briefs, the coordinator starts the runners.
6. Read, register, fill the floors and the jackknife status, docs, post-run tests.
7. Docs review, one cleverly-tmle PR for (j) and (k) together (they share
   `_inference_status.py`, the floor table and the docs pages), merge on green, close the row
   only if X54 (h) is also done; otherwise the row closes with (j) and (k) delivered and (h)
   stays in the roadmap.

No dependency on another open row. The 0.2.9 release thread is told before any notebook edit
merges.

## 9. Open questions, with recommended answers

1. **Bounds for the estimated mechanisms: `"auto"` or `(0.01, 0.99)`?** Recommend `"auto"`
   gated, `(0.01, 0.99)` reported. `"auto"` is the shipped default, so the floor certifies what a
   user's fit does; it binds the true propensity on at most 0.7% of rows from J6, and the bias
   gate charges that to the estimator. `(0.01, 0.99)` is estimand-neutral but leaves a
   conservative tail at J6 to J8 (SE ratio 1.18 to 1.37 in the pilot) that would hold clause 2 red
   for a reason no user meets by default. A reviewer worried that `"auto"` is the convenient
   choice should weigh that the convenient choice for passing is neither: it is the one that
   matches the default, and the reported arm publishes the other.
2. **d5 inside the floor rule?** Recommend yes (5.1): the floor claims every stacked fit.
3. **One arm-mean floor per family, or one per arm?** Recommend one per family (5.2).
4. **Rerun the other families' estimated cells at the corrected bounds?** Recommend no (1.4).
5. **Owner of the superseded S-a red?** Recommend a `superseded (study defect)` reading under
   `X54-cluster-floor` for that one cell (5.5), not a standing separate owner.
6. **One PR or two?** Recommend one (8, step 7).
