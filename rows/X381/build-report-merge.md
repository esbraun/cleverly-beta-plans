# X381 merge report

## Open question

**The reviewer still needs to decide what to do when the paired design SE is zero.** With 80 identical clusters, both the finished branch and the merge raise `ZeroDivisionError` in `_pair_lost` on both scales. The loading norm is 35.7771. The numerator is 6.81746e-17 on the difference scale and 1.80064e-16 on the log-ratio scale. X380 runs after this division and changes nothing here. I left the case open without adding a rule.

## Merge and conflict

The working tree contains the resolution of `3896fb6b` into `a9954439`. The merge remains uncommitted and unstaged by me. Git still lists all three stages of `src/cleverly/effect_curves.py`, as requested. The markers are gone.

The single conflict was in the support configuration. Main replaced the cross-fitting flag with the realized `fit.nuisance.folds.n_folds`. X381 replaced the retry count with `targeted.span["out_of_span"] > _SPAN_NEGLIGIBLE`. I kept both. A cross-fitted assessment below ten folds gets the fold reason. A dropped direction alone does not trigger the span reason. The relative distance must exceed 1e-8.

## Clashes outside the markers

- **Replicate covariance.** I found that `mapped(...).keeping(...)` could store covariance in reported coordinates and then apply the same map again through the deciding coefficients. I retained the original corrected curve by reference until `keeping` computes covariance. The new JK1 test checks both call orders and a combined contrast against replicate deviations under an active guard. Public score assessments still refuse refit variance.
- **Fold fixtures.** Main refuses a single three-fold TMLE split outside the test exemption. Even with that exemption, three folds cannot meet the new support floor. I moved the T11, T13 and T15 fixtures to ten folds, retained their seeds and assertions, and added seeds 42 and 161. They catch starting the fallback at the last rank and omitting plug-in scaling. No threshold changed.
- **Joint correction.** `_corrected_scores` calls X380's `correct` once. Its linear stage and first-order reconstruction see the same seven columns for two scores, including the separate pair and three jointly scaled plug-in terms. The guard acts before reporting. Each calibration block maps back once. The pair regains its size in both the curve and the deciding vector. Offsets subtract the first-order mean in reported units. The original deciding design stays shared across scores and combinations.
- **Study and tests.** Calibration compares fitted copies and score equality on positive-weight rows. Finiteness still covers every row. Targeting curves check both columns on all rows. X394's regimen lookup by scale and label stays separate. The fold-rank and pull-factor spies retain X381's coordinate conversions alongside main's fold and refusal changes. The score tests retain main's fold checks and X381's numerical checks.
- **Documentation and ledger.** I corrected descriptions equating a retry with an experimental label. The reference now states the distance rule alongside the fold floor. The evidence page distinguishes the 231 recorded reduced-span fits. The ledger keeps the score replay note, X380's projection entries and the two-fold pilot note.

## Comparisons

**All 34 non-assessment record hashes matched main.** They cover point, longitudinal, hazard, blip, targeting, cluster and replicate routes. The original two-fold jackknife probe stopped on both trees. I continued at that case with five folds on both. The targeting curve for a copy differing only on excluded rows matched exactly. Calibration rejected that copy as X381 requires.

**All 48 inactive score fits matched the finished branch bit for bit across 288 rows.** The comparisons included points, plug-in SEs, curves, offsets, deciding coefficients and counts, reference df, status and support. They covered both scales, single and paired scores, tiny and shifted scores, weights, clusters, JK1 and missing outcomes.

A separate active example used 240 continuous-outcome rows, seed 1, 40 clusters, S equal to W plus 10 in cluster 3, and Z equal to W squared. The seven-column linear curve matched the finished branch byte for byte. X380 requires one weight for the entire system. The largest admissible weight was 0.8738844231. Mixing the linear curve with the scaled first-order curve reproduced all seven results. Points, reference df, inference status and labels stayed fixed.

| Row | SE before | SE merged | SE change | Offset change |
|---|---:|---:|---:|---:|
| S risk | 1.084415 | 1.298011 | +0.213595 | +0.054805 |
| S intercept | 0.155121 | 0.171630 | +0.016510 | -0.000093 |
| S slope, diagnostic only | 0.124516 | 0.120057 | -0.004459 | -0.010069 |
| Paired risk | 1.009904 | 1.221055 | +0.211152 | +0.056961 |
| Z risk | 0.147037 | 0.161123 | +0.014085 | -0.002156 |
| Z intercept | 0.236928 | 0.259877 | +0.022949 | -0.003203 |
| Z slope | 0.424308 | 0.468715 | +0.044407 | +0.001105 |

**Replay.** Draws 0 through 199 in each of nine groups gave 1,800 successful fits and exactly 9,800 committed property rows by key. No guard activated. Replacing those rows changed 22 coverage or rejection indicators and **zero verdicts across 49 cells**. Maximum absolute changes were 0.000500 in coverage, 0.00153748 in SE ratio and 0.000002277 in standardized bias. The replay started before the private refit covariance fix and wording edits. Its score path never calls `keeping`. The full replay was not repeated.

## Commands and results

Scripts, lists and output are in `plans/rows/X381/evidence/merge/`. The report is `plans/rows/X381/build-report-merge.md`. The launcher checked each worktree import, disabled bytecode and used fresh pytest temporary directories. Pytest ran alone. Both test lists finished within the hour.

| Command or evidence script | Last result |
|---|---|
| `python -m pytest -q -n 2 --dist loadgroup --tb=short` on `core.lst` | 635 passed, 43 warnings in 128.24s |
| `python -u ../plans/rows/X381/evidence/build/mutations.py` | Last mutation `separate TESTS_FAILED`. All 32 detected at their intended tests |
| `CLEVERLY_TEST_TIER=static python -m pytest -q -n 2 --dist loadgroup --tb=short tests/unit` | 15 failed, 12150 passed, 1 skipped in 248.85s |
| Same pytest options without tier on `modules.lst` | 14 failed, 8278 passed, 3 skipped, 14934 warnings in 3010.37s |
| Main, failed hazard golden test only | 1 failed in 9.01s |
| `ruff check .` | All checks passed! |
| `ruff format --check .` | 1 file would be reformatted, 4063 files already formatted |
| `ruff format --check tests/unit/test_score_silent_cells.py` after correction | 1 file already formatted |
| `mypy` | Success, no issues found in 413 source files |
| `impact.py` using `tests.docs_impact --worktree` with path-limited diffs against the incoming parent | PASS |
| `sample.py` using the build replay and fourth-probe gates with both scales capped at 200 | standardized_bias largest change 2.2767253474720306e-06 |
| `compare.py` | active point estimates, reference df, inference and labels unchanged |
| `audit.py` | LF, files under 1 MB |

## Failures and limits

**Environment and numerical baseline.** Bash returned access denied in 13 `test_ci_scope_sites.py` tests. The hazard golden test missed by 1.33059203e-10 absolute and 1.62612535e-9 relative on both main and the merge.

**Absent study data alone accounted for 15 failures.** Git marks the following files sparse under `tests/canonical/`.

| Missing rows | Checks blocked |
|---|---|
| `continuous_time_longitudinal/longitudinal-rows.csv.gz` | Two static red-cell ledger checks |
| `projection_thin_cells` property-replicates parts 001–005 and `replicate_thin_projections` parts 001–002 | Four truth and table checks |
| `working_model_few_events/property-replicates.parquet` and `snmm_clustered_thin/property-replicates.parquet` | Four truth and table checks |
| `drtmle/property-replicates.parquet` and `drtmle_stratified/property-replicates.parquet` | Three foldwise displacement and budget checks |
| `ep_cate/property-replicates.parquet` | One committed SD check |
| `ltmle/replicates.parquet` | One bootstrap row comparison |

Four tests skipped across the static and module batches. The whole suite and `test_method_evidence.py` were excluded as requested. The bit comparisons cover the named fits only.

## Files edited during resolution

- `src/cleverly/effect_curves.py` and `src/cleverly/inference/_projection_leverage.py`
- `tests/unit/test_score_silent_cells.py` and `tests/unit/test_projection_guard.py`
- `docs/technical-reference/conditional-effects.md` and `docs/technical-reference/method-evidence/score-assessment.md`

Git's automatic merges in `study.py`, the ledger and the three shared test files needed no further edits.

## Waivers for `python -m tests.docs_impact`

Docs-waiver: docs/technical-reference/inference.md: The calibration map keeps the joint variance guard and reference rules already documented. Replicate refits remain unavailable for score assessments.

Docs-waiver: docs/user-guide/conditional-effects.md: The two ordinary external scores still estimate the same parameters. The guide links to the reference for support and limitations.

Docs-waiver: docs/user-guide/data-design.md: Score checks leave the study input columns and accepted numeric types unchanged.

Docs-waiver: docs/user-guide/estimands.md: The risk and calibration estimands and conditional contrast declaration are unchanged.
