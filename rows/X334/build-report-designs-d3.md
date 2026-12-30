# X334 design review 2 — build report

## Open questions

**Can the 2,000 review fits be restored before clearance?** The local plans revision contains the five review scripts, but no `rows/X334/evidence-review/design-2/fresh.parquet`. The workspace and local path history yielded no copy. The review reports .9440 coverage. That aggregate cannot reconstruct the paired estimates, errors and controls. The hazard result below is **provisional**. Supply the original file to the pool builder and recompute before clearance. All required committed rows of the three studies were present.

**Can the complete MTP rerun fit the monthly cap?** Price the estimated 264 core-hours before launch. No study was launched or priced here.

No available projection triggered the .90 referral. The new study's joint chance was **.9985**. The lowest rerun gate was **.9680**. The merge remains open with five unmerged index entries as requested.

## Repairs and checks

1. **Lost fits.** Slopes use surviving fits. On each of 10,000 inner draws the code bounds each weighted log contribution over the survivors and every registered S6 completion. Summing the extremes bounds every fixed completion. Coverage counts a loss as a miss. Bias and SE checks include adverse fills. Fewer than two survivors or losses above 1% fail. At 8,000 subjects one of 2,800 attempts raised `HeldCellError`. Both contrasts and both slopes passed with replicate 482 removed and with 482 and 7 removed. An empty rung failed. A scaled rung passing on survivors failed when a legal fill crossed the slope limit. An adverse SE case failed too.
2. **Pooling.** Match law, size, learner and estimand, deduplicate by seed within each member and resample whole fits. The three committed keys contribute 15,600 + 1,200 + 800 distinct seeds for the 2,000-subject contrast. Other matching streams bring the available total to 34,000. Its coverage is .9424 and SE/SD about .980. The rung claims only a .90 floor, requiring 742 of 800. The pool includes the .9205 ladder and .9315 both-correct pilots. Flag readings use only dedicated pilots. Tests checked reordered members and partial seed overlap. On 136 existing MTP timing fits, estimates and shipped SEs matched the saved values. The first reading uses the verified SE before added variance, including on the 22 flagged fits.
3. **Thin tilt.** Only `thin_tilt` moves from 4,000 to 20,000 replicates. It keeps 4,000 subjects, the .98 ceiling, both paired limits and both tails. Coverage was .9738 in 10,000 pilots and .9698 in the superseded run. At 4,000 replicates the ceiling passed only about half to two thirds of the time. At true .980 the larger test still fails at least 99.5% of the time. The design tests and projection exercised the new count.
4. **MTP.** Keep all eight primary and 21 property fit sets. Changed readings require a complete rerun. Diagnostic rows retain their roles. The pilot reader uses the declared counts below and rejected a short boundary file. The historical pilot test checks the original rules and replays the new reported-coverage rule on its coverage indicators.
5. **Declared rules.** All three property modules import `x334_gates` and declare their gates. The reader independently checks supplementary and contrast verdicts. Mutation tests cover the parts check and the direction of the hidden control. All four `TestDeclaredRules` cases passed. Historical manifests retain their original module sets. The provenance ledger explains the new dependency for both reruns. The hazard test checks the exact historical set, the precise ledger difference and full current dependency coverage.
6. **Merge.** The reviewed patch was already in `e35f6fbd2b`. I resolved the in-progress merge of `3896fb6bde` against ancestor `ef521ad4` and froze and imported `scratch/merged-d3/src` before the design edits. I made no further library source changes. The comparison covered all 38 shared paths, including X394's per-parameter names, X310's fold rules, the audit reader, tier selection and canonical metadata. No other main feature surfaced.

The library rule, laws, learners, limits, floors and seeds stay fixed. Study roots 33419501 through 33419506 remain unused for study draws. Pilot root 33419291 and review root 33419791 are spent. No registered run or new pilot was drawn.

## Fits used

Counts are per matching member. A fit can supply several readings. The [source ledger](evidence/designs-d3/fits.csv) gives each pool, member, source, count and duplicates. The rows below separate committed runs, historical pilots and current pilots or timing probes. A dash means no contribution.

| Pool | Committed | Historical pilot | Current, extension and other inputs |
| --- | ---: | ---: | --- |
| Correlated primary and rare tilt, separate streams | — | — | 1,000 primary + 1,000 rare + 9,000 extension |
| Thin tilt | — | — | 1,000 + 9,000 |
| Each other correlated cell | — | — | 1,000 |
| Hazard in-sample primary members | 2,400 | 8,000 calibration + 200 comparison | 1,000 multinode |
| Additional matching calibration members | 15,600 | — | Same primary pool |
| Additional both-correct members | 1,200 | — | 200 + 1,800 |
| Additional contrast and policy at 2,000 | 800 ladder + 800 diagnostic | — | 200 + 1,800 ladder. Review 2,000 unavailable |
| Cross-fit calibration | 15,600 including one loss | 8,000 | 1,000 crossfit |
| Original band and pointwise control | 15,600 | 8,000 | 1,000 multinode |
| Outcome correct / untargeted | 2,800 / 1,200 | 800 each | 200 + 10 each |
| Mechanism correct / continuation wrong | 1,200 each | 800 each | 200 + 1,800 each |
| Both wrong | 1,200 | 800 | 200 + 1,267 + 185 overrun |
| Ladder at 1,000 / 8,000 | 800 each | — | 200 each + 10 / 1,800 |
| MTP primary | 1,800 each | 400 each except pricing LTMLE tau3 at 3,000 | 2 + 20 each |
| Additional matching tail curves for pricing tau5 and p4 | 400 each | — | 2 + 20 each |
| Interval twins p4, p4 SDR, p5, p5 SDR, up oracle | 4,800 / 4,000 / 4,000 / 4,000 / 6,400 | 2,000 each | 2 + 20 each |
| Policy calibration p4 | 3,600 each | 400 each | 2 + 20 each |
| Pricing tau5 LTMLE / SDR | 6,000 each | 400 each | 2 + 20 + 1,000 each |
| Pricing tau2 LTMLE / SDR | 3,600 each | 2,000 / 400 | 2 + 20 each |
| Boundaries p4 LTMLE / SDR | 3,600 each | 400 each | 2 each + 373 / 1,000 |

The flag-only subsets are 1,000 each for hazard multinode and crossfit, 1,000 each for the two pricing tau5 fits and 373 / 1,000 for the two boundaries. They are already included above.

## Projected chances

Each linked CSV prints every named gate and the joint result. Each probability is a fraction of 2,000 outer samples. **Every gate other than the eleven listed below was 1.0000** in those samples. This assumes the independent parts calculation passes. A simulated 1.0000 does not guarantee passage.

| Study and full gate table | Joint | Gates at 1.0000 | Each remaining gate |
| --- | ---: | ---: | --- |
| [correlated-contrast-interval](evidence/designs-d3/correlated-contrast-interval.csv) | .9985 | 106 of 107 | Thin tilt ceiling .9985 |
| [hazard-time-varying-multinode](evidence/designs-d3/hazard-time-varying-multinode.csv) | .9540 provisional | 169 of 174 | At 2,000, contrast coverage .9680 and policy coverage .9895. At 8,000, contrast bias .9995, contrast coverage .9945 and policy coverage .9975 |
| [mtp-policy-variance](evidence/designs-d3/mtp-policy-variance.csv) | .9930 | 182 of 187 | Pricing LTMLE tau5 tail primary price-down contrast coverage .9970. Pricing SDR tau2 mean option clause .9990. Calibration SE for p4 SDR .9995, p5 .9980 and up-oracle tau5 .9995 |

The .90 joint requirement applies to correlated contrast. The two reruns retain their registered sizes. The first readings use the original interval where specified. The reported intervals can still be long.

## Conflict resolutions and files

- `docs/examples/separable-effects.ipynb` and `docs/examples/sequential-pricing.ipynb` had 16 blocks each. I kept the branch's interval explanations, main's five-fold separable example and the refreshed pricing warning. The replays preserved the plotted readings. I retained the three corresponding inline figures.
- `docs/user-guide/longitudinal-estimators.md` and `docs/user-guide/survival-competing-events.md` each had one block. Both now state the five-fold qualification and the conditional support limits.
- `tests/unit/test_adaptive_iptw_support.py` had one block. The missing-regime case uses ten folds and retains per-estimate assertions. The shared-row cases check three repeats as experimental and five at the measured setting.
- A further clash concerned Riesz support. The original five-fold signed sample remains tested. A ten-fold unit fixture uses a steeper propensity to retain negative weights in both arms. The missing-outcome support case also uses ten folds. I checked 31 additional unit-fixture fits while resolving this, bringing diagnostic checks to 167 including the 136 timing fits.
- Other library-repository edits under `tests/studies/` are `x334-declarations.md`, `x334_design.py`, `x334_nested.py`, `x334_fits.py`, `x334_driver.py`, `x334_gates.py`, `correlated_contrast_interval.py`, `hazard_time_varying_multinode_properties.py` and `mtp_policy_variance_properties.py`. Also changed `tests/canonical/provenance-revisions.md` and, under `tests/unit/`, `test_x334_design.py`, `test_hazard_time_varying_multinode_study_design.py`, `test_mtp_policy_variance_design.py`, `test_hidden_variance_refits.py` and `test_riesz_hidden_variance.py`.
- In plans, `rows/X334/build-report-designs-d3.md` and [evidence/designs-d3/](evidence/designs-d3/) contain the report, `extract.py`, `pools.py`, `verify_options.py`, `verified.csv`, `fits.csv`, the three gate CSVs, `merge_audit.py`, `checks.py`, `impact.py` and the two waiver files. Handoff notes are in `scratch/progress-d3.md`.

All 35 conflict blocks are resolved in the files. The five index entries remain unmerged. No staging, commit or push took place.

## Commands and final lines

The environment's Python 3.13 imported the checkout under `tmle/src`. [checks.py](evidence/designs-d3/checks.py) gives the selections and the full merge module list. The timed lists finished in about 52 minutes. Only failed cases and newly added checks ran after their respective selections.

| Command or selection | Last result |
| --- | --- |
| `python -m ruff check .` and changed-file checks | `All checks passed!` |
| `python -m ruff format --check .` | `4086 files already formatted`. Later fixture edits were formatted and linted |
| `python -m mypy` | `Success: no issues found in 414 source files` |
| `pytest -qs tests/unit/test_x334_design.py` with pooled inputs | `28 passed, 3 warnings in 957.82s` |
| `pytest -q tests/unit/test_method_evidence.py -k TestDeclaredRules` | `4 passed, 18335 deselected in 118.81s` |
| `pytest -q -n 3 --dist loadgroup tests/unit/test_study_provenance.py` | `257 passed in 52.93s` |
| `CLEVERLY_TEST_TIER=static pytest -q -n 3 --dist loadgroup tests/unit` | `15 failed, 12209 passed, 1 skipped in 216.63s` |
| `python checks.py merge` | `22 failed, 6491 passed, 885 warnings, 22 errors in 472.28s` |
| Support, study-record and pilot checks including `test_riesz_hidden_variance.py` | `1 failed, 11 passed in 62.17s`. Signed-weight retry `1 passed in 49.93s` |
| `python checks.py evidence` selecting the three slugs in `test_method_evidence.py` | `2 failed, 117 passed, 28 skipped in 184.49s`. Two historical manifests and the revised record test then gave `3 passed in 69.04s` |
| `python checks.py notebooks` including slow cells | `2 failed, 18 passed, 327 deselected, 468 warnings in 1130.22s`. After `python scripts/execute_notebook.py` the two pricing retries gave `2 passed, 468 warnings in 840.09s` |
| `python impact.py --worktree` with the corresponding `--body-file`, also with `--after-merge` | `PASS` for both scoped comparisons |
| `python tools/plans_check.py` in plans | `plans-check: 0 error(s), 5 warning(s)` for missing archive commits |

### Missing study data

- Two static ledger cases need `continuous_time_longitudinal/longitudinal-rows.csv.gz`.
- The two-fold package had 13 failures and 22 setup errors from absent pilot readings and round tables.
- Three asymmetric audit cases need the missing `tmle3_stratified` artifacts. The fourth reads three unsettled flips for `canonical-ltmle` because `asymmetric-refit/canonical-ltmle/settle.csv` is absent. I could not verify the settled verdict locally.

### Other limits

Thirteen static `test_ci_scope_sites.py` cases failed when Windows Bash returned `E_ACCESSDENIED`. The remaining local failures are the missing-data cases above. The full suite and the full method-evidence file were outside the requested checks. No new study result or support claim follows from this exercise.

## Documentation waivers and PR text

The scoped wrapper calls `tests.docs_impact` with explicit Git paths. The initial worktree and simulated post-merge checks requested ten and six waivers respectively. Use [waivers.md](evidence/designs-d3/waivers.md) for the open merge. For the PR against main use [pr-waivers.md](evidence/designs-d3/pr-waivers.md) and recheck against the actual merge commit.

```text
Docs-waiver: docs/development/pull-requests.md: Test placement and memory estimates leave the review procedure unchanged.
Docs-waiver: docs/development/testing-strategy.md: The new design test uses an existing tier and the same worker and memory policy.
Docs-waiver: docs/technical-reference/replicate-weights.md: The ordinary support record is used before reapplying interval labels. Neither replicate variance formula changes.
Docs-waiver: docs/user-guide/data-design.md: Recomputing the label on a narrowed band changes no data roles, design inputs or study declarations.
Docs-waiver: docs/user-guide/estimands.md: The targets and reference plans are unchanged. The flag affects inference and labels.
Docs-waiver: docs/user-guide/longitudinal-plans.md: The plan definitions and treatment histories are unchanged. The inference guide explains the flag on differences.
```

Update the PR to identify both main changes, the unchanged statistical rule and the single replicate increase. Replace pilot-only chances with the pooled results and flag the missing review draws. Describe survivor accounting, the .90 hazard floor, the full MTP budget review and the historical provenance entries. Include the local failures and request `full-ci` for shared evidence and the complete checkout. Keep registration and launch pending clearance.
