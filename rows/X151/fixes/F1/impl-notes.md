# X151-F1 implementation notes

Branch `claude/project-thread-rnoq4v` of cleverly-tmle. This file records the shared-test edits
the switch needed, the validation tests that move, and what the plan says that the code does not
do as written.

## Shared-test edits, and why

Each edit is to a pinning or unit test that asserted the raw-count rule, or that monkeypatched a
function whose signature changed. No threshold, seed, floor, study artifact or validation verdict
was edited.

A note on near-equal fixtures. Many unit tests build clusters with
`cluster_labels(n, k) = arange(n) * k // n`, which gives sizes that differ by one row when `k`
does not divide `n`. Under the lead `K0` is the Kish count of the clusters' `sum w^2`, snapped to
`J` only at equal masses, so 400 rows in 12 clusters read `K = 11.9976` and the reference
`t(9.9976)`, not `t(10)`. Three clusters of near-equal size read `K = 2.9997 < 3` and withhold.
That is the plan's rule as written (`d2/rules.py` `lead_family` withholds at `kl < 3`, raw). Where a
test meant "equal clusters", the edit makes the fixture divide evenly; where it meant "a design
with this many clusters", the assertion reads the effective df within a stated tolerance.

| test | edit | why |
| --- | --- | --- |
| `tests/unit/test_few_cluster_reference.py` | point fits use 396 rows (12 x 33) instead of 400, longitudinal fits a local `PANEL_N = 396` (22 x 18) | the module's witnesses mean equal clusters and an exact `t(J - 2)` |
| same | the `regimes` sweep fit uses interleaved cluster labels on the first 996 rows of `discrete_law` | the law's rows are sorted by cell, so consecutive clusters each held one arm: the Ktest gate fired and the arm count (6.4) set `K`, a legitimate label change unrelated to the test's subject (every estimate carries the reference) |
| same | `test_the_in_sample_longitudinal_floor`: df compared within 1e-3 | `one_node_panel` does not divide into 6 equal clusters |
| same | mutants rewritten: `cluster_reference_df(effective)`, `fold_evaluated_reference_df(..., effective=)`, the label-count mutant patches `influence.effective_clusters` with `weights=None` | signatures changed |
| `tests/unit/test_longitudinal_cluster_status.py` | local `N = 360` instead of the shared `LONGITUDINAL_N = 400` | 360 divides into equal clusters at 3, 4, 5, 20 and 40; at 3 near-equal clusters the cross-fitted fit withheld (`K < 3`) |
| same | 39-cluster band test: df within 0.1 of 37 (`df_tolerance`) | 360 rows in 39 clusters read `K = 38.92` |
| same | weight-blind mutant builds `cluster_inference_status(effective_clusters(data.cluster), ...)` | signature changed |
| `tests/unit/_inference_status_support.py` | `at_or_below` takes the `EffectiveClusters` record and compares `rounded`; `assert_shows_interval` gains `df_tolerance` and checks each interval on its own estimate's df | signature changed; per-estimate counts differ in the fourth decimal on unequal designs |
| `tests/unit/test_cluster_status.py` | `unequal_frame` control (40 clusters, sizes 2 to 10): expects a t reference with df in (28, 38) instead of the normal reference | the effective count is about 32: this is the switch's intended move |
| same | the strata and zero-mass mutants patch `estimators.base.effective_clusters` (strata dropped, weights dropped); the size-branch mutant reads `effective < count` | the status no longer reads `fewest_clusters` |
| same | `assert_arm_floor`: df within 0.01; estimated-weight precedence test: `df_tolerance=0.1`, and the witness call builds the record | near-equal fixtures; random weights make masses unequal; signature |
| `tests/unit/test_clustered_cross_fitted_ltmle.py` | `cluster_variance` writes out CV3 on the centring shares (row shares, or the subject weights of a weighted fit) instead of the de-meaned V0 | the variance is V3; at equal shares it is V0 |
| same | `test_the_variance_reads_the_centred_sums`: the centred variance is V3; the control stays the de-meaned variance of the uncentred sums | V3's re-centring restores the size term by itself, so the old control (V3 of uncentred sums) would equal the witness |
| same | `test_every_reported_estimate`: df within 0.25 of `count - 2` below 40 | weighted kind and 21 near-equal clusters |
| same | `_weighted(..., varying=False)` for the zero-mass test | with varying weights the 3 positive-mass clusters read `K = 2.99` and withhold; equal weights keep the test's subject (zero-mass clusters do not count) |
| same | label-count and `J - 1` mutants patch `effective_clusters` / `cluster_reference_df` in both the estimator and `influence` | the restamp in `restamp_cluster_reference` overrides the fit-level df |
| `tests/unit/test_estimand_floors.py` | `.floor_count` renamed `.effective_clusters` | field renamed by the plan |
| `tests/unit/test_replicate_weights.py` | new `_equal_share_variance` helper (`influence_variance` with centring `1/size` per row); t3, its mutation test and t10 compare the JK1 replicate variance with it; t10 adds a witness that the fit's own-share V3 differs by more than 1e-3 | JK1's linearized replicate variance is V3 at equal shares, not at the rows' own shares; the witness keeps the comparison from passing at equal masses only |
| `tests/unit/test_replicate_weights_longitudinal.py` | t21 makes the same equal-share comparison; t21, the t24 refits, t24 at six PSUs and m2 expect `concentrated_psu_plugin` | unequal PSU masses below the floor take the plan section 6 status; the interval stays on the design df |
| `tests/unit/test_inference_status_registry.py` | `PRECEDENCE` and `SHOWN` gain `concentrated_psu_plugin`; the reason test reads "rounds, as floor(K + 0.5), to ..." | new status; reason text names the rounded effective count |
| `tests/unit/test_band_t_reference_design.py` | the `one_replaced` and `collapsed` mutants take and pass `centring` | signature changed |
| `tests/unit/test_cluster_ratio_variance.py` | brute-force `ratio_jackknife` oracle; the cluster sum now equals the delete-one-cluster jackknife of the ratio (also on a curve shifted by 0.3); new witness that the de-meaned V0 (LTMLE's old rule) differs at unequal sizes (>1e-3, observed 0.23%); the blind "add psi back" mutant replaced by a mutant forcing `_equal_shares` to True; unequal-size interval expects 30 < df < 38 | V3 is shift-invariant, so the old mutant could not fail; the new mutant fails when the share-weighted term is lost |
| `tests/unit/test_small_sample_reference.py` | `_one_split_before_the_refactor` computes its V0 diagonal itself | it read the passed covariance, which is now V3 |
| `tests/unit/test_fold_evaluated_cluster_refusal.py` | learned-rule fit at sizes 10/20 x 20 expects df 34, not 35 | Kish K = 600^2/10000 = 36, so min(J - V, max(K_df - 2, 1)) = min(35, 34) |
| `tests/unit/test_learned_rule_stacked_harness.py`, `tests/unit/test_learned_rule_stacked.py` | the by-hand cluster variance is V3 on row shares; the stacked test adds a witness that the de-meaned rule differs by more than 1e-3 | the oracles wrote out V0 |
| `tests/unit/test_structural_support.py` | 8 random-size clusters: df 6 within 0.2 | Kish K is about 7.86, df 5.86 |
| `tests/studies/few_cluster_confirm.py` (study code, record untouched) | `cluster_sandwich_se` is V3 on the centring shares; the ATT draws pass the treated indicator as centring | its defect check re-implemented the old V0 and flagged the library's V3 |

## Validation tests that move legitimately

Each fails because its committed record, snapshot or study-code pin was produced under the
raw-count rule. None was edited; each study needs a regeneration under the lead rule.

| test | study / artifact | why it moves |
| --- | --- | --- |
| `test_estimand_floor_snapshot.py::test_no_floor_falls` (5 params: drtmle_known strata, ltmle_in_sample one node, one node msm, tmle_in_sample_known strata, tmle_stacked_estimated strata) | `_estimand_floor_snapshot.json` | unequal designs now read K below the floor, so `influence_curve` / `few_cluster_estimand_plugin` become `few_cluster_plugin`; the ratchet only admits moves to `unmeasured_estimand_plugin` |
| `test_clustered_crossfit_ltmle_design.py::test_every_cell_reads_t_with_j_minus_two` and `::test_the_declared_cells_are_the_cells_a_run_publishes[few-cluster-cross-fitted-ltmle]` | few-cluster-cross-fitted-ltmle (`few_cluster_crossfit_properties.py:182` pins `J - 2`) | unequal40 at J=20 reads df 16.1 / 11.4, not 18 |
| `test_clustered_unequal_study.py::TestTheDraws::test_every_few_cluster_fit_reads_its_t_reference[unequal_informative]` and `::test_the_declared_cells...[clustered-few-cluster-tmle]` | clustered-few-cluster-tmle (`clustered_few_cluster_properties.py:281`) | J=10 reads 5.88 / 5.76, not 8 |
| `test_few_cluster_arm_means_design.py::test_the_declared_bounds_of_an_estimated_mechanism_tame_the_witness` | few-cluster floor arm means (`few_cluster_floor_tmle.py:624` pins `J - 2`) | tmle_stacked_d5_estimated at J=10 reads 3.90, not 8 |
| `test_support_rows.py::TestCases::test_a_case_classifies_to_its_own_row[...case_control_design_ii_j2_ate]` | case-control-known-prevalence; row `T-case-control.design-ii` in `src/cleverly/_support_rows.py` | case-control weights make the matched-set masses unequal, so K < 40 and the key reads dependence `t`; the row declares `clustered` from the old-rule run. Not edited: a `t` row needs that study's regeneration |
| few-cluster-confirm record | few-cluster-confirm | the committed run used the V0 defect check; the study code now checks V3 (above) |

The study-code `J - 2` pins were left as written: they describe what the registered runs
measured, and they move with the regeneration, not before it.

## Library change made during triage

Superseded in remediation (`83c76164`): `cluster_reference_df` raises `ValueError` below 3
effective clusters again. The triage change had hidden a real defect: the longitudinal restamp
kept the fit's design status while reading each estimate's own, smaller count. The restamp now
derives each estimate's status from its own count (`_own_cluster_status`: withheld below 3,
`influence_curve` becomes `few_cluster_plugin` below the floor or under dominance), so the
reference is never asked for below 3. The point-treatment `stamp_inference` path cannot raise:
the fit's status reads the conservative count over baseline strata and arms, which no estimate's
own count falls below.

`concentrated_psu_plugin` joined `PARAMETER_STATUSES` (after `replicate_refit_floor_plugin`):
without it a joint report over a replicate fit raised the mixed-status `ValueError`. Its
assessment note now points to F28, and `T_REFERENCE_NOTE` reads `FEW_CLUSTER_THRESHOLD` instead of
a literal 40.

## Where the code differs from the plan

- The `policy_weighted` path and the MSM stay on the design-only count (no per-estimate arms).
- The fit-level LTMLE status reads the design count; per-estimate restamps read their own arms.
- `concentrated_psu_plugin` fires on any replicate design with unequal PSU masses and rounded K
  below 10 (point) or 20 (longitudinal), so random uniform weights trigger it at 6, 7, 9 and 16
  PSUs. This is section 6 as written; the interval stays on the design df.
- The <50 ms overhead benchmark (section 7) is missed; waiver proposed below.

## Docs

`docs_impact --worktree` passes with nine waivers (adaptive-iptw, blip-projections,
collaborative-tmle, technical-reference index, assessment, longitudinal-estimators,
longitudinal-plans, results-assessment, sensitivity: each a page whose subject the switch does
not change). `nox -s docs` first failed with 13 warnings, all from this branch: ten links to
`inference.md#the-effective-number-of-clusters`, a level-4 heading above `myst_heading_anchors =
3` (promoted to level 3), and a misplaced blank line in the `multiplier_critical_value`
docstring. After the fix `nox -s docs` builds cleanly.

## Test runs

All with `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 pytest -q -n 4 --dist loadgroup` in `.venv`.

- Baseline on `27dec548` (before this session's work): 44 failed, 2066 passed in the targeted set.
- Targeted set (45 modules: cluster status, reference, ratio variance, effective clusters,
  floors, fold-evaluated, replicate weights, few-cluster designs and records, status registry):
  10 failed, 2107 passed, 1 error. The error (t3 parametrize detached by the helper) was fixed
  (`test_replicate_weights.py` 134 passed). The 10 failures are the moving tests above
  (snapshot 5, crossfit-LTMLE design 2, unequal study 2, arm-means bounds 1).
- Validation and study-record set (32 modules: method_evidence, registry, record equality and
  summaries, support rows and dispositions, study provenance, seed roots, the learned-rule,
  replicate, structural and repeated-crossfit designs, ...): 8 failed, 15294 passed, 2629
  skipped in 83 min. Of the 8: two learned-rule oracles and one structural df were fixed (84
  passed on rerun of those modules); the case-control row and the two crossfit-LTMLE tests are
  moving; `test_method_evidence::...publication_policy` and
  `test_method_engine_options::TestParity::test_the_continuous_settings_match_the_engine...`
  fail on `origin/main` too (checked in a worktree) and are unrelated.
- `ruff check` on every changed Python file, `ruff format --check .`, and `mypy` on the changed
  src files: clean.

## Remediation of impl-review-1 (summary; detail in impl-review-1.md)

### Benchmark (section 7)

Measured at n = 1e6 rows, J = 1e5 clusters, one estimate, single thread: the effective count
costs 89 ms design-only and 140 to 156 ms with arms and the curve's centring. For scale,
`influence_variance` on the same curve takes 144 ms and `cluster_sums` alone 70 ms; the count is
dominated by the same cluster labelling the variance already pays. The <50 ms target is not met.
Proposed waiver: the count adds about one variance evaluation per estimate, on the same order as
the clustered variance it accompanies, and is not on any refit or bootstrap loop. Caching the
cluster factorisation across the count and the variance is the follow-up if it matters.

### Estimand-floor snapshot: ruling the reviewer must make (no edit made)

`tests/canonical/test_estimand_floor_snapshot.py::test_no_floor_falls` fails on five parameters
(drtmle_known strata, ltmle_in_sample one node, ltmle_in_sample one node msm,
tmle_in_sample_known strata, tmle_stacked_estimated strata). Each design has unequal clusters;
under the lead rule floor(K + 0.5) falls below the floor, so `influence_curve` or
`few_cluster_estimand_plugin` becomes `few_cluster_plugin`. The ratchet admits only moves to
`unmeasured_estimand_plugin`, so it reads a move that the switch intends as a floor falling.

The reviewer must rule on one of:

1. Re-record the snapshot under the lead rule as part of the regeneration (the moves are the
   switch's intent, not a weakened floor), with the five entries listed in the PR body; or
2. Extend the ratchet to admit `few_cluster_plugin` when the recorded design's effective count
   lies below its floor (a rule change to the test, which this thread may not make on its own); or
3. Treat the moves as a regression and change the lead rule for these designs.

Recommendation: (1). The statuses move because the effective count is smaller than the label
count on these fixtures, which is what X151 sets out to read; no floor value, threshold or seed
changes.

### PR-body draft

> **Effective cluster count (X151-F1).** Inference on clustered fits now reads the Kish-type
> effective count K of the clusters' influence mass instead of the number of positive-mass
> labels. Each estimate reads its own K (rows, arms, centring); a longitudinal estimate whose
> regimen followers sit in few clusters can be withheld or take `few_cluster_plugin` while the
> fit's other estimates keep their status.
>
> **Support tier move.** A fit with J >= 40 labels but floor(K + 0.5) < 40 now takes a
> t(K - 2) reference and is labelled `experimental` rather than `supported`: the validated rows
> were measured on the normal reference at 40 or more equal clusters. Declared in
> `docs/user-guide/inference.md`. On the implementation grid one key moves:
> `T-case-control.design-ii` (case-control-known-prevalence, count 300 -> 31, clustered -> t).
> The support rows for the t tier are added when the few-cluster studies are regenerated.
>
> **Divergences from plan.** `variance="policy_weighted"` and the MSM coefficients read the
> design-only count (documented in `docs/technical-reference/inference.md`).
> `concentrated_psu_plugin` fires on any unequal PSU mass, including random weights at 6, 7,
> 9 and 16 PSUs (documented in `docs/technical-reference/replicate-weights.md`). The
> Satterthwaite df of the structural nested mean model sets a V3 diagonal against V0 term
> variances on unequal clusters (stated in its docstring); it errs high.
>
> **Benchmark.** The count costs 89 ms (design-only) to 156 ms (with arms) per estimate at
> n = 1e6, J = 1e5, against a 50 ms target; waived, see impl-notes.
>
> **Regeneration needed.** The studies listed in `inventory.md` ("Studies to regenerate"),
> including few-cluster-confirm and case-control-known-prevalence; the estimand-floor snapshot
> awaits the ruling above. Failing tests until then are listed in `inventory.md`.
