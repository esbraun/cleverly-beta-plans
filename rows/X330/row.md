---
title: Split the support registry by estimator family and derive each label's scope from its study
status: part A (the split) is on main; part B (tests only) waits to merge; no result changes
owner: Claude thread "Check support registry against studies [X330]"
next: Merge part B, the tests that check each label against its study ([plan](plan.md), section 5), then close the row. Open branches follow [carry-over.md](carry-over.md).
---

## Log

- 2026-12-24: X330 opened.
- 2026-12-24: X314 and X330 share `_support_rows.py`. Before X330 branches, a ready X314 may land first. Once X330 starts the split, X330 lands first. The later change builds on the merged registry and preserves earlier labels. X314 historical edits at `codex/x314-sparse` @ b8036ff0f3dc are not ready.
- 2026-12-25: claimed; X313, X319 and X329 are merged. Plan rev 1: part A splits the file, part B adds the missing two-way checks.
- 2026-12-25: part A merged, cleverly-tmle PR #1322, merge commit `1cc77dba`. Batches C, K and L are free.
