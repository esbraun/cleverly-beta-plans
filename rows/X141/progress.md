# X141 progress

## Current state

- State: claimed 2026-12-07 by thread "Cut adaptive TMLE memory (X141)". Part 1 (adaptive TMLE:
  X154-F1 blocker, X154-F2, X154-F3, and the up-front byte guard, which X154 handed over) is being
  planned. Parts 2 (Riesz direct representer) and 3 (blip kron design) wait for the X155, X159 and
  X165 audit evidence. Part 4 (projection TMLE on wide `interactions(...)` bases, X159-F5, major,
  TRACKER fix row 9e; evidence in `rows/X141/audit-evidence-X159.md` via plans #1423) was routed
  here on 2026-12-07 and is planned after part 1.
- Branches: plans `claude/project-thread-dy0om6`; cleverly-tmle `claude/project-thread-dy0om6`
  at `f05b5fe5`, frozen for C1 as `claude/x141-c1-run` (never moved).
- Open PRs: plans #1445.
- Running jobs: C2 cells in this thread's cloud session (n 10,000 x 20, then 10,000 x 100
  default and additive); C1 items 80 and 81 queued (after X148-F11, about 2026-12-08 17:30Z) for the local thread.
- Open decisions: Eric, ship part 1 now with X154-F2 still over its 2 min bar (n 1,000 x 20
  at about 290 s, from over 28 min) or hold until it passes (decision card, 2026-12-07).
- Next step: C1 locally; C2 records under `rows/X141/comparison/`; C2 runner brief for the
  100k+ cells; docs impact and `nox -s docs`; code PR after C1 passes; F2 solver work.
- Audit evidence: X154's `audit-evidence-X154.md` and findings X154-F1/F2/F3 (plans branch
  `claude/project-thread-0lvstd` until X154's plans PR merges).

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
