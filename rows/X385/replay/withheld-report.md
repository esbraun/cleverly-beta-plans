# X385 withheld draws

## Open questions

None identified. Rule 6 resolves the earlier count question. The replay must start from empty output. No replay result was used, no full gate was fitted and neither library worktree nor `row.md` was changed. No commit or push was made.

## Changes and departures

- The worker uses the supplied `withheld.py` unchanged. A flagged on-fit refusal outside a simultaneous family records the name and status under `on.withheld`, with empty rows, flag and pair true and no failure. The off fit must succeed with identical sample seeds. Only this pair skips row comparison. The existing treatment of ordinary recordable fitting failures stays in place.
- Both readings include the flag. Affected class A gates use the class B path, including linked arms and gates sharing a fit charge. Known screens use exact IDs. Sampled screens use the upper count and then the sealed extension where required. G1 parity keeps the largest absolute paired difference under worst omission. Paired gain and repeat spread need exact IDs because the bias sets do not decide them. Private summaries retain their priced unresolved route.
- The fixed-count search found **only `working-model-few-events`** among replay readers. The share gates are `coverage`, `control`, `loss`, `bystander` and `silent` and `varies` decisions. The other check covers the thin cells `hazard_140` and `competing_200`, including coverage, RMS SE ratio and paired width. The class balance uses all decisions. The standalone projection readers have no such required count.
- A short committed prefix stays red. Misses retain the full prefix. Omission removes only in-window contributions and checks `size - r`. For decision gates each draw has at most one shown fit. For every feasible count of removed shown fits, the reader checks both extremes of the withheld count across k whole draws. This preserves partial last draws and the study's exact limits. No replacement enters.
- Study stops persist in `<study>.stop`. The dispatcher skips that study on resume and continues the others. First-stage results are provisional. The mandatory `final` command rechecks completed keys and seeds and recomputes exact readings without fits. It excludes stopped studies and reports all stops together. The shared cap and integrity errors still halt dispatch.
- The current plans HEAD and SHA-256 hashes of the driver and inputs replace the old stamp reconstruction. The runner pins the reviewed checkout. No gate, threshold, seed, registered count or cap changed.
- The policy witness alone uses BASE's `few_folds_allowed()` test context. Without it BASE refuses the patch's single two-fold split before reaching the repaired code. The replay never lowers that floor.

## Injection comparison

`compare_injection.py base tmle scratch/repair-05e1e7a3.patch` applied the injection to BASE in memory and the supplied library hunk separately to the comparison source. All seven injected source modules matched the repaired comparison text exactly. Against unmodified `79bcda53`, the only non-floor function difference was the requested `_observed_course` repair.

| Module | Changed functions matching the repaired source |
| --- | --- |
| `_model_scope` | `_row_support` |
| `estimators.iptw` | `AdaptiveIPTW._targets` |
| `estimators.tmle` | `TMLE._estimates_for`, `TMLE._jackknife`, `TMLE._replicate_refit`, `_arms_read_by_code`, its `inspect_rows`, `_warn_level_hits` |
| `interventions.policy` | `_identity_joint`, `_identity_maps` |
| `longitudinal.baselines` | `fit_gcomp_cell`, `stacked_gcomp_curve` |
| `longitudinal.estimator` | `_SequentialEstimator._fit_draw` and its `report`, `_fit_preflighted`, `_jackknife`, `_replicate_refit` and its `stamp`, `_level_details`, `_msm_estimates`, `_observed_course`, `_parameter_status`, `_project_fits`, `_refit_bound`, `_warn_parameter_statuses`, `_with_levels`, `constant_node_parameters` |
| `longitudinal.sequential` | `constant_last_outcome`, `constant_levels`, `scored_rows` |

The remaining function differences were the three floor functions `_direct_floors`, `_model_floor` and `estimand_interval_floor`. The floor tables and node-variance documentation add no function differences.

## Files changed

Under `plans/rows/X385/replay/`, added `holds.py`, `compare_injection.py`, `policy_check.py`, `test_withheld.py` and `withheld-report.md`. Updated `worker.py`, `streams.py`, `reduce_gates.py`, `sampled.py`, `other_readers.py`, `extend.py`, `replay.py`, `inject.py`, `injection.diff`, `smoke.py`, `test_band.py`, `test_checkpoint.py`, `test_sampled.py`, `gates-report.md` and `runner-brief.md`. Removed `run-readers.json`. Updated the row's `build-report.md`, `plan.md` and `replay-gates.md`.

## Controls and smoke

The supplied controls matched all nine expected outcomes. The three library reads and the study guard classified the withheld estimate. A shown interval, nonfinite value, other status, other message and library guard all stayed stops. `window.py` passed. The zero-loss example passed with 1,999 remaining fits. An originally short window and an over-limit window failed.

Both smoke passes completed **36 keys across 12 studies** with empty failure lists. CPU time was 124.90625 seconds on and 129.140625 off, including setup and resume checks. The isolated fits stayed below half a CPU-hour. The two static band checks and both sizing rounds also passed.

```text
learned-rule-fold-covariance exceptional draw 23
key ["exceptional", 23, 2000]   sample seeds on/off [78310175]
on.withheld {"name":"ey_learned_rule[learned rule]","status":"constant_arm_cell_plugin"}
flag true   pair true   rows []   hit (0.0, 0.0)   no failure
off completed   estimate 0.5495392114430908   SE 0.016451953514776768
off interval [0.5171306555590176, 0.5815327696849547]
```

The screen and pair projection remains **84.777 CPU-hours**. Draw 23 already belongs to the screen and its two fits took 0.734375 CPU-seconds each in the smoke. The 114 shard prices still sum to that projection. Extensions share the 160 CPU-hour cap.

## Tests and mutations

**63 pytest cases passed**, including all 33 sampled cases. Each mutation below failed the named check in memory. Restoring the code passed. Test names omit `test_`.

| Check | Mutation caught |
| --- | --- |
| `library` ×3, `controls` ×5 | Disabled classification for each refused accessor, then forced acceptance of each negative control |
| `band`, `no_flag` | Removed the family exclusion or the flag requirement |
| `off_error`, `sample_seed` | Allowed a numerical failure into the paired failure path or skipped seed equality |
| `resume` | Refit the saved withheld key |
| `readings` ×3 | Kept sampled A fixed, dropped B's prefix flag, bypassed known A exact reading, retained flagged coverage or omitted the wrong ID |
| `pair`, `private` | Kept both flagged rows or suppressed extra withheld attempts |
| `window`, `events` | Kept the original count after removal, accepted short input as full or skipped miss indicators |
| `decisions`, `thin_window` | Removed positions instead of owners, skipped adverse sets or retained the original thin count |
| `stops`, `worker_stop`, `cap_all` | Retried stopped studies, propagated a local failure or ignored the shared hold |
| `reduce_stop`, `extend_stop`, `fail` | Published before finishing the study, leaked stopped rows or ignored an exact failure |
| `parity`, `shared`, `linked` ×2 | Removed the largest difference, lost a shared declaration, skipped S7 misses or disabled S9 referral |
| `policy_check.py` | Restored the declared policy. Mixed visits raised `AttributeError` and the still dose lost inference. All eight repaired combinations passed |
| `test_checkpoint.py` | Changed plans to `974c68013e44e1b7802a36148b27d2cc87aaee78`, BASE, NumPy, worker hash, seed or key individually. All six were refused, including recomputed digests. Ignoring each corresponding field broke its negative test |

Removing the explicit short-window guard alone left BASE's count check effective. Treating the short input as full exposed the error. The earlier sampled mutations are documented in `replay/gates-report.md`. The changed expectations cover deliberate omission and suppression of stopped verdicts.

`checks.py`, `test_band.py` and the band checkpoint passed, including draw 1082, two keys, one pair and resume. The sampled controls reproduced 320 stable ordinary minima in 400 cases with no beaten fixed minimum, and 20 of 20 stable larger cases with zero best single-swap gain. A three-key fixture exercised checkpoint reuse, check, reduction, repeated extension and final with synthetic gate inputs. Ruff and Git whitespace checks passed. `tools/plans_check.py` reported zero errors and five warnings for unavailable commits in `archive/INDEX.md`.

## Exact runner commands

Use the full reviewed plans hash for the placeholder. Start in the parent of the clean Linux checkouts with full BASE, pinned CPython 3.13.7 and empty output.

```sh
set -eu
driver=1baf1cba7aa0bccdb9c39e4e2f12371bd446e046
. env/bin/activate
R="$PWD/plans/rows/X385/replay"
D="$PWD/plans/rows/X385/evidence/replay"
export R D PYTHONPATH="$PWD/base/src:$PWD/base" PYTHONDONTWRITEBYTECODE=1
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
test "$(git -C plans rev-parse HEAD)" = "$driver"
test "$(git -C base rev-parse HEAD)" = edd7cb45c590c772503660c31868caca9dd77a6e
git -C plans diff --quiet HEAD -- rows/X385
python -c 'import cleverly,pathlib; print(cleverly.__file__); assert pathlib.Path(cleverly.__file__).resolve()==pathlib.Path("base/src/cleverly/__init__.py").resolve()'
mkdir -p "$D"
test -z "$(ls -A "$D")"
python "$R/replay.py" run
python "$R/replay.py" check
python "$R/replay.py" reduce
python "$R/replay.py" extend
python "$R/replay.py" final
```

Continue past study stops through `final`. Stop globally on a shared hold, cap, integrity failure or infrastructure error. After interruption restore the environment and repeat the interrupted command on the same directory, skipping initialization. Never reset the ledger. Return stamps, counts, all stops, withheld IDs and statuses, off completion, band diagnostics, both assessments, changed studies, queue, seal, red reversals and unresolved prices. Include stopped studies in the reader repair inventory. Each study with a withheld record needs its reader repaired in the same library pull request. Keep large artifacts on the runner. After writers exit, report the charged seconds even if final exits unsuccessfully.

```sh
python -c 'import os,sqlite3; print(sqlite3.connect("file:"+os.environ["D"]+"/budget.sqlite?mode=ro",uri=True).execute("select sum(n) from cpu").fetchone()[0])'
```

## Limits

Windows used stand-ins for flock and CPU limits. Linux must demonstrate exclusive shard and extension locking, SQLite contention and durability, CPU enforcement, retained crash reservations and restart on the shared volume.

Missing `tests/canonical` replicate and property Parquets prevented full committed-row checks for learned-rule and learned-regimen fold covariance, working-model few events, the incremental comparisons, repeated crossfit, default bands and thin-node supplement. The split property parts for `projection_thin_cells` and `replicate_thin_projections` were absent. Synthetic rows and temporary Parquet fixtures exercised those paths. The smoke and checks establish driver behavior only. No replay verdict or merge clearance is claimed.
