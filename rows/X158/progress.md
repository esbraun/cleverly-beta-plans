# X158 progress

## Current state

- State: audit plus fixes. F1 label fix on cleverly-tmle `claude/x158-f1` (implementation review running). F2 plan Rev 1 at `fixes/F2/plan.md` (plan review running). Scale ladder L0 n = 10k/30k/100k, p = 100 running in scratch.
- Branches: plans `claude/project-thread-jed2q1`; cleverly-tmle `claude/project-thread-jed2q1` (no code during the audit).
- Pinned cleverly-tmle commit: main 4e57880a.
- Open PRs: the plans PR of this step (F2 plan).
- Running jobs: F2 part A plan review (round 4), A1 design review 2, L0 scale ladder (/tmp/audit-X158/cells).
- Scratch: /tmp/audit-X158 (delete when the row closes).
- Open decisions: none.
- Alarm A1 (not a finding until a declared study confirms it): dose-curve pairs at dose 4 read `supported` (sample Kish about 76) but cover 0.82-0.84, SE ratio 0.75 (`p05_smoke.py sieve`). Design review 1 traced it to the label's sample Kish under heavy-tailed weights (population Kish 29-33, below the floor; `probes/p14_*`). Study plan `studies/A1-plan.md` Rev 2 awaits design review 2.
- Next step: open F1 PR after review (tell X182 the number); remediate F2 plan review, then implement; read scale cells; coverage.md; minors F3-F5; findings review; A1 study declaration.

## Log

- 2026-12-07: F2 plan Rev 1 written; F2 finding gains the 41-dose-grid control (SE ratio 0.97 to 1.01).

- 2026-12-07: row claimed.
- 2026-12-07: promises.md; probes p01-p10; F1 blocker (T16.dose_identity supported vs registered coverage 0.83-0.86) sent to the coordinator; F2 major (continuous-dose MSM trapezoid vs integral).
