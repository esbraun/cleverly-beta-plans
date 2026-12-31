---
priority: S3
title: [Calibrate the arm risks that no study scored](scope.md)
status: G14 change [reviewed](independent-review.md) at library `codex/x316-g14` @ 7a7542d6ce9e, no fault in it, but the branch must not be merged as it is
owner: Codex X316
next: the G14 change is merged (cleverly-tmle #1341, X354) and minor findings 2 to 4 are closed; here, bring `progress.md` up to date (finding 5)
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
- 2026-12-24: [Plan revisions, smoke acceptance and historical census handoffs](progress.md#census-handoffs) through #2658. Preserve the ID 44 record and all 79 captures at ffb443b058e9.
- 2026-12-24: Study design repeat 8e260bc0ff63 passed on 3f74a7e3eb2e. Assign one Sol runner to continue from ffb443b058e9 with V and both original owners. Four hours maximum. No replacement draws, no G51. Library `codex/x316-risks` @ 8f693ae556ce.
- 2026-12-24: Three slots in use. Main e3862e42889 CI pending. No reservation. Rev 4 cleared at 8b0bd6a636de. Request the G51 scope decision under g51-revision.md. No G51 runs. Library `codex/x316-risks` @ 8f693ae556ce.
- 2026-12-24: Visit-five audit e8d554df93df and review d30c68e67b59 supported a limited historical reading. Corrected the 16000-unit standardization and paired mean description per b15f1f8183cb. Public limits await X329. Three slots busy. Library `codex/x316-risks` @ 6c0303eb869.
- 2026-12-24: Integrated X329 main 102bf605ec2 via 1048d864bf3. G51 limits and pin tests e65c0d051e95 passed independent repeat d4b241403f33 without a label change. All 85 inherited files reconciled against storage. No active VM. Library `codex/x316-risks` @ 42b6aabcc3b.
- 2026-12-24: X54 #1318 d378e9b13337, X137 #1319 4951a706ff27, X313 #1317 21a9e1e6db04 and X319 #1316 91e82a0d1f24 all precede X316 on shared support, tiers, docs and mapping. Integrate each before PR. Main 102bf605ec2 passed. Library `codex/x316-risks` @ 42b6aabcc3b.
- 2026-12-24: Census b assigned at 8e279133f6bf, V 8f693ae556ce. All 45 VM checks passed. Receipt zero de1c66175aaa on codex/x316-width-census-ckpt confirms inherited captures. No G51 or registration.
- 2026-12-24: The first and second G14 base checkpoints dbd99ec2d5c0 and ecb861b1e381 preserve all 1600 IDs. Head headers at a5390430f096 on codex/x316-width-census-ckpt. No registration.
- 2026-12-24: Verified G14 report dd68127d496a. Both passes failed only deployed retention, 0 of 1600 against 1592 required. Reviews b57d5570aa37 and 64ef00eb0950 support the stop. Decision record dad0f4812ce0. VMs and disks removed. Library `codex/x316-risks` @ 42b6aabcc3b.
- 2026-12-27: **Eric's decisions** (two decision cards), recorded in [g14-decision.md](g14-decision.md#erics-answers-2026-12-27). G14: allow the exception, only for arm 2 against arm 0, either direction, at visit 3. G51: allow a new label at visits 1 to 4 as measured only. Estimated-mechanism levels stay held, and no run starts from this. The hold stays until the review of the G14 change.
- 2026-12-27: [G14 scope amendment](g14-amendment.md) ready for independent review. Rechecked the 1,600 recorded fits against the study. Frozen deployment keeps zero and the proposal keeps 1,592. Baseline and hold unchanged.
- 2026-12-27: [Fresh independent review](g14-review.md) of the [G14 amendment](g14-amendment.md): 0 blockers, 2 majors, 4 minors. It clears exactly this change for implementation once findings 1 and 2 are corrected as the review writes them. The rest of the hold stays.
- 2026-12-27: Corrected all six review findings and implemented the G14 exception at library 7a7542d6ce9e. Only the full width derivation joins the census. Partial counts stay local to their input. The finished change awaits independent review under the existing hold.
- 2026-12-28: [Independent review of the finished G14 change](independent-review.md) at library 7a7542d6ce9e: 1 blocker, 0 majors, 4 minors. The change does exactly what was allowed and regains 1,592 of 1,600 labels. The blocker is the branch, which carries 63 earlier commits. The hold stays.
- 2026-12-28: the approved G14 change moved to its own row, X354, so that it can merge while this row's hold stays.
- 2026-12-28: cleverly-tmle #1341 merged the G14 exception and closed X354. Eight of the 1,600 recorded fits stay experimental.
- 2026-12-31: closed by the owner's choice of [cautions](../../guide/cautions.md). It measured cells to bring a label back. The hold ends with the row: `codex/x316-g14` is not merged and must not be, since its earlier commits have no review.
