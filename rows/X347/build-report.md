# X347 build report

## Open question for the study gate

**Does section 5 count every retained zero-weight follower in a survey refit, even when the proposed checks provably admit both regimens?** I stopped before editing the library. Counting all such draws as misses changes the registered G1 result of both L31 refit arms from pass to fail. Restricting the screen to draws that lose support would give zero. I have not substituted that narrower screen.

The zero weights are in the refits, not in the original samples. The two static plans have no stochastic demand check or training split. All 526,400 refits have positive followers at both decisions. No loss of support or actual change to a study result has been demonstrated. The stop is the conservative whole-draw test in revision 6.

Run `python ../plans/rows/X347/evidence/replicate.py` from tmle with its src and root on PYTHONPATH. A short witness on the first draw is below. The script checks all 5,600 draws and reads the registered coverage endpoints.

```python
from tests.studies import replicate_weight_ltmle as s

cell = s.CELLS["L31"]
frame = s.draw(cell, s.draw_seed(cell.name, 0))
built = s.build_designs(frame)
for kind in ("BRR", "JKn"):
    columns = list(built.declared[kind].columns)
    for a in (0, 1):
        follows = (frame.A1 == a) & (frame.A2 == a)
        w = built.frame.loc[follows, columns]
        print(kind, a, (w == 0).any().sum(), (w > 0).sum().min())
```

## Study result in three lines

- Zero affected hazard draws in 726,500 sample keys after the held-cell exception.
- All 398,000 band resamples had positive standard errors.
- Both survey refit arms flag 5,600 of 5,600 draws by weight, zero by support. The G1 lower ends of 0.917927 and 0.934204 become zero under the all-miss stress test, below 0.90.

## Files and departures

Only plans/rows/X347 changed. The files are studies.md, build-report.md and evidence/{counts,other,width,bands,replicate}.py. No shared source or test changed. No recorded-before row or study-page note was made because the stress test crosses a margin. No commit, study run, new declaration or checkout expansion.

I included the survey refits because section 1 item 7 and section 3 item 8 cover the shared checks and refits, and section 5 asks for draws with a follower of weight zero. The plan does not name this study. I counted the refit draws separately so this scope decision can be reviewed. I used the registered laws and seeds even for studies whose canonical row data were absent. No missing row data prevented a count.

## Checkout map

Both checkouts identified commit 15be3f69926f266fc10ccc891739fb1c2d70752c. The library branch is codex/x347. Paths below are relative to src/cleverly/longitudinal unless otherwise qualified.

| e59fdeb8 | 15be3f699 | Check |
|---|---|---|
| hazard 580, 1422, 2455 | HazardInputs 592 (loss_weight 682, path_weight 898), HazardFit 1456 (targets 1535, converged 1539, n_iter 1540, scores 1541–43, initial_levels 1545, bound_excludes_data 1555), mtp_inputs 2419 | Slot and path distinction remains |
| hazard 3286, 3310, 3800, 4021, 4147 | scores 3320, influence 3344, solve_per_horizon 3970, _newton 4197, _bounded_hazard_step 4319 | Basis also enters the secant step at 4080 |
| hazard 4835, 4953, 5040, 5152, 5302 | target_regimens 5237, _target 5356, target_mtp 5471, _cell_fits 5584, target_hazard_msm 5744 | Separate MSM entry |
| hazard_backward 1008, 1122, 1554, 1673 | backward_pass 1010, _assemble 1124, plan_time_varying 1556, _regimen_fits 1675 | Same pass structure |
| sequential 1289, 3744, 3783, 5244, 6842, 6866 | RegimenFit 1237, hazard_constant_nodes 1331, hazard_boundary 1335, _check_policy_arm_support 3827, _require_regimen_followers 3866, constant_nodes 5245, boundary_loadings 5330, _risk_set_hint 6985, _rule_hint 7009 | frequency still calls both at 536 and 539 |
| estimator 4979, 6664, 6687, 6819, 11958 | _project_fits 4987, _parameter_status 7046, _separated 7069, _warn_parameter_statuses 7225, _boundary_reach 12556 | Constant outside reach still wins over separation. _separated skips constant nodes. STATUS_RECORDS and precedent_status (2691) put unseen history (1472) and cumulative truncation (1545) ahead of constant (1975), separated (2231) and out of range (2262) |
| validation/longitudinal 1299, learned 386/420, inference/bootstrap | _hazard_score_row 1332, learned unchanged, studentized_critical_value 608, bootstrap_band 646 | Existing score lookup and learned refusal |
| test_hazard_mtp | test_the_loss_is_weighted_by_omega 598, test_a_held_dose_cell_holds_every_slot 813 | Both present |
| longitudinal-tmle 1332, 1634, 1642, 1700, 1845 | 1584, 1924, 1932, 1990, 2141 | Prefix holds also at 2294 |
| inference status rows, scope 153, invariants 330/1015, hard-stop 129, survival 83 | 1647/1654/1655, 163, 324/1052, 129, 83 | Scope row moved |
| roadmap F31/F41, X347 | 2685/2794, no literal X347 | No numbered backlog entry to remove |

The new limits record, limit_targets, follows method and hazard_limit_excluded flag are absent as expected. HazardInputs.excluded at 681 is already a cell-level flag. The time-varying route still forms panels before _assemble. The common preflight reaches preflight_terminal_outcomes at sequential 3731 and policy support at 3779. Refit checks at estimator 8080 already reject loss of all followers of a step. The bootstrap callers include estimator 11402, survival/result 794 and study 4486. _project_fits now averages unseen-history shifts within pooled blocks. _truncation_status at 6053 and with_unseen in inference/unseen_history.py 239 both consult precedent_status. Reversing candidate order in the precedence check confirmed the order above.

## Checks and commands

Commands ran in the supplied environment, with temporary files, caches and bytecode under tmp. Output names are scratch names.

| Command or check | Last line or result |
|---|---|
| git -C tmle branch --show-current, git -C tmle rev-parse HEAD, git -C base rev-parse HEAD | codex/x347, same commit above |
| git -C tmle grep -l hazard -- 'tests/studies/*.py' and rg searches for the routed calls | 165 hazard mentions by file, then filtered by actual estimator |
| python ../plans/rows/X347/evidence/counts.py | option_ratio_trim_hazard properties 19,200, no flags (counts.log) |
| Same command with survival_node_bounds and hazard_multinode individually | 7,200 and 22,200 property keys, no flags (bounds.log and multicheck.log) |
| python ../plans/rows/X347/evidence/other.py | continuous_time_longitudinal 400, no flags (other.log) |
| python ../plans/rows/X347/evidence/width.py | rare_hazard_10k_twin 40000, full 0, held 0 (width.log) |
| python ../plans/rows/X347/evidence/bands.py | 2000 398000 0 (bands.log) |
| python ../plans/rows/X347/evidence/replicate.py | refit_jkn G1 0.9342041634937989 floor 0.9 lower end with every zero-containing draw a miss 0.0 (repcheck.log) |
| python ../tmp/verify_keys.py | out_of_range_plugin (keys.log), no scenario, size or budget mismatches |
| CLEVERLY_TEST_TIER=static python -m pytest -q -n 4 --dist loadgroup tests/unit on unchanged tmle | 13 failed, 12068 passed, 1 skipped in 343.23s (tstatic.log) |
| Base equivalent using -p tests.conftest --confcutdir=../tmle/tests/unit ../tmle/tests/unit | 27 failed, 9132 passed, 1 skipped, 2 errors in 203.90s (bstatic.log) |
| Compare-Object on the two sets of failing test_ci_scope_sites IDs | 13 each, no differences |
| ruff check and ruff format --check on the evidence scripts | All checks passed! 5 files already formatted |

The short witness printed BRR (32, 165) and (32, 571), JKn (60, 360) and (62, 1175) for arms 0 and 1, giving the columns with zeros and the minimum positive count for each arm.

The first count pass misread a numeric budget as a label for the bounds properties. I corrected that and reran the stream. I also separated the stay-policy mask from the full-support mask and reran hazard_multinode. The reported counts use the corrected passes.

Base ran from base with the absolute base/src and base directories first on PYTHONPATH. The import printed C:\Users\erics\codex-build-x347\base\src\cleverly\__init__.py. Windows refused reads of base/tests/unit, tests/tiers.py and tests/survival_drift_law.py. The fallback used unchanged tmle unit files with base's conftest and supplied the latter two modules from hash-verified copies in bread via sitecustomize.py. Base file scans still met access errors or incomplete file lists. The 14 additional failures and two errors were in the docs map, documentation links, prose, tier lists and study seed roots. The run had different collection totals and is not a clean full comparison. The 13 matching failures invoke bash and show the WSL access error. No changes to those tests. No failure was attributed to missing study rows.

## Work after the stop

No build exists to compare bit for bit. T1 through T16 were not run and no mutation was applied. This includes both added T15 checks, held-out-only demand and loss of the last weighted recipient in a named replicate. The planned change to test_a_held_dose_cell_holds_every_slot was not made. Probe comparisons, operation checks, the route and memory test sweep, source lint and type checks, documentation and docstrings are all downstream of the stop.
