# X151 progress

## Current state

- State: audit started early (coordinator, 2026-12-06) for the X150-F5 alarm. Study S1
  (`studies/S1-cluster-mass/`) declared, design reviews 1 and 2 done (run as is), declaration at
  plans 8d9ec14. Running in-thread: `bash /tmp/claude-0/x151-s1/run.sh` (16 cells x 1,000, resumable;
  Scratch: /tmp/claude-0/x151-s1). Then `python analyze.py /tmp/claude-0/x151-s1`, commit the table
  as `studies/S1-cluster-mass/result.md`, send a confirmed blocker to the coordinator.
- promises.md first pass and probes p01 to p07 done. Scale route `probes/sampling_route.py`
  smoked on the X145 harness; R0 specs and `run_r0.sh` in Scratch /tmp/audit-X151 (run after S1, so
  timings are unloaded).
- The X163 dominant-weight crash (Kish n below 3, raw `ValueError` from `g_bounds='auto'`) is
  already filed as X150-F2 (minor, minors PR). Reproduced at 7fec4e78 with `rows/X163/probes/r08_extreme_weight.py`.
  X151 owns weights, so its weights checks cover it; not refiled.
- X147-F3 (missing cluster id) is X147's fix; not refiled.
- Branches: plans `claude/project-thread-04a0pn`. cleverly-tmle: none (audit makes no code change).
- Open PRs: none.
- Running jobs: S1 (above).
- Open decisions: none.
- Next step: read S1; run R0 cells; remaining C2-C7 probes.
- Pinned cleverly-tmle commit: 7fec4e78. Venv: `uv venv --python 3.13 && uv pip install -e ".[dev]" catboost`.

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-06: thread started; S1 declared (alarm X150-F5); X150-F2 reproduced (dominant weight).
