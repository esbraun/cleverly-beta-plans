# X151 progress

## Current state

- State: audit started early (coordinator, 2026-12-06) for the X150-F5 alarm. Study S1
  (`studies/S1-cluster-mass/`) declared at plans 6b2a458; design review (Opus medium) running.
  Then: run S1 in-thread (about 15 min), read it, send a confirmed blocker to the coordinator.
- The X163 dominant-weight crash (Kish n below 3, raw `ValueError` from `g_bounds='auto'`) is
  already filed as X150-F2 (minor, minors PR). Reproduced at 7fec4e78 with `rows/X163/probes/r08_extreme_weight.py`.
  X151 owns weights, so its weights checks cover it; not refiled.
- X147-F3 (missing cluster id) is X147's fix; not refiled.
- Branches: plans `claude/project-thread-04a0pn`. cleverly-tmle: none (audit makes no code change).
- Open PRs: none.
- Running jobs: none.
- Open decisions: none.
- Next step: S1 design review, then promises.md (C1).
- Pinned cleverly-tmle commit: 7fec4e78. Venv: `uv venv --python 3.13 && uv pip install -e ".[dev]" catboost`.

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-06: thread started; S1 declared (alarm X150-F5); X150-F2 reproduced (dominant weight).
