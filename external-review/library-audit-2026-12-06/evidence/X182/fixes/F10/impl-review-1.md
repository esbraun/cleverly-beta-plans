# X182-F10 implementation review 1

Branch `claude/project-thread-8so6ov`, merge-base 7f92b9e2. Reviewed commits: 3e1367c0, e0c82f1a, 776cb43d.
Inputs: plan rev 2 (`external-review/library-audit-2026-12-06/evidence/X182/fixes/F10/plan.md`) and review-1 (`external-review/library-audit-2026-12-06/evidence/X182/fixes/F10/review-1.md`).

## What I checked and ran

- `_unsolved_row` and `longitudinal_score_reason` (src/cleverly/_support.py:3389-3469).
- `rule_ratio` at every `LongitudinalScoreRow` constructor (validation/longitudinal.py about lines 1201, 1238, 1290 and 1381).
- `_with_score_verdict` (longitudinal/estimator.py:5638-5728) and its call site (about lines 7590-7601).
- Mutations in a scratch worktree: components, repeats, converged, noratio, firstdraw and unprojected.
- A forced-verdict equivalence harness comparing restamped support with natural stamping on these paths: plain, policy_weighted, repeats, cross-fit, bootstrap and isotonic.
- A targeted sweep of 15 related test modules: 739 passed, 1 failed. The failure is the `threads_per_fit` repeat witness, and it fails identically on main 7f92b9e2, so this fix did not cause it.
- The new module `tests/unit/test_longitudinal_score_label.py`: 11 tests, 1.5 s.

## Findings

### 1. Minor: the docs name the wrong tolerance

Evidence: docs/technical-reference/longitudinal-tmle.md:229 says "relative score exceeds `tol` (0.001)". `tol` is the estimator's stopping setting, which defaults to 1e-10. The label compares the score with the report's `DEFAULT_TOLERANCE` (1e-3), which `_with_score_verdict` passes to `_fitted_scores`. A reader who sets `tol=1e-3` would wrongly conclude that they changed the label threshold.

Fix: say "relative score exceeds the score report's tolerance of 0.001 (independent of the `tol` setting)".

### 2. Minor: stale docstrings, and the narrowing from `score_equations()` is undocumented

Evidence:
- src/cleverly/estimators/_option_support.py:27-31 still says experimental "because a node did not converge or its relative score exceeds the tolerance". Under rev 2 the label ignores `converged` and reads the score alone (`_unsolved_row`, _support.py:3389).
- The `_with_score_verdict` docstring (estimator.py:5638ff) says the label follows a failing `score_equations()`.
- `LongitudinalScoreRow.passed` (and so the report) still gates `converged and relative <= tol`. So the report can say FAIL while the label says supported. Two cases do this:
  - a node that hit `max_iter` but whose score is solved;
  - a met declared rule (`rule_ratio <= 1`) with relative score > 1e-3.

  Neither the technical page nor docs/user-guide/settings.md says this.

Fix:
- Rewrite the two docstrings to state the actual predicate: the score alone, or the rule ratio under a declared rule.
- Add a sentence or a table row on longitudinal-tmle.md (modelled on the point page's "score_equations() and the support label" text) explaining that the label is narrower than the report and why.

### 3. Minor: review-1 test gaps only partly closed

These test gaps from review-1 findings 5 and 7 remain open:
- No bounded MSM fit and no policy-weighted fit reads experimental in a test. My harness shows both paths restamp correctly, but no committed test pins them.
- No RieszLTMLE or SurvivalCTMLE fit goes through the label path.
- The SDR test only checks that a sentinel is absent. It never shows an SDR fit with an unsolved score reading experimental.
- The repeats test is a spy that records draws {1, 2}. It is not a witness in which only draw 2 is unsolved and the label still flips. The spy did catch my `firstdraw` mutation, so this is acceptable but weaker than asked.
- The unprojected-levels restamp (`policy=False` branch in `_with_score_verdict`) has no witness. My `unprojected` mutation, which drops that restamp, left all 11 tests passing. On the isotonic fit I probed (LG2, moves=2) the band is None, so the mutation has no visible effect there either.

Fix:
- Add a bounded (`step_bound=1e-4`) MSM fit and a policy-weighted fit to the label tests, each asserting experimental.
- Add an isotonic fit with unprojected levels, asserting that the unprojected support carries the score sentence. Confirm it fails under the mutation that removes that restamp.
- Optionally, add one SDR fit with an unsolved score.

### 4. Note: replay keeps the fit's verdict

Evidence: estimator.py:13759-13766 replays via `replay_support(fitted.support, truncation)`. A replay therefore inherits the original fit's score verdict and does not judge its own targeting. This is consistent with how replay treats other support reasons and is probably intended.

Fix: state it in the replay docstring or in the paragraph at longitudinal-tmle.md:227ff. Alternatively, recompute the verdict for replays if the replay's targeting can differ.

### 5. Note: the drift row is an absolute score next to a different stop rule

SurvivalDRTMLE's drift record (drift.py:1417-1432) has `score_scale = 1`, so its "relative" score is |P_n D| compared with 1e-3. The drift loop's own stop rule is max|eps| < 1e-4·n^-0.6 (drift.py:1040). The plan acknowledges the G51 tail near the bar (worst 9.1e-4 in 200 draws). No wrongful demotion is observed, but the margin is thin.

Fix: none required. Keep the plan's acknowledgement in the docs' limits text.

### 6. Note: no try/except around the check

The point precedent `score_verdict_support` (tmle.py:1081-1125) swallows errors from the check. `_with_score_verdict` does not. In this fix that is arguably better, because the inputs are already fitted objects and a failure there is a real bug. The 15-module sweep raised nothing.

Fix: none. If a fault-tolerant label is wanted, mirror the point path.

### 7. Note: verified correct

- **Predicate.** `_unsolved_row` uses `rule_ratio > 1` when one is present, matching the point `score_check` (validation/score.py:666-670). Otherwise it uses |relative| > tol.
- **`rule_ratio` sources.** Every source attribute exists: Fluctuation (iterative.py:322 and 515, one_step.py:337) and HazardFit (hazard.py:1262).
- **Sources without `rule_ratio`.** The backward-pass HazardFit and the drift record lack the attribute. Both refuse declared rules (hazard_backward.py:235, drift.py:1808), so the `getattr` fallback is safe.
- **Placement.** `_with_score_verdict` runs once, at the only fit that has a classification, before:
  - replicate stamping and the median;
  - the refit and jackknife;
  - bands;
  - `_attach_bootstrap`;
  - `record_fit`.

  Replicates built with `_record_support=False` get classification None and return early, so there is no recursion and no double application. `with_score_condition` replaces any earlier score sentence. The band test confirms that the sentence appears once.
- **Restamping.** Restamping equals natural stamping under a forced verdict for plain, policy, repeats, cross-fit, bootstrap and isotonic fits, bands included.
- **No wrongful demotion.** The G55 L4 scaled_var fit stays supported, with a `noratio` mutation control that flips it. The default q03 fit stays supported. The node-bound, separable-law, hazard MSM and longitudinal MSM modules all pass.
- **Mutations caught:** components, repeats, converged, noratio and firstdraw.
- **Tiers.** The tiers.py entry (EVERY_WITH_STUDY_IMPORTS) is correct, because the test imports `tests.studies._option_stopping_laws`.
- **Allow-lists.** The diff edits no allow-lists or shared tests.

### 8. Note: docs impact

Review-1 asked for the G51 and separable-effects limit texts to be re-checked. I found no evidence of a `python -m tests.docs_impact --worktree` run or of waivers.

Fix: run docs_impact before the PR, and fix or waive each listed page.

## Verdict

**Approve after fixes.** There are no blockers or majors. The scientific core is correct and well placed: the predicate, the `rule_ratio` plumbing, and a single restamp that matches natural stamping. Fix findings 1-3 (doc and docstring accuracy, the narrowing note, and the MSM, policy and unprojected witnesses) before merge. Findings 4-8 are optional or procedural.
