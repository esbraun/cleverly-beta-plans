# X2 PR 1 implementation review

**Verdict: needs another review.** Two blockers: one gives a silently wrong variance, and one is a status gate that passes when it is broken. Four majors.

Counts: blocker 2, major 4, minor 6, nit 3.

Reviewed: `git diff 4dbcb8919...65fd7a8dc` (7 commits), against plan rev 6 section 8 step 1, `progress.md` and `pr-body.md`. Scratch scripts are in `/tmp/claude-0/x2implrev/`. Every mutation was copied out with its sha256 and restored, and each hash was checked. The tree is clean.

## Verified, no finding

- **BRR trace, L = 16, R = 32.** Fixture `_brr_frame(L=16)`, in-sample GLM TMLE.
  - The groups are recovered by zero pattern (32 groups) and the df is 16.
  - The linearized ATE variance equals Karim eq. (3) / Kolenikov (1), the stratum paired difference, to 1e-16. The cluster-IC variance on the same curve is 0.00359 against 0.00226.
  - Every estimate reads `variance_source="replicate"` and `reference_df=16`. The scale is `identity` for the means and differences and `log` for rr and or, and the CI half-width is t(16, 0.975) times the SE.
  - Refit: df 16 is at or above the floor of 15. No replicate failed. The rr refit variance equals the hand quadratic of the log refits.
  - `contrast(ey1 - ey0)` equals the ATE variance under both routes, and `covariance()` gives λᵀΣλ = var(ATE) exactly.
  - DR-TMLE end to end: with an estimated mechanism and a guard it takes `reduced_regression_plugin`; with a declared mechanism it keeps its interval on df 16. CTMLE `"derivative"` is stamped. The TMLE projection coefficients are stamped.
- **The operator.**
  - The recovery m = w_r/w is scale-free (T6). Centring is right under both `mse` values (T1 mutation).
  - The scales and rscales per type match plan 1.1 (T1, T2). The non-MSE centre is the mean over replicates with positive rscale.
  - Bootstrap ν_eff: a mutation fails T7. JK1 equals the cluster IC variance for a curve that does not sum to 0 (T3).
  - With `strata=`, the per-estimate df is read over the curve's non-zero rows, and the stratum df is right: a baseline stratum of 6 JK1 PSUs reads df 5 and the other stratum 25.
- **Fay rounding.** A probe at median weights 5 and 2, rounded to the integer, reads the file as unadjusted and recovers all 32 PSUs. The code is right there; only the test is missing (minor 2).
- **The refit route.**
  - The `route` argument reaches both jackknife refusal functions, and the texts name `replicate_variance='refit'`.
  - The family refusal is skipped under refit and replaced by the floor. The order is right: n_bootstrap, then cross_fit, then the route.
  - A refit that raises withholds the interval, and no replicate is dropped (T18 failure path).
  - The deletion equality holds: mutating `with_replicate_weights` to keep the full-sample weights fails T18.
  - When exercised, the baseline-stratum floor preflight refuses with the stratum named.
- **The repeat median.** `median_estimates` keeps the record, and dropping it fails T17.
- **The t0 centring check.** T2b and T13 are built as specified, with a solver-free ±0.95/1.05 witness, a fit whose two arm residuals have opposite signs, and a mutation control.
- **Plan deviations.**
  - **Dose-response refused under X95.** Correct. Main already refuses clustered dose-response, and the replicate groups are clusters, so shipping it would need X95.
  - **`refit` without replicates refuses.** Consistent with "every setting is read or refused".
  - **`reference_df` as a float, and a design df below 1 withheld.** A df below 1 withholds the whole fit, which matches the cluster rule's one-status-per-fit (`cluster_inference_status`).
  - **The T8d rule.** It matches plan 1.1's split check: a coarser `id=` passes only on Fay (see nit 1).
  - **The continuous-time constant.** Removing it is right: X6 lists `replicates`, and T14 pins it.
- **Shared-test edits.** Each is needed, and none weakens a gate.
  - The widened M1 and M2 signatures add only the refit kind and the refit refusal text. No pre-existing kind can emit that text, so neither mutation catches less.
  - PRECEDENCE, the two pinned rule orders, settings SAMPLE, plot FAMILIES/EXPECTED (the `_POINT_OUTCOMES` refactor leaves `point_tmle_floor_mixed` unchanged) and `docs_map` are all appropriate edits.
  - No threshold or floor was lowered, and no exemption was added.
  - `test_sweep_coverage`, the plot matrix, the registry and settings tests pass: 1540 passed. `test_replicate_weights.py` passes: 91 passed.
- **Project rules.**
  - No compatibility code.
  - Every changed `.py` file compiles under Python 3.11.
  - The rtol pins are reasonable (1e-10 for the cluster equality, 1e-8 for the deletion refits).
  - `docs_impact --worktree --body-file pr-body.md` passes. The waivers checked are true (index.md, msm-projections.md, cv-tmle.md, dr-tmle/index.md, results-assessment.md).

## Blockers

**B1. JKn without `strata=` guesses its rscales, and the variance is silently wrong.**

- **Where.** `src/cleverly/data/replicates.py:669` (`layer = np.zeros(...) if strata is None`), called from `:828`.
- **The input that fails.** `ReplicateDesign(type="JKn", degf=8)` with no `strata=`, on a design whose strata hold 2 PSUs each.
  - This declaration passes construction: the docstring and the 1.2 table require `degf=` there, and no more.
  - The rscales are then derived as (G−1)/G = 0.9375 in place of (n_h−1)/n_h = 0.5. The variance is 1.875 times Karim eq. (3), so the SE is 1.37 times too large. The probe is `_paired(L=8)` with `_jkn`.
  - No warning or label is raised.
  - Plan 1.1 says the rscales are "given, or derived ... never guessed", and the derivation needs `strata=`. `progress.md` lists the one-stratum derivation as a decision, but it is a guess.
- **Other places checked for the same pattern.** `replicate_df` reads `degf=` without strata, which is correct. `unbalanced_psu_folds` and `psu_balanced_folds` do not derive anything without strata. No other site guesses.
- **Smallest fix.**
  - When `rscales is None` and `strata is None`, refuse with `invalid_declaration`: "type='JKn' derives (n_h-1)/n_h from the declared strata; pass strata= or rscales=."
  - Add a T7/T8 witness: refused without `strata=`, and with `strata=` equal to Karim (3).
  - Fix the docstring and the inference.md JKn row to match.

**B2. The T13 status gate passes when the status mapping is broken.**

- **Where.** `tests/unit/test_replicate_weights.py:843` and `:850` call `guarded._inference_status(data)`, and never fit.
- **The mutation that survives.** Make `_own_status` (`src/cleverly/inference/replicate.py:697`) return `"influence_curve"` for every status. All 91 tests pass.
- **What the user then sees.** An end-to-end guarded DR-TMLE replicate fit with an estimated mechanism shows intervals on df 16 for ate, ey1 and ey0. The linear-remainder rule (plan 2.5) withholds them.
- **The plan.** Plan T13 names exactly this mutation ("map every status to influence_curve"), and its "a constant arm cell keeps its status" case is not built.
- **Smallest fix.**
  - In T13, fit the guarded DR-TMLE end to end on `_brr_frame(L=16)`, with the slots `reduced_outcome_learner`, `reduced_treatment_learner` and `reduced_mechanism_residual_learner` set to `LinearRegression`.
  - Assert `reduced_regression_plugin` with the estimated mechanism, and a shown interval with the declared one.
  - Add one constant-arm-cell fit that keeps `constant_arm_cell_plugin`.

## Majors

**M1. No sensitivity or assessment reader has a witness that it reads the replicate variance.**

- **Where.** The changed readers are:
  - `sensitivity/marginal.py:1529-1530`
  - `omitted_variable.py:2099` and `:3711`
  - `_tilt_targeting.py:620`
  - `effect_curves.py:2030` (score assessment)
  - `tmle.py:6904` (retarget)
  - the heterogeneity df
- **The mutation that survives.** Swap the marginal-bound reader back to `influence_variance(curve, data.cluster)`. It passes `test_replicate_weights.py` and the sweep rows `replicate_brr` and `replicate_jkn_missing`. The sweep checks only that a request is answered or refused.
- **Why it matters.** Plan 6.1 defines "supported" as "reads the replicate variance". With these gates, a reader that read the cluster variance would ship as supported.
- **Smallest fix.** Add one witness per reader family, each with a mutation control:
  - marginal bounds: the limit SE equals `replicate_variance` of the bound curve;
  - the omitted-variable bound SE;
  - the tilt estimate's variance source;
  - the retarget and score-assessment estimates carry `replicate`.

**M2. The effect-curve band reads the PSU cluster multiplier, not the replicate operator.**

- **Where.** `src/cleverly/effect_curves.py:590-600` (`ProjectionCurve.band`).
- **What it does.** The critical value is `multiplier_critical_value(..., cluster=self.cluster, kind="rademacher")`. That is the cluster process over the PSU groups, which ignores the strata, read against a normal reference. Its se is the replicate se.
- **The probe.** On a TMLE `ConditionalContrast(Linear(["w1"]))` fit of `_brr_frame(L=16, per=20)`, `effect_curve(grid=...)` gives a critical value of 2.509. The Gaussian B'ξ band over the same grid gives 2.431 before the t(16) reference.
- **The plan.** Plan 3.5 sends every band of an (L) fit through `replicate_band_units`. Only `simultaneous_bands` was rewired.
- **Related sites.** `median_bands` (`inference/multiplier.py:1441`) has the same pattern. The plan 3.2 audit of the 71 `data.cluster` sites and the 20 `influence_variance` calls is missing from `pr-body.md`. That audit is the evidence the plan relies on to show that no reader silently keeps the cluster variance.
- **Smallest fix.**
  - In `ProjectionCurve.band`, when the coefficients carry a replicate record, draw from `replicate_band_units` with each grid point's t on the design df, or refuse with the reason.
  - Do the same in `median_bands`, or confirm that repeats refuse it first.
  - Add the audit table to the PR body. Check EP's `EffectCurveResult.band` in the same pass, since EP fits on a replicate design and returns a band.

**M3. Plan-required tests are missing, and their mutations survive.**

- **The baseline-stratum floor preflight.**
  - Where: `estimators/tmle.py:1907-1910`. Disabling it passes all tests.
  - The T19 cases not built:
    - a stratum of 6 of 32 PSUs refuses, naming the stratum;
    - a `type="other", degf=40` design with such a stratum refuses;
    - a `subset` of 6 of 32 PSUs refuses;
    - the same construction runs at `REPLICATE_DF_FLOOR + 1`;
    - DR-TMLE, EP and a continuous treatment refuse the refit route, each with its own text.
- **The support tier's stratum df.** Where: `_support.py:596-597`. Disabling it passes.
- **The split-plan case of `unbalanced_psu_folds`.** Where: `_support.py:631-645`. Returning `False` for every split plan passes, because T9 tests only the case without `strata=`.
- **Smallest fix.** Add those cases as written in plan T9 and T19.

**M4. The plan's PR-1 docs are absent, and the conditions are stated nowhere.**

- **What is missing from the plan's section 7.**
  - the method page `technical-reference/replicate-weights.md`;
  - the X2 entry in `natural-extension-verdicts.md`, which is where (R)'s natural-extension claim is recorded;
  - the `references.md` entries for Kolenikov 2010, Krewski-Rao 1981, Judkins 1990, Fay 1989, Rao 1994 and Ash 2014 (the docstrings cite them), and the removal of the unread Rust & Rao (1996);
  - the `validation-methods.md` refusals;
  - the two longitudinal weighted method-evidence pages that still say "replicate weights" are out (`ordinary-weighted-end-of-study-longitudinal-tmle.md:207`, `cross-fitted-weighted-...:259`).
- **What no reader page states.**
  - The interval is for the super-population Ψ(P_w), with with-replacement PSUs and no FPC, so it is conservative for a without-replacement first stage.
  - Karim (C2) fold balance and the `unbalanced_psu_folds` qualifier.
  - (C4).
  - (L) misses the nuisance-estimation term when a parametric nuisance is misspecified, which is why to choose (R).
- **A claim the docs do not back.** `settings.md:133` says data-design.md "says when to choose each". It does not.
- **The record.** `progress.md` does not record this as a deviation.
- **Smallest fix.** Write the method page from plan 2.1-2.5 and the verdict entry. Add the references. Fix `settings.md` and the two evidence pages. Or record in `progress.md` and the PR body that these move to PR 2, with the reason.

## Minors

1. **The DR-TMLE test checks only the status function.** `test_t13_no_few_cluster_status_and_reduced_regression_under_drtmle` reads `_inference_status`, not the fit. It is covered by B2; listed here only so the rename is not missed.
2. **T8 lacks two of the plan's Fay rounding cases.** The plan's median-5,000 file rounded to two decimals and its median-5 integer file are not tested (`tests/unit/test_replicate_weights.py:635`). The plan's "classify by m > 1" mutation survives. A probe shows the code itself is correct at medians 5 and 2. Fix: add the cases, and assert the groups.
3. **The `replicate_df` docstring is wrong for `"other"`.** `replicates.py:865` says that for `"other"` the df is the rank of the zero indicator. The code reads `degf=` (`:910`). Fix: delete "(and "other")".
4. **A scope-and-refusals row gives the wrong code for the reachable path.** `scope-and-refusals.md:179` says `replicates=` on the sequential baselines or the SNMM gives `api_redirection`. Those engines take only longitudinal designs, which raise the interim `implementation_gap` (X2) first. Only `Inference(replicate_variance="refit")` on a baseline method reaches `api_redirection`. Fix: say so.
5. **An unsupported fold case raises `ValueError`, not a refusal.** `learners/crossfit.py:1444`: `psu_balanced_folds` raises `ValueError` when a declared stratum holds fewer than 2 positive-weight groups, for example a certainty stratum declared with `id=` under cross-fitting. Fix: raise a `Refusal`-based `CapabilityError` from the fold resolution before any learner, naming the stratum.
6. **The support tier reads a different df from the plan, undeclared.** `_support.py:571` reads the df of the design and of each baseline stratum. Plan 3.4 says the smallest `estimate_df` over the estimates that supply inference. They agree on every shipped target seen, but the deviation is not in `progress.md`. Fix: record it, or read the estimates.

## Nits

1. **progress.md T8d wording.** It says a coarser `id=` is "accepted". That holds on Fay only. On deleting types the split check refuses it, which is correct for NHANES-style `SDMVPSU` codes.
2. **inference.md wording.**
   - `inference.md:812`: the exact identity also needs a mean-zero curve, and a fully balanced Hadamard for BRR. State both.
   - The df sentence says "zero indicator" for unadjusted Fay, which uses the up-weighting indicator.
   - The groups−1 cap is not mentioned.
3. **Stale roadmap status.** The roadmap X2 table row still reads status "source audit".

## Remediation (2026-11-29)

| finding | fixed or rejected | commit | reason |
| --- | --- | --- | --- |
| B1 JKn rscales guessed over one stratum | fixed | 3df2691d8 | JKn with neither `strata=` nor `rscales=` refuses (`invalid_declaration`); `jkn_rscales` takes the strata; T7 test. Sibling search: no other type derives constants from a stratum guess |
| B2 T13 DR-TMLE status never fits | fixed | 3df2691d8 | T13 split; a guarded DR-TMLE is fitted end to end and withholds; a constant-arm control keeps its status; the `_own_status` mutation kills 2 tests |
| M1 bands and readers not witnessed against the replicate covariance | fixed | 990e57b6e | `median_bands` and the effect-curve band draw from the replicate covariance on the design df; spies and `_apart` witnesses on the marginal, omitted-variable, score assessment, tilt, retarget and heterogeneity readers. Sibling audit of 201 point-path sites in pr-body.md |
| M2 targeting curve reads half-sample draws of the PSUs | fixed | 990e57b6e | refused (`TARGETING_CURVE_REFUSAL`, inference_gap, X2) at all three entry points; T14 test |
| M3 refit floor, support tier and split-plan cases untested; texts claim a registered study | fixed | f48a0c4f5 | T9 split-plan, T19 baseline-stratum floor and floor+1, DR-TMLE/EP/continuous refusals, T20 support tier; texts say provisional and not yet registered |
| M4 PR-1 docs absent | fixed | 30e6cdeca | `technical-reference/replicate-weights.md`, X2 verdict row (av), references, validation-methods, evidence pages, settings claim now backed by data-design.md |
| minor 1 DR-TMLE test reads only the status function | fixed | 3df2691d8 | covered by B2 (renamed and fitted) |
| minor 2 Fay rounding cases | fixed | a11b45e05 | medians 500, 5000 (2 dp), 5 and 2 parametrized with group asserts; m>1 mutation test |
| minor 3 `replicate_df` docstring for "other" | fixed | 3df2691d8 | "(and "other")" removed |
| minor 4 scope-and-refusals code for the baselines | fixed | a11b45e05 | row says longitudinal designs refuse first; only `Inference(replicate_variance="refit")` on a baseline reaches `api_redirection`; JKn, targeting-curve and certainty-stratum rows added |
| minor 5 `psu_balanced_folds` ValueError | fixed | a11b45e05, 36d0caaf1 | `CapabilityError` (invalid_declaration) naming the stratum; T9 test. Sibling search found the same pattern at `influence.py:2937` (replicate rule guard): unreachable from a public argument, recorded in `BUILTIN_ALLOWED` with its reason |
| minor 6 support tier reads design and stratum df, not `estimate_df` | rejected (recorded) | none | the support key is computed before the fit; the design and baseline-stratum df are what each estimate's df is capped by, and they agree on every shipped target. Recorded in progress.md |
| nit 1 T8d wording | fixed | plans only | progress.md: coarser `id=` accepted on Fay only |
| nit 2 inference.md identity, Fay indicator, cap | fixed | 30e6cdeca | mean-zero curve and balanced Hadamard stated; up-weighting indicator; groups-minus-1 cap; JKn row "within `strata=`, or declared" |
| nit 3 roadmap X2 status | fixed | 30e6cdeca | row and section updated |
