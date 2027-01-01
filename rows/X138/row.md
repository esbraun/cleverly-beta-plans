---
order: 119
title: Built-in learner kernels and default-stack cost at wide p (scaling review 2026-12-03)
status: waiting for independent review of plan rev 7.3 section 12, the Google brief and the launcher change (part A, calibration phase); part A plan `rows/X138/plan-a1-rev7.md` (cost of the default library stated before the fit; closes X163-F10); part B (kernels) after
owner: thread "Calibrate the cost model [X138]"
next: after the review, calibration attempt 4 on Google (`rows/X138/brief-calibrate-google.md`); then the fit and the COSTS PR; handoff `rows/X138/progress.md`
fix: 9f | X163-F10 | major: LTMLE with its default learners does not finish in 5 h at 100k x 100, and nothing states the cost before the fit ([finding](../../external-review/library-audit-2026-12-06/findings/X163-F10.md)). Owner: X138 | cost statement before the fit naming a cheaper option (or a cheaper validated default), longitudinal guide cost note, merged | none
scaling: S3 | X138 Built-in learner kernels and default-stack cost | GLM Gram-Schmidt and alias checks, screener, L1 path, candidate-major SuperLearner gathers, no cost gate; default forests about 900-1,700 CPU-h | the learners every route calls
---

## Log

- 2026-12-27: claimed for the calibration phase; cleverly-tmle #1098 is on main with COSTS empty.
- 2027-01-01: Eric moved studies to Google and approved the usage; the calibration runs there instead of on the laptop.
