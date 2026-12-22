# X239 progress

## Current state

- **State:** the library change, its tests and docs are done, and the study is declared and not run. Three implementation
  reviews and two design reviews are done; the last of each found no blocker, major or should-fix. The study waits for its run:
  [brief-run.md](brief-run.md).
- **Branches:** cleverly-tmle `claude/project-thread-mj4wt2`, on a merge of X221 (PR #1264) and X217 (PR #1259).
- **Open PRs:** none.
- **Running jobs:** none. `Scratch:` none.
- **Hold:** open no cleverly-tmle PR until #1259 and #1264 are in main and the coordinator says that the 0.2.12 release
  checks are green.
- **Open decisions:** none.
- **Next step:** when the runner reports, merge `claude/x239-run`, read the study by its declared reading, declare each passed
  target on its D10 row, register the study and write its evidence page (plan section 5, design review 1 N2 and N3).
- **For the PR body:** shared edits are `SE_CONTROL_SIDES["untargeted_control"]` in `property_verdicts.py`, its pin in
  `test_evidence_framework.py`, and two entries in `tests/tiers.py`. Every estimate, standard error and interval is
  bit-identical to the base on 116 outputs (review 1).
  Docs waivers: `technical-reference/replicate-weights.md`, `user-guide/longitudinal.md`, `longitudinal-plans.md`,
  `longitudinal-estimators.md` and `user-guide/results-assessment.md`.

## Notes for the implementer

- At the parent study's n = 2,000 every estimate already reads experimental (F44). Test labels at n = 4,000.
- Arm codes on the three-arm law: high 0, low 1, mid 2.
- A saturated outcome regression makes the fluctuation about zero on these laws. Do not use it alone to test targeting.
- The check in `support_for` must run on point rows only. Without that condition X221's longitudinal labels all turn
  experimental; a reviewer's prototype confirmed it.
- Read a registry rule before relying on it. `robustness_verdicts` accepts an SE ratio from 0.1 to 10, and
  `calibration_verdicts` reads no bias.
