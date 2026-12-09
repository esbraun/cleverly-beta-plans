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

## Validation tests that move legitimately

(none found so far among the modules run; see the test-run section)

## Library change made during triage

`cluster_reference_df` no longer raises below 3 effective clusters. The status reads the fit's
design count; an estimate restamped on its own rows or centring (an ATT, a stratum) can read a
count a little below it, which raised `ValueError` on a cross-fitted LTMLE fit at 3 near-equal
clusters. It now takes the floor `t(1)`.
