# Fix-3 progress

## 2026-11-12: PR 1 implementation (plan rev 4, section 7 item 5)

Branch `claude/project-thread-ehxpx0` in cleverly-tmle, base `1702164`, commit `8a94b61`
(pushed). Scope is PR 1's code
and study modules. The design re-review of the held-out laws, the declaration commit, the runner
brief, the run and registration are not done; they come next, in that order.

### What landed

- `cleverly.inference`: `kish_count(curve, *, rows=None, centered=True)` (no floor; neither
  origin/main nor a branch had it in `src`, so PR 1 adds it and Fix-2 reads it),
  `satterthwaite_df`, `constant_outcome_cells`; `ParameterEstimate.outcome_family`,
  `small_sample_df` (init=False, set in `__post_init__`), `effective_df`, `interval_scale`;
  `make_estimate(outcome_family=...)`; float `df` through `delta.py` (`inf` is the normal; NaN
  and `df < 1` refused).
- `longitudinal/structural.py`: the one-split branch of `_satterthwaite_df` reads
  `satterthwaite_df` per column (T11 pins it against the old formula at rel 1e-12).
- `tests/studies/evidence/simultaneous.py` imports the shared `kish_count` (arithmetic
  unchanged).
- Row columns: `SMALL_SAMPLE_COLUMNS`, `WITHHELD_TRIGGERS` and `small_sample_columns` in
  `tests/studies/evidence/properties.py`.
- Tests: `tests/unit/test_small_sample_reference.py` (T1, T3, T5, T11, T13, T14, T16, T19 and
  the helpers), `tests/unit/test_small_sample_wald_design.py` (every number of
  `heldout_design.out` parts 1 and 2 except the parquet column, `rev3_sizing.out`,
  `rev4_sizing.out`, `empty_cell_prob.out`, review 3's `design_checks.py` and
  `rev4_checks.py`; the rule and its vector twin; triggers; CellMeans; fit plumbing).
- Study modules, not registered (score-assessment precedent): `tests/studies/small_sample_laws.py`,
  `tests/studies/small_sample_wald.py`, `tests/studies/small_sample_wald_properties.py`,
  `tests/canonical/small_sample_wald/regenerate.py` (declared red-cell reading).

### Validation

- `ruff format .` and `ruff check .`: clean. `mypy`: no issues in 231 files.
- `pytest -q -n 4 --dist loadgroup` over the two new test files, `test_study_provenance`,
  `test_canonical_runner_parity`, `test_canonical_line_endings`, `test_canonical_regenerate`,
  `test_inference`, `test_sparse_influence`, `test_documentation_api`, `test_serialization`,
  `test_assessment_cache_keys`, `test_cluster_status`, `test_derived_scale_and_bootstrap`,
  `test_few_cluster_reference`, `test_simultaneous_cells`, `test_structural_model_check`,
  `test_band_scale`, `test_contrast_conveniences`, `test_summary_coverage`,
  `test_refusal_codes`: 2295 passed. After completing `STUDY.modules` (the provenance walk
  found 7 transitive modules missing): provenance and design tests, 185 passed.
- `sphinx-build -W --keep-going -b html docs <scratch>` from the project venv (what `nox -s
  docs` runs, without its fresh install): build succeeded. No doc source changed, so
  `python -m tests.prose` was not needed.

### Declaration smoke

2 replicates of each of the 16 non-held-out groups through `generate_property_artifacts`
(budget 2, group filter), 27.7 s on 4 workers, no failure, every declared non-held-out cell and
control present; summary, witness row, falsifier table and the property rules' clauses and
candidates ran; `property_accounting` with no record returned empty. Primary: 2 replicates
through `draw_and_fit`, and `extra_artifacts` on a 1-replicate n = 500 primary. **No estimator
was fitted on H1, H2 or H3.** The fit plumbing test fits `h1_fit` and `h2_fit` on an L1 frame.
H3's fit is `fit_msm`, the same function as `logit_msm`, which the smoke ran.

### Decisions to review

- D1. `replicate_row` is unchanged; the small-sample columns come from a separate
  `small_sample_columns`, because `replicate_row` feeds about 30 studies and `run_cells`.
- D2. In PR 1 `interval_scale` reports the scale of the shipped `ci`, and `effective_df` is
  documented as not read by `ci`. PR 2 flips both together.
- D3. H2's empty design cell is a `DataError` from `CellMeans`, so the harness records a failed
  fit with that reason. `empty_design_cell` is not a row trigger (no row exists), so
  `WITHHELD_TRIGGERS` holds `""`, `constant_cell`, `out_of_range`.
- D4. The primary rows hold the shipped interval (the baseline); the rule's reading of the same
  fits goes to `primary-rule.csv` (an `extra_artifacts` hook), because the driver drops extra
  primary columns. A red primary `ey[1][V=2]` is the owner's registered shortfall;
  `regenerate.py` says so.
- D5. Multi-estimand cells are split per estimand (`_ey1`, `_ate`, ...): a summary row reads one
  estimand.
- D6. Reported, control and witness rows take the diagnostic role (no accounting). Controls are
  real replicate rows (one per control per gated cell); the witness is a summary row, since its
  replicates are a data-chosen subset that `require_accounted` cannot hold.
- D7. Composite and MAR fits use `simultaneous=False`: the band changes no point estimate or SE.
- D8. H2 uses the default `g_bounds` (plan silent; H1 states the default).
- D9. `rare` truths stay Monte Carlo (4,000,000 draws) as the plan says; the design test checks
  them against 80-node quadrature (within 6e-5).
- D10. A leverage row's `passed` holds the declared red reading (both legs and the SE-ratio
  interval containing 1); it gates nothing.
- D11. The held-out family is named `heldout_coverage`.
- D12. The two parquet-based numbers (the median fitted df of part 1, the leverage smoke) are not
  recomputed: the parquets were not kept.
- D13. Legs through the shared accounting: the lower leg is the shared `coverage` interval with
  withheld fits as misses, and the accounting's worst case (lost fits as misses) is exactly the
  declared lower leg over all R; the upper leg's candidate set is the complete case, since lost
  fits are absent from the shown-only leg by declaration. The paired gain's candidates add lost
  fits to `c`. `lower_leg_ci_*` publish the declared lower leg over all R directly.
- D14. Rows use `plugin_std_error` as `std_error` (the rule's SE). A fit whose plug-in SE is 0
  would be an `invalid_result` failure under the harness's row rule, a lower-leg miss either way.
- D15. The witness's interval on a fit whose estimate sits on a bound is the point itself (the
  range-logit interval is undefined there); it never covers.
- D16. `non_h1` control reads the shared coverage upper end below 0.90 (withheld as misses,
  lost fits imputed by the shared S2 candidates).

### Plan discrepancies found

- ~~rare_ate 0.49 vs 0.8440~~ Withdrawn (review m6): the plan is right. 0.4933 is at perfect
  calibration; 0.8440 is at the exploratory coverage 0.9556. The design test pins both.
- Plan 5.2.2 gives H3's withheld share as 1.1e-8; `rev4_sizing.py` priced it at 0. Negligible;
  `DECLARED_WITHHELD` keeps the sizing's 0 and the test allows 1e-6.

### Still open

- Design re-review of H1-H3, then the declaration commit, runner brief, run, registration
  (`registry.py` entry, the evidence page, `KNOWN_GAPS` if any). The run's cost was not timed
  beyond the smoke: 32 non-held-out fits took 27.7 s on 4 workers.
- R4-1 and R4-2 (review 3) belong to PR 2.

## 2026-11-13: PR 1 review remediation (impl-review-pr1.md)

Commits `ea45469` (m1, n2) and `081d945` (M1-M3, m2-m6, n1, n3), pushed to
`claude/project-thread-ehxpx0`.

- M1: `leg_passes` reads `lower_leg_ci_lower` (withheld and failed as misses over all R) and
  `shown_ci_upper`; the falsifiers, the controls and every diagnostic row read it. Gated rows
  keep the complete case in `passed`, which the accounting turns into the worst case (D13).
  Test: review's case (3 failed, 1,870 of 1,997) fires the df falsifier; the old read did not.
- M2 (coordinator's decision): the primary's shared columns hold the rule's interval
  (`std_error` = plug-in); a withheld one is published as `[psi, psi]`, a miss that passes the
  harness's row rules (no shared harness change). The shipped interval goes to
  `primary-shipped.csv` (`extra_artifacts`, replacing `primary-rule.csv`).
- M3: synthetic-row tests of the legs, the accounting clauses (lower leg's worst case fails,
  upper leg's one candidate), the falsifier truth table, a mutation control on `FALSIFIERS`
  (swapped legs), the paired gain (b = 8 passes, 7 fails, c + 1 fails), the witness (8 vs 7
  constant-cell fits) and control rows.
- m1/n2: one check in `_normal_reference` refuses NaN and df < 1 for `reference_quantile`,
  `one_sided_quantile`, `wald_ci`, `wald_statistic` and `two_sided_pvalue`.
- m2: control rows' miss rates and other levels read the control's candidate; their gain is NaN.
- m3: `paired_se_ratio_difference` with a bootstrap interval on shared replicates;
  `regenerate.py` says the row thread files a red leverage row through the coordinator.
- m4: `expected_failed` = `h2_empty_cell(n) * R` on H2 cells and controls.
- m5: "SE-ratio 99% interval lies entirely below 1"; the guide's finite-sample route stated.
- m6: note above corrected; 0.4933 pinned beside 0.8440.
- n1: `kish` centred by `covariance_rule`. n3: `rule_columns` refuses a level or difference
  target whose bounds disagree with the group's declared family (tested on an L1 fit).

Validation: ruff format and check clean; mypy clean (231 files); design and reference tests
62 + 46 passed; with provenance, runner parity, line endings, simultaneous cells and docs API
1,707 passed; inference, few-cluster, cluster status, structural, band scale and sparse
influence 334 passed; `STUDY.modules` equals the provenance walk. A 3-replicate smoke on five
non-held-out groups (leverage included) ran the revised summary. No estimator was fitted on
H1, H2 or H3.

## 2026-11-13: confirmation X1, declaration

Commits `be8163a` (X1 fix and hook stamp) and `34ed366` (**declaration commit**), pushed; tree
clean, `HEAD` equal to upstream, RM18 R6 `refusals()` empty.

- X1: the family check in `rule_columns` now reads outcome means and differences only
  (`is_outcome_mean`, which skips `msm[...]`). Test: `fit_msm` on L1 data, with a mutation
  control that applies the check to coefficients and sees the refusal.
- Found during the smoke prep: `generate_property_artifacts` summarized unstamped rows for
  `falsifiers.csv`, so any failed fit (H2 expects about 3) would have stopped the run in
  `require_accounted`. The hook now stamps each cell's gap (`stamped`, `falsifier_table`), with a
  test.
- Smoke: every non-held-out group, 2 replicates each (logit_msm included), serial per group, then
  all together on 4 workers (20.7 s), plus 4 primary replicates; no error, no failure. A driver
  smoke (`--replicates 3 --output <scratch>`) wrote the primary artifacts, `primary-shipped.csv`
  and the manifest. No estimator was fitted on H1, H2 or H3.
- Per-fit cost (serial): drtmle_v2 12.7 s, mar_multi_arm 2.3 s, leverage 2.2 s, composite
  0.74 s, nonh1_glm_g_cf 0.70 s, the rest under 0.1 s. Non-held-out total 9.9 core-hours; the
  held-out groups and the primary add under 0.3. About 2.7 h on 4 cores, 45 min on 16, plus a few
  minutes of summaries (the 2-replicate timings carry perhaps 30% error).
- Run: `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
  NUMEXPR_NUM_THREADS=1 python tests/canonical/small_sample_wald/regenerate.py --output
  <empty dir outside the repo> --jobs <cores>` from a checkout of `34ed366`.
- Open, for a decision before the run: `declared_run.publish_run` copies the comparator failure
  files but not the property failure files (`property-failures.csv`,
  `property-failure-accounting.csv`, `property-failure-witnesses.parquet`). H2's expected 3.1
  failed fits make them likely (P about 0.95). The driver writes them to `--output`, so either the
  runner copies them by hand or `publish_run` gains them (a shared harness change, not made).

## 2026-11-13: registration (PR 1 merge-ready)

Commit `5e11aac` on `claude/project-thread-ehxpx0`, pushed; registers the run of `550f4ae`.

- `registered()` gains the study; descriptions for the primary, all 79 rows and the 8 families,
  pinned to the study by a design test; `document.py` prints both legs and the paired gain;
  `test_method_evidence` restates the per-row rules (two legs, non-H1, witness).
- Page `small-sample-wald-intervals.md`, grid row, toctree entry. Only bounded means supported;
  strata-boundary-mean cells keep their owner until PR 2 flips the default (stated on the page).
- Owners: X8-logit-small-stratum + `ho_logit_msm_a/_w`; new `F3-difference-near-bound`
  (`ho_sparse_treat_ate`) and `F3-skewed-continuous` (`ho_hurdle_ey1`, `lognormal06_ey1`), with
  the requested acceptance text; Fixes row 2 lists them. Ledger 211 to 216 rows, 42 studies.
- Support-row exemption for `small-sample-wald`.
- Found: the summary read `withheld == ""`, but the committed Parquet stores null, so the fast
  tier's recompute saw 0 shown fits. Normalized (`withheld_triggers`); recompute now equals the
  committed summary, accounting and falsifiers. No result moved; module hashes are not gated.
- Checks: targeted 1,568 passed; doc tests 4,353 passed; prose ledger unchanged; sphinx -W clean.
- `origin/main` moved (#631, support keys, touches `_support_rows.py`); `git merge-tree` of
  `550f4ae` with it is clean, not merged. PR body drafted in `pr1-body.md`.

## 2026-11-13: registration review fixes

Commit `7048261`, pushed (review `impl-review-registration.md`).

- M1: probes ported to `tests/diagnostics/fix3_postrun/run.py` (h3, confirm, h2_leverage; seeds
  `2**40 + offset + r`). Committed rows regenerated by `run.py` equal the scratch probe outputs
  (all floats identical); the n = 400,000 fit is new in `h3_big.csv.gz`.
  `tests/unit/test_fix3_postrun_reading.py` rebuilds every quoted number. Page and roadmap now
  cite the run (H1 shipped interval 0.926, miss rates) or the diagnostic; the "as red on fresh
  draws" sentence is replaced by the committed 0.926.
- m1: H2 = skewness plus leverage of the saturated learner (smallest cell 6.5 rows; SE ratio
  0.934 to 0.966), on the page, its limitation and the roadmap row.
- m2: PR body line on the structural one-split df (T11, 1e-12), the `delta.py` refusal and the
  bit-identical fits; body also names the diagnostic.
- Nits fixed. Checks: 549 + 4,631 targeted passed; ruff, mypy, prose (ledger unchanged), sphinx -W
  clean.

## 2026-11-13: PR 2 (local branch `fix3-pr2` from `7048261`, not pushed)

- Core: range-logit means rule (unclustered, bounds (0,1), level, no transform), `interval_scale`
  on estimates and WaldTest, both statuses (`constant_arm_cell_plugin`, `out_of_range_plugin`)
  with builders in TMLE `_estimates_for` (cell rows per stratum, fold estimates via
  `_carry_cell_status`) and longitudinal `_estimates`; contrasts and ratios inherit. No t ships;
  coefficients, differences, ratios, continuous and clustered estimates unchanged (8.12 note:
  if 8.12 went the other way it adds a t to coefficients in PR 3; PR 2 builds them unchanged).
- Band rule ported from Fix-2 (`a11bcf6`, not on main): constant cell refuses the band, out of
  range keeps today's band (`band_member`). Status constants come from `_inference_status` here,
  local strings in Fix-2: a small merge conflict in `multiplier.py` when Fix-2 lands.
- Tests: `tests/unit/test_small_sample_scale.py` (35), `tests/unit/test_interval_audit.py` (21),
  registry/status/golden/Wald-test updates. A/B replay (T17) on canonical-stratified-tmle,
  mtp-pricing, learned-rule-arms at 2 replicates: estimates and SEs equal to 1.3e-15.
- Audit (`tests/studies/evidence/interval_audit.py`): Parquet `interval-audit.parquet` (the CSV
  was 2 MB; the repo's row files are Parquet), keys + trigger + shipped verdicts, values joined
  back from committed rows; fast tier recomputes. Audited: canonical-stratified-tmle (data scan:
  one constant cell, necessity v2_ate rep 829, verdict-neutral), composite-missing-drtmle,
  mtp-pricing, learned-rule-arms. Screen of all 133 studies: superset of bounded-mean rows
  recomputed, verdict flips classified by hand.
- Moved: mtp-pricing (two cleverly tau5 price_down level rows pass on logit: 0.933/0.935, CP
  lower 0.9100/0.9123; Fix-5's owner rows, regenerate after Fix-5 agrees); learned-rule-arms
  (conservative_coverage/missing_quadratic__declared 0.940 to 0.9375, CP lower 0.9201 to 0.9173
  against floor 0.92: green turns red, needs an owner). Owner studies keep their rows (8.2).
- Docs: inference.md section and rows, roadmap (F41, owners, F3-normal-reference, Fix-5 texts,
  not-scheduled sentence), red-cells regenerated, support limits renamed, workflow and
  results-assessment sentences, scope row, architecture invariants, OVB scale note, four
  tutorials re-executed (treatment-rules prose 69.0% to 74.3%).
- `git merge-tree` with origin/main (Fix-4 landed): conflicts only in roadmap.md, red-cells.md,
  scope-and-refusals.md.
- Screen finished (133 studies): no other moved study; the remaining flips were differences,
  coefficients, clustered or hand-built controls. Constant-cell data scans ran for the two
  stratified studies (stratified DR-TMLE: none); elsewhere the expected constant-cell count on
  means was below 0.05. Checks: targeted suites, ruff, mypy, prose (ledger unchanged), sphinx -W,
  slow tier of the four tutorials, provenance; the doc-test batch had no failure through 98% and
  then hit the 1-hour background limit twice.

## 2026-11-13 07:45 (thread): Fix-5 reply on PR 2 owner texts

- X40-sdr-heavy-ratios text agreed as drafted.
- mtp-pricing-calibration: agreed, with (1) Eric's 2026-11-12 decision that the owner closes via Fix-5's variance="policy_weighted" five-node cells; whichever PR merges second reconciles the closure sentence; (2) reword "The SE ratio is unchanged, so the reading stands" to "The SE ratio is unchanged; the logit interval offsets its coupling with the error on the level rows". Also fix the draft's "owner of fix 4" to Fix-5.
- Do NOT regenerate mtp-pricing (about 88 CPU-hours) just to re-register a known result (Eric 2026-11-10): the logit verdicts of the bounded level rows are an exact function of committed estimate, SE and bounds, already recomputed in interval-audit.parquet. Fix-5's tests/unit/test_heavy_ratio_reading.py (branch claude/project-thread-rjlmr8) reads the committed mtp_pricing primary estimates; a same-seed regeneration must reproduce them to ~1e-15 if one is ever run.

## 2026-11-13: PR 2 follow-ups (coordinator items 1-4)

- Merged PR 1 head `b55ca8f` (merge commit `476ee42`). Conflicts: roadmap Fixes table (kept
  Fix-4's renumbering without "clustered intervals", with PR 2's row 1/2 contents), the F28 row
  (removed, as Fix-4 did), scope-and-refusals (both rows). red-cells unchanged by the merge;
  `document.py` rewrote 7 unrelated pages with 4th-decimal drift, restored.
- learned-rule-arms: red under `reporting` (policy moved from gated), owner
  `learned-rule-arms-coverage-draws`; the ledger reads shipped verdicts from a new committed
  `interval-audit-properties.csv` (study's own `summarize_properties` of the shipped rows; fast
  test recomputes it). T45 withdrawn: row removed, study in EXEMPT_STUDIES, cases removed, tests
  and pages (roadmap X11, evidence, point-treatment-tmle, study page) updated. The diagnosis's
  SE-ratio interval is not in a committed artifact, so pages cite SE ratio 0.996 only.
- mtp-pricing-calibration text per Fix-5; "not regenerated, as Fix-5 agreed".
- Doc-test batch run in chunks (method_evidence split in five via `@file`).

- 2026-11-13 17:49Z: Eric chose "Keep normal, decline the fallback" on 8.12: logit working-model coefficients keep the normal reference; the pre-declared capped-t fallback is declined. Their small-stratum SE shortfall stays with owner X8-logit-small-stratum.

## 2026-11-14: PR 3 built and pushed (not opened)

- Branch `claude/fix3-pr3` at the head reported to the coordinator: registration of
  `asymmetric-wald`, MOVER and the skew-widened t as defaults, F3-difference-near-bound and
  F3-skewed-continuous closed, docs, 19 tutorials, nine clause bindings, the asymmetric screen.
- Screen: no MOVER flip, no moved study, nothing regenerated; 123 studies await plan 9.8 refits
  (no driver yet). Merged with main's v0.2.5 (`1b3148dd`), which audits the Fix-6 studies for
  the logit interval.
- Shared tests fixed (`e179a9e6`, `8ccef270`, `b04e7d83`): unit tier and test_method_evidence
  ran; their failures are fixed and rerun. Head `b04e7d83`, pushed; PR not opened.
- Body: `rows/Fix-3/pr3-body.md`. The release freeze is over.
