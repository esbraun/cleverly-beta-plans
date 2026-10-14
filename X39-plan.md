# X39 plan: longitudinal evidence over three to five decisions (rev 1)

Row: roadmap B1, `docs/roadmap.md:652-670` at cleverly-tmle `bb7a0ce`. Owner: cloud session qy2g99,
branch `claude/project-thread-qy2g99` in both repos. Written 2026-10-14. Every code anchor is at
`bb7a0ce` unless a line says otherwise.

The row is evidence. It registers three studies over 3, 4 and 5 decision nodes, for `LTMLE` and
`SDR`, with censoring and support loss that grows over time. It changes `src/` only where a study
or a witness exposes a defect (section 3.1 found none by probe). A defect found later is fixed in
this row, and the affected study is regenerated in the same PR.

## 0. Sources read

| source | locator | what it gives | read how |
| --- | --- | --- | --- |
| `docs/roadmap.md` | 652-670 (X39), 212-216 (milestones), 276-288 ("first beta is ready"), 328-461 (Eligibility, routes, statuses), 461-475 (Definition of done) | the row text, its acceptance, the B1 role, and the bullets this row closes | first-hand |
| `docs/development/method-benchmarking.md` | 165-178 (cross-fitting survey; 173 is the `lmtp` row), 205-208 (one `reference` per study record) | the comparator boundary, and the reason the row needs three studies, not one | first-hand |
| `docs/references.md` | 661-727 (Díaz, Williams, Hoffman & Schenck 2023 entry, with the published-PDF locators of Sections 2, 4, 5.2, 5.3, Theorems 3 and 4, Lemma 4), 728-741 (Luedtke et al. 2017; Rotnitzky, Robins & Babino 2017), 781-782 (van der Laan & Gruber 2012; Petersen et al. 2014) | the theory locators that the shipped pages already rest on | first-hand for the repository entries. **I could not read the papers themselves.** The published PDF host (`epiresearch.org`) is blocked by the container's egress policy, and DOI hosts are paywalled. Section 2 cites each paper only at the locator the repository entry records, and marks it "per `docs/references.md`". The implementer reads the DOI versions before the theory-page edits of section 6 (open question Q1) |
| `docs/technical-reference/longitudinal-tmle.md` | 36-146 (algorithm), 212-348 (known stochastic policies), 730-832 (cross-fitting the recursion), 909-1031 (SDR, contract 979-991, cross-fitting 992-1013), 1296-1312 (evidence table) | the shipped constructions and the pages that change | first-hand |
| `docs/technical-reference/evidence.md` | 362-383 (longitudinal estimands outside the registry) | the instrument rows that gain a K-node oracle | first-hand |
| `docs/technical-reference/method-evidence/sequentially-doubly-robust-estimation.md` | 298-330 (Limits) | the two-node limit this row lifts | first-hand |
| `LINEAR-REMAINDER-AUDIT.md` (plans) | the pattern section and table row "LTMLE, end-of-study ... longitudinal MTP" | the remainder test and the existing verdict for the sequential regression | first-hand |
| `PLAN-SCREEN-LINEAR-REMAINDER.md` (plans) | X4 row and section (lines 19, 138-158) | the SDR verdict | first-hand |
| R `lmtp` at `f04a2b47f46debc515ce4ae778e05ebfde922c44` and at `9996b04dcbb3ae0b1ef8862097c36d95e9f2fcf9` | `R/tmle.R`, `R/sdr.R`, `R/estimators.R`, `R/theta.R`, `R/utils.R`, `R/make_folds.R`, `DESCRIPTION`, `NEWS.md` at both commits (raw.githubusercontent.com; the GitHub API and the archive tarball are refused by the proxy) | the audit of section 5.5 | first-hand. Saved copies: `_x39/lmtp/` |
| cleverly code | the anchors in section 3 | what the studies rely on | first-hand |
| pilot | `_x39/pilot.py`, `_x39/law.py`, logs `_x39/pilot_*.jsonl`, analysis `_x39/analyze.py`, `_x39/sizing.py` | SE-ratio dispersion, covariance and untargeted-bias readings at K = 3 and 5 | run in this session, n = 4,000, 400 replicates per law |

## 1. Scope

### 1.1 What ships

| item | content |
| --- | --- |
| oracle | `tests/discrete_law_longitudinal_horizon.py`: one finite law family indexed by the node count K in {3, 4, 5}, the arm count m in {2, 3} and a support-loss level. It enumerates the g-formula and writes the efficient influence function longhand. It imports nothing from `cleverly` (`tests/unit/test_oracle_independence.py`) |
| estimator side | `tests/longitudinal_horizon_plans.py`: the same plans as `DynamicRegimen` and `Stochastic` nodes, the second representation the oracle check needs |
| exact-law witnesses | section 4 |
| study `long-horizon-ltmle` | ordinary `LTMLE`, binary nodes, K = 3, 4, 5, with an MSM scenario; R `ltmle` 1.3-0 reference |
| study `long-horizon-categorical-ltmle` | `LTMLE`, three-level nodes and a binary known-stochastic scenario, ordinary and five-fold cross-fitted; R `lmtp` at `9996b04` reference |
| study `long-horizon-sdr` | `SDR`, binary and three-level nodes, ordinary and five-fold cross-fitted; R `lmtp` at `9996b04` reference |
| comparator audit | the `9996b04` verdict of section 5.5, recorded in `docs/development/method-benchmarking.md` |
| docs | section 6. The row leaves `docs/roadmap.md` |

### 1.2 What is refused, and with which text

The probes of section 3.1 show that `LTMLE` and `SDR` already accept every composition the row
names. The row adds no new refusal. Three existing refusals stay, and two gain a pre-fit test at
K = 4 or 5, so that the K-node path cannot reach a learner:

| request | refusal | anchor | X39 test |
| --- | --- | --- | --- |
| an odds tilt node on `SDR` | `SDR_TILT_REFUSAL` (`CapabilityError`) | `src/cleverly/longitudinal/estimator.py:4271-4293` | `test_long_horizon_refusals.py::test_sdr_tilt_at_node_five_refuses_before_any_learner` |
| `alpha`, `max_iter`, `tol` on `SDR` | `SDR_NO_FLUCTUATION` (`TypeError`) | `estimator.py:213-214`, `4241-4243` | not new; the text is unchanged |
| a callable rule without `rule_kind="known"` | `refuse_regimen_rules` (`CapabilityError`) | `src/cleverly/longitudinal/regimen.py:1186` | `test_long_horizon_refusals.py::test_an_undeclared_rule_at_node_four_refuses` |

No interval is withheld by this row. Section 2.5 states where an interval is supported and where it
is a reporting reading.

### 1.3 Out of scope

| item | reason | where it lives |
| --- | --- | --- |
| survival and competing-risk curves over 3 to 5 nodes | the row text names end-of-study laws ("Every registered end-of-study longitudinal study uses two treatment nodes", `roadmap.md:654`) | the shipped two-node survival studies; X14 and X32 for curves. Open question Q4 |
| repeated fold draws | X46 owns them (`roadmap.md:792-806`). X39 laws are reused there | X46 |
| a long-panel input | X38 (`roadmap.md:625-650`). X39 builds wide frames | X38 |
| continuous nodes and MTPs over K nodes | X40 (`roadmap.md:672-704`) | X40 |
| learned (data-adaptive) policies | X11, F27 | future grid |
| re-pointing the shipped two-node `lmtp` studies to `9996b04` | no result-determining change touches them. Their pages already label the training-fold construction | open question Q3 |

## 2. Theory

### 2.1 Estimand and identification

Write the observed trajectory as
$O = (L_1, A_1, C_1, L_2, A_2, C_2, \dots, L_K, A_K, C_K, Y)$, with $L_1 = W$ the baseline and
$H_t = (\bar L_t, \bar A_{t-1})$ the history before $A_t$. $C_t = 1$ means the unit is still
observed after node $t$. A plan is a sequence of node interventions $q_t(a \mid H_t)$: an
indicator for a static label or a known rule $d_t(H_t)$, or a known density for a stochastic node.
Each plan also sets $C_t = 1$. The estimand is $\psi(q) = E[Y^{q}]$ for $K \in \{3, 4, 5\}$, and
contrasts $\psi(q) - \psi(q')$ between plans.

Identification needs sequential exchangeability of $(A_t, C_t)$ given $H_t$, consistency, and
positivity: $q_t(a \mid H_t) > 0$ implies $g_t(a \mid H_t)\,c_t(H_t, a) > 0$. Then

$$\bar Q_{K+1} = Y, \qquad
\bar Q_t(H_t) = \sum_a q_t(a \mid H_t)\, E[\bar Q_{t+1} \mid A_t = a, C_t = 1, H_t], \qquad
\psi = E[\bar Q_1(W)].$$

This is the sequential regression of Bang and Robins (2005) and of van der Laan and Gruber (2012),
and Díaz et al. (2023, Section 2, page 849, per `docs/references.md:681-694`) admit the known
randomizer of a stochastic node. A fixed K is a fixed finite composition, so 3, 4 and 5 nodes need
no new argument. The readiness label "published support" (`roadmap.md:216`) holds for binary and
categorical static and dynamic plans. Known stochastic categorical nodes are the "finite
categorical sum" standard step inside each node, with the chain rule over nodes
(`roadmap.md:378`), as the shipped two-node path already states
(`longitudinal-tmle.md:212-348`).

### 2.2 Influence curve

With $r_s = q_s(A_s \mid H_s)\,1\{C_s = 1\} / \{g_s(A_s \mid H_s)\, c_s(H_s, A_s)\}$ and
$R_t = \prod_{s \le t} r_s$,

$$D^*(O) = \sum_{t=1}^{K} R_t \bigl\{\bar Q_{t+1} - \bar Q^A_t(A_t, H_t)\bigr\} + \bar Q_1(W) - \psi,$$

where $\bar Q^A_t(a, H_t) = E[\bar Q_{t+1} \mid A_t = a, C_t = 1, H_t]$. A contrast has the
difference of the two curves (linearity), and a pair of plans has the stacked covariance (the
fixed-dimension stack, `roadmap.md:374`). An MSM over declared plans is the fixed full-rank
projection (`roadmap.md:379`). The SDR curve is $w(\varphi_1 - \hat\psi)$ of the transform
(`src/cleverly/longitudinal/sdr.py:1-30`), which equals $D^*$ at the truth.

### 2.3 Remainder, and the linear-remainder test

For LTMLE, $\Psi(\hat P) - \psi_0 = -P_0 D^*(\hat P) + R_2(\hat P, P_0)$. Telescoping the
sequential regressions gives

$$R_2 = \sum_{t=1}^{K} P_0\bigl[(\hat R_t - R_{0,t})\,(\bar Q^A_{0,t} - \hat{\bar Q}{}^A_t)\bigr],$$

with $\hat R_t - R_{0,t}$ itself a sum over $s \le t$ of single-node ratio errors times
bounded ratio products (the node-wise form of Rotnitzky, Robins & Babino 2017, Section 4.7.1,
Lemma 2, per `docs/references.md:735-741`). It is a sum over nodes of products of a cumulative-ratio error and an outcome-regression error. Díaz et
al. (2023), Theorem 3, page 853, state it as $\sum_t \lVert \hat r_t - r_t\rVert \lVert \hat m_t -
m_t\rVert = o_P(n^{-1/2})$ (per `docs/references.md:670-676`; the SDR contract row at
`longitudinal-tmle.md:983` restates the same product for Theorem 4). The implementer writes the
telescoped display on the theory page from the DOI version (Q1).

**Linear-remainder verdict: not exposed.** The test of `LINEAR-REMAINDER-AUDIT.md` asks whether a
regression or mechanism is fitted on an estimated index. Here every node regression fits a
generated outcome on the observed history $H_t$ and the arm, never on $\hat g$ or on a fitted
$\bar Q$ index (`src/cleverly/longitudinal/sequential.py:1639` `_fit_node_regression`; the audit row
for LTMLE and SDR). A known stochastic node integrates the fitted per-arm regression against the
declared $q_t$, which is a fixed function. A dynamic node stratifies on followers of a declared
rule. The pooled cross-fitted fluctuation is a one-dimensional parameter per node (Díaz et al.
2023, Section 5.2 Step 3, per `docs/references.md:668-676`), not a regression on an index. K
changes the number of product terms, not their form. The SDR screen reached the same verdict
(`PLAN-SCREEN-LINEAR-REMAINDER.md:19`). Two cases deserve a sentence each on the pages:

- **A bound that binds.** `g_bounds` replaces a cumulative product below the bound. The bounded
  ratio acts as a misspecified ratio on those paths (`sdr.py:26-31`). The remainder keeps the
  product form, so the estimate is consistent when the outcome regressions are, and it is biased
  when both are wrong. That is a product term that does not vanish, not a linear term. The
  `support_loss` family measures it (section 5.2).
- **A known mechanism.** With $\hat g = g_0$ and $\hat c = c_0$, every ratio error is zero, so
  $R_2 = 0$ for any outcome learner. This is the H2 case of the audit, and it is the case of every
  calibration cell with a known mechanism. The audit requires one non-H2 cell with an estimated
  index for an exposed path. This path is not exposed. The studies still carry estimated-mechanism
  cells (section 5) because the product term then is not zero.

### 2.4 Positivity that weakens over time

The variance bound contains $E[R_t^2 \,\mathrm{Var}(\bar Q_{t+1} \mid \cdot)]$, which grows like the
inverse of the cumulative follow probability. At K = 5 that probability is a product of five
treatment factors and five retention factors. The pilot law of section 5.1 at n = 4,000 gives a
largest weight of 1,628 at node 4 for the static three-level plan `high`, and an effective sample
size of 8 at that node (`_x39/msmprobe.py`, support table). That is the realistic support loss the
row asks for. It is also where an asymptotic interval can fail at a fixed n while the theory
holds. Section 5 therefore separates three readings: a gated calibration cell where the pilot
supports one, a `support_loss` reporting family that publishes bias, coverage and SE ratio at
two severities, and the root-n ladder that shows the SE ratio moving toward one.

### 2.5 Consistency conditions and interval conditions

Each evidence page carries this table, in its own estimator's rows. It is the "states the
conditions for consistency apart from the conditions for valid intervals" clause of the row.

| estimator, configuration | consistency | valid Wald interval |
| --- | --- | --- |
| `LTMLE`, any K, in sample | at every node, the outcome regression or the cumulative ratio is consistent (van der Laan & Gruber 2012, Theorem 2, page 13, per `docs/references.md:781`) | both consistent with $\sum_t \lVert \hat r_t - r_t\rVert\lVert \hat m_t - m_t\rVert = o_P(n^{-1/2})$, a Donsker-type class for the in-sample nuisances, and positivity bounded away from zero over the K nodes |
| `LTMLE`, known mechanism | always, for any outcome learner that converges to a fixed limit | $R_2 = 0$. The interval holds with the curve at the outcome limit (van der Laan & Gruber 2012, Section 4, page 19, per `docs/references.md:781`) |
| `LTMLE`, estimated parametric mechanism, correctly specified | as above | the curve omits the mechanism score projection. The interval is conservative (Petersen et al. 2014, Section 3.7, page 162, per `docs/references.md:782`) |
| `LTMLE`, cross-fitted, pooled update | as in sample | the product rate, without the Donsker class (Díaz et al. 2023, Theorem 3, page 853) |
| `SDR`, in sample or training-fold cross-fit | at every node, the ratio is consistent or the transform regression is (Lemma 4, page 854: the multiply robust property). Lemma 4 gives no interval | the Theorem 4 rate product, as the shipped contract states (`longitudinal-tmle.md:979-991`). In sample adds condition DC of Luedtke et al. (2017) |
| either, `g_bounds` binds | consistent when the outcome regressions are consistent on the truncated paths | no interval claim on the bounded paths unless the outcome regressions are consistent at the product rate. The `support_loss` family is a reporting reading |

No configuration claims a multiply robust interval. The SDR page already states that page 854
gives none (`sequentially-doubly-robust-estimation.md` Limits).

## 3. Code

### 3.1 Estimator gap check (probes, this session)

The prompt asks whether the estimators accept K = 3 to 5 nodes with censoring, categorical and
known stochastic plans, paired contrasts with covariance, and cross-fitting. Each probe ran on the
pilot law at n = 4,000 (`_x39/fitprobe.py`, `_x39/msmprobe.py`; log `_x39/fitprobe.log`).

| composition | `LTMLE` n_folds 1 / 5 | `SDR` n_folds 1 / 5 | evidence |
| --- | --- | --- | --- |
| K = 3 and 5, binary, censoring, static, dynamic rule at every node, known stochastic at every node | fits | fits | `fitprobe.log`: one replicate per setting; every estimate is within 3 reported SEs of the enumerated truth. The K = 5 three-level static plans have SEs of 0.03 to 0.10 and, over replicates, SE ratios well below one (support loss, sections 2.4 and 5.1) |
| K = 3 and 5, three levels, the same plans | fits | fits | same |
| `ate_regimen[mix vs low]`, a policy against a label | reported with the joint curve | reported | same |
| MSM over six duration plans at K = 5 | fits, simultaneous band on | fits | `msmprobe.py` |
| known probabilities through `treatment_probabilities=` and `censoring_probabilities=` | accepted | accepted | `data.py:343-356` documents the mapping form used |
| per-node support diagnostics | `diagnostics.support()` reports followers, largest weight, effective n, truncated share and epsilon per node | the binding share per node (`sdr.py:26-31`) | `msmprobe.py` |

**No estimator gap.** The engine is K-generic: `node_factors` and `partial_weights` loop over
`data.n_times` (`sdr.py:133-209`); the recursion runs `for time in range(horizon, 0, -1)`
(`sdr.py:236`); `from_frame` reads K from the length of `treatment=` (`data.py:384`). The row
therefore ships no `src/` change unless a witness or a study finds a defect. Such a fix lands in
this row with a regression test, and every study whose result it moves is regenerated (AGENT-BRIEF
"Fix study-moving defects, don't defer them").

### 3.2 Why the shipped study helpers do not extend as they stand

| helper | limit | what X39 does |
| --- | --- | --- |
| `KnownLongitudinalMechanism` (`tests/studies/canonical_ltmle.py:175-222`) | decodes the mechanism by design width, for widths 2, 3, 4 and 5 of the two-node panel only, and raises otherwise | the X39 studies pass the law's probabilities as columns through `treatment_probabilities=` and `censoring_probabilities=` (`data.py:343-356`). A width-keyed decoder at K = 5 would be a silent-permutation risk, which the class docstring (`canonical_ltmle.py:188-199`) already names |
| `KnownCategoricalMechanism` (`tests/studies/categorical_longitudinal_common.py:144-200`) | the same, for the two-node three-level law | the same |
| `untargeted` (`canonical_ltmle.py:260-292`) | hard-codes two nodes and the `make_longitudinal` columns | a K-node `untargeted_plugin(frame, plan, K)` in the new common module, the full unfluctuated sequential regression |
| `regimen_initials` (`canonical_ltmle.py:304-320`) | reads `steps[0].initial`, which regresses the already targeted later node. The pilot shows that it is not an untargeted estimate: its bias matches the targeted fit's to two decimals on three of four plans (section 5.1) | not used for `targeting_necessity`. The published `initial_estimate` column keeps its meaning; the necessity family reads `untargeted_plugin` and, in `long-horizon-ltmle`, R's `gcomp=TRUE` call |
| `ltmle_regimen_adapter.R:14-30`, `ltmle/run_study.R:10-31` | two nodes and the `make_longitudinal` formulas are hard-coded | a new K-node runner (section 3.4) |
| `lmtp_policy_adapter.R`, `lmtp_sdr_adapter.R`, `lmtp_crossfit_adapter.R` | pinned to `f04a2b4` in their header comments, and the crossfit adapter calls `lmtp` internals (`lmtp_crossfit_adapter.R:12-16`) | reused at `9996b04` after the locator audit of section 5.5 (gate G0) |

### 3.3 New Python modules

| file | content |
| --- | --- |
| `tests/discrete_law_longitudinal_horizon.py` | the law family of section 5.1: `conditionals(K, m, level)`, `support(K, m)`, `masses(K, m, level, outcome=None)`, `truth(K, m, plan, level)`, `eif(K, m, plan, level)` (longhand, section 2.2), `draw(K, m, n, seed, level)` with known-probability columns `g{t}_{a}` and `pc{t}`, and `weighted_frame(K, m, level)` (one row per support point, weight = mass). Plans are stated as tables over cell indices, as `tests/discrete_law_longitudinal.py:85-122` does |
| `tests/longitudinal_horizon_plans.py` | the estimator side of the plans, as `tests/longitudinal_policies.py` is for the two-node law |
| `tests/studies/long_horizon_common.py` | shared fits (`fit_ltmle`, `fit_sdr` with the column mapping), `untargeted_plugin`, `independent_se`, rows (reusing `regimen_rows`, `canonical_ltmle.py:323-368`), the overfitting learners, and `property_cells(study)` |
| `tests/studies/canonical_long_horizon_ltmle.py`, `long_horizon_ltmle_properties.py` | study 1 |
| `tests/studies/canonical_long_horizon_categorical_ltmle.py`, `long_horizon_categorical_ltmle_properties.py` | study 2 |
| `tests/studies/canonical_long_horizon_sdr.py`, `long_horizon_sdr_properties.py` | study 3 |
| `tests/unit/test_long_horizon_design.py` | the pre-declaration design test of each study (section 5.6) |
| `tests/unit/test_long_horizon_exact.py`, `test_long_horizon_mutations.py`, `test_long_horizon_refusals.py` | section 4 |

Each study module follows the shipped contracts: `draw_and_fit` returns
`replication.PhaseResult` (`tests/unit/test_study_drivers.py`); the property modules declare
`FAILURE_BOUND = 0.01`; every R call is wrapped in `study_stage`; every R
`withCallingHandlers(warning=...)` raises `study_fatal_error` (`tests/unit/test_harness_failures.py`);
each R runner's `chunk_lines` holds several replicates; and every property phase saves its
results in parts, because the cloud container restarts.

### 3.4 R runners and containers

| study | directory | image | runner and adapters |
| --- | --- | --- | --- |
| `long-horizon-ltmle` | `tests/canonical/long_horizon_ltmle/` | the shipped `cleverly-ltmle-reference:1.3-0` built from `tests/canonical/ltmle/Dockerfile` (no new image) | new `long_horizon_ltmle_runner.R` and `ltmle_horizon_adapter.R`: K-node `abar` (static, rule), numeric `gform` from the law's probability columns, `Qform` per node, two calls per plan (targeted, then `gcomp=TRUE`), `ltmleMSM` for the MSM scenario. Settings matched to `cleverly`: `stratify=TRUE`, `variance.method="ic"`, `gbounds=c(1e-8, 1)`, initial Q clipped to `[1e-4, 0.9999]` on the R side, and `alpha=0.9995` on the `cleverly` side, which is the shipped `LTMLE` default (`estimator.py:4035`) |
| `long-horizon-categorical-ltmle` | `tests/canonical/long_horizon_categorical_ltmle/` | new `cleverly-lmtp:9996b04`, from a new `tests/canonical/lmtp_9996b04/Dockerfile` that copies `tests/canonical/lmtp_crossfit/Dockerfile` and changes the archive commit and its sha256 | new runner; `lmtp_crossfit_adapter.R` and `lmtp_policy_adapter.R` after the G0 locator audit |
| `long-horizon-sdr` | `tests/canonical/long_horizon_sdr/` | the same `cleverly-lmtp:9996b04` | new runner; `lmtp_sdr_adapter.R` |

Each directory holds `regenerate.py` built on `tests/canonical/regenerate.py` (pattern:
`tests/canonical/stochastic_categorical_ltmle/regenerate.py`). The Dockerfiles and `run_*.R` are
hashed under `reference_sha256`, so they are written with LF bytes.

### 3.5 Registration points

Per study: the import and tuple entry in `tests/studies/evidence/registry.py:330-440`; a
description in `tests/studies/evidence/descriptions.py`; owner rows in
`tests/studies/evidence/red_cells.py` only if a declared route needs one; the evidence page; the
validation-grid row (`tests/unit/test_method_evidence.py` requires one row per study); the module
list in the manifest, which `tests/unit/test_study_provenance.py` checks for completeness.

## 4. Tests: exact-law witnesses and mutation controls

### 4.1 The weighted exact realization

The two-node laws realize the law exactly in $N = 2 \cdot 4^6$ rows. That does not scale: with
quarter-grid conditionals at K = 5 the count is about $4 \cdot 4^{16}$ rows. X39 instead lays one
row per support point with the observation weight equal to its mass. A weighted fit estimates
$\Psi(P_w)$ with $dP_w = w\,dP/E[w]$ (`data.py` weights doc; `cleverly.data.weighting`), and on this
frame $P_w$ is the law. Support sizes (four baseline levels, binary $L_t$, $m$ arms, binary
$C_t$ and $Y$):

| K | rows, m = 2 | rows, m = 3 | terms of one stochastic plan's g-formula, m = 3 |
| ---: | ---: | ---: | ---: |
| 3 | 424 | 1,380 | 432 |
| 4 | 1,704 | 8,292 | 2,592 |
| 5 | 6,824 | 49,764 | 15,552 |

Every size is small for the fast tier. A bridge witness comes first: on the shipped two-node law,
the weighted support realization and the $N$-row realization give the same estimate and the same
per-unit curve to `rtol=1e-12` (the weighted curve per row, divided by $n w_i / \sum w$). If they
differ, the weighted route is not an exact realization, and the row stops to diagnose before
any K-node witness relies on it.

The learners of the exact witnesses are saturated cell means that honour `sample_weight`, so the
initial fit is exact, and a deliberately misspecified main-terms GLM where a nonzero update is
the point.

### 4.2 Witness and mutation table

Every component that can vanish at the truth has a nonzero witness or a mutation that fails. "Fails"
means the stated quantity moves by more than the stated floor; every floor is a named constant
above the CI noise of `1e-12` (AGENT-BRIEF "near-zero comparisons").

| component | why it can hide | witness or mutation | assertion |
| --- | --- | --- | --- |
| the K-node g-formula | a node dropped from the recursion still returns a number | exact fit, saturated learners, K = 3, 4, 5, m = 2, 3, every plan | estimate equals `truth()` and the curve equals `eif()` row by row, `rtol=1e-10` |
| the longhand EIF | the oracle could share an error with the estimator | complex-step derivative of `truth()` over the weighted masses at K = 3 (1,380 cells, m = 3) | `eif()` equals the derivative to `1e-10`. At K = 5 the longhand is used alone, because the complex step over 49,764 cells costs about 49,764 g-formula evaluations |
| targeting at every node | a saturated first block makes node-1 targeting vacuous (two-node finding) | misspecified main-terms GLM on the 4-level $W$, with $Y$ nonlinear in $W$ and second-order in $L$ | $\lvert\varepsilon_t\rvert > 10^{-3}$ for every $t = 1, \dots, K$ and every plan (`diagnostics.support()["epsilon"]`); and for each $t$, a mutation that skips node $t$'s update moves the estimate by more than $10^{-4}$ and breaks the node-$t$ score equation $P_n[R_t(\bar Q^*_{t+1} - \bar Q^*_t)] = 0$ by more than $10^{-6}$ |
| the censoring factor at node $t$ | censoring that is ignorable at one node hides a dropped factor there | the law makes $C_t$ depend on $L_t$ and $A_t$ at every node | for each $t$, a mutation that sets $c_t \equiv 1$ in the cumulative product moves the exact-law estimate by more than $10^{-3}$ |
| the censoring mask | a unit censored at node $t$ must not enter node $t+1$ | a mutation that keeps censored units as followers | estimate moves by more than $10^{-3}$; the unit test also checks `at_risk` against the oracle path set |
| the follower mask at a rule node | a rule equal to a static plan on most rows hides a wrong mask | the `respond` rule reads $L_t$ at every node and $W$ at node 1 | the exact fit equals the truth, and a rule that reads $L_{t-1}$ in place of $L_t$ moves the estimate by more than $10^{-3}$ (exact-law shift computed in the design test) |
| the third arm | a binary complement is right at m = 2 | `BinaryComplementMechanism` pattern (`categorical_longitudinal_common.py:124-141`) generalized to node $t$ | for each $t$, the mutated arm probability moves the estimate by more than $10^{-3}$ |
| a stochastic node's earlier-arm input | a policy frame without $A_{t-1}$ reads a different policy | the policy rotates its row by $L_t + A_{t-1}$ | a mutation that drops $A_{t-1}$ from the policy frame moves the exact-law estimate by more than $10^{-3}$ |
| paired-contrast covariance | two plans with disjoint followers have nearly uncorrelated curves, so a wrong covariance is invisible. The pilot shows it: the static contrast's independent SE is 0.940 of the spread, the same as the joint SE (section 5.1) | the pair `always` and `switch` shares nodes 1 to K-1 | the exact-law correlation of the two curves exceeds 0.5 at K = 5; and the contrast's reported variance equals $\mathrm{Var}(D_a - D_b)$ on the exact law, while the sum of the two variances exceeds it by a factor the design test records (at least 1.5) |
| the pooled cross-fitted update | a per-fold update gives the same estimate when every fold's fit agrees | the four mutations of `tests/unit/test_pooled_longitudinal_targeting.py`, rerun at K = 5 | each moves the estimate by more than `1e-4` |
| trajectory-level folds (leakage) | a split drawn per node, not per unit, leaks a unit's later pseudo-outcome into its own held-out prediction | the rigged law of `tests/unit/test_crossfit_leakage.py`, extended to K = 5: the outcome copies a unit-constant covariate and a nearest-neighbour learner reproduces a held-out row only if the unit trained it | array equality under the shipped split at every node; array inequality under a mutation that draws the folds per node |
| SDR partial weights | a weight that starts at node 1 instead of node $t$ is right at $t = 1$ | longhand recursion of `tests/unit/test_sdr_construction.py`, rerun at K = 5, three-level, with censoring | `1e-12` agreement; the stitched Step 2 (M7a) and the out-of-fold training mechanism (M7b) each move the estimate by more than `1e-4` at K = 5 |
| SDR multiply robust patterns | a pattern that is right at every node hides a node-specific error | patterns with the outcome wrong at nodes {2, 4} and the ratio wrong at {1, 3, 5}, and the reverse | the exact-law estimate equals the truth to `1e-10` in both patterns; an LTMLE fit in the same pattern misses by more than `1e-3` |

## 5. Studies

### 5.1 The law and the pilot

**Law.** One family for all three studies, in `tests/discrete_law_longitudinal_horizon.py`.

| node | conditional |
| --- | --- |
| $W$ | uniform on {0, 1, 2, 3}; $z = (W - 1.5)/1.5$ |
| $L_t$, $t \ge 2$ | binary, logit $-0.4 + 0.5 z + 0.9\, e(A_{t-1}) + 0.7 L_{t-1} - 0.2(t-2)$, so it depends on the earlier arm and on the earlier covariate (second-order history) |
| $A_t$ | m arms, softmax with a scale $1 + s(t-1)$ that sharpens the mechanism over time, a persistence term $1\{A_{t-1} = k\}$, and $L_t$ and $z$ terms |
| $C_t$ | logit $c_0 - 0.35(t-1) + 0.3 z - 0.5 L_t - 0.4\, e(A_t)$: retention falls over time and depends on the history and the arm |
| $Y$ | logit $-0.6 + 0.4 z + 0.9 z^2 - 0.6\,1\{z > 0.5\} + \sum_t 0.22\, e(A_t)(1 + 0.1 t) + 0.8 L_K + 0.4 L_{K-1} - 0.3 L_K e(A_K)$ |

$e(a) = a/(m-1)$. The $z^2$ and step terms make a main-terms GLM in $W$ misspecified at every node,
so the untargeted plug-in is biased and the update is nonzero (the two-node binary-$W$ finding).
$Y$ reads $L_{K-1}$, so a Markov-1 working model is wrong too. The support-loss level is the pair
$(s, c_0)$. The pilot used $(0.10, 3.5)$.

The coefficients above are the pilot's. They are not the declared law. Before declaration, a
search over a declared grid of $(s, c_0)$ and the arm-effect scale picks, per study, the law that
meets the criteria below. `test_long_horizon_design.py` recomputes every criterion from the oracle.

| criterion | requirement at K = 5 | reason |
| --- | --- | --- |
| moderate support | the 1st percentile of the cumulative follow probability among followers of each gated plan is at least 0.02, so the default lower bound of 0.01 never binds | gated calibration on the exact interval theory |
| severe support | the default bound binds on 2 to 10 percent of the followed node-5 paths of the static plans | the `support_loss` reporting family |
| untargeted bias | the exact-law bias of the unfluctuated sequential regression, in units of the targeted fit's EIF SD at the cell's n, is at least 3 for each `targeting_necessity` plan | the 0.15 SD paired margin cannot see a nearly unbiased plug-in |
| covariance | the exact correlation of the `always` and `switch` curves is at least 0.5 | the independent-SE control must leave the band |
| censoring | dropping the censoring factor moves each `censoring_necessity` estimand by at least 3 EIF SDs at the cell's n | the control must be powered |
| truths away from the boundary | every regimen mean in [0.15, 0.85] | the quasibinomial working models stay well conditioned |

**Pilot.** 400 replicates per law, n = 4,000, known mechanisms, quasibinomial GLM outcome
regressions, `g_bounds=(1e-8, 1)`. Readings at K = 3, binary:

| reading | value | consequence for the design |
| --- | --- | --- |
| bootstrap SD of one arm's SE ratio at 400 replicates | 0.033 to 0.037 | close to $1/\sqrt{2 \cdot 400} = 0.035$, so kurtosis adds little |
| SE ratio, dynamic and stochastic plans and their contrasts | 0.977 to 1.010 | candidates for gated calibration |
| SE ratio, static `high` (follower share 14 percent) and its contrast | 0.935 to 0.945, coverage 0.918 | a support-loss finite-sample shortfall at n = 4,000, not a calibration candidate at this n. It goes to the root-n ladder and to `support_loss` |
| independent SE of `high - low` over the spread | 0.940, equal to the joint SE | disjoint followers carry no covariance, so the covariance control needs the `switch` pair |
| independent SE of `mix - low` | 1.049 against a joint 0.991 | too small a separation to power a control |
| bias of `steps[0].initial` against the targeted fit, static plans | equal to two decimals | `steps[0].initial` is not an untargeted estimate (section 3.2) |
| LTMLE n_folds 1 and 5, SDR n_folds 1 | the SE ratios agree to 0.01 | one pooled dispersion serves all three estimators |

Readings at K = 5 (pilot law, `analyze.log`, `an2.py` output):

| law, n | plan | SE ratio (bootstrap SD) | coverage | median largest weight |
| --- | --- | --- | --- | --- |
| binary, $(s, c_0) = (0.10, 3.5)$, n = 4,000 | `mix` / `respond` / `low` / `high` | 0.905 / 0.948 / 0.867 / 0.850 (0.032 to 0.035) | 0.912 / 0.922 / 0.875 / 0.845 | not recorded |
| same law, n = 8,000 | same | 1.019 / 1.052 / 0.928 / 0.871 (0.033 to 0.038) | 0.950 / 0.952 / 0.908 / 0.872 | 28.5 / 95.7 / 355.6 / 368.3 |
| binary, milder $(0.0, 4.5)$, n = 4,000 | same | 1.014 / 0.976 / 0.954 / 0.950 | 0.955 / 0.958 / 0.928 / 0.875 | 12.1 / 63.4 / 162.9 / 194.1 |
| three levels, $(0.10, 3.5)$, n = 4,000, in sample / five folds | `mix` / `respond` / `low` / `high` | 0.913 / 0.865 / 0.866 / 0.468 and 0.922 / 0.915 / 0.964 / 0.536 | `high` 0.478 in sample | `high` reaches 1,628 at node 4 (`msmprobe.py`) |

Four conclusions shape the design.

1. **The K = 5 shortfall is a finite-sample effect of heavy weights, not a defect suspect.** Every
   plan's SE ratio rises from n = 4,000 to 8,000, by 0.06 to 0.11 for the policy and rule plans,
   which then read 1.02 and 1.05. The plans with the largest weights rise least. `LTMLE` in sample,
   cross-fitted, and `SDR` agree on the shortfall, which argues against an estimator-specific bug.
   The declared run still treats a red calibration row by the reading of section 5.6.
2. **Cross-fitting helps at weak support even with GLM learners.** At three levels and K = 5 the
   five-fold `low` ratio is 0.964 against 0.866 in sample, because a node regression on about 80
   followers overfits in sample. The `crossfit_overfitting` family keeps its tree learners; the
   page states this GLM reading as measured.
3. **The calibration n is set per K by rule, not copied.** The design test takes the smallest n in
   {4,000, 8,000, 16,000, 32,000} at which a fresh 400-replicate pilot on the declared law puts
   every gated arm's SE ratio in [0.98, 1.03]. On the pilot law that is 4,000 at K = 3 and 8,000
   for the policy and rule plans at K = 5. Static plans at K = 5 need more than 8,000. They keep a
   gated calibration cell at the n the rule picks, and the `support_loss` family publishes them at
   n = 4,000 too. The study does not drop static plans at K = 5, because they are the plain
   "sequence of offers" question of the beta objective (`roadmap.md:170`).
4. **The untargeted plug-in is far from the targeted fit only where the law makes it so.** At K =
   5, three levels, `steps[0].initial` for `mix` sits 0.48 targeted SDs off the truth against 0.06
   for the targeted fit. For the static plans the two agree. The section 5.1 criterion of 3 SDs for
   the full unfluctuated recursion is checked by the design test on the declared law.


### 5.2 Property families

A family is listed once, with the study columns that declare it. "Positive" cells are gated;
controls must fail; "reporting" cells publish values under a declared reading and no verdict.

Notation: S1 `long-horizon-ltmle`, S2 `long-horizon-categorical-ltmle`, S3 `long-horizon-sdr`.
"Known mechanism" means the law's probabilities passed as columns; "GLM" means the main-terms
quasibinomial outcome regressions, which are misspecified by design. The positive calibration
arm is therefore named `known_mechanism`, not `correctly_specified`, because the outcome model is
wrong on purpose (`property_verdicts.py:834-837` asks for exactly this). Every bias-type control
must have an exact-law displacement of at least 3 EIF SDs at its n, recomputed by the design
test; at 1,000 replicates the standardized-bias interval half-width is 0.081, so such a control
fails the 0.25 margin with probability above 0.999.

| family | cells | role | configuration | failure it targets | S1 | S2 | S3 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `interval_calibration` | per K in {3, 4, 5}: `respond_vs_ref__k{K}`, `policy__k{K}` (the `coin` or `mix` mean), `policy_vs_ref__k{K}`, `switch_vs_always__k{K}`, `static_contrast__k{K}` (`always_vs_never` or `high_vs_low`, at the n the section 5.1 rule picks) | positive, gated | known mechanism, GLM, the moderate law at the calibration n of section 5.3 | the curve, the covariance of paired plans, and the stochastic-node term over K nodes | yes (binary) | yes (three levels) | yes (binary at K = 3, 4; three levels at K = 5) |
| same | S1: `msm_duration__k5`. S2 and S3: `mix_vs_low__k5_crossfit`, `switch_vs_always__k5_crossfit` | positive, gated | as above; five folds for the cross-fitted cells | the projection curve; the pooled update (S2) and the training-fold recursion (S3) | yes | yes | yes |
| same | every positive: `shrunken_se_control` (SE times 0.8) and `noise_control` (one efficiency-bound unit of added noise), derived from the positive rows by `calibration_controls` (`property_verdicts.py:809-878`) | controls | no new fit | a curve that is right on average and wrong per replicate | yes | yes | yes |
| same | `switch_vs_always__k{K}__inflated_se_control` (and the cross-fitted one): the contrast SE from the two variances alone, dropping the covariance (pattern of `mar_attributable_properties.py:171-179`) | control, must rise above the band | no new fit | a contrast variance that ignores the paired covariance | yes | yes | yes |
| `support_loss` | `static__k5__{moderate,severe}__{default_bounds,no_bounds}` for `always`/`never` (S1, S3) and `high`/`low` (S2) | reporting | known mechanism, GLM, n as calibration; `g_bounds` default `(0.01, 1)` and `(1e-8, 1)` | the bias and under-coverage of weak support, and what the bound trades for it; publishes the binding share per node | yes | yes | yes |
| `root_n_and_efficiency`, `root_n_rate` | `static_contrast__k5__n_{2000,8000,32000}` | gated as shipped (sanity band, $n^{-1/2}$ rate) | known mechanism, GLM, moderate law | that the support-loss shortfall closes as n grows, and that the spread scales as $n^{-1/2}$ | yes | yes | yes |
| `double_robustness` | `respond_vs_ref__k5__{both_correct, outcome_correct, mechanism_correct, both_wrong}` | three positives, one control | saturated cell-mean outcome regressions are correct on this finite law; a constant mechanism is wrong | the sequential-regression and mechanism paths over five nodes | yes | yes | no (S3 uses the next family) |
| `sequential_double_robustness` | `P_odd`, `P_even` at n in {2,000, 8,000} (outcome wrong at odd nodes and mechanism wrong at even ones, and the reverse), `node3_both_wrong_control`, `ltmle_P_odd_control` | positives report bias with a verdict and coverage without one (Theorem 4 needs the rate product, as at two nodes); two controls | saturated or main-terms regressions, true or constant mechanisms, per node | the multiply robust property over five nodes, which a two-node law cannot separate from double robustness | no | no | yes |
| `targeting_necessity` | `{policy,respond}__k{K}__{targeted,untargeted}` | positive and control | known mechanism, GLM; the untargeted arm is `untargeted_plugin`, the full unfluctuated recursion | an update that does nothing at some node; the pilot shows `steps[0].initial` cannot serve | yes | yes | no (SDR fits no update; S3 publishes `untargeted` beside `transform` as a reporting pair) |
| `censoring_necessity` | `policy__k5__{declared, ignored}` | positive and control | the ignored arm fits the uncensored rows with no censoring columns | a dropped censoring factor, which is not ignorable here because $C_t$ reads $L_t$ and $A_t$ | yes | yes | yes |
| `categorical_probability_necessity` | `third_arm__k5__{assigned_probability, binary_complement}` | positive and control | the node-5 mechanism replaced by the binary complement of `BinaryComplementMechanism`, generalized to node K | a two-arm shortcut at the last node | no | yes | yes |
| `rule_necessity` | `respond__k5__{declared_rule, lagged_rule}` | positive and control | the control reads $L_{t-1}$ for $L_t$ | a rule evaluated on the wrong history | yes | yes | no |
| `policy_necessity` | `mix__k5__{declared_policy, uniform_control}` | positive and control | the control replaces each node's density by uniform | a policy table that is ignored | no | yes | yes |
| `crossfit_overfitting` | `cross_fitted__k5`, `in_sample_control__k5` | positive (SE ratio above `OVERFIT_SE_FLOOR`, coverage) and control | fully grown trees for the outcome regressions with a known mechanism, as the shipped categorical cross-fit study | own-row reuse over five nodes; the per-node leakage witness of section 4 covers the split itself | no | yes | yes |
| `type_i_error`, `power` | `switch_vs_always__k5__{sharp_null, alternative}` | gated | the sharp-null law replaces only the $Y$ table so that no arm moves $Y$ through any path; the alternative uses the declared law at the n whose exact power is at least 0.90 | size and power of the paired contrast | yes | no | no |
| `simultaneous_coverage` | `k5__simultaneous_band`, `k5__pointwise_joint_control` | positive and control | the band over every K = 5 plan mean | a band built from the pointwise critical value | yes | yes | no |
| `learned_mechanism` | `respond_vs_ref__k5__learned` | reporting | main-terms (multinomial) logistic treatment and logistic censoring learners, which are correctly specified on this law, so the interval should be conservative (Petersen et al. 2014, Section 3.7) | a non-H2 cell: the product term of section 2.3 is not zero | yes | yes | yes |


### 5.3 Sizing

**Calibration cells: the arm-pooled predictive rule.** A positive cell passes when the 99 percent
bootstrap interval of its SE ratio lies inside [0.93, 1.07] and the 99 percent interval of its
coverage lies inside [0.92, 0.98] (`registry.py` `Margins`, lines 55 and 59;
`property_verdicts.py:944-957`). Each gated arm's true SE ratio at the declared n is predicted as
$\rho_j \sim N(\bar r, s^2/k_{\mathrm{eff}} + \tau^2_{80})$, where $\bar r$ is the arm-pooled
pilot mean, $s$ the pooled bootstrap SD of one arm's ratio at 400 replicates, $k_{\mathrm{eff}}$ the
number of independent pilot arms, and $\tau_{80}$ the 80 percent upper bound of the between-arm
excess dispersion, $\max\{0, (k-1)\hat v/\chi^2_{0.20,k-1} - s^2\}$. Given $\rho_j$ and R, the
estimated ratio is normal with SD $s\sqrt{400/R}$ and the coverage is binomial at
$2\Phi(1.96\rho_j) - 1$. The family pass probability is the product over gated cells. R is the
smallest multiple of 400 with a family probability of at least 0.95. Code: `_x39/sizing.py`.

Pilot inputs: the 24 K = 3 arms of the plans that the rule admits at n = 4,000 (`respond`, `mix`,
and their contrasts with the reference, both arm counts, three estimator settings). $\bar r =
1.0009$, $s = 0.0354$, $\hat\tau = 0$ and $\tau_{80} = 0$. The three estimator settings share
replicates and agree to 0.01, so they are one arm each: $k_{\mathrm{eff}} = 8$ (two laws by four
plan quantities). Predictive SD 0.0125.

| R | one cell | 13 cells | 14 cells | 16 cells | 17 cells |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 4,000 | 0.9858 | 0.831 | 0.819 | | |
| 4,800 | 0.9931 | 0.914 | 0.908 | | |
| 5,200 | 0.9949 | 0.935 | 0.930 | 0.921 | 0.916 |
| 5,600 | 0.9963 | 0.952 | 0.949 | 0.942 | 0.938 |
| **6,000** | 0.9973 | 0.965 | 0.963 | **0.957** | **0.955** |
| 6,400 | 0.9980 | 0.974 | 0.972 | 0.968 | 0.966 |

For reference, a single cell at exactly $\rho = 1$ with no predictive spread passes with 0.935 at
2,000 and 0.977 at 2,400, which matches the brief's figures; the predictive spread and the family
product are what move R to 6,000.

| study | gated calibration cells | R |
| --- | --- | ---: |
| S1 | 5 per K (`respond_vs_never`, `coin`, `coin_vs_never`, `switch_vs_always`, `always_vs_never`) for K = 3, 4, 5, plus `msm_duration__k5`: 16 | 6,000 |
| S2 | 5 per K (`respond_vs_low`, `mix`, `mix_vs_low`, `switch_vs_always`, `high_vs_low`), plus two cross-fitted: 17 | 6,000 |
| S3 | as S2: 17 | 6,000 |

The design test recomputes R from a fresh pilot on the declared law and the declared n per cell,
and the declaration uses the larger of that R and 6,000. It never lowers R below the value above
after a verdict is seen.

**Controls.** Each SE control must leave the band. At R = 6,000 the ratio interval half-width is
$2.576 \times 0.0354 \times \sqrt{400/6000} = 0.024$.

| control | expected ratio | power |
| --- | --- | --- |
| `shrunken_se_control` (factor 0.8) | 0.80 | the interval tops out near 0.83 < 0.93: power above 0.999 |
| `noise_control` (one efficiency-bound unit) | at most $1/\sqrt 2 = 0.71$, lower when the fit is inefficient | above 0.999 |
| `inflated_se_control` | $\sqrt{(v_a + v_b)/(v_a + v_b - 2c)}$; at the design criterion $\mathrm{corr} \ge 0.5$ and equal variances, at least 1.41 | above 0.999 |

**Bias families** (`double_robustness`, `sequential_double_robustness`, `targeting_necessity`,
`censoring_necessity`, `categorical_probability_necessity`, `rule_necessity`, `policy_necessity`):
R = 1,000. A positive passes when the 99 percent interval of its standardized bias lies inside
0.25; the half-width is $2.576/\sqrt{1000} = 0.081$, so a positive with true bias below 0.15 SD
passes with probability above 0.99. Each control's exact-law displacement is at least 3 SDs
(section 5.1 criterion), so it fails with probability above 0.999.

**Root-n.** R = 1,000 per size; the shipped sanity band and rate rule.

**Type I error and power.** R = 2,000 per cell. Size: the rejection interval's upper limit must be
at most 0.10 (`type_i_margin` 0.05); at a true size of 0.05 the half-width is 0.0126, so it passes
above 0.999. Power: the design test sets n to the smallest multiple of 1,000 at which the exact
power $\Phi(\lvert\Delta\rvert/\mathrm{SE}_{\mathrm{EIF}} - 1.96)$ of `switch_vs_always` at K = 5
reaches 0.90; the floor is 0.80 and the interval half-width at 0.90 is 0.017, so the cell passes
above 0.99.

**Overfitting, band, support loss, learned mechanism.** R = 2,000 per cell. The overfitting positive
uses the shipped floor `OVERFIT_SE_FLOOR = 0.85` (`property_verdicts.py:163`); the in-sample tree
control must fall below it, which the two-node study measured far below (design test recomputes
on a 200-replicate pilot). The reporting cells carry no verdict; 2,000 replicates put the coverage
half-width near 0.013.


### 5.4 Primary scenarios and comparators

Every primary scenario draws n = 4,000 rows from the declared moderate-support law and fits
with the law's own mechanism, passed as probability columns to both sides, and quasibinomial GLM
outcome regressions (least squares on the transform for `SDR` before the horizon, as `lmtp` fits
it). Plans are fixed before any run.

| study | scenario | K, m | folds | plans (reference first) | comparator call | pairing reading |
| --- | --- | --- | --- | --- | --- | --- |
| `long-horizon-ltmle` | `binary_k3`, `binary_k4`, `binary_k5` | 3, 4, 5; 2 | 1 | `never`, `always`, `respond`, `switch` (`always` through node K-1, then 0) | R `ltmle` 1.3-0, `stratify=TRUE`, two calls per plan: targeted, then `gcomp=TRUE` | margins (`paired_difference` 0.15 SD) and the parity gate below |
| `long-horizon-ltmle` | `binary_k5_msm` | 5; 2 | 1 | six duration plans `dur0` to `dur5`, working model intercept + duration, unit projection weights | R `ltmleMSM` 1.3-0 | margins and the parity gate |
| `long-horizon-categorical-ltmle` | `categorical_k3`, `categorical_k4`, `categorical_k5` | 3, 4, 5; 3 | 1 | `low`, `high`, `respond`, `mix` (known stochastic at every node), `switch` | R `lmtp` at `9996b04`, `lmtp_tmle` through `lmtp_crossfit_adapter.R` with one fold; `mix` through `lmtp_policy_adapter.R` (four copies per unit; every policy probability is a multiple of one quarter) | margins. `cleverly` stratifies a label node on followers and `lmtp` pools with the arm in the design, so these are not exactness pairs (`canonical_stochastic_categorical_ltmle.py:16-27` reads the same difference at two nodes) |
| `long-horizon-categorical-ltmle` | `categorical_k5_crossfit` | 5; 3 | 5, the identical realized assignment on both sides | as above | `lmtp_tmle` at `9996b04`: per-fold fluctuation on validation rows | **comparator evidence, different estimator of a shared target**: `cleverly` runs the pooled update of Díaz et al. (2023), Section 5.2 Step 3; `lmtp` fits a fluctuation per fold on its validation rows (section 5.5). Margins and the statistical noninferiority rows only |
| `long-horizon-categorical-ltmle` | `binary_policy_k5` | 5; 2 | 1 | `never`, `always`, `coin` (known stochastic binary: 1/2 at node 1, 3/4 when $L_t = 1$ and 1/2 otherwise) | `lmtp_tmle` at `9996b04` with the policy adapter | `coin` is an all-policy plan: both designs span the same columns, so it is gate G1 (exact, below `1e-6` in a three-replicate smoke), as `ey_regimen[mix]` is at two nodes (`canonical_longitudinal_sdr.py:139-142`) |
| `long-horizon-sdr` | `sdr_binary_k3`, `sdr_binary_k4`, `sdr_binary_k5` | 3, 4, 5; 2 | 1 | as `binary_k*` | R `lmtp` at `9996b04`, `lmtp_sdr` through `lmtp_sdr_adapter.R` with the supplied per-node ratio and shifted values | margins (stratified against pooled designs) |
| `long-horizon-sdr` | `sdr_categorical_k5`, `sdr_categorical_k5_crossfit` | 5; 3 | 1 and 5 | as `categorical_k5` | the same | with fold-free known ratios the training-fold recursion equals `lmtp::cf_sdr` (`longitudinal-tmle.md:1007-1008`), so `mix` is gate G1 at one and five folds; the label and rule plans read margins |
| `long-horizon-sdr` | `sdr_policy_k5` | 5; 3 | 1 | `low`, `mix`, `taper` (`high` at node 1, the policy after) | the same | `mix` is G1; `taper` and the contrasts read margins |

The S1 property cells for `coin` (section 5.3) have no R `ltmle` primary pair, because `ltmle` takes no stochastic intervention. Their comparator evidence is the G1 row `coin` of S2's `binary_policy_k5`.

**Parity gate (G-P), `long-horizon-ltmle` only.** For each scenario and estimand, the root mean
square of `cleverly - ltmle` over the replicates is at most 1 percent of the root mean square of
R's targeting move, `ltmle (targeted) - ltmle (gcomp=TRUE)`. The 0.15 SD margin alone cannot see a
plug-in that is nearly unbiased (the pilot's `steps[0].initial` reading). Both sides fit the same
`Qform`, are handed the same `g`, follow the same followers, clip the initial regression to
`[1e-4, 0.9999]` on the R side, and use `alpha = 0.9995` on this side, so the shipped two-node study
agrees to between `1e-10` and `2e-7` (`ltmle_regimen_adapter.R:66-67`). G-P is a smoke gate on
eight replicates before declaration and a primary gate after the run.

**Replicates.** 1,200 per primary scenario. The primary truth rows read the default margins:
standardized bias inside 0.25 SD and coverage above 0.90, both on a 99 percent interval. At 1,200
replicates the bias interval half-width is $2.576/\sqrt{1200} = 0.074$ SD and the coverage
half-width at 0.94 is 0.018, so a calibrated cell passes with probability above 0.99. The binding
calibration claims sit in the property families, which are sized in section 5.3.

**Comparator pins.**

| comparator | pin | image | studies |
| --- | --- | --- | --- |
| R `ltmle` | 1.3-0, tarball sha256 `fb31d0dd...848aad`, source commit `338c029d` (`canonical_ltmle.py:29-34`) | `cleverly-ltmle-reference:1.3-0` (`tests/canonical/ltmle/Dockerfile`), unchanged | `long-horizon-ltmle` |
| R `lmtp` | commit `9996b04dcbb3ae0b1ef8862097c36d95e9f2fcf9` (DESCRIPTION version 1.5.5, a development commit), archive sha256 recorded by the Dockerfile at its first build | new `cleverly-lmtp:9996b04` from `tests/canonical/lmtp_9996b04/Dockerfile`, on `rocker/r-ver:4.5.2@sha256:fd4ccdd3...` (`canonical_ltmle.py:32-34`) | `long-horizon-categorical-ltmle`, `long-horizon-sdr` |


### 5.5 The `lmtp` 9996b04 audit

Read at both commits from raw.githubusercontent.com (`_x39/lmtp/`). The GitHub API and the
archive tarball are refused by this container's proxy, so the commit's own file list and message
were not read; the commit date and message come from `docs/references.md:681-686`.

| file | `f04a2b4` (1.5.4) | `9996b04` (1.5.5 in development) |
| --- | --- | --- |
| `R/tmle.R` | `estimate_tmle` reads the **training** ratios and weights (lines 23-24) and fits each node's fluctuation on the training rows (lines 78-79) | reads the **validation** ratios and weights (lines 23-24) and fits each node's fluctuation on the fold's validation rows `i_valid`, with the validation offset and weight (lines 75-79). The training rows' next pseudo-outcome takes the validation-fitted coefficient (line 81) |
| `R/sdr.R`, `R/estimators.R`, `R/theta.R`, `R/make_folds.R` | | identical (`diff` empty) |
| `R/utils.R` | | adds `summary.SuperLearner` (lines 107-113); `tmle.R` lines 17 and 100 now call `rbind_depth` and `rbindlist`. I did not find `rbind_depth` in the files I could read, so the build is gate G0 |
| `R/make_folds.R` lines 4-10 | with `V = 1`, training and validation are both every row | same |

**Verdict.**

1. One fold: both commits fit the fluctuation on the same rows, so every one-fold `lmtp_tmle`
   scenario gives the same result at either commit, and `lmtp_sdr` is the same code. G0 checks this
   byte for byte on one replicate of each one-fold scenario across the two images.
2. Five folds: `9996b04` is a per-fold targeting on held-out rows. Each fold's validation score is
   zero after the update, so the stitched curve has mean zero, which the training-fold update of
   `f04a2b4` does not give (the bug the commit records; `roadmap.md:395`). It is still not the
   pooled update that `cleverly` runs and that Theorem 3 of Díaz et al. (2023) certifies. Both
   commits estimate the same target. The cross-fitted pairs are therefore labelled "a different
   estimator of a shared target" (`roadmap.md:419`), read under margins, and never as parity.
3. Choice: pin `9996b04` for every new `lmtp` scenario. Under the best-option rule a comparator
   that is free of a recorded defect is the stronger witness, and at one fold and for `SDR` it
   costs nothing. A second registered study against `f04a2b4` would add a comparison with a
   construction that upstream withdrew as a bug, so it is not run.
4. Gate G0 (local, before the declaration commit): the image builds; `library(lmtp)` loads;
   every internal locator that `lmtp_crossfit_adapter.R` checks resolves at `9996b04`; the
   one-fold byte identity of point 1 holds; and a five-fold replicate runs. If any part fails, the
   row falls back to `f04a2b4` (`cleverly-lmtp-crossfit:1.5.4`) with the training-fold label of the
   shipped studies, and the declaration commit records the failure and the fallback before any
   run.


### 5.6 Declared red-cell reading, gates and budgets

**Publication policy.** All three studies publish under `gated` for every positive cell named in
section 5.2, and under `reporting` for the families marked reporting there. A study record reads
one policy, so each study that carries a reporting family registers under `reporting` with the
gated cells listed in its design test as merge-blocking, as `longitudinal-sdr` does
(`canonical_longitudinal_sdr.py:56-61`). `test_long_horizon_design.py` fails if any listed gated
cell is red.

**Declared red-cell reading** (written into each study module's docstring before the declaration
commit; AGENT-BRIEF "Reading a red calibration row").

| red cell | reading |
| --- | --- |
| a primary truth row of `cleverly`, a G1 row, a failed G-P gate | blocks the merge; diagnosis. A defect is fixed and the run repeats under a fresh declaration |
| a paired margins row | diagnosis. If it reads as the stratified-versus-pooled design difference (one fold) or as the pooled-versus-per-fold update (five folds), it gets an owner row declared before any re-run |
| a calibration positive cell | finite-sample only when its 99 percent SE-ratio interval contains 1, its coverage interval contains 0.95, and the diagnosis finds no defect. Then it goes to an owner row. Any other red calibration row is a defect suspect: diagnose, fix, re-run. An unfixed defect never ends as an owner row |
| a control that passes (fails to fail) | a design defect: the control measures the wrong thing. Fix the control or the law under a fresh declaration, never by buying replications |
| a `support_loss` or `learned_mechanism` cell | reporting; no verdict. The page states the measured bias, coverage and SE ratio, and the reading declared here: an SE ratio below one that rises along the root-n ladder is the support-loss finite-sample shortfall of section 2.4 |
| a replication that raises | never redrawn. The harness refuses a cell that lost a replication, so the run stops; the failing cell drops to an owner with its failure count as a page limit, and the run repeats without it with no other change (the rule of `canonical_stochastic_categorical_ltmle.py:34-41`) |

No budget, margin, law, learner, fold count or seed moves after a verdict is seen, except under the
red-cell rule's diagnosed-defect route with a fresh declaration commit.

**Budgets.** The Python times come from this session's fits on the pilot law (0.2 to 0.7 s per
fit at n = 4,000 for every plan of one scenario at K = 5; `fitprobe.log`, `pilot_*.jsonl`
timestamps). The R times are estimates scaled from the shipped `longitudinal-sdr` timing
(`tests/canonical/longitudinal_sdr/timing.csv`: 15.5 s per replicate for five two-node `lmtp`
scenarios at n = 2,000), linear in nodes, rows and policy copies; step 6 replaces them with
measured times before the declaration.

| phase | where | S1 | S2 | S3 | total |
| --- | --- | ---: | ---: | ---: | ---: |
| law search and design pilots (400 replicates per arm and n) | cloud, Python | 2 | 3 | 3 | 8 CPU-h |
| property phase: calibration at R = 6,000 | cloud, Python | 11 (K = 5 static at n up to 32,000 is 7 of it) | 15 | 14 | 40 |
| property phase: every other family | cloud, Python | 9 | 9 | 8 | 26 |
| primary Python phase, 1,200 replicates | local, with the R phase | 1 | 2 | 2 | 5 |
| R phase, 1,200 replicates | local, Docker | 15 to 30 (`ltmle`, two calls per plan; `ltmleMSM`) | 50 to 70 (the five-fold scenario is about 60 percent) | 45 to 65 | 110 to 165 |
| smoke and gates G0, G-P, G1 | local | under 1 | under 1 | under 1 | 2 |

The cloud total is about 74 CPU-h, about 19 hours on four cores, saved in parts. The local total is
about 117 to 172 CPU-h. Each study is one queue item. Under the best-option rule none of these
numbers lowers a replicate count or a sample size.



## 6. Docs

Every reader-facing edit follows the STE rules of `CLAUDE.md` and the documentation procedure of
`docs/development/contributing.md`. After the edits: `python -m tests.prose`, judge every finding,
`python -m tests.prose --update`, record `accepted: <reason>` rows in `tests/prose-report.md`, and
`nox -s docs`.

| page | change |
| --- | --- |
| new `docs/technical-reference/method-evidence/long-horizon-longitudinal-tmle.md` | the `long-horizon-ltmle` page: what was compared, accuracy, the R `ltmle` pairing and the G-P gate, properties, measured values, limits. It carries the section 2.5 table in its own rows, and labels the R pairing "comparator evidence" (RM42 later adds the formal comparator-backed label, `roadmap.md:413-414`, `578`) |
| new `.../long-horizon-categorical-longitudinal-tmle.md` | the same for `long-horizon-categorical-ltmle`. The cross-fitted pairs carry the "different estimator of a shared target" label and the section 5.5 audit summary |
| new `.../long-horizon-sequentially-doubly-robust-estimation.md` | the same for `long-horizon-sdr`, including the node-alternating multiply robust patterns |
| `.../method-evidence/index.md` | three entries |
| `.../method-evidence/validation-grid.md` | three rows; the counts derive from the committed results (`tests/unit/test_method_evidence.py`) |
| `.../method-evidence/red-cells.md` | only if a declared route produces an owner row |
| `docs/technical-reference/longitudinal-tmle.md` | the evidence table at 1296-1312: three rows, and "the twelve registered longitudinal TMLE rows" (1310) becomes the new count. A short "Several decisions" subsection under "Validation issues special to this method" (1245): the weighted exact realization, support loss over K, and the consistency-versus-interval table. The SDR contract (979-991): one row that points to the K-node evidence. The known stochastic policies section (212-348): the K-node evidence link |
| `docs/technical-reference/evidence.md` | the longitudinal table (362-383): a row "end-of-study, 3 to 5 nodes, binary and categorical, static, dynamic and known stochastic" naming the new oracle, the section 4 witnesses and the three studies |
| `.../sequentially-doubly-robust-estimation.md`, `.../ordinary-categorical-longitudinal-tmle.md`, `.../cross-fitted-categorical-longitudinal-tmle.md`, `.../stochastic-categorical-longitudinal-tmle.md`, `.../ordinary-end-of-study-longitudinal-tmle.md` | each Limits row that says "two nodes" links the K-node page. No other text changes |
| `docs/technical-reference/index.md` | the longitudinal row gains the three studies |
| `docs/development/method-benchmarking.md` | the `lmtp` row at 173 states the `9996b04` audit verdict and that the long-horizon studies pin it. The "Choose the comparator" survey gains one line |
| `docs/references.md` | the `lmtp` entry (681-686) gains the audited lines of `9996b04` `R/tmle.R` and the pin |
| `docs/user-guide/longitudinal.md` | one paragraph near the cross-fitting text (around line 52) and one near the SDR text (around line 286): the evidence covers 3 to 5 decisions with censoring, and weak support at later nodes widens intervals and can make them short at moderate n; read `diagnostics.support()` |
| `docs/roadmap.md` | delete the X39 section (652-670) and its milestone row (216). Rewrite the two "first beta is ready" bullets (279-284) so they link the three evidence pages instead of the removed anchor. Grep `docs/` and `tests/` for `x39-longitudinal-evidence` and `X39` and fix each reference (the only ones at `bb7a0ce` are in `roadmap.md`) |


## 7. Order of work and dependencies

| step | work | where | depends on |
| --- | --- | --- | --- |
| 1 | oracle module, estimator-side plans, the weighted-realization bridge witness on the two-node law | cloud | nothing |
| 2 | section 4 witnesses and mutations; the K = 5 refusal tests | cloud | 1 |
| 3 | law search and design test (section 5.1 criteria, section 5.3 sizing from a fresh pilot on the declared law) | cloud, background, within the probe limits (n up to 8,000, two processes) | 1 |
| 4 | study and property modules, registration, R runners, Dockerfile for `9996b04` | cloud (Python), runners written in the cloud and never run there | 3 |
| 5 | Opus high pre-queue design review | plans repo | 4 |
| 6 | local smoke: G0 (`lmtp` audit gate), G-P on eight replicates, G1 on three, timing of one replicate per scenario to replace the section 5.6 R estimates | local queue | 4, 5 |
| 7 | declaration commit: law, n, replicates, margins, seeds, red-cell route, budget | branch | 6 |
| 8 | property phases | cloud, saved in parts | 7, and the merge points below |
| 9 | primary and R phases with `--skip-properties` | local queue | 8 |
| 10 | post-run review, docs, prose ledger, `nox -s docs`, PR | cloud | 9 |

**Dependencies on other rows** (TRACKER.md at plans `a47de6c`):

| row | state | effect on X39 | X39 waits? |
| --- | --- | --- | --- |
| X32a (repeated-outcome curves, LTMLE) | implementing, not merged | changes `sequential.py` (`seed_carried` gains `horizon=`; a repeated container) | steps 1 to 7 do not wait. The declared runs (8, 9) wait for X32a to merge, because a long regeneration runs once, after its inputs settle. If X32a merges later than step 7, re-run the step 6 smoke at the merged head and compare byte for byte before step 8 |
| X22 and X33 (targeting and fitting options) | X22 waits for X32; X33 built on its branch, not merged | each option keeps its default bit-identical (`roadmap.md:217`) | no. The X39 smoke artifacts become their determinism witness: after either merges, a byte comparison of the eight-replicate smoke must read identical |
| X38 (long-panel adapter) | not started | none; X39 builds wide frames | no |
| X46 (repeated longitudinal cross-fitting) | not started | reuses the X39 laws and the paired-covariance controls | no; X46 waits for X39 |
| X19 (IPSI over time) | implementing | touches the shared engine through `ipsi.py`, and the tracker records a PhaseResult fix on main | no wait. Merge `origin/main` before the declaration commit |
| RM39b2 (property-loop resilience) | in progress | changes the property-phase driver every study uses | the X39 property modules follow whatever contract is on main at step 4; merge main again before step 7 |
| X4 (SDR) | merged | the SDR engine X39 measures | no |


## 8. Open questions

| # | question | recommended answer |
| --- | --- | --- |
| Q1 | The papers behind section 2 (Díaz et al. 2023 DOI 10.1080/01621459.2021.1955691; van der Laan & Gruber 2012; Petersen et al. 2014; Luedtke et al. 2017; Rotnitzky et al. 2017) were not readable from this container. The plan cites them only at the locators `docs/references.md` records. Is that enough? | Enough for the plan, not for the pages. Before the section 6 theory edits, the implementer reads the DOI versions (or the copies `docs/references.md` names) at those locators and records any difference in the progress file. A locator that moved changes the page, not the design |
| Q2 | `9996b04` is a development commit (DESCRIPTION 1.5.5), not a release. Pin it? | Yes, behind gate G0, with the declared fallback to `f04a2b4`. It is free of the recorded training-fold defect, and at one fold and for `SDR` it is the same code as the shipped pin |
| Q3 | Re-point the shipped two-node cross-fitted `lmtp` studies to `9996b04`? | No. No result-determining change touches them, and their pages already label the training-fold construction. A re-run would buy no claim. The `method-benchmarking.md` row states both pins |
| Q4 | Add survival or competing-risk curves over 3 to 5 nodes? | No. The row and the "first beta is ready" bullets name end-of-study evidence, the curves have their own rows (X14, X32), and the pages state the limit. If the reviewer reads the bullets as covering censoring-as-outcome, add one `binary_k5_survival` scenario to S1 against `ltmle(survivalOutcome=TRUE)`; the oracle supports it with one more $Y_t$ table |
| Q5 | Static plans at K = 5 need n above 8,000 on the pilot law for a calibrated interval. Keep them gated at a larger n, or make the law milder until n = 4,000 suffices? | Keep the law realistic and raise n by the section 5.1 rule (up to 32,000). Making the law milder to save cost would test a different support regime from the one the row names. The `support_loss` family publishes the same plans at n = 4,000 |
| Q6 | Three studies, or one per estimator as the acceptance line reads? | Three. A study record names one `reference` (`method-benchmarking.md:205-208`), and `LTMLE` needs R `ltmle` for the binary regimen and MSM cases and `lmtp` for the categorical and stochastic ones. `SDR` gets its own |
| Q7 | Should the `inflated_se_control` use a contrast users ask for? | Yes: `switch_vs_always` is "stop the offer at the last decision", a natural sequential question, and the only kind of pair whose curves are strongly correlated. The pilot shows disjoint-follower contrasts carry no covariance to test |
| Q8 | $k_{\mathrm{eff}} = 8$ in the sizing rule is a judgement: the 24 pilot arms share replicates. | Keep 8 for the plan, and make the fresh pilot settle it. With $k_{\mathrm{eff}} = 4$ the predictive SD is 0.0177 and 17 cells pass together with only 0.71 at R = 6,000 and 0.83 at R = 8,000 (`_x39/sizing.py`), so the band, not R, would bind. The design-test pilot therefore draws independent replicates per gated arm, which makes $k_{\mathrm{eff}}$ the arm count, and declares the R its rule returns |
| Q9 | The declared runs wait for X32a to merge. If X32a is late, may X39 declare first? | Only with a byte-identity witness: the eight-replicate smoke at the X39 head and at the merged head must agree. Otherwise wait, because a regeneration runs once, after its inputs settle |

