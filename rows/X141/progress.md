# X141 progress

## Current state

- State (2026-12-16): C1 passed in the cloud on `129134cb` (six shards). Part 1 code is ready
  for its PR, "study moved: none". Eric chose "ship now, finish speed after" (2026-12-07):
  X154-F2 speed follows in a second PR with its own C1. Parts 2 (Riesz), 3 (blip) and 4
  (X159-F5) follow.
- C1 results (`c1/cloud/`): trial 47,600 of 47,600 and selective 4,800 of 4,800 complete, all
  match, 0 failed, 0 inexact; trial rows equal main's within 1.6e-11 SE. Selective has 86 keys over
  1e-10 SE against main's parquet (largest 2.1e-7 SE); the attribution refits of the 50 largest
  give baseline `5535a74b` = X141 `129134cb` within 4.4e-13 SE, and the X141 refits equal the shard
  rows exactly, so the gaps are main's drift since `65a9ed7f`, not X141's.
- Branches: plans `claude/x141-c1-cloud-results` (this update); cleverly-tmle
  `claude/project-thread-dy0om6` at `129134cb`.
- Open PRs: this plans PR; the cleverly-tmle part 1 PR next.
- Running jobs: none.
- Next step: open and merge the part 1 code PR; then the X154-F2 speed PR, then parts 2-4.
- C2 notes: n 600 x 10 passes; n 1,000 x 20 at about 290 s misses the 2 min bar (X154-F2, second PR).

## Log

One dated entry per step, newest last.

- 2026-12-03: row opened by the scaling review thread; `scope.md` written.
- 2026-12-07: claimed; X154 handed over the byte guard (X154-F1), F2 and F3.
- 2026-12-07: plan rev 1 written (part 1, adaptive TMLE).
- 2026-12-07: X159 routed X159-F5 (projection TMLE holds about nine basis copies) to X141 as part 4.
- 2026-12-07: plan review 1 (amend: 2 blockers, 7 majors); plan rev 2 remediates all of them.
- 2026-12-07: plan review 2 (amend: 1 blocker, 7 majors); plan rev 3 remediates them.
- 2026-12-07: plan review 3 (amend: 0 blockers, 2 majors); plan rev 4 remediates them.
- 2026-12-07: plan review 4 (amend: 0 blockers, 5 majors); plan rev 5 remediates them.
- 2026-12-07: plan review 5 (amend: 0 blockers, 1 major on LARS memory); plan rev 6 caps LARS at q steps.
- 2026-12-07: a default fit at n = 500, p = 14 stalls the lasso (rank-deficient Gram, q = 337, rank 307): one coordinate-descent fallback took 176 s and feature-sign (new and bcf54f01) did not finish in 15 min. Two fixes tried (LARS starts, Cholesky solves); a Fable medium plan for the solver was requested under the project's Fable exception. Captured problem: scratch `cd1.pkl` (not durable).
- 2026-12-07: Fable medium planned the solver fix (`solver-plan-fable.md`): semismooth Newton fallback, 64-step feature-sign cap. Implemented on the code branch (`da833a10`); the stalled problem solves in 0.24 s. Plan review 6 (2 majors: TSQR kept every row, tightness fixture never finished) remediated in rev 7.
- 2026-12-07: plan review 7 (amend: 1 major, last-resort SVD memory); fixed in code `ed2674ed` and plan rev 8.
- 2026-12-07: plan review 8: verdict implement (0 blockers, 0 majors); minors fixed, plan rev 9. Implementation review 1 started.
- 2026-12-07: implementation review 1 (changes requested: 3 majors, 6 minors, 4 nits) and X154's guard review (export `WorkingBasis`); all remediated in code `72027013`. X154's additive-basis cell (976 s library time) profiled: LU solves of the active block; the kept Cholesky factor (`a2564029`) cuts a selection from 199 s to 65 s.
- 2026-12-07: solver sources cited (references.md, adaptive-tmle.md, docstrings; LST Thm 2 for
  non-unique lasso, T13 for dependent columns).
- 2026-12-07: C1 design review 1 (amend: 2 blockers, 7 majors) remediated: hook compares values,
  refusals and completeness, saves mismatch inputs, counts solver paths; fast mutation test;
  plan section 5 and brief rewritten. Hooked-vs-unhooked smoke (2 replicates, `--fresh`): trial
  `python-rows` identical apart from `fit_seconds`, `truth_seconds`, `cell_seconds` (34 rows);
  hook summaries trial 34/34 and selective 4/4 complete, all match, largest coefficient gap
  1.1e-12, dictionary values exact. Implementation review 2 also showed hooked = unhooked on
  five scenarios including `h2_pooled`.
- 2026-12-07: implementation review 2 (2 majors, 3 minors) remediated at `777ea33a`.
- 2026-12-07: implementation review 4 approved; C1 design review 5 ready. C2 so far: n 600 x 10
  paired 5 times with `bcf54f01`: 6.9-7.5 s against 10.2-10.9 s, identical estimates (passes);
  n 1,000 x 20: 290 s, misses the 2 min bar. Profile: feature-sign steps 180 s of 309 (the
  factor's follow 89 s), Newton fallback 59 s, LARS starts 49 s. A step cap of 32 gave 307 s and
  16 gave 695 s (loaded), so remedy (iii) fails; (ii) cannot help, since LARS runs from the top
  of the path. Column removal moved to LAPACK `qr_delete` (`f05b5fe5`, about 3x faster there).
- 2026-12-09 (other subscription's thread): laptop C1 trial at `874e935c` (spooled-write fix
  #1087 and the hook-nesting fix) passed 47,600 of 47,600; selective reached 1,186 of 4,800.
- 2026-12-15: resumed in the cloud. Merged main; added the hook's `shard`, multi-directory
  `summarize` and `compare`; smokes match. C1 design review 6 (amend: 2 blockers, 3 majors)
  remediated at `5134d28c`; plans `tools/wait_run.py` now pushes at the deadline (review 6 B1:
  `--checkpoint-every 60` with `--max-minutes 50` never pushed mid-run in any brief).
- 2026-12-15: design reviews 7 (2 majors) and 8 (1 blocker: plans `.gitignore` drops `*.gz`, so
  checkpoint pushes need `git add -f`; 1 major) remediated; `wait_run.py` keeps its push clock
  across calls and starts no push in a call's last fifth. Docs build (`nox -s docs`) passes.
- 2026-12-16: design review 9 ready; six Sonnet runners ran C1 on `129134cb` (shards: trial
  `269815ae`, `a142a7f5`; selective `3ad2f716`, `4d13d237`, `aea76e7a`, `f9142c1d`). Both studies
  complete and match (`c1/cloud/*-summary.json`). Compare against main: trial 0 keys over
  tolerance; selective 86, attributed to main's drift by 50 hook-free refits at `5535a74b` and
  `129134cb` (`c1/cloud/selective-attribution.json`). Part 1: study moved: none.
