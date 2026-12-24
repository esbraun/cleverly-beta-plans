---
priority: S2
title: [Refuse a derived estimate of a clustered fit that gets no cluster codes](scope.md)
status: S2 fix, plan approved, implementation waits for X318 #1300
owner: Codex X323
next: After #1300 lands fetch both repos, verify ownership and overlapping PRs, then implement [plan.md](plan.md) rev 2.
---

## Log

- 2026-12-23: X323 opened.
- 2026-12-23: Codex X323 claimed the plan phase from plans main 29ecba3cff46.
- 2026-12-23: X318 goes first in inference/results.py (cleverly-tmle #1300, `claude/project-thread-hp3eyb` @ 0c2d8b794b66). X323 will build on that merge and preserve its smooth and median contrast changes. No action needed by X318.
- 2026-12-23: Reproduced missing-code errors at 8eb4dc1501c8. Plan rev 1 on `codex/x323-evidence` @ 6fe5dcfb139c covers all eleven helpers. X318 #1300 lands first.
- 2026-12-23: Plan review a1609df323db found one minor and no major or blocker. Adopted F1 in `codex/x323-review` @ 7e13a8d22350. X318 #1300 must land first in inference/results.py.
- 2026-12-23: Fresh repeat review `codex/x323-handoff` @ 2faa23cc2518 cleared F1 without further findings. Plan 7e13a8d22350 approved. X318 first in inference/results.py.
- 2026-12-23: X323 and X288 (#1296, `codex/x288-family` @ 55c38b040a59) share docs/technical-reference/inference.md in separate sections. X323 follows X318 #1300 and can land before X288 while #1296 is under repair. If X288 lands first, X323 builds on it. Preserve both the missing-code rule and the simultaneous-band text. X323 leaves _support_rows.py untouched.
- 2026-12-23: X210 edits only the default-band evidence paragraph in docs/technical-reference/inference.md. X237, X288, X301, X313, X318, X321 and X323 have separate sections. First ready lands first subject to existing dependencies. X210 will incorporate earlier merges before PR and resolve any conflict on its side. No hold requested.
