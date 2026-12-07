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
- Running: C6 ladder cell n = 1,000, p = 20, L0 (past 25 min in the lasso).
- Next: F2 (time), F3 (BLAS threads), F4 (docs), F5 (no `plot()`); X141 evidence file; C2
  known-truth smoke; coverage.md; findings review.
- Scratch: /tmp/audit-X154 (fuzzer output, cell records); not committed.
