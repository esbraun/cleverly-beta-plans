# Fix-17 implementation review

Reviewed 2026-11-18: `git -C /home/user/f17 diff origin/main` (fe4751c9; `cox.py`,
`test_continuous_survival.py`) against plan rev 2 and `plan-review.md`. Scripts:
`/tmp/claude-0/-home-user/33ce13a7-f34e-5a01-88d3-c7df1b6fc29b/scratchpad/` (`bitwise.py` runs main's
`cox.py` and the new one side by side; `lp.py` checks separation exactly with a linear program; `e2.py`,
`e5.py` are exp2/exp5 against the real code; `d1-d3.py` cover single cases).

**Verdict: FIX.** No blockers in the core loop. It is bitwise neutral where it must be, and every
`monotone_likelihood_` flag on unpenalized data that I checked is real separation. Before merge, fix
majors 1 to 3. Minor 4 to 9 are cheap.

## What holds

- **Plan rev 2 vs the plan review.** All ten findings are adopted, and the table in section 9 is
  accurate. Finding 6 asked for an engine test of the censoring model too. Rev 2 tests the cause
  only (minor 7).
- **Code vs rev 2.** Unresolved trials (above the bound, not evaluated, or non-finite) are halved
  like a fall. Rule (a): no convergence, last full step unresolved, reach > `_ETA_MAX/2`. Rule (b):
  coxph test with `pinv`, on the standardized scale, naming columns at >= 0.1 x the largest step.
  The (a) naming rule is >= half the largest |beta|. Every other non-converged fit gets the generic
  warning. The nan exit, the stuck-at-zero case and non-finite X (nan `reach`) stay generic.
- **Bitwise identity.** Over 1,719 fits, main and new were compared byte for byte on `coef`,
  baseline jumps and `converged_`. The fits: lognormal sigma 1.5/2.5/3.5, Cauchy with ties,
  near-collinear (1e-7) with a constant column, a no-event arm, perfect ordering, a rare binary
  with ties and a 1e6-scale column. n in {6, 10, 25, 80, 400, 1500}, all three term sets, penalty
  {0, 0.1, 1}. Result: **0 violations** among the 1,632 fits where main never evaluated `+inf` and
  never accepted a trial above the bound. All 87 other fits change, as designed.
- **False positives on regular data.** None in 800 exp5-style fits or in 160 heavy-tailed fits
  (`e2.py`, sigma <= 3.5, n 400/2000, `main`/`interaction`). All 44 exp5 flags are confirmed
  separable by the LP, and so are the n=6/10 lognormal and collinear flags I sampled.
- **Tests.** 51 pass in 50 s. The `+inf` injection, perfect ordering, no-event arm and engine
  tests fail on main. The no-event test's `_INF_EPS = inf` control and the heavy-tailed
  witness's `_ETA_MAX = inf` liveness check work. No digests: only tolerances, inequalities, and
  bitwise comparisons between two runs in the same process. Ruff check and format are clean. mypy
  reports nothing in `cox.py` or the new test lines (the file's other errors are pre-existing,
  line 849 onward).
- **Other callers.** Neither `engine.py` nor `select_hazard` reads `converged_` or the warning text.
  No test or doc outside these two files greps the old text. In `pyproject`,
  `error::RuntimeWarning` now trips less often, because the new loop never evaluates an
  underflowing trial. The 12 other survival, plotting and doc-example test files that fit Cox
  models (`test_documentation_api.py` included) pass: 818 passed in 203 s.

## Findings

1. **major: a regular maximum just beyond the bound is now pinned, flagged as separated, and moved.**
   Data: `bitwise.py`, lognormal sigma 3.5, n=400, `interaction`, seeds 2 and 3 (the X has one extra
   N(0,1) column). Main converges silently to the true MLE (|g| 3e-11, eta in [-1.7, 290.7] and
   [-1.4, 296.2], finite hazards). The new code returns `converged_=False` and
   `monotone_likelihood_=True`, with log-lik 0.03 lower, and warns that "the coefficients ... may be
   infinite". That warning is false. Rev 2 accepted this cost (finding 3) as rare, but it hit 2 of
   4 seeds in that cell. Its label also misleads. **Fix (preferred):** resolve on the range,
   `np.ptp(eta) <= 2 * _ETA_MAX`, and pin on `ptp > _ETA_MAX`. Zs is centred, so mean eta = 0 and
   min <= 0 <= max, and every 3.1 guarantee survives with ptp <= 567.8:
   - shifted risks >= e^-567.8, which is normal;
   - unshifted risks <= e^567.8;
   - jumps are in [1/(n e^567.8), e^567.8];
   - a fitting row's Lambda <= n e^567.8.
   The identity set only grows, because `+inf` needs ptp of about 745. With a 2x bound both cases
   converge unflagged (`d3.py`), and the perfect-ordering counterfactual copies stay finite (max
   1.5e234). Re-run the counterfactual and engine tests after the change. **Fallback:** keep the
   bound, but reword rule (a)'s warning and Notes to "the fit reached the edge of the resolved range:
   either the coefficients may be infinite, or an outlying covariate puts the maximum beyond it". Add
   this case as a test.
2. **major: the Notes paragraph is statistically wrong in one claim and overclaims in another.**
   (a) "the partial likelihood rises without bound along one direction" is false. Each Breslow factor
   is <= 1, so log PL <= 0. Under separation it rises monotonically to a finite supremum that is not
   attained. Write "keeps rising toward a finite limit along one direction, so no maximum is
   attained". (b) "Either way it sets `monotone_likelihood_`" is too strong. coxph's test is a
   heuristic. `lp.py` found 3 LP-separable n=30 `interaction` fits (coefficients of about +-3e4) that
   converge unflagged, as R would miss them. A separated fit whose final step is resolved also gets
   only the generic warning. Write "usually" and name the miss. (c) The `_ETA_MAX` comment says
   "Only coefficients running to a monotone-likelihood boundary reach it". Regular heavy-tailed
   trials reach it (that is the reason for 3.2), and so do regular maxima (finding 1). Reword the
   comment to match.
3. **major: the overlap with X106 K8 is more than one line.** On `origin/claude/x106-part-k8`
   (e6ada608), the second branch to merge must:
   - change the trial line to `_loglik(trial, ...)`;
   - repoint this diff's trial injections (nan, `+inf`, and the heavy-tailed `recording`) from
     `cox._loglik_parts` to `cox._loglik`, since otherwise they intercept only iterates and the
     `+inf` test passes vacuously or breaks;
   - change `test_cox_blocks.py:180`, which asserts the old text "monotone-likelihood boundary";
   - fix `test_cox_blocks.py:182` (the `boundary` case), which asserts
     `len(fitted_warnings) < len(reference_warnings)` and becomes 0 < 0, because the bounded loop
     never builds an underflowing trial;
   - rewrite the comment on `_separated` ("a +inf likelihood is accepted").
   **Fix:** list these in the PR and tell the K8 thread. Then run `test_cox_blocks.py` after the
   rebase, as `progress.md` item 3 already plans.
4. **minor: a penalized fit is labelled "monotone".** On perfect ordering, n=1500, `penalty=0.1`, the
   penalized maximum lies beyond the bound. The fit warns "has a monotone partial likelihood ... A
   ridge penalty ... has a finite maximum". When `self.penalty > 0`, say instead that the penalized
   maximum lies beyond the resolved range and suggest a larger penalty.
5. **minor: `monotone_likelihood_` and `converged_` appear only inside Notes.** The class has no
   Attributes section, so nothing documents the fitted attributes in numpydoc. Rev 2 section 5 says
   "documented where fitted attributes are". Either accept that state and say so, or add both
   attributes to an `Attributes` section (`name : bool` with a description). Neither is a property,
   so a description is allowed.
6. **minor: the heavy-tailed test turns off the liveness filters twice.**
   `warnings.simplefilter("ignore")` followed by `simplefilter("ignore", RuntimeWarning)` is
   redundant. Keep only the second, plus `ConvergenceWarning`. The test also restores
   `_loglik_parts` and then patches it again, so the restore can be dropped.
7. **minor: the censoring model's engine path is untested.** Plan-review finding 6 asked for it.
   Either add the censoring twin of
   `test_a_cause_without_events_in_one_arm_still_gives_finite_estimates`, or record in the plan that
   it is dropped and why.
8. **minor: the provenance line is still to come.** The impact measurement is still running in
   cleverly-tmle, and `tests/canonical/provenance-revisions.md` has no Fix-17 entry yet. If finding 1
   is adopted, the criterion becomes "no `+inf` trial and no accepted trial with ptp >
   2 * `_ETA_MAX`", so record the largest ptp as well as the largest |eta|.
9. **minor: warning volume.** A separated cause inside `select_hazard` warns once per member, fold
   and refit. If `_warn` does not deduplicate, check that the engine test's output stays readable.
   This is a judgement call, not a correctness issue.
