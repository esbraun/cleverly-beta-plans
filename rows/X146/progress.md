# X146 progress

## Current state

- State: audit done, C6 scale done (evidence in `rows/X138/audit-evidence-X146.md`). Majors
  F1, F2, F3, F8 merged (cleverly-tmle #1006, #1008). F9 belongs to X166 (g-formula). F7 goes
  with X148-F6. Minors PR cleverly-tmle #1018 (branch `claude/x146-minors`, reviewed): F4 docs,
  F5, F6, F11, F12. Finding number F10 was not used.
- Owned elsewhere: X151-F5 (row-sparse arm, point IC variance undercovers) is X151's, measured
  in its F1 study (coordinator 12-07). Don't refile it here.
- C4 fuzzer and C5 cross-check wait for X145's follow-up.
- Running jobs: none. Scratch: /tmp/audit-X146 (records; delete when this plans PR merges).
- Open decisions: none.
- Next step: merge #1018 on green CI; when X145's fuzzer and cross-check are ready, read the
  lines for learner compositions; then close the row (status "fixing" until #1018 and F9 land).

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-06: promises, probes p01-p10, coverage and findings F1-F7 filed (thread "Audit learners and cross-fitting").
- 2026-12-06: findings reviews 1 and 2; F8, F9 added; probes p11-p15.
- 2026-12-06: fix PRs cleverly-tmle #1006 (F8, F2) and #1008 (F1, F3); scale route, specs and runner brief.
- 2026-12-07: #1006 and #1008 merged; C6 cells (runner and here) read, evidence for X138; findings F11, F12; minors PR #1018.
