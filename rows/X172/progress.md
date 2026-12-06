# X172 progress

## Current state

- State: audit phase. Non-scale checks (C1 to C5, C7) done at cleverly-tmle 7fec4e78 and
  recorded in coverage.md; findings X172-F1 to F9 filed (F1, F2 major; F3 to F9 minor).
- Branches: plans `claude/project-thread-hl16lg`.
- Open PRs: plans PR with promises, probes, coverage and findings.
- Running jobs: none.
- Open decisions: none.
- Next step: findings review 1 clean after remediation (coverage.md); fix-table entries
  X172-F1, X172-F2 added. Start the F2 then F1 fixes while X145's harness is built; then the
  scale cells (C6), writing `rows/X143/audit-evidence-X172.md`.
- Scratch: `/tmp/claude-0/x172` (smoke JSON lines; summary committed in probes/results).

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-06: promises.md (C1) written; probes p01 to p05 run (doc example, hand statistics, refit counts, arguments, checkpoints).
- 2026-12-06: probes p06 to p12 (family sweep, labels, smoke, design draws, edge inputs); findings F1 to F9; coverage.md.
- 2026-12-06: findings review 1 (F1 to F9 confirmed; F2 corrected; gaps closed by p13 or given verdicts in coverage.md).
