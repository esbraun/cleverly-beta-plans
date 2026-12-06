# X151 progress

## Current state

- State: S1 read 2026-12-06: blocker confirmed, filed X151-F1 (fix table rank 1b, owner X151
  thread), sent to the coordinator. Fix plan comes next for it (needs first-hand theory reads via
  the local research thread); audit C2-C7 continues in parallel.
- The X163 dominant-weight crash is X150-F2 (filed, not refiled). X147-F3 is X147's.
- promises.md first pass and probes p01 to p07 done. Scale route `probes/sampling_route.py`
  smoked on the X145 harness; R0 specs and `run_r0.sh` in Scratch /tmp/audit-X151 (to run next).
- Branches: plans `claude/project-thread-04a0pn`. cleverly-tmle: none yet.
- Open PRs: the plans PR of this branch.
- Running jobs: none. Scratch: /tmp/claude-0/x151-s1 (S1 outputs; delete once the PR merges), /tmp/audit-X151.
- Open decisions: none.
- Next step: X151-F1 fix plan (source request first); R0 cells; remaining C2-C7 probes.
- Pinned cleverly-tmle commit: 7fec4e78. Venv: `uv venv --python 3.13 && uv pip install -e ".[dev]" catboost psutil`.

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-06: thread started; S1 declared (alarm X150-F5); X150-F2 reproduced (dominant weight).
- 2026-12-06: S1 design reviews 1 and 2 (run as is); S1 run, blocker confirmed: X151-F1.
