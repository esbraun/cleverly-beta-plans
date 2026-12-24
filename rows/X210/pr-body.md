## What this changes

Start with the default band evidence in `docs/technical-reference/inference.md`. The same coverage interval can pass both the band calibration check and the pointwise undercoverage check. Neither test measures a difference or isolates the critical value.

## Evidence

On 9,600 matched survival fits, 6,940 covered every truth with both procedures, 1,996 with the band alone, zero with pointwise intervals alone and 664 with neither. The band covered 93.08%, 1.92 percentage points below nominal. The two checks do not test a difference. The observed difference is descriptive. Different transformations prevent attributing it to the cutoff alone.

Shared tests in `test_method_evidence.py` and `test_simultaneous_cells.py` check replicate pairing, coverage indicators, identical and reversed outcomes, threshold boundaries and false attribution in prose. No exemptions, lowered floors or changed red-cell owners. Only documentation changed in the two study modules. All simultaneous coverage consumers are unaffected. No study rerun, registration, evidence regeneration or support change.

The focused pytest selections for joint verdicts, survival pairing and documentation passed 13 tests. GCP passed 1,677 tests across sweep coverage, plotting and simultaneous cells, plus eight focused stacked quantile checks. Independent implementation and statistical reviews cleared the corrected branch.

## Docs

Updated the inference reference and the default simultaneous band, ordinary survival curve and stacked arm-indexed CV-TMLE evidence pages. The stacked page now reports 10,000 multiplier draws and distinguishes the quantile tolerance from the measured offset.

## Checks

- [x] `ruff check .` and `ruff format --check .`
- [x] `mypy`
- [x] Targeted tests above
- [x] `python -m tests.docs_impact --worktree --body-file` without waivers
- [x] `python -m tests.prose` with no unjudged findings
- [x] `nox -s docs`
- [ ] Full test matrix, package and install checks in CI

No generated artifacts or roadmap entries changed.
