---
priority: S3
title: [Let the learned-rule limit study run again on its S5 cell](scope.md)
status: plan review
owner: project thread "Fix learned-rule limits study rerun [X329]"
next: Review [plan.md](plan.md) rev 2 (repeat), then implement.
---

## Log

- 2026-12-24: X329 opened.
- 2026-12-24: claimed; triage started.
- 2026-12-24: triage done. The label is wrong, not the study: PR 1257 counts the followers of a learned rule arm by arm. [plan.md](plan.md) rev 1.
- 2026-12-24: [plan review](plan-review.md): 0 blockers, 2 majors, both adopted in rev 2 (in-sample fits keep the by-arm count; `ovb-limit-default-level` gets a recorded-before row).
