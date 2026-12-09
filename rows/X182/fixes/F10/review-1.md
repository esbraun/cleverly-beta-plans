# X182-F10 review 1 (independent Opus review)

Reviewed: cleverly-tmle `claude/project-thread-8so6ov`, diff against `7f92b9e2` (5 files, +317/-4),
the plan `plan.md` (rev 1), the finding, and the X150-F6 precedent (`../F6-X150/plan.md`).
Ran `tests/unit/test_longitudinal_score_label.py` (7 passed, 3.9 s). Also ran three probes (scripts in
`/tmp/rev10/`, not committed). Each probe ran the registered study's own fit function on fresh draws.

## Summary

The mechanism is sound: the verdict is placed before every reader of the classification, and
replicates and refits skip it. The rule is not sound. The label reads the report's
`passed = converged and relative_score <= 1e-3` (`validation/longitudinal.py:1243`, `:1377`,
`:1195`). That conjunction is stricter than the point precedent in two ways, and both demote fits
that registered rows measured and count as supported:

- `converged` alone fails a row whose score is solved.
- Under a declared stopping rule, a walk that met its rule is held to `1e-3` anyway.

So the plan's "Study moved: none" claim is false. Four registered studies have replicate fits that
now read experimental (findings 1 and 2).

## Findings

### 1. Blocker: under a declared stopping rule, the verdict demotes G55 fits that met their rule

Evidence:
- Under a declared rule, `converged` is the rule's verdict, `ratio <= 1`
  (`fluctuation/iterative.py:898`, `:1245`). The rule stops the walk on purpose before
  `relative <= tol`. The longitudinal report has no declared-rule branch: `_score_rows` and
  `_hazard_score_row` always gate on `relative <= tolerance` (`validation/longitudinal.py:1243-1258`,
  `:1365-1380`).
- The point report judges such a row by the rule instead: `_judged_by_rule`, then
  `passes = rule_ratio <= 1` (`validation/score.py:666-670`). X150-F6 inherits that.
- Probe `g55.py`/`g55b.py` used `tests/studies/_option_stopping_laws.fit_l4`, the exact G55
  configuration: one-step hazard walk, `step_size=1e-3`, `tol=1e-10`, n = 2,000. Under
  `stopping="scaled_var"`, **5 of 15 draws read `experimental`**. Every one had `converged=True`
  and `longitudinal_rule_met=True`, with a largest relative score of 1.1e-3 to 1.2e-3.
  `sample_size` had 0 of 15, and L3 (Newton) passed.
- `G55.scaled_var.survival` (`_support_rows.py:8119-8140`) licenses exactly these fits. In the
  committed `property-replicates.parquet`, every L4 cell has `rule_met == 1.0`. The G55 limits even
  state that the rule binds on a share 0.816 of draws. The new label contradicts the row.

Fix: judge a declared-rule row by its rule, as the point report does. When the fluctuation (or the
hazard record) has `stopping != "relative"` and a `rule_ratio`, the row fails only when
`rule_ratio > 1`. Do this in the report itself (`_score_rows`, `_hazard_score_row`,
`_hazard_msm_score_rows`, `_msm_score_rows`), so the report and the label still agree, or at least
in the label's reading of the rows. Add a test: a G55-configuration scaled_var fit whose relative
score exceeds 1e-3 but meets its rule keeps `supported`.

### 2. Blocker: `converged=False` with a solved score demotes fits that G51, separable-effects and survival-node-bounds kept and measured

Evidence:
- `SurvivalDRTMLE`'s row `converged` is the drift loop's `max|eps| <= threshold`
  (`longitudinal/drift.py:1417-1432`), not a score test. G51.estimated states it outright
  (`_support_rows.py:7543-7547`): "The drift loop stops at max_iter in 10.7% of the fits at
  n = 1,000 and 2.8% at 16,000, with a warning; those fits are kept in every row." The committed
  `survival_dr_tmle/drift-readings.csv` agrees (`converged_share` 0.893 / 0.942 / 0.972).
  - Probe `drt.py` ran 30 draws of `both_1k` with the study's `fit`. Two fits read
    `experimental`, both unconverged, with relative scores 6.7e-5 and 7.6e-4, which are under the
    tolerance. Their reason sentence reads "the largest relative score is 6.7e-05 against a
    tolerance of 0.001", which contradicts itself.
- Separable effects (`longitudinal/separable.py:1136-1145`): `failure="cell_separated"` leaves
  `converged=False`, with relative scores of at most 2.3e-5. The study keeps these fits on purpose
  (`tests/studies/separable_effects.py:41-52`). In `tests/canonical/separable_effects/convergence.csv`,
  66 of 18,400 primary fits are affected (cross_fitted), and 91 property replicates.
- `survival_node_bounds/property-replicates.parquet` has 39 unconverged fits. Nine sit in the
  `excluding_bound` cell (`bound_excludes_data`, where experimental is defensible). The other 30 sit
  in `mean_model_*` calibration cells.
- The precedent decided the opposite. X150-F6 rev 2: "A fluctuation `failure` whose score rows pass
  (for example `bounds_pinned` with solved scores) is not an unsolved equation and is not labelled."
  Point `score_check` rows gate on the score, never on `converged` (`validation/score.py:660-670`).
  The `_longitudinal_scores` docstring defends the conjunction for the *report* (`:1290-1297`),
  where it is a diagnostic. It does not make the conjunction the right threshold for a label that
  claims the fit is outside every measured row.

Fix: the label condition reads only the score, never `converged`:
- a relative-stopping row fails when `relative_score > DEFAULT_TOLERANCE`;
- a declared-rule row fails when `rule_ratio > 1` (finding 1).

The witness is still caught: q03's largest relative score is 0.028. Either leave the report's
conjunction alone and give the label its own predicate, documented as the precedent's narrowing, or
narrow both. Then measure the new predicate on the registered draws before claiming no study moved.
The `SurvivalDRTMLE` row's `score_scale` is 1, so its "relative" score is the absolute
`|P_n D*|`, and my n = 1,000 draws already reached 7.6e-4. Run several hundred `both_1k` draws, or
use the drift record's own threshold for that row.

### 3. Major: the plan's "Study moved: none" is unverified and wrong

Evidence: "each passes its gate at the default tolerance" is not true of the evidence. No
longitudinal study gates `score_equations()`: `grep score_equations tests/studies` finds only the
point DRTMLE studies. The registered fits that findings 1 and 2 name fail the new check, and the
committed artifacts show it without any rerun.

Fix: after findings 1 and 2, list each row the rule can still touch, with the share of its
replicates that would read experimental. Where a share is non-zero, either justify it in the
reason text (as X150-F6 did for the 0.25 to 0.9 % of drtmle fits) or narrow the rule. Revise the
"Study moved" section accordingly.

### 4. Minor: restamping misses the contrasts' `components`

Evidence: `_with_score_verdict.stamp` replaces `estimate.support` only
(`longitudinal/estimator.py` new lines ~5704-5717). A MOVER contrast carries its two levels as
`components`, each with its own support record (`inference/results.py:836-860`). On the bounded q03
fit (probe `comp.py`), `ate_regimen[high vs low]` reads `experimental`, but its components read
`['supported', 'supported']`. Replay copies these through `replay_support(fitted.components[i].support, ...)`
(`estimator.py:13753-13760`), so a truncation replay's component levels keep the stale label.

Fix: restamp the components too, with
`replace(c, support=_support_of(updated, c.inference, c.reference_df, policy=...))`. Assert in the
test that every component's label equals its parent's classification.

### 5. Minor: test gaps

Evidence and fix:
- **Repeats.** The plan's one-verdict-over-every-draw rule is untested. Add a `repeats=2` fit where
  only draw 2 fails, for example by monkeypatching one draw's fluctuation record. Assert that the
  median estimate reads experimental and that the sentence names `draw 2`.
- **Declared rule.** Add the finding-1 test: met rule and relative score > 1e-3 stays supported.
  Add its mirror: rule not met reads experimental.
- **Unconverged with a solved score.** After the finding-2 fix, add a nonzero witness: a
  `SurvivalDRTMLE` or separable fit with `converged=False` and a small score stays supported. Add a
  mutation control that reintroduces `converged` into the predicate and fails the test.
- **MSM and policy-weighted.** `_FittedDraws` feeds `_longitudinal_msm_scores`, which recomputes
  pooled contributions. Add one `msm=` bounded fit and one `variance="policy_weighted"` bounded fit,
  and assert the label and the `policy` interval kind after the restamp.
- **The SDR test is weak.** `test_a_method_without_targeting_steps_is_left_alone` calls the private
  helper with a sentinel, so it tests only the early return. A real `SDR(step_bound=...)`, or a plain
  SDR fit that reads `supported`, would exercise the route.
- **The mutation control works, but it is coarse.** Patching `longitudinal_score_reason` to `None`
  shows that the condition does the demoting. A sharper control patches the restamp (for example,
  `_with_score_verdict` returns the new classification with the old repeats) and shows that
  `to_frame()` then disagrees with the band.

### 6. Minor: the docs are not updated, and the plan has no Docs section

Evidence and fix:
- `docs/user-guide/settings.md:107`, the `max_iter` row, says "A point fit that stops before its
  score check passes reads experimental". Extend it to "over time": a longitudinal targeting fit
  whose `score_equations()` fails reads experimental. The `step_bound` row (`:110`) should say that
  under relative stopping, a bound that keeps a node from `tol` reads experimental.
- `docs/technical-reference/longitudinal-tmle.md`: the "Targeting options at each node" section
  (`:200-235`) and the `score_equations()` rows (`:1282`, `:1378`, `:1404`) need the condition and
  its declared-rule treatment. Also add the X182-F10 test module to the test paragraph.
- `docs/user-guide/reading-output.md:241-244` already says a failed `score_equations()` reads
  experimental, so it needs at most a check that "correction step" covers longitudinal nodes.
- The point page has a row "`score_check()` and the support label"
  (`docs/technical-reference/point-treatment-tmle.md:1016`). Give the longitudinal page the same row.
- Check every G51, separable or node-bounds limit text that says unconverged fits "are kept in every
  row" against whatever finding 2 decides.
- Run `python -m tests.docs_impact --worktree`.

### 7. Note, no action: completeness, cost and the raise path check out

- **Placement.** `_with_score_verdict` runs at `estimator.py:~7589`, after the draws and before
  every reader: replicate-linearized stamping (`:7671`), the median (`:7692`), the replicate refit
  and the jackknife (`:7697`, `:7705`), the bands (`:7731-7750`), the bootstrap (`:7800`) and
  `record_fit` (`:7804`). Each of those reads the updated `classification`.
- **Policy restamp.** The `policy` restamp flag matches `_policy_estimates`, which stamps every
  estimate with `policy=True` (`:5553`, `:5595`). The unprojected levels come from `_estimates`
  without a policy, so `policy=False` there is right.
- **Replicates.** Bootstrap replicates and refit templates set `_record_support=False`
  (`:9863`, `:10058`), so the classification is `None` and no report is built. There is no
  recursion and no per-replicate cost. The verdict is never applied twice.
- **Cost.** The report reads stored records. The MSM route recomputes an n × terms array per node
  and cell, which is small next to the fit.
- **Raise path.** Only `_estimator == "tmle"` reaches it: LTMLE, SurvivalCTMLE, SurvivalDRTMLE,
  RieszLTMLE and the separable and hazard routes. `assessment.py:1679-1688` refuses
  `score_equations` only for sdr, ipsi and the baselines, and no tmle step has
  `fluctuation=None` (`grep fluctuation=None src/cleverly/longitudinal`). Raising is therefore
  acceptable in principle. The plan should still name RieszLTMLE, since it inherits
  `_estimator="tmle"` (`riesz/longitudinal.py:773`). Add one RieszLTMLE fit and one SurvivalCTMLE
  fit to the tests, so a future record shape cannot make `fit()` raise unseen.
- **Not affected.** `ContinuousSurvivalTMLE` and the continuous-time engine are separate classes
  (`survival/engine.py:499`).

## Verdict

**Fail.** The fix as written makes the label contradict registered evidence: G55.scaled_var.survival
(about a third of draws), G51.estimated (the fits its own limit says are kept), separable-effects
and survival-node-bounds. Rework the predicate as in findings 1 and 2: read the score, and the
rule under a declared rule. Then remeasure "Study moved" on the registered draws (finding 3), and
add the tests and docs of findings 4 to 6. After that rework, I expect a pass.
