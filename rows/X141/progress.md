# X141 progress

## Current state

- State: claimed 2026-12-07 by thread "Cut adaptive TMLE memory (X141)". Part 1 (adaptive TMLE:
  X154-F1 blocker, X154-F2, X154-F3, and the up-front byte guard, which X154 handed over) is being
  planned. Parts 2 (Riesz direct representer) and 3 (blip kron design) wait for the X155, X159 and
  X165 audit evidence. Part 4 (projection TMLE on wide `interactions(...)` bases, X159-F5, major,
  TRACKER fix row 9e; evidence in `rows/X141/audit-evidence-X159.md` via plans #1423) was routed
  here on 2026-12-07 and is planned after part 1.
- Branches: plans `claude/project-thread-dy0om6`; cleverly-tmle `claude/project-thread-dy0om6`
  at `a2564029` (part 1 implemented; implementation review 1 remediated; C1 hook
  `tests/canonical/atmle_equivalence.py` written).
- Open PRs: plans #1445 (plans-check queued; Actions stalled).
- Running jobs: in this thread only (C1 two-replicate smoke, F2 profile of the additive cell).
- Open decisions: none.
- Next step: implementation review 2; C1 smoke read, study design review, runner briefs; C2
  cells including 10k and 100k x 100 on `WorkingBasis(interactions=False)` (X154's F2 check);
  docs. Papers Li-Sun-Toh 2018 and Rockafellar 1976 are with the local research thread (gate the
  docs entry).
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
