# X168 evidence kept after the row closed

Row X168 (discrete-time survival and competing risks) closed on 2026-12-15. These files outlive it because findings X168-F4 to F7 and rows X136, X137 and X138 still cite them.

- `scale/L0-results.md`: L0 ladders (R0, n, p) for iterated mean, hazard one step and `SurvivalDRTMLE`.
- `scale/R1-results.md`: the CatBoost runner cells (R1, R2, threads, default learners).
- `probes/survival_route.py`: the harness route for `TimeToEvent` (`--route evidence/X168/probes/survival_route.py:build` from this audit folder).
- `probes/p03_sep.py`, `p10_views.py`, `p18_backends.py`, `p22_drift_memory.py`: probes the findings name.

The row's other files are in git history before the close.
