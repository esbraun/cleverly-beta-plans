# X2 plan, PR 2: replicate-weight designs for the longitudinal engines

Rev 1, 2026-12-02. Addendum to `plan.md` rev 6.1, which stays the source for the theory (2.1-2.5),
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
