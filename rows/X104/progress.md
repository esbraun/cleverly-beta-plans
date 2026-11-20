# X104 progress

One dated entry per step, newest last.

- 2026-11-14: row opened from Fix-15 PR 2. `DoseResponseResult` and `VariableImportanceResult` have no assessment facade; `EffectCurveResult` (CATE by EP and TMLE) has `CurveDiagnostics` but no sensitivity facade, `assess()` or per-request row resolution; `StructuralNestedMeanResult` has a sensitivity facade but no diagnostics facade or `assess()` (the free `refute()` runs on it). The capability sweep (tests/unit/test_capability_row_sweep.py) cannot ask any of them; their `UNSWEPT` entries in tests/unit/test_sweep_coverage.py name X104. Plan after X101.
- 2026-11-15: note from X106 part K7 (plans #667): `variable_importance(..., keep_fits=False)` keeps no per-candidate fits, and `result.fits` raises `CapabilityError` (API_REDIRECTION, "Run variable_importance again with keep_fits=True."). Any X104 refutation or sensitivity consumer that reads a `VariableImportanceResult`'s fits must refuse a `keep_fits=False` result the same way.
- 2026-11-20: claimed by cloud thread "Deliver roadmap row X104" (X101 closed in plans #736); planning.
- 2026-11-20: plan rev 1 written (`plan.md`); Opus plan review next.
- 2026-11-20: plan review (`plan-review.md`): amend then implement, 2 blockers, 6 majors. Plan rev 2 answers every finding; re-review of rev 2 next.
- 2026-11-20: re-review of rev 2: implement (3 minors r1 to r3, applied in rev 2.1). Implementation next.
