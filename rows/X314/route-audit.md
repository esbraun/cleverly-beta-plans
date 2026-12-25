Needs another review before release. 2 blockers, 0 majors, 0 minors.

# X314 shared route audit

Static review of [the route requirement](targeting-repair.md) at
`codex/x314-treatment` @ `f9261d876a1`, against solver `613d6582743` and
integrated main `86918701afb`. Paths below start under `src/cleverly/`
at the treatment head. No runs, replays or study verdict changes under the hold.
These are inherited failed-step paths. The new dispatch did not introduce them.
Neither finding establishes that the selected S traces recur on a different law.

## Verified, no finding

* `estimators/_treatment_policy.py:50–65`, `estimators/drtmle.py:1122–1222`
  and `estimators/targeting.py:2184–2247` select the new policy only on
  complete discrete Q-guarded data. Empty guard returns before reductions.
  Complete g-only retains its fixed mechanism. Composite still uses its
  own product bounds and independent columns even at two arms. The five
  regressions take the separate missing-outcome loop. Partial guards there
  remain refused. Plain and incremental have no new treatment policy.
* Relative to the solver base, no unintended equation switch found in
  the legacy branches. With no policy, reduced denominators still use
  the supplied bounds (`fluctuation/reduced.py:150–163,252–300`), raw
  preservation is off, the original companion batching remains, and the
  extra root qualifier is absent (`fluctuation/mechanism.py:766–870`).
  Incremental uses the unbounded tilt and its own density ratio. Neither
  ordinary treatment truncation on fixed g nor gr1 clipping identifies
  a bounded treatment solve. This is a source comparison, not empirical
  equivalence. Against integrated main, the earlier objective and bounded
  root recovery changes also reach legacy reductions. Retain their
  separate [evidence review](targeting-evidence.md).

## B1. Active bounds can make a required equation impossible and the fit still advances

Take binary treatment with equal arm sizes, unit weights, no strata, pooled
targeting, binary outcomes, both guards, univariate reductions and default
`update_order="drtmle"`. Use constant primary predictions Q, treatment and
observation all .5, and intercept mean regressions for residuals. Set
`g_bounds=(.25,.75)` and `nuisance_bound=.25`. Replicate balanced blocks
so each training set has both outcome values. In each arm three quarters
of observed outcomes equal one. No zero support or extreme offsets are needed.

* With observational treatment and only outcome missingness, observe 1/16
  within each arm. The composite arm has frequency 1/32 among all rows.
  Entry is .25 and the floor is .0625 (`estimators/composite.py:202–229`).
  Initial qr is .25 from the observed arm residuals. The prime does not
  refit qr before the first mechanism solve. Thus the arm column is
  .25/.25 = 1 and the mean score is at most 1/32 − 1/16, bounded away
  from zero for **every** allowed coefficient. The binary complement
  argument does not apply. `fluctuation/mechanism.py:880–953` aggregates
  the failed arms. `estimators/targeting.py:1912–1949,2366–2384,2511–2525`
  takes their propensity into the next refit. The other order and closing
  likewise lack a veto at 2503–2510 and 3613–3648.
* With declared .5 treatment and randomized missing-outcome targeting,
  observe 1/8 within each arm. Initial e is .25
  (`estimators/reduced.py:391–449`). The observation solve uses this
  reduction before refitting, hence z = .25/(.5 × .5) = 1. On each arm
  the conditional score is at most 1/8 − 1/4. The failure survives arm
  aggregation but its predictions enter the treatment design and refit
  (`estimators/targeting.py:2949–2983,3327–3374`). The adjacent bounded
  treatment return is also consumed unchecked. Final records at 3154–3206
  retain last-step failures, with no immutable record of earlier ones.

These examples prove failed-step consumption, without requiring a particular
optimizer fallback, a later clean exit or an assumed likelihood loss. They
do not demonstrate a successful but descending bounded root on these routes.

**Repair in X314.** Review separate composite and five-regression transactions.
Check each required outcome and arm solve before using its arrays, including
closing. Stop the joint update at the first failure, keep the previous state
and cause, and withhold dependent results. Include individual clipped and
cumulative movement checks justified for the actual product, treatment and
observation laws. Do not impose the complete-data complement or free tilt.
Pin both no-root cases, successful active-bound controls and forced failures
followed by apparently small restated scores.

## B2. An exhausted outcome solve can disappear in the next round

Use a complete balanced binary sample with g estimated at .5, constant Q
predictions .5, observed means .5 and .75, and the ordinary two arm means.
Use iterative logistic targeting, relative tolerance 1e-10, unweighted
covariate form, `step_search=True`, `step_bound=.35`, `max_iter=1`.
Only the second score is nonzero and its covariate on that arm is 2.
The first step can move its logit by at most .7, short of log(3).
The returned probability is about .668 and the solve reports failure
(`fluctuation/_score.py:301–339`, `fluctuation/iterative.py:1090–1145,1236–1302`).
The next call can cover the remaining logit gap.

* With g-only and constant mean reduced learners, gr1 is .5 and gr2 is
  zero on balanced training sets. The failed prime passes straight through
  `estimators/_treatment_transaction.py:170–175`. Its predictions feed
  the refit and subsequent solves (`estimators/targeting.py:2404–2445,
  2519–2571`). The next ordinary solve can succeed and replace the failed
  one. An initial warning is not a persistent failure record.
* For incremental targeting take a single identity tilt, estimated g,
  both outcome means .75 and `step_bound=.7`. The outcome column is
  one and equal arm predictions make the mechanism column zero
  (`fluctuation/submodel.py:733–791`). The same failed first solve
  feeds the mechanism and next outcome solve. The second can reach .75.
  `estimators/targeting.py:1181–1245` returns the latest pair. It also
  retilts before inspecting mechanism failure.
* Plain TMLE and empty guard use the ordinary path
  (`estimators/drtmle.py:1170–1190`, `estimators/tmle.py:10930–10949`).
  The original capped example feeds the failed endpoint into estimation.
  Here the failure remains visible. There is no second solve erasing it,
  no new bounded treatment update and no claim that the diagnostic is
  silently cleared. Fold assembly also reads predictions at 10714–10735.

**Repair in X314.** Review the public failure contract separately for a
single reported nonconvergence and for failed intermediate updates. Protect
g-only, composite, missing and incremental consumers before further fitting,
carrying, projection or retitling the result as converged. Pin the bounded
examples and a zero-score failed return, check that subsequent calls do
not occur, and test plain and empty-guard failure visibility and inferential
eligibility together. Preserve existing refusals and successful equations.
Re-audit registrations, refits and sweeps touched by any changed eligibility
before release. Neither finding alone justifies a blanket rerun.

## Response

| Finding | Decision | Plan section |
| --- | --- | --- |
| B1 | Adopted, including explicit in-sample configuration for both witnesses | §3 [missing data](missing-safety.md), §4 tests and §5 exposure |
| B2 | Adopted for coupled solves, with visible diagnostic retention for documented single solves | §3 [outcome paths](legacy-safety.md), §§4–6 |
| Related AdaptiveIPTW check under §1 | Adopted after confirming a failed bounded arm can reach a refit | §3 [key dependencies](adaptive-safety.md), §§4–6 |
