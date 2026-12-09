# Review: X164-F5 PR 1 (claude/x164-f5, e862b7e6 on origin/main 828bb2c7)

Scope: the full diff against origin/main, judged against plan.md (Option C), plan-review-1.md,
the draft body, CLAUDE.md, the docstring and documentation rules, and the literature
(Gruber, Phillips, Lee & van der Laan 2022, AJE 191(9):1640-1651; R ltmle 1.3-0).

Targeted tests run (PYTHONPATH=src, nothing committed):
- tests/unit/test_longitudinal_bounds.py: 31 passed
- test_truncation_label, test_riesz_longitudinal, test_bounds, tests/e2e/test_ltmle.py: 235 passed
- test_inference_status_registry, test_inference_status_reach: 459 passed
- scratch mutant check of the bootstrap witness (file removed; worktree clean)

## Findings

### M1 (major, bug): an MSM fit's truncation warning claims a status the fit never applies
`estimator.py:7680` calls `_warn_on_truncation(..., withholds=self._truncation_mode() != "off")`,
and `_truncation_mode()` (estimator.py:10185) ignores `self.msm`. `_msm_estimates` is never passed
`truncation`, so an LTMLE MSM fit that clips more than 5% of a node warns that its estimates "take
the 'truncated_cumulative_plugin' status and report no interval", yet it reports intervals with
its old status. The text reaches users: BlipProjection's inner fits are LTMLE with `msm=MSM(...)`
and `g_bounds="auto"`, and `_relayed` (blip.py:722) re-raises every inner warning, prefixed with
the node name.
Fix: have `_truncation_mode()` return "off" when `self.msm is not None`. That one place covers both
the warning and any later caller. Add a witness: an LTMLE MSM fit at a bound that clips 10% must
warn without the status sentence, plus a mutant that restores the current expression.

### M2 (major, docs): the Kish effective n is presented as part of Gruber et al.'s rule
longitudinal-tmle.md and the LTMLE `g_bounds` docstring resolve the rate "at the effective n" with
no qualifier. The paper uses the plain n, and with missing outcomes n is the number of observed
outcomes. It has no Kish or weighted n.
Fix: add one sentence saying that resolving at the Kish effective n of the observation weights is
cleverly's extension and is not in the paper. Also say that a censored panel uses the unit count,
not the count of observed outcomes the paper would use.

### M3 (major, docs): the literature limits and the pending evidence are missing or misstated
- No page names the check study `cumulative-bound-rate`. Say that the longitudinal rate is an
  extrapolation with no published rule behind it, and that its evidence is pending
  `cumulative-bound-rate` (PR 2).
- The paper itself says longitudinal use needs separate tuning of the constant. Cite that
  statement. It is the strongest source for the "extrapolation" wording.
- "Its constant 5 was set for single-time propensities" is not accurate enough. Write "the constant
  5 was tuned by simulation for unstabilized IPW of a marginal point-treatment effect (Gruber et
  al. 2022, Web Appendix 3)".
- Say that the paper gives no theorem, neither for TMLE nor for a cumulative g. The page's
  existing no-DR and strict-positivity statements can stay.
- Pin the citation: AJE 191(9):1640-1651, section "A sample-size-based truncation strategy",
  p.1642. Make the same correction in the LTMLE docstring, which calls the rate "Gruber et al.
  (2022)'s point-treatment rule carried to the cumulative product". The extrapolation clause is
  fine there; only the Kish point (M2) needs adding.

### m1 (minor, tests): the bootstrap mutation control is caught for the wrong reason
`_ignore_the_frozen_pair` calls the test module's own imported `resolve_cumulative_g_bounds`, so
the spy on `longitudinal_estimator.resolve_cumulative_g_bounds` never sees a call. `sizes` stays
empty and `assert sizes` is what fails, so the control would pass even if a replicate
re-resolved. I made a scratch mutant that calls
`longitudinal_estimator.resolve_cumulative_g_bounds(...)` instead, and the witness still catches
it through `set(sizes) == {effective_n}`, so the witness is sound and only the mutant is wrong.
Fix: route the mutant through the module attribute (one line). The same mutant also serves the
refit control.

### m2 (minor, tests): some mutation controls only feed values, and some branches have none
- The Kish and cross-fit "mutants" (test_longitudinal_bounds.py:265-278) pass a different number
  to the check function and never mutate the library. Replace them with library mutants, for
  example by monkeypatching the `effective_n` the resolver reads to `n` or to the fold n, then
  rerun `_check_kish` / `_check_full_n` under `pytest.raises(AssertionError)`.
- T2 has no scope mutant: nothing fails if T2 fires under an explicit bound. Add a mutant that
  makes `_truncation_status` treat "fixed" as "auto", run on the existing (1e-8, 1) silence test.
- T2 has no SDR case. Add one fit of the w3 frame with SDR.
- `test_the_truncation_curve_replays_the_fitted_pair` has no mutant. Add a mutant that drops
  `_frozen_g_bounds` from `_frozen_template`, or that makes `_replay_truncation_mode` always
  return "fixed", and assert that the fitted entry's status changes.

### m3 (minor): "auto" in a truncation-curve grid on a refit result resolves at the wrong n
`longitudinal_truncation_curve` resolves a grid entry "auto" at `result.data.effective_n`. On a
refit or bootstrap-derived result whose pair was frozen from the parent, that gives a different
pair, so the curve replays it as "fixed" and the entry's status no longer matches the fit.
Fix: when `result.config.g_bounds_spec == "auto"`, map a grid "auto" to `result.config.g_bounds`.

### m4 (minor): `result.estimator` carries the frozen pair onto new data
`_frozen_template` stores `_frozen_g_bounds` on `result.estimator`, so
`result.estimator.fit(other_data)` reuses the parent's pair without notice. This matches the
existing `_frozen_folds` pattern and is acceptable for refit. Either clear `_frozen_g_bounds` in
`fit()` when the call does not come from refit or bootstrap, or document in `refit`/`estimator`
that the template carries the pair.

### m5 (minor, docs): BlipProjection does not propagate inner statuses
This keeps main's behaviour and is a defensible deviation, but no page says so. A blip
coefficient whose inner fit clipped more than 5% keeps its interval. Add a sentence to the blip
docs, or a roadmap line next to F33.

### m6 (minor, PR body): the Studies section undercounts what can move
It lists only the seven default-bound studies above n=3,702. The status (T1) can also move
results in two other groups. The first is every study that fits LTMLE or SDR at an explicit
bound, e.g. (0.01, 1), with >5% clipping. The second is default-bound studies at n<=3,702 with
>5% clipping, whose intervals are now withheld (plan section 3). Name both groups and say that the
dry run covers them, or list the studies the dry run moved.

## Deviations judged

- Crossing at 3,702.8: correct for min(0.01, 5/(sqrt(n) ln n)). Byte identity at n<=3,702 is
  witnessed with `==` on psi, plugin SE and status. Accept.
- T2 only under "auto": matches the plan's intent that T2 never fires on wide user bounds main
  already ships. Accept, with the scope mutant from m2.
- T1 under any bound: as the plan specifies. Accept. It is why the Riesz clustered case now
  withholds.
- The at_risk lower limit pinned only under auto: keeps explicit-bound fits identical to main.
  Accept.
- The resolver reads `data.effective_n`: accept, given the M2 disclosure.
- Status off for SurvivalDRTMLE, SurvivalCTMLE and MSM: accept, since the docs disclose it. M1 is
  the bug in the MSM path.
- Blip does not propagate statuses: accept, see m5.
- Known limit on the one-node law, where (0.01, 1) clips about 1% but moves the estimate by about
  0.1: accept as disclosed. This is the case T1 cannot see and T2 does not reach under an explicit
  bound. Keep it in the PR body and point to `cumulative-bound-rate`.

## Shared-test edits

- tests/e2e/test_ltmle.py: the default changed from (0.01, 1) to "auto". "auto" was a refusal and
  now resolves, and the weighted default now resolves at the Kish n. Each assertion is replaced by
  the new contract: `config.g_bounds` matches the resolver, `g_bounds_spec == "auto"`, and the
  settings line is pinned. Needed, and not gaming.
- tests/unit/test_truncation_label.py: the advice now names g_bounds='auto', following the new
  TRUNCATION_LONGITUDINAL_ALTERNATIVE. Its other assertions are unchanged. Needed, and not gaming.
- tests/unit/test_riesz_longitudinal.py: the clustered panel clips more than 5%, so both the Riesz
  and the shipped LTMLE fits now withhold (T1). The test still asserts exact equality of psi, the
  IC, the status and support. When the status withholds, it compares `plugin_std_error` and
  `plugin_interval` instead of the withheld (NaN) fields. Equality between the two
  implementations is kept, so this is not gaming. Optionally also assert `estimate.std_error` is
  NaN in that branch, so the branch cannot hide a status that withholds nothing.
- None of the three is a validation-grid test, and no verdict threshold was loosened.

## Side finding: the ATT/ATC docstring in utils/bounds.py
It was already correct on origin/main: 0.025 is "this package's choice", and it states that tmle
2.1.1 bounds ATT at c(gbound, 1 - gbound) with the same sample-size gbound, as tmle.py:1384 does.
No change is needed.

## Other checks
- The registry entry follows the trimmed_ratio_plugin precedent. Precedence goes through
  `precedent_status`, and the registry and reach tests pass.
- The defaults are "auto" in every constructor the plan names. `CumulativeGBounds` is widened,
  the summary renders "auto -> [a, b]", and F33 in the roadmap is narrowed.
- Bootstrap, refit, the truncation curve and contrasts all read the frozen pair. Apart from m3, I
  found no path that re-resolves.

Verdict: approve with fixes. There is no blocker; fix M1 to M3 before merge, and m1 to m6 are cheap
follow-ups that belong in this PR.
