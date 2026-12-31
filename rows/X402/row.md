---
priority: S3
title: [The interval of a fold-targeted average effect is too narrow when folds are small](scope.md)
status: docs; closes with a documented limit, no interval changes
owner: X402 plan thread
next: one docs PR with the four texts of X397, then close both rows
---

## Log

- 2026-12-30: X402 opened.
- 2026-12-30: claimed for the plan phase.
- 2026-12-30: plan rev 1. A factor per fold brings coverage from .70 to .94 up to .94 to .98 in 12 kinds of thin folds. One limit written beforehand was missed (width 1.031 against 1.03, [limits](limits.md)); the reviewer judges that first, and a no closes the row with a note.
- 2026-12-30: [independent review](independent-plan-review.md) of rev 1: stop, 1 blocker, confirmed. The missed limit closes the row, and the later draws give the same width (1.0312). No interval changes. The hold on library code ends with the plan. The repair moves to X406, with limits from theory and new seeds.
- 2026-12-31: cleverly-tmle PR 1378 merged (bb8265cc): the docs state how far the intervals fall short with thin folds, and that pooled targeting is the remedy. The repair is X406.
