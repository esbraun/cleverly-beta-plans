---
priority: S2
title: [Refuse a derived estimate of a clustered fit that gets no cluster codes](scope.md)
status: S2 fix, plan rev 2 reviewed with one minor resolved, waiting for X318 #1300
owner: Codex X323
next: Check X318 merge and both repositories before implementing the reviewed plan.
---

## Log

- 2026-12-23: X323 opened.
- 2026-12-23: Codex X323 claimed the plan phase from plans main 29ecba3cff46.
- 2026-12-23: X318 goes first in inference/results.py (cleverly-tmle #1300, `claude/project-thread-hp3eyb` @ 0c2d8b794b66). X323 will build on that merge and preserve its smooth and median contrast changes. No action needed by X318.
- 2026-12-23: Reproduced missing-code errors at 8eb4dc1501c8. Plan rev 1 on `codex/x323-evidence` @ 6fe5dcfb139c covers all eleven helpers. X318 #1300 lands first.
- 2026-12-23: Plan review a1609df323db found one minor and no major or blocker. Adopted F1 in `codex/x323-review` @ 7e13a8d22350. X318 #1300 must land first in inference/results.py.
