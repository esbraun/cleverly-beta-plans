# X421 build at f53face3

## Open questions and handoff

No unresolved decision on the weight rule or support labels. No study run is requested.
The lean checkout cannot establish a changed-draw count for the omitted study records.
PR 1405 needs exactly one mark removed when integrated, the strict expected failure for
`("dose_response", "Z")` in test_estimator_invariances.py. Keep all three comparisons.
The branch file is absent from BASE and excluded from this patch as requested.

## Scope and departures

- Reviewed plan revision 2 at 87ca9e1f. From ab7b9df6 the overlapping merge was #1399, X396 and X384 on paired inference. No density decision or reference count changed.
- Under src/cleverly, estimators/base.py:942,1258 retain their definitions. The contrast call at 1274 now handles paired hidden variance. The inference/influence.py:3934 reading moves to 3987. X385 mixed cells and X413 caution handling were already present. See evidence/build/anchors.txt for the checked library citations. X413 and X415 planning pages are outside the requested checkout.
- Read the X415 battery from origin/codex/x415 at 448c5bcc, already fetched by the clone. Ran it in scratch and removed the mark only in a second scratch copy. No rebase or history edit.
- Also covered the continuous-MSM score guards and the assessment reader that consume the altered densities. The fitted grid and the integration breaks must agree. Kept the existing unweighted submodel interface after a regression test caught a missing attribute.
- No change to thresholds, laws, seeds, caps, inference, classification rules, splitting, constructors or serialization. No shared assertion changed. No new test module, tier, documentation mapping or CI budget entry. No X421 roadmap entry existed.
- Maintained the sequential baseline guard's existing exclusion of mixed density storage. Its own warning documents this omission. The longitudinal refined-bin bound includes vector components with zero weights. No new memory calibration.

## Changes

Source locations below are relative to src/cleverly.

- data/weighting.py:329–346 defines private `positive_rows(weights, rows=None)` for X423 reuse. With validated positive weights it returns the original object, including None. Otherwise it intersects the selection with strict positivity in original order. Neither signed zero contributes. No X423 stopping, rank or penalty work.
- estimators/dose_response.py:196,280,297,1108,1137,1150,1927,2147,2237,2262,2280 restrict windows, support minima, counts, J, observed and node refusals, pooled previews, memory and both integration rules. Range and distinct-dose errors qualify the population when zeros occur. Equality remains valid.
- learners/density.py:233,1814,1955,2095,2156,2330,2590 separates grid ownership from training, sizes hazard records and retries on eligible rows, and retains full prediction buffers. Explicit grids and supplied occupancy remain authoritative.
- estimators/_nuisance.py:3000,3321,3381,4234,4421,5132 and interventions/joint_density.py:1622,1651,1763,1966,2021 select positive layout and off-atom rows before fold restrictions. Both preflights share the fitted grid.
- interventions/policy.py:1788,1895,3284,4618,5318,5554,5728,6394 handles inactive ratios, excursions, declared bounds and layouts. _support.py:7180 and assessment.py:4296,4307 read eligible doses.
- msm.py:1175 aligns pooled quadrature breaks. estimators/targeting.py:497,514,535 guards only positive exposures. estimators/tmle.py:6911 carries the preview mask.
- longitudinal/sequential.py:1592,1678,1721,2422,2502,2532,3289,3352,3420,3665 keeps positive at-risk grids separate from restricted training. longitudinal/_baseline_memory.py:185 and longitudinal/_memory_guard.py:2774,3027 account for eligible component sizes and full arrays.
- Fit documentation in estimators/dose_response.py:1784, estimators/tmle.py:3103 and longitudinal/estimator.py:9998. Release note in docs/development/releases.md:9 and policy guide in docs/user-guide/policies.md:84.
- Under docs/technical-reference, dose-response.md:241,264,323,418, longitudinal-tmle.md:1318, msm-projections.md:135, nuisance-learners.md:261, point-treatment-tmle.md:3730, replicate-weights.md:95 and scope-and-refusals.md:342 cover alignment, support, grids and replicate limits.

## Test evidence

Locations are under tests/unit. All eleven added cases passed. Each mutation below ran separately, failed the indicated check and was restored and verified before the next run. See mutations.py and mutations.txt.

| Test | Change or challenge | Result |
| --- | --- | --- |
| test_dose_response.py:1337 positive_dose_window_and_range | Excluded tails, distinct counts, signed zeros and refusal wording | Red on BASE, green |
| test_density_bins_consistency.py:187 zero_mass_gap_does_not_join_the_tails | Automatic and fixed breaks, include excluded gap in occupancy | Both red on BASE, green, mutant failed |
| Same file at 214, preview_and_fit_count_only_positive_hazard_records | Keep tiny positive, count zero tail or drop preview mask | Green, both mutants failed |
| test_dose_response_tiles.py:540 density_zero_only_on_excluded_row, observed and nodes | Restore padded window, N, J or minimum, expose observed or node zero, union masks | Green, seven mutants failed separately |
| test_dose_response_study.py:1000 zero_weights_use_the_same_pooled_doses_in_preview_and_both_fits | Preview, direct and study fits | Green |
| test_vector_density_route.py:1685 zero_weight_copies_preserve_joint_policy_law | Mixed point law | Green |
| Same file at 1701, zero_weight_copies_preserve_mixed_recursion | Censoring in both recursions | Both green |
| Same file at 1724, restricted_joint_density_keeps_the_positive_population_grid | Replace population by training rows | Green, mutant failed |

- Retry probe one byte below and above 2,019,600 and 835,408 bytes agreed in planning and execution. Suggested counts were 13 and 7 for requests of 20 and 12. No automatic reduction.
- Twelve deletion comparisons matched keys, windows, statuses and ordered warnings. Rebuilt limits at original n using the mapped curve. Maximum point and corrected SE gaps were 1.289e-5 and 9.798e-6 deleted SE, Kish .003376. Largest limit gap was 3.281e-5 SE. The separate stratified maximum was 3.146e-6 SE.
- Three excluded minima refused as in deletion. Reversal, preparation and scaling doses by eight gave windows 83/202/79. Checked plot, validation, support, nuisance readings, sensitivity and refutation refusals. The single-outcome linear fit refused an unsolved score. A zero-mass stratum refused.
- X415 went from 99/233/102 to 87/204/86. Maximum mapped limit gap 2.50e-12 SE. The only strict XPASS was test_invariance[dose_response-Z]. Four other marks remained expected failures.

## Bit comparisons and second paths

- compare.py matched 22 signatures to BASE. Ten cover classifier with and without padding, mixed point and both recursions, joint point and panel, dense, sparse and table-free designs. Four check both two-phase passes with ordinary and extreme phase-one fills, in sample and five-fold, retaining 900 rows. Eight cover positive policy, MSM, LTMLE, SDR, repeated folds, bootstrap and dose curves with and without strata.
- Compared byte digests of ordered curves or density arrays, reported estimates, statuses, labels and ordered warnings as applicable. The supplied rev2 probe uses shortened digests. This is fixture evidence. No blanket guarantee for other learners, changed assignments or resamples.
- In the 500+60 fixture policy, MSM and both recursions differed from deletion by less than 4.1e-10 SE in point estimates. The LTMLE weighted regimen still changes from supported to experimental on both trees. No caution rule was edited.
- options.py matched the independent full-array training and grid reference on 19 configurations including saved contrasts, clusters, weights, repeats, bootstrap, strata and policy missingness. Continuous MSM still refuses missing outcomes. Three hazard implementations also matched.
- Six atom-law comparisons were exact. One competing cause matched survival. Checked held visits, censoring, saved truncation sweeps, refutation and sensitivity. Policy refit and retarget retained their signatures. Originless splits refused. Keeping the original clusters gave gaps below 8e-11 SE. Adding 30 zero-only clusters changed assignments and moved the estimate .05540 SE. Four bootstrap draws gave gaps below 9e-10 SE.
- Two aligned domain curves on 800 rows and 100 clusters gave difference -.01688713537 and cluster norm .0275447779 versus .0261362631 under independence. Continuous BRR refitting remains refused. Fitting a half column directly moved 28 bins to 20, contrast .00802971 to .00828452 and SE .00576144 to .00533272.

## Registered cells

No moving registered cell demonstrated. Inventory in 25.734 seconds reproduced 253 studies, 4,260 summaries and 421,129 property rows. Of 64 dose matches, 21 also mention a design or weights. See registrations.md for disjoint paths and shared helpers. Missing 260 declared files including 71 in dose candidates prevents an exact count. No movable result identified for the ledger. No study, registered draw, Google brief or new calibration under section 5's zero study budget.

## Commands and last results

E denotes evidence/build in this row. Run inventory.py and setup from the parent of the checkout and the library checks from the library root with the checkout's src and root on PYTHONPATH, adding the row's probes for the fixture imports. The two source imports resolved to their respective source trees. Each regression list below is a file in E. Counts overlap.

| Command | Last result or disposition |
| --- | --- |
| `uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project` | wcwidth==0.9.4, Python 3.13.5 |
| `python $E/anchors.py $ROW/plan.md` | 160 lines in anchors.txt |
| `python -m pytest -q` on initial dose and gap cases | 3 failed, 127 deselected on BASE |
| `python -m pytest -q` on the seven added functions | 11 passed, 325 deselected |
| `python $E/mutations.py` | preview failed as intended, 11 of 11 detected |
| `python $ROW/independent-review/mask_check.py` and `python $E/oracles.py` | Third matched minimum refusal, then zero-mass stratum refusal |
| `python $E/retry.py` | 12 835409 False accepted |
| `python -m pytest -q test_estimator_invariances.py` | 1 strict XPASS, 134 passed, 4 xfailed |
| `python -m pytest -q test_unmarked.py -k dose_response` | 4 passed, 135 deselected |
| `python $E/unchanged.py`, `python $E/phase.py`, `python $ROW/probes/rev2.py` on both trees, then `python $E/compare.py` | bits 10 identical, phase 4 identical, rev2 8 identical |
| `python $E/options.py`, `python $E/atoms.py`, `python $E/replay.py` | table-free matched, competing matches survival, SDR held True checked |
| `python $E/inventory.py` | Both markers 21, 580, 2558, 21 |
| `python $E/docs_check.py --base HEAD --worktree --body-file $E/docs-review.md` | PASS with 11 page-specific explanations |
| `python $E/offline_docs.py html doctrees` | No module named myst_nb |
| `CLEVERLY_TEST_TIER=static python -m pytest -q tests/unit --tb=short` | 2 failed, 12412 passed, 1 skipped |
| BASE `python -m pytest -q tests/unit/test_red_cell_ledger.py -k 'continuous-time-longitudinal and (a_gated_study_hook_reports_nothing or a_failed_probe_row_is_reported)'` | 2 failed, 86 deselected, same absent longitudinal-rows.csv.gz |
| `ruff check --extend-exclude tests/canonical .` and `ruff format --check --extend-exclude tests/canonical .` | All checks passed, 3471 files already formatted |
| `mypy --cache-dir ../mypy` | Success, no issues found in 418 source files |
| `python $E/select.py $E` | 283 candidate files, deferred 51 |
| `python -m pytest -q $(cat $E/guards.txt) -k 'density or continuous or dose or mtp or mixed or refined_grid or policy'` | 77 passed, 310 deselected |
| `python -m pytest -q $(cat $E/secondary.txt) -k 'density or dose or refit or ratio or atom or replay'` | 95 passed, 201 deselected |
| `python -m pytest -q $(cat $E/core.txt)` then nearest.txt with exclusions below | Stopped at 29 passed, then 185 passed and the unweighted fixture failed |
| BASE single failing zero-numerator test, then `python -m pytest -q tests/unit/test_continuous_msm_weighted_fluctuation.py` after repair | BASE 1 passed, build 18 passed |
| `python -m pytest -q $(cat $E/routes.txt)` with exclusions below | Stopped at 458 passed, 4 deselected |
| `git diff --check -- src docs tests/unit` | Clean |

## Limits

- More than 150 matches. E/more.txt and E/deferred.txt name the 253 files outside the nearest and static selection. See E/checks.txt for run endings. The three partial lists excluded four_blas_threads, w4f_the_review_draw and w4f_factor_one. The last also excluded covers_the_measured_peak.
- Stopped expensive traced integration and reconstruction runs and the later route run at the local check budget. Unfinished coverage includes the remainder of continuous_msm_integral, density_reconstruction, longitudinal_mixed_node and following files in routes.txt. Targeted checks above still cover both recursions and vector laws. No exhaustive option cross product or full test suite.
- Static, mutation and paired runs preceded the unweighted fixture repair. Reran the affected fluctuation file, formatted and linted targeting.py and repeated mypy. The locked dev environment lacks the Sphinx notebook extension. Did not install extra packages or retrieve absent studies.
