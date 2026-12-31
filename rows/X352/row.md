---
priority: S1
title: [Repair the ratio of two policies that differ on few rows](scope.md)
status: built, waiting for independent review; statistical
owner: local builds (build), cleverly-tmle branch codex/x352
next: the independent review of the build on codex/x352 at eee5c462 with its three open questions, then the refits and the study, then the pull request
hold: no study run, pull request or merge before the independent review of the build
---

## Log

- 2026-12-28: X352 opened.
- 2026-12-28: ranked S2 and claimed for the plan. In a first pass of package fits the interval misses at .77 to .83 in the worst laws, but every ratio of two policies reads `experimental`, so no wrong interval is shown as `supported`. The ratios that do read `supported` compare two static arms, which this fault does not reach.
- 2026-12-28: ranked again, now S1. The first rank was wrong: the indirect effect of a mediation fit is a ratio of two means that share every treated row, and with a mediator-outcome confounder it reads `supported`. Its interval covers .753 at 2,000 rows with a risk near .01 (evidence/mediation.txt).
- 2026-12-28: plan rev 1 written, against X334's plan rev 6.
- 2026-12-28: [plan review](plan-review.md) of rev 1: 0 blockers, 4 majors, 6 minors. All adopted in rev 2, which adds `paf`, a second `supported` route.
- 2026-12-28: plan rev 3 follows X334's plan rev 7 and takes over `par` and the indirect mediation effect as a difference from X334. Finding for a new row: the ratio and difference of two static arms where few rows of one stratum decide (evidence/static_sparse.txt).
- 2026-12-28: [second review](plan-review-2.md), of rev 3: 0 blockers, 4 majors, 5 minors. All adopted in rev 4, which takes in the effects of incremental mediation, a third `supported` route.
- 2026-12-28: [third review](plan-review-3.md), of rev 4: implement, 1 minor on wording, fixed in rev 5. Waiting for the independent challenge.
- 2026-12-28: plan rev 6 to 8, their reviews and the first independent challenge: details in [progress.md](progress.md).
- 2026-12-30: [check of the independent challenge](independent-plan-review-check.md): 3 blockers, 5 majors and 2 minors, all confirmed. One blocker was closed by rev 8, two were open. The session that wrote the plan ran the report's scripts, as the current process asks. Plan rev 9 answers all ten. It follows X334's final plan rev 19 and runs the longitudinal, separable and attributable fits on the records of its build. The gap of the separable plans is closed with a search, package fits and a study cell. New finding: a repeated fit of `paf` reads `supported` and covers .878 at a law with a hidden side (evidence/paf_median.txt), .801 among its `supported` fits. This row repairs it, and it is evidence for X384.
- 2026-12-30: finding for a new row: the risk ratio of two static arms with a risk of .9 or more and few rows without the outcome covers down to .889 (evidence/static_arms.txt). All 150 package fits of one such law read `experimental`. Corrected later that day: those fits were in sample. With cross-fitting such fits read `supported` and cover down to .915. The row is X395.
- 2026-12-30: the [second and last independent round](independent-plan-review-repeat.md) on rev 9: 2 blockers, 4 majors. The [check](independent-plan-review-repeat-check.md) confirms all six. One blocker is wording. The other is real: with missing outcomes the added part of `par` and `paf` is formed from the wrong residual, and `supported` fits cover .893 today and .997 with the repair. Hold set. Who writes rev 10 is open.
- 2026-12-30: plan rev 10, limited to the six findings of the second round. The added part of `par` and `paf` with missing outcomes takes two residuals and keeps the treatment chance apart from the chance to be observed (`observed_mean` in evidence/ratio_hidden.py). The tilted bounds are measured and take the same groups with one more factor. The tilted `par`, which reads `targeted`, covers .856 to .885 today at a law with a rare treatment and .994 to .996 with the rule (evidence/paf_tilt.txt). New study cell `paf_missing`, with its gates and controls declared. The hold stays until a fresh read closes the two blockers.
- 2026-12-30: the [closing read](independent-plan-read-rev10.md) of rev 10 closes both blockers and finds a new one: with few responders of one outcome value the tilted bounds of `par` and `paf` are too short (.885 to .894 of `targeted` ones). The [check](independent-plan-read-rev10-check.md) confirms it and its mirror. Plan rev 11 withholds those bounds by a condition fixed before the draws; the shown ones cover .950 or more at 15 laws. The exact interval is the new row [X399](https://github.com/esbraun/cleverly-beta-plans/blob/933699c65a17cb9054ff94151423a9930bf87dce/rows/X399/scope.md). One study control and the labels of `paf_missing` are corrected.
- 2026-12-30: the [comparison](independent-plan-compare-rev11.md) of rev 11 finds the table and the rule right, and corrects wording and study rules. Plan rev 12 takes them. The main one: a withheld bound can lower the coverage of a registered tilted study, so its counts are computed again.
- 2026-12-30: rev 12 agrees with the comparison line by line. The review hold is lifted and the plan is final.
- 2026-12-31: X334 is on main (`83bee4ba`), so the hold is lifted. Claimed for the build.
- 2026-12-31: takes in [X399](https://github.com/esbraun/cleverly-beta-plans/blob/933699c65a17cb9054ff94151423a9930bf87dce/rows/X399/scope.md), planned after this build.
- 2026-12-31: [built](build-report.md) as codex/x352 at eee5c462. X334's rule is unchanged since the plan. T1 to T15 pass and 36 mutations fail. Open: how repeated splits combine exact tilted changes, how the registered tilt study scores a withheld row, and whether T12 must reject alike on both scales.
