## What this changes

`LTMLE(survival_model="hazard", ratio_trim=q)` now fits instead of refusing (R-d1 is gone). The
hazard clever weight caps every per-node factor $q_{r,s}(a)/\{g_s(a)\,c_s\}$ at the regimen's
`lmtp` threshold $Q_q$, read from the same matrix of observed per-node ratios as the
iterated-mean fit, at every arm and path slot, and composes the capped product with `g_bounds`
through the shared `bound_implied` composition. Under a binding trim each regimen is targeted by
its own walk on both algorithms, so a regimen's limit does not depend on its co-targets; `msm=`
keeps one joint walk, and a fit whose trim binds for no regimen returns the shipped fit bit for
bit. A trimmed fit takes the `trimmed_ratio_plugin` status (point estimate and plug-in diagnostic,
no interval: F30). A `Separable` regimen with `ratio_trim=` is refused
(`SEPARABLE_RATIO_TRIM_REFUSAL`). The path engine's memory guard and the H17 cap count the
trimmed arrays.

Read `src/cleverly/longitudinal/ratio_trim.py` (`trimmed_level_weights`) first, then the hazard
switch in `src/cleverly/longitudinal/estimator.py` (`_run_hazard`).

The new registered study `option-ratio-trim-hazard` backs the point-only support rows `G65`:
single cause, one baseline treatment over three nodes, static and known-policy regimens, both
algorithms, in sample and cross-fitted. `G65` pins no learner class: the study's hazard learner is
a test-only class, and a support row compares learner classes by identity, so the rows cover the
composition and their limit text states that the claim holds only with consistent hazards, as the
other hazard rows (`G63`) do.

## Evidence

- Study `option-ratio-trim-hazard`, declared before any run, design-reviewed, then piloted on
  1,000 draws (summary `tests/studies/option_ratio_trim_hazard_pilot.csv`; the pre-read kept
  R = 1,200, below the cap of 4,600) and run at R = 1,200, n = 2,000 (commits `dc1e5cda` pilot,
  `7a70fa58` run, driver exit 0, clean tree, 37 min on 4 cores). All 57 property cells and the
  primary row pass. The 8 point cells read standardized bias 0.08 to 0.10; the 4 trimmed W-blind
  controls read -3.09 to -3.10 SD, each equivalent to its exact limit of -0.0428; the 4 untrimmed
  W-blind fits are unbiased.
- Exact-law witnesses and mutation controls in `tests/unit/test_option_ratio_trim_hazard_witness.py`
  and hand constructions in `tests/unit/test_longitudinal_ratio_trim_hazard.py` (later-node cap,
  slot future mass, per-regimen walks, the no-op, the refusals and the operations).
- No other study is regenerated: untrimmed fits are bit-identical to the shipped code.
- Shared-test edits, each needed by the registration: `tests/studies/evidence/registry.py` (the
  record), `tests/studies/evidence/document.py` (the three hazard families and the per-node share
  cells in the generated tables), `tests/studies/support_cases.py` (the `G65` cases),
  `tests/unit/test_support_rows.py` (the `G65` option), `tests/unit/test_method_evidence.py` (the
  study's shared-draw families), `tests/canonical/clause-bindings.csv` (the four witnesses the
  binding search found for the study), and the capability sweep and plot matrix kinds for a
  trimmed hazard fit.

## Docs

Updated: `docs/technical-reference/longitudinal-tmle.md` (a "Ratio trimming on the hazard path"
subsection, the H17 bytes, the separable refusal in place of R-d1),
`docs/technical-reference/scope-and-refusals.md` (R-d1 removed, the separable row, `G65`),
`docs/technical-reference/inference.md`, `docs/technical-reference/evidence.md`,
`docs/technical-reference/index.md`, the new
`docs/technical-reference/method-evidence/option-ratio-trim-hazard.md`, its grid row, index entry
and red-cell line, `docs/architecture-invariants.md`, `docs/user-guide/longitudinal-estimators.md`,
`docs/references.md` (Petersen et al. 2012, Gruber et al. 2022), `docs/roadmap.md` and
`docs/roadmap-delivered.md` (X80 delivered).

Docs-waiver: docs/user-guide/assessment.md: names no trim or hazard refusal, still accurate
Docs-waiver: docs/user-guide/longitudinal-plans.md: its trimming sentence concerns outcome bounds, not ratio trims
Docs-waiver: docs/user-guide/longitudinal.md: only links the trimming section, which is updated
Docs-waiver: docs/user-guide/methods-learners.md: only links the trimming section, which is updated
Docs-waiver: docs/user-guide/survival-competing-events.md: states no ratio trim rule or refusal
Docs-waiver: docs/user-guide/survival-fitting.md: states no ratio trim rule or refusal
Docs-waiver: docs/user-guide/survival.md: states no ratio trim rule or refusal

## Checks

- [x] `ruff check .` and `ruff format --check .` pass
- [x] `mypy` passes
- [ ] `pytest -q -n auto --dist loadgroup` passes (CI runs the full suite; targeted tests ran locally)
- [x] `python -m tests.docs_impact` passes: every affected page is updated, or waived above with a reason
- [x] `python -m tests.prose` findings are fixed, or carry `accepted: <reason>` in `tests/prose-report.md`
- [x] `nox -s docs` passes, if a document or a docstring changed
- [ ] `python -m build`, strict Twine validation, archive checks, and clean install checks pass (CI)
- [x] regenerated artifacts carry matching manifest hashes and line-feed endings
- [x] `docs/roadmap.md` is updated: a delivered item leaves it with a row in `docs/roadmap-delivered.md`, and a new item takes a topic row and a tier
