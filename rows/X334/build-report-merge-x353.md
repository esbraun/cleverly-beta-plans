# X334 merge with X353

## Open questions

**No statistical rule needs a decision.** The earlier clearance questions remain open. The 2,000 hazard review fits were not regenerated, and the cost of the full MTP rerun was not reassessed. The earlier hazard projection remains provisional.

**One requested test would repeat a pilot draw.** `test_x334_design.py::test_flag_and_parts_on_a_nonzero_fit` calls `fits.sample` for `half_hidden` with seed 1195426275. [pilot_key.py](evidence/merge-x353/pilot_key.py) confirms that this is saved pilot replicate 0 without sampling. I excluded that case. The saved summary lacks the individual observations needed by the test.

## Merge result

Resolved all 11 blocks across six files in the worktree. HEAD remains `f01fc632067d27d127685b989335f3deea153576`, MERGE_HEAD remains `edd7cb45c590c772503660c31868caca9dd77a6e`, and the common ancestor is `3896fb6bde954ce310d27d2f19f3e1921c830274`. All six index entries remain unmerged. No staging, commit, push or study run took place. The resolutions change no statistical rule, study design, seed, count, floor, threshold, registered support label or recorded result.

### Conflicts and files changed

| File | Blocks | Resolution |
| --- | ---: | --- |
| `docs/technical-reference/inference.md` | 1 | Kept the hidden-variance entry first and main's explanation of the error bound for a held node. Both amounts can be reported. |
| `docs/technical-reference/method-evidence/mtp-policy-variance.md` | 1 | Preserved X334's full rerun requirement and the 1.39 and 1.36 diagnostic SE ratios. The earlier 202-draw check justifies standing by the result for the outcome-floor change alone. |
| `src/cleverly/estimators/iptw.py` | 1 | Kept `estimate_scopes`, `_check_point_names` and `point_arms_read` for leverage, name checks and arm selection. |
| `src/cleverly/longitudinal/hazard.py` | 4 | Both the shared walk and each per-horizon solve build scores and held cells before releasing the state. The report carries required cells and optional residuals. The regimen builder reads predictions, score slices and the recorded cells with order and mass. |
| `tests/canonical/recorded-before.md` | 3 | Kept the cluster, projection and floor findings alongside both hazard reviews, joined X337 and X334 in the ordinary LTMLE row, and retained the weighted and MTP entries plus main's new rows. |
| `tests/unit/test_longitudinal_mixed_node_sites.py` | 1 | Retained both reviewed point-treatment sites, `AdaptiveIPTW._leveraged` and `solve_projection_once`. |

The hazard report retains no fitted state. Score construction stays row-blocked and shares a single treatment node's panel across plans. A shared walk computes held cells once through the last horizon and reuses their arrays. Each separate solve copies just its own level and curve columns. Working fits keep cells without order or mass and default to no score pieces.

### Clashes outside the markers

- In `src/cleverly/longitudinal/estimator.py`, applying the boundary reason to displayed support could lose it when the contrast recomputed its flag. The boundary condition now goes on `support._ordinary`. A new test checks that both reasons appear and the boundary reason survives removal of the flag.
- In `tests/unit/test_correlated_contrast_interval.py` and `tests/unit/test_hidden_flag.py`, two fixtures needed main's required `NodeLoadings.decision` array. They use distinct decision and reporting weights and retain the original assertions.
- [The shared-file audit](evidence/merge-x353/audit.txt) covers all 32 paths. The projection calls pass data to the correction and fold checks. Name validation and reference-arm aliases agree with leverage and study keys. The one-pass projection retains its replicate centring check. The support, summary and interval paths retain X334's flag precedence. Unseen-history decisions use the binomial variance on initial fits and later contrasts. Saved and replayed estimates retain the records needed to recompute the flag.
- The audit reader, tiers, clause bindings and declared-rule checks retain both changes. Main's regenerated projection manifest and corresponding clause changes stand. The first ledger merge left two duplicate rows after a blank line that stopped the reader. After repair, [the ledger check](evidence/merge-x353/ledger.txt) found 206 unique keys from 195 on the branch and 204 on main, all pins current and no overlap with pending reruns.

Those six conflict files and three additional files are the nine manual edits in the library. The report is `plans/rows/X334/build-report-merge-x353.md`. [Evidence](evidence/merge-x353/) includes the scripts, selected output, numerical records and waiver files.

## Bit-for-bit comparisons

[fits.py](evidence/merge-x353/fits.py) checked the imported source tree in each checkout. [compare.py](evidence/merge-x353/compare.py) compared float64 bytes and SHA-256 digests of shaped arrays. The merged records also matched after serialization and loading. [Full comparison output](evidence/merge-x353/compare.txt)

| Comparison | Result |
| --- | --- |
| `before` | All 57 estimates, curves, statuses and labels matched. All 38 prediction and score records matched. The point fit at seed 334 and the ordinary hazard fit at 503 matched on every recorded field. |
| `main` | All 54 longitudinal estimates, curves, base variances, statuses and labels matched. All 26 boundary records matched on both sets of loadings and variances. The hazard fits at 503 and 504 and the iterated fit at 505 matched throughout. |
| Both changes together | At seed 70351, three treatment nodes, two policies and two targeting methods, only four contrasts changed interval scale, SE, limits and p-value from main. Their gross bounds, SEs, limits and p-values matched the branch. All 26 decision loadings and variances matched the branch's former node calculation. |

For the iterative visit-three difference, the estimate was `-0.0020873720701299336`. Main's node variance was `3.3958302498072065e-08`. Subtracting it from the branch's gross bound left `0.00024105431844057137` to add, giving SE `0.016315051672007704`. Both terms were positive at visits two and three under both targeting methods.

## Commands and last lines

The pytest lists finished within 53 minutes, one at a time with at most two workers. [lists.ps1](evidence/merge-x353/lists.ps1), [more.ps1](evidence/merge-x353/more.ps1) and [memory.ps1](evidence/merge-x353/memory.ps1) give exact selections. All 18 `test_*memory*.py` modules were selected. Only the failed ledger check was repeated. Its retry also selected the 30 previously uncollected cases for the ten restored rows.

| Command or selection | Last line |
| --- | --- |
| `python -m ruff check .` | `All checks passed!` |
| `python -m ruff format --check .` | `4103 files already formatted` |
| `python -m mypy` | `Success: no issues found in 415 source files` |
| `CLEVERLY_TEST_TIER=static pytest -q -n 2 --dist loadgroup tests/unit` | `16 failed, 12257 passed, 1 skipped in 277.22s` |
| Core X334, X353, design, hazard, AdaptiveIPTW and memory files | `1 failed, 1244 passed, 4 skipped, 823 warnings in 1103.37s` |
| `pytest -q tests/unit/test_method_evidence.py -k TestDeclaredRules` | `4 passed, 18408 deselected in 109.01s` |
| Shared projection, support, replay, audit and design files | `7 failed, 1703 passed, 157 warnings in 448.32s` |
| Ledger retry and newly collected cases | `31 passed in 39.05s` |
| Additional hazard, AdaptiveIPTW, serialization and inference files | `1426 passed, 258 warnings in 666.36s` |
| Remaining memory modules | `243 passed, 2 skipped, 7 warnings in 147.71s` |
| `python compare.py` | `All comparisons passed` |
| `git diff --check` scoped to edited paths | No output |
| `python -m tests.prose --path` on both resolved pages | `Split one only where it carries more than one idea.` Advisory findings reviewed. |
| Scoped `tests.docs_impact --worktree --body-file` for the open merge and the comparison against main | `PASS` for both |

### Missing study data

Eight failures directly cite absent files. Git marks the relevant paths sparse.

- Two red-cell ledger cases need `continuous_time_longitudinal/longitudinal-rows.csv.gz`.
- Two support-row cases need `ctmle_sequences/r_folds.csv.gz`.
- Three asymmetric audit cases need `tmle3_stratified` artifacts, including `interval-audit.parquet`.
- One X353 truth check needs `thin_node_supplement/property-replicates.parquet`.

A ninth case, the `canonical-ltmle` audit, reports three unsettled flips. The committed screen says a full refit settled them. The sparse checkout lacks `asymmetric-refit/canonical-ltmle/settle.csv`, so I could not verify that verdict.

### Other limits

Thirteen CI scope cases failed because Bash returned `E_ACCESSDENIED`. The known one-block hazard golden comparison missed by `1.62612535e-09` relative at the first relapse horizon. The tolerance stayed unchanged.

Three external design projections skipped without configured fit tables. The joint memory module requires Torch, two platform checks require Unix facilities and one checkout-size check requires a full checkout. In addition to the X334 pilot case above, I excluded the X353 smoke-key and primary-replicate tests that reconstruct saved draws. The full suite and the rest of the method-evidence file were outside scope. No registered study or pilot was run.

## Documentation waivers

[impact.py](evidence/merge-x353/impact.py) calls `tests.docs_impact` with explicit Git paths. [waivers.md](evidence/merge-x353/waivers.md) covers the open merge. [pr-waivers.md](evidence/merge-x353/pr-waivers.md) compares the worktree with MERGE_HEAD. Both use the following five lines.

```text
Docs-waiver: docs/development/pull-requests.md: Test placement and memory estimates leave the review procedure unchanged.
Docs-waiver: docs/development/testing-strategy.md: The new design test uses an existing tier and the same worker and memory policy.
Docs-waiver: docs/user-guide/data-design.md: Recomputing the label on a narrowed band changes no data roles, design inputs or study declarations.
Docs-waiver: docs/user-guide/estimands.md: The targets and reference plans are unchanged. The flag affects inference and labels.
Docs-waiver: docs/user-guide/longitudinal-plans.md: The plan definitions and treatment histories are unchanged. The inference guide explains the flag on differences.
```

Only the open merge needs these two lines.

```text
Docs-waiver: docs/technical-reference/riesz-tmle.md: The shared targeting signature accepts an empty carry on this path. The Riesz calculation is unchanged.
Docs-waiver: docs/user-guide/capabilities.md: The shared targeting signature adds no Riesz capability or refusal.
```

Only the comparison against main needs this line.

```text
Docs-waiver: docs/technical-reference/replicate-weights.md: The ordinary support record is used before reapplying interval labels. Neither replicate variance formula changes.
```
