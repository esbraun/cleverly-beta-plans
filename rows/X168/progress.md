# X168 progress

## Current state (2026-12-07 17:30Z)

- 2026-12-11: **F1 and F3 merged** (cleverly-tmle #1146, f3f17919): the study route's step_bound refusal beside targeting='one_step' names targeting= (H13 under survival_model='hazard'); the survival guide row says a contrast loses its interval. F2 was fixed in #1116, F5 in X137 #1130. **All X168 findings are fixed.** Row close waits only on X136/X137/X138 moving or dropping their references to `scale/` and `probes/` files.

- 2026-12-10: **F7 merged** (cleverly-tmle #1085, 828bb2c7) and **F4 merged** (#1104, 81851842: hazard fits read every unit at risk for the positivity check). Remaining: F5 (owner X137), minors F1-F3 PR.


- Audit thread "Audit discrete-time survival and competing risks". Probe venv `/home/user/venv`
  (`pip install -e "cleverly-tmle[dev]"` plus catboost, psutil); probes in `rows/X168/probes/`.
- Done: C1 to C7 and T9 ([coverage.md](coverage.md)). The CatBoost runner cells (R1, R2, threads,
  default) are read in [scale/R1-results.md](scale/R1-results.md); `SurvivalDRTMLE` ladders are in
  [scale/L0-results.md](scale/L0-results.md). Evidence went to X137, X136 and X138.
- Findings: X168-F1, F2 (minor), F3 (nit), F4 (major, after X163-F4), F5 (major, owner X137), F6
  (fixed, #1021), F7 (major, `SurvivalDRTMLE` memory, owner this thread; reviewed, see
  `findings-review-1.md`).
- Next: F7 fix plan (`fixes/F7/`), then review, code and PR; F4 after X163-F4; minors PR.
- Scratch: /tmp/audit-X168 (delete once F7's fix no longer needs the ladder records).

## Scale (C6), started 2026-12-06 22:45Z

- Scratch: /tmp/audit-X168 (data and records; delete when the tables are committed).
- Route: `probes/survival_route.py` (TimeToEvent, 20 intervals, iterated mean or hazard one step).
- Pilot: n 10k x p 100, L0, iterated mean, cross-fitted: wall 10.5 s, overhead 8.4 s, peak 0.40 GB,
  1,200 fits = planned.
- L0 ladders (R0, n, p) for both models and pooled R0 cells done 2026-12-07; guard predictions read at `max_memory_bytes=1`; cProfile cells at 30k.
- R1, R2, threads, default: runner brief `brief-scale-R1.md`, sent to the coordinator; results land in `scale/R1-results.md`.
