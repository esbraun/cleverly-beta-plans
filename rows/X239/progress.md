# X239 progress

## Current state

- **State:** code, study, registration, docs and all reviews are done. The study passed (159 of 159 gated cells).
- **Branches:** cleverly-tmle `claude/project-thread-mj4wt2`, on main with X221 and X217.
- **Open PRs:** the cleverly-tmle PR from that branch; its body is [pr-body.md](pr-body.md).
- **Running jobs:** none. `Scratch:` branches `claude/x239-run` (cleverly-tmle) and `claude/x239-run-ckpt` (plans); delete both
  after the merge.
- **Open decisions:** none.
- **Next step:** drive the PR's checks to green, merge it with a merge commit, then retire the row.

## Notes for the implementer

- At the parent study's n = 2,000 every estimate already reads experimental (F44). Test labels at n = 4,000.
- Arm codes on the three-arm law: high 0, low 1, mid 2.
- A saturated outcome regression makes the fluctuation about zero on these laws. Do not use it alone to test targeting.
- The check in `support_for` must run on point rows only. Without that condition X221's longitudinal labels all turn
  experimental; a reviewer's prototype confirmed it.
- Read a registry rule before relying on it. `robustness_verdicts` accepts an SE ratio from 0.1 to 10, and
  `calibration_verdicts` reads no bias.
