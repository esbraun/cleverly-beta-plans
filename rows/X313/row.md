---
order: 298
priority: S3
title: [Soften the df hold at the arm count floor](scope.md)
status: done, merged in cleverly-tmle #1317 and #1366
owner: Claude thread "Implement narrower few-cluster intervals [X313]"
next: nothing
---

## Log

- 2026-12-22: opened from X151-F18 step 7, with Eric's exception for 0.2.12.
- 2026-12-23: took over the held rerun of `few_cluster_point_estimands` from X151 (`rerun-fcpe/`). Its ledger owner in cleverly-tmle is `X313-few-cluster-width`.
- 2026-12-23: Claimed for the plan phase.
- 2026-12-23: Plan phase finished after four reviews (rev 5). Released for the implementation phase.
- 2026-12-23: Claimed for the implementation phase.
- 2026-12-24: The rule is implemented and reviewed on `claude/project-thread-751ciw`. The study of plan 5.1 is sized, passed two design reviews and is queued.
- 2026-12-23 X299 and X313 share estimators/base.py in separate methods. Target X299 first while X313 studies run. The later branch takes the first merge before opening its PR and verifies both edits.
- 2026-12-23: X301 and X313 (`claude/project-thread-751ciw` @ 4a5c1f63a4a) touch separate sections of _inference_status.py and inference.md. First ready lands first. X301 will take earlier merges before opening its PR and handle any conflict on its side. No hold requested.
- 2026-12-23: X210 edits only the default-band evidence paragraph in docs/technical-reference/inference.md. X237, X288, X301, X313, X318, X321 and X323 have separate sections. First ready lands first subject to existing dependencies. X210 will incorporate earlier merges before PR and resolve any conflict on its side. No hold requested.
- 2026-12-23: The same first-ready order covers tests/unit/test_method_evidence.py. X210 adds a survival check near the joint controls, separate from X318 #1300 (`claude/project-thread-hp3eyb` @ 0c2d8b794b6), X313 and X237. X210 takes earlier merges before PR.
- 2026-12-24: `clustered-arm-reference` finished as declared, with its one expected red. The rule ships. The reruns R1 and R2 are requested; `sparse-arm-support` revision X313 is reviewed and waits on Eric's answer to plan question 1.
- 2026-12-24: Eric accepted the sparse-arm label on `ct_equal100` (plan question 1). `clustered-arm-reference` is registered at `23796e78e4b`, and the runner of `sparse-arm-support` revision X313 is requested.
- 2026-12-24: Two code reviews and a re-review are fixed. Eric accepted the red cell of `clustered-arm-reference` (07:07Z). `clustered-unequal-cvtmle` and `few-cluster-fold-variance` are taken in. R3 and the laptop rerun of `ltmle_few_cluster` are requested.
- 2026-12-23: X315 and X313 (`claude/project-thread-751ciw` @ 03b22e46480) may share _support_rows.py, tmle.py, sparse-arm tests, roadmap and inference docs. First ready lands first, subject to existing dependencies. X315 takes prior merges before its PR and preserves the other route and its evidence. No hold requested.
- 2026-12-24: X316 (`codex/x316-risks` @ b8da26d12e79) will add measured targets in `_support_rows.py`. X237 #1303 @ f2bc91d981e4, X310 @ feec0717c49 and X313 @ 03b22e46480 may land ahead of X316. First ready lands first. X316 takes earlier merges before its PR and checks width, fold and exemption changes. No hold requested.
- 2026-12-23: X314 (planning at b8da26d12e79) and X313 (`claude/project-thread-751ciw` @ 03b22e46480) may share arm counts, tmle.py, influence.py, evidence registry and inference docs. First ready lands first within existing dependencies. X314 takes prior merges and rechecks the DR-TMLE diagnostic before its PR. No hold requested.
- 2026-12-24: X313 #1317 at 069171ee71c0 goes before X314 at 26a892ca2a3 on _support_rows.py, tmle.py and inference under the agreed order. X314 takes earlier merges.
- 2026-12-24: X317 (`codex/x317-targets` @ b8da26d12e79) covers G42 targets. First ready lands first subject to existing dependencies. X317 takes earlier merges and checks shared support labels, inventory and tutorial output before PR.
- 2026-12-24: X325 (fold variance and known ATT mass at b8da26d12e79) may overlap X313 (`claude/project-thread-751ciw` @ 03b22e46480) on tmle.py and CV and inference docs. First ready lands first within existing dependencies. X325 takes earlier merges and checks the affected routes before PR. No hold requested.
- 2026-12-23: X315 (`codex/x315-variance` @ 868a7ec526b) and X313 (`claude/project-thread-751ciw` @ d8cb83cba73) also share tests/tiers.py. First ready lands first subject to existing dependencies. X315 takes earlier merges and checks the combined tier list before PR. No hold requested.
- 2026-12-24: X316 (`codex/x316-risks` @ 3ad68fdb34a), X237 #1303, X313 @ d8cb83cba73 and X319 @ 7afc3a49d78 share tests/tiers.py. X316 and X237 also touch tests/docs_map.py. First ready lands first within existing dependencies. X316 takes earlier merges and preserves the other entries before PR. No hold requested.
- 2026-12-24: X314 (`codex/x314-sparse` @ db64d09b1447) and X313 (`claude/project-thread-751ciw` @ d8cb83cba73) also share tests/tiers.py. First ready lands first within existing dependencies. X314 takes prior merges and preserves each study entry.
- 2026-12-24: Revision X313 of `sparse-arm-support` is registered at `3bdec25cec2`; every gate passes.
- 2026-12-24: X315 (`codex/x315-variance` @ 4acf85dd4e6) shares _arm_leverage.py with X313 (`claude/project-thread-751ciw` @ 894c73e2147). First ready lands first. X315 takes earlier merges and checks pooled weights and labels before PR.
- 2026-12-25: Every rerun of 5.3 but `few_cluster_point_estimands` is registered on the branch (`eabe15c5ecb`).
- 2026-12-25: Repeat of the independent review, on the fixes of the first one, and its check landed ([check](independent-review-2-check.md)). No blocker and no major. Nothing must change before the merge, and no study runs again.
- 2026-12-24: X313 #1317 21a9e1e6db04 precedes X316 (codex/x316-risks @ 42b6aabcc3b) on shared files. X316 takes the merge before its PR. No action for X313.
- 2026-12-25: Merged as cleverly-tmle #1317 (`9d282be41fe`). The rows that wait on it may go. The rerun of `few_cluster_point_estimands` keeps this row open.
- 2026-12-29: Independent review of the rerun's registration and its [check](rerun-independent-review-check.md) landed. The review found 4 blockers, 4 majors and 4 minors; the check confirms no blocker, 2 majors and 10 minors or nits. Majors, both found by the review of the finished change: the coverage test of the later-code reading ignored shown intervals that stop covering, and the text claimed gates that were not established. The corrected test passes the same cells. No hold and no repeat, unless the last fit fails.
- 2026-12-29: the independent review of the rerun's registration is [checked](rerun-independent-review-check.md) and its findings are fixed. Every cell of the later-code screen stands. cleverly-tmle PR 1366 is open.
- 2026-12-29: cleverly-tmle #1366 merged (`3447345d2c1`): the rerun of `few_cluster_point_estimands` is registered, and four `DRTMLE` entries rise. X343 landed first and was screened too: 38 of 215,600 draws lose a hit, and every cell stands. Two limits stay open, with no row: many entries read lower in the rerun than they ship, since a rerun never lowers one; and the `DRTMLE` label does not check the guard, the fold count or the reduced learners, which the study fixed.
