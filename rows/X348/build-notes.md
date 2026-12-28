# X348 build notes: stopped at the size limit

The build had a limit of about 600 lines for the test-only inventory. The prototype reached 603 formatted lines before it was complete, so nothing entered the library. The unfinished files are in [prototype/](prototype/): `proto.py` reads the targets, `route.py` matches the rows, `controls.py` holds the controls, `pins.py` the partial exceptions and `plants.py` the two plants. They are not verified and are no evidence.

To go on: raise the limit, or split the inventory (for example the declared estimands first, the scorer maps later).

## Findings

Neither original plant produced an identifiable failure in the 421 selected unit-test modules. Both mutations were restored, with SHA-256 checks in all 11 pytest processes. Missing study data prevents a conclusive result across every test.

| Inventory | Count |
|---|---:|
| Passing point cells | 615 |
| Existing declared estimands | 241 |
| Requiring other sources | 374 |
| Candidate placements | 603 |
| Unresolved candidates | 12 |
| Known label differences | 4 |

These placements remain provisional. No final `UNLICENSED` list or verified placement count exists.

The prototype needed 205 lines for reading targets, 136 for matching rows, 172 for controls and 90 for partial exceptions. Completing independent target checks, ambiguous placements and individual exception reasons would exceed the limit. A smaller implementation would risk trusting the citations it is supposed to check.

## Verification

| Check | Result | Time |
|---|---|---:|
| First 291 modules, both plants | 33,831 passed, 3,785 failed, 2,980 errors | 54m32s |
| Additional 130 modules, both plants | 4,326 passed, 99 failed, 44 errors | 39m25s |
| `ruff check .` | Passed | |
| `ruff format --check .` | 3,919 files passed | |
| Plain `mypy` | 401 files passed | |
| `tests.docs_impact --worktree` | Passed | |

Pytest used `-p no:cacheprovider --basetemp` inside `tmp`. Combined results also included 2,658 skips and two expected failures.

The 6,908 failures and errors comprise 3,492 key errors, 3,048 missing-file errors, 297 runtime errors, 70 assertion failures and one `StopIteration`. The lean checkout accounts for extensive missing evidence. Two support-row failures concerned C09 learners. The additional batch initially failed collection on missing `drtmle/replicates.parquet` and was rerun with continued collection.

## Plants

The two original plants were exercised against existing tests. None of the nine plants was verified against a completed new test.

The planned `test_point_placements` remains unbuilt for T52 P4, T55 ATT substitution, T35 pooled substitution, PAR-to-PAF, bootstrap-to-Wald, dropped pass, duplicate placement, stale exception and new unplaced pass.

## Labels reported for separate review

Coverage and SE ratios belong to the measured target.

| Row | Cell | Measured target | Additional supported target |
|---|---|---|---|
| T52.scaled_var.one_step.binary | `binary_sv_one_step__widened` | ATE .9545 / 1.0058 | EY0 .38092 |
| T13 | `v0_par__correctly_specified` | PAR .9492 / .9810 | PAF[V=0] .18731 |
| T14 | `v0_ate_crossfit__correctly_specified` | Stratum ATE .9546 / .9940 | Pooled ATE .17811 |
| T35.strata | `point_stratified_t_a_v1__correctly_specified` | T_a versus natural, V=1 .9489 / .9984 | All 15 estimates, including T_b V=0 mean 3.09491 |

No labels moved or received approval.
