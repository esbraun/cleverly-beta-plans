# X178 minors (F4 to F7) and the docs nit

Same branch and PR as F1 to F3. Mechanical; reviewed with the F1 to F3 plans.

- **F4** `ValidationReport` (`assessment.py:2229`): add `report(name)` and `reports` exactly as
  `DiagnosticReport` (`:2158`) has them, reading each item's retained report; an unknown name
  raises the same `KeyError` text. Test: `validate().report("support")` is the support report
  on a point fit; an unknown name raises.
- **F5** `_summary/_setup.py:1153`: the failure note's denominator is the declared count
  (successes plus failures). Test: 20 declared, 9 failing prints "9 of 20".
- **F6** `DirectoryCheckpoint.save`/`load` (`validation/simulation.py:277`, `:293`): each file
  is one pickled mapping `{"format", "cleverly_version", "outcome"}`. A load on another version
  warns `VersionMismatchWarning` (through `warn_on_version_mismatch`) once per checkpoint
  instance and version, and loads as saved. A file that is not that mapping, or whose outcome
  is not a replication outcome, raises a named `ValueError` naming the file (no path for older
  files). Tests: a mismatch warns once over several files and resumes; a stranger payload
  raises the named error.
- **F7** `_cached`: return a copy of a stored non-frame answer (hit and miss), so a caller's
  edit never reaches the filed answer; an unfiled answer (F1) is returned as is. `copy.deepcopy`
  with a memo that keeps fitted learners, estimators, data containers and results by
  reference. `_invoke` files the alias with the stored object, not the copy. The identity tests
  `test_generated_outcome_refutation.py:755`, `test_simulated_confounding_incremental.py:168`,
  `test_weight_calibration.py:1328` become equality plus one cache entry. Measure the copy at
  R0 and at 1M rows for the largest answers (the omitted-variable elements); if a copy exceeds
  5 % of its operation's time, that report type gets read-only fields instead. Tests: `p14`; a
  deepcopy of every answer the `_fill` sweep files over a few `KINDS`.
- **nit**: add `correction_check`, `CorrectionCheck` and `summarize_replications` to the API
  autosummary in `docs/api/sensitivity-validation.md`.
