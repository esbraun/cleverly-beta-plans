# X158 progress

## Current state

- State: audit. promises.md done; probes p01-p10 run at 4e57880a; F1 (blocker) and F2 (major) filed. Dose-curve smoke alarm A1 (below).
- Branches: plans `claude/project-thread-jed2q1`; cleverly-tmle `claude/project-thread-jed2q1` (no code during the audit).
- Pinned cleverly-tmle commit: main 4e57880a.
- Open PRs: the plans PR of this step.
- Running jobs: none.
- Scratch: /tmp/audit-X158 (delete when the row closes).
- Open decisions: none.
- Alarm A1 (not a finding until a declared study confirms it): `DoseResponseTMLE` with an oracle outcome regression and the registered study's sieve hazard on `common.py:law`, n = 2,000, 200 reps (`p05_smoke.py sieve`): pairs at dose 4 (Kish about 76, `supported` in 154 of 200 fits) cover 0.82 to 0.84, SE ratio 0.75; band joint coverage 0.81. Interior pairs pass.
- Next step: F1 label fix on cleverly-tmle (coordinate with X182, owner of `_support_rows.py`); scale cells (route `probes/dose_route.py`); coverage.md; findings review; F2 plan; A1 study declaration.

## Log

- 2026-12-07: row claimed.
- 2026-12-07: promises.md; probes p01-p10; F1 blocker (T16.dose_identity supported vs registered coverage 0.83-0.86) sent to the coordinator; F2 major (continuous-dose MSM trapezoid vs integral).
