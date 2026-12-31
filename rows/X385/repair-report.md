# X385 repair report

## Open questions

1. **Which histories count for a fitted mixed visit?** A categorical map that only changes its own training histories keeps the interval. Adding an untouched dose to the same visit loses it. [mixed.py](evidence/repair/mixed.py) reproduces this inconsistency in `05e1e7a3`. The plan requires all eligible histories but does not explicitly assign them to folds for a mixed visit. [mixed.patch](evidence/repair/mixed.patch) uses the held-out owner, consistent with the categorical path. It passes in memory. I left it unapplied.
2. **How should the older repeated SDR checks handle withheld estimates?** Four tests fail only on X385. [sdr.py](evidence/repair/sdr.py) reproduces the two control failures. [failures.txt](evidence/repair/failures.txt) gives all four pytest IDs. I left the study and its tests unchanged under the exclusion on study readers.

**Findings 4 and 5 are repaired.** The only implementation change is in the working-model warning. No threshold, seed, law, gate, floor or support label changed. No commit or push.

## Independent review

| Commit | Verdict and checks |
| --- | --- |
| `010f7954` | **Pass.** Compared the merge with both `79bcda53` and `d7aaee6a`. The jackknife gets the original refit columns and the resolved plans. Delete-one fits reuse the fold policies with level checks off. The full fit restores the withheld mean and contrast. The retained control had identical delete-one values and interval with the check on and off. Bound replay checked levels before isotonic projection, passed both moves to the pooled read and retained both withheld risks and their contrasts. Working-model replay received the resolved plans. |
| `05e1e7a3` | **One fault.** Reading resolved policies fixes the dose-only identity case and the mixed-visit crash. A shift in just one fold still counts. The mixed categorical component is checked against other folds’ histories as well. See the failing test below. |
| `4df31990` | **Pass.** The four tests isolate leverage with the level check off. With it on, `most` had one untreated follower, so its contrast inherited `constant_arm_cell_plugin`. `nearly` alone stayed sparse. Zero treated followers gave no hit, one and two each had one outcome value, and retargeting preserved the status. For `few`, all eight untreated followers had one value. `none` stayed sparse and the static control kept inference. |
| `dd0a4261` | **Pass.** With checks on, only the super-learner case of the five small-pair examples had a constant arm, with 28 treated followers. The other four retained their sparse or few-cluster status. Both arms varied at 30 clusters. The recorded learned-rule mean floor was 39. The applicable unverified floor is 40, so `unmeasured_estimand_plugin` comes first there. |

[review.py](evidence/repair/review.py) records counts and statuses with the library checks enabled, using the existing small-fold test fixture for the pair cases. [merge.py](evidence/repair/merge.py) restored jackknife intervals in memory and both variants failed. Skipping the working-model check triggered `longitudinal_replay_fitted_bound_mismatch`, explaining why the public curve test catches it.

### Fitted-policy fault

In `src/cleverly/longitudinal/estimator.py`, `_observed_course` passes the same eligible rows to every mixed fold. The categorical path uses the maps stitched by held-out row. [mixed.py](evidence/repair/mixed.py) holds the first visit natural and makes one earlier level constant. Each of five fitted maps sets B to zero only on histories it trained on.

| Map changes | B alone | B with untouched D |
| --- | --- | --- |
| Held-out histories | `constant_node_plugin` | `constant_node_plugin` |
| Training histories only | `influence_curve` | `constant_node_plugin` |

The equality assertion fails on the second row. On main both columns keep inference in both rows because the new check is absent. [candidate.py](evidence/repair/candidate.py) applies the proposed hunk in memory. It intersects eligibility with fold ownership for the mixed check and preserves the dose declaration test. Both columns then agree in each row.

[folds.py](evidence/repair/folds.py) combined an earlier natural visit, censoring and zero weights. The moving policies scored 0, 15, 12, 17 and 12 rows by fold. The empty fold contributed no hit. The identity fit kept inference through serialization and bound replay. The fitted-policy and jackknife suites also exercised different folds, saved refits, refused repeats and multiple supplied splits, and the full-refit bootstrap refusal.

## Repairs and mutations

**4. Working-model warning.** In `src/cleverly/longitudinal/estimator.py`, a pooled hit ends the block search for that coefficient and cell. A block-only hit says “one separate part of the model”. The three new cases in `tests/unit/test_constant_level.py` ran first. The pooled-only case uses a spread visible on the smaller block scale. The block-only case varies the pooled outcomes. In the overlap case five details became two, one per affected coefficient. The first run had two failures and one pass. All three now pass. Restoring duplicates, skipping either check and restoring the number each failed a case.

**5. Measured floors.** Each page under `docs/technical-reference/method-evidence/` now distinguishes the package floor from the run’s `floor` column. The files below are under `tests/canonical/`.

| Page | Measured record | Entries |
| --- | --- | ---: |
| `few-cluster-longitudinal-designs.md` | `few_cluster_longitudinal_designs/point-floors.csv` | 448 |
| `few-cluster-longitudinal-msm.md` | `few_cluster_longitudinal_msm/point-floors.csv` | 180 |
| `few-cluster-point-estimands.md` | `few_cluster_point_estimands/point-floors.csv` | 121 |

[pages.py](evidence/repair/pages.py) read all three columns and detected deleting or substituting each file reference in memory. The committed-record and page tests passed. The prose report flagged no new text.

## Comparison with dd0a4261

[compare.py](evidence/repair/compare.py) loaded the committed and repaired versions of `_msm_estimates` in turn and verified the rest of the file matched. It was the only changed source file. All **nine coefficients** across the three warning cases matched exactly. Five intervals remained available and four stayed withheld. [compare.out](evidence/repair/compare.out) records hexadecimal floats for estimates, diagnostic standard errors and intervals, plus reported standard errors and endpoints where available. Availability, inference status, support label, reason and floor all matched. This comparison excludes the proposed policy patch.

## Commands and last lines

Used `env/Scripts/python.exe` as `python`, the selected worktree’s absolute `src` and root first on `PYTHONPATH`, and verified `cleverly.__file__` under that tree. Bytecode was off. Caches and fresh pytest directories were under `tmp`. Pytest ran serially with `-q -n 0 --dist loadgroup`. E denotes `plans/rows/X385/evidence/repair`. Counts below are per run and can overlap.

| Command or selection | Final result |
| --- | --- |
| `python -m pytest tests/unit/test_constant_level.py -k projection_warning` | 2 failed, 1 passed before repair. 3 passed after |
| `python -m pytest` on [targets.txt](evidence/repair/targets.txt), 42 files including fitted policy, arm leverage and constant level | 9 failed, 8,140 passed |
| Same nine failing IDs on `base` | 5 failed, 4 passed |
| `python -m pytest` on [additional.txt](evidence/repair/additional.txt), nine files | 1 failed, 404 passed. Same failure on `base` |
| `python -m pytest tests/unit/test_method_evidence.py` restricted to the three pages’ study slugs and `longitudinal-sdr` | 211 passed, 82 skipped, 18,119 deselected |
| `CLEVERLY_TEST_TIER=static python -m pytest tests/unit` | 15 failed, 12,243 passed, 1 skipped. All 15 failed on `base` |
| `python -m ruff check .` and `python -m ruff format --check .` | All checks passed. 4,085 files already formatted |
| `python -m mypy` | Success, no issues in 414 source files |
| `python -m tests.prose --path <page>` for each page | 20, 25 and 24 long sentences respectively, all outside the edits |
| `python E/impact.py --worktree --base d7aaee6a --body-file E/body.md` | PASS. The wrapper scopes Git diffs away from the study archive. [body.md](evidence/repair/body.md) supplies the two CI-page waivers for registering the new test under the existing tier rule |
| `python E/compare.py`, `python E/candidate.py`, `python E/folds.py`, `python E/review.py` | PASS on each. The other probe results are beside their scripts |
| `git diff --check -- docs src tests/unit` | Clean |
| `python tools/plans_check.py` in `plans` | 0 errors, 5 warnings about unavailable archive commits |

## Failures and limits

- **Four failures unique to X385** in `tests/unit/test_sdr_repeated_method_study.py`. The horizon 2 and 3 controls request `.std_error`, the P1 pilot requests `.ci`, and the P2 joint band expects two withheld horizon 3 members. These calls concern the level rule. They do not use the repaired warning to decide availability.
- **Twenty-one failures reproduced on main.** Five pairing checks lacked `sdr_repeated/pr-b-replicates.parquet` or `sdr_repeated/replicates.parquet`. Two ledger checks lacked `continuous_time_longitudinal/longitudinal-rows.csv.gz`. Git marks all three files absent under `tests/canonical/`. Bash could not start for 13 CI scope tests. The hazard golden fit differed by the same absolute `1.33059203e-10` on both trees.
- The offline Sphinx build stopped on both trees at missing `myst_nb`. I could not verify rendered HTML. I ran no full fast suite, fetched no files and did no study replay or study-reader repair.
