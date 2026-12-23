# X276 progress

## Current state

- State: plan rev 4 is implemented on cleverly-tmle `claude/project-thread-kffe3v`: code, tests
  and docs. No study runs.
- Next step: implementation review ([review](implementation-review.md)), remediation, then open
  the PR with [pr-body.md](pr-body.md).
- Open PRs: none. Running jobs: none. Open decisions: none.

## Log

- 2026-12-23: implemented. ruff, mypy, `sphinx-build -W`, prose and docs_impact pass; the new
  module (40 tests) and the related modules of plan section 5 pass.
- Difference from the plan: T7 compares the replays' statuses through `_refit_bound`, because the
  curve's frame holds no status column.
- The placebo test of T8 is not vacuous: hazard `LTMLE` reads "passed" on the same panel (X320).

## Probes

`probes/proto.py <case> <0|1>` compares native, empty-guard and corrected fits, without (0) or with (1)
a monkeypatched fix. Cases: `declared`, `trunc`, `boundary`, `insample`, `treatonly`. Its patch
is of plan rev 1: it withholds at a constant node when all is declared, which rev 2 reversed.
`probes/node1.py` builds the partly declared wide panel of F3. Both import `probes/probe.py`, and
expect the clone at `/home/user/cleverly-tmle` and these files in `/tmp/x276`.
