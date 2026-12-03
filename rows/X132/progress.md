# X132 progress

## Current state

- State: in progress; thread "Deliver roadmap row X132" (cmsg_01SGEzGjUnRawkmyRzYxJfL96qY4mi2acJzTnZHKi2GtCi). Part A plan rev 7 (`plan.md`) final (review 6: implement). Implementation next on cleverly-tmle `claude/project-thread-nzzhpp`. Open decision: Eric card on CTMLE selected propensity (numbers only recommended). Q8 decided: null band (Eric 2026-12-03). Scope `rows/X132/scope.md`.
- Branches: plans and cleverly-tmle `claude/project-thread-nzzhpp` (no code yet).
- Open PRs: none.
- Running jobs: none.
- Open decisions: Eric card on CTMLE selected propensity (Q1).
- Next step: land plan rev 1 on plans main, then Opus plan review.

## Log

One dated entry per step, newest last.

- 2026-11-30: row proposed from the X130 survey (`rows/X130/survey.md`).
- 2026-12-02: Eric approved the split; row claimed and queued.
- 2026-12-03: thread started (X5 PR 2 merged at 475340fe, unblocking Part C's mediation); Part A plan rev 1 started.
- 2026-12-03: Part A plan rev 1 (binned inverse-weight moment test per arm and mechanism, null-centred Wald with cluster cross terms; delta-method intervals on covariate_balance SMDs; storage complete, one K-arm column defect in `_at_realised_treatment` fixed in row; P0 pilot 1 CPU-h, study 2 CPU-h, slope-warning regeneration 4 CPU-h).
- 2026-12-03: plan review 1 (amend then implement; 4 majors, 9 minors, 2 nits); rev 2 adopts all 15.
- 2026-12-03: plan review 2 (amend; 2 majors: balance oracle size 0.067, B2L/C3b could not fail); rev 3 adopts all 8: balance rows tested against the SMD's exact redraw null (null band + p-value), B2L/C3b on non-term functions, default-library reading C5, budget 12 CPU-h.
- 2026-12-03: plan review 3 (amend; 4 majors: exactness only on fixed scores, clustered cell, cost/memory, seeding); rev 4 adopts all 9 (redraw kept: conservative on learned scores at no measured power cost; B2C cell; batched draws with a work cap; random_state via resolve_assessment_seed).
- 2026-12-03: plan review 4 (amend; 1 major: work cap emptied bands on large data); rev 5 adopts all 6 (normal null-form fallback above the cap, gated in P0-h at n=10^5; integer finding rule; BALANCE_TAG).
- 2026-12-03: plan review 5 (amend; 2 majors: fallback centre witness, fallback cell); rev 6 adopts all 9 (bound-0.05 centre witness with centred-at-0 mutation; cell B2N; references normal_clustered/normal_large; budget 15 CPU-h).
- 2026-12-03: plan review 6: implement (0 blocker, 0 major, 4 minors, 2 nits); rev 7 folds them; review loop closed. Implementation proceeds on the recommended answers to Q1 (CTMLE numbers only) and Q8 (null band) while Eric's cards are open.
