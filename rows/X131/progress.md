# X131 progress

## Current state

- State: Part A plan rev 5, review loop closed (review 4: implement, minors fixed). Implementation in progress on cleverly-tmle `claude/project-thread-p97afc`. Sources: `sources.md` (Haider), `sources-2.md` (Austin 2020, Andres 2018), `sources-3.md` (Gerds and Schumacher via Mogensen et al. 2012).
- Thread: "Add survival nuisance calibration (X131)" (cmsg_01SGEzGjUnRawkmyRzYxJfL9Pf6VZTcRz1RuYVdsS9fkNr).
- Branches: plans and cleverly-tmle `claude/project-thread-p97afc` (no code yet).
- Open PRs: none.
- Running jobs: none.
- Open decisions: Eric card 2026-12-02: omitted-interaction cells as blind-spot readings (recommended) vs gated at n~15,000 vs dropped; plan proceeds on the recommendation.
- Next step: implementation (storage, `_pit.py`, report, plot, assessment, registry axis, tests, roadmap section), then implementation review.

## Log

One dated entry per step, newest last.

- 2026-11-30: row proposed from the X130 survey (`rows/X130/survey.md`).
- 2026-12-02: Eric approved the split; row claimed and queued.
- 2026-12-02: thread started; sources-2 and sources-3 read locally (#1251, #1252); Part A plan rev 1 (interval-form PIT, null-centred Wald with merged low bins, descriptive IPCW time-t table, study survival-calibration-continuous ~26 CPU-h).
- 2026-12-02: plan review 1 (amend then implement; 5 majors, 8 minors, 4 nits); rev 2 adopts all.
- 2026-12-02: plan review 2 (amend; 1 major R1 scope axes, 6 minors, 3 nits); rev 3 adopts all.
- 2026-12-02: plan review 3 (amend; 2 majors N1 containment literal, N2 event-count axis); rev 4 adopts all.
- 2026-12-02: plan review 4: implement (0 blocker, 0 major, 3 minors, 2 nits); rev 5 fixes them; loop closed.
