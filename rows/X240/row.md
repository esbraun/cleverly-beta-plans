---
order: 223
priority: S1
title: [Restrict case-control ratio support by reported target](scope.md)
status: S1 EFA-057 merged #1275
owner: audit/x240
next: Complete.
---

## Log

- 2026-12-22: Claimed EFA-057 on audit/x240. X218 owns the main CI repair.

- 2026-12-22: Rev 2 addresses contradictory Design II calibration prose found in preliminary review.
- 2026-12-22: Plans #2084 merged. Fresh review cda926cba cleared rev 2 with no findings.
- 2026-12-22: Plans #2087 merged. Implementation review clear. Corrected two statistical claims at 311c6a928.
- 2026-12-22: Repeat claims and learner guidance reviews clear. Docs impact passed on e2600091b.
- 2026-12-22: Six regression witnesses fail on the baseline. Focused checks clear after test fixes. Broader verification running.
- 2026-12-23: Merged #1263 into the branch. GCP integration green, VM and disk removed. Opened library #1275 at 67cde0106.
- 2026-12-23: All seven evidence shards passed. Fixed one synthetic grid failure in 51cec43b2. Replacement CI 51224855892.
- 2026-12-23: #1267 replaced both studies. Three Design I misses under X315 supersede the prior matched misses. Sync in progress.
- 2026-12-23: CI 51224855892 passed including the shared grid. Resolved the #1267 conflict at f5c4719c8 after repeat review. CI 51249327423.
- 2026-12-23: Restored the seventh limit and merged #1278 to resolve a conflict. 1,511 passed on GCP. CI 51262768930.
- 2026-12-23: ed072c985 passed CI. Resolved the #1269 conflict, reviewed both qualifications and updated the data design guide. CI 51283532193.
- 2026-12-23: Resolved #1276 conflict. Reciprocal RR checks and claims reviewed. Corrected control weights in evidence page and cleared repeat. CI 51302318071.
- 2026-12-23: GCP passed on 35779d531 including reciprocal and cluster checks. Verified zero remaining X240 instances and disks after cleanup.
- 2026-12-23: Library #1275 merged at abde7b74b. PR CI 51302318071 passed all 13 test shards. Confirmed ancestry and no live PR runs. Main CI 51320426391 queued.
- 2026-12-23: Main CI 51320426391 passed on abde7b74b. All X240 checks and cleanup verified. Close EFA-057.
