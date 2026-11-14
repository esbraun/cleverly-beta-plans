# X104 progress

One dated entry per step, newest last.

- 2026-11-14: row opened from Fix-15 PR 2. `DoseResponseResult` and `VariableImportanceResult` have no assessment facade; `EffectCurveResult` (CATE by EP and TMLE) has `CurveDiagnostics` but no sensitivity facade, `assess()` or per-request row resolution; `StructuralNestedMeanResult` has a sensitivity facade but no diagnostics facade or `assess()` (the free `refute()` runs on it). The capability sweep (tests/unit/test_capability_row_sweep.py) cannot ask any of them; their `UNSWEPT` entries in tests/unit/test_sweep_coverage.py name X104. Plan after X101.
