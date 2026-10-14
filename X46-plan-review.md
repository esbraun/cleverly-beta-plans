# X46 plan review (rev 1)

Reviewer: adversarial statistics and code review subagent, 2026-10-14. Plan `X46-plan.md` rev 1.
Code read at `cleverly-tmle` `bb7a0ce` (clean tree, branch `claude/project-thread-hmaaex`).
Scratch and probes: `_x46/review/` (every number below names its command and log).

**Verdict: amend then implement.** The theory holds. That covers the per-draw expansion, the
median's asymptotic linearity at fixed R, the eq. (3.14) variance, paired contrasts inside a
draw, the median-critical-value band, and status precedence. One consumer that the plan does not
list rebuilds the band by the wrong rule on the public `CausalStudy` route. The amendments are
local and need no replan.

| severity | count |
| --- | --- |
| blocker | 1 |
| major | 4 |
| minor | 13 |
| nit | 2 |

## Verified plan claims

| claim | verdict |
| --- | --- |
| `_SequentialEstimator.__init__` 2988-3044, `_validate_settings` 3046, `fit` 3173-3531, `_folds` 3876-3895, `_provenance` 3801-3837, `fold_fingerprint=fingerprint_array(folds.assignment)` 3834, `_warn_on_truncation` 3691, `LongitudinalResult` 979-1124, `covariance` 1188, `contrast` 1205, `ratio` 1280, `rmst` 1478, `rmtl` 1582, `incidence_total` 1777, `save` 1869, `summary` 2175, `_refit_bound` 4669, `_fitted_replay_matches` 4781, `longitudinal_truncation_curve` 4883-5008, pseudo learners 3140/4295/4561, class lines 3898/4097/4317 | confirmed |
| preflight and `check_integrity` run before the first learner (3333-3367), `fit_mechanism` 3381, fold mechanisms for SDR/IPSI 3403, `_run_recursion` 3420 | confirmed |
| `_estimates` composes each contrast inside one fit with curve `IC_a - IC_ref` (2822-2843) | confirmed |
| `_inference_status` reads only cluster labels and weights; `folds` is unused (2691-2729) | confirmed, so the fit status is draw-invariant |
| `_parameter_status` stamps `constant_node_plugin` from `constant_nodes` (2847-2864; `sequential.py:2007-2047`) | confirmed. A draw-dependent stamp is possible only at a node whose whole regression target is an exact 0 or 1. That is rare but reachable, so the precedence rule is needed |
| `median_estimates` raises on a status mix (`influence.py:1196-1203`), keeps the central-draw curve (1147-1152), uses the log scale for ratios, takes `minimum_reference_df` | confirmed |
| `precedent_status` (`_inference_status.py:380`) | confirmed |
| `CrossFitPlan.seeds()` passes `random_state` through at R = 1 and spawns from `SeedSequence` at R > 1 (`crossfit.py:1425-1455`); `_fresh_seed` 1332-1343; `random_partition` reads only n, the cluster labels and the seed (1205-1217) | confirmed |
| R = 1 fold digest is byte-identical, because every `Folds.assignment` is `int64` | confirmed at 1187 and 1284, and also at `Folds.single` (`crossfit.py:474`) |
| `TMLE._repeat_draws` preflights all draws first (`tmle.py:2948-2995`); `_resolve_learner(seed=)` reaches inner folds (3042-3062) | confirmed |
| `methods.py`: point-only row `("cross_fitting","repeats","repeats")` at 549; `split_plan` row 551; `CrossFitting(enabled=False, repeats>1)` refused (241-255); docstring 188-190; `SDRMethod` 1021, `IPSIMethod` 1105 | confirmed. The comment says "All 18 settings", but the tuple holds 16 (`python -c "from cleverly.methods import _LONGITUDINAL_POINT_ONLY as t; print(len(t))"` printed `16`) |
| `base.py` read-through `nuisance` 686-717, `n_repeats`/`split_plan` 715-800, refusals 996-1092, summary note 1602-1625; `format_draw` `text.py:46`; `REPORTED_DRAW` `weighting.py:755`; `nuisance.py:548-552`, 991-1012; score rows `[draw r]` only when `n_repeats > 1` (`score.py:592`); `refuse_after_repeats` `exceptions.py:177` | confirmed |
| `multiplier_critical_value` at `multiplier.py:405-520` | **wrong locator**: 405 is `simultaneous_bands`. The critical value function is at about 264-330. Minor m7 |
| `validation/longitudinal.py` 567, 720, 757, 843, 906; `assessment.py` 394-455, 1193-1201 | confirmed. "support" is `_longitudinal_stagewise`, so the plan's list covers it |
| law D: exact joint coverage of pointwise 95% intervals over the 5 names is 0.822, max-t 2.50 | **reproduced**: `.venv/bin/python _x46/joint_probe.py` → `joint coverage of pointwise 95%: 0.822315`, `max-t 95% critical: 2.5013` (`_x46/review/joint_rerun.log`) |
| split SD 0.18 SE at n = 2,000 on law D | confirmed in `_x46/timing_probe.log` (0.176 LTMLE, 0.185 SDR) |
| repeat-stability is informative under saturated cell means | **confirmed by probe**: `.venv/bin/python _x46/review/stability_probe.py 150` → `sd(single) 0.01676 sd(median of 3) 0.01205 ratio 0.718 99% paired bootstrap [0.603, 0.851]` (`_x46/review/stability_probe.log`). With 400 trials the upper endpoint sits well below 1. M1 gives exactly 1 |
| CPU budget arithmetic (5.8) | confirmed for the stated sizes: primary 7,680 s, calibration 17,280 s +10%, stability 880 s, ladder about 2,060 s. The IPSI sizes it rests on are wrong (major M2) |
| calibration pass probability at 3,600 | confirmed analytically for 9 independent cells: single-cell 0.9992 and family 0.9930 (command in m3). `passprob.py` models the gate's own statistic (`properties.py:ratio_draws`, `property_verdicts.py:323-361`) with 300 simulations and 4 cells |
| band pass probability "true joint coverage in [0.930, 0.970] passes with probability at least 0.95" | **wrong**. See m2 |
| `replay_committed replay ... --rtol 0` | **wrong**: `replay` takes no `--rtol` (`replay_committed.py:216-233`), and the committed rows came from Windows (its docstring records 1.7e-15 differences). See m7 |
| `scope-and-refusals.md` rows at 139, 359 | 359 is the point-treatment repeats refusal. **139 is the natural-course point-treatment row** and is not a longitudinal refusal. See m6 |
| Chernozhukov et al. (2018) Section 3.4, Definition 3.3, eq. (3.14), Corollary 3.3 | **not confirmed by this review**. See M4 |

## Findings

### B1 (blocker). `CausalStudy` rebuilds the band from the central-draw curve on every narrowed longitudinal target

Evidence. `src/cleverly/study.py:3600-3636` (`_estimate_longitudinal`) keeps only the prefixes of
the identified target (`ey_regime` keeps levels and `ate_regime` keeps contrasts). It then calls
`_narrow_bands(raw, estimates, method)`. `_narrow_bands` (`study.py:1734-1770`) recomputes
`simultaneous_bands(family, ...)` whenever the retained family differs from the engine's band.
That function (`multiplier.py:405-520`) reads `estimate.influence_curve` and `estimate.std_error`.
After `median_estimates` these are the central draw's curve and `sigma_med`. On a
`RegimeMean`/`RegimeContrast` fit with `CrossFitting(repeats=3)`, the band is therefore
`c(central curve, sigma_med) * sigma_med` and not the plan's `c_med * sigma_med`. The point
treatment refuses exactly this construction (`tmle.py:455-462`). The plan opens this route by
deleting the `repeats` row (plan 1.1, 3.1). Its file table, consumer list and tests (4.2-4.4) do
not mention `study.py`, and its mutation M7 tests only the engine band.

Remediation. Route `_narrow_bands` through the new `median_bands` on the retained family, using
the per-draw estimates kept on `result.repeats`, and narrow `repeats[r]` with the estimates. Add
`study.py` to 3.1. Add `test_causal_study_band_under_repeats_uses_the_median_rule`, which asserts
the band equals `median_bands` over the narrowed family and differs from `simultaneous_bands` over
the combined estimates (assert the gap). Add mutation M10, "`_narrow_bands` uses the combined
estimates", which must turn that test red.

### M1 (major). `contrast(..., transform=)` under repeats would publish a wrong interval

Evidence. `LongitudinalResult.contrast` accepts `transform=` (`estimator.py:1205-1253`).
`smooth_contrast` then stores the variance on the transform's scale (`results.py:212`, `:249-271`,
"the curve is multiplied by the transform's slope"). `inference_value` is `transform.forward(psi)`
(`influence.py:818-826`). `median_estimates` combines `part.psi` (natural scale) with
`part.variance` (transformed scale) and builds the output without `transform`
(`influence.py:1205-1247`). The interval would therefore mix scales and drop the map. Plan 2.5 and
3.1 route `contrast()` through `median_derived` with "the median rule on the derived scalar", and
handle only `scale == "ratio"`. The same per-draw gap affects `ratio()` on an SDR fit:
`refuse_sdr_scale` reads `self[level].psi` (`estimator.py:1376-1384`), the median, while a single
draw's level can be out of range and make that draw's log undefined.

Remediation. In `median_derived`, take the median and the displacement on the inference scale
(`inference_value`), map the point back through `transform.inverse`, and keep `transform` on the
result. A monotone transform commutes with the median only for odd R. Alternatively, refuse
`transform=` under repeats with text. Apply `refuse_sdr_scale` per draw. Add a witness with even R
and a logit transform. It must assert that the interval equals the inference-scale rule and
differs from the natural-scale rule. Add a mutation that combines on `psi`.

### M2 (major). Law I (IPSI) at n = 2,000 with 5 folds is red for single-draw reasons, so its cells cannot inform the repeat layer

Evidence. X19 measured "Five-fold second-order bias ... standardized bias 0.48 (A, 2,000), 0.28
(A, 6,000)" and ran its primaries at n = 24,000 (`X19-progress.md:51-54`). Its fallback-bound rule
also failed at n = 2,000 (`X19-progress.md:39-41`). This review reproduced the bias on the plan's
exact law and settings: `.venv/bin/python _x46/review/ipsi_bias_probe.py 300 2000`
(`_x46/review/ipsi_bias_probe.log`) gives `ate_regimen[odds x0.5 vs natural course]` bias/sd
-0.426 with SE ratio 1.084, and `ate_regimen[odds x2 vs natural course]` bias/sd +0.482 with SE
ratio 1.057 (Monte Carlo SE 0.058). The plan's I calibration cells are these two contrasts (5.2).
At 3,600 rows an SE ratio of 1.084 fails [0.93, 1.07], and the primary bias gate (0.25 SD) fails.
The plan's own red reading (5.6) would then route both to "the single-draw estimator". That leaves
IPSI under repeats with no informative evidence. The budget (5.8) and the ipsi probe measured
timing only, at n = 2,000.

Remediation. Size law I by computation before declaration. Use X19's pilot rule: per-cell
single-draw bias below 0.1 SD and the fallback bound below 0.1 SE at the chosen n and fold count.
X19 used two folds and n = 24,000. Recompute the IPSI CPU budget from a timing probe at that n
(the n = 8,000 time of 1.3 s per fit scales). Add a design-test pilot with the same bias and
SE-ratio rule for laws S and C, which were not probed. Do not declare a cell whose single-draw red
is already known.

### M3 (major). The composition registry does not force consumers to handle repeats

Evidence. Plan 4.4 introspects only the `LTMLE`/`SDR`/`IPSI` constructor and `fit` keywords. Three
groups of consumers fall outside it. The first is the `LongitudinalResult` public methods and
properties (`contrast`, `ratio`, `rmst`, `rmtl`, `incidence_total`, `curve`, `coefficients`,
`to_frame`, `summary`, `diagnostics`, `validate`, `assess`, `sensitivity`, `replayability`). The
second is the longitudinal assessment capability rows (`assessment.py:394-455`). The third is the
`CausalStudy` post-processing, the B1 path. Two in-flight rows also add behaviour without a new
keyword. X32a adds a repeated-outcome container through the existing `outcome=` argument. X14 adds
monotone curve views. The registry would pass all of these unmapped. The check also accepts a
witness name without checking that the test exists.

Remediation. Extend the registry to three tables. Introspect the public members of
`LongitudinalResult`, the capability rows for the `"longitudinal"` family, and the data
declarations the engine accepts (a `Repeated` outcome once X32a lands). Map each to a collected
test node id or to a named refusal, and assert that every named test id is collected.

### M4 (major). The Q1 source gate is still unmet, and the even-R form differs between the scalar sources and the code

Evidence. Q1 asked this review to read the published Section 3.4. I could not. The proxy refuses
direct downloads (`curl` → `CONNECT tunnel failed, response 403`). WebFetch of the OUP article
PDF, the Wiley full text and the DSpace bitstream returned fetch errors. WebFetch of every long
rendering (arXiv v5 and v7 PDF, arXiv v7 HTML, ar5iv, the MIT 2017.06 PDF) truncates at about
71-78k characters, before Section 3.4 (the v7 PDF stops at its page 27). `scholar.archive.org`
rate-limited both attempts. Three things were confirmed:

- The arXiv v7 HTML table of contents names Section 3.4 "Finite-Sample Adjustments to Incorporate
  Uncertainty Induced by Sample Splitting". The section number matches.
- The DoubleML JSS paper (arXiv:2103.09603, Section 5.1, Remark 3) cites Chernozhukov et al.
  (2018), pp. 30-31, for the repeated-split aggregation. That is consistent with C30-C31.
- Two related texts by the same authors give the median rule only for a scalar, in
  standard-error form: σ̂_Median = median_i sqrt(σ̂_i² + (θ̂_i − θ̂_Median)²). They are the AER P&P
  version (Chernozhukov et al. 2017, MIT PDF "2017.01 Double DeBiased.pdf", Section III) and
  arXiv:1608.00060v4 Section 4.1, eq. (4.2).

That standard-error form equals the code's variance form
(`influence.py:1219-1226`, sqrt of the median of the variances) for odd R, and differs for even R.
No text read here defines a matrix median, so the plan's `covariance()` refusal stands on what
was read. The repository's "Read first-hand" record (`docs/references.md:217-222`) traces to
commit f865914 and gives no quotation.

Remediation. Before step 8, the user or the local thread reads published pages C30-C31 and records
four things in `X46-progress.md`. (a) The Definition 3.3 and eq. (3.14) text. (b) Whether (3.14)
is a variance or a standard-error median, and therefore what an even R does. (c) Whether a
matrix or vector median is defined. (d) The Corollary 3.3 conditions. If (b) is the standard-error
form, then the shipped and the X46 rule disagree with the source for even R. Fix the rule in both
families in this row, or state the deviation. If (c) gives a positive-semidefinite matrix rule, then
reopen `covariance()` (Eric's best-option rule). Steps 1-7 can proceed. The R = 3 study does not
depend on (b).

### Minor

- **m1. The band's containment claim is not a guarantee.** Plan 2.5 says "each `c_r >= z` for
  two or more parameters". `multiplier_critical_value` takes an empirical quantile of 2,000
  Rademacher draws (`multiplier.py:307-330`) and has no floor at z, and law D has a correlation of
  0.842 (`joint_rerun.log`). Reword the claim as "on the fixture". The witness asserts it only on
  the fixture.
- **m2. The joint band pass-probability claim is wrong.** Command:
  `python -c` with `scipy.stats.beta/binom`, R = 3,600, CP 99%, gate [0.92, 0.98], output
  `0.93 → 0.363, 0.935 → 0.802, 0.94 → 0.982, 0.97 → 0.891, 0.965 → 0.998` (pass region
  k/R in [0.9317, 0.9733]). A band passes with probability at least 0.95 only for true joint
  coverage from about 0.939 to 0.968. Correct 5.4 and let the design test compute it.
- **m3. Compute the family pass probability over all nine cells, and the primary and ladder pass
  probabilities.** `passprob.py` runs 300 simulations over 4 cells, and its single-cell
  probability is non-monotone (1.000 at 3,200, then 0.997 at 3,600). The analytic check
  (`se-ratio sd = sqrt(1/(2R)+0.03^2/R)`, 99% half-width 2.576 sd) gives 3,600: single 0.9992,
  9 independent 0.9930. 3,200: 0.9975 and 0.9774. 2,400: 0.9768 and 0.8092. So 3,600 holds. The
  design test must compute the nine-cell figure from the smoke, together with primary (1,600) and
  ladder (800) pass probabilities (AGENT-BRIEF power-cell rule). Do not copy these from a sibling.
- **m4. Two witnesses can vanish.** (a) `test_variance_is_median_within_plus_displacement`
  asserts `> median_r sigma_r^2`. The median is monotone, so `>=` is exact, but `>` is not
  guaranteed: if the central-point draw also has the central variance, the median can be unchanged.
  Assert `>=` always and `>` only after checking the fixture's values. (b) The paired-covariance
  witness on `always` vs `never` has population correlation 0.003 (`joint_rerun.log`, entry
  [0,1]), so `var(IC_a - IC_ref)` and `var(IC_a) + var(IC_ref)` differ by about 0.3%. Use
  `treat_if_l2` vs `never` (correlation 0.653), with a declared gap floor.
- **m5. The invariant change is incomplete.** Leave the `median_estimates` row in
  `docs/architecture-invariants.md:159` as it is, because precedence runs before it. Add a row for
  "a longitudinal parameter under repeats". Update the "a longitudinal estimator" row, because the
  replay recomputes status per draw. Update the "a band" row (`LTMLE._bands` and `_narrow_bands`
  now use the median rule). Change the matching row at `docs/technical-reference/inference.md:186`
  the same way. The `constant_node_plugin` reason then reads "in at least one draw".
- **m6. The docs list is incomplete.** Add these pages:
  - `docs/technical-reference/validation-methods.md:478-503`, where draw 1 and `repeat_spread`
    now also apply to longitudinal results.
  - `docs/technical-reference/inference.md:92, 451, 479`, the refusal sentences.
  - `docs/user-guide/longitudinal.md`, the option.

  Replace "scope-and-refusals.md row 139" (a natural-course row) with the longitudinal row that
  carries the option. Two tests also change: `tests/unit/test_causal_study.py:1175-1190` uses
  `repeats=2` as the longitudinal refusal example, and `test_every_point_only_option...` at 1142
  is the other test. Optionally link the study limitation rows that say "does not validate
  repeated folds" to the new page: `cross-fitted-end-of-study-longitudinal-tmle.md:222`,
  `cross-fitted-survival-curve-longitudinal-tmle.md:234` and
  `cross-fitted-categorical-longitudinal-tmle.md:190`.
- **m7. Fix the locators and the replay step.** `multiplier_critical_value` is at about 264-330.
  The tuple holds 16 point-only settings, so the comment should become 15. In step 3,
  `replay_committed replay` has no `--rtol`, and the committed rows are Windows-produced. Use
  the same-machine A/B instead: the golden record from `bb7a0ce` (or the merged base) against the
  refactor, at `rtol=0` locally and `1e-12` in CI.
- **m8. Where the study runs.** Plan 5.7 runs every phase in the cloud and puts "nothing" in the
  local queue. HANDOFF section 1 lets a cloud session run a study only when the local thread has
  been unavailable for longer than the budget, or the user asks. Get the coordinator's or the
  user's approval and record it, or queue the study.
- **m9. Sequencing.** X19's code is already on main (#286, `abd883a`). What remains are the S1
  artifacts (queue item 9a, running) and S2 (9b, held), which can still change IPSI or the helpers
  that law I and law S reuse. Declare the I and S cells only after X19's verdicts settle. X32a is
  the real code dependency. The X46 PR's CI stays red until X19 S1 lands (TRACKER row 12).
- **m10. Red-cell reading.** In 5.6, "a draw-0 row equally red belongs to the single-draw
  estimator" must still pass the brief's three conditions. A red that fails them is a defect
  suspect: diagnose it and fix it, or show it is finite-sample. Never park it on an owner row.
- **m11. Seeds under `random_state=None`.** "One multiplier stream shared by all draws" needs a
  concrete seed. Today the band uses `random_state=self.random_state` (`estimator.py:3781`), so
  under `None` each `c_r` would draw a fresh stream. State also whether R = 1 under `None` sends
  the fresh fold seed to the learners. The point treatment does (`tmle.py:2965-2977`). Today's
  longitudinal fit sends `None`.
- **m12. The ladder's smallest rung.** The shared convention files the smallest root-n rung as a
  control (`cross-fitted-end-of-study-longitudinal-tmle.md:109,112`, `n_1000` control). Plan 5.2
  lists all three rungs as positive.
- **m13. If Q2 is taken.** `regenerate.py` has `--skip-properties` and `--primary-only` but no
  property-only mode (`regenerate.py:767-789`). "Regenerates only that phase" therefore needs a
  full regeneration plus a `replay_committed relabel` identity check on the primary. The point
  `_narrow_bands` route needs the B1 fix too.

### Nits

- **n1.** `LongitudinalRepeat.psi` must hold each draw's full estimate mapping with its curves,
  because `contrast()` and `rmst()` per draw need them. Name the field `estimates`.
- **n2.** Plan 2.3 cites arXiv v7 "Theorem 3.1, p. 25". The fetched v7 text places Theorems 3.1
  and 3.2 on pp. 26-27. It is a preprint locator in any case.

## Row checks

| check | result |
| --- | --- |
| simultaneous band, median of `c_r` with `sigma_med` | **No finding on validity.** At fixed R each coordinate of `psi_med` equals `psi_0 + P_n D*_j + o_P(n^-1/2)`, jointly over a finite family. The reason is that `D*` is the same in every draw (2.3). Each `c_r` converges to `c(Omega)` under the single-draw band's own conditions, and a median of finitely many consistent estimators is consistent. Slutsky then gives joint level `1 - alpha`. The per-draw correlations differ only in finite samples. These are standard steps. Only the containment wording (m1) and the `CausalStudy` path (B1) need fixes |
| paired contrasts | **No finding.** The contrast is composed per draw with curve `IC_a - IC_ref` (2822-2843). (3.14) then applies to the per-draw contrast and its paired variance, so the displacement is the contrast's own. The median of contrasts is not the contrast of medians, and a witness asserts the gap. Fix the witness pair (m4b) |
| status precedence | Right (it withholds and never publishes). The invariant edit is incomplete (m5) |
| `repeats=1` bit-identical | Holds for the seeds, the folds, the learner seeds and the digest. Use a same-machine A/B (m7). R = 1 output text (warnings, `describe()`, score rows) must also stay unchanged. `score.py:592` already drops the suffix at R = 1 |
| every consumer handles or refuses repeats | The plan covers validation, assessment, truncation, serialization, bootstrap (refused) and support. It misses `CausalStudy._narrow_bands` (B1) and `contrast(transform=)` (M1). Its registry cannot force the rest (M3) |
| Q2 in scope | See the Q2 answer below |
| IPSI and sequencing | Include IPSI. Re-size law I (M2) and sequence after X19's verdicts (m9) |
| study laws, controls, power | Law D's truth is exact (`law.TRUTH`, `law.eif`) and the joint-control power is reproduced. The stability control is informative (probe ratio 0.718). M1 gives exactly 1. Law I is mis-sized (M2). The band pass claim is wrong (m2). The calibration size holds (m3) |
| linear-remainder test | **No finding.** The repeat layer fits nothing on an estimated index. Each draw is the shipped estimator, which `LINEAR-REMAINDER-AUDIT.md` lists as a product remainder (LTMLE, survival, IPSI, MSM, CV-TMLE rows). An interval ships exactly where the single-draw fit ships one. No non-H1 cell is needed, because nothing is exposed |
| docs and references | Incomplete (m6). `roadmap.md:223` and `792-806` are the only `X46` references in docs, tests and src (grep) |

## Open questions

| # | answer |
| --- | --- |
| Q1 | Unresolved by this review (M4). Section 3.4's title matches arXiv v7, and C30-C31 is consistent with DoubleML's citation. The scalar sources give a standard-error-form median, which differs from the code for even R. No matrix rule was read, so keep the `covariance()` refusal. A read of the DOI pages is required before docs are finalized |
| Q2 | Keep X46 longitudinal-only. Lifting the point-treatment refusals changes a different registered method's contract and study. Give it its own part (b) with its own plan review and declaration. After X46 the point refusal reason (`tmle.py:458-462`) is still literally true of the point implementation, so no text conflict arises. Have `cv-tmle.md` state the asymmetry. If it is taken, apply m13 and B1 to the point route |
| Q3 | Include IPSI (same `fit`, a DML-type one-step estimator), but only with law I re-sized (M2) |
| Q4 | Refuse, as planned. The refusal is explicit and explained. The point treatment allows bootstrap with repeats (`tmle.py:1615-1617`), so state the asymmetry on the page |
| Q5 | R = 3, as planned |
| Q6 | Accept precedence, with the complete invariant edit (m5) |
| Q7 | Ship with each single-draw status. Weights, competing risks, MTP numerators, known mechanisms and few-cluster `reference_df` (minimum over draws) all compose per draw. List them on the page as not covered by this study |
| Q8 | Agree. At fixed R the median is asymptotically linear with `D*` under the single-draw conditions, and the roadmap sentence holds only in finite samples |
