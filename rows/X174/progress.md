# X174 progress

## Current state

- State: implementation phase. F1 and F2 fixed in cleverly-tmle #1136 (branch
  `claude/project-thread-ha1ck1`), implementation review done (no blocker or major; five minors
  and a nit fixed). CI running; admin-merge on green.
- Branches: tmle and plans `claude/project-thread-ha1ck1`; R1 runner `claude/x174-r1-runner`
  (prunable).
- Running jobs: none. Scratch: none. Open decisions: none.
- Next step: merge #1136, then `tools/plans.py close-row X174 --prs "#1136"` in this plans PR.

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-10: audit run by thread "Deliver audit row X174" (claim moved from "Work through
  unclaimed audit rows", which owns X152 and X160 only). promises.md (19 promises), probes
  p01-p09, coverage.md, findings X174-F1 and X174-F2, scale evidence
  `rows/X143/audit-evidence-X174.md`. Opus findings review: asked for the evidence file, a capped-z
  check (became F2), an R1 usability class (R1 runner; the library states the cost up front, so
  any class is information), a resume probe (p08, holds), and the F1 study consequence (amended).
- 2026-12-10: plans #1555 merged the audit. R1 runner finished (branch `claude/x174-r1-runner`
  18b3e8a); its table is folded into the evidence: per refit 0.96-0.99x, peak 2.75 GiB, refits
  equal planned, default `refute(fit)` about 15-23 h at R1 (information, no finding). Base LTMLE
  1M memory note handed to X137 through the coordinator.

- 2026-12-11: implementation thread "Implement X174 minor fixes". F1: checkpoint the shared
  generator's draws by its state (key = hash of the state before a draw, record = state after),
  so a resume replays the same draws; result-neutral, no regeneration (chosen over per-draw seeds,
  which would change every reading for no statistical gain, and over a warning, which leaves the
  loss). F2: label the inverted-interval z, flag the cap, print the distance in standard errors.
  Opus medium implementation review: no blocker or major, all minors fixed. cleverly-tmle #1136.
