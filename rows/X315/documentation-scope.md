# X315 documentation scope

Preparation against library `f56f55498c6` and impact worktree `bad6035c4df`. Apply [plan §7](plan.md#7-documentation) to the final integrated diff and committed readings. No verdict or waiver is proposed here.

## Draft for the inference reference

On a calibrated point-treatment fit, targeting keeps the bounded fitted propensity. The influence curve and arm counts use the variance propensity. Pooling adjacent score levels can reduce noise in their weighted treatment frequencies. It can also hide differences between regions with different treatment probabilities.

The minimum starts at 20. The fit can use 160 positive-weight arm rows per level on a single in-sample fit without clustering, estimation strata, replicate weights or declared or observed missing treatment or outcome. Sampling weights alone allow this check. Every arm needs at least 160 positive-weight rows. The raw shares for every arm pair must be defined, even on zero-weight rows. Check the original levels for each arm and both directions of each pair within that pair's population. Each level needs positive mass and positive weight in the arm, with a weighted arm frequency at least one eighth of the corresponding overall frequency.

Use 160 only if both calibrations give the same sparse-arm and concentration flags for every reference choice. Compare effective counts for marginal arms and pooled pairs against the support floor, and check concentration separately for each marginal arm and each component of a pair. A failed check keeps the whole fit at 20. The row minimum and the effective count measure different things. Counts, degrees of freedom and interval endpoints can still move.

This screen cannot establish positivity. The same sample selects the partition and supplies its frequencies. Heterogeneous treatment probabilities within a level can make pooling costly, and intervals may widen or narrow. Check overlap and choose and assess the nuisance learners for your population. Evidence on selected simulation laws cannot establish coverage for other populations or learner choices.

## Edit and verify after the readings

- Trace `src/cleverly/estimators/_propensity_calibration.py` (module text, `_can_pool`, `_same_support`, `variance_mechanism`), `estimators/tmle.py` near 1709 and `_guard_calibration`, and `methods.py` near 1063. Align `docs/architecture-invariants.md` near 1027 and `docs/technical-reference/inference.md` near 804. Keep bounds, excluded routes and the opt-out explicit.
- Under `docs/technical-reference/`, reconcile `inference.md` near 402–523 (including the six plus three subtotal), `point-treatment-tmle.md` near 763, 901 and 1134, `index.md` row 37 and `evidence.md` lines 117–121. Check 25/28 and 49/52, primary counts, ranges, limitations and policies separately. Distinguish the small records, design I and matched sets, case-cohort and shift. Separate fresh sparse readings, selection limits and Python property evidence from any pending comparisons. Restrict historical R comparisons to their actual draws and routes.
- Pair `tests/canonical/<directory>/README.md` with `docs/technical-reference/method-evidence/<page>.md` in [inventory](run-inventory.md) order. The pairs are `multi_arm_tmle3` → `ordinary-multi-arm-tmle`, `omitted_variable_bound_plugin` → `omitted-variable-bound-plugin-standard-error`, `case_control_known_prevalence` → `case-control-known-prevalence` and `two_phase_tmle` → `two-phase-tmle`. Review surrounding result and limitations prose separately from generated blocks. Include additional records selected by the final impact review.
- Reconcile `tests/studies/evidence/red_cells.py` near 187 and 1287 with actual keys. Remove accepted exceptions and matching `tests/unit/test_red_cell_ledger.py` pins near 147–188 only for newly green keys. Keep unrelated owners including X26 refusal-limited, X313 and X314. Check `docs/roadmap.md` near 587, 635, 653 and F44, plus `docs/roadmap-delivered.md` X7 and delivery text. Retain a named owner for every residual red.
- Match `src/cleverly/_support_rows.py` near 3240–3265 and 10500 to `tests/studies/evidence/support_dispositions.py` near 1463 onward. Review study limitations, `tests/studies/case_control_known_prevalence.py` near 333 and `tests/unit/test_case_control_known_prevalence_design.py` near 280, 388 and 595. Preserve independent policy and scope decisions.
- Run `python -m tests.studies.evidence.document` on complete records. Inspect generated blocks in study pages, `validation-grid.md`, `red-cells.md` and navigation. The ledger introduction near 89 says nine and omits the three augmented case-cohort keys. The baseline table near 164 has 12 (4 + 2 + 3 + 3). The generator replaces marked blocks only. Remove the duplicated count from the introduction and link to the generated summary so future counts follow the records.

## Library checks

After studies and any sync, fetch with `git fetch origin main` and run `python -m tests.docs_impact --worktree --body-file <draft-body>`. Repeat after each later push. Read all findings, including advisory pages. In `tests/docs_map.py` check typed methods (`methods-learners.md`), support labels (technical index), inference, point treatment and registered studies. Check settings, capabilities, scope and refusals, and the point-treatment, survey and sampling-weight notebooks. Base and head maps both apply. Resolve removed names, changed defaults and additions. Justify any remaining unchanged finding individually only after reading the diff.

Use `python scripts/execute_notebook.py <path> --check` for affected tutorials. If output moved, execute without `--check`, reconcile quoted numbers and run `pytest -q tests/unit/test_documentation_runtime.py -k <stem> -m slow`. Check affected displays, validation records and marginal bounds against reported uncertainty, support and degrees of freedom.

Run targeted checks from the library root.

```text
pytest -q tests/unit/test_docs_map.py tests/unit/test_method_evidence.py tests/unit/test_red_cell_ledger.py tests/unit/test_case_control_known_prevalence_design.py tests/unit/test_reruns_pending.py
pytest -q tests/unit/test_documentation_settings.py tests/unit/test_documentation_capability_map.py tests/unit/test_inference_status_registry.py
python -m tests.prose
```

Resolve findings, refresh the full ledger with `python -m tests.prose --update`, review reasons in `tests/prose-report.md` and recheck prose. Run `ruff format --check .` and `nox -s docs`. CI builds Sphinx with warnings fatal. Require green head jobs including the separate body-sensitive `docs-impact` check, test shards, slow notebooks and applicable property differential jobs. Record shared test changes and their justification in the PR.
