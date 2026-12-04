# X2 PR 2 implementation review

Reviewer: Claude (Opus), 2026-12-02. Code: cleverly-tmle `claude/project-thread-fx9gox`,
`git diff f87df5c7..HEAD` (7 commits, 3585ab37 at the head). Plans: `plan.md` rev 6.1,
`plan-pr2.md` rev 2 (section 10), `plan-pr2-review.md`.

I ran these targeted tests, and all pass:
`pytest -n 4 tests/unit/test_replicate_weights_longitudinal.py tests/unit/test_replicate_weights.py`
(166 passed) and `tests/unit/test_capability_row_sweep.py -k "replicate_ltmle or replicate_sdr or
replicate_ipsi or replicate_survival"` (75 passed). The scratch scripts are in
`/tmp/claude-0/review-x2/`.

## Summary

The core wiring is sound. Per-draw stamping goes before the median. The refit route freezes the
split and the seed, records failures, and has a working node guard. The construction and data
refusals come in a sensible order. The PSU-balanced folds, the support-key options and the
`incidence_total` and truncation-replay fixes are correct. The `CLUSTER_STATUSES` /
`refit_withheld` change is right, and T21 and T24 witness it: the clustered fit at J = 9 reads
`unmeasured_estimand_plugin`, the replicate fit `influence_curve`. The longitudinal centring
check holds on every shipped configuration I probed:

- LTMLE and SDR, in sample and cross-fitted at 2, 3 and 5 folds, stratified and not;
- IPSI, in sample and cross-fitted;
- survival, with isotonic and with the hazard path;
- competing risks;
- continuous outcomes under a loose `tol`;
- restricted means;
- MSM.

Two output paths still report the PSU cluster variance silently:

- **`StructuralNestedMean`** takes a replicate container without complaint. `plan-pr2` 2.3 says it
  should refuse.
- **`result.ratio()`** never reads the replicate record. This defect is in shared code, so point
  TMLE has it too.

Also:

- the refit route's planned-fit count leaves out every replicate refit, an unimplemented
  `plan-pr2` 2.6 item;
- every derived estimate gets the cluster floor label again;
- the isotonic witness test is vacuous.

## Verdict

**Fix then ship.** Both blockers are small, local fixes with clear tests. Nothing calls for
rework.

## Findings

### Blocker

**B1. `StructuralNestedMean` fits a replicate container and reports the PSU cluster variance.**
`plan-pr2.md` 2.3 says the longitudinal structural nested mean model must refuse with
`baseline_refusal(engine)` at the preflight, and `plan.md` :276 and :314 say the same. No code in
`src/cleverly/longitudinal/structural.py` reads `data.replicates`. The only "replicate" match is
`n_replicates=self.n_multiplier` at :2142.

Run (`others.py`): BRR with L = 8 (16 PSUs),
`StructuralNestedMean(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression()).fit(data)`
gives:

```
blip[a1:1:intercept] replicate= False df 14 se 0.0517
blip[a2:1:intercept] replicate= False df 14 se 0.0475
```

df 14 is J - 2 over the PSU groups, the cluster rule. The same run shows `ParametricGFormula`,
`SequentialGComputation` and `SequentialIPW` refusing correctly with `baseline_refusal`.

*Fix.* In `StructuralNestedMean.fit`, before any learner, after the container is built:
`if data.replicates is not None: raise CapabilityError.from_refusal(baseline_refusal("StructuralNestedMean"))`.
Add the same check to any methods or study route that builds the SNMM. Add a T25 row that pins
the refusal, and a mutation control: without the check the fit returns `replicate is None` with
df J - 2.

**B2. `LongitudinalResult.ratio()` and the point `TMLEResult.ratio()` ignore the replicate
record.** The longitudinal call sites are `estimator.py:2797-2819` and the point one is
`estimators/base.py:1157`. Both call `inference/results.py:ratio_contrast` (:1383-1497). That
function reads policy, node and jackknife records but never calls `shared_replicates`. It
neither carries the refit gradient stack nor passes `_replicate_arguments`, so `make_estimate`
builds the cluster variance from `cluster=`. `smooth_contrast` (:718-748) does all three.
`plan-pr2` section 10 lists ratios under "linear in the stored curves", as a supported
composition.

Run (`ratio.py`): JK1 with J = 7, `_glm_ltmle`:

```
refit ratio influence_curve None 6 unmeasured_estimand_plugin 0.10501114738571396
lin   ratio influence_curve None 6 unmeasured_estimand_plugin 0.10501114738571396
refit contrast replicate refit 6        # contrast() of the same ratio is right
```

The SE is identical under the linearized and the refit routes, the record is `None`, and the
status is the cluster floor.

Point TMLE (`pratio.py`): BRR with L = 8. `ratio("ey0","ey1")` has variance 0.006233, while
`replicate_variance` of its own log curve is 0.006613. This is a PR-1 defect, and PR 2 opens it
on every longitudinal fit. The repeated path (`median_derived` with a per-draw `ratio_contrast`)
has the same problem.

*Fix.* In `ratio_contrast`:

- set `replicate = shared_replicates(estimates, chosen)` and
  `refit = None if replicate is None else replicate.covariance`;
- pass `refit` through `_reported_stack` and `_split_stack` exactly as `smooth_contrast` does;
- add `carried.update(_replicate_arguments(estimates, chosen, replicate, carried))`.

Add tests on a BRR fit (where cluster and replicate differ):

- linearized: `ratio().variance == replicate_variance(log-ratio curve, rw)`;
- refit: `variance == g @ Σ_refit @ g` with g = (1/ψa, -1/ψb);
- `variance_source == "replicate"`;
- mutation: the PSU cluster variance of the same curve differs.

Also add `ratio` to the sweep's operations for the replicate kinds, so no sweep row stays blind to
it.

### Major

**M1. The refit route's planned fits and memory prediction leave out the R refits.**
`plan-pr2` 2.6 says "`_plan_replicate_refit` is added to the longitudinal plan builder,
counting one refit per column, as `_plan_jackknife`". It does not exist:
`estimator.py:8107-8111` calls `_plan_bootstrap` and `_plan_jackknife` only.

Run (`plan.py`): JK1 with J = 7, `_glm_ltmle`:

```
linearized 6   refit 6   jackknife(7 clusters) 48
```

So `planned_fits()`, `CausalStudy...planned_fits` and `refute`'s `planned_refits()` all
under-count a refit fit by a factor of R + 1. The memory guard (`_memory_guard`) also never sees
the parallel replicate refits, which each copy the prepared panel.

*Fix.* Add `_plan_replicate_refit`, mirroring `_plan_jackknife`:

- `builder.multiply("replicate columns", rw.n_replicates)`;
- a nominal `_plan_draw` on the frozen folds;
- `min_fits` 0.

Call it when `prepared.replicates is not None and self.replicate_variance == "refit"`. Count the
parallel refits in the memory prediction as the bootstrap replicates are counted. Test:
`refit.total_fits == lin.total_fits * (R + 1)` (or the jackknife-style upper bound).

**M2. Derived estimates get the cluster floor label again.** `with_linearized`
(`replicate.py:768-781`) keeps `floor_family`, `floor_count` (the PSU count) and
`estimand_floor` on every stamped estimate. Then `derived_floor` (`results.py:221-`) gives
`unmeasured_estimand_plugin` to every derived estimate whose inputs read fewer than 40 "clusters".
That covers:

- `contrast()` and `_linear()`;
- `rmst` and `rmtl`, and the restricted means stored at fit time by `_with_restricted`;
- `incidence_total`;
- `ratio()`.

The reported estimates themselves have that status mapped away, because the new
`CLUSTER_STATUSES` comment (replicate.py:105-109) says the replicate interval "reads the design
df and the replicate rows, never a cluster floor".

Run (`ratio.py`, `status.py`):

```
refit contrast status unmeasured_estimand_plugin 6
lin   linear status   unmeasured_estimand_plugin replicate
reported ey/ate:      influence_curve
result.estimand_floors  -> {...: 40}, reasons 'no study'
```

The summary then explains the derived rows by a cluster count that sets nothing on this fit.
This is PR-1 shared behaviour, but PR 2 makes it systematic: every longitudinal fit reports
contrasts and restricted means.

*Fix.* In `with_linearized` and `refit_estimates`, clear the floor fields
(`floor_family=None, floor_count=None, estimand_floor=None`). Alternatively, have `derived_floor`
return `(status, {})` when `shared_replicates(...)` is not `None`. The replicate tier is already
carried by the support key's `replicate` / `replicate_below_floor` dependence. Test: on a JK1
J = 7 fit, `contrast()`, `rmst()` and `incidence_total` read `influence_curve`, and
`estimand_floors` is empty.

**M3. The isotonic witness test is vacuous.**
`test_t22_an_isotonic_survival_fit_at_many_psus_attaches_no_cluster_band` claims that "the
unprojected levels the band would be built at carry the records too". On its fit the projection
moves nothing.

Run (`iso.py`): same data and settings:

```
moves () band None
no-replicate band True moves ()
```

With `moves` empty, the fit takes the `else` branch (`_bands(estimates, ...)`), and those
estimates are stamped. Neither `unprojected = stamp(unprojected)` (`estimator.py:7290-7291`) nor
the refit `moves` branch (:7322-7330) runs. Deleting either one leaves the suite green. Without
the stamp, a fit with moves at 48 PSUs would attach a cluster multiplier band. This breaks the
CLAUDE.md rule that a witness must not vanish at the truth.

*Fix.* Use a fit whose projection moves a level. Small per-PSU counts at many horizons did not
produce one in 29 seeds, so build it deliberately: a hand-made non-monotone law, or a monkeypatch
of `_project_fits` that moves one level. Assert `isotonic_moves` is non-empty first. Then assert
`simultaneous is None`, and that with the stamp removed (patch `replicate_estimates` to the
identity for `unprojected`) a band is attached. Do the same for the refit branch.

### Minor

**m1. The explicit-band test asserts only finiteness.**
`test_t22_an_explicit_band_reads_the_replicate_records` checks
`np.isfinite(band.critical_value)` and then repeats T22's SE equality. A band built from the
cluster multiplier is finite too. *Fix:* assert the critical value equals
`replicate_critical_value` over `replicate_band_units(curves, rw)`. Alternatively, show that it
differs from the band of the same estimates with `replicate=None`.

**m2. T27's shift mutation is about 1000 times the bound.**
`test_t27_the_centring_bound_on_a_loosely_targeted_fit` shifts the curve by `10 * span`, about
10³ times τ. A check whose bound is 100 times too loose would still pass. The lstsq contrast
route of `uncentred_estimates` is not mutation-tested either. *Fix:* shift by 1.5τ (must warn)
and 0.5τ (must not), with τ computed from the fit's steps. Also shift the `ate_regimen` curve by
1.5 × (τ_a + τ_b).

**m3. No test pins that shipped fits are warning-free.** The module sets
`pytestmark = filterwarnings("ignore")` (:52), and `_fit` and the sweep's
`_replicate_longitudinal` both suppress warnings. So a false-positive centring "defect" warning,
whose text asks users to report it, would pass every test. The refit-failure `DataWarning`
(`estimator.py:6390-6398`) is never asserted either. *Fix:* assert
`_longitudinal_centring_warning(r) is None` on each fixture and replicate sweep kind, and
`pytest.warns(DataWarning, match="replicate column")` in
`test_t24_a_failed_replicate_withholds_and_is_not_dropped`.

**m4. SurvivalCTMLE is not pinned on a longitudinal container, and its text names the wrong
keyword.** `plan-pr2` 1.5 asks T14 to assert the SurvivalCTMLE refusal (and the F40 one) on a
longitudinal replicate container, and no such test exists. Its refusal text also says
"SurvivalCTMLE does not take id=" (run, `others.py`) when the user passed `replicates=`. *Fix:*
add the test. Consider adding "(replicates= sets the PSU groups as clusters)" to the inherited
text, or a dedicated sentence.

**m5. The summary gives the wrong reason for the missing band.** On a replicate fit the summary
prints `NO_T_REFERENCE_BANDS`: "...fewer than 40 clusters with positive weight mass or ...
averaged over cross-fitting folds". The real reason is the design-df t reference
(`longitudinal/_summary.py:1137-1138`; the same holds in `estimators/_point_summary.py:1142-1143`
from PR 1). *Fix:* add a replicate branch, chosen when any estimate carries `replicate`.

**m6. The centring docstring and its scope are incomplete.** The "Left unchecked" list in
`_longitudinal_centring_warning` (`estimator.py:5577-5604`) leaves out MSM coefficients. They
are unchecked because `parameter_index is None` for MSM. The check also runs on the refit route,
where the curve feeds no variance and the warning text ("The replicate variance reads the curve
uncentred") does not apply. *Fix:* name MSM in the docstring. Return `None` when the estimates
carry refit records, or reword the message.

**m7. Docs are outstanding.** `docs/roadmap.md:154` and :726-737 still say "longitudinal designs,
which refuse with `implementation_gap`". `technical-reference/replicate-weights.md` has no
longitudinal section. `plan-pr2` sections 7 and 8 defer this to after S2, so this is a reminder:
run `python -m tests.docs_impact --worktree` and `nox -s docs` before opening the PR.

### Nit

**n1. A doc comment sits on the wrong constant.** At `estimator.py:491-494`, `_REPLICATE_ENGINES`
sits between the `#:` lines that document `SDR_REFUSED_SETTINGS` and that constant. Autodoc
gives both comments to `_REPLICATE_ENGINES` and drops the `SDR_REFUSED_SETTINGS` doc. Move it
above the comment block, and type it `Final[frozenset[str]]` like the other constants.

**n2. "the the" in the replicate note.** `replicate.py:1064`
(`"Each row's variance reads the {kind} ..."`) combines with `_TYPE_LABELS` entries that already
start with "the" (:1027-1030). The longitudinal summary prints "reads the the delete-one-PSU
jackknife (JK1)". This comes from PR 1 and now shows in longitudinal summaries.

**n3. The gate mutation test checks only the route.** `test_t25_the_mutation_gate_on_cluster_variance_alone`
only checks `_refit_route() == "refit"` on an SDR shell. Its docstring says gating on
`cluster_variance` alone "would let the SDR refit run", but nothing exercises that. Either drop
the test, or patch the engine row out of `_replicate_configuration_refusal` and assert that
`SDR(..., replicate_variance="refit")` then constructs.

**n4. The construction order differs from `plan-pr2` 2.3.** The code checks `policy_weighted`
before cross-fitting; the plan lists cross-fitting first. Section 10 m10 only moved the engine
row. This is harmless, but the plan or the docstring of `_replicate_configuration_refusal` should
record the order.

**n5. The zero-curve test is exact.** `with_linearized` uses `np.any(curve != 0.0)`
(`replicate.py:760`). A contrast of two coinciding arms that is not bitwise zero (for example
~1e-17 rounding rows) still takes the group-based df and could take `_NO_DF_STATUS` for the whole
fit. A relative tolerance (for example `max|curve| <= 1e-14 * max|inputs|`) would be safer. This
is low risk on the shipped separable path, which subtracts identical arrays.

## Checked and found correct (no action)

- **Per-draw stamping.** `estimator.py:7276-7291`: draws are stamped before
  `median_estimates`, which carries `replicate` (`influence.py:3393-3395`). `contrast`,
  `covariance` and `_linear` on repeated fits read the stamped draws through `median_derived` and
  `median_covariance`, so the T23 mutation is a real control.
- **The refit route.**
  - `draws[0]` is frozen.
  - The refitter is copied with `replicate_variance="linearized"`, `simultaneous=False` and
    `n_jobs=1`.
  - Exceptions are recorded with `KeepingError` re-raised.
  - The node guard reads `step.trained_on`, the followers whose clever covariate is non-zero
    (`estimator.py:13149`).
  - `refit_estimates(..., floor=None)`.
  - Refit fits refuse the truncation curve (`REFIT_LIMIT_REFUSAL`, :13215).
  - Bands are `None` through the t reference, and through the explicit `moves` branch.
- **The learner roles of `_jackknife_data_refusal`.** Outcome, pseudo-outcome, treatment,
  censoring and competing are all covered. A continuous node and a learned regimen are refused
  before the roles. No other learner keyword exists on LTMLE, so no role escapes.
- **The centring identity and bound.**
  - `score_columns` is `mean(w h (Y - Q*))` and `score_scale` is `mean|w h|` (`_score.py:126-156`).
  - Convergence is `relative_score <= tol`, per column (`iterative.py:720, 892`).
  - The isotonic projection leaves the curves alone (`_project_fits`, :4492-4525).
  - Survival and competing levels map one to one through `parameter_index`.
  - Probes: every included fit sits 1e-11 to 1e-16 of its bound on survival and competing risks,
    and 0.40 to 0.49 on the loose continuous fit. SDR and IPSI curves are centred to 1e-17
    relative at 1 to 5 folds.
- **The `CLUSTER_STATUSES` / `refit_withheld` change.** It is correct, and T21 and T24 witness
  it. For PR-1 point fits it maps `unmeasured_estimand_plugin` to `influence_curve`, and the
  support tier keeps the experimental label. That is consistent with the existing mapping of
  `few_cluster_estimand_plugin`.
- **The zero-curve df change.** It only replaces a whole-fit withhold with a zero-variance
  estimate on its design df, which matches what the cluster path reports.
- **The data layer.** All three constructors resolve one design (T26). `subset` refuses repeated
  rows. `with_replicate_weights` normalises the weights and keeps the PSU groups. The refute
  adapters (`replace`, `subset`) keep `replicates`.
- **Repo rules.**
  - The interim refusal, its test and its allow-list row are deleted, with no alias.
  - The `BUILTIN_ALLOWED` and M3 allow-list edits follow the existing longitudinal precedent and
    game nothing.
  - New public docstrings are numpydoc.
