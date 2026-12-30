---
priority: S2
title: [The alternation of a doubly robust projection is unstable](scope.md)
status: done, cleverly-tmle PR #1372 merged
owner: independent review of the build
next: merge cleverly-tmle PR 1372, then close the row
---

## Log

- 2026-12-28: X359 opened.
- 2026-12-28: claimed for triage and plan.
- 2026-12-28: triage at cleverly-tmle `6c3037aeb`: real, S2, statistical. Intervals that read `supported` cover 0.92 to 0.97 on 2,600 fresh draws. Unsolved fits cover no worse than solved ones, so no withholding rule ships ahead of the repair.
- 2026-12-28: plan rev 1: projections leave the alternation. Build it before X356, whose second cause it removes. X361 opened for arm means.
- 2026-12-28: plan review of rev 1: no blocker, 3 majors, 9 minors. The majors: the study's own first-run check would stop the rerun; an in-sample `Q_r` that follows single rows undercovers and the condition was not stated; four readers would say that equation (10) was solved or refuse the record. All fixed in rev 2.
- 2026-12-28: repeat review of rev 2: no blocker, 1 major (the guard in force did not reach the support key, so every declared projection would have lost `supported`), 4 minors. All fixed in rev 3.
- 2026-12-29: from X313: `few_cluster_point_estimands` leaves `reruns-pending.md` with cleverly-tmle PR 1366 and gets a row in `recorded-before.md`. A change here that moves its `DRTMLE` projections adds its own change to that row, with a paired probe.
- 2026-12-30: independent challenge of plan rev 3 at cleverly-tmle `3447345d2`: 1 blocker, 14 majors, 1 minor, not checked yet. On hold.
- 2026-12-30: check of the challenge: every finding holds at least in part, none is a blocker, 8 majors, all found by the challenge: a term extrapolated to a site without an arm (1), a spline reduction that reads `supported` (6), a reference that a right build fails (9), learner refusals and paths left out of the code plan (11, 12), a control that can pass on a plain TMLE (13), the size (14), a few-cluster rerun that is not due (15).
- 2026-12-30: plan rev 4: with declared probabilities the fit is the ordinary TMLE minus one term of known mean zero, with its regression read only at indices where it was fitted. No second fluctuation.
- 2026-12-30: review of rev 4: no blocker, 1 major (clipping the index still extrapolates inside its range; now the nearest training index), 8 minors. All fixed in rev 4, with every number of 2a run again.
- 2026-12-30: second and last round of the independent review: no blocker. Its check confirmed 2 majors, both found by the review: the few-cluster probe never read the study's bias gate, and the joint solve left the third arm's scores unsolved. Both fixed in rev 5, with 7 minors and a nit. The estimator did not change.
- 2026-12-30: [built](build-report.md) at `fba5e8fa`. Rev 6 settles two things after numbers were seen, for the review to judge: the reference check reads the root mean square of the curve gap, and a fitted column below 1e-12 of its natural size counts as zero. Before the second, rounding noise became directions and four exact-law tests failed.
- 2026-12-30: [review of the finished change](independent-review.md): no blocker, 1 major found by it and fixed at `f35641e0` (the tilt had no solution when estimated probabilities left the bounds), 2 minors. Both choices of rev 6 stand. Branch is now `claude/project-thread-xzw3bv`.
- 2026-12-30: [reading of the fix](https://github.com/esbraun/cleverly-beta-plans/blob/41bde1ea/rows/X359/independent-review-fix.md): accepted, 2 minors on wording, both written in. Limit fits and pilot run: the three-term group keeps 5,600 draws. [Design review](design-review.md): queue as is, all gated cells together 0.955. One pilot draw has a withheld interval and stopped the study; its control now reads the plug-in standard error.
- 2026-12-30: [reading of the study edits](https://github.com/esbraun/cleverly-beta-plans/blob/778c3c1b/rows/X359/independent-review-study.md): 1 blocker (the whole-study probability left out gates), 2 majors, 1 minor, all repaired at cleverly-tmle `8b4df75f`. Every gate counted, the study passes with probability 0.955.
- 2026-12-30: paired few-cluster screen, base `2e70534f` against head `a901e351` (the later fixes do not touch the declared form): 41 of 42 cells pass at the first size. The slope on `equal10_share` at 30 clusters missed the width rule on 200 draws (1.28 against 1.20) and passes on 2,000 (1.10). All 42 stand; no rerun.
- 2026-12-30: declared study passed at cleverly-tmle `8b4df75f`: 25 of 25 gated cells and the primary, no failed fit, 789 s on 4 cores. Declared probabilities: SE ratios 0.995 and 0.994 on the binary law, 0.986, 0.961 and 0.981 with three terms and a continuous outcome; coverage 0.945 to 0.951. Four of 28,000 intervals withheld. The new group licenses `T49.drtmle.known.continuous`. The bias of the intercept under a slow mechanism at 1,000 rows, once hidden by an opposing finite-sample bias, shows with the new fit (-0.47 SD).
- 2026-12-30: X380 reached main during the run. It moves none of 3,900 fits on this study's laws. CI on PR 1372 found that printing the correction check of a declared projection raised an error; fixed at `f723e57d`, with a printed fixture.
- 2026-12-30: last two readings: [the study repairs](independent-review-study-2.md) (1 blocker, 2 majors, 1 minor) and [the printed check and the new row](independent-review-last.md) (3 majors, 4 minors). The run stands. All repaired at cleverly-tmle `2db9771c`; the whole-study probability is 0.932 with every check counted.
- 2026-12-30: [closing check of the repairs](independent-review-last-2.md): 1 blocker, 1 major, 2 minors, the study stands, no further reading asked. Repaired at cleverly-tmle `97247dde`: the study page and the design test say that the figure of about 0.93 leaves out verdicts that must also hold when lost fits count against them (the run lost none); the printed rows say what a total correction is and that the totals go through one joint solve; the row's limits state the Student t threshold and the withholding below three; `joint.txt` is marked as superseded. Hold cleared.
- 2026-12-30: cleverly-tmle PR #1372 merged as `32bbb935`, every CI job green. X356 can be built and X361 planned. X356 keeps a copy of the plan, X361 the scripts it names.
