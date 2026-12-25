---
title: Split the support registry by estimator family and derive each label's scope from its study
status: part A (the split) in CI as cleverly-tmle PR #1322; no result changes
owner: Claude thread "Split the support registry [X330]"
next: Merge PR #1322 once CI is green, and tell the open branches to follow [carry-over.md](carry-over.md). Part B, tests only, has its own thread ([plan](plan.md)).
---

## Log

- 2026-12-24: X330 opened.
- 2026-12-24: X314 and X330 share `_support_rows.py`. Before X330 branches, a ready X314 may land first. Once X330 starts the split, X330 lands first. The later change builds on the merged registry and preserves earlier labels. X314 historical edits at `codex/x314-sparse` @ b8036ff0f3dc are not ready.
- 2026-12-25: claimed; X313, X319 and X329 are merged. Plan rev 1: part A splits the file, part B adds the missing two-way checks.
