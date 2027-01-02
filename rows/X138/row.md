---
order: 119
title: Built-in learner kernels and default-stack cost at wide p (scaling review 2026-12-03)
status: in progress (part A: attempt 4 done, 3 of 6 pairs priced, both forests and the linear lasso missed the sealed gate; `rows/X138/calibration-result.md`); closes X163-F10 only once the forests are priced or the statement names a cheaper option; part B (kernels) after
owner: thread "Calibrate the cost model [X138]"
next: run `rows/X138/runner-brief-p02d.md` on Google at pin f0ab4206ab ([review](review-harness.md)); merge cleverly-tmle #1429 after #1431 (prices for 3 of 6 pairs); then fit, freeze and open the new sealed file once; handoff `rows/X138/progress.md`
fix: 9f | X163-F10 | major: LTMLE with its default learners does not finish in 5 h at 100k x 100, and nothing states the cost before the fit ([finding](../../external-review/library-audit-2026-12-06/findings/X163-F10.md)). Owner: X138 | cost statement before the fit naming a cheaper option (or a cheaper validated default), longitudinal guide cost note, merged | none
scaling: S3 | X138 Built-in learner kernels and default-stack cost | GLM Gram-Schmidt and alias checks, screener, L1 path, candidate-major SuperLearner gathers, no cost gate; default forests about 900-1,700 CPU-h | the learners every route calls
---

## Log

- 2026-12-27: claimed for the calibration phase; cleverly-tmle #1098 is on main with COSTS empty.
- 2027-01-01: Eric moved studies to Google and approved the usage; the calibration runs there instead of on the laptop.
- 2027-01-01: the [reading](review-google-run.md) of the Google timing run's brief and launcher: 6 majors, 3 minors, no blocker. Repaired the same day (`launcher-repair.md`).
- 2027-01-02: attempt 4 complete; sealed gate opened once: boosting (both tasks) and lasso classification pass, both forests and lasso regression miss on one design each ([result](calibration-result.md)).
- 2027-01-02: the [reading](review-plan-a2.md) of the amendment `plan-a2.md` for the forests and the linear lasso: 2 majors, 4 minors, no blocker; waits for the amended text.
- 2027-01-02: the amended plan is clear at rev 2 ([second reading](review-plan-a2.md)). The library change has one open repair ([review](review-costs.md)).
- 2027-01-02: the library change is clear and open as cleverly-tmle #1429. The [reading](review-harness.md) of the second run's programs found 3 majors, all fixed.
