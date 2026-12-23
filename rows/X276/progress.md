# X276 progress

## Current state

- State: plan rev 4 is final. Three reviews; the last found no blocker or major. Nothing is
  implemented.
- Branches: none in cleverly-tmle. Start one from main (the plan's anchors are at `8777b639`).
- Open PRs: none. Running jobs: none. Open decisions: none.
- Next step: implement section 4 of [plan.md](plan.md), then its tests, then docs. No study runs.
- Overlap: section 9 of the plan. Read it again if #1269 or #1273 has merged.

## Probes

`probes/proto.py <case> <0|1>` compares native, empty-guard and corrected fits, without (0) or with (1)
a monkeypatched fix. Cases: `declared`, `trunc`, `boundary`, `insample`, `treatonly`. Its patch
is of plan rev 1: it withholds at a constant node when all is declared, which rev 2 reversed.
`probes/node1.py` builds the partly declared wide panel of F3. Both import `probes/probe.py`, and
expect the clone at `/home/user/cleverly-tmle` and these files in `/tmp/x276`.
