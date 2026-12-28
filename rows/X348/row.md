---
priority: S4
title: [Declare the target of each cell of a point study](scope.md)
status: part 1 (241 cells) built and reviewed, library branch `codex/x348`; next: the patch, then the pull request
owner: local builds
next: apply [the patch](evidence-review/fix.patch), open the pull request; then decide whether part 2 (374 cells) is worth it ([plan](plan.md))
---

## Log

- 2026-12-25: X348 opened.
- 2026-12-27: triage at cleverly-tmle `0c2e4d0b`: real, S4. 242 of 251 point rows declare no targets. Tests and declarations only, not statistical ([scope.md](scope.md), Triage).
- 2026-12-28: part 1 built. [Independent review](independent-review.md): 0 blockers, 3 majors, 4 minors; one of 236 placements was wrong and 112 were tied to no fit. The patch fixes both. The labels that are too wide are [X364](../X364/scope.md).
