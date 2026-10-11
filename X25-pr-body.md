<!-- Guides: docs/development/contributing.md and docs/development/pull-requests.md -->

## What this changes

`LTMLE` with `id=` now cross-fits. Before this change it refused `id=` above one fold. Read
`docs/technical-reference/longitudinal-tmle.md#clusters` first.

| part | rule |
| --- | --- |
| outer split | whole-cluster folds from `random_partition`. `LTMLE.fit` checks the drawn split with `check_integrity` before any learner |
| inner learner folds | grouped on the same labels |
| targeting | the shipped pooled fluctuation over every follower |
| variance | the cluster-summed row curve, $J\,\widehat{\mathrm{var}}(S_c)/n^2$ |
| status, reference, bands | X24's rules. Every `LTMLE` fit below 20 positive-mass clusters takes `few_cluster_plugin`. From 20 to 39 the reference is $t_{J-2}$, and bands need 40 |
| bootstrap | a new design kind `<outcome>/cluster_cross_fit`, which no study licenses, so its output is a diagnostic |

The base result is Díaz, Williams, Hoffman and Schenck (2023), Section 5.2 and Theorem 3, with the
cluster as the iid unit.

**Default change.** `LTMLE(...).fit(id=...)` now cross-fits with the default 10 folds. Below 10
clusters the fold count drops to the cluster count with a `UserWarning`. At few clusters a
training fold can lack a first-node level, and the after-draw refusal names the in-sample fit.

Other changes:

- `_refuse_cross_fitted_design` keeps only its `q_bounds` branch and is renamed
  `_refuse_unbounded_cross_fitted_scale`.
- The `msm=` refusal above one fold names its new owner, roadmap row X27. The row and its section
  are added.
- The roadmap drops the X25 row and section. F22 keeps C-TMLE only. F28 names the cross-fitted
  `LTMLE` range of 4 to 19 clusters. The `band-finite-sample` owner row names the red band cell.
- The `few_cluster_reference` verdict rule moves to `property_verdicts.py`. X24's study and this
  study now read one rule. The move is result-neutral.

## Evidence

Fast tier: `tests/unit/test_clustered_cross_fitted_ltmle.py`. Each check below has a mutation
control in the test.

| claim | witness |
| --- | --- |
| whole-cluster folds | a draw without `cluster=`, or an overriding `_folds`, raises `DataError` before any learner |
| grouped inner folds | a recording learner receives the codes of its training rows at every fit |
| no leakage | a site-memorizing learner cannot see its own cluster. Row-level folds let it see the cluster |
| cluster-summed curve | every reported and derived estimate equals the cluster-sum variance of its own curve to `rel=1e-12`. This includes `incidence_total()` |
| size term | the variance carries $-N_c\hat\psi$ at unequal sizes |
| floor | 19 clusters take the status and 20 keep $t_{18}$, in sample and cross-fitted. A zero-mass cluster does not count |
| replay | the truncation replay holds the fit's grouped folds |
| bootstrap kind | sharing one kind with the in-sample clustered fit would license it, and the test fails |

Source mutation proofs, each run alone against a hash-verified backup, all caught:

- grouping dropped;
- the post-condition and the grouping dropped;
- the inner `groups` set to `None`;
- row aggregation;
- mean aggregation;
- the $-\hat\psi$ term dropped;
- df of $J-1$;
- the label count used in place of the positive-mass count;
- one bootstrap kind.

Two registered studies were declared before any run, in `9ebfadeb`. Their red-cell routes are in
the commit messages.

| study | policy | result |
| --- | --- | --- |
| `clustered-cross-fitted-ltmle` | declared `gated`; `reporting` after the declared route | 10/10 truth tests. 5/5 paired comparisons with R `lmtp` 1.5.4 and `ife` 0.2.3, paired differences below 1e-4. 9/10 property cells: all four cluster-robust pairs pass, with coverage 0.946 to 0.950 and SE ratio 0.991 to 0.998. The cluster multiplier band covers 0.9333, with interval 0.919 to 0.946, and is red. The diagnosis found no defect: the oracle band also covers below 0.95 (0.939), and R `lmtp` shows the same pointwise SE shortfall on the same draws. The declared route named F28; the cell moved to the `band-finite-sample` owner, whose reading it matches, and `tests/unit/test_band_shortfall_reading.py` rebuilds it. The study page and `7cf13c12` record it. The re-run under `reporting` used `--skip-reference`: it reused the R `lmtp` rows of the first run and refit the Python and property phases, and it reproduced the first run. The red cell reads no R input |
| `few-cluster-cross-fitted-ltmle` | `reporting` | 5/5 truth tests. 8/8 scored cells pass at 20 and 30 clusters of equal and unequal sizes, with $t$-reference coverage 0.939 to 0.950. A failure-only probe of every declared stream dropped the 10-cluster cells before the run (3 and 8 failed draws in 2,000) |

Regeneration commands, each run once:

```console
python -m tests.canonical.lmtp_clustered_ltmle.regenerate
python -m tests.canonical.lmtp_clustered_ltmle.regenerate --skip-reference  # the re-run under reporting
python -m tests.canonical.few_cluster_crossfit_ltmle.regenerate
```

No other registered study moves. Every earlier `LTMLE` fit with `id=` above one fold raised before
any learner, and the new `check_integrity` call is a no-op without clusters.

## Checks

- [x] `ruff check .` and `ruff format --check .` pass
- [x] `mypy` passes
- [x] `pytest -q -n auto --dist loadgroup` passes (15,860 passed, 245 skipped)
- [x] `python -m tests.prose` findings are fixed, or carry `accepted: <reason>` in `tests/prose-report.md`
- [x] `nox -s docs` passes, if a document or a docstring changed
- [ ] `python -m build`, strict Twine validation, archive checks, and clean install checks pass
- [x] regenerated artifacts carry matching manifest hashes and line-feed endings

🤖 Generated with [Claude Code](https://claude.com/claude-code)
