<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_01SGEzGjUnRawkmyRzYxJfL9?thread=cmsg_01SGEzGjUnRawkmyRzYxJfL9Hs55xxY3KP5x6KBykpW2pw)_

## What this changes

Fix-3 PR 2 moves the interval of a bounded mean to the logit scale. For an unclustered mean of a
yes/no outcome with bounds (0, 1), `ci` is now `expit(logit psi +/- z SE / (psi (1 - psi)))`, and
`wald_test` inverts the same interval. Differences, ratios, coefficients, continuous and
clustered estimates keep their intervals. Two withheld statuses are added:

- `constant_arm_cell_plugin`: an estimate that reads an arm (or an arm-by-modifier cell of a
  saturated working model or projection) whose observed outcomes are all equal. Its residual
  variance is missing from the SE, so the interval and p-value are withheld, and contrasts and
  ratios inherit the status. A member refuses a band.
- `out_of_range_plugin`: a mean on or outside (0, 1), which has no logit interval.

The stopping-rule margin of Fix-8 composes with the logit interval (`|score| * f'(psi)` on the
logit scale), and the test inverts the widened interval.

Read first: `docs/technical-reference/inference.md` (section "Small-sample scale"), then
`src/cleverly/inference/influence.py` (`_wald_interval`) and `_estimates_for` /
`_arms_read_by_code` in `src/cleverly/estimators/tmle.py`.

Every registered study was screened against the new interval
(`tests/canonical/interval-audit-screen.csv`, `tests/studies/evidence/interval_audit.py`). The
screen recomputes every row group that could be a bounded mean from committed estimates and SEs,
and judges each property cell by its own verdict (`summarize_properties` with the shipped
`covered`). Three owner studies carry a Parquet audit (`interval-audit.parquet`):
`canonical-stratified-tmle`, `composite-missing-drtmle` and `mtp-pricing`. One study's verdict
moved: `learned-rule-arms`. It was rerun under the shipped interval, and its conservative coverage
cell is now published red under `reporting`, with owner `learned-rule-arms-coverage-draws`. Its
support row `T45` is withdrawn, so a three-arm learned rule reads experimental.

## Evidence

**Regenerated: `learned-rule-arms`.** The declared rerun on the same seeds at `cb534e6`
(`python -u -m tests.canonical.learned_rule_arms.regenerate --jobs 4 --output <scratch>`, result
commit `36c2b3f`). Seven files in `tests/canonical/learned_rule_arms/` moved. Every estimate and
SE is bit-identical to the first run; only `covered` moved, on boundary draws.

| reading | first run (identity) | rerun (logit) |
| --- | ---: | ---: |
| primary coverage | 0.9467 | 0.9475 |
| `interval_calibration/three_arms__declared` coverage | 0.9425 | 0.9419 |
| `conservative_coverage/missing_quadratic__declared` coverage | 0.9400 | 0.9375 |
| its 99% lower end, against the floor 0.92 | 0.9201 (pass) | 0.9173 (**fail**) |
| `targeting_necessity/drop_w1__targeted` coverage (no verdict) | 0.9317 | 0.9342 |
| gated property cells passed | 7 of 7 | 6 of 7 |

On `missing_quadratic__declared`, 11 of 1,200 fits sit at the boundary of one interval or the
other: 4 gained and 7 lost, at an SE ratio of 0.996. The manifest records `publication_policy:
reporting` and the logit interval in its configuration.

**Interval audit: three new Parquet files and the screen.** `interval-audit.parquet` for
`canonical-stratified-tmle` (`tmle3_stratified/`), `composite-missing-drtmle`
(`drtmle_composite/`) and `mtp-pricing` (`mtp_pricing/`), and
`tests/canonical/interval-audit-screen.csv` over every registered study. In the registration
commit, `learned-rule-arms` leaves the screen's `RERUN` list. Its row now reads neutral: 4
candidate groups, 0 moved. Every other screen row is byte-identical. `mtp-pricing` was audited,
not regenerated (about 88 CPU-hours): the logit verdicts of its bounded level rows are an exact
function of committed estimates, SEs and bounds, and the audit recomputes them.

**Tutorials re-executed:** `discharge-to-readmission`, `longitudinal-survival`,
`separable-effects` and `treatment-rules`, whose binary-outcome means now print logit intervals.

**Byte-identical:** every other study's committed artifacts. The red-cell ledger block for
`learned-rule-arms` did not change at registration, because it already read the shipped verdicts.
`properties.csv` of `learned-rule-arms` re-summarises byte for byte from the committed
`property-replicates.parquet` under the current modules. `draw_and_fit(replicates=2, n=500)` of
`learned-rule-arms` gives one SHA-256 under `cb534e6` and under the head, so the round-2 edits to
`tmle.py` and `targets/builtin.py` are declared result-neutral in
`tests/canonical/provenance-revisions.md`.

Review findings: round 1 (1 blocker, 5 major, 9 minor, 6 nit) and round 2 (2 major, 4 minor, 3
nit) are addressed. Round 2's R2-M1 adds the per-cell check of coefficients on a model saturated
over arm-by-modifier cells. A pooled model keeps the whole-rows check, and the status reason and
`inference.md` state that limit. R2-M2 makes the screen judge each cell by what its verdict reads,
with a mutation test on the first `learned-rule-arms` run's rows.

Gate run on the head (4 workers, one BLAS thread):

```text
pytest (targeted: red-cell ledger, learned-rule-arms x3, interval audit, small-sample x3,
rule-widened interval, support rows, support dispositions, study provenance, documentation
prose/links/api): 6078 passed, 1 skipped.
pytest tests/unit/test_method_evidence.py: 8839 passed, 1102 skipped.
```

## Checks

- [x] `ruff check .` and `ruff format --check .` pass
- [x] `mypy` passes
- [ ] `pytest -q -n auto --dist loadgroup` passes: the targeted files above and the whole of
  `test_method_evidence.py` ran on the head; the full fast suite was not rerun after the
  registration commit
- [x] `python -m tests.prose` findings are fixed, or carry `accepted: <reason>` in `tests/prose-report.md`
- [x] `nox -s docs` passes, if a document or a docstring changed (`sphinx-build -W --keep-going`)
- [ ] `python -m build`, strict Twine validation, archive checks, and clean install checks pass: not run
- [x] regenerated artifacts carry matching manifest hashes and line-feed endings
- [x] `docs/roadmap.md` is updated: a delivered item leaves it with a row in `docs/roadmap-delivered.md`, and a new item takes a topic row and a tier. The owner rows and F41 are updated; Fixes row 2 keeps its remaining owners, so no item moves to delivered

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_015s36CpECLP3etbrSG5eGXG
