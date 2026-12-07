# X168 progress

## Current state (2026-12-07 03:30Z)

- Audit thread "Audit discrete-time survival and competing risks". Pinned cleverly-tmle `main`
  7fec4e78. Probe venv: `python -m venv venv && pip install -e "cleverly-tmle[dev]"`; probes run
  from `rows/X168/probes/`. Harness venv: `uv sync --locked --extra dev` plus catboost, psutil.
- Done: C1 to C5, C7, T9 ([coverage.md](coverage.md)); C6 L0 ladders, pooled cells and the guard
  check ([scale/L0-results.md](scale/L0-results.md), [X137 evidence](../X137/audit-evidence-X168.md)).
- Findings: X168-F1, F2 (minor), F3 (nit), F4 (major, fix table 3b, after X163-F4), F5 (major,
  memory, owner X137), F6 (major, the memory guard ignores pooling, owner this thread); X163-F4
  and X163-F1 also seen.
- Running: runner for R1, R2, threads, default (`brief-scale-R1.md`), results to
  `scale/R1-results.md`, report to this thread.
- X168-F6 fixed: cleverly-tmle #1021 merged 2026-12-07 (main 519ab466); plan and calibration in `fixes/F6/`.
- Next: F4 fix (after X163-F4); minors PR;
  read the runner's tables (overhead verdict against half the R1 learner time); `SurvivalDRTMLE`
  at R0 as a runner follow-up.

## Scale (C6), started 2026-12-06 22:45Z

- Scratch: /tmp/audit-X168 (data and records; delete when the tables are committed).
- Route: `probes/survival_route.py` (TimeToEvent, 20 intervals, iterated mean or hazard one step).
- Pilot: n 10k x p 100, L0, iterated mean, cross-fitted: wall 10.5 s, overhead 8.4 s, peak 0.40 GB,
  1,200 fits = planned.
- L0 ladders (R0, n, p) for both models and pooled R0 cells done 2026-12-07; guard predictions read at `max_memory_bytes=1`; cProfile cells at 30k.
- R1, R2, threads, default: runner brief `brief-scale-R1.md`, sent to the coordinator; results land in `scale/R1-results.md`.
