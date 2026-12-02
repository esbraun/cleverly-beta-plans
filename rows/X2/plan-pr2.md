# X2 plan, PR 2: replicate-weight designs for the longitudinal engines

Rev 2, 2026-12-02 (rev 1 plus section 10, which adopts `plan-pr2-review.md`; where they differ, section 10 wins). Addendum to `plan.md` rev 6.1, which stays the source for the theory (2.1-2.5),
the operator, the refusal texts (1.2) and S2's law (5.2). This file turns plan 1.3's PR-2 rows,
3.6 and 5.2 into steps against cleverly-tmle `main` = `f87df5c7` (PR 1 merged as #951 at
54ff6300c). Every `file:line` below is at f87df5c7.

## 0. What PR 2 adds for users

Survey data with replicate weight columns (BRR, Fay, JK1, JKn, bootstrap, other) work with
`LTMLE`, `SDR`, `IPSI` and the binned survival route (`TimeToEvent(grid=...)` through LTMLE), with
the linearized replicate variance and a Student t reference on the design df. `LTMLE` in sample
with GLM nuisances also takes `replicate_variance="refit"`. X2 then leaves the roadmap.

## 1. Data layer

1.1 `LongitudinalData` (`longitudinal/data.py:390`) gains `replicates: ReplicateWeights | None =
None`, as `CausalData.replicates` (`data/causal_data.py:446`). Units are rows, so every PR-1 rule
applies to unit-level columns unchanged.

1.2 `from_frame` (`:531`), `from_long_panel` (`:1109`) and `from_time_to_event` (`:1445`) take
`replicates: ReplicateDesign | None`. Each resolves the design with
`resolve_replicates(replicate_columns(...), weights, design, cluster_codes, strata_column)`
(as `causal_data.py:960-974`), and the resolved groups replace `cluster`. `id=` on these
containers is the cluster column (`:846`), so it is the PR-1 `id=` (checked by `check_groups`).
On `from_long_panel`, the replicate columns and `strata` must be constant within a unit, as
`weights` must be; a column that varies refuses with the long-panel weights text adapted
(`invalid_declaration`). The unit key (`unit_ids`) stays separate from the PSU groups.

1.3 `subset(idx)` subsets `replicates` (`ReplicateWeights.subset`, as `causal_data.py:1713`);
repeated indices refuse with the 1.2 bootstrap text (as PR 1's `CausalData.subset`).
`with_replicate_weights(r)` mirrors `causal_data.py:1755-1789`: weights `m_r w`, `replicates=None`,
groups kept. The arm guard becomes a node guard: if replicate `r` gives no weight to every unit
following a declared regimen through the horizon, the regimen's mean is undefined there and it
raises `DataError`; the refit then withholds (`replicate_refit_plugin`), as PR 1 does.

1.4 The containers `LongitudinalTreatment` (`study.py:1813-1816`), binned `TimeToEvent`
(`:2218-2219`) and `LongPanel` (`:2466-2469`) pass `replicates` through, and the interim
refusal is removed from all three and from `methods.py:1776-1778`. `INTERIM_LONGITUDINAL_REFUSAL`
is deleted (no alias), with its test (`test_replicate_weights.py:1369`) and its row in
`test_refusal_codes.py:331`.

1.5 Inherited refusals stay or are added, each pinned in T14:
- continuous-grid `TimeToEvent`: already refused by X6 (`study.py:2205-2217`);
- the continuous-time longitudinal design (`survival/_longitudinal_data.py`): new X6 text from
  plan 1.2 ("The continuous-time longitudinal TMLE takes no observation weights or clusters, so it
  has no replicate design (roadmap X6).");
- `SurvivalDRTMLE` (X62), `SurvivalCTMLE` (X51), `TrialWithExternalData` / adaptive TMLE (F40):
  their weight or cluster refusal fires first; T14 asserts the text and code on a longitudinal
  replicate container, not only a point one.

## 2. Estimators

All in `_SequentialEstimator` (`longitudinal/estimator.py:5762`), shared by `LTMLE` (`:9988`),
`SDR` (`:10468`) and `IPSI` (`:10783`).

2.1 **Keyword.** `replicate_variance: ReplicateRoute = "linearized"` on the three constructors,
validated against `REPLICATE_VARIANCES`. `Inference.replicate_variance` is forwarded by
`methods.py` (replacing the interim refusal at `:1776`).

2.2 **Route.** `_jackknife_configuration_refusal` (`:6009`) and `_jackknife_data_refusal`
(`:6041`) take `route: RefitRoute | None` resolved by a `_refit_route()` as `tmle.py:1750-1760`.
Under `"refit"`: the engine check refuses SDR and IPSI with `SDR_JACKKNIFE_CONSTRUCTION` /
`IPSI_JACKKNIFE_CONSTRUCTION` through `jackknife_learner_refusal(what, "refit")`; `repeats != 1`
likewise; the "two variances" `n_bootstrap` / `variance=` check is skipped (2.3 owns them); the
data checks (learned regimen, continuous node, the learner rule over every nuisance role)
run with route-formatted texts; the "no clusters" check reads the replicate groups and is
unreachable on a replicate container. Every text under `cluster_variance="jackknife"` stays
byte for byte (pinned by `test_cluster_jackknife.py`).

2.3 **Replicate refusals, construction then data, before the route (plan 1.1 "Order").**
- construction, under `"refit"`: `cluster_variance="jackknife"` → `jackknife_beside_replicates()`;
  `n_bootstrap` → `BOOTSTRAP_REFUSAL`; `n_folds > 1` → `CROSS_FIT_REFIT_REFUSAL`;
  `variance="policy_weighted"` → `POLICY_WEIGHTED_REFUSAL`;
- data (in the preflight, before `_jackknife_data_refusal` at `:7184`), when
  `prepared.replicates is not None`: the same four for the linearized route
  (`jackknife_beside_replicates`, `BOOTSTRAP_REFUSAL`, `POLICY_WEIGHTED_REFUSAL`). A continuous
  treatment node is refused only under (R) (2.2); its (L) fit ships experimental;
- `replicate_variance="refit"` on data without replicates → `REFIT_WITHOUT_REPLICATES_REFUSAL`.
- The baselines `SequentialGComputation`, `SequentialIPW`, `ParametricGFormula` (`:11146-`) and the
  longitudinal structural nested mean model refuse with `baseline_refusal(engine)`
  (`api_redirection`) at the preflight.

2.4 **Folds.** When `replicates.strata` is declared, `_draws` (`:9901`) draws over the groups with
`psu_balanced_folds` (`learners/crossfit.py:1378`) and `V = min(n_folds, min_h n_h)`, as
`tmle.py:6506-6515`. `unbalanced_psu_folds` (`_support.py:654`) is extended to the longitudinal
estimator (`n_folds` in place of `cross_fit`), and the longitudinal key adds the qualifier.

2.5 **(L).** After the median (`:6953`, before the jackknife line `:6955`), when
`prepared.replicates is not None`: each draw's estimates go through `replicate_estimates(...)`
before `median_estimates`, so the median carries the record (as PR 1's `tmle.py:4330`, T17);
in sample there is one draw. `support_of` reads `support_for(classification, status, df)`.
Statuses: the cluster-count statuses map back (`CLUSTER_STATUSES`); `replicate_estimates` raises
the `second_moment` / `policy_weighted` refusals for any such estimate. The boundary-node
supplement adds to the replicate variance (`with_linearized` already adds `node.node_variance`).

2.6 **(R), LTMLE only.** `_replicate_refit(prepared, estimates, draws[0], classification)`
mirrors `tmle.py:4670-4757`: `refitter.replicate_variance="linearized"`, `keep_learners=False`,
`simultaneous=False`, `n_jobs=1`; one `refitter.refit(prepared.with_replicate_weights(r),
frozen_folds=(folds,), frozen_seeds=(seed,))` per column; `refit_estimates(..., floor=None)`.
No floor: plan 1.1 limits the floor to the point TMLE, whose family refusal is a measurement at
6 clusters; the longitudinal jackknife ships, so (R) on LTMLE reads the (L) tiering
(`"replicate"` / `"replicate_below_floor"` by design df). The warning text is PR 1's.
`_plan_replicate_refit` is added to the longitudinal plan builder (`:7741`), counting one refit per
column, as `_plan_jackknife`.

2.7 **Bands.** The jackknife branch at `:6967` sets `bands=None`. Replicate estimates instead go
through the multiplier code, which already reads `estimate.replicate`
(`inference/multiplier.py:877-901`, `:989`): Gaussian draws over `replicate_band_units` with a
t reference at the smallest design df (PR 1's rule). Repeated isotonic bands and the survival
curve's band take the same path. T22 pins one survival-curve band.

2.8 **Centring check.** The longitudinal efficient curve is the sum of node scores, each solved
by the node's targeting step, so $t_0=\sum_t\bar\epsilon_t$ per regimen mean, and a contrast's
$t_0$ is the signed sum over its regimens. `replicate_centring_warning` gains a longitudinal
branch: the bound is $\tau=\sum_{\text{regimens}}|\lambda_k|\sum_t\tau_{k,t}$ with $\tau_{k,t}$ the
node's own stopping threshold as the solver reads it (`stopping`, `:1644`;
`fluctuation/_score.py:430-449`), checked only on converged fits, at `STOPPING_SLACK`. Estimates
whose gradient onto regimen means is not exact (MSM coefficients, survival transforms other than
the curve, IPSI's incremental means) are unchecked, as PR 1 leaves non-gradient estimates
unchecked. If the solver does not expose per-node thresholds on some path (hazard survival), that
path is unchecked and the docstring says so.

2.9 **Support key.** `longitudinal_key` (`_support.py:1915`) adds `("replicate_type", type)` and
`("replicate_variance", route)` options (as `_support.py:1708-1712`); `_with_dependence` already
reads `data.replicates` and needs `replicate_design_df` to accept a `LongitudinalData` (no
baseline strata). The `t`-tier and few-cluster rules never read a replicate key.

## 3. Operations on longitudinal replicate fits

Every operation that reads an estimate's variance either reads `variance_operator(data)` or the
stamped record, or refuses. Expected, each checked by a sweep row (6.2 of plan):

| operation | (L) | (R) |
| --- | --- | --- |
| `contrast`, `covariance`, `simultaneous_bands`, `plotting.forest`, `plotting.curve` | supported (records) | supported (refit covariance) |
| `refute` (`placebo`, `random_common_cause`, `future_treatment`, ...) | supported, carrying the design | supported |
| `refute` `bootstrap_stability`, `bootstrap_measurement_error`, `run_bootstrap` | refused (plan 1.2) | refused |
| longitudinal `positivity_report`, `balance_time`, `nuisance_models` | unchanged | unchanged |
| `evalue` | supported | supported |
| any longitudinal sensitivity limit reading a curve variance (`truncation_curve`, the longitudinal omitted-variable bound, if reachable) | through `variance_operator` | refused with `REFIT_LIMIT_REFUSAL` (F28) |

The implementation lists the actual reachable set from `validation/` and `sensitivity/` and adds a
row for each one not above; nothing silently reads the influence-curve variance.

## 4. Roadmap X2 references

PR 2 deletes X2 from `docs/roadmap.md` (section, priority line `:76`, table line `:154`).
Every refusal naming roadmap X2 must then name a live item or none:
- `INTERIM_LONGITUDINAL_REFUSAL`: deleted (1.4).
- `TARGETING_CURVE_REFUSAL` (`inference/replicate.py:177-189`, raised from `targeting_curves.py:1386`,
  `_curve_assessment.py:409`, `study.py:7411`): the targeting curve's intervals come from
  half-sample draws of independent units, and a replicate analogue needs its own derivation and
  witness (the half-sample is not one of the six types). **Recommend** re-homing it as a new part
  of X98 "Score assessment compositions", the existing item that owns `assess_score`
  compositions, keeping code `inference_gap`. Not a new item. Alternative: drop the roadmap id.
- Docstrings that say "roadmap X2" (`study.py:1762`, `:2102`, `:2419`) are rewritten to the
  shipped behaviour.

## 5. Tests (fast tier)

Added to `tests/unit/test_replicate_weights.py` (or `test_replicate_weights_longitudinal.py` if
the file passes the memory budget; it joins the library tier list either way).

| # | witness | mutation control |
| --- | --- | --- |
| T21 | LTMLE in sample on a 2-node frame whose replicates are the JK1 deletions of each of $J=9$ PSUs: (L) SE equals the `id=` cluster-IC SE of the same fit to `rtol=1e-10`; point estimate bit for bit; `reference_df == J-1`; `variance_source == "replicate"` | stamp regimen 1's curve on the contrast |
| T22 | BRR on $L=8$ strata (`hadamard(16)` columns): LTMLE contrast variance equals $\lambda^\top\hat\Sigma\lambda$ over the two regimen means; a survival curve band's critical value matches a direct max-t quantile to MC tolerance; SDR and IPSI (L) SEs equal `replicate_variance(curve)` of their stored curves | read the cluster IC variance for SDR |
| T23 | repeats=2 cross-fitted LTMLE with `strata=`: folds are PSU-balanced ($V=\min(n_\text{folds},2)$), every estimate carries `replicate` after the median, no `unbalanced_psu_folds`; without `strata=` the qualifier attaches | drop the record in the median |
| T24 | (R) LTMLE: JK1 refit replicates equal direct `refit(data.subset(keep))` (the delete-one-PSU jackknife refits) to `rtol=1e-10` with unpenalized GLMs and `rtol=1e-3` penalized; a BRR frame where one half-sample holds no unit following a regimen withholds with `replicate_refit_plugin`; no floor status on LTMLE at 6 PSUs | refit with full weights (equality fails); drop failed replicates (status must stay withheld) |
| T25 | refusals: every 2.3 row and the route rows (SDR, IPSI, repeats, learned regimen, continuous node, non-parametric learner) by text, code and roadmap under `"refit"`; jackknife texts unchanged; baselines `api_redirection`; the inherited 1.5 rows on longitudinal containers; long-panel replicate column varying within a unit | gate on `cluster_variance` alone (the SDR refit then runs) |
| T26 | data layer: `from_frame`, `from_long_panel`, `from_time_to_event` each resolve the same groups and df as `CausalData` on the unit frame; `subset` keeps replicate rows; `with_replicate_weights` keeps groups | drop the replicate subset |
| T27 | centring check: a converged LTMLE fit raises no warning on any sweep kind; a hand-shifted node score raises it; a fit at `max_iter` is unchecked | scale the bound to $0.01\sqrt{\hat v}$ |
| T28 | support key options and qualifier on LTMLE, SDR, IPSI, survival; the S2 rows cover their cells and nothing else (an SDR fit reads experimental) | none |
| T15b | A/B replay of the longitudinal studies that read the changed code paths (fit without `replicates=` is byte for byte) on base and branch with `compare --rtol 0` | none |
| T16b | `save`/`load` round trip of a replicate LTMLE fit under both routes | none |

Sweep kinds (plan 6.2): `replicate_ltmle_jk1`, `replicate_ltmle_refit`, `replicate_survival_brr`,
plus `replicate_sdr_brr` and `replicate_ipsi_brr` (L only) so every engine's operations are swept.
Plot-matrix family `ltmle_replicate`.

## 6. Study S2 `replicate-weight-ltmle`

As plan 5.2 (law, levers, fit, arms, sizing), with these implementation facts:
- Law in `tests/studies/replicate_weight_laws.py` (S1's module), from
  `rows/X2/checks/r3_s2law.py`; truth by exact enumeration in the design test.
- `BinaryCellLogistic` in `tests/studies/replicate_weight_designs.py`, declaring
  `cleverly_learner_family = "parametric"` so `jackknife_learner` admits it for (R); the design
  test checks the 200,000-row fit to 1e-2 per cell.
- Arms: (L) BRR, (L) JKn, (R) BRR, (R) JKn; paired controls `iid_control`, `cluster_ic_witness`,
  mutation `jkn_with_jk1_constants`. G0 read against $c_4(31)$ (plan decision F15).
- Pilot: on the `"pilot"` stream, measures the fit time (plan assumes 0.3 s), the fitted-nuisance
  control ratios (may raise $c_V$, $c_S$ before the declaration), and the (R) withheld share.
  R = 5,600 stays unless the pilot's ratios fall outside `size.py`'s pessimistic values.
- Registration: rows `T60.{route}_in_sample_{brr|jkn}` for LTMLE, weighting `"fixed"`,
  dependence `"replicate"`; evidence page `method-evidence/replicate-weight-ltmle.md`.
- Design review (Opus medium) before the pilot and again before the declared run; runs in
  run-only Sonnet threads the coordinator starts; placement by `guide/studies.md`.

## 7. Docs (plan 7, PR-2 rows)

`longitudinal-tmle.md` replicate paragraph; `replicate-weights.md` (engines table, (R) on LTMLE
without floor and why); `inference.md` table rows; `data-design.md` longitudinal example;
`scope-and-refusals.md` (interim row removed, inherited X6/X62/X51/F40 rows name `replicates`,
baselines row); `method-evidence/replicate-weight-ltmle.md`; `evidence.md`, `index.md`; the two
longitudinal weighted evidence pages' pointer; `roadmap.md` X2 removed and X98's new part.
`python -m tests.docs_impact --worktree --body-file <draft>` and `nox -s docs` before the PR.

## 8. Order

1. Data layer, estimator wiring, refusals, sweep kinds, tests T21-T28 (one branch,
   `claude/project-thread-fx9gox`).
2. Implementation review (Opus medium), remediation until no blocker/major.
3. S2 law, learner, design test, declaration; design review; pilot runner; declared run runner.
4. Register, docs, docs_impact, PR (after S2 passes and is committed), CI, admin merge.

## 9. Open questions, with recommended answers

1. **(R) floor on LTMLE.** *Recommend* none (plan 1.1): the LTMLE jackknife ships and S2 measures
   (R) at df 31. A reviewer may ask for a floor at S2's df; then (R) below df 31 reads experimental
   by key (it already does: no row below), so no refusal is needed.
2. **Targeting-curve refusal's roadmap.** *Recommend* X98 new part (4).
3. **SDR/IPSI rows.** *Recommend* no registered row in PR 2 (plan 5.3): they read experimental.
   S2's budget stays on LTMLE, the engine (R) ships for.

## 10. Rev 2: the plan review's findings and how each is resolved

Review: `plan-pr2-review.md` (Opus medium, amend then implement, 0 blockers, 7 majors). Code on
`claude/project-thread-fx9gox` in cleverly-tmle; tests in
`tests/unit/test_replicate_weights_longitudinal.py` unless stated.

| Finding | Resolution |
| --- | --- |
| M1 SurvivalDRTMLE on a container with `is_weighted` false | `drift.py` `REPLICATES_REFUSAL` (implementation_gap, X62), checked before the weights row in `drift_design_refusal`. T25 pins a `combined=False` container without weights and a constant-weight one, with the mutation "no replicate check" (refusal is then `None`). |
| M2 stored draws | Stamping runs on every draw before the median and before any warning (it already did in code; plan 2.5's two spots read as one). T23 asserts a repeated fit's `contrast()` and `covariance()` read the records and every stored draw carries one; mutation "strip the draws' records" gives the contrast a non-replicate variance. |
| M3 bands | 2.7 rewritten: fit-time bands are skipped on every replicate fit (t reference), `result.simultaneous is None`, and an explicit `cleverly.inference.multiplier.simultaneous_bands(estimates, band_reference="t")` reads the records. `unprojected` is stamped with the same call. T22 calls the band explicitly; witness: an isotonic binned-survival fit at 48 PSUs has `simultaneous is None` and df 47 on every estimate. `plotting.curve` draws pointwise intervals only. |
| M4 `incidence_total`, truncation replay | `incidence_total` goes through `_linear` on a replicate fit (records or refit stack); test vs the replicate variance of the summed curve, mutation vs the PSU cluster variance (BRR, where they differ). `_refit_bound` stamps replayed estimates under (L); under (R) the truncation curve refuses with `REFIT_LIMIT_REFUSAL`. Both are sweep rows. |
| M5 summary | Longitudinal summary uses `replicate_reference_note` in place of the cluster t note when a record is present, appends `replicate_summary_line`, and labels the PSU count "the replicate design's PSU groups". T21 checks "J - 2" is absent. |
| M6 `pseudo_learner` | `_jackknife_data_refusal` adds the pseudo-outcome role for both routes (fixes the shipped jackknife too). T25 pins the forest refusal, with the mutation "outcome learner only" passing. The hazard path fits only the outcome, treatment, censoring and competing roles. |
| M7 centring check | 2.8 rewritten. `_longitudinal_centring_warning`: per regimen fit, $t_0=\sum_t\bar\epsilon_t$ (exact; the node score is a mean over $n$); bound = outcome range x $\sum_t \mathrm{tol}\,s_t$ under the shipped relative rule; the regimen's reported estimate is found by `parameter_index`, derived estimates by `uncentred_estimates`' exact-span route. Unchecked: repeats, declared rules, unconverged nodes, hazard path, fold-average plans, tuned caps. SDR and IPSI: every curve must be centred to 1e-10 of its largest entry. PR 1's `replicate_centring_warning` delegates to it for longitudinal results. T27 witness: continuous outcome of range above 50, `tol=1e-2`, `step_bound=0.02` (bounded steps leave real node scores): exact identity to 1e-12, $|t_0|\le\tau$, and the reported $|\text{range}\cdot t_0|$ exceeds the bound computed without the range factor, so dropping that factor would warn; mutation: a curve shifted by 10 x range is named. The "drop one node's $\tau$" mutation is not used: on this fit node 1 converges at 0 iterations with its score far inside its own threshold, so the control cannot be made to fail reliably; the range-factor and shifted-curve controls cover the bound's units and its use. |
| m1 roadmap | `TARGETING_CURVE_REFUSAL` moves to X92 as a new bullet; `roadmap.md:860`, `scope-and-refusals.md:182/184`, and the "roadmap X2" module docstrings are rewritten in the docs step. |
| m2 | Done in rev 1 code: the `BUILTIN_ALLOWED` justification rewritten, entry kept. |
| m3 folds | The draw lives in `_folds`. Every other `self.n_folds` reader tests `n_folds > 1` (cross-fitted or not), which the reduced V (at least 2) leaves unchanged; `config.n_folds` reads the drawn folds. Mutation: a random partition over the groups leaves some stratum in one fold. |
| m4 node guard | In `_replicate_refit`: before each refit, every node's followers in the full fit (`step.trained_on`) must hold positive replicate weight, else the refit fails with "no follower of ... has replicate weight at node t". T24 asserts that text. |
| m5 | Continuous-time longitudinal row dropped (no `replicates=` keyword there; a `TypeError`). |
| m6 learned regimens | `refuse_learned_regimen_data` names `replicates=` before the weights and `id=` rows. Under (R) a learned regimen cannot be reached: it needs `n_folds >= 2`, which meets the cross-fit refusal at construction. |
| m7 compositions | Table below; tests for a separable hazard one-step fit and a fold-average tuned fit (every estimate stamped). |
| m8 | 2.6 cites `few-cluster-floor-tmle` (LTMLE in-sample delete-one-cluster jackknife non-inferior at J = 4..19) for no (R) floor, with its limits (one node, deletion); S2 covers BRR. |
| m9 | T24 at `rel=1e-8`. |
| m10 | SDR and IPSI meet their engine refusal before the cross-fit row under refit (test with `n_folds=10`). |
| m11 | `_bootstrap_design` refuses a replicate container with `BOOTSTRAP_REFUSAL` before any draw (unreachable from the fits, which refuse `n_bootstrap` first; pinned anyway). |
| m12 | Warnings run after the replicate variance (stamp, then refit, then `_warn_parameter_statuses`). `_warn_dose_clusters` reads the PSU groups legitimately: the fold draw is over them. Listed in the PR body's `data.cluster` audit. |
| n1-n4 | Text fixes; `BinaryCellLogistic` goes in S2's study module. |
| n5 | `LTMLE.fit(frame, ...)` keeps no `replicates=`; the docs say replicate designs go through `LongitudinalData` containers or the `CausalStudy` designs. |
| n6 | Declined for the fast tier: an in-sample default-library LTMLE fit costs 30-120 s. The X129 Donsker gate is already pinned by the X129 tests on the shared classifier, which reads no replicate key. |

Found while remediating (PR-1 code, fixed in this row): a curve with no non-zero row (a separable
arm's contrast with its parent before the first event) read design df 0, and `replicate_estimates`
then withheld the whole fit. Such a curve now takes the design df; test
`test_m7_an_identically_zero_curve_is_not_a_fit_status`.

### Compositions, (L) and (R)

| Composition | (L) | (R) |
| --- | --- | --- |
| Static and dynamic regimens, MSM coefficients, contrasts, ratios, restricted means, `incidence_total` | linear in the stored curves (parent 2.4 row 3) | LTMLE in-sample with GLM roles |
| Competing risks, `eliminate=`, repeated outcomes | same | same |
| Hazard path (iterative and one-step), separable effects | same; tested | same route rules |
| `target="fold_average"` | each fold's Hájek mean linearizes to the stored fold-centred curve; tested | refused (n_folds > 1) |
| Population-target tuned caps | the tuning term is part of the stored curve | refused (cross-fit or continuous node) |
| MTP and stochastic policies | stored curve | refused (continuous node / learner rule) |
| Learned regimens | refused (X11 (b2) text naming `replicates=`) | refused |
| SurvivalDRTMLE | refused (X62) | refused |
| SDR, IPSI | own stored curves; exact centring check | refused (engine) |
| `variance="policy_weighted"`, bootstrap, jackknife beside replicates | refused | refused |

## 11. Rev 3: implementation-review remediation and S2 as built

The implementation review (`impl-review-pr2.md`, verdict "fix then ship") is resolved on tmle
`claude/project-thread-fx9gox` (commits a7ccfc39, 5a834a5f, 2b1a1307):

| Finding | Resolution |
| --- | --- |
| B1 | `StructuralNestedMean` redirects a replicate container with `baseline_refusal`; tested with its mutation. |
| B2 | `ratio()` carries the replicate and refit records (point TMLE and longitudinal); the log-ratio SE equals the delta method on the route's covariance; tested both routes. |
| M1 | `_plan_replicate_refit` counts one draw per replicate column (equal to the learner calls on the test design); `FitCounts.refits` gives the memory guard the bootstrap's parallel term. |
| M2 | `with_linearized` clears the floor fields; derived estimates read `influence_curve`. |
| M3 | The isotonic witness forces one projection move; both routes withhold the band, the clustered fit at the same moves builds one, and leaving the unprojected levels unstamped attaches it. |
| m1-m6 | Band critical value pinned to `replicate_critical_value` with a cluster-units mutation; T27 at 0.5 and 1.5 times tau, regimen and contrast routes; shipped fits pinned free of the centring warning; refit `DataWarning` asserted; `NO_REPLICATE_T_BANDS` summary line; refit route and MSM named unchecked (refit returns no warning). SurvivalCTMLE has its own `replicates=` refusal. |
| n1-n4 | Fixed (n3: the vacuous gate test is dropped; `test_t25_methods_refuse_the_sdr_and_ipsi_refit` covers the row). |
| n5 | No change: the only zero-curve path subtracts identical arrays, so the curve is bitwise zero; a relative tolerance would need a scale the curve alone does not carry. |

S2 as built (differs from plan 5.2 and section 6):
- **Law:** $c_V = 1.5$, $c_S = 1.0$, 31 strata of 2 PSUs, **40** sampled units per PSU (n = 2,480).
  At plan 5.2's $c_V = 2.0$, m = 20, the (R) refits separated in 16 of 30 draws. At the adopted
  law the oracle ratios are IID/stratified 0.677 and cluster/stratified 1.226. A (R) BRR refit
  fails on about 1.25% of draws (5 of 400 on the design review's stream; an earlier 200-draw
  count of 2 of 400 refit parts pooled BRR with JKn, which withheld none), from quasi-separation
  of the always-arm outcome regression in some half-samples; declared as
  `EXPECTED_WITHHELD_SHARE`, inside S1's `withheld_allowance`.
- **Learner:** `BinaryCellLogistic` lives in `tests/studies/replicate_weight_ltmle.py`; it is
  saturated for a fractional target on up to 3 columns (the sequential regressions), and main
  effects otherwise (a saturated 16-cell logistic separates in refits). The design test checks
  every node at 1,000,000 rows to 1e-2 per cell.
- **Identity arm:** with 2 PSUs per stratum, (L) BRR and (L) JKn are one number (pinned to
  1e-10); the record counts them as one measurement.
- **Cost:** per draw about 0.16 s (L), 0.7 s (R) BRR, 1.4 s (R) JKn, far under plan 5.2's budget.

S2 design review (`s2-design-review.md`, verdict "fix then pilot") is resolved in tmle 73975dbc:
the pilot fits (L) on 4,000 draws and each (R) part on 400, reading each (R) centre through the
paired (R)/(L) ratio; `pilot_decision` codifies declare / extend / diagnose; `linearized_jkn` is a
recorded identity arm left out of the sizing; a refit witness with a deliberate mutation; the
withheld share declared; post-pilot recompute test. Cluster witness floor 1.10; budget 6 CPU-h
(pilot 0.5). Round-2 review: `s2-design-review-2.md`.
