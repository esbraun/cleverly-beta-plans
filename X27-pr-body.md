<!-- Guides: docs/development/contributing.md and docs/development/pull-requests.md -->

## What this changes

`LTMLE(msm=...)` now cross-fits. Before this change it refused `msm=` above one fold. Read
`docs/technical-reference/msm-projections.md#the-longitudinal-projection` first.

| part | rule |
| --- | --- |
| fold recursions | each outer fold runs the untargeted backward recursion of every regimen and horizon cell on its training rows. There is one job per fold, with every cell inside it |
| initial fit | the held-out predictions are stitched into one out-of-fold initial fit per node and cell |
| targeting | one stacked fluctuation per node over every follower of every live cell. The loss weight carries the out-of-fold cumulative mechanism, the projection weight and the observation weight |
| link | a round re-solves the pooled update only, because the stitched initial fit carries no coefficient. No learner is refit after the first round |
| clusters, bands, bootstrap, replay | X25's whole-cluster folds and cluster-summed curve, the interval floor of 20 clusters, the shared band rules, the diagnostic bootstrap kind `None`, and the shared truncation replay |

No fold solves a fluctuation, and no fold computes a coefficient. The base result is Díaz, Williams,
Hoffman and Schenck (2023), Section 5.2 and Theorem 3, for each cell. The stack of cells is the
fixed-dimension stack of the natural-extension verdicts, part (l).

**Default change.** `LTMLE(msm=...)` now cross-fits with the default 10 folds. A `CausalStudy`
with `MSMProjection(regimens=...)` and the default `CrossFitting` now runs.

Deletions, with no reader left:

- the fold-local engine path `_crossfit_msm`, `_FoldPass`, `_FoldSolve`,
  `aggregate_fold_fluctuations` and `warn_on_fold_convergence`;
- the mechanism's per-fold prediction slabs. The mechanism now calls `cross_fit_predictions`,
  which returns the same out-of-fold values;
- the `stitching` score row, `STITCHED_SCORE_Z_TOLERANCE`, `z_tolerance` and the `z` column. The
  score report has one `solver` row per node and term.

The roadmap drops X27. F1's acceptance gains cross-fitted `msm=` over policy cells, through the
pooled stacked update.

## Evidence

| claim | witness |
| --- | --- |
| no registered study moves | a local probe compared every estimate, curve and step array of 8 subjects before and after the refactor: `longitudinal-msm`, the five cross-fitted `LTMLE` studies, the clustered cross-fitted study and an in-sample logit fit. All were bit-identical. The review added 3 learned-mechanism subjects, also identical |
| saturated reduction | `tests/e2e/test_ltmle_msm.py` at one and five folds, identity and logit links. `tests/unit/test_cross_fitted_longitudinal_msm.py` on survival, competing-risk, dynamic, three-level and weighted grids. Each fit converges at `tol=1e-11`, and the pins are 10 and 50 times `tol` |
| stacked delta-method curve | a longhand of the curve under the identity and the logit link, to `1e-12` |
| solved scores | every node's stacked score over every follower, and the mean of the coefficient curve |
| leakage | a held-out outcome reaches no initial fit of its own fold |
| mutations | M1 fold-local fluctuation, M2 in-sample fold nuisances, M3 fold-targeted carry, M4 projection weight dropped, M5 observation weight dropped, M6 coefficient frozen in the covariate, M7 a fold model as the out-of-fold mechanism, M8 a row-level split. Each fails its claim |
| clusters | 40 clusters: normal reference and a band. 21 clusters: $t_{19}$ and no band. 19 clusters: no interval |
| in-sample limit | on the discrete law at n = 20,000, the largest $\lvert\hat\beta_{cf}-\hat\beta_{in}\rvert/\widehat{SE}$ over 5 seeds is 0.104, pinned at 0.35 |

New registered study `cross-fitted-longitudinal-msm` (gated), declared before its run. It pairs the
five-fold fit with a fixed projection of four cross-fitted R `lmtp` 1.5.4 regimen fits on the
realized folds. `lmtp` fluctuates on each training fold and targets each plan alone. Upstream commit
`9996b04` calls that update a bug, so the paired verdicts compare two constructions.

| result | value |
| --- | --- |
| truth tests | 4/4 pass, at 800 replications x n = 2,500 |
| paired tests | 2/2 equivalent. The largest share of the similarity margin is 0.031 |
| property cells | 37/37 pass, including logit-link calibration, the tree pair (cross-fitted coverage 0.950 against 0.549 in sample) and the band |
| in-sample distance | 0.029 and 0.033 cross-fitted SEs, reported only |

The declared failure-only probe (streams 0 to 1,999 per fit set) found 5 failures in the n = 500
rung of the root-n ladder and none elsewhere. The declared rule dropped that rung before the run.
The sibling n = 1,000 rung replaced it as the control rung, after its own probe found no failure.
No estimate of either rung was read before the change. The page states the gap.

Regeneration command, run once at pushed HEAD `00d43889`:

```console
python -m tests.canonical.lmtp_ltmle_msm.regenerate
python -m tests.studies.evidence.document --slug cross-fitted-longitudinal-msm
```

No existing artifact moved. The run wrote the 6 artifacts and the manifest of the new study, with
line-feed endings and matching hashes.

The branch is merged with main after X25 (PR #265) landed, so it carries only X27.

## Checks

- [x] `ruff check .` and `ruff format --check .` pass
- [x] `mypy` passes
- [x] `pytest -q -n auto --dist loadgroup` passes: 15996 passed, 247 skipped
- [x] `python -m tests.prose` findings are fixed, or carry `accepted: <reason>` in `tests/prose-report.md`
- [x] `nox -s docs` passes
- [ ] `python -m build`, strict Twine validation, archive checks, and clean install checks pass
- [x] regenerated artifacts carry matching manifest hashes and line-feed endings

🤖 Generated with [Claude Code](https://claude.com/claude-code)
