# X408 build report

## Open question for review

Does §4 B1 count the documented infinite Satterthwaite limit and undefined endpoints of a withheld diagnostic interval as required finite numbers? On development seed 408999, hazard part 0, index 0, main's any-event T has status `out_of_range_plugin`, point 1, plug-in SE 0.012931183312600677, infinite `small_sample_df` and two NaN plug-in endpoints. Run `python B/df_probe.py scratch/smoke3` after the rehearsal. See `B/df.out` and `satterthwaite_df` in `inference/influence.py`.

The development comparator preserves those states distinctly from absent fields and compares them across runs. It rejects nonfinite points, variances, curves, plug-in SEs and required public inference. Please resolve the scope of the finite-number requirement before freezing. I found no disagreement with the statistical rule in §§2.1a, 3 or 4.

**Review status** — 72 X408 tests passed. All 41 code mutations failed as intended. The 917 comparisons against BASE plus the table fix had zero discrepancies. All 20 failures from the wider checks reproduced on BASE. The final test remains pending. I drew no reserved samples, left “Harness commit pending” intact and made no commit or push.

## Scope and departures

- Library `tmle` on `codex/x408` at `7b178eda024dfbb2a49cdd3ddca4a5ffae43e473`. Plans on `codex/x408-build-report` at `a65de6342e0893d3d57968769c0fed5196f3ca51`. Below, B and H mean `plans/rows/X408/evidence/build` and `plans/rows/X408/evidence/harness`.
- Git was read-only. I kept the first change as `B/table.patch` and applied its estimator hunk in memory for comparisons, checking the original lines. The separate BASE worktree stayed clean.
- I used the supplied newer BASE. I adapted the review scripts' directory assumptions in memory. The initial table counts differ from the earlier review. For indices 0–419 on iterated means and 0–39 on hazard, counts for old versus corrected, old versus old and corrected versus corrected were 3/12/0 and 0/1/0. The review reported 4/12/0 and 2/0/0. Separate checks reproduced the display issue at 57 and 64 for both methods and 197 for iterated means. Iterated mean 222 did not reproduce it here. **No kept row moved with both sides corrected.**
- The initial T1–T7 file had 45 cases. I expanded the tests during implementation and verification. The saturated iterated mean attained the exact hand values. The unconverged hazard reached about 0.999875 for the total, so I used its attained conditional predictions for the curve check. I preserved the existing inferential `unmeasured_estimand_plugin` status on the delete-cluster example.
- Competing-event fits cannot enter `_frequency_eligible`. I exercised the materialized bootstrap on those fits and ran the existing fast-path tests on eligible routes. Existing draw, variance-copy and serialization paths carry the records without additional estimators or callbacks.
- The requested search limit replaced the full fast suite and a second full run. The library checkout lacks study data and the offline docs environment lacks extensions. Details follow. I changed no X385 lines, thresholds, laws, floors or shared status text and weakened no test.

## Implementation and files

**Commit the table patch first.** Its complete file list is

1. `src/cleverly/longitudinal/estimator.py`
2. `tests/unit/test_longitudinal_repeats.py`

The shared test file only gains a regression for a mixed table. BASE hid a `sparse_arm_plugin` row's SE of 0.01876577826902267. The patch uses each row's inference availability and preserves the diagnostic layout.

The remaining library change also touches the estimator and adds or edits `src/cleverly/inference/{_incidence,influence,results}.py` and `tests/unit/test_longitudinal_incidence_total.py`. Each draw records first events and survivors by plan, signed contributions and qualifying static hazard coverage. The decision compares the largest missing distance with the sum of within-plan ranges. A new hit changes only finished derived inference, support and associated displays. A lost terminal loading on a stored input also disqualifies the same plan when another cause still carries its supplement.

Documentation changes are under `docs/` in `architecture-invariants.md`, `development/releases.md`, `roadmap.md`, `technical-reference/{inference,longitudinal-tmle,scope-and-refusals}.md` and `user-guide/{inference,longitudinal-estimators,results-assessment,survival-competing-events}.md`. The last two also needed corrections to existing advice. Three longitudinal call docstrings explain the status.

H contains `README.md`, `schedule.py`, `dependencies.txt`, `supports.csv`, `closed.py`, `expected.py`, `worker.py`, `comparator.py`, `run.py` and `break_{closed,worker,comparator}.py`. B contains the patch, `body.md`, the scripts and lists below, `overlay.py`, compact outputs and development JSON summaries. The report is `plans/rows/X408/build-report.md`.

## Derivation and tests

Differentiating the fitted projection score gives \(G\,d\beta=\sum_{ic}w_i h_{ic}D_{ic}^{T}dY_{ic}\), where \(G=\sum_{ic}w_i h_{ic}\sigma_{ic}D_{ic}^{T}D_{ic}\). For log, \(\sigma=\mu\). For logit, \(\sigma=\mu(1-\mu)\). The row leaf is \(w_i h_{ic}D_{ic}G^{-1}\). There is no link factor on the input side. Summing positive and negative parts separately preserves the absolute scale before cancellation. For person-varying designs the cell sum measures a common input shift.

On the table-only state the initial file gave **41 failed, 4 passed**. The final file gave **72 passed**. Each mutation below failed its test and was removed. `B/mut4.out` records 27 distinct unmutated controls and 41 red mutations.

| Check | Coverage and mutations caught |
|---|---|
| T1 | Exact 1, 0.7, 0.3 and RMST 1.5, raw first-event enumeration, reordered causes, both models and centred curves. Caught a swapped sign, lost cause, lost reference and reversed curve. T2 also caught cumulative double counting. |
| T2 | Zero and positive weights, censoring, prior failure, clusters, one surviving fold, empty terminal set, one key, one seen cause and mixed draws. Caught removal of each of the five row predicates and replacement of the cause union. |
| T3 | Totals, complement, log, ratio, transform, offsets, gradients, cancellations, 0.9 weights, one survivor, three plans, unequal grids, stored and saved restricted means and filtered contrasts. Caught lost tolerance, absolute cutoff, X350, missing zero guard, maximum instead of summed width and lost cancellation. |
| T4 | Bytes, covariance, accessors, labels, tables, bands, bootstrap marks, resample-only loss, refits, bound replays and isotonic movement. Caught refit and replay record loss and a reversed derived curve. |
| T5 | SDR, two-decision IPSI, stochastic policies, later covariate, both baselines, simulation, separable arms, projections, plots, assessment and sensitivity. Caught swapped read columns, pooled terms and a missing projection hook. |
| T6 | Identity, log, logit, 7×rule, raw and eligible marginal reconstruction, varying weights, extra terms, repeats and rank refusals. Caught scaling loss, plan reversal, erased cancelling cell, both wrong link derivatives, one draw only, sign shortcut, collapsed subtotals, marginal-only projection and truncated direction. |
| T7 | Static and dynamic hazards, one to three visits, two and three causes, absent causes, tiny mass, folds, repeats, JK1 in both modes and cluster jackknife. Caught ignored mass, row coverage, whole-cell survivor, node, loading and gradient checks, use of supplemented width and lost nodes on direct and nested copies. Six independent fixture damages also withdrew the exemption. |

The nested-copy regression first failed because a covered sibling retained its exemption after another stored cause lost its loading. The repair checks all terminal inputs of that plan. I reran the affected file and the 20 wider failures.

## Numerical comparison and development harness

Across 19 cases, `B/compare.py` compared 917 reported estimates, draw results, replays, functions and table entries. It checked floating-point bytes and array shapes, dtypes and bytes, including curves, variance, plug-in spread, degrees of freedom, bootstrap and replicate fields. **66 expected transitions, 851 unchanged, zero discrepancies.** The comparison excluded the new records and allowed the planned status, support and display changes on hits. The symmetric JK1 refit control at visit one had variance −6.505213034913027e−19 and a nonfinite spread on both sides. That establishes byte equality only. I left the variance untouched.

The last development rehearsal used 408993 for A and 408999 plus part for B. A made 1,235 attempts in 24 cells, passed over 1,139 with survivors and zero empty sets, and accepted 96. All 576 primary comparisons agreed. The separate support exhaustion passed 3,360 comparisons. Integer coverage and loss splits are in `B/dev-A-*.json`.

| B method | Full / other | Supplemented | Estimate / function pairs | Changed / retained | Worst point / SE gaps | Peak worker bytes |
|---|---:|---:|---:|---:|---:|---:|
| Iterated mean | 12 / 10 | 0 | 1,755 / 1,437 | 62 / 304 | 0 / 0 | 252,190,720 |
| Hazard | 11 / 7 | 6 | 1,485 / 1,188 | 25 / 280 | 0 / 0 | 256,405,504 |

Both scaled iterated-mean gaps were zero. The 19 development processes ran sequentially and exited successfully. The comparator checked all three pairs, hook snapshots, independent on/off calls, event paths, exact normalized weights, treatment and plan arrays, table fields, prior statuses and B4. Raw rows and logs remain outside the repositories.

The negative controls rejected altered scores, decisions, signs, schedules, generator data, host, CPU, features, kernel, resolved BLAS and thread settings. They also rejected empty, duplicate and stale results, file reuse, skipped or leaked hooks, paired errors, missing tables, columns, keys, df and labels, NaN, incorrect statuses, shared bad weights, moved plans, B4 loss, in-place mutation by 1e−13, a hazard gap above 1e−9, a positive gap at zero SE and a scaled miss. Hazard 770401 index 26 returned 0 for the repaired log1p probe.

## Commands and last results

Commands use `env/Scripts/python.exe` as `python`, with bytecode disabled, the selected worktree's absolute `src` and root first on PYTHONPATH and the import location checked. B and H are the paths above. Library checks ran from the selected worktree with the corresponding relative paths. Each pytest invocation used a fresh temporary directory under `tmp`.

| Command or group | Last result |
|---|---|
| `python B/review.py r_leaf.py`, `r_link.py`, `r_table.py METHOD START STOP` on BASE | Maximum gaps 9.45135081309445e−10 logit and 1.6190360163648165e−10 log. With the link leaves, 0/22 totals and 22/22 differences shown for each link. Table counts above. |
| `git -C base apply --check ../B/table.patch`, `python B/table_test.py base` and `table`, `pytest -k incidence` on the repeats file | Exit 0 for patch check. BASE red at `std_err`, BASE plus table passed. 2 passed, 119 deselected. |
| `python B/mutate.py`, `python B/options.py` | All restored, 27 unmutated controls. 72 fit and replay results checked with combined strata, clusters, weights, missing outcomes, bootstrap, persistence and both bounds. |
| `python B/compare.py TREE scratch/snapshot2.json` for base then tmle | 917 comparisons, 0 discrepancies. |
| `python H/run.py dev scratch/smoke3`, `python H/break_{closed,comparator,worker}.py scratch/smoke3` individually | Zero gaps. Support controls passed. Development schedule verified. 770401 index 26 log1p 0.0. |
| `python B/studies.py` and source search under `tests/studies` | 251 studies, 4,258 summaries, 421,070 properties, 49,699 CIF rows, 22 candidates. No detected moving study. |
| `python B/docs.py`, `python -m tests.prose` on changed pages, `python B/offline_docs.py` | Earlier visit example passed with a sparse influence warning. Docs impact PASS with two design-page waivers in `body.md`. Prose reported long sentences and paragraphs. Sphinx stopped at missing `myst_nb`. |
| `python B/select_tests.py` | 8 matching static files, 140 nearest files, 420 further matches deferred. Lists in `static.txt`, `near.txt`, `other.txt`. Included memory guards and reviewed-function lists. |
| `CLEVERLY_TEST_TIER=static python -m pytest -q -n 2 --dist loadgroup tests/unit` | 15 failed, 12,249 passed, 1 skipped in 191.71 s. |
| `python -m pytest -q -n 2 --dist loadgroup` with `near.txt` | 5 failed, 9,563 passed, 32 skipped, 2,243 warnings in 3,489.11 s. |
| `python -m pytest -q -n 0` with `failed.txt` on BASE, then with the affected test file added on the build | BASE 20 failed in 78.37 s. Build 20 failed, 72 passed, 54 warnings in 116.50 s. |
| `python B/results.py static1 near1 repair1 basefail` | `build only []` and `base only []`. |
| `python -m ruff check .`, `python -m ruff format --check .`, `python -m mypy`, `git diff --check -- src tests/unit docs` | All checks passed. 4,091 files formatted. No issues in 415 source files. Diff check clean. |
| `python B/archive.py` | Archived 19 successful development exits. |

## Remaining limits

- **Environment and golden failures on both trees.** Thirteen `test_ci_scope_sites.py` tests could not start Bash successfully. `test_hazard_walk_blocks.py::test_the_one_block_fits_are_the_golden_fits` gave 0.08182591973346844 versus 0.08182591960040923, relative gap 1.62612535e−9.
- **Six missing-data failures on both trees.** Under `tests/canonical/`, `continuous_time_longitudinal/longitudinal-rows.csv.gz` blocked two ledger checks, `working_model_few_events/property-replicates.parquet` blocked two design checks, `point_survival/property-replicates.parquet` blocked the G14 census and `ltmle/replicates.parquet` blocked the bootstrap canonical-row check.
- **Study scope.** All 251 studies had sparse files. Twenty candidate rows concerned other engines or single events. The two remaining `V_apart` rows have zero cell sums after centring and opposite cause slopes. I found no invalidated claim and ran no study. Missing replicate tables prevent verification of per-draw movements and unreported aliases.
- **Other omissions.** The 33 skips covered 27 inadmissible refutation cases, two absent competing-study artifacts, two platform memory checks, one lean-checkout check and the joint memory guard requiring Torch. The full suite, `test_method_evidence.py`, deferred files and final statistical test were left unrun as instructed. The offline HTML build remains unverified. No network access was used.
