# X392 build report

## Open questions

No statistical question remains open. **Hold the study for review.** The runner needs the reviewed, pushed SHA. This build is uncommitted, so the brief leaves `REV` unset. BASE is `828d34e378617422fb54aac05e9e1abad44c9dc0`.

**No new test failure remains in the checked set.** All 30,920 paired points and their support labels matched BASE. All 24 supplied intervals on excluded probe routes matched bit for bit. The two regressions found during checking were repaired.

## Implementation and departures

I updated the plan before implementation, including both cost figures, the distinction between the 40-row development draws and the independent test, and closure of `ep_assessment`. The pre-run expectation is a **0.5 to 1 percentage point fall in slope coverage at 9 and 10 clusters**. A red there raises the entry by the existing rule.

Projection (P) and score assessment (A) now use the corrected arm totals and the specified dyadic blend for eligible declared-probability log ratios. Fitted equations and local pulls retain their original totals. No threshold, seed, law, gate, floor or support label changed.

- The red tests ran in `tmle` before source edits because the BASE test configuration rejected collection from the sibling tree. Both failed on all 48 curve entries. The maximum relative errors were 0.387198 and 0.386097.
- The collaborative TMLE override needed to forward the new optional argument for signature compatibility. Its estimated-assignment path stays excluded.
- The exhaustive R/L/D lists run as evidence scripts alongside parameterized unit cases. The joint reference independently solves the blocks and reuses the existing leverage and guard kernels. The smoke gain and historical readback are script checks. I used live function substitutions with automatic restoration for mutations.
- BASE already accepts the tiny-score projection that the older probe expected to refuse. Both trees retain the X381 assessment result. Paired cancellation was within 2.89e−15. The unsolved probe retained its fit flag and projection status `max_iter_reached`. I preserved these behaviors.
- The static tier caught a study listed as both dated and pending. I moved its historical attribution into the pending entry. The provenance test caught an unrelated study dependency introduced by a diagnostics import. I removed that dependency. Round-trip CSV parsing is confined to replacement collection.
- I appended four replacement checks to the shared `test_few_cluster_point_estimands_record.py` for completion, stale rows and resume. No existing test was weakened. The search found 660 candidates, so I ran the 123 nearest files and repeated failures only on BASE under the requested cap.

## Section 4 checks

All checks below passed on the restored build. **All 16 mutations failed a test** and were removed. Counts show mismatched entries in the failing assertion.

| Check | Mutation or boundary | Result |
|---|---|---|
| Weighted 24-atom stacked derivative | Differentiate both coordinates and arms in P and A | Full curves and covariance passed at relative 1e−6, absolute 1e−8. Old slope error exceeded .35 |
| Nonsymmetric raw moment | Reverse either residual sign, drop either counterfactual, divide by e, double weights, include third-arm residuals, swap propensity columns | Each of eight failed 4/4 |
| Targeted regression | Substitute initial regression | Failed 960/1,200 after strengthening the witness to check the stored final fit |
| P solve | Substitute B at LU | Failed 960/1,200 |
| Joint maps and deciding vectors | Substitute B at P metric, P final map or A loading | Failed 4/4, 4/4 and 8/49 |
| Local pulls | Use signed totals in P or A | Each failed 4/4 |
| Slice divisors | Use pooled prefix instead of indexed fold rows | Failed 229/240 |
| Pencil and conditioning | Three bases, zero weight, one effective row, near floor, invalid and nonfinite inputs, factorization failure | Factors 1, 1, ½, ⅛, 1/256. Last minimum .60546875. Seed 5135 used ½ |
| Dispatch and replay | Weights, strata, clusters, missingness, folds including zero mass, repeats, retargeting, saved fits, fast bootstrap and memory boundaries | Passed tested combinations. Weighted fold slope .11481731 retained, SE .10391095 → .09887314 |
| Guards and mappings | Saturation, zero design, constant arm, paired contrast, JK1 and draw 17 | Both draw-17 intervals withheld, silent shares .932642 and .927674. Derived results respected the guard |
| Saved results and smoke | BASE bytes, fresh round trips, plots and stacked known W1 | Six readback cases and both plots passed. The specified interval returned |

## Paired comparison

The scripts compared hexadecimal point values and support labels within each draw. The 475 common failed fits had matching exception classes, with 269 data, 198 capability and 8 linear algebra errors. No fit changed success status. Counts below are intervals.

| Draws | BASE shown | Lost | Gained |
|---|---:|---:|---:|
| Plan ordinary, 80/120/600 | 444 | 0 | 0 |
| Plan scope, 40 | 86 | 27 | 7 |
| Plan scope, 120 | 195 | 43 | 4 |
| Plan scope, 600 | 331 | 8 | 0 |
| Plan random, 40 | 175 | 4 | 0 |
| Plan random, 120 | 587 | 3 | 1 |
| Plan random, 600 | 717 | 0 | 0 |
| Few events | 703 | 5 | 1 |
| Review scope, 120 fixed | 194 | 40 | 14 |
| Review scope, 120 logistic | 193 | 34 | 17 |
| Review scope, 600 logistic | 211 | 5 | 0 |
| Review seven designs | 21,980 | 13 | 3 |
| Review scope, 2,000/6,000 | 1,814 | 0 | 0 |
| **Total** | **27,630** | **182** | **47** |

The review costs reproduced, including **74 of 387 lost and 31 gained at 120 rows**. The older random probes showed 173 and 584 at 40 and 120 rows. BASE had one additional successful A fit at each size. Scope-40 A split its failures 75/8 instead of 70/13 between data and linear algebra errors. These differences were shared by both trees.

The route probes separately matched 212 points and labels. Excluded estimates matched on inference status, SE and both endpoints across estimated assignment, difference, missing, sample, retarget and CDE cases.

## Study preparation

The replacement mode declares seven law shards of nine keys, checks inherited hashes and provenance, resumes checkpoints, requires the exact completed set, replaces complete keys and recomputes the merged tables. A rehearsal using historical rows and synthetic source metadata reproduced inherited rows and floors. It exercised 2,520 replacement property rows, 484 accounting rows, 91 failure rows, 1,008 moment rows and 50,396 audit rows.

I drew one frame per shard, six at J=39 replicate 0 and `unequal_share` at J=10 replicate 1. Both trees used the same frames. All 280 points matched byte for byte and 140 estimated-assignment readings matched. Stacked known W1 changed from trigger `other` to clear, SE .4519916702 → .4250820433. I corrected an integer-mask error in the gain-list display and checked the recorded triggers without drawing again.

## Files changed

Paths below are relative to their repositories.

- `tmle/src/cleverly/` — `inference/influence.py`, `effect_curves.py`, `estimators/{tmle,ctmle,_memory}.py`, `targets/base.py`, `_reruns_pending.py`.
- `tmle/tests/` — `unit/test_{log_ratio_inference,few_cluster_point_estimands_record}.py`, `studies/few_cluster_point_estimands.py`, `canonical/{recorded-before,reruns-pending}.md`.
- `tmle/docs/` — `roadmap.md`, `roadmap-delivered.md`, `user-guide/{conditional-effects,run-time-and-memory}.md`, `technical-reference/{conditional-effects,cv-tmle,evidence,index,inference,point-treatment-tmle}.md` and its `method-evidence/{few-cluster-point-estimands,projection-thin-cells,validation-grid}.md`.
- `plans/rows/X392/` — `plan.md`, `studies/runner-brief.md`, `build-report.md` and `evidence/build/` with scripts, transcripts, comparison records, test lists and documentation waiver.

## Commands and last lines

Commands are abbreviated relative to each checkout. I checked `cleverly.__file__` against the selected tree and ran pytest serially with distinct temporary directories. The lists and fuller endings are in `evidence/build/checks.txt` and adjacent transcripts.

| Command | Last line or outcome |
|---|---|
| `python mutate.py` | restored |
| `python routes_build.py` | identical points and labels 212 unchanged excluded intervals 24 |
| `python readback.py` | plot 1 |
| `python paired_build.py`, `python counts.py` | Seven designs lost 13 and gained 3. Smoke trigger cleared |
| `python smoke.py` | identical points 280 unchanged estimated rows 140 |
| `python dry.py mergeFinal` | dry combine only, synthetic source. all inherited rows and floors match |
| `CLEVERLY_TEST_TIER=static pytest -q tests/unit` | 16 failed, 12,249 passed, 1 skipped |
| BASE `pytest @static-failures.txt` | 15 failed, 1 passed |
| `pytest @selected.txt` | 10 failed, 19,112 passed, 2 skipped, 1 xfailed, 25,599 warnings, 1 error |
| BASE `pytest @nearest-failures.txt` | 9 failed, 1 passed, 1 error |
| Repaired ledger, provenance, study design and record | 927 passed |
| Expanded inference and documentation links | 8,685 passed, 19 warnings |
| Final collector, design, provenance and inference | 372 passed, 19 warnings |
| `ruff check .` and `ruff format --check .` | All checks passed! 4089 files already formatted |
| `mypy` | Success: no issues found in 414 source files |
| `python impact.py --body-file body.md` and scoped `git diff --check` | PASS and no whitespace errors |

## Limits and outstanding verification

- **13 BASE failures** in `test_ci_scope_sites.py` came from Bash failing to start.
- **12 lean-checkout cases** also reproduced on BASE. Missing `continuous_time_longitudinal/longitudinal-rows.csv.gz` blocked two ledger checks. Missing `property-replicates.parquet` blocked one adaptive IPTW band check, two thin-projection checks and one score-assessment replay. Missing pilot gates and cells in the longitudinal designs and MSM records blocked five checks. Missing `few_cluster_floor_tmle/pilot-raw-log.csv.gz` blocked floor reconstruction.
- Offline `python docs_offline.py` stopped at missing `myst_nb`. I did not install dependencies, run the full suite, run `test_method_evidence.py` or fetch absent data. The finite probes do not establish equality for every possible input.
- The full study, largest-key timing and RSS, fresh red-cell diagnoses, registration and regenerated evidence pages remain for the reviewed run. No study verdict or floor was changed. Nothing was committed or pushed.
