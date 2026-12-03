# X130 Part D: implementation review D2

- **Reviews:** cleverly-tmle branch `claude/project-thread-vt4nh2-d` at `a13bd64d98`. The Part D commits since `32e4a858a2` are `e17f3338d1` to `a13bd64d98`. The merge of origin/main (F-D1 #988, `b31ed81962`) is out of scope, except where Part D replaces #988's refusal. I worked in a fresh worktree, read only, and pushed nothing to the implementation branch.
- **Checked against:** `plan-D.md` rev D3, plan reviews D1 and D2, `sources-D.md`, and implementation review D1 (`impl-review-D1.md`, plans branch `claude/project-thread-vt4nh2-d-impl1`).
- **Scope:**
  - whether the D1 findings are fixed;
  - the new ATMLE code (1.2.5);
  - the new sampling-design code (1.2.7), including lifting the replicate-weight refusal;
  - T11 and the docs edits;
  - the witness seed counts.

## Verdict: sound to build on, after one blocking fix (I2-M1)

The D1 findings are fixed, with two minor leftovers (I2-m1, I2-m7). The ATMLE frozen refit and the stratified design thinning are correct where tested:

- The frozen refit reproduces the fit exactly at share 1.
- T7's mutation, which reruns the selection, changes the selected columns.
- The ATMLE ladder, the R-D7 refusal and the history test all run.
- The 2-PSU BRR witness runs its drift at share 1/2 only and names the omitted share 1/4.
- The per-stratum reference matches its formula exactly.
- Design II keeps or drops whole matched sets.

Lifting the replicate-weight refusal is statistically valid in its design. The share thins only the data the nuisances train on. The estimate and its linearized variance are computed on every row. Whole PSUs are kept within the declared strata.

One supported variant breaks that rule: a DR-TMLE fit with replicate weights (I2-M1). The T3 recording helper cannot see the break, because it only records fits that pass `units`.

The minor findings are mostly about tests:

- The plan's T9 witnesses run through the ladder are missing. The reference function's unit test is good, but no witness checks the ladder's wiring.
- The two-phase strata rule can degenerate, and the ladder runs no preflight.
- ATMLE reads a bounded missingness probability, and its share ignores the trial and external strata.
- There are two wording problems.

## Evidence

- **Targeted tests:** `test_learner_assessment_families.py`, `test_test_tiers.py`, `test_cde_projection.py` and `test_learner_assessment.py` gave 170 passed in 246 s wall on 8 workers (`--dist loadgroup`). The slowest tests:

  | test | time |
  | --- | --- |
  | T4c (mediation witness) | 232 s |
  | T4d (continuous-survival witness) | 205 s |
  | continuous-longitudinal fixture, built once per group | 121 s |

- **Docs runtime:** `test_documentation_runtime.py -k mediation` passed. The new example on `mediation.md` runs through the smoke gate (T11).
- **Share fits without `units`.** I patched `_TrainingShare._rows` to record every fit that has `unit_groups` set but receives no `units`. I then ran one share-1/2 refit on every design kind in `_capability_sweep_support.KINDS`:
  - all 13 design kinds record zero such fits except `replicate_drtmle_known`;
  - that kind records 3 fits, all `LinearRegression` with `groups` given (I2-M1).
- **Mediation `h2` witness**, on seeds `9_100 + i`:

  | n | `h2` flagged | correct `h` flagged |
  | --- | --- | --- |
  | 1000 | 45 of 60 | 0 of 60 |
  | 2000 | 60 of 60 | 1 of 60 |

## Major

### I2-M1. On a DR-TMLE fit with replicate weights, the reduced regressions ignore the design strata and draw their own PSUs

**Where:** `estimators/reduced.py:1295-1308` (`cross_fit_companion` with `groups=data.cluster` and no `units=`), and `learners/_training_share.py`, `_rows`.

**Problem:** `_design_share` sets `unit_groups` and `unit_strata` on every wrapper. A fit that passes no `units` falls through to Part B's group branch (`groups is not None`). That branch keeps `ceil(share * G)` PSUs drawn by its own `rng.choice`. The result is:

- the PSUs are whole, but not drawn within strata: at share 1/2 a 2-PSU BRR stratum can lose both PSUs;
- the PSUs are not the global kept set the other roles use.

This is the thinning-ignores-strata failure that plan review D1's M4 rejected. Here it is silent, on a variant the probe reaches (`replicate_drtmle_known`).

**Why the tests miss it:** T3's `_recording_shares` (`test_learner_assessment_families.py:1438-1452`) records a call only when `units is not None`.

**Fix:**

- In `_rows`, raise when `unit_groups` is set and `units` is `None`. The property is then enforced at every site, and any site that misses it fails loudly.
- Pass `units=design_row_units(data)` at the reduced-regression sites, and at any other site the guard finds.
- Make `_recording_shares` record every call, and assert that `units` is never `None` on a design share.
- Add `replicate_drtmle_known` to T3.

## Minor

### I2-m1. The design ladder runs no preflight, and the two-phase strata rule can degenerate

**Where:** `_learner_families.py`, `design_thinning`, the two-phase branch, and `design_ladder_check`.

**Problems:**

- **Declared `pi(V)`.** A declared `pi(V)` is coded by its rounded values. If the user declares a continuous `pi(V)` (one logistic in `V`), every row becomes its own stratum. `floor(f * 1) = 0`, so drift omits every share, and every ladder draw keeps no unit and fails.
- **Fitted `pi`.** For a fitted `pi`, the strata are the combinations of every discrete phase-one column with up to 20 levels. That can produce many tiny strata, and the preflight then removes shares.
- **No ladder preflight.** Plan 1.2.7 says the preflight also applies to the ladder's rung. `design_ladder_check` has none.
- **Positivity.** `design_preflight` checks only empty strata. It does not check the "too few phase-two units for the positivity of `pi(V)`" condition, which depends only on counts.

**Fix:**

- Run `design_preflight` on each ladder fraction, and omit a rung with its text before any refit.
- Fall back to a single stratum when the declared `pi(V)` has more levels than a set cap, or when some stratum has fewer than `1/min(share)` units. Say so in the design lines.
- Add the phase-two count to the preflight: `floor(share * n_{s,C=1}) >= 1` per stratum.

### I2-m2. Most of the T9 witnesses are missing

**Present:** the per-stratum reference function's unit test (`:1564-1588`), which is exact, with the pooled mutation and the `n_h` denominator mutation. The design I and II ladders run and print their texts.

**Missing:**

- **The two scaling witnesses** (plan T9: SE scaled by 0.8 moves `rho` by exactly 1.25). Neither the unstratified ladders (mediation, continuous survival, ATMLE, design II, blip) nor the per-stratum ladders (stratum-centred contributions scaled by 0.8) have one.
- **The design I reference witness** on a fixed-`q_0` fit, with the pooled, `a_0`-term and `n_s`-denominator mutations. The unit test's comment says "the a_0 / n_s choice matters", but it tests only the denominator.
- **The rounding witness** through the ladder. The plan wants the realized `m_h`, with mutations for `share * n_h`, half-up rounding and a floor of 1.
- **An end-to-end check of the two-phase reference.** Nothing confirms that `design_ladder_check` feeds the fit's influence curve, the `W_h = n_h / n` weights and the realized kept counts into the function.

**Design I detail, which the missing witness would catch:** the stored design I curve is already stratum-centred and scaled by `s_y = sqrt(n_y / (n_y - 1)) sqrt((n - 1) / n)` (`two_phase.py:1903-1945`). `stratified_reference_sd` then applies `ddof=1` again, which inflates the reference by about `1 + 1 / (2 n_y)`. That is negligible in practice, but the plan's exactness witness at `1e-12` would fail.

The `sqrt(n) sigma a_0 u` prevalence term is constant within each stratum, so the within-stratum variance removes it. That part is correct.

**Fix:**

- Add the scaling witnesses by monkeypatching the SE or the contributions in one unstratified ladder and one stratified ladder.
- Add a fixed-`q_0` design I exactness witness, with `prevalence_se > 0` as the `a_0` mutation.
- Divide out `s_y` before computing `S_h^2` on design I, or document the factor and assert it.

### I2-m3. The ATMLE history test reads a bounded missingness probability

**Where:** `atmle.py:1860`, `g_delta = np.clip(..., low, 1.0)`, stored in `out_of_fold` and read by `atmle_mechanisms` (`_learner_families.py:1910-1918`).

**Problem:** plan 2.2 (n5) says every mechanism is read before its bounds, and T4(a) asks for a mutation that reads the bounded value. `g` and `pi` are raw, and `Pi(W, A)` is raw (`source_raw`). `g_delta` is not. No test covers missing outcomes on ATMLE: plan T1 lists "missing outcomes", and the `Q(S, W, A)` calibration path is never run.

**Fix:**

- Store the raw `g_delta` beside `source_raw`, and read the raw value.
- Add an ATMLE fit with missing outcomes to T1, with a mutation that reads the bounded column.

### I2-m4. The ATMLE share ignores the trial and external strata, an unreported deviation from plan 2.4

**Where:** `_learner_families.py:1723-1739`, `atmle_shared_estimator`. The wrappers have no `unit_strata`, so they use Part C's Bernoulli rule over rows.

**Problem:** plan 2.4 says "trial and external rows are strata of the rule, so neither sample can vanish". With a small external sample, Bernoulli thinning can drop one sample's share far from `f`, or empty it.

**Fix:** pass `unit_strata = data.source` (trial and external as two strata) to the four wrappers. That gives the fixed `floor(f * n_s)` rule, as the designs use. Alternatively, record the deviation and its reason.

### I2-m5. Share-1 exactness is not tested on any design

**Where:** `test_t2_replicate_refit_route_runs_linearized` (`:1510-1522`) asserts `psi` only. No T2 test exists for two-phase, design I or design II.

**Problem:** plan T2 asks for the estimate and the plug-in SE at `1e-12` on every refitting variant, including the linearized replicate refit. `_design_share` resolves the two-phase `sampling_learner` and `phase_one_learner` without a seed. They are seeded later through `seed_unset`, which should be equivalent. Only an exactness test shows that it is.

**Fix:** for each of `replicate_brr_refit`, `tmle_two_phase` with declared and with fitted `pi`, `tmle_case_control` and matched, assert `psi` and `plugin_std_error` at share 1 to `1e-12`.

### I2-m6. Two wordings misstate the thinning

- **`replicate-weights.md`:** "so the replicate columns still describe the units kept". The share refits do not use the replicate columns: each refit's estimate and linearized variance are computed on every row, and only the nuisance training data are thinned (plan 2.7). The sentence suggests a property that is neither used nor needed. Fix: "each share refit trains the nuisances on whole PSUs, the same share of every declared stratum; the estimate and its linearized variance are computed on every row."
- **Replicate panels:** the drift detail joins Part C's line, "each kept with probability f", to the design line "thinned within the declared survey strata". On a design these contradict each other, because the rule is the fixed `floor(f * n_s)` per stratum. Fix: when a design is present, replace Part C's sentence in `longitudinal.drift_lines` with the design's.

### I2-m7. Labels left over from D1 I-m8

The plan section citations ("X130 Part D plan, sec. N") follow main's precedent and can stay. The plans-file labels are fixed. One review-id label remains in Part C's file (`_learner_longitudinal.py:145`, "m1"), which is outside this PR's diff. Note it for Part C, or drop it here.

## Status of the D1 findings

| D1 finding | status |
| --- | --- |
| M1, tier | **fixed**: `tests/tiers.py` lists `learner_assessment_families`, and `test_test_tiers.py` passes. |
| M2, clustered blip ladder | **fixed**: `ladder_units` and `row_draw` draw whole clusters with `n` and `m` counted in clusters. Covered by `test_t1_blip_ladder_on_a_clustered_panel_draws_whole_clusters`. |
| m1, CDE | **fixed**: the CDE refusal moved from facade access to each row (`assessment.py:1475`). `learners` routes to the producing fit (T6 CDE case); the other rows keep X63. The shared-test edits in `test_cde_projection.py` and `test_projection_composition_operations.py` follow the behaviour change, still pin the refusal on each row, and do not weaken a test. |
| m2, witnesses | **fixed**: see the witness section below. |
| m3, retention omission | **fixed**: the text is now true ("not tested in this version"). A censored blip test names it. |
| m4, T8 | **fixed**: every check on five families runs at reduced draws. It asserts `cannot_show`, the family remainder on each non-refused reading, and no pass vocabulary, and pins the rule for refused rows. |
| m5, continuous survival | **fixed**: R-D6 is built from `engine.treatment_learner_refusal`, which the constructor also raises. The drift detail carries `CS_DRIFT_SELECTION_LINE`. Drift and swaps run end to end. |
| m6, mediation default swaps | **fixed**: the default is a main-terms GLM in every role, with a line pointing to the default library. |
| m7, coverage | **mostly fixed**: incremental mediation runs (`de_ipsi`, pseudo omission, refit), and R-D11 runs. Blip T2 checks `psi` and SE at `1e-12`. Still untested: natural and three-arm mediation, and continuous survival with two causes, restricted horizons and bootstrap. These are acceptable as no-rate wiring rows; add them before the PR if cheap. |
| m8, labels | **fixed** in the Part D files (I2-m7 notes one Part C leftover). |
| m9, continuous-longitudinal fixture | **fixed**: one `xdist_group` at `n = 200`, 121 s once. |
| m10, docs | **fixed**: "a mediation fit (static or incremental)". |
| nits | **fixed**: the ladders share one routine (`ladder_rungs`) and both record `failed at`. Blip history uses Part C's `HISTORY_CANNOT_SHOW`. The engine comment on the inner-fold restriction is added. |
| mediation refit test | **fixed**: `test_mediation_refit_checks_run_end_to_end`, 12.8 s. |

## The new code

### ATMLE (1.2.5)

- **Storage and frozen refit.** `_fit_kept(working_models=)` skips `_select` and reuses each selection's dictionary, effect and bias selections, and inner partition. `refit_trial_effect` rebuilds the estimate from the frozen fit.
- **T2 and T7.** Share 1 is exact (`psi` and `plugin_std_error` compared with `==`) on both `form="cv"` and `form="pooled"`. Rerunning the selection on the half share changes the selected columns at a witness seed. Both pass.
- **Ladder.** It draws rows with their fold labels and the frozen models. On a subsample the stored `inner` partition has the full fit's length, but it is only recorded in `models` and never indexed, so it does no harm.
- **R-D7.** `atmle_has_working_models` refuses each refit check with R-D3's text. The test passes.
- **Overfit gap.** `form="cv"` is refused with a true reason. `form="pooled"` refits in sample with the frozen model, and that test passes.
- **History.** `g` on `W`; `pi` on `W`; `Pi(W, A)` on `(W, A)` at each row's own arm, raw. With external controls only, it reads `Pi(W, 0)` on the control rows with `W`. The fixed-size caveat line is present. The bounded `g_delta` is I2-m3.
- **Calibration.** It reads `g`, `pi`, `Pi`, and `theta` and `Qt` out of fold. The missing-outcome branch is untested (I2-m3).
- **The frozen-model line** is appended to every ATMLE refit reading, and the family remainder cites vdLQTvdL Theorem 1.

### Sampling designs (1.2.7)

- **Thinning.** `design_thinning` gives:
  - replicate weights: PSUs within the declared strata, or unstratified with a line saying so;
  - two-phase: cohort members, both phase-two states kept, a property T3 checks;
  - design I: rows within the outcome strata;
  - design II: whole matched sets.
- **Wrapper.** `_TrainingShare(unit_groups=)` maps each unit to its design unit, keeps `floor(share * n_s)` groups per stratum from one key per group, and pads nothing.
- **Preflight.** Drift drops a share at which a stratum keeps none and names it ("drift reads share 1/2 only"); the 2-PSU BRR witness passes. The realized-share line is printed.
- **Two-phase roles.** The sampling and phase-one learners are wrapped and pass `units`.
- **Ladders.**
  - Two-phase and design I read `sqrt(sum_h W_h^2 S_h^2 (1/m_h - 1/n_h))` at the realized `m_h`. The function is exact, and design I is exact up to the I2-m2 factor.
  - Design II reads Part A's reference with the sets as units and the cluster SE. Design I's `J` is recomputed by `CausalData.subset`.
  - Replicate fits refuse with R-D9, both as a check status in `learners()` and in `refute`.
- **Replicate lift.**
  - `#988`'s refusal and Part C's R-C2 are removed.
  - Refits switch `replicate_variance="refit"` to `"linearized"`.
  - Drift and the gap read refit point estimates against the original plug-in SE. The swaps' SE ratio compares plug-in SEs on both sides.
  - The history test still refuses (R-D10, `design_weighted`).
  - Valid in design; I2-M1 is the exception.

### T11 and the docs

- `mediation.md` gains "Check the learners", with a runnable fence (`checks=("calibration", "history")`). Its wording carries no pass vocabulary and says a flag is not a biased estimate.
- `nuisance-learners.md`, `methods-learners.md`, `refutation.md`, `scope-and-refusals.md` and `roadmap.md` now describe what runs, the CDE route, the ladder redirects and R-D9 accurately, apart from I2-m6.
- The full docs step (`validation-methods.md`, `references.md`, the family pages and the release notes) is still to come, as planned.

## The witness seed counts

**Continuous survival: 20 seeds, at least 18 flagged, at most 4 per control.**

Accepted:

- It keeps the plan's 0.9 proportion. "At most 4 of 20" is in fact the 99.7% binomial bound for 5%, stricter than the docstring's "99%".
- Both controls are present (the own-input basis and the oracle).
- It costs 205 s.

A wiring error gives a per-seed power near 0.05 and cannot pass. A tool whose power is 0.75 passes with probability 0.09, so 20 seeds do not separate weak power from good power. That is the study's job (C-S1, G6), not the fast tier's. At a true power of 0.95 the test passes with probability 0.92, which is a modest margin. The seeds are fixed, so the risk is only that a library change shifts a borderline seed. Fix the docstring's bound.

**Mediation `h2` at `n = 1000`: 45 of 60.** I reproduced this exactly; at `n = 2000` it is 60 of 60, with the correct `h` flagged on 0 and 1 of 60. The test now runs at `n = 2000` and asks for at least 54. What this means for the study:

1. **G2 is unaffected.** The plan reads G2 at `n = 2000`, and both the probe (40 of 40) and this run (60 of 60, 95% lower bound about 0.95) put the per-seed power at 0.95 or more. The pass probability of "at least 172 of 200" is then 0.9999997 at 0.95, compared with 0.973 at 0.90. The declared 0.999 is supported only if the power stays at or above about 0.93. Keep the pilot's stop at "below 32 of 40". On 40 pilot sets it would trip at a power near 0.75, which is the `n = 1000` value.
2. **The detection falls steeply with `n`:** about 0.75 at 1000, about 1 at 2000. The scope cap in 5.1 ("rates quoted at law S, `n = 2000`") binds, and the docs must not extend P-hdrop's detection to smaller samples.
3. **Recommendation:** have C-M1 also print P-hdrop's count at `n = 1000` on 200 data sets, about 0.1 CPU-h, ungated. The docs can then state the dependence on `n` instead of implying the `n = 2000` figure holds generally. The same steepness probably applies to the propensity gates G6 and G10 at their own `n`, but their probes (30 of 30, 40 of 40) are at the cells' own `n`, so no change is needed.

The point witness (60 seeds, at least 54 flagged, at most 7 per control) and the mediation witness (60 seeds at `n = 2000`) now follow the plan.
