# X182 progress

## Current state

- State: X182-F5 fix implemented on cleverly-tmle `claude/project-thread-luuit9` (4ae2fb01),
  plan rev 3 in rows/X182/fixes/F5/ (plan reviews 1 and 2 remediated). Implementation review
  (Opus subagent) running; targeted tests: first batch 5,677 pass, the two failures fixed
  (longitudinal truncation-curve replay now relabels each bound; a vector-treatment classifier
  crash fixed); second batch running.
- Branches: plans `claude/project-thread-luuit9`; cleverly-tmle `claude/project-thread-luuit9`.
- Open PRs: none yet (cleverly-tmle PR after the implementation review).
- Running jobs: none outside this thread.
- Open decisions: none.
- Inbox: X145's fuzzer and support cross-check are ready (plans #1389); X145 will send the full
  fuzz listing. Early item from its smoke run: an in-sample case-control TMLE
  (`CaseControl(prevalence=...)`, `cross_fit=False`) classifies on row
  T-case-control.design-i but its estimates report experimental. Triage after F5.
- Next step: F5 review remediation, docs waivers (technical-reference/index.md,
  user-guide/conditional-effects.md), PR, CI, merge. Then the case-control item, X182-F7, the
  audit's pending coverage items (refusal table and cross-check from X145; A7; kinds_of gap),
  and the minors batch (F2, F4, kinds_of).

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-06: promises.md; probes p01 (row cells vs artifacts), p02 (label surfaces), p03 (licensed
  kinds have passing cells: all pass), p04 (available_methods vs fit); findings F1 to F3.
- 2026-12-06: probes p05 to p13; coverage.md; findings F4 to F6; findings review started.
- 2026-12-06: findings review (Opus subagent): F5 raised to blocker with corrected theory and fix
  design; F1, F3, F6 folded into X147-F2, X148-F9, X150-F1; coverage gaps recorded.
- 2026-12-06: F5 plan rev 3 after review 2; implementation commit 4ae2fb01 on cleverly-tmle.
