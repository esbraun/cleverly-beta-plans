# X239 progress

## Current state

- **State:** the plan phase is done. [plan.md](plan.md) rev 4 is reviewed: review 3 found no blocker or major. No library
  code is written.
- **Branches:** none with commits in cleverly-tmle. Implementation starts from a merge of X221
  (`claude/project-thread-q1n3cw` @ 16e88466) and X217 (`audit/x217` @ 7c274e0354b), which merge without a conflict, or
  from main once both are in.
- **Open PRs:** none.
- **Running jobs:** none. `Scratch:` none.
- **Hold:** open no cleverly-tmle PR until the 0.2.12 release PR (#1260), #1259 and X221's PR A are in main.
- **Open decisions:** none.
- **Next step:** section 8 of the plan, step 1: merge the two branches, then write the failing tests of section 4.
  The study needs a design review, then a brief for a run-only session (about 4.5 CPU-hours).

## Notes for the implementer

- At the parent study's n = 2,000 every estimate already reads experimental (F44). Test labels at n = 4,000.
- Arm codes on the three-arm law: high 0, low 1, mid 2.
- A saturated outcome regression makes the fluctuation about zero on these laws. Do not use it alone to test targeting.
- The check in `support_for` must run on point rows only. Without that condition X221's longitudinal labels all turn
  experimental; a reviewer's prototype confirmed it.
- Read a registry rule before relying on it. `robustness_verdicts` accepts an SE ratio from 0.1 to 10, and
  `calibration_verdicts` reads no bias.
