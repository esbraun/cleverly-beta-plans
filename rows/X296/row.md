---
order: 279
priority: S2
title: [Avoid unused Riesz fold histories](scope.md)
status: S2 EFA-113 implementation
owner: Codex X296
next: Implement [revision 2](plan.md) and verify the storage and replay controls on GCP.
---

## Log

- 2026-12-23: Codex X296 claimed EFA-113. Library 6a08da3dad96 still sorts every continuous training column before dictionary selection (dictionary.py:445-448).
- 2026-12-23: Planned on-demand support reconstruction and active-fold accounting. See [handoff](progress.md).
- 2026-12-23: Adopted the replay protection and classification findings. Focused repeat review pending.
- 2026-12-23: [Repeat review](plan-review-2.md) cleared both findings. Implementation started.
