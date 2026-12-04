# Review of `plan-pr2.md` rev 1 (X2 PR 2: longitudinal replicate designs)

Reviewer: plan review, 2026-12-02. Code read at cleverly-tmle `f87df5c7` (a clean `git archive` of
that commit). Every `file:line` below is at f87df5c7 unless stated. The parent plan's theory
(rev 6.1, 1.1-2.5, 3.6, 5.2, 5.3, 6, 7) is not re-opened. The learner policy is in
`rows/X129/plan.md` and `guide/decisions.md` 2026-11-30. `guide/x129-plan.md` does not exist.

Note for the coordinator: `/home/user/cleverly-tmle` is checked out on
`claude/project-thread-fx9gox` and already has uncommitted PR-2 edits to `longitudinal/data.py`,
`longitudinal/panel.py` and `study.py`. So the data layer (1.1-1.3) is being implemented before
this review lands. Nothing below depends on those edits.

## Summary

The plan's skeleton is right. The data layer mirrors PR 1, (L) stamps through
`replicate_estimates`, and (R) reuses the route-parametrized jackknife. Most file:line citations
check out. The plan does not yet cover every place where a longitudinal fit would silently report
a cluster variance on the PSU groups:

- the stored draws of a repeated fit;
- the isotonic band;
- `incidence_total()`;
- the truncation-curve replay;
- the summary text;
- `SurvivalDRTMLE` on a replicate container whose `is_weighted` is false.

Two more problems:

- (R) inherits a jackknife gap: `pseudo_learner` is never checked. A small run confirms it.
- The centring check in 2.8 is correct in principle for the iterated-mean LTMLE. It is wrong in
  units, false-positive on tuned and fold-average plans, and its mutation control cannot fail.

The bands paragraph (2.7) describes fit-time bands that the code never builds on a t-reference
fit. The targeting-curve refusal belongs to X92, not X98.

**Verdict: amend then implement.** There are no blockers. The seven majors are amendments to the
plan text and the test table, with no rework of the approach.

## Findings

### Major

**M1. The `SurvivalDRTMLE` inherited refusal does not fire on many replicate containers, and the
LTMLE wiring would then stamp it.**
- Evidence:
  - Plan 1.5 relies on "their weight or cluster refusal fires first". Parent 1.2 says
    "`replicates=` requires weights". The requirement holds only for `combined=True`.
    `resolve_replicates` admits `combined=False` without `weights=` and sets `w = 1`
    (`data/replicates.py:778-781`).
  - `LongitudinalData.is_weighted` is `not np.allclose(weights, 1.0)` (`longitudinal/data.py:2397-2398`).
    It is therefore false for `combined=False` without weights. It is also false for any design
    with constant full-sample weights, such as an equal-probability PSU sample with JK1 columns
    (the shape of T21).
  - `drift_design_refusal` refuses `WEIGHTS_REFUSAL` only `if data.is_weighted`
    (`longitudinal/drift.py:1393-1394`). Nothing in `drift.py` reads `cluster`.
  - `SurvivalDRTMLE(LTMLE)` (`drift.py:1515`) runs LTMLE's `_fit_preflighted`, so the new (L)
    stamping, keyed on `prepared.replicates`, would put replicate intervals on a guarded survival
    DR-TMLE. That fit carries the reduced-regression (linear) remainder that parent 2.5 withholds
    for point DR-TMLE.
- Fix:
  - Refuse `data.replicates is not None` explicitly in `drift_design_refusal`, or in
    `SurvivalDRTMLE._refuse_prepared` (`drift.py:1818`), with code `implementation_gap`, roadmap
    X62, and a text that names `replicates=`.
  - T25 pins it on a `combined=False` container without weights and on a constant-weight
    `combined=True` container.
  - Audit every other site where the plan assumes "the weights refusal covers replicates".
    `SurvivalCTMLE` is safe: its `CLUSTER_REFUSAL` (`collaborative.py:417-418`) reads the PSU
    groups.

**M2. Repeated fits: the stored draws must carry the record, not only the median.**
- Evidence:
  - Plan 2.5 says "After the median (`:6953`, before the jackknife line `:6955`) … each draw's
    estimates go through `replicate_estimates(...)` before `median_estimates`". That places the
    stamping in two different spots.
  - `_draw_estimates` reads `repeat.estimates` (`estimator.py:2420-2431`). So do:
    - `contrast` and `ratio` (`:2593-2607`, `:2767-2780`) through `median_derived`;
    - `_linear` (`:3059-3074`), which also builds rmst, rmtl and `incidence_total`;
    - `covariance` (`:2540-2541`, `median_covariance`);
    - `_with_restricted` on a repeated fit (`:9099-9110`);
    - `median_bands([repeat.estimates …])` (`:9502-9503`).
  - If only the median is stamped, each per-draw derived estimate goes through `smooth_contrast`
    with `shared_replicates` returning `None` (`inference/results.py:712-713`). It then takes the
    cluster variance and cluster reference. `median_estimates` carries `parts[0].replicate`, which
    is `None` (`influence.py:3397-3399`). The result is a silent cluster variance on
    `contrast()`, `rmst()` and `covariance()` of a repeated replicate fit.
- Fix:
  - State that the stamping runs per draw, right after `_fit_draw` returns and before
    `LongitudinalRepeat`s are assembled (`:6871-6876`). Both the stored draws and the median
    input then carry `replicate`, as PR 1 does inside its draw loop (`tmle.py:4328-4335`).
  - Stamp before `_warn_parameter_statuses` (`:6954`), so no cluster-count status warns. See m12.
  - T23 adds assertions that `result.contrast(...)`, `result.rmst(...)` and `result.covariance()`
    on the repeats=2 fit have `variance_source == "replicate"`. Add the mutation "stamp only the
    median", which this assertion must fail.

**M3. Bands (2.7) do not work as written, and the isotonic path can attach a cluster band.**
- Evidence:
  - `_bands` returns `None` whenever an estimate carries a t reference (`estimator.py:9493-9496`,
    `has_t_reference`). Every replicate estimate carries `reference_df`
    (`inference/replicate.py:757`). So no replicate LTMLE fit builds a fit-time band, under (L)
    or (R). PR 1's point TMLE behaves the same way (`tmle.py:4526`).
  - "Repeated isotonic bands … take the same path" is wrong too: they are always `None`
    (`:6971-6976`).
  - The isotonic single-draw branch builds the band from `unprojected` (`:6976-6982`, built at
    `:8649-8656`). Those estimates are not in the stamped dict. At 40 or more positive-mass PSUs
    the cluster rule gives them no t reference (`FEW_CLUSTER_THRESHOLD = 40`,
    `_inference_status.py:132`; `_cluster_reference`, `estimator.py:5026-5028`). An isotonic
    survival LTMLE on, say, S2's 62 PSUs would then attach a band drawn from the cluster
    influence-curve covariance beside replicate pointwise intervals.
- Fix:
  - Rewrite 2.7:
    - fit-time bands are skipped on replicate fits, the summary prints `NO_T_REFERENCE_BANDS`
      (`longitudinal/_summary.py:1130-1131`), and `result.simultaneous is None`;
    - an explicit `cleverly.inference.simultaneous_bands(result.estimates, band_reference="t")`
      reads the records through `_replicate_units` (`multiplier.py:873-901`). `LongitudinalResult`
      has no `simultaneous_bands` method.
  - Stamp `unprojected` with the same call, or skip that branch when `prepared.replicates is not
    None`.
  - T22's band check uses the explicit call. Add a witness that an isotonic binned-survival fit
    at 40 or more PSUs has `result.simultaneous is None`. Its mutation, leaving `unprojected`
    unstamped, must fail.
  - `plotting.curve` then draws pointwise intervals only. Section 3's table should say so.

**M4. Two longitudinal operations read the cluster variance directly, and section 3 leaves them
"if reachable".**
- Evidence:
  - `LongitudinalResult.incidence_total()` on a single-draw competing-risk fit computes
    `influence_covariance(curve, cluster=self.data.cluster)` (`estimator.py:3358-3361`). On a
    replicate fit that is the PSU cluster-robust SE.
  - `longitudinal_truncation_curve` (`:13000-`) replays through `_refit_bound` → `_estimates`
    (`:12555`). That builds every point with `make_estimate(..., cluster=data.cluster)`
    (`:5189-5200`, `:5245-`), so each trim's interval is the cluster variance.
  - `longitudinal_truncation_refusal` refuses only the jackknife (`:12801-12802`), so (R) runs the
    curve with (L)-type limits and no refit.
  - The ratio-trim curve (`_ratio_trim_curve`, `:12877-`) shares the replay.
- Fix:
  - Name these in section 3.
  - Route `incidence_total` through `self._linear(...)` in the single-draw case too. That already
    handles both the records and the refit stack. Alternatively use
    `variance_operator(self.data)` under (L) and refuse under (R).
  - Stamp replayed estimates with `replicate_estimates(..., prepared.replicates)` in
    `_refit_bound` under (L).
  - Add `REFIT_LIMIT_REFUSAL` to `longitudinal_truncation_refusal` when `refit_fit(result)`.
  - Add a sweep row or test for each, with the mutation "use `data.cluster`", which must fail.
  - Keep the generic promise ("the implementation lists the reachable set") for anything else.

**M5. The longitudinal summary misdescribes a replicate fit's variance.**
- Evidence:
  - `longitudinal/_summary.py:1143-1150` appends `T_REFERENCE_NOTE` whenever an estimate has a t
    reference and `data.cluster` is set. On every replicate fit both hold. The note text is the
    cluster rule ("fewer than 40 clusters … J - 2 degrees of freedom … The fit has {clusters}
    clusters", `_inference_status.py:681-689`).
  - The variance line exists only for the jackknife (`_summary.py:1072-1074`).
  - The facts block prints a "Clusters" count from the PSU groups (`:628-632`).
  - PR 1 replaced the point equivalents (`_summary/_estimates.py:408-417`,
    `replicate_reference_note`) and pinned them (T13, `test_replicate_weights.py:1267`). The plan
    has no summary item.
- Fix:
  - Add a 2.10 "Summary" item:
    - use `replicate_reference_note` in place of `T_REFERENCE_NOTE` when a record is present;
    - append `replicate_summary_line(result.estimates)` beside the jackknife line;
    - label the PSU count as replicate groups.
  - Test it in T21 or T27: the summary names the design df and type, never "J - 2".

**M6. (R) inherits a jackknife gap: `pseudo_learner` bypasses the learner rule.**
- Evidence:
  - `_jackknife_data_refusal` checks only the outcome, treatment, censoring and competing roles
    (`estimator.py:6074-6085`).
  - Every node before the horizon is fitted by `pseudo_learner`, falling back to
    `outcome_learner` (`_pseudo_learner`, `:6480-6488`).
  - Run at f87df5c7 on a clustered `make_longitudinal` frame:
    `LTMLE(..., outcome_learner=LinearRegression(), pseudo_learner=RandomForestRegressor(), ..., n_folds=1, cluster_variance="jackknife")._jackknife_data_refusal(data, None)`
    returns `None`. The same call with a forest `outcome_learner` refuses.
  - Under plan 2.2, (R) would therefore refit a random forest at every node per replicate. That
    breaks the parametric theory gate that X129 keeps for the replicate refit (X129 plan 1.1
    site table, "X2 replicate refit … `parametric`").
- Fix:
  - Add `("pseudo", self.pseudo_learner)` to the roles when `pseudo_learner is not None`, for
    both routes. Fixing the jackknife in this row is in scope ("Issues are fixed in this row").
  - T25 adds a row and a mutation: drop the pseudo role, and the forest refit then runs.
  - Check whether the hazard path fits any learner outside these roles.

**M7. The centring check (2.8): the identity is right, but its units, scope and test are not.**
- Evidence:
  - The identity holds for the iterated-mean LTMLE. The stored curve is
    `w·(value_1 − ψ) + w·Σ_t clever_t·(pseudo_t − targeted_t)` with
    `ψ = average(value_1, weights=w)` (`sequential.py:4815-4823`). The plug-in part averages to 0
    exactly, so $t_0=\sum_t\bar\epsilon_t$ per regimen. A contrast's $t_0$ is the signed sum, and
    $\tau=\sum_k|\lambda_k|\sum_t\tau_{k,t}$ is the right bound.
  - Four problems:
    1. **Units.** The node scores and their thresholds live on the targeting scale
       (`influence_curve_scaled`, `psi_scaled`). The reported curve is
       `scaler.unscale_influence(...)` (`estimator.py:5192`), so $\tau_{k,t}$ must be multiplied
       by the scaler's range, as PR 1 multiplies by `span` (`replicate.py:552-566`). A bounded
       node's score scale is already multiplied by `bound.span` (`sequential.py:4413`). If the
       solver's score is a mean over the at-risk rows rather than over $n$, its $\bar\epsilon_t$
       enters $t_0$ times $n_t/n$. That rescaling only tightens the bound, so it is safe to omit
       but should be stated. "As the solver reads it" leaves all of this open. With a continuous
       outcome of range 100, an unconverted bound is 100 times too small, and every converged fit
       would warn "a defect … please report it".
    2. **Tuned plans.** A population-target tuned cap adds `tuning_term` to the curve
       (`sequential.py:4825-4827`, `:4844-4930`). Its mean is the tuner's influence-function mean
       times the derivative, which no node threshold bounds. Exclude those plans, or add the
       tuner's own residual.
    3. **Fold-average plans.** These assemble per-fold Hájek-centred curves
       (`sequential.py:4797-4807`, `:4933-4986`). $t_0$ is then a fold-mass-weighted sum of
       per-fold scores, not the pooled $\sum_t\bar\epsilon_t$. Check per fold or leave unchecked.
    4. **SDR and IPSI.** Their curves are exactly centred by construction
       (`sdr.py:904-905`, `ipsi.py:673-674`), apart from the tuning term. "Unchecked" undersells
       this: assert $|t_0|\le 10^{-12}\sqrt{\hat v}$ there, which is a stronger check. MSM
       coefficients are exact linear maps of the regimen curves, so `uncentred_estimates`' lstsq
       route (`replicate.py:494-509`) checks them. They need not be excluded.
  - T27's mutation "scale the bound to $0.01\sqrt{\hat v}$" is not a control that fails when the
    bound is wrong. At a converged fit $t_0\approx0$, so a bound that is too large never fails
    (CLAUDE.md: exact-law checks are blind to terms that vanish at the truth).
- Fix:
  - Rewrite 2.8 with the range factor and the exclusions (tuned and fold-average plans), the SDR
    and IPSI exact check, and the hazard path unchecked as already planned.
  - T27 gets a non-vanishing witness:
    - a continuous-outcome LTMLE (range ≠ 1) fitted with a loose `tol` (such as `1e-2`), so the
      $\bar\epsilon_t$ are materially nonzero;
    - assert $|t_0-\sum_t\bar\epsilon_t|\le10^{-12}$ from the stored steps (an exact identity);
    - assert $|t_0|\le\tau$;
    - mutations: drop the range factor, and drop one node's $\tau_{k,t}$. Each must raise the
      warning on that fit.

### Minor

**m1. Roadmap handling (section 4, question 9.2).**
- The targeting curve's open compositions are owned by **X92** "Plots and visualizations", not
  X98:
  - X92 lists the targeting-curve requests with "each refusal names this item"
    (`docs/roadmap.md`, X92 section);
  - the targeting-curve refusals carry `roadmap="X92"` (`targeting_curves.py:109`, `:1285`,
    `:1293`);
  - X98 owns `assess_score` (`roadmap.md:1886-1906`), and a score assessment on a replicate fit
    runs and reads experimental (`test_replicate_weights.py:1016-1041`).
- Re-home `TARGETING_CURVE_REFUSAL` as a new X92 bullet ("a targeting curve on a replicate
  design: the half-sample draws read neither the strata nor the replicate columns"), keeping
  `inference_gap`.
- Also list these, all of which reference X2:
  - `roadmap.md:860`, the two-phase item's link to `#x2-replicate-weight-designs`, which breaks
    once X2 is deleted;
  - `scope-and-refusals.md:182` and `:184`;
  - the module docstrings `inference/replicate.py:1`, `data/replicates.py:1`,
    `cluster_jackknife.py:124` and `tests/unit/test_replicate_weights.py:1`;
  - the comment on the new `LongitudinalData.replicates` field.

**m2. `test_refusal_codes.py:331` is not a row of the interim refusal.**
- It closes the justification of the `BUILTIN_ALLOWED` entry for `influence.py`'s ValueError
  "the replicate variance replaces the centred curve variance only" (`test_refusal_codes.py:324-331`).
  That raise stays.
- Rewrite the justification rather than deleting the entry. Longitudinal fits now reach
  `make_estimate` with replicates, but only the continuous survival engines pass the switched or
  predictable rule, and they refuse `replicates=` (X6).

**m3. Folds (2.4).**
- The draw belongs in `_folds` (`estimator.py:9966-9985`), not `_draws` (`:9901`). `_draws`
  only seeds and checks.
- The reduced $V$ must reach every reader of `self.n_folds`: the planned-fits counter
  (`_plan_draw`, `:7798-`) and `_policy_variance_setting_conflicts` (`:6190`).
- T23 has no control on the fold balance itself. Add the mutation "draw with `random_partition`
  over the groups": the balance assertion must fail.

**m4. The node guard (1.3) cannot live in `with_replicate_weights`.**
- `LongitudinalData.with_replicate_weights(r)` has no regimens. The point guard reads arms
  (`causal_data.py:1781-1788`).
- Without a guard, a half-sample with no positive-weight follower at some node can still give a
  finite value, because the node GLM extrapolates to the regimen arm.
- Put the check in `_replicate_refit`, before each refit. Read the full fit's
  `prepared.regimen_masks(...)` and the uncensored rows through each horizon, and require a
  positive replicate weight among the followers at every node. A failure is recorded as that
  refit's failure (`replicate_refit_plugin`). T24's half-sample witness then tests it.

**m5. The continuous-time longitudinal row of 1.5 is unreachable.**
- `ContinuousLongitudinalData.from_frame` takes no `replicates=` or `cluster`
  (`survival/_longitudinal_data.py:140-153`). Weights enter only through a private seam
  (`:358-377`). No design or method builds the continuous longitudinal engine: there is no
  reference outside `survival/`.
- Drop the row. A keyword added only to refuse it is what CLAUDE.md rules out. Alternatively,
  say that `replicates=` there is an unexpected-keyword `TypeError`.

**m6. Learned regimens.**
- `refuse_learned_regimen_data` refuses with the X11 (b2) weights or `id=` text, ending
  "Omit id=" (`longitudinal/learned.py:528-540`), on a container where the user passed only
  `replicates=`.
- Under (R), the route refusal ("a learned regimen", `estimator.py:6062-6065`) fires first and
  advises `replicate_variance='linearized'`, which is then refused too.
- Run the X11 data refusal before the route check for a replicate container, or add a
  replicate-specific sentence. Pin both texts in T25.

**m7. Name every longitudinal composition.**
- Section 3 and 2.x name LTMLE, SDR, IPSI and binned survival. They do not say what happens to:
  - separable effects (LTMLE hazard `one_step`; neither `_refuse_separable`, `:6287-6336`, nor
    the jackknife refuses them, so (R) would run);
  - `target="fold_average"` and population-target tuned caps;
  - MSMs;
  - competing risks and `eliminate=`;
  - repeated outcomes (LTMLE takes them, `:1396-1422`);
  - MTP and stochastic policies;
  - the hazard path;
  - restricted means.
- Each is (L) by linearity in the stored curve, which is parent 2.4 row 3. For the fold-average
  the linearized replicate of each fold's Hájek mean is exactly $\frac1n\sum(m_{ri}-1)IC_i$ of
  the stored fold-centred curve, so (L) holds.
- Add a short table, (L) and (R) by composition with a basis or a refusal. Add a sweep kind for
  separable and for fold-average so their stamping is exercised.

**m8. Strengthen the (R) no-floor justification (2.6, question 9.1) with the measurement that
exists.**
- `few-cluster-floor-tmle` measured the in-sample LTMLE delete-one-cluster jackknife against the
  shipped interval on the same draws. It passed non-inferiority (99% lower end of the paired gain
  ≥ −0.03) at every count from J = 4 to 19 (`method-evidence/few-cluster-floor-tmle.md:64-136`).
  The point TMLE failed that same comparison at 6 clusters (`cluster_jackknife.py:158-171`), and
  that failure set PR 1's floor.
- So the floor has no LTMLE counterpart, by measurement and not by absence. Cite it, with its
  limits: one node, and deletion rather than half-samples. S2 covers BRR.

**m9. T24 tolerance.**
- PR 1's analogue compares refits to deletion fits at `rel=1e-8`
  (`test_replicate_weights.py:1574-1596`).
- LTMLE's iterative targeting stops on thresholds that read the weight normalization, which
  differs between `with_replicate_weights` (zeros kept, mean one over $n$) and `subset(keep)`.
  `rtol=1e-10` invites flakiness.
- Use `1e-8`, or the solver's tolerance if it is larger. CLAUDE.md asks tests to tolerate
  rounding.

**m10. Order of the SDR and IPSI refusals under "refit".**
- With the default `n_folds=10`, `SDR(replicate_variance="refit")` meets `CROSS_FIT_REFIT_REFUSAL`
  first (2.3 before 2.2). The user sets `n_folds=1` and is then refused with
  `SDR_JACKKNIFE_CONSTRUCTION`.
- The engine refusal is unconditional, so check it first for SDR and IPSI.

**m11. `run_bootstrap` on a longitudinal replicate fit.**
- With 1.3's `subset` refusal, every draw raises inside `_run_draws`' per-draw `try`
  (`inference/bootstrap.py:866-876`). Every draw is dropped, and the user sees
  `RuntimeError("all … bootstrap replicates failed; the fit is too unstable …")`, not the 1.2
  text.
- Refuse before the draws in `run_bootstrap` or `_bootstrap_design` when
  `getattr(data, "replicates", None)` is set, and add the case to T25.

**m12. Warnings read unstamped estimates.**
- `_warn_parameter_statuses` (`:6954`) runs before the planned stamping point. It can warn on a
  `few_cluster_estimand_plugin` from the PSU count that the stamping then maps away
  (`CLUSTER_STATUSES`, `replicate.py:107-109`).
- `_warn_dose_clusters` (`:7181`) reads the PSU groups as clusters.
- Stamp first (M2). Say in the PR body's `data.cluster` audit which longitudinal warnings
  legitimately read the PSU groups.

### Nit

**n1.** 2.3 says "the same four for the linearized route" and lists three.

**n2.** 1.2: `from_long_panel` takes `cluster=` (`longitudinal/data.py:1177`), not `id=`.

**n3.** 2.9: `replicate_design_df` already accepts a `LongitudinalData`. It reads
`getattr(data, "strata", None)` (`_support.py:641-645`). No change is needed.

**n4.** Section 6: S1's declared-parametric study learner lives in the study module
(`tests/studies/replicate_weight_tmle.py:292-299`). `replicate_weight_designs.py` holds the column
builders. Put `BinaryCellLogistic` in S2's study module.
- The `"parametric"` marker on a study class has precedent (`_learned_rule_in_sample_law.py:122`).
  It is honest here: a package `GLM` on a fixed design.
- The S2 implementation facts match plan 5.2:
  - the law matches `checks/r3_s2law.py`, including $S=1\{h>(L+1)/2\}$ and the $0.2c_VA_1(2V-1)$
    term;
  - the arms, controls and mutation match;
  - R = 5,600, $c_4(31)$ and the 0.3 s fit assumption match.

**n5.** `LTMLE.fit(frame, ...)` takes `id=` and `weights=` but not `replicates=`. A replicate fit
from a frame gets `refuse_unsupported`'s `TypeError` (`estimator.py:1425-1435`). Either add the
keyword for parity, or document that replicate designs go through the containers or designs.

**n6.** T28 has no mutation. A cheap one: an in-sample LTMLE replicate fit with the default
library must read experimental under X129's B2 Donsker gate. That pins that S2's (L) rows do not
license adaptive in-sample fits by learner omission.

## Checks that passed

- **Citations.** Every class, method and line cited in sections 1-2 sits at or within a few lines
  of the stated place:
  - `LongitudinalData` `:390`, `from_frame` `:531`, `from_long_panel` `:1109`,
    `from_time_to_event` `:1445`;
  - `causal_data.py:446`, `:960`, `:1713`, `:1755`;
  - `study.py:1811-1816`, `:2218-2219`, `:2466-2469`, `:2203`;
  - `methods.py:1776-1778`;
  - `_SequentialEstimator` `:5762`, LTMLE, SDR and IPSI `:9988`, `:10468`, `:10783`;
  - `:6009`, `:6041`, `:7184`, `:6949-6956`, `:6966`;
  - `tmle.py:1750-1760`, `:4328`, `:4670-4757`, `:6503-6515`;
  - `multiplier.py:877-901`, `:989`;
  - `replicate.py:177-189`;
  - `_support.py:654`, `:1708-1712`, `:1915`;
  - roadmap `:76`, `:154`.
- **Contrasts and covariance.** Single-draw contrasts, ratios, restricted means and covariance read
  the records. They go through `smooth_contrast`, `linear_functional` and `estimate_covariance`,
  which carry `shared_replicates` and the refit stack (`results.py:668-761`). The repeated case is
  M2.
- **The policy-weighted variance.** It is already refused on any clustered panel
  (`_policy_variance_design_conflicts`, `estimator.py:568`). The plan's earlier
  `POLICY_WEIGHTED_REFUSAL` gives the replicate text first. `replicate_estimates` backstops it
  (`replicate.py:801-804`).
- **`SurvivalCTMLE`.** It refuses through its cluster check (`collaborative.py:417-418`). The
  continuous-grid `TimeToEvent` refuses with the X6 text (`study.py:2190-2217`).
- **The bootstrap refutations.** They read `result.data.replicates` generically
  (`validation/refute.py:1831-1843`), so they cover longitudinal results once the field exists.
- **The (R) design.** `refit_estimates(..., floor=None)` exists (`replicate.py:849-931`). Freezing
  the single fold and seed, as in `_jackknife` (`estimator.py:6122-6171`), carries over.
- **Open questions.** 9.1 (no floor) and 9.3 (no SDR or IPSI rows) are agreed. 9.2 should read
  X92 (m1).
