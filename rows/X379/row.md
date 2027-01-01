---
priority: S3
title: [Fit ParametricMechanism where its Newton steps stall at rounding size](scope.md)
status: build reviewed and clear, pull request open; statistical
owner: local builds (build), cleverly-tmle branch codex/x379
next: a reading of the reviewer's test commit, then the merge on green CI
---

## Log

- 2026-12-29: X379 opened, found by a test of X337 that failed on an older processor.
- 2026-12-29: claimed in batch N.
- 2026-12-29: taken out of batch N. A retry can change a fit that succeeds today: a Super Learner keeps a candidate that it dropped, and a bootstrap keeps a draw ([probe](probes/parents.py), [the plan of batch N](https://github.com/esbraun/cleverly-beta-plans/blob/63bd14e092a4d46af44beb8e0366fd2ab3738ef6/rows/X363/batch-n-plan.md)).
- 2026-12-31: claimed for the plan.
- 2026-12-31: [plan](plan.md) ready. A retry on centred and scaled logits, only after a numerical failure, recovers all 555 and 636 false refusals of 2,400 fits on two processor types; fits that succeed today stay equal bit for bit. Three studies reach the path, none moves.
- 2026-12-31: [independent plan review](independent-plan-review.md): 0 blockers, 1 major, 3 minors. The check on raw coefficients still refuses 15 to 22 percent of ordinary cross-fitted binary fits; a tried repair recovers them. Amend M1 before the build.
- 2026-12-31: [rev 2](plan.md) resolves M1 and all three minors. The [checks](independent-plan-review-check.md) cover both kernels, interval coverage and coefficient readers.
- 2027-01-01: [rev 2 cleared](independent-plan-review-repeat.md), nothing open. The rule on cautions changes no behavior of the build; two sentences on labels changed in the plan.
- 2027-01-01: claimed for the build, from the newest main.
- 2027-01-01: [built](build-report.md) on codex/x379 (050bede0, from ab7b9df6); waits for the independent review. The report names a crash of the multiplier bootstrap (inference/multiplier.py:919) under a forced Haswell kernel, which main has too.
- 2027-01-01: [independent review](independent-review.md) of the build: 0 blockers, 0 majors, 2 minors, both repaired in 05a20728. The crash of the multiplier bootstrap could not be reproduced, and gets no row.
