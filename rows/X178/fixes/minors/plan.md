# X178 minors (F4 to F7) and the docs nit

Same branch and PR as F1 to F3. Mechanical; reviewed with the F1 to F3 plans.

- **F4** `ValidationReport` (`assessment.py:2229`): add `report(name)` and `reports` exactly as
  `DiagnosticReport` (`:2158`) has them, reading each item's retained report; an unknown name
  raises the same `KeyError` text. Test: `validate().report("support")` is the support report
  on a point fit; an unknown name raises.
- **F5** `_summary/_setup.py:1153`: the failure note's denominator is the declared count
  (successes plus failures). Test: 20 declared, 9 failing prints "9 of 20".
- **F6** `DirectoryCheckpoint.save`/`load` (`validation/simulation.py:277`, `:293`): write
  through the version header of `cleverly._saved_version` (as `serialize.dumps` does) and read
  through it, warning `VersionMismatchWarning` on another version and loading as saved (no
  migration). A payload that is not a replication outcome raises a named `ValueError` naming the
  file. Tests: mismatch warns once and resumes; a stranger payload raises the named error.
- **F7** `_cached`: return a copy of a stored non-frame answer on every return (hit and miss),
  so a caller's edit never reaches the filed answer. `copy.deepcopy` with a memo that keeps the
  objects the byte counter stops at (fitted learners, estimators, data containers, results) by
  reference. Measure the copy at R0 for `support`, `nuisance_models`, `influence`,
  `score_equations`, `validate`, `assess`; if any copy exceeds 5 % of its operation's time,
  switch that report type to read-only fields (`MappingProxyType`, read-only arrays) instead.
  Test: `p14` (edit the returned `effective_sample_size`; the next `support()` and an uncached
  `validate()` read the original).
- **nit**: add `correction_check`, `CorrectionCheck` and `summarize_replications` to the API
  autosummary in `docs/api/sensitivity-validation.md`.
