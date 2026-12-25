---
priority: S3
title: [Calibrate the arm risks that no study scored](scope.md)
status: Visit-five evidence corrected while awaiting G14 recovery capacity on `codex/x316-risks` @ 6c0303eb869.
owner: Codex X316
next: Preserve G14 V at 8f693ae556ce under assignment 8e279133f6bf. Await X329 before shared G51 limits, then repeat claims review.
---

## Log

- 2026-12-22: opened from X221 (plan section 9) after cleverly-tmle PR #1264 merged at `2d05ab21`.
- 2026-12-24 UTC: Codex X316 claimed the row for planning from plans 801776f56d24.
- 2026-12-24: Verified claim #2372 at fd3a9e34793d. Planning against cleverly-tmle b8da26d12e79. No study launched.
- 2026-12-24: X316 (`codex/x316-risks` @ b8da26d12e79) will add measured targets in `_support_rows.py`. X237 #1303 @ f2bc91d981e4, X310 @ feec0717c49 and X313 @ 03b22e46480 may land ahead of X316. First ready lands first. X316 takes earlier merges before its PR and checks width, fold and exemption changes. No hold requested.
- 2026-12-24: X315 and X316 (planning from b8da26d12e79) may share _support_rows.py. First ready lands first. X316 takes earlier merges before its PR and checks calibration changes against its gates.
- 2026-12-23: X314 (planning at b8da26d12e79) and X316 (`codex/x316-risks` @ b8da26d12e79) may share study registration and evidence pages. First ready lands first within existing dependencies. X314 takes prior merges and rechecks the DR-TMLE diagnostic before its PR. No hold requested.
- 2026-12-24: X317 (`codex/x317-targets` @ b8da26d12e79) covers G42 targets. First ready lands first subject to existing dependencies. X317 takes earlier merges and checks shared support labels, inventory and tutorial output before PR.
- 2026-12-24: [Implementation, shared ordering and smoke handoffs](progress.md#earlier-handoffs) through #2504, including the resolved [early fits](early-fit.md).
- 2026-12-24: Eric asked for an independent review of this row's plan now, and of its change before the cleverly-tmle PR merges, by a session from outside the row. Running pilots go on. Before a registered run starts, read `independent-plan-review.md` here. When the change is ready, set the status to "waiting for independent review" with the commit, and merge only once a clean one is in this folder.
- 2026-12-24: [Independent review of plan rev 2](independent-plan-review.md) has no blocker, so the row goes on. Fix findings 1, 3 and 4 before the joint sizing or any certification, and finding 2 before any G51 run.
- 2026-12-24: X326 #1310 (claude/project-thread-r5yci1 @ cc6681e850d2) lands before X316 (codex/x316-risks @ 4332c5dfc772) on tests/tiers.py. X316 preserves both sets of tests after merge. No action for X326.
- 2026-12-24: Independent plan review permits G14. Resolve all findings before their gates and request independent review before library merge. Brief 0ba4d7535a59 and repeat dda4699ebe21 replace the earlier operator pin with this handoff merge to use the current launcher. Use only a private settings copy limiting spend to USD 50. No G51 run. Library `codex/x316-risks` @ 4332c5dfc772.
- 2026-12-24: Smoke c launched from f8ac60a9fa6d after a fresh USD 50 preview with USD 20.11 left afterward. One Spot worker, two hours maximum. Infrastructure #1312 goes first on tests/docs_map.py. Plan revision work on codex/x316-revision from f8ac60a9fa6d. Library `codex/x316-risks` @ 4332c5dfc772.
- 2026-12-24: Plan rev 3 on codex/x316-revision @ 08a5a8c4146f addresses the six independent findings. Repeat review pending. G51 remains held. The already assigned G14 audit on codex/x316-risks @ 4332c5dfc772 retains its design and decision boundary.
- 2026-12-24: Smoke evidence 6719a962452d independently checked at 1681582cf73a. Both IDs lost support at visit 3, no other label changes. VM removed after 0.21 hours. Readout 0e6d36660963 and census brief 1586ad9674a0 await full run clearance. Library `codex/x316-risks` @ 4332c5dfc772.
- 2026-12-24: Plan rev 4 on codex/x316-revreview @ 3e6a9e5f4f6c adds required Wave A hazard evidence after rev 3 reviews. No change to the pending G14 census on codex/x316-risks @ 4332c5dfc772. Repeat review next.
- 2026-12-24: Census remediation 2a67144d4d2e passed repeat review bb4c65f60e69. Assign one Sol runner for 1600 fixed draws per side. Three hours maximum, USD 0.39 plus extras. No G51 or registration. Library `codex/x316-risks` @ 4332c5dfc772.
- 2026-12-24: Rev 4 repeat 8b0bd6a636de cleared all three findings. Census operator preparing at 2d8aef39508e. Waiting for main 78735a9e3f8 after X317 #1311. No launch yet. Library `codex/x316-risks` @ 4332c5dfc772.
- 2026-12-24: Main 78735a9e3f8 passed. Infrastructure #1312 landed, X326 #1310 remains first on tiers. Preflight passed, USD 19.96 left after preview, no reservation. Three slots occupied. Library `codex/x316-risks` @ 4332c5dfc772.
- 2026-12-24: X329 #1315 (claude/project-thread-eez8b3 @ 8edc2e2b2456) goes first on _support_rows.py. Take that merge before touching shared support again. Main eccc61e254d passed. Two slots occupied at last check. Library `codex/x316-risks` @ 4332c5dfc772.
- 2026-12-24: Launched census a via the reviewed launcher from 2d8aef39508e. USD 18.40 left in the capped preview. Main eccc61e254d green. X329 order merged #2648. No new study or label permission. Library `codex/x316-risks` @ 4332c5dfc772.
- 2026-12-24: Preserved 79 base captures and six headers at ffb443b058e9. ID 44 historical rejection differs from current with identical estimate and SE. Diagnosis c3c5414b0938 and response 106f421c35c6. Worker and disk removed, no head or reduction. Library `codex/x316-risks` @ 4332c5dfc772.
- 2026-12-24: Confidence plan repeat ac358c5f1489 passed at 99e32db353da. Retain ffb443b058e9 and 6719a962452d, no repeat of captured IDs. Both repos checked, #2648 order holds. Library `codex/x316-risks` @ 4332c5dfc772.
- 2026-12-24: Verifier repeat aad5a48bf6ca and operations repeat b1be5da50af3 clean after corrections to canonical bytes, worker admission and receipt handling. Brief 3c06584cf897 requires 45 fixture checks before continuing. Pinned owners unchanged. Library `codex/x316-risks` @ 8f693ae556ce.
- 2026-12-24: Study design repeat 8e260bc0ff63 passed on 3f74a7e3eb2e. Assign one Sol runner to continue from ffb443b058e9 with V and both original owners. Four hours maximum. No replacement draws, no G51. Library `codex/x316-risks` @ 8f693ae556ce.
- 2026-12-24: Three slots in use. Main e3862e42889 CI pending. No reservation. Rev 4 cleared at 8b0bd6a636de. Request the G51 scope decision under g51-revision.md. No G51 runs. Library `codex/x316-risks` @ 8f693ae556ce.
- 2026-12-24: Visit-five audit e8d554df93df and review d30c68e67b59 supported a limited historical reading. Corrected the 16000-unit standardization and paired mean description per b15f1f8183cb. Public limits await X329. Three slots busy. Library `codex/x316-risks` @ 6c0303eb869.
