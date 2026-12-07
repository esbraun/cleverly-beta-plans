# X154 progress

## Current state

- 2026-12-07: claimed (thread "Audit adaptive TMLE (X154)", plans #1432). Pinned cleverly-tmle
  main `bcf54f01` (early probes ran at `7fec4e78`; `atmle.py`, `_working_basis.py` and `iptw.py`
  are unchanged between them, and p03, p04, p07 were rerun at `bcf54f01` with the same output).
- X176's report (atmle on `incremental_mean`, fuzzer case long-codes, ran until killed) does not
  reproduce: atmle refuses at once with 0 learner fits in all 7 option sets, and the whole case
  finishes in about 4 min under the 10 GB cap. The memory hog in that case is `riesz_tmle`
  (MemoryError at 8.5 GB system-wide; segfault under a 6 GB cap), already X155's (harness
  observations). No finding filed.
- Done: promises.md (C1); probes p02 (dictionary width), p03 (edges), p04 (result surface),
  p07 (adaptive IPTW); fuzzer cases point-trial-external, point-bin-bin, point-missing-y,
  long-codes. X154-F1 filed (blocker, memory).
- Filed F2 (major, time), F3-F5 (minor); X141 evidence; C2 smoke (no alarm); coverage.md.
- F1 and F2 are owned by the X141 thread ("Cut adaptive TMLE memory (X141)"), which builds the
  byte guard too; X154 reviews its implementation. F3 goes into X141's solver work or X154's
  minors PR; F4 and F5 are X154's minors PR.
- Findings review 1 and re-review 2 done (review/). Re-review 2: 0 blockers, 0 majors, 6 minors and
  7 nits, all fixed in the findings and coverage (p02 stops at p = 100 and prints both widths; bias
  width is 2(J + 1); F8 cells committed under results/).
- Filed F6 (major, classifier outcome learner; waits on X150's shared `refuse_classifier_outcome`),
  F7, F8 (minor). F3 is part of X141's solver work.
- Minors PR cleverly-tmle #1047 (F4, F5, F7, F8), study moved: none. Merge after green CI.
- Information for Eric (not a finding): adaptive IPTW's default learner library at R1 (100k rows)
  is unusable by extrapolation from 1,223 s at 3,000 x 5. `planned_fits` states the count before the
  fit, and #1047's docs name explicit learners as the cheaper choice.
- 12-07: #1047 (minors) and #1063 (F6, plus the engine check, shared refusal docs and #1047 review follow-ups) merged by Eric. Implementation review: review/impl-review-1063-1047.md. X141's byte guard reviewed (rows/X141/impl-review-X154.md); its one required fix is done.
- Next: close the row when X141 merges F1-F3 (fix-table 1e, 9e).
- Scratch: /tmp/audit-X154 (fuzzer output, cell records); not committed.
