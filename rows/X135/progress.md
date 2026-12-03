# X135 progress

## Current state

- State: (1) adaptive-iptw drtmle needs no run (registered in adaptive-iptw-pairing). (2) mtp-pricing-censored lmtp: design reviewed clean (re-review "run", R1 fixed at 01efdac5); brief `mtp-pricing-censored-brief.md`, TRACKER Study queue item 68, handed to the local queue. (3) longitudinal-incremental npcausal: design `longitudinal-incremental-design.md`, review 1 (3 majors) fixed at cleverly-tmle 01efdac5's parent; re-review: run (two nits, left); brief `longitudinal-incremental-brief.md`, queue item 69. (4) medoutcon declared, design review running.
- Branches: cleverly-tmle `claude/project-thread-nybilo`; the runner pushes checkpoints to `claude/project-thread-nybilo-ckpt`.
- Open PRs: none (the cleverly-tmle PR opens after the R results are committed).
- Running jobs: item 68 on the laptop once the queue thread picks it up.
- Open decisions: none.
- Next step: design (4) medoutcon. When item 68 reports, read `parity.csv` and register (`pending_reference` off, docs paragraph, registration PR; fix nothing needed for R1).

## Log

One dated entry per step, newest last.

- 2026-12-03: row opened.
- 2026-12-03: (2) reference module, censored adapter, runner and NumPy mirror written; mirror matches all 1,000 committed replicates to 1.2e-12.
- 2026-12-03: (2) Opus design review: 1 blocker (refit drift on another machine, now `RefitDrift` at 1e-9), 1 major (provenance wording), minors; fixed at d31bba82. Re-review: run; minor R1 (subject-only committed rows) fixed at 01efdac5. Brief and queue item 68 written.
- 2026-12-03: (3) design written; Opus review: 3 majors (fixed chunk size, budget, undeclared 1e-10 reading) and minors, all fixed.
- 2026-12-03: (3) re-review: run. Brief and queue item 69 written; both items at cleverly-tmle 01efdac5.
- 2026-12-03: item 68's first laptop smoke stopped on `RefitDrift` (replicate 2, 6.1e-9 > 1e-9). Inputs for all four caches built in the cloud (no drift on any of 2,000 refits) and pushed to cleverly-tmle `claude/project-thread-nybilo-ckpt` @ 6c0f632d (`x135-mtp-inputs/`, split files + `assemble.py`); brief gains stage 0. Item 69 started on the laptop meanwhile.
- 2026-12-03: item 68 stage 1 refused (rebuilt caches had no resume key): `write_key.py` (ckpt 93790af9) writes the driver's own key; brief updated. Item 69 smoke: G1 5.3e-15, moved_folds detected, swapped_history stopped at the join-guard screen (counted as detection), 154 s per scenario-replicate, 778 MiB per worker: stop rule raised to 120 CPU-h, W = 14, go to stage 2. (4) medoutcon declared at cleverly-tmle 3f71c38e; design `mediation-static-design.md`; NumPy mirror over 2,400 replicates predicts a clear similarity pass and a narrowly red medoutcon S iie coverage row (0.921); Opus design review running.
