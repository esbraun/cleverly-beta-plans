---
order: 282
priority: S2
title: [Scan intercepts once per Wald test](scope.md)
status: S2 EFA-116 library #1305 merged, main CI green
owner: Codex X299
next: Archive the verified fix.
---

## Log
- 2026-12-23 Codex X299 claimed EFA-116 for planning against library 8eb4dc1501c8.
- 2026-12-23 [Plan](plan.md) 2b450b1ff229 cleared [review](plan-review.md) 8e5a4b4a68ce. X299 and X313 share estimators/base.py in separate methods. Target X299 first while X313 studies run. The later branch takes the first merge before opening its PR and verifies both edits.
- 2026-12-23 `codex/x299-wald` @ 06d43aef940 passed 12 focused tests and [implementation review](implementation-review.md). Both scan cases failed on the parent. [Replay](runner-brief.md) at `codex/x299-replay` @ bdf25056d71a cleared [repeat review](design-review-2.md). All three slots occupied. No launch.
- 2026-12-23 Released [matched replay](runner-brief.md) at plans 89922917fd93 on one GCP worker. Library `codex/x299-wald` @ 06d43aef940 against 8eb4dc1501c8. Receipt branch `codex/x299-results-ckpt` starts at 89922917fd93.
- 2026-12-23: X299 (`codex/x299-wald` @ 06d43aef940), X237 #1303 and X319 share estimators/base.py. Trial merges clean. First ready lands first between X237 and X299, then X319 builds on both. Keep the single getter read and check test_projection_wald.py against the new X319 joint reference, especially the chi-square witness.
- 2026-12-23 [Matched receipts](results.md) at `codex/x299-results-ckpt` @ aedd5fb45f13 passed [review](evidence-review.md). Candidate `codex/x299-wald` @ 06d43aef940 passed 165 tests, mypy, docs and docs impact. VM and disk gone after 14.1 minutes, estimated USD 0.031.
- 2026-12-23 Opened library #1305 on `codex/x299-wald` @ 06d43aef940. Docs impact passed with the results-assessment waiver. Reviewed overlapping work and clean trial merges before opening.
- 2026-12-23 Library #1305 merged as 4c0ee9248313 from `codex/x299-wald` @ 06d43aef940. All three PR workflows passed. Both changed files match the reviewed head on main. [Main CI](https://github.com/esbraun/cleverly-tmle/actions/runs/51519313998) pending.
- 2026-12-23 Main CI 51519313998 passed on merge 4c0ee9248313. Matched Wald results were identical. No study or comparator is pending.
