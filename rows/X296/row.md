---
order: 279
priority: S2
title: [Avoid unused Riesz fold histories](scope.md)
status: S2 EFA-113 library PR #1298 in CI
owner: Codex X296
next: Verify all jobs on the PR head, merge, check main and archive X296.
---

## Log

- 2026-12-23: Codex X296 claimed EFA-113. Library 6a08da3dad96 still sorts every continuous training column before dictionary selection (dictionary.py:445-448).
- 2026-12-23: Planned on-demand support reconstruction and active-fold accounting. See [handoff](progress.md).
- 2026-12-23: Adopted the replay protection and classification findings. Focused repeat review pending.
- 2026-12-23: [Repeat review](plan-review-2.md) cleared both findings. Implementation started.
- 2026-12-23: Pushed the implementation and regression controls. The draft passed docs impact.
- 2026-12-23: [Implementation review](implementation-review.md) led to a stride-preserving weighted policy start and revised guard. [Repeat review](implementation-review-2.md) cleared both fixes.
- 2026-12-23: The first launch lost a quota race and left no resources. The retry booted successfully for targeted checks.
- 2026-12-23: GCP verified the branch after the [fixture correction](fixture-review.md). [Library PR #1298](https://github.com/esbraun/cleverly-tmle/pull/1298) opened.
