# X54 plan, part (l): interval floors for the other estimates of the floor families

Rev 1, 2026-11-29

cleverly-tmle base `69f2ff1e7` (main). Every `file:line` below is at that commit. Roadmap:
`docs/roadmap.md` X54 row (l) (line 1256), the owner rows `X54-cluster-floor` and
`X54-estimand-floor` (616-617, prose 493-531), F28 (2536-2591), "Eligibility" and "Definition of
done". Earlier X54 plans, cited as "plan A" (parts (a) to (i), `git show a591619:rows/X54/plan.md`)
and "plan JK" (parts (j) and (k), `git show 2e67dd2:rows/X54/plan.md`, with its reviews at the
same commit). Pilots of this plan: `rows/X54/diag/l-pilot/` (README there).

## Summary

A floor family's floor certifies one contrast; part (k) certified the two arm means. Every other
estimate of a floor-family fit reads the default floor (10 for a point fit, 20 for `LTMLE`) under
`few_cluster_estimand_plugin`. Part (l) measures every other estimate that the six floor families
compute with clusters, sets one floor per family and estimate kind (and, for `LTMLE`, per panel
design) from registered cells, and ships them in two tables that replace
`ARM_MEAN_INTERVAL_FLOORS` and `MEASURED_LONGITUDINAL_DESIGNS`. Three studies:
`few-cluster-point-estimands` (S-l1: ATT, ATC, `rr`, `or`, working-model coefficients of the
point families), `few-cluster-longitudinal-designs` (S-l2: static contrasts, static plan means,
dynamic-rule means and rule contrasts, survival and competing-risk curves, on a grid of 28 panel
designs, for both `LTMLE` families) and `few-cluster-longitudinal-msm` (S-l3: `LTMLE` working-model
coefficients on the same grid). The estimates the code refuses for these families need no cells
(1.1). No new theory (decided; the cluster-as-unit argument holds at every count). Cells can lower
a floor below the default or raise it above (the in-sample ATT pilot reads 0.905 at 10 clusters,
so its floor is predicted to rise).

## 0. Sources read

No new published source. The theory is plan A section 2.1 (the cluster-as-unit influence-curve
argument and its references, among them Wang, Park, Small and Li 2024, accepted manuscript
PMC11795269) and plan JK section 2, which this plan does not reopen. Code and committed artifacts
read at `69f2ff1e7`:

| source | locator | what it gives |
| --- | --- | --- |
| `src/cleverly/_inference_status.py` | 115-249, 284-414, 417-455, 940-1030, 1380-1383 | the floors, the floor families, `estimand_interval_floor`, `floor_table`, the two status records |
| `src/cleverly/inference/cluster.py` | 751-815 | `unmeasured_estimand_status`, the one place a parameter status is set from a floor |
| `src/cleverly/estimators/tmle.py` | 844-972, 3470-3493, 3545-3560, 4019-4027, 7016-7036 | the fold-evaluated cluster refusal, the nonlinear `cv_evaluation` refusal, the bootstrap floors, the per-name point status |
| `src/cleverly/estimators/drtmle.py` | 478-500, 1049-1051, 1818-1831 | the `DRTMLE` refusals of `msm=` and of ATT and ATC |
| `src/cleverly/longitudinal/estimator.py` | 4975-5220, 5221-5292, 5295, 5658-5708, 5972 | the per-level and per-contrast `LTMLE` status, `measured_contrast`, `measured_design`, `_static_arm`, the policy branch, the MSM status, the `msm=`/`reference=` refusal |
| `src/cleverly/inference/results.py` | 1544-1650 | the bootstrap summary's `estimand_floors` stamp |
| `src/cleverly/_support.py` | 495-559, 1146-1190 | the floor family and dependence tier of a support key |
| `src/cleverly/sensitivity/marginal.py`, `inference/cluster_jackknife.py`, `assessment.py` | 545-560; 600-615; 6921 | the operations that read `few_cluster_estimand_plugin` |
| `tests/studies/few_cluster_floor.py` | 268-317, 1204-1225, 1753-1771, 1968-2120, 2127-2196 | the readings, the red readings, `estimand_floor`, `arm_mean_floor`, the pass-probability helpers |
| `tests/studies/few_cluster_arm_means.py`, `few_cluster_arm_means_ltmle.py`, `few_cluster_floor_tmle.py`, `few_cluster_floor_ltmle.py`, `clustered_unequal_laws.py`, `clustered_longitudinal_laws.py` | module docstrings and constants | the part (k) design this plan reuses, the laws and fits |
| committed `tests/canonical/few_cluster_arm_means*/properties.csv`, `pilot-timing.csv` | summarized by script | arm-mean coverage by family and count (5.0), per-fit CPU seconds |

## 1. Scope

### 1.1 What the floor families compute with clusters

Established by reading the code and by the probes in `diag/l-pilot/` (`probe.py`, `probe_l2.py`,
`probe_l4.py`, `probe_crd.py`), each a fit at 8 clusters, between the contrast floors and the
defaults. Every estimate computed reads `few_cluster_estimand_plugin` today, from
`tmle.py:7023-7034` (point) and `estimator.py:5038-5060`, `5185-5200`, `5703-5708` (`LTMLE`).

| estimate | in-sample `TMLE` | stacked `TMLE` | fold-evaluated `TMLE` | declared-mechanism `DRTMLE` | in-sample `LTMLE` | cross-fitted `LTMLE` |
| --- | --- | --- | --- | --- | --- | --- |
| ATT, ATC | computed | computed | computed only when every positive-mass cluster holds the same treated (ATT) or control (ATC) mass; otherwise refused, `fold_evaluated_cluster_refusal` (`tmle.py:844-972`, raised at 3555-3560) | refused, `drtmle.py:1818-1831` (F5) | n/a | n/a |
| `rr`, `or` | computed | computed | refused, `tmle.py:3470-3493` (X61) | computed | n/a | n/a |
| point working-model coefficients `msm[...]` | computed | computed | refused, `tmle.py:3470-3493` (X61) | refused, `drtmle.py:1049-1051` via `drtmle_axis_refusal` (478-500, X50) | n/a | n/a |
| another static contrast, a static plan mean on another design | n/a | n/a | n/a | n/a | computed | computed |
| dynamic-rule mean, rule against a static plan | n/a | n/a | n/a | n/a | computed | computed |
| survival risks and contrasts, competing-risk incidences and contrasts | n/a | n/a | n/a | n/a | computed | computed |
| `LTMLE` working-model coefficients `msm_regimen[...]` (no `reference=`, `estimator.py:5972`) | n/a | n/a | n/a | n/a | computed | computed |
| three-level nodes, more nodes, other censoring | n/a | n/a | n/a | n/a | computed | computed |

The refused cells need no measurement: the estimate does not exist for that fit. Their refusal
texts already name the missing construction and the roadmap item. A composition that a later row
unlocks (X61, F5, X50) reads the default floor of its kind until a study measures it; section 3.1
makes that the code's behaviour, not a silent inheritance.

### 1.2 What ships

1. **Two floor tables** in `_inference_status.py`, keyed by estimate kind (3.1):
   `POINT_ESTIMAND_FLOORS[(family, kind)]` and `LONGITUDINAL_ESTIMAND_FLOORS[(family, design,
   kind)]`. They replace `ARM_MEAN_INTERVAL_FLOORS` (202-209), `ARM_MEAN_POINT_ESTIMANDS` (191) and
   `MEASURED_LONGITUDINAL_DESIGNS` (246-249), whose shipped values move into them unchanged
   (fold-evaluated arm means 8, `DRTMLE` 15, in-sample `LTMLE` 12, cross-fitted 9; the two `LTMLE`
   contrast floors 6 and 4 on their designs). `CLUSTER_INTERVAL_FLOORS` (179-188) stays the
   fit-level floor and the point ATE floor.
2. **Point kinds**, for a binary point treatment: `arm_mean` (`ey0`, `ey1`), `att`, `atc`, `rr`,
   `or`, `msm_identity`, `msm_log`, `msm_logit` (every coefficient of a working model with that
   link). Entries from S-l1 for every (family, kind) the family computes (1.1).
3. **Longitudinal kinds**, per panel design: `contrast` (a static plan against the reference
   static plan), `arm_mean` (a static plan's mean, risk or incidence at every horizon),
   `rule_mean` and `rule_contrast` (a known deterministic dynamic rule's level, and the rule
   against the reference static plan), `msm_identity`, `msm_log`, `msm_logit`. A **design** is
   `PanelDesign(nodes, levels, censoring, outcome)`: 1 to 3 treatment nodes, 2 or 3 levels at
   every node, censoring `"none"` or `"every_node"`, outcome `"end"` (one end-of-study outcome),
   `"survival"` or `"competing"`. The grid is the 12 end-of-study designs (1, 2 or 3 nodes by 2 or
   3 levels by the two censoring patterns) and 16 curve designs (2 or 3 nodes by 2 or 3 levels by
   the two censoring patterns, for each curve outcome): 28 designs. Entries from S-l2 (the four
   non-MSM kinds) and S-l3 (the three MSM kinds) for both `LTMLE` families on every design.
4. A floor may lie below the default or above it, up to `FEW_CLUSTER_THRESHOLD` (40) when the top
   count fails (plan JK 5.2). Below its floor an estimate takes `few_cluster_estimand_plugin`.
5. Status texts, `floor_table()`, the bootstrap stamp and the support rows read the tables (3.1).
   The three studies join `EXEMPT_STUDIES` (`_support_rows.py:7491`) with the reason the arm-mean
   studies carry (7533-7548): they set floors the t-tier rows read, and their reds are held.

### 1.3 What keeps the default floor, and the docs claim

Each item below keeps the default floor of its kind, and the inference reference's Clusters
section says so in the words given.

- The refused compositions of 1.1. Claim: "not computed for this fit (the refusal names the
  missing construction)".
- A design outside the grid: 4 or more treatment nodes, 4 or more levels, nodes with different
  level counts, a held treatment, a non-categorical node, censoring at some nodes but not all, or
  a repeated (non-absorbing) outcome. Claim: "outside the measured designs (1 to 3 nodes, 2 or 3 levels at every
  node, no censoring or censoring at every node, an end-of-study, survival or competing-risk
  outcome)". The code reads the design from the data (`panel_design`, 3.1), so the claim and the
  status agree by construction.
- A regimen that is not a static plan or a known deterministic rule: a stochastic node, a learned
  rule, a shift or other modified policy, and an IPSI. Claim: "not a measured regimen kind". They
  are not in part (l)'s list; open question 2.
- `variance="policy_weighted"` (`estimator.py:5059-5069`, `_policy_estimates` 5295), whose
  variance is a different construction. Claim as today. Open question 2.
- A multi-arm point treatment (names `att[...]`, `ey[...]`), the population-intervention targets
  (`ey_obs`, `par`, `paf`), policies and IPSI, the effect-modification projections, and stratum
  estimates. Not in part (l)'s list; open question 2.
- Every fit outside the six floor families (SDR, IPSI, structural fits, repeated splits, AIPTW,
  C-TMLE, a stacked fit with a narrower fixed truncation bound): its whole fit already reads the
  default (`point_floor_family`, `longitudinal_floor_family`, 284-356). Unchanged.

### 1.4 Out of scope

X54 part (h) (adaptive learners) and F28 (below 4 clusters); the shipped contrast and arm-mean
floors (decided; S-l2's transfer cells can only raise an `LTMLE` entry on the measured design,
5.4); new theory.

## 2. Theory

The estimands, identification and efficient influence curves are those of the shipped
estimators; the cluster-as-unit variance sums each estimate's influence curve within cluster and
reads $t_{J-2}$ (plan A 2.1). What changes from the measured contrast is only the curve whose
cluster sums the interval reads, which is why each kind needs its own cells.

| kind | estimand | influence curve (per row, summed within cluster) | smooth at the truth? | remainder |
| --- | --- | --- | --- | --- |
| ATT | $E[Y^1 - Y^0 \mid A = 1]$ | $\{A - (1-A) g/(1-g)\}(Y - \bar Q_A)/p + A(\bar Q_1 - \bar Q_0 - \psi)/p$, $p = P(A=1)$ | yes for $p \in (0,1)$ and $g < 1$ | second order: products of $g_n/(1-g_n) - g/(1-g)$ and $\bar Q_n - \bar Q$, plus $(p_n - p)^2$ |
| ATC | $E[Y^1 - Y^0 \mid A = 0]$ | the mirror image | yes for $g > 0$ | as ATT |
| `rr` | $\log(\psi_1/\psi_0)$ (interval on the log scale, `influence.py` scale `"ratio"`) | $D_1/\psi_1 - D_0/\psi_0$ | yes for $\psi_a > 0$ | the arm-mean remainders plus a quadratic delta-method term |
| `or` | $\log\{\psi_1/(1-\psi_1)\} - \log\{\psi_0/(1-\psi_0)\}$ | $D_1/\{\psi_1(1-\psi_1)\} - D_0/\{\psi_0(1-\psi_0)\}$ | yes for $\psi_a \in (0,1)$ | as `rr` |
| point MSM | $\beta$ solving $\sum_a E[h\,\phi(a,V)\{\bar Q(a,W) - m(\phi\beta)\}] = 0$ | $M^{-1}\sum_a h\,\phi(a,V)\,\{\text{arm } a \text{ curve}\}$, $M$ the derivative in $\beta$ | yes, $M$ invertible, known $\phi$, $h$ (the code refuses estimated ones) | second order, plus quadratic in $\beta_n - \beta$ for the log and logit links |
| static plan mean, static contrast | $E[Y^{\bar a}]$ and differences | the sequential-regression curve of each plan | yes under positivity | the sum over nodes of products of mechanism and regression errors |
| rule mean, rule contrast | $E[Y^{d}]$ for a known rule $d(\bar L)$ | the same curve with the rule's indicators | yes: the rule is known, so its indicator is not estimated | as static plans |
| survival risk, competing incidence | $P(T^{\bar a} \le t)$, $P(T^{\bar a} \le t, \text{cause } k)$ at each horizon | the per-horizon curves | yes | as static plans |
| `LTMLE` MSM | $\beta$ of a known working model over regimens (and horizons) | $M^{-1}$ times the design-weighted sum of the regimen curves | yes | as point MSM |

**Linear-remainder verdict.** No kind has the linear-remainder form of
`guide/linear-remainder-audit.md`. TMLE and `LTMLE` fit no reduced regression on an estimated
index, so every kind above has a product (second-order) remainder, and the ratios and links add
only quadratic delta-method terms. `DRTMLE` is the one estimator whose remainder is linear in one
nuisance's error, and its floor family is the declared-mechanism one
(`point_floor_family`, `_inference_status.py:325-330`), where that term vanishes; `rr` and `or`
are smooth functions of its two arm means, so by the chain rule their remainder inherits the
vanishing term. An estimated-mechanism `DRTMLE` stays outside every family (default floor), so
this row adds no non-H1 cell.

No non-smooth target: the ratios need the arm means inside $(0, 1)$, and the laws keep every arm
mean in $[0.2, 0.8]$ (a design test, 4). The rule indicator is a known function of the observed
history. Finite-sample behaviour of the $t_{J-2}$ interval is what differs by kind: a contrast
cancels part of a cluster effect, an arm mean carries it in full (plan JK 2; inference.md 674-680),
an ATT reweights clusters by their treated share, a log ratio is skewed at small $J$ (S-l1 pilot:
in-sample `rr` SE ratio 0.65 at 6 clusters with coverage 0.960), and a design with more nodes or
levels puts more mass in the inverse cumulative propensity weights. These are measurements, not
theory.

## 3. Code

### 3.1 Package

- **`src/cleverly/_inference_status.py`.**
  - `POINT_ESTIMAND_KINDS`, `LONGITUDINAL_ESTIMAND_KINDS` (frozensets of the kind names of 1.2).
  - `PanelDesign` (frozen dataclass: `nodes: int`, `levels: int`, `censoring: Literal["none",
    "every_node"]`, `outcome: Literal["end", "survival", "competing"]`) and `MEASURED_DESIGNS`
    (the 28 grid designs).
  - `POINT_ESTIMAND_FLOORS: Mapping[tuple[str, str], int]` and
    `LONGITUDINAL_ESTIMAND_FLOORS: Mapping[tuple[str, PanelDesign, str], int]`, with an entry for
    **every measured key, including one whose floor equals the default** (so the table records
    what was measured, and a lookup of a measured key never falls through; 4). Filled at
    registration; until then they hold only the shipped values of 1.2 item 1, so the refactor PR
    changes no behaviour.
  - `estimand_interval_floor(family, kind, *, design=None, longitudinal)` replaces the
    `arm_mean: bool` signature (381-414): the table entry when the key is present, else the
    default of the kind. `kind=None` (an estimate with no kind) reads the default. The fit's
    status is read at the family floor first (`cluster.py:751-815` keeps that), so an entry below
    the family's contrast floor is unreachable; a registry test asserts every entry is at least
    the family floor.
  - `MEASURED_CONTRASTS` (225-244) and the two status records (940-1030): the reason names the
    tables and the three new studies beside the arm-mean ones; the `LTMLE` sentence on unmeasured
    designs names `MEASURED_DESIGNS`. `floor_table()` (417-455) prints each family's contrast floor
    and "per-estimate floors: POINT_ESTIMAND_FLOORS and LONGITUDINAL_ESTIMAND_FLOORS
    (docs/technical-reference/inference.md, Clusters)" instead of listing every entry: with 28
    designs by 7 kinds the clause would run to hundreds of numbers inside every status text (open
    question 3).
  - `MEASURED_LONGITUDINAL_DESIGNS`, `ARM_MEAN_INTERVAL_FLOORS`, `ARM_MEAN_POINT_ESTIMANDS` are
    removed and their callers updated (no compatibility aliases, CLAUDE.md).
- **`src/cleverly/estimators/tmle.py`.** `point_estimand_kind(name, *, binary, msm_link)` (new,
  beside the status hook): `ey0`/`ey1` give `arm_mean`; `att`, `atc`, `rr`, `or` give themselves;
  stem `msm` gives `msm_<link>`; any other name, and any name on a non-binary treatment, gives
  `None`. `estimand_status` (7023-7034) reads `estimand_interval_floor(family,
  point_estimand_kind(...))`; the ATE keeps the fit status. The MSM link is already read at 7985.
  The bootstrap's `estimand_floors` (4019-4027) becomes the map of every reported name to its own
  floor where it differs from the default.
- **`src/cleverly/longitudinal/estimator.py`.**
  - `panel_design(data) -> PanelDesign | None` replaces `measured_design` (5245-5280): `None` for a
    held treatment, a non-categorical node, a level set other than `{0, ..., L-1}` with the same
    `L` at every node, censoring present at some nodes and absent at others (read from the data's
    censoring columns per node, not from `has_censoring`, 2393), a repeated outcome, or more than
    3 nodes or levels.
  - `regimen_kind(regimen) -> Literal["static", "rule"] | None` generalizes `_static_arm`
    (5282-5292): `"static"` for a `Regimen` whose every value is a level, `"rule"` for a
    `DynamicRegimen` declared `rule_kind="known"` with deterministic node rules, `None` otherwise
    (stochastic nodes, learned rules, policies).
  - `_estimates` (4975-5220): `general` and `arm_general` (5038-5060) become a per-estimate status
    read from `LONGITUDINAL_ESTIMAND_FLOORS[(family, design, kind)]` with the kind from the level's
    `regimen_kind` (`arm_mean` or `rule_mean`) or the contrast's pair (`contrast` for static
    against static, `rule_contrast` for rule against static, `None` for rule against rule). The
    curve case (`reports_curve`) reads the same table under its curve design, so the
    `not data.reports_curve` guard (5048) goes. `floors[name]` (5136-5139) records every
    non-default floor for the bootstrap.
  - **The contrast composition.** Today an unmeasured contrast also takes the statuses of its two
    levels (5185-5187), and only the measured contrast reads its levels at the family floor
    (5175-5184). With per-kind floors a contrast's floor can lie below its levels' (a cluster
    effect partly cancels), so every contrast with a kind reads its two levels at **its own**
    floor, as the measured branch does now, and keeps the levels' non-floor statuses (constant
    node, out of range) through `precedent_status`. A contrast with no kind keeps today's rule.
    `measured_contrast` (5221-5243) is removed.
  - `_msm_estimates` (5658-5708): the coefficient status reads `msm_<link>` on the fit's design.
  - `_policy_estimates` (5295) keeps `general` at the default floor (1.3).
- **`src/cleverly/inference/cluster.py:751-815`.** No logic change; the docstring names the
  tables. **`inference/results.py:1544-1650`.** Docstring of `estimand_floors`.
  **`sensitivity/marginal.py:545-560`, `assessment.py:6921`, `cluster_jackknife.py:600-615`.**
  Docstrings only: they test the status, not the floor.
- **`src/cleverly/_support.py`, `_support_rows.py`.** `interval_floor` (529-543) stays the fit
  floor. The t-tier support rows that read `ARM_MEAN_INTERVAL_FLOORS` read the tables; the
  `EXEMPT_STUDIES` entries of 1.2 item 5.

### 3.2 Studies (cleverly-tmle, declared before their runs)

- **`tests/studies/few_cluster_floor.py`.** `arm_mean_floor` (1968) generalizes to
  `kind_floor(cells, *, family, kind, anchor, contrast_floor, ladder, owner, prefix,
  clause_one_laws, lost)`: the same rule (the smallest ladder count, at least the contrast floor,
  from which every count passes for every estimate of the kind, every configuration and law; a red
  at or above the anchor raises it; a red at 39 gives 40; never chance; the same owners loop).
  `clause_one_laws` becomes a per-kind mapping. `arm_mean_floor` becomes a call of it with
  `kind="arm_mean"`, so the committed S-k and S-k2 post-run tests keep passing unchanged (a test
  pins that their registered floors are reproduced). `estimand_floor` (1753-1771) reads the
  tables by kind and design.
- **`tests/studies/clustered_unequal_laws.py`.** Two keywords on `informative_mean` and
  `draw_informative`, both defaulting to the registered values so every committed draw is
  unchanged (a pin test): the cluster covariate coefficients `share_propensity` (0) and
  `share_outcome` and `share_modifier` (0), and `design="bernoulli" | "complete"` (complete
  randomization of exactly half of each equal-size cluster). Exact truths for ATT, ATC and the
  point MSM coefficients (5.1).
- **`tests/studies/clustered_panel_laws.py`** (new): the panel law of 5.2 with exact truths for
  every regimen, horizon, cause and working model of the grid.
- **`tests/studies/few_cluster_point_estimands.py`** (+ `_properties.py`), **`few_cluster_
  longitudinal_designs.py`** (+ `_properties.py`), **`few_cluster_longitudinal_msm.py`** (+
  `_properties.py`): `StudyRecord`s, pilots writing `pilot-*.csv` as the arm-mean studies do, new
  slugs and named seed streams (`stream_seed(STUDY, ...)`), `--shard` support for S-l2 and S-l3,
  `DIFFERENTIAL_BUDGET`, `SYNTHETIC_MODULES`/`UNCOMMITTED_MODULES` registration, tier entries in
  `tests/tiers.py` within `tests/ci-budget.json`, and areas in `tests/docs_map.py`.
- **`tests/studies/evidence/red_cells.py:730`.** The `X54-estimand-floor` keys gain the three
  slugs (5.4).

## 4. Tests (fast tier)

Each check names the component that can vanish at the truth and the witness or mutation that
catches it.

1. **Kind classification.** `point_estimand_kind` and `regimen_kind` on every name and regimen the
   probes produced; a multi-arm `att[1 vs 0]`, a stochastic regimen and a learned rule return
   `None`. Mutation: classifying by stem alone (so `att[...]` reads `att`) fails.
2. **No silent fallback.** For every key of both tables, a constructed clustered fit at the
   entry's count minus one reads `few_cluster_estimand_plugin` for that estimate and, at the
   entry's count, the fit's status. Because the tables hold measured keys equal to the default
   too, a second control patches each entry to the fit's count plus one and asserts the status
   flips; a lookup that falls back to the default ignores the patch and fails. The same pair runs
   on the bootstrap stamp (`cluster_floor` names the entry, `results.py:1645`).
3. **Design key.** `panel_design` on one panel per factor value; mutations that ignore levels,
   read `has_censoring` instead of per-node censoring, or ignore the outcome type each make a
   fit read another design's entry and fail. A panel censored at one node of two returns `None`.
4. **Contrast composition.** A rule-against-never contrast whose kind floor is below the rule
   mean's floor, at a count between them, keeps the fit status while the rule mean is labelled.
   Mutation: restoring the level-status precedence (5185-5187) labels it and fails. A constant-node
   level still passes its status to the contrast (witness on a constructed constant node).
5. **MSM link.** A logit working model reads `msm_logit` and an identity one `msm_identity`, on a
   fit where the two entries differ; mutation ignoring the link fails.
6. **Registry.** Every table entry is at least its family's contrast floor and at most 40; every
   family-kind pair of 1.1 marked computed has a key once registered; no key names a refused
   composition.
7. **Laws.** Each new law's truths against a Monte Carlo of $4 \times 10^6$ rows within 4 MC
   standard errors. Nonzero witnesses: on the treated-share law $|\mathrm{ATT} - \mathrm{ATC}| \ge
   0.02$, so a swapped truth key fails by more than 10 bias SEs at $R = 6{,}000$; dropping $V$
   from the truth's propensity moves the ATT truth by at least 0.01; on the complete-randomization
   law $\mathrm{ATT} = \mathrm{ATE}$ exactly and a Bernoulli draw breaks the fold-evaluated
   admission (the refusal fires); on the survival and competing laws, a mutation that shares one
   latent across event nodes moves the risk at the last horizon by more than 6 MC SEs (the
   independent-latent exactness of 5.2 is what this guards); every arm mean in $[0.2, 0.8]$.
   Registered draws of `clustered_unequal_laws` and `clustered_longitudinal_laws` are reproduced
   bit for bit at the default keywords.
8. **Ratio reading.** The study reads `rr` and `or` coverage on the log scale (`log_psi` against
   the log truth). A constructed estimate covered on the raw scale and not on the log scale
   catches a reader that compares `psi`.
9. **Study design tests** (`tests/unit/test_few_cluster_point_estimands_design.py` and two
   longitudinal ones): R per family recomputed from the committed pilot tables, predicted reds and
   floors, `clause_one_laws` per kind from the pilot ratios (5.0), control power under both
   clauses, the primary rule, the budget projection, ladders and laws, and the declared readings.
   `kind_floor` on constructed summaries: the four cases of plan JK 3.2 (a red at 10 gives 15,
   reds at 10 and 20 give 30, a red at 39 gives 40, reds only below 8 give 8) per kind, a kind
   whose estimates fail at different counts takes the highest, and the anchor-cap mutation fails.
10. **Post-run.** Each table entry equals `kind_floor` recomputed from the committed rows; every
    red is owned (5.4); any other red raises.

## 5. Studies

### 5.0 Common rules

- **Cell rule** (unchanged): `few_cluster_rule(shown_only=True)`: G1, all-draw coverage with
  withheld and lost draws counted as misses, exact 99% lower end at least 0.90; G2, standardized
  bias equivalent within 0.25 SD. Control: clause 1, the paired IID-to-cluster SE ratio's 99% upper
  end below 0.80; clause 2, the positive's shown-only SE-ratio upper end at most 1.20. Arms per
  gated estimate: `t_reference` (positive) and `iid_t_control` (control), with the reported
  `normal_reference` and `t_j_minus_1_reference`. A cell whose lost fits exceed its failure bound
  (0.01) reads red in every role and takes a below-floor reading.
- **Which laws gate clause 1** (the part (k) IID control rule, extended per kind): before the
  property run, the design test reads each kind's pilot paired ratio on each law. A law gates
  clause 1 for a kind when the ratio is at most 0.70 at every pilot count; otherwise clause 1 is
  reported there and a red failing only it reads `control unpowered by law`. Clause 2 and the
  two-shown-draws condition gate on every law. Every kind must have at least one licensed law of
  each size type (equal, unequal); if not, the law's latent rises by the declared step (5.1, 5.2)
  and the pilot of that kind repeats, recorded in `diag/`.
- **Positives gate on every law** the fit reads (a floor must hold where the dependence is weak).
- **Sizing.** Replications per family by the M5 plug-in rule the committed floor studies use
  (4,000, raised in steps of 400 to 6,000, family-wise target 0.95) off each study's own pilot,
  with the arm-pooled predictive figure reported beside it (plan JK rev 2.5). Plug-in G1 pass
  probabilities (`few_cluster_floor.g1_pass_probability`): at all-draw coverage 0.950, 0.935,
  0.925 and 0.920 they are 1.000, 1.000, 0.999 and 0.965 at R = 4,000 and 1.000, 1.000, 1.000 and
  0.998 at 6,000; at 0.915 they are 0.744 and 0.920; at 0.910, 0.321 and 0.511; at 0.905, 0.061
  and 0.096. So a calibrated cell passes with probability at least 0.999 at either R, and the
  cells that decide a floor are those near 0.91 to 0.92. G2 at standardized bias 0.19 passes with
  0.889 at 4,000 and 0.981 at 6,000 (`bias_pass_probability`). Committed arm-mean positives, the
  nearest evidence: median coverage 0.92 to 0.95 by family, minimum 0.80 to 0.92 (the stacked
  five-covariate estimated fit at 4 clusters is the 0.80); controls' paired-ratio upper ends,
  median 0.59 (point) and 0.68 (cross-fitted `LTMLE`).
- **Primaries** at 3,000 replications, `failure_bound=0.01`, no comparator (no pinned R package
  cross-fits with cluster sums; `docs/development/method-benchmarking.md`). Rule per study: the
  first listed cell whose pilot plug-in G1 pass probability at 3,000 reaches 0.90. A primary red
  below its kind's floor is held by `X54-estimand-floor`; one at or above it is a defect suspect.
- **Policy** `reporting`, declared before any run. Pilots: 400 draws per cell on the `pilot`
  stream, at the counts named per study, before the declaration; a pilot cell's figures feed the
  design test only.

### 5.1 S-l1: `few-cluster-point-estimands`

- **Kinds and fits** (1.1): in-sample `TMLE` (known, estimated at `"auto"`), stacked `TMLE`
  (known, estimated at `"auto"`, and the five-covariate known and estimated configurations on the
  unequal laws, as part (k)) read `att`, `atc`, `rr`, `or` and the three MSM links; fold-evaluated
  `TMLE` (known, estimated) reads `att` and `atc` on the complete-randomization law only, the one
  law it admits them on; declared-mechanism foldwise `DRTMLE` (`DRTMLE_G_BOUNDS`) reads `rr` and
  `or`. Fits are `few_cluster_floor_tmle.point_result`'s, with
  `estimands=("ey0", "ey1", "ate", "att", "atc", "rr", "or")` (ATT and ATC dropped for `DRTMLE`),
  plus one fit per link with `msm=MSM(design=(1, a, W1, a·W1), design_kind="known", link=...)`. The
  MSM design reads a row covariate so the model is not saturated (with $(1, a)$ alone the identity
  coefficients are $E[Y^0]$ and the ATE, already measured).
- **Laws** (declared before the pilot). The ATE laws `equal10`, `unequal_informative` and the
  arm-mean laws `equal10_arms`, `unequal_arms` (part (k)), and three new ones:
  - `equal10_share` and `unequal_share`: the latent coefficients of `equal10_arms` ($c = -4$,
    $m = 8$, so both arms and the contrast carry the cluster latent) with the size terms of the
    base law, plus a cluster-level observed covariate $V_j \sim N(0, 1)$ entering the propensity
    logit with 0.8 and the outcome logit with $0.5 V + 0.8 a V$. The fit reads $(W_1, W_2, V)$;
    the known configuration declares the propensity with $V$. $V$ makes the treated share vary
    across clusters and correlate with the cluster's outcome level, which is what separates the
    ATT's cluster sums from the ATE's; the $aV$ term makes ATT and ATC differ (test 7).
  - `equal10_crd`: `equal10_arms` with treatment assigned by complete randomization of 5 of the 10
    rows in each cluster, propensity 0.5 declared known. Every cluster holds 5 treated and 5
    control rows, so the fold-evaluated fit admits ATT and ATC (`probe_crd.py`), and there
    ATT = ATE in truth.
  - Truths exact: the ATT numerator $E[g(\bar Q_1 - \bar Q_0)]$ given $N$ reduces to a 1-D
    integral over the propensity index $\zeta = 0.3W_1 + 0.6W_2 + 0.8V$ of a logistic-normal
    integral over the outcome index given $\zeta$ (both are linear in jointly normal variables),
    summed over $N$ with row weights; the MSM coefficients solve the population normal equations
    with $E[Y^a \mid W_1]$ by the same reduction on a Gauss-Hermite grid in $W_1$ (Newton steps for
    the log and logit links).
- **Why this law, from the pilot** (`diag/l-pilot/`, 800 to 1,000 draws per cell). With the
  part (k) coefficients $c = 3$, $m = 0$ plus $V$, the contrasts' latent cancels: the ATT and ATC
  controls' paired ratios read 0.76 to 0.96 (stacked estimated 0.85 to 0.96, upper ends to 1.03),
  so clause 1 could not be licensed. With $c = -4$, $m = 8$ they read 0.42 to 0.60 (upper ends at
  most 0.65), and the ratios' 0.40 to 0.49. Coverage on that law, in-sample known: ATT 0.862 (J6),
  0.905 (J10); ATC 0.881, 0.914; `rr` 0.945, 0.968; `or` 0.935, 0.971. Stacked estimated: ATT
  0.905, 0.928; ATC 0.895, 0.932; `rr` 0.971, 0.978; `or` 0.962, 0.979. The ratios over-cover with
  SE ratios 0.71 to 0.87 at 6 clusters: the log ratio is skewed and its empirical SD carries the
  tail. Predicted: in-sample ATT red at 10 (plug-in G1 pass 0.096 at R = 6,000) and ATC near the
  edge (0.870), so their floors rise above 10; stacked ATT and ATC at or below 10; ratios at the
  contrast floor. Stacked ATC at 6 clusters reads SE ratio 1.121 [1.006, 1.249], so clause 2 there
  passes with plug-in probability 0.40 at 6,000: a predicted red below the floor. The latent step
  for 5.0's licensing rule is $|c|$ and $m$ up by 1.
- **Ladders**: in-sample and stacked 6 to 10, 15, 20, 30, 39 (both contrast floors are 6); fold-
  evaluated and `DRTMLE` 8 to 10, 15, 20, 30, 39.
- **Floors**: `kind_floor` per (family, kind), over every configuration and law of that family.
  Configurations within a family share the floor, as for the contrast.
- **Primary**: the first of stacked estimated ATT on `unequal_share` at 10, 20 and 39 clusters
  whose pilot G1 pass probability at 3,000 reaches 0.90 (the pilot's 0.928 at 10 on the share law
  gives about 0.99, so 10 is the expected choice).
- **Budget** from the committed arm-mean per-fit costs (`pilot-timing.csv`, CPU seconds per fit:
  in-sample 0.012, stacked 0.025, fold-evaluated 0.027, `DRTMLE` 0.77) and the S-l1 pilot (0.025 s
  per stacked fit with seven estimands): in-sample 2 configurations by 9 counts by 7 laws by
  6,000 draws by 4 fits, 10 CPU-h; stacked 21, its five-covariate configurations on 3 unequal laws
  9; fold-evaluated 0.6; `DRTMLE` 7 counts by 7 laws by 6,000 at 0.77, 63. Property phase 104,
  pilot 7, primary 1. **Declared 140 CPU-h**; the smoke and pilot re-project it, and a projection
  above 175 (1.25 times) returns to the row thread.

### 5.2 S-l2: `few-cluster-longitudinal-designs`

- **Law** (`clustered_panel_laws`, declared before the pilot). Baseline $W_1, W_2 \sim N(0,1)$.
  At node $k = 1, \dots, K$: a binary covariate $L_k \sim \mathrm{Bern}\{\mathrm{expit}(-0.3 +
  0.5W_1 + 0.6\,a_{k-1}/(\ell-1))\}$ for $k \ge 2$; the treatment $A_k$ on $\{0, \dots, \ell-1\}$
  with known probabilities $\propto \exp\{(j - (\ell-1)/2)(0.4W_2 + 0.5L_k)\}$ for level $j$;
  under `"every_node"` censoring, $C_k \sim \mathrm{Bern}\{\mathrm{expit}(-2.5 + 0.3W_1 +
  0.3L_k)\}$ after $A_k$, monotone. End-of-study outcome: $p = \mathrm{expit}(-0.4 + 0.4W_1 +
  0.3W_2 + \sum_k 0.5\,a_k/(\ell-1) + 0.4L_K)$, redrawn as $p + \delta u \min(p, 1-p)$ with
  $\delta = 0.95$ and $u$ the cluster's latent for the row's $A_1$ level (one independent latent
  per level per cluster, the scaled latent of `clustered_longitudinal_laws`, $u = sv$, $s$
  Rademacher, $v \sim U[0.5, 1]$). Survival: a hazard $h_k = \mathrm{expit}(-2 + 0.4W_1 + 0.3W_2 -
  0.4\,a_k/(\ell-1) + 0.3L_k)$ at every node, each perturbed by its own independent latent per
  node and $A_1$ level. Competing: the same all-cause hazard and a cause share $\pi_k =
  \mathrm{expit}(0.2 + 0.3W_1 - 0.3\,a_k/(\ell-1))$ perturbed by a further independent latent.
  Sizes `equal40` and `unequal40` (10 to 70, independent of the rows), as S-b and S-k2.
- **Exact truths.** $E[u] = 0$ and the latents are independent of each other and of every
  variable before the node they perturb, so each regimen's risk, being a sum of products of one
  perturbed factor per node, has expectation equal to the unperturbed value (the argument of
  `clustered_longitudinal_laws` lines 30-38, extended to one latent per node: a node-1 latent
  selects the node-2 risk set, but no later variable reads it, so the products factor). Truths by
  enumeration over $(L_2, \dots, L_K)$ and two-dimensional Gauss-Hermite in $(W_1, W_2)$; the
  one-node rule $1\{W_1 > 0\}$ by half-line quadrature. Test 7 pins them against Monte Carlo, with
  the shared-latent mutation as the witness that the independence matters.
- **Regimens** per design: static plans `never` (level 0 at every node), `always` (the top level
  at every node), and for binary designs with $K \ge 2$ `first` (top level at node 1, then 0), for
  three-level designs the middle constant level; the known rule (top level at node 1, then the top
  level at node $k$ if $L_k = 1$ and 0 otherwise; $1\{W_1 > 0\}$ at one node). Two fits per draw,
  with `reference="never"` and `reference="always"`, so every static pair and the rule against
  both reference plans are reported by the package itself.
- **Kinds read**: `arm_mean` (every static plan, every horizon), `contrast` (every static pair),
  `rule_mean`, `rule_contrast`. On each family's already measured design, (1, 2, none, end) for in-
  sample and (2, 2, every_node, end) for cross-fitted, the always-against-never and arm-mean cells
  are **transfer checks** on a new law: gated, and a red at or above the shipped entry is
  diagnosed; with no defect found the entry becomes the maximum of the shipped floor and the new
  `kind_floor` (5.3). In-sample `LTMLE` on the one-node design reads the panel law with $K = 1$.
- **Fits**: in-sample `LTMLE` (`n_folds=1`) and cross-fitted `LTMLE` ($V = \min(5, J)$
  whole-cluster folds), both with the law's known mechanisms
  (`few_cluster_floor.ParametricKnownMechanism`) and the study quasibinomial GLM with
  `numerical_separation=True`, as S-b (`few_cluster_floor_ltmle.subject`); three-level nodes read
  the known multinomial mechanism.
- **Ladders**: in-sample 6 to 20, 30, 39; cross-fitted 4 to 20, 30, 39 (every integer below the
  anchor, as S-k and S-k2).
- **Clause 1 licensing**: 5.0's rule; the latent step is $v \sim U[0.75, 1]$. S-k2's probe read
  regimen-mean ratios 0.64 to 0.81 on the scaled latent, so the step may be needed for some
  arm-mean kinds; three-level designs carry three latents per cluster.
- **Floors**: `kind_floor` per (family, design, kind) over both size laws.
- **What the pilot must show**: three-level, three-node designs follow `always` with probability
  about $(0.36)^3 \approx 0.05$, about 2 rows of 40 per cluster, so fits at few clusters may fail
  and withhold; the pilot measures the lost share, and a design whose cells cannot be read at 39
  clusters takes 40 (labelled below 40), which the docs state. That is a measurement, not a
  reason to drop the design.
- **Primary**: the first of cross-fitted rule against never on (2, 2, every_node, end), `equal40`,
  at 10, 20 and 39 clusters whose pilot G1 pass probability at 3,000 reaches 0.90.
- **Budget**: CPU seconds per fit at 10 clusters of 40 rows (`time_l.py`, one process): cross-
  fitted end-of-study two nodes three regimens 0.071, in-sample 0.038, cross-fitted survival 0.061,
  competing 0.080; part (k)'s cross-fitted timing is flat in $J$ (0.042 to 0.054 from 4 to 39). Per
  node and regimen about 0.012 s cross-fitted and 0.0063 in sample. Summed over the 28 designs and
  two reference fits: about 6.0 s per draw cross-fitted and 3.2 s in sample; times 19 (17) counts,
  2 size laws and 6,000 draws: 380 and 180 CPU-h. Pilot (7 counts at 400 draws) about 15, primary
  1. **Declared 720 CPU-h**, re-projected from the smoke and pilot, returning above 900.

### 5.3 S-l3: `few-cluster-longitudinal-msm`

- **Law, designs, fits and ladders**: S-l2's, on its own seed streams.
- **Working model**: over the regimens of S-l2's fit (static plans and the rule), known design
  $(1, s, r, W_1 s)$, $s$ the share of nodes a static plan treats at the top level (0 for the rule),
  $r$ the rule indicator; curve designs add the horizon $t$. One fit per link (identity, log,
  logit), each without `reference=` (`estimator.py:5972`). Truths: the population normal
  equations with $E[Y^d \mid W_1]$ from S-l2's truth machinery, Newton steps for the log and
  logit links.
- **Kinds**: `msm_identity`, `msm_log`, `msm_logit`, one floor per (family, design, link) over
  every coefficient.
- **Primary**: the first of cross-fitted `msm_identity` coefficient on $s$ on (2, 2, every_node,
  end), `equal40`, at 10, 20 and 39 clusters, by 5.0's rule.
- **Budget**: an MSM fit costs about 0.035 CPU-s per node and regimen cross-fitted (0.21 s for two
  nodes and three regimens, `msm1.py`), 0.0185 in sample. Over the 28 designs and three links:
  about 26.7 s per draw cross-fitted and 14.2 s in sample; times the ladders, 2 size laws and
  6,000 draws: 1,690 and 800 CPU-h. Pilot about 60. **Declared 3,100 CPU-h**, re-projected from the
  smoke and pilot, returning above 3,900 (open question 1).

### 5.4 Declared consequences (fixed before the runs)

| study | outcome | ships | docs |
| --- | --- | --- | --- |
| S-l1, S-l2, S-l3 | `kind_floor` gives $F$ for a key | the table entry $F$, whether below, equal to or above the default | the inference floor tables; the study's evidence page; F28's table where $F$ is above the default |
| any | a red at or above the default, no defect found | the entry is the raised $F$, or 40 when 39 is red | the page and F28 state the measured failure |
| S-l2 | a transfer red on a measured design at or above the shipped entry | diagnose; no defect found: the entry becomes $\max(\text{shipped}, F)$; S-k's or S-k2's page notes the second law | the family's evidence pages and F28 |
| any | a design whose cells lose more than the failure bound at 39 | entry 40 | the docs name the design as labelled below 40 clusters |
| any | a defect found | fix it, redeclare and rerun the affected cells only | per the fix |

### 5.5 Red readings and owners

`X54-estimand-floor` holds the reds of the three studies below each key's floor, under its
readings (`below floor (availability)`, `below floor (finite-sample)`, `control power`), a red
control failing only clause 1 on an unlicensed law at any count (`control unpowered by law`), and
a primary red below its floor; the owner row and prose in `docs/roadmap.md` (617, 521-531) and
`red_cells.py:730` gain the slugs, declared in the declaration commit. Any other red at or above a
floor is a defect suspect, never chance (`kind_floor` has no chance reading). The cells stay red
as a standing record and gate no release.

### 5.6 Where the runs go

By `guide/studies.md` "Where a study runs", re-estimated in each brief from the smoke's measured
rate. Cloud runners have about 4 cores, so about 4 CPU-h per wall hour.

- **S-l1** (140 CPU-h): four shards (`DRTMLE` by law pairs, everything else), about 9 h each on
  four cloud runners plus about an hour each to set up and push, about 10 h to the result. Local
  waits for the queue. Cloud.
- **S-l2** (720 CPU-h): eight shards by family and design group, about 22 h each; two waves on
  four runners, about 46 h, or one wave on eight if the coordinator agrees, about 23 h. The local
  rate measured for queue item 63 (446 CPU-h in about 28 h, about 16 CPU-h per hour) gives about
  45 h plus the queue wait. Cloud, eight runners, unless the queue is empty when the brief is
  written and the local start is within an hour.
- **S-l3** (3,100 CPU-h): 32 shards of about 24 h at most each; eight concurrent runners, four
  waves, about 4 days; local about 8 days plus the queue. Cloud.
- No R phase in any of the three.

## 6. Plots and assessment

This row adds no estimator, engine, target or option. It changes which estimates carry
`few_cluster_estimand_plugin` and the floor a bootstrap summary names.

- **Read the status**: `summary()` and the printed tables; the forest and estimate plots'
  experimental marker (through `is_labelled`); `assessment.py:6921`'s unavailable sentence for a
  labelled estimate; `sensitivity/marginal.py:556`, which treats the status as labelled;
  `cluster_jackknife.py:611`, which excludes it from the withholding statuses; the bootstrap
  summary's `cluster_floor` (`results.py:1627-1645`). Each reads the status or the stamped floor,
  not the tables, so each behaves as it does today for an estimate on either side of its floor.
  Test 2 extends the existing `few_cluster_estimand_plugin` tests with one estimate of each new
  kind on each side of its floor and the bootstrap stamp.
- **Read the interval**: refutation, validation and sensitivity operations read the interval,
  which is shown with or without the label; no value changes.
- **Capability-sweep kinds**: none. The existing kinds that fit these estimates with clusters
  (`msm`, `longitudinal_msm`, the competing and categorical kinds in
  `tests/unit/_capability_sweep_support.py`) keep their expectations; their fixtures are not
  clustered at few clusters.

## 7. Docs

- `docs/technical-reference/inference.md`: the status table rows (321-322) and Clusters (625-680):
  the floor table becomes the two tables, one row per family and kind for point fits and a design
  grid table per `LTMLE` family and kind (or a linked generated table if it outgrows a page; the
  docs build reads it), what a kind covers (static plans, known deterministic rules, known working
  models by link), the design definition, and the claims of 1.3.
- `docs/user-guide/inference.md:190-200` and `302-305`, `docs/user-guide/data-design.md`,
  `docs/user-guide/longitudinal.md` (floor sentences; link the reference, do not copy the table).
- `docs/technical-reference/point-treatment-tmle.md`, `cv-tmle.md:588, 612` (fold-evaluated ATT and
  ATC on equal treated counts), `longitudinal-tmle.md:2772-2843`, the `DRTMLE` page (`rr`, `or`).
- New evidence pages `method-evidence/few-cluster-point-estimands.md`,
  `few-cluster-longitudinal-designs.md`, `few-cluster-longitudinal-msm.md`; their validation-grid
  rows; `evidence.md`; `method-evidence/red-cells.md`; the two arm-mean pages (the tables replace
  `ARM_MEAN_INTERVAL_FLOORS`; S-l2's transfer reading).
- `docs/roadmap.md`: X54 row (l) is deleted when S-l3 registers (it narrows to the MSM kinds if
  S-l1 and S-l2 register first); X54 keeps part (h) and any part (m) from open question 2, so X54
  stays in the roadmap. The owner row and prose (617, 521-531); F28's floor prose (2540-2556) and
  measured-limit table gain the raised floors; `roadmap-delivered.md` gains (l).
- Notebooks: check `docs/examples/cross-fitting.ipynb`, `discharge-to-readmission.ipynb`,
  `learner-choice.ipynb` against the new floors; an edit waits for the release thread's go-ahead.
- Prose ledger and `python -m tests.docs_impact` per CLAUDE.md; `nox -s docs`.

## 8. Order of work and PRs

1. Plan review, remediation, repeat until clean.
2. Implementation on the row branch: the tables and kind lookups with only the shipped entries
   (no behaviour change; tests 1 to 6 with the patched-entry controls), `kind_floor` with the
   S-k and S-k2 reproduction test, the laws and their pins (test 7), the three study modules with
   pilots and design tests.
3. Pilots in the cloud (about 82 CPU-h, S-l1's first: it is cheap and settles the share-law
   question), copied into the modules; design review, remediation; smoke with two replicates per
   group.
4. Implementation review of the code so far, remediation.
5. **PR 1**: the package refactor, laws, study modules, declarations and pilots, no floor change.
   Merging it before the runs lets S-l3's long run proceed from a commit on main.
6. Runner briefs and runs (S-l1 and S-l2 first; S-l3 in waves).
7. **PR 2**: S-l1 and S-l2 registered, their table entries, docs, post-run tests; X54 (l) narrows
   to the MSM kinds. **PR 3**: S-l3 registered, its entries, docs; X54 (l) deleted.

No dependency on another open row. X61, F5 and X50 would each unlock a composition 1.1 lists as
refused; whichever lands later finds the default floor for it (tests 2 and 6 make that explicit)
and adds its own cells.

## 9. Open questions, with recommended answers

1. **S-l3's size.** The full cross of three links by 28 designs by two families is about
   2,500 CPU-h of property work. The alternative, MSM cells on the 12 end-of-study designs only
   (about 950 CPU-h), would leave curve working models at the default with no reason other than
   cost. Recommend the full cross: every claim it adds is tested at full strength, a smaller grid
   leaves those estimates labelled for no statistical reason, and the pilot re-projects the cost
   before any long run.
2. **Estimates outside part (l)'s list** (1.3: multi-arm names, `ey_obs`, `par`, `paf`, policies
   and IPSI, the effect-modification projections, stratum estimates, stochastic and learned
   regimens, `variance="policy_weighted"`). They keep the default floor, which no study measured
   for them either (part (k) found arm means failing at the default). Recommend adding them to X54
   as part (m) in PR 2, with that list, so the roadmap states the gap; each needs its own law
   (a continuous or multi-arm treatment, a stochastic regimen), which is beyond this row's grid.
   The coordinator may instead fold them into this row; the design above extends to them by kind.
3. **Status text length.** Recommend `floor_table()` print the six contrast floors and name the
   tables and their docs anchor, rather than every entry.
4. **Fold-evaluated ATT and ATC on one admitted law.** The fit admits them only when every cluster
   holds the same treated and control counts (complete randomization within equal clusters).
   Recommend measuring them there, as S-l1 does: it is the only design on which the estimate
   exists, and a floor certified there is the claim the code can reach.
5. **One floor per kind.** ATT and ATC are separate kinds; a working model's coefficients share
   one floor per link; an `LTMLE` kind covers every horizon of a curve. Recommend as planned: a
   user reads a working model's coefficients or a curve's points together, and floors one count
   apart within them would be chance readings of one interval.
6. **The measured `LTMLE` designs on a second law.** Recommend gating them as transfer checks and
   shipping the larger of the two floors (5.4): a floor is a claim about the family on that
   design, and a second law can only make it more conservative.
