Needs another review — X316 Wave A primary and displaced interval stage.

0 blockers, 1 major, 0 minors, 0 nits. Library through `890f30741f4`, limited to `b6e56ff2a6d`, `890f30741f4`, `3ad68fdb34a`, `314156adf3c`, `8212d6f4a81`. Plan and inventory revision 2 at `2d3e1d1bfac1` and second plan review. No launch or merge approval.

## Verified, no finding

- Eight single-size records score 63 risks (30 weighted, 18 G14, 6 G17, 9 G31 three-arm). No differences or rung pooling. Each wrapper binds its own record, truth, configuration and replay. The single scenario gives spawn key (0, replicate) in both seed paths. The tests check all 12,800 primary seeds and distinct resampling roots. The 1,600 draws, 1% failure bound and unchanged primary margins match §5.3. Reporting retains scored cells.
- One fit per key. G15 averages first-step predictions with normalized empirical weights (the fixture gives 0.40 versus 0.35), hazard fits use indexed initial levels, and `canonical_ltmle.regimen_rows` reads the named released estimate and endpoints on the identity scale. The mocked thrown floating-point failure removes the entire vector and leaves the original IDs and seed. A structural mismatch correctly stops the run.
- Displacement adds twice the root-n law SD divided by sqrt(n) to both endpoints. Source values, width, inclusive coverage, exclusion of zero, cell/replicate joins and recorded gaps are checked. A mocked 0.001 increase in the shifted upper endpoint failed integrity validation. The study-local S2 clause and strict upper limit agree with the summary. Independently summing binomial masses at p = 0.92 gives lower tails 0.002759 and 0.005337 at 172 and 173 of 200, and 0.004773 and 0.005534 at 4,366 and 4,367 of 4,800. With 172 hits in 199 survivors the missing hit can reverse the verdict, as tested.
- Both shared edits are needed. `tests/tiers.py` assigns declaration and control checks to ONCE and keeps support and truth checks on every interpreter despite study imports. `tests/docs_map.py` adds a longitudinal reference gate for both modules, an evidence cross-reference and two inventory/evidence guards. No narrowing, exemptions, weaker floors, red acceptance, support or nuisance tracking, learner changes or plot changes. List both edits in the eventual PR.

## Finding

1. **Major** — `tests/studies/canonical_curve_levels.py:139–145`, calling `tests/studies/curve_levels.py:254–255`. A returned numerical failure aborts the run before whole-fit accounting. I combined the design test's G15 report with the primary fixture's data, fits and parameter index and mocked both draw and fit. Setting the first released SE to zero or independently setting the first initial prediction to NaN made `draw_and_fit(replicates=1, n=2000, n_jobs=1)` propagate a plain study `ValueError` in each case. `src/cleverly/validation/_failures.py:85–92` excludes those errors and `tests/studies/evidence/replication.py:405–419` rethrows before row validation. The owner's invalid-result path would account for a nonpositive SE. The thrown-error fixture mocks extraction and misses this case. The same extractor is used by the calibration worker. Separate returned numerical failures from configuration, target and vector errors. Route only the former through whole-key failure accounting, retaining the invalid-result classification where applicable. Test a bad middle replicate between two successful reports with real extraction, including all paired control losses on calibration, and keep structural errors fatal.

Only deterministic mocked probes and arithmetic were run. Primary routing additions, full property integration, registration, live fits, design review and final PR-body docs impact remain outside this stage.

## Remediation, 2026-12-24

| Finding | Fixed in library commits | Reason |
| --- | --- | --- |
| 1, major | `37bcfa9f20d`, `d895409fdc6` | Structural identity checks precede numerical validation. A returned invalid interval or non-finite initial level now reaches the primary validator as an `invalid_result` for the entire key. Thrown fit errors retain the harness classifier. Calibration recognizes the numerical exception as recordable. Regression fixtures cover a bad middle report, retained replicate IDs, paired control gaps and fatal structural mismatches. |
| Separate stream quarantine | `b7272489b63` | Permanently retire root 3160503 after premature local exposure of IDs 0–5, regardless of outcomes. G17.three_arm at n = 2,000 uses 3160511 for the entire interval calibration stream. Regression assertions pin all other offsets and the replacement seed derivation. |

Static checks only for this remediation. Ruff format --check and Ruff check passed on the five changed Python files after normalizing line endings. No tests, draws or fits were executed during remediation. The study changes need another review before any launch. No registered evidence, statistical claims or theory changed.
