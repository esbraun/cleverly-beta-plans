# X135 progress

## Current state

- State: all four parts done. Items 68 (`lmtp`), 69 (`npcausal`) and 70 (`medoutcon`) ran and are registered on cleverly-tmle `claude/project-thread-nybilo`, which has origin/main merged in. (1) needs no run.
- Branches: cleverly-tmle `claude/project-thread-nybilo` (PR #993); `claude/project-thread-nybilo-ckpt` holds the runner checkpoints and helper scripts.
- Open PRs: cleverly-tmle #993 (implementation review and CI running).
- Running jobs: none. The laptop result dirs `x135-np` and `x135-med` are released for deletion.
- Open decisions: none. Eric filed, or will file, the upstream medoutcon Z-label issue from the text posted in the thread.
- Next step: when the review is clean and CI is green, admin-merge #993, then close the row (`tools/plans.py close-row`).

## Log

One dated entry per step, newest last.

- 2026-12-03: row opened.
- 2026-12-03: (2) reference module, censored adapter, runner and NumPy mirror written; mirror matches all 1,000 committed replicates to 1.2e-12.
- 2026-12-03: (2) Opus design review: 1 blocker (refit drift on another machine, now `RefitDrift` at 1e-9), 1 major (provenance wording), minors; fixed at d31bba82. Re-review: run; minor R1 (subject-only committed rows) fixed at 01efdac5. Brief and queue item 68 written.
- 2026-12-03: (3) design written; Opus review: 3 majors (fixed chunk size, budget, undeclared 1e-10 reading) and minors, all fixed.
- 2026-12-03: (3) re-review: run. Brief and queue item 69 written; both items at cleverly-tmle 01efdac5.
- 2026-12-03: item 68's first laptop smoke stopped on `RefitDrift` (replicate 2, 6.1e-9 > 1e-9). Inputs for all four caches built in the cloud (no drift on any of 2,000 refits) and pushed to cleverly-tmle `claude/project-thread-nybilo-ckpt` @ 6c0f632d (`x135-mtp-inputs/`, split files + `assemble.py`); brief gains stage 0. Item 69 started on the laptop meanwhile.
- 2026-12-03: item 68 stage 1 refused (rebuilt caches had no resume key): `write_key.py` (ckpt 93790af9) writes the driver's own key; brief updated. Item 69 smoke: G1 5.3e-15, moved_folds detected, swapped_history stopped at the join-guard screen (counted as detection), 154 s per scenario-replicate, 778 MiB per worker: stop rule raised to 120 CPU-h, W = 14, go to stage 2. (4) medoutcon declared at cleverly-tmle 3f71c38e; design `mediation-static-design.md`; NumPy mirror over 2,400 replicates predicts a clear similarity pass and a narrowly red medoutcon S iie coverage row (0.921); Opus design review running.
- 2026-12-03: (4) Opus review 1: blockers B1 (medoutcon's `fit_nuisance_v` swaps its Z curves when a fold's first training row has Z = 1: S rows now sorted by Z, the mirror restates the swap, `natural_order` control) and B2 (speedglm), majors M1 (fold export and fold parity) and M2 (pre-declared S iie trigger); fixed at 17bf99c2. Re-review: run; R1 (one `--cache` per smoke arm) in the brief, R2 (fold parity counts swapped folds; `--expect-swaps` on the natural arm) and R4 (SE parity read first) fixed at b5eb2a08, R3 (trace the folds medoutcon used) not taken: parity self-checks the folds, R5 in the next step. Brief and queue item 70 written.
- 2026-12-03: item 69 stage 2 10% check: W = 10 (memory bound), `ipsi_folds_5` about 2.1x `ipsi_folds_2`, realistic total about 150 CPU-h (about 15 h wall, under the 24 h cap). Stop rule raised 120 -> 180 to pair every declared replicate (statistical-merit rule); run continues.
- 2026-12-03: item 68 stage 2 passed (results 9003bd6c: all 12 G1 rows, largest 2.3e-9, zero reference failures); registered at cleverly-tmle 3aae5b28 (record names `lmtp`, docs, grid, ledger).
- 2026-12-03: item 70 smoke 1 failed to build (igraph needs libglpk40): fixed at d9a4924c. Smoke 2: law S fold parity missed by up to 1.6e-3, root cause an `ifelse` length bug in the R u feature (scalar M1 in the quadrature); fixed at 6cc330f7 and verified in the cloud against medoutcon 0.2.5 and sl3 1.4.5 installed from CRAN and the pinned sources (4e-9, sorted and as drawn). Smoke 3: fold parity 3.7e-9 on both arms, 210 swaps matched; both mutation controls stop at the coverage join screen, ruled detection. Stage 2 started on 4 workers alongside item 69.
- Note: base R and CRAN are reachable in the cloud now (apt `r-base-core`, cloud.r-project.org); GitHub archives still are not.
- 2026-12-03: item 70 stage 2 refused only on the pre-declared trigger: medoutcon's law-S iie coverage was 0.9175 (0.8949 to 0.9367), with SE ratio 0.934 and bias -2.9e-4, and every paired row passed. `accepted_reference_failure` was declared, and the finalizing run with a fresh cache reproduced the refused run's medoutcon rows exactly (R5). Results are at e40839a6 and registered. Item 69 stage 2 passed: 20/20 G1 rows, largest 1.9e-14, about 155 CPU-h (results 15416467). It was registered at fd75c66a, with the reference-only driver carrying `generation_mode`/`composite` and a band-rerun reference overlay. Merged origin/main, then opened PR #993.
