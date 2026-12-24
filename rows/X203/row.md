---
order: 186
priority: S2
title: [Bound latent tie sampling in continuous survival sensitivity](scope.md)
status: S2 EFA-020 cleverly-tmle #1292 merged at 3b04189586c
owner: Codex X203
next: none
fix: S2.6 | X203 | EFA-020 · Bound continuous survival tie replay | [acceptance checks](scope.md#acceptance-criteria) and merge | Codex X203
---

## Log

- 2026-12-23: Codex X203 claimed EFA-020. Confirmed the global subset table at library 6a08da3dad96, lines 491–508.
- 2026-12-23: Claim #2208 merged. Plan rev 1 @ 0b2515b8bba3 on codex/x203-plan.
- 2026-12-23: Plan #2210 merged at 41c087be9766. Adopted numerical test obligations and passed formal review.
- 2026-12-23: Implemented sampler and guard, strengthened threshold tests after review and passed fresh repeat review. Docs impact passed.
- 2026-12-23: Fixed all three documentation findings and passed independent repeat review and docs impact on c146f11ffe7. Waiting for shared GCP capacity.
- 2026-12-23: Started GCP verification of c146f11ffe7. No study or local queue item.
- 2026-12-23: Both guarded witnesses passed. Isolated cached anchors in 4df3b6e7368 and split the flagged paragraph in e110671f952. No production change.
- 2026-12-23: 1,912 targeted tests passed across GCP runs. Docs build passed after repairing links. Verified VM and disk cleanup. Opened cleverly-tmle #1292.
- 2026-12-23: #1292 CI identified an unclassified generator. Classified and pinned the exact deterministic call in 1f637940ff6. Fresh review cleared the shared inventory edit. Awaiting replacement CI.
- 2026-12-23: #1292 merged as 3b04189586c after 28 passing checks including every test shard. Reviewed head 1f637940ff6 is its second parent. No pending PR runs. Main CI 51449003316 was superseded.
- 2026-12-23: Post-merge CI 51462593611 passed on 3bbcf89e829, verified descendant of the merge. Both 24-cause surface cells completed under default and 256 MiB budgets. Zero legacy table requests. GCP instance and disk removed. All acceptance checks complete.
