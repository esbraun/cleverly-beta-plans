# X405 build

## Open checks

- Google runner timing and the full registry sweep remain open. See runner-brief-smoke.md. The locked development environment has no torch. Check isolated seed use in each adapter before the sweep. The minimum selectors cover the explicit grids identified in the patch. I did not establish exhaustiveness over all 253 records.
- The ban on registered draws takes precedence over reproducing the two J=5 numbers and the probe fits at their original keys. I used independent fixtures and the committed mask data. No new study, screen or label decision.
- No intervening merges. Rev 2 already names this BASE and includes X368. The refuter-sampled declaration has 39 cells and its expanded summary has 143. The five primary/property counts match the plan. The four-cluster study's raw rows were outside the allowed checkout.

## Changes

In tests/studies, F means learned_rule_fold_covariance and R means learned_rule_optimal_regret.

- _F_law.py:582 and _R_law.py:259 accept only separated scores with two absent ends as withheld. Keep all points, raw error diagnostics, transfers, allowances and warning counts. F.py:327 and R.py:260 carry the flag through primary projection and the harness.
- F_properties.py:126 and R_properties.py:147 mask hit and rejection bits per parameter, including controls. A held value vetoes joint coverage. _F_law.py:689 checks workers and restored batches. The pilots retain issuance and F masks curve hits.
- _F_law.py:731,774 and the two property modules at 262 and 248 separate the delivered lower and shown upper limits, including every loss split. The four S2 wrappers preserve their original metadata. Historical inputs skip the extras.
- few_cluster_arm_means_ltmle.py:213 scopes the fold exception to one study function. evidence/document.py:246 displays issued and delivered coverage, counts, ratios and losses for new F/R tables. The reference page and declarations distinguish the 2026-12-28 results from projections.
- tests/unit/test_property_runner_smoke.py:19 registers individual cases in the once tier. The CI budget is unchanged. The release draft is separate because release notes are versioned at release. No shared test was weakened.

## Evidence

- test_learned_rule_fold_covariance_design.py:413 and test_learned_rule_optimal_regret_design.py:403. On BASE 19 failed and 10 passed. Verified separated, malformed, copied and endpoint cases, strict controls, both calibration legs, selective hits, all withheld, zero flags and every loss split. Both loss examples pass complete cases and fail after correction at j=8 and j=0 respectively.
- mutate.py changed one function at a time in memory. Using the delivered upper end failed both summary and accounting tests. Substituting N for N-W failed the control. Substituting N-W for N failed the floor. Crediting lost draws with no shown evidence failed. Counting held misses directionally failed. Deleting held errors failed the bias and ratio test. All seven restored checks passed.
- Flag deletion, a fractional flag, crediting a held row and supplying its upper limit were rejected. Selective fixtures covered strata, levels, fold targeting, 500 rows, weights, 200 clusters, five splits and built calls. Reused primary and property checkpoints, a shard and pilot files retained the mask.
- test_refuter_calibration_point_design.py:228 passed the 5/2/17 worker checks, configuration mismatch, hash, pickle and JSON controls. Both four-cluster laws returned 15 rows. The public floor returned after success and injected failure. Independent J=5 first estimates were 0.450851 and 0.191776 in both trees.
- No public fit, saved result, bootstrap fit, retarget or missing-outcome path changed. routes.py matched BASE on 17 independent F/R fits and both J=5 fits including readings, statuses and warning capture. The raw source tree for public estimation is unchanged.
- replay.py matched BASE fingerprints on the historical tables, both primary performance tables, full raw property recomputation and both verdict routes with absent and zero flags. F had 47 gated and 45 diagnostic rows, R had 8 and 30. The second pass reused identical bootstrap inputs. refuters.py found no disagreement in 194 rows.
- No registered cell moves. Recounted 21 masked cells from committed rows. For fold targeting 36 intervals were withheld and 33 had hit. At levels the losses were 8/8 and 4/4. For strata they were 2/2, 6/6 and 3/3. At 500 rows 19 were withheld, losing 17, 15 and 19 hits. Under fixed shown hits the projected lower ends below .92 are fold targeting .8794 and strata W2=0 .9166 and W2=1 .9197. These are scenarios only.

## Commands and limits

- `python timed.py` returned 5, 1, 15 and 15 rows in 1.45 CPU-seconds. Three selected registry workers passed in 51.29 seconds including collection.
- `pytest tests/canonical/property_differential.py` scoped to F and R passed 144 checks. The first unscoped collection needed absent tmle3 data.
- `ruff check` and `ruff format --check` passed outside the canonical tree. The changed ledger passed formatting separately. `mypy` passed 418 files.
- `python impact.py` passed with the diff scoped to changed paths. `python render.py` verified historical hashes and rendered 130 flagged rows. The locked docs extra supplied myst_nb. Strict offline Sphinx passed the changed pages. The full site failed on 626 unresolved Python, NumPy and scikit-learn references with external inventories disabled.
- `CLEVERLY_TEST_TIER=static pytest -q tests/unit` gave 12,414 passes, one skip and two ledger failures. The targeted pytest run gave 1,437 passes, 262 deselections and four failures. The search found 206 candidates. selected.txt and other-files.txt identify the cut. I excluded full registry and torch runs, trial and pilot draws, and tests spawning extra workers from the targeted run.
- All six failures reproduced on BASE. Missing data affected continuous_time_longitudinal, ctmle_selector, multi_arm_ctmle_selector and drtmle_oat_per_arm_strata_missing. No build-only failure remained. The patch applies cleanly to BASE.
