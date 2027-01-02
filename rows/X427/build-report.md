# X427 build

## Open questions

- Did verification respect the seed restriction? No. I screened literal seeds but missed
  calls that derive registered keys. I stopped the affected runs when I noticed this and
  excluded those routes from the remaining checks. No study results were written back
  or used to select the repair. I cannot recover the exact count of keys drawn.
  Treat the following streams as accessed. See tests/unit/test_drtmle_missing.py:852
  (MAR DR-TMLE replicate 0), test_sensitivity_limit_causes.py:157,172,179,691 (O1 and
  O5 replicate 3, SH2 and E3 replicate 0), test_sensitivity_limit_coverage_design.py:177,273
  (OVB and E-value replicate 0) and test_sensitivity_limit_coverage_registry.py:177,197
  (configuration draws and OVB primary event counts, up to 1,600 draws per cell).
  The last run reached the MSM case after response, intermediate and regime.
  I did not rerun these checks on BASE. They cannot serve as independent screens.
- Check the iteration limit on individual folds? No. The 36 single splits in
  independent-plan-review/fold_cap.py were already experimental at five folds. Substituting
  two folds raised MethodConfigurationError. I found no label change for that extra check.
  Use a returned fluctuation's max_iter_reached. A cap can be more cautious than fit.
  Other solver failures remain visible on the fluctuation without a new label rule.
- Can the cache prove its origin? No. Use the original estimator, split and inputs. Reordering
  equal-length fold assignments can leave pooled predictions and support unchanged.
- Wait for X413? No. It takes over the completed call and owns caution collection and tests.
  No new study. Paired standard errors, coverage and pilot scale can move, but no gate reads
  those intervals. The corrected replay keeps the same paired point differences.

## Departures and changes

Library 99dbbbdfea39754d9d8ffc89b51e34aaee627286, plans 5a84605f.
Started from independent-plan-review/prototype-rev2.patch. Omitted the unwitnessed fold
condition above. No change to variance formulas or public arguments.

- src/cleverly/estimators/tmle.py:679,6138 shares bounds and confidence settings with sweeps.
  At 5792 derivative completion needs a partner, full assignment and response mechanism
  when outcomes are missing. At 10028,10094,10155 only a direct split finishes after
  replicate linearization, using current inputs for leverage. At 10176 a capped fluctuation
  downgrades supported estimates before recording and warning. Private draws stay raw.
- docs/technical-reference/inference.md:678, cv-tmle.md:1112 and point-treatment-tmle.md:539
  describe direct versus combined intervals. Added the last page for the docs impact route.
  docs/development/releases.md:9 tells users to remove manual correction.
  docs/technical-reference/method-evidence/ctmle-derivative.md:158 and
  tests/canonical/recorded-before.md:266 date the descriptive comparison.
- Beyond the four planned tests, three median cases failed here and passed at BASE.
  tests/unit/test_adaptive_iptw_repeats.py:340,358 and test_repeated_crossfit.py:433
  now reverse each public multiplier before checking the median of within variance plus
  squared displacement. The displacement control now removes the combined multiplier too.
  test_static_rr_interval.py:170 now keeps .9454576 as a private lower endpoint. Both
  weighted public limits match the fit [.9444851,1.0210736]. The ratio mutation fails.
  test_drtmle_flexible.py:732 corrects a stale comment about replay.

## Test witnesses

Paths below start at tests/unit. See evidence/build/mutate.py and mutations.txt.
The raw mutation disables the public finish. Early finishes private draws prematurely.

- test_arm_leverage.py:1265 known and fitted treatment probabilities give 0.25 and variance
  (1875 × 13/11 + 58.59375 × 289/287)/(300 × 299). Raw loses leverage. Compare curves,
  inference, p-value, df and limits, reject double correction and check input arrays.
- 1307 and 1317 compare fresh fits, saved replay and conditional-only bounds. Raw fails both.
  Dropping the conditional override from the count configuration can hide behind the stored
  variance mechanism, so the test checks that argument too. The conditional mutation fails it.
- 1341 replacing response probabilities agrees with replacing the cache at bound .15 and
  alpha .1. Counting the original probabilities instead fails the leverage comparison.
- 1362 ignoring the cap promotes the six-step replay. Downgrading all replays fails the
  nine-step converged control. Both retain [.074717,.161404].
- 1383 weights with 75 zeros, reversed rows, changed units, extreme cost and refit,
  1422 saved splits and unequal counts against separate fits, 1444 BRR linearization
  all fail raw. The BRR replay gives [1.403178,1.894568], the refit [1.398062,1.899684].
- 1459 changing withheld inference to influence_curve fails constant arm, estimated IPTW
  and unstacked OAT. At 1477 raw and early break the once-only check across records,
  repeated clusters, the truncation sweep and derived RR.
- test_ctmle_derivative_support.py:419 raw fails both intact designs. Dropping the partner,
  assignment length or response check separately promotes its incomplete cache. Removing the
  partner gives [.08398,.17682] and remains experimental. Response override restores support.
  Also checks unfitted propensity, renamed, reversed and four-fold assignments, target order,
  subsets, ATT and unsupported MSM. At 305 the provisional control uses a private draw.
  Early breaks that control.
- test_oat_per_arm_support.py:510,547 original bounds and added population targets preserve
  corrected SE. Binding bounds still withhold. test_oat_per_arm_crossfit_support.py:514
  compares the corrected multiplier and SE. Raw fails all three.
- test_few_folds.py:272 already checks refusal at two through four folds.

## Comparison

With the same provenance clock, one numerical thread and PYTHONHASHSEED=0, run
evidence/build/compare.py from each checkout with its own src and tests importable.
The actual clock initially changed the saved timestamp. No fields are dropped.
The 16 fits cover TMLE, CTMLE, AdaptiveIPTW, DRTMLE and analytic and direct RieszTMLE.
They include folds, repeats, weights, strata, clusters, missing outcomes, BRR and bootstrap.
Compare hashes for the full saved fit, the saved reload, warnings and 69 estimate records,
points in hexadecimal and influence-curve bytes. Each reload also checks its curve bytes.
cmp of both outputs was silent. See evidence/build/parity.txt.
The separate review inputs give 136 comparisons, two label-only changes on a capped solve.
All 36 fresh fits at changed bounds agree in point, SE, status and label. Of the iterative
solver probes, 48 replays reported separation and all were already experimental. This gives
no evidence on singular or stalled solves.

## Checks and last lines

Run from the library root. E denotes evidence/build, D denotes independent-plan-review,
and P denotes probes in the plans row. Use Python 3.13 and the locked dev and docs extras.

- python P/amend.py --check ended with 10 True 9 None and [.074717,.161404].
  python D/fold_cap.py ended with the mismatch on five versus two folds.
  python D/fresh_fit.py ended with four equal fold-targeted comparisons at [.3,.7].
  python D/inputs.py ended with four greedy comparisons, zero differences.
  python D/failures.py iterative ended with {}.
- python E/mutate.py NAME for each name in mutations.txt. All 12 failed as intended.
  The medians mutation removes public correction and fails the three extra cases.
- The initial selection included 98 files. For reproducibility without study draws use
  python E/guarded.py $(python E/selection.py). This omits the three extra sensitivity
  limit modules and blocks study seeds. Neither test_constant_level.py nor
  test_estimator_invariances.py was present. Both level-pair names were excluded.
  test_arm_leverage and test_ctmle_derivative_support together gave 96 passed.
  test_adaptive_iptw_repeats and test_repeated_crossfit gave 139 passed after repair.
  The three failing median cases alone gave 3 passed at BASE.
- python -m tests.docs_impact --worktree --body-file E/draft.md ended with PASS.
  python -m tests.prose --path on each edited page returned 0. Some unchanged paragraphs
  and sentences are long. pytest -q tests/unit/test_recorded_before.py gave 634 passed.
- ruff check . gave All checks passed! and ruff format --check . gave 4145 files already
  formatted. mypy reported no issues in 418 source files.
- CLEVERLY_TEST_TIER=static pytest -q -n auto --dist loadgroup tests/unit with one worker
  while the callers ran gave 2 failed, 12415 passed, 1 skipped. The two continuous-time
  longitudinal cases of test_red_cell_ledger.py failed identically on BASE, 2 failed.
  Both need tests/canonical/continuous_time_longitudinal/longitudinal-rows.csv.gz.
  test_lean_checkout.py:74 skips measuring excluded files.
- The old ratio test passed at BASE. Its corrected module passed 24 tests.
- python E/offline_docs.py OUTPUT built HTML with intersphinx inventories disabled.
  Strict mode failed on both branches. python E/warnings_diff.py BASELOG BASEDIR LOG DIR
  compared source, line, message and multiplicity after normalizing checkout and environment
  roots. Both have 626 unresolved external references, zero added or removed (warnings.txt).
  Live inventories were outside the network allowance.
- The three extra sensitivity files did not name the changed functions. The two errors
  before interruption were in test_sensitivity_limit_coverage_design.py:180, reading
  the absent ovb_limit_coverage/replicates.parquet. Repeating them would draw study keys.
- I matched pytest progress to collection order across interrupted and resumed groups.
  The filtered 95 files have 7,785 included cases. After the targeted reruns, 7,768
  passed and 17 skipped. Twelve skips came from the guard (eleven sensitivity summaries
  and one policy evidence check), five from one-thread pools. This is a reconciliation,
  not a single uninterrupted run. No failure remains unique to the build.
- git diff --check and git apply --check against BASE both exited 0.
  The library patch is 41,978 bytes, SHA256
  e1925f14fb3c131f8ee4bb46c8c9cb7c0328e49f6c2af7ca327bab34fbfef2bc.
