# X442 · S3 · DR-TMLE arm support

## Open questions

- **What should a saved fit and its diagnostics expose for an omitted arm?**
  The stop applies. A guarded `ey0` fit stores both arms, reports both sets of correction
  scores and, after loading, retargets to `ey1`. See `evidence/build/audit.py` and
  `audit.txt`. With B against A and zero weight on C, TMLE and CTMLE finish, guarded
  DR-TMLE still raises a sample-weight ValueError. Deleting C changes the treatment
  fit, so it cannot serve as a numerical equality control. See `pair.py` and `pair.txt`.
- **How should the separate missing-outcome construction handle a weightless unused arm?**
  Both versions raise ZeroDivisionError on the in-sample probe. Cross-fitting this
  construction already raises CapabilityError. See `routes.py` and both route logs.

## Scope and departures

The plan and build use f001187cbed6cd4d09001d1c7d514eac461021a9. No intervening
merge, unexplained anchor change or rule change. No X442 scope file was present.
X437 added the shared check and wired the fallback. X361 supplied the fallback.
Nearby merged work includes X419, X421, X422, X423 and X427 in the point estimator,
X352 in strata, and X356 and X359 in projection reductions. No count was rebased.

Branch file overlap was checked from commit trees. Review X385 at 3b1640ed6 in
`TMLE._retarget_detailed` and the mean readers, X413 at b37aa71d1 in that path and
`DRTMLE._nuisances`, guard and classification hooks, X436 at ce3259454 in
`TMLE._repeat_draws`, the support checks and `refuse_untrainable_stratum_folds`.
These are inspection targets. The filtered clone lacked the branch blobs for
function-level confirmation. No branch was checked out.

The stop leaves the all-arm reduction loop, its structural fold checks and guarded
targeting intact. `estimators/reduced.py:706` fixes column order, and lines 815–858
read arm training masks and distance bounds. `estimators/drtmle.py:1120` checks
the cache and line 1692 reads bounds. `validation/drtmle.py:830` pairs each
stored score with its arm correction and line 918 emits arm distances.
The assessment and score reports therefore have observable inputs even before
considering plots, warnings, counts, replays or future cautions. No imputation,
column removal, stream change or reduction fit saving was attempted.

## Changes

Paths below are relative to the library, with estimator filenames under
`src/cleverly/estimators`. Production changes add 45 lines and remove 35.

- `drtmle.py:1145,1332,1502,1986,1999,2137` uses the resolved request on preflight,
  planning and internal fits. The shared mass check replaces the duplicate loop.
  The construction decision remains joint so saved fits can serve later targets.
- `tmle.py:9083,9157,9170,9180` retains absent-level errors for the fallback and
  checks respondent weight in guarded training strata over all repeat assignments.
  `tmle.py:11701` lets fallback mean targeting rely on that validation. The mean
  submodel ignores arm fractions.
- `tests/unit/test_drtmle_flexible.py:801` adds deterministic fixtures and tests.
  No existing assertion, threshold, label, seed or law changed. The existing
  module remains in the every tier. No new mapping or CI budget entry is needed.
- `docs/technical-reference/dr-tmle/index.md:25`, `supported-estimands.md:98,192`
  and `docs/technical-reference/point-treatment-tmle.md:650` describe the boundary.
  Draft release bullets are in `evidence/build/release.md`. No PR link exists yet.

## Tests and controls

The initial five failures and one passing control reproduced on BASE after
correcting the fixture. Five design columns selected the fallback, so the nested
fold witness uses three to exercise the guard. The stratified control uses the
observed mean at constant declared odds. An explicit empty guard still requires
all stratum shares. Deleting the entire unused binary arm loses the second level.

| Test in test_drtmle_flexible.py | Control or mutation | Result |
| --- | --- | --- |
| 831 test_unused_arm_weight | require every arm | both cases failed |
| 849 test_narrow_arm_bootstrap | use self.estimands | failed |
| 860 test_fold_arm_weight | bypass nested check | first and later repeats failed, outer control passed |
| 889 test_needed_arm_weight | disable shared helper | sample and stratum reached learner sentinel |
| 905 test_absent_arm_in_stratum | positive weights, physically missing level | clear refusal preserved |

All mutations were removed. Nine focused cases passed. No existing test was weakened.

## Comparisons and registrations

`compare.py` hashed serialized estimates, status, split assignments, loaded
retargets, warning categories and messages and fit call sequences. All nine
payloads and the complete captured output matched BASE. Cases covered plain,
stratified, clustered, unequal positive weights, partial zeros, repeated splits,
missing outcomes, effective guards and joint bootstrap. These traces count
fit calls including wrappers. There was no count change for the narrower requests.

With zero mass on arm 1, six new fallback configurations passed fitting, loading,
retargeting, refitting and bootstrap, including strata with clusters, unequal
weights and two repeats together. A retarget on just the first draw differed by
one rounding unit from the repeated estimate. Combining both draws reproduced it.

No registered cell is known to move. `studies.py` scanned 253 registrations,
56 candidate records and 26 linked modules. Zero literal single-arm requests
were found. Joint fits may report just one coefficient or contrast. The
few-cluster arm study requests both means and the contrast, the sparse arm
DR-TMLE cell includes ATE, and the composite pair uses joint statistics.
This source inventory cannot certify every dynamically assembled request.
No simulation, registered draw or study rerun was made.

## Commands and limitations

See `evidence/build/reproduce.sh`, `checks.sh`, `nearest.sh` and corresponding logs.
The persistent shell used the locked Python 3.13 environment with one numerical
thread. Both checkout imports were verified. A relative pytest cache setting
failed during startup and was replaced with a normalized directory.

| Command | Last line or result |
| --- | --- |
| Focused pytest on BASE | 5 failed, 1 passed, 107 deselected |
| Focused pytest after restoring mutations | 9 passed, 107 deselected, 2 warnings |
| cmp base.compare tmle.compare | exit 0, no output |
| python studies.py | registered scenarios with literal candidates 0 |
| Scoped docs impact with BASE and worktree | PASS |
| python -m tests.prose on each changed page | existing long sentences, no new finding |
| ruff check, excluding canonical | All checks passed! |
| ruff format --check, same exclusion | 3476 files already formatted |
| mypy | Success, no issues found in 418 source files |
| CLEVERLY_TEST_TIER=static pytest on 31 modules | 2 failed, 1085 passed in 220.33s |
| pytest on test_point_memory_guard.py and test_point_arm_weight.py | 133 passed, 11 warnings in 76.49s |

Both static failures were ledger checks for the absent
`continuous_time_longitudinal/longitudinal-rows.csv.gz`. No artifact was fetched.
The static selection includes the reviewed-function checks. Ten modules were
left out to avoid broad file scans, listed in `checks.sh`. The docs impact
wrapper limits Git to source, docs and unit tests. The nox docs session installs
the project, outside the authorized sync. No Sphinx build was verified.

The route search found 454 files. `routes-inventory.txt` names them and
`nearest.sh` records the selection and deselections, including registered draws.
The broader pytest run stopped at the CPU budget with 330 passed, 15 deselected
and 161 warnings in 285.88s. Its remaining tests are unverified. The separate
memory and arm run overlaps this selection, so the counts are not additive.
No other regression failure required a BASE rerun. The independent plan and
build review remains outstanding.
