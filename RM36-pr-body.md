## What this changes

This change delivers roadmap row RM36. Every shipped default simultaneous band, and `strata=`, now has a registered study that measures it. Read `tests/canonical/default_simultaneous_bands/` and `docs/technical-reference/method-evidence/` first.

- It adds joint-coverage cells, each with a pointwise-joint control, to `canonical-multi-arm-tmle`, `canonical-ltmle`, `canonical-ltmle-survival` and `canonical-ltmle-competing`.
- A new study, `default-simultaneous-bands`, measures the default band of 25 fit shapes: MSM, shift, incremental, regime, CV-TMLE, weighted, clustered, DR-TMLE and others.
- A new study, `canonical-stratified-tmle`, measures `strata=` on a three-stratum law with exact truth. It is paired with tmle3 `tmle_stratified` (ed72f8a) for `ey[1]`, `ey[0]` and `ate` per stratum.
- RM36 leaves `docs/roadmap.md`. The record of the row is in the roadmap at `8ec68865`.

## Evidence

| study | result |
| --- | --- |
| canonical-multi-arm-tmle, canonical-ltmle, canonical-ltmle-competing | all new cells pass. The bands cover 0.945, 0.945 and 0.947/0.949 |
| canonical-ltmle-survival | the curve band passes (0.936). The band over all ten parameters is red at 0.921. The study now runs under the `reporting` policy, and `band-finite-sample` owns the cell |
| canonical-stratified-tmle | 9/9 paired comparisons are equivalent and 80/83 cells pass. Five cells for the smallest-stratum treated mean are red, and tmle3 gives the same 0.917 on the same draws. The study runs under `reporting`, and `strata-boundary-mean` owns the cells |
| default-simultaneous-bands | 22/25 bands and 25/25 pointwise controls pass. The categorical LTMLE (0.925), cross-fitted categorical (0.932) and CDE Z=0 (0.917) bands are red. The study runs under `reporting`, and `band-finite-sample` owns the cells |

- Each reporting policy was committed before its re-run (`4a3781df`, `a0a69a5c`). Each re-run reproduced the refused artifacts byte for byte.
- `tests/unit/test_band_shortfall_reading.py` recomputes every quoted diagnostic from the committed rows.
- The pre-existing property rows match main. The primary values moved by at most 5e-16 because the library versions changed, and no verdict moved.
- pytest: 13,799 passed, 185 skipped (`-n 8`).

## Checks

- [x] `ruff check .` and `ruff format --check .` pass
- [x] `mypy` passes
- [x] `pytest -q -n auto --dist loadgroup` passes
- [x] `python -m tests.prose` findings are fixed, or carry `accepted: <reason>` in `tests/prose-report.md`
- [x] `nox -s docs` passes, if a document or a docstring changed
- [ ] `python -m build`, strict Twine validation, archive checks, and clean install checks pass (CI)
- [x] regenerated artifacts carry matching manifest hashes and line-feed endings

Regeneration: `python -m tests.canonical.<study>.regenerate` for each study above. `default_simultaneous_bands` ran with `--jobs 8`.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
