# X166 evidence kept after the row closed

Row X166 (g-formula and the sequential baselines: `GComputationMethod`, `IPWMethod`, `ParametricGFormulaMethod`, `ParametricGFormula`, `SequentialGComputation`, `SequentialIPW`, and the longitudinal MTP memory guard) closed on 2026-12-16. These files outlive it because findings X166-F1 to F9 and X146-F9, and the X137 and X142 evidence files, cite them.

- `coverage.md`: the plan's section 2 and 3 checklist with a verdict per item.
- `promises.md`: the promises the audit checked.
- `probes/`: the probes the coverage file and the findings name; `probes/scale/` holds the X145 harness routes for the R0 and 20k x 100 cells.
- `X146-F9-repro.py`: the X146-F9 repro (fixed by cleverly-tmle #1084).
- `fixes/F1/plan.md`: the F1 fix plan (cleverly-tmle #1158).
- `fixes/F8/`: the F8 plan and the GLM allowance runner (`run/`: cells, driver logs and every cell record, base, check, final and the ten four-regimen cells). The records the guard is fitted on are copied into cleverly-tmle `tests/diagnostics/x106_j2d_memory/glm/allowance.jsonl` (#1166).

Fixes: F1 #1158, F9 #1163 (R0 100k x 100: 8.15 GB, 21.9 designs before; 2.45 GB, 4.6 designs after), F8 #1166, minors F2, F3, F4, F6, F7 #1162. F5 was merged into X182-F4. The row's progress and scope are in git history before the close.
