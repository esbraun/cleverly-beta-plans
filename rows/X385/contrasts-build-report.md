# X385 contrasts build

## Open questions and limits

- The two frozen runs have no paired outputs here. Which contrast gates split between the two readings remains open. No dispatcher, ledger, stop or registered artifact changed.
- Full mypy remains unverified under the memory limit. The reduced check gave the same 26 diagnostics in both trees. The static tier has the same 15 failures by test ID on both sides.
- Three design tests need external diagnostic tables. The lean checkout lacks other studies’ large rows. I did not run the networked documentation build, the unrestricted worktree documentation scan, the entire fast suite or `test_method_evidence.py`.
- The combined registration run exceeded the memory target. I stopped that run and compared the committed gates in stages. The calculations below distinguish published results, paired refits and a sensitivity check on a lost fit.

## Changes and tests

Compared with `2c39f4a019a3`. Source references in the table start at `src/cleverly/`. Test lines refer to `tests/unit/test_constant_level.py`.

| Item | Implementation and check |
| --- | --- |
| C1 | `inference/influence.py:2931,3016,5055` checks the public and private subtraction, then requires the exact net addition once. Lines 1716 and 1912 check both orders, two and three levels, unequal shared gaps, cancellation, node credit, SE, limits and inverted p. |
| C2 | `inference/_hidden.py:386` distinguishes no group from a calculated zero. `inference/influence.py:2949,5071` checks ordered record identity, compatibility, endpoint, units, covariance, point and curve. Line 1752 removes or changes records, rows, cause, horizon and active mass and checks MOVER and family exclusions. |
| C3 | `inference/influence.py:2977,3042` requires `_hidden == _added == max(0, B - N)`. The existing multiple-decision factor uses the reported variance. Line 1789 compares with the no-hit calculation at 1.3 and relative offsets 5e-10 and 2e-9. Only the last pays and flags. Line 1936 checks draw 1955. |
| C4 | `estimators/tmle.py:12421,12448,13460` keeps the code and scored count and excludes competing refusals. `longitudinal/estimator.py:7026,7694` repeats ordinary assessment on the same fitted columns with just the level hits removed. `inference/results.py:286,1073` preserves the ratio veto. Line 1799 checks separation and both RR and OR orders. X352 is absent. |
| C5 | `estimators/tmle.py:13527` and `inference/influence.py:2935,3415,3556,3940,4201` keep point fold amounts private. `longitudinal/estimator.py:12315` and `inference/influence.py:2974` allow the screened single-decision longitudinal case. Line 1822 checks unequal folds, stored validation maps, weights and public refusal. |
| C6 | `inference/results.py:1337` checks subtraction order, reuses the stored pair in either direction and requires original evidence for a fresh pair. `inference/influence.py:2788,2926` rechecks replacements. `longitudinal/estimator.py:16826` repeats the decision on bound replay. Line 1872 checks reload, plot limits, export, changed bounds, scaling and a second contrast. |
| C7 | `inference/multiplier.py:1499,1525,1589`, `inference/influence.py:589`, `inference/results.py:3018` and `longitudinal/estimator.py:12492` exclude restored estimates even at zero addition. Lines 1912 and 1952 check neighbors, explicit refusal, automatic membership and diagnostic bootstrap. |
| C8 | `tests/studies/correlated_contrast_interval.py:341` uses private limits only for diagnostic MOVER. `tests/studies/x334_fits.py:194,276` and `tests/studies/evidence/simultaneous.py:397,559` preserve band membership and count an incomplete family as a miss. Lines 1936 and 1952 exercise both registered draws. |

The sparse-event sentence goes in the support reason at `inference/influence.py:2985`, including when the net amount is zero. Labels and floors stay as before. Refusal text at `_inference_status.py:2086,2319` explains the remaining loss. No X413 fields were added.

## Red tests and mutations

Before implementation all four original cases failed with zero where a positive amount was required. Both `test_point_parts[levels-False]` and `[levels-True]`, `test_longitudinal_parts[True-1-False]` in `test_fold_average_record.py` and `test_x334_design.py::test_flag_and_parts_on_a_nonzero_fit` now pass. Both files are unchanged. The initial `test_constant_level.py -k 'level_pair or test_rule'` selection gave 13 failures and 2 passes. It finished with 16 passes including the added whole-family case.

[Mutations](evidence/contrasts-build/mutations.out) records 16 separate failures and 16 passes after removal. The script replaces one function in memory, exercises the named test, restores that function and reruns the test.

| Item | Changes that the tests caught |
| --- | --- |
| C1 | Drop H, require positive H, double the addition |
| C2 | Check provenance on the left only, accept no group as zero |
| C3 | Ignore positive unpaid H |
| C4 | Bypass inherited status for a ratio |
| C5 | Publish a point fold diagnostic |
| C6 | Lose the status during serialization, derive from the bare curve |
| C7 | Admit the difference to a band or to bootstrap inference |
| C8 | Read public MOVER limits, erase a miss, ignore the cutoff on draw 1955, count a partial family as complete |

## Comparisons

[Evidence and scripts](evidence/contrasts-build/) use one numerical thread. The off reference was the supplied base with only the level checks disabled. The unchanged controls used base with checks enabled.

- All ten [base](evidence/contrasts-build/base-controls.out) and [revision](evidence/contrasts-build/now-controls.out) control digests match. These fixtures cover means, RR and OR in both orders, cost, clusters including singletons, repeated splits, coefficients, ordinary bands and the three remaining members of a mixed family. The digests include status and support, float64 scalars, curves, band keys, critical values and limits. This is a fixture comparison.
- Starting from the [overlap screens](evidence/overlap/report.md) of 88,000 correlated and 45,600 hazard draws, I screened the six affected correlated cells again and paired all 1,953 candidate keys. [Off](evidence/contrasts-build/off.tsv) and [revision](evidence/contrasts-build/now.tsv) match on every key except `policy_pair/1955`. Each restored digest compares float64 bytes for point, variance, SE, limits, p, hidden and added variance, degrees of freedom, acceleration, truth and the MOVER control readings. The script also checks the corresponding committed coverage indicators.

| Correlated cell | Restored | Covered | Missed |
| --- | ---: | ---: | ---: |
| low_correlation | 770 | 767 | 3 |
| half_hidden | 828 | 828 | 0 |
| two_ways | 290 | 279 | 11 |
| subset_pair | 26 | 21 | 5 |
| empty_side | 31 | 31 | 0 |
| Total | 1,945 | 1,926 | 19 |

The seven other `empty_side` cases remain lost to separation. Every restored interval has a caution. The unmarked stratum belongs to the whole thin law. In the supplied fresh `subset_pair` check, 149 of 175 restored intervals covered (.851) in 25,000 draws. All 26 misses were on one side, 0.1% of all draws. I did not rerun that stress study.

[Gate readings](evidence/contrasts-build/readings.out) compare 144 correlated rows including diagnostics. Off matches the committed gates. Blanket inheritance loses 1,946 additional intervals and fails eight readings. The revision loses only the covering `policy_pair` draw 1955, seed 8404816690885. Its factor 1.234359 leaves positive variance unpaid. All gates still pass. The coverage and unflagged lower limits are .945331 and .946016 and the length upper limit is 1.004030.

The hazard rule difference at horizon three on the 1,000-row ladder, draw 772, matches the off digest. The affected mean stays withheld. The band has 19 eligible members of 21. The ladder reads static and stochastic differences, yet the whole-fit reader rejects the draw. One loss fits the allowance of eight in 800. Removing that draw from both comparisons kept all four spread and reported-SE slope intervals inside the registered limits. This checks the effect of the loss separately from the committed replay.

The 82,400 MTP seed entries match the continuous-dose configurations. [Artifact checks](evidence/contrasts-build/artifacts.out) covered 13 hazard groups and 29 MTP groups. For hazard, 220 supplementary plus 89 other gate rows match. For MTP, 36 plus 159 match. The historical verdict columns match across all 309 and 195 rows respectively. These checks read committed tables and reuse the original screens outside the affected keys.

## Documentation

The user guides explain the choice and the follower counts at `docs/user-guide/inference.md:70` and `docs/user-guide/longitudinal-estimators.md:73`. The rule and exclusions appear in `docs/technical-reference/inference.md:290`, `longitudinal-tmle.md:1637`, `scope-and-refusals.md:174`, `docs/architecture-invariants.md:336` and `docs/roadmap.md:2843`. The two conditional coverage results appear together at `docs/technical-reference/method-evidence/correlated-contrast-interval.md:199`. The lost draw is recorded at `tests/canonical/recorded-before.md:58`. The release copy is in `rows/X385/release-note.md:5`.

## What the running replays must read

Keep both runs frozen. Use the first run for 51 studies and the second for the three clustered and two learned-rule studies in [follow-up.json](replay/follow-up.json). Those five stay entirely on the level-check side. No means or bands get an exception.

For each contrast gate compare both readings. Two passes need no action. Two failures stay red. On a split decision, use off only for a verified restoration keyed by study, stream, draw and estimand. Use on everywhere else. Require a paired check for missing proof. Recompute the whole gate with the original witnesses, windows, omissions, band membership and stops. Never replace the whole draw or backfill a fixed window.

[Shards and commands](replay/shards.csv) lists all 56 studies by name and start, including the streams whose full rows are absent here. The first run uses `python "$R/replay.py" run <study> <start>`. The second uses `python replay_room2.py run <study> <start>` under its existing setup. After the queues finish, use each entry point with `check` and observe the existing review hold before `reduce`, `extend` and `final`. Read the final extended rows and retain all stops. No replay command was dispatched here.

## Commands and last lines

The interpreter was Python 3.13. Each tree’s `src` and root came first on `PYTHONPATH`, with `cleverly.__file__` checked. Tests ran serially with bytecode disabled, one numerical thread and a fresh temporary directory per invocation. Each pytest selection was collected first with `--collect-only -q`. [Check output](evidence/contrasts-build/checks.out) includes the failure IDs.

The unit command in both trees was

```sh
python -m pytest -q -p no:cacheprovider --basetemp "$new" \
  tests/unit/test_constant_level.py tests/unit/test_fold_average_record.py \
  tests/unit/test_x334_design.py tests/unit/test_hidden_flag.py \
  tests/unit/test_hidden_variance_refits.py tests/unit/test_correlated_contrast_interval.py \
  tests/unit/test_correlated_contrast_interval_design.py tests/unit/test_simultaneous_cells.py \
  tests/unit/test_simultaneous_cell_design.py
```

| Check | Base | Revision |
| --- | --- | --- |
| Nine files | 4 failed, 419 passed, 3 skipped | 435 passed, 3 skipped |
| `CLEVERLY_TEST_TIER=static python -m pytest -q $paths` with the 40 unit paths selected by `tests.tiers.tier_of` | 15 failed, 12,306 passed, 1 skipped | 15 failed, 12,309 passed, 1 skipped |
| `python -m ruff check --exclude tests/canonical . tests/canonical/correlated_contrast_interval/regenerate.py` | All checks passed! | All checks passed! |
| `python -m ruff format --check --exclude tests/canonical . tests/canonical/recorded-before.md` | 3443 files already formatted | 3443 files already formatted |
| `python -m mypy --follow-imports=skip` on the seven changed source files | Found 26 errors in 6 files | Same diagnostics after removing line numbers |
| `python -m tests.prose --path <page>` on each changed docs page | 28 distinct rule findings | 26, none new |

The static failures are the 13 Bash cases in `test_ci_scope_sites.py` and two missing-row cases in `test_red_cell_ledger.py`. The first build run also flagged two construction-site checks. Explicitly forwarding folds and regret in `smooth_contrast` cleared both. Full `python -m mypy` was stopped as memory approached the limit. Skipping imports produces annotation and unused-ignore errors, so the reduced comparison cannot establish a clean full run.

Registered selections used `python -m pytest -q` with these arguments relative to `tests/unit/`.

| Arguments | Last result |
| --- | --- |
| `test_x334_registration.py -k 'correlated or one_wrong_fit'` | 11 passed, 2 deselected |
| `test_hazard_time_varying_multinode_study_design.py test_mtp_policy_variance_registration.py test_mtp_policy_variance_design.py test_mtp_boundaries_design.py` | 173 passed, 7 warnings |
| `test_sdr_repeated_method_study.py test_sdr_repeated_pairing_gates.py test_thin_node_supplement_design.py` | 163 passed, 1 warning |

For the two unsplit registration checks use `python -m pytest -q 'tests/unit/test_x334_registration.py::test_replay[hazard-time-varying-multinode]'` and the same selector with `mtp-policy-variance` on a larger host. The staged checks did not run the two document-rendering assertions. A full checkout can run `python -m pytest -q tests/unit/test_x334_design.py` with the external diagnostic tables. The documentation build command is `nox -s docs`. The worktree impact check uses an unrestricted Git diff, outside the permitted paths.

With `E` denoting `rows/X385/evidence/contrasts-build` in the plans repository, the evidence commands from the library root were as follows. Use fresh output names for an independent fit run because the key files support resume.

| Command | Result |
| --- | --- |
| `python "$E/mutations.py"` | Final line `restored pass` |
| `python "$E/controls.py"` in each tree | Ten identical digests |
| `python "$E/bits.py" off` in base, then `now` and `verify` in the revision | Each ended with `candidate keys 1953`. Both revision files were byte-identical. |
| `python "$E/readings.py"` | All four ladder checks true, then `done` |
| `python "$E/artifacts.py"` | `mtp-policy-variance 29 groups 82400 draws 35600 details 36 supplement readings matched` |
| `python "$E/inherited.py" <slug> <mode>` for the two registration slugs above, each with `current` and `former` | 89 and 309 hazard rows matched, 159 and 195 MTP rows matched |
| `python "$E/checks.py" <log-directory>` | `16 mutations removed and tests green` |
| `python tools/plans_check.py` from the plans repository | `plans-check: 0 error(s), 5 warning(s)` from existing archive references |

No registered artifact, seed, threshold or gate changed. No commit or push was made.
