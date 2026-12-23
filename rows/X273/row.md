---
order: 256
priority: S1
title: Match derivative C-TMLE support to each target
status: S1 EFA-090 fixed in [#1278](https://github.com/esbraun/cleverly-tmle/pull/1278), merge 29ac96dbf481
owner: Codex audit/x273
next: Complete. Main CI passed.
---

## Log

- 2026-12-22 Claimed on audit/x273. Library issue #1268 has a fix in #1271.
- 2026-12-22 Confirmed overbroad C10 labels at bdeda566241. See handoff.
- 2026-12-22 Resolved both major findings and the locator correction. Repeat plan review clean.
- 2026-12-22 Pushed registry, shared test and reader docs. See progress.
- 2026-12-22 Adopted all three findings. Repeat review verified the X302 merge and fixes.
- 2026-12-22 GCP passed all 2,732 targeted checks with main 0ebd1067c77. Opened library #1278.
- 2026-12-22 Resolved the X221 conflict and passed sync review and docs impact.
- 2026-12-22 Merged #1278 at 29ac96dbf481 with green PR checks. C10 covers only the measured differences and completed interval procedure. Verified the merged patch against 24f843ac2b4.
- 2026-12-23 [Main CI](https://github.com/esbraun/cleverly-tmle/actions/runs/51260217034) passed on 29ac96dbf481. All 26 applicable jobs succeeded, including the test verdict. No row jobs remain.
