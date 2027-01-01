# X415 build

## Open questions and pending Google checks

No open decisions. See runner-brief-checks.md for the remaining checks on Google. This build used locked Python 3.13.5.

## Scope and decisions

Rev 2 and its second reading both use ab7b9df6ae9d323ca24831803b1a2ad1e06a211b.
No intervening merge touched a function. The IPTW covariate is at estimators/iptw.py:1614 immediately above the plan's blank line 1615. See evidence/build/anchors.txt.
X421 is still present at BASE. X410 identifies the rounding limit and links to the boundary-node documentation.
The review allows any order to hit the tie and broadens the other numerical windows. X422 and X423 use their assigned names.

Only tests/unit/test_estimator_invariances.py changed. No shared test changed. No estimator, label, warning, threshold, floor, study or registered cell changed.
No new runtime path exists for strata, clusters, weights, missing outcomes, repeated fits, bootstrap, saved results, retargeting or replay.
The test designs exercise clusters, fractional and zero weights, missing masks and recorded splits.
No study, registered draw, smoke, runner brief, release note or documentation edit was required.

## Implementation

All line numbers below refer to tests/unit/test_estimator_invariances.py.

| Lines | Change |
| --- | --- |
| 64–411 | Literal route and coverage tables, omission reasons, public fit classes, engines, exceptions and coverage guard |
| 412–736 | Weighted logistic standardization, fresh samples and public calls for each route |
| 737–889 | Observe folds, transform inputs, follow survivors and verify assignments, including the stored continuous estimator's outer split |
| 891–1083 | Compare warning multisets, capabilities, refusals, keys, curve predictions and interval scales, including centered, skew-t and MOVER corrections |
| 1084–1156 | Restrict expected failures to verified numerical signatures. Equality is a strict XPASS |
| 1159–1357 | Arm swap, fold reversal, basis, term, rank, score and node tests |

The survival DR-TMLE units pair already emits one convergence warning on each side for the a0 drift at horizon 3. The test compares categories and caps that existing count at one. A new learner convergence warning fails.
The first harness read the continuous fold plan from the constructor object. The fit saves it on the result's estimator. Reading that object fixed the shuffle check.

## Tests and mutations

The module collected 139 items for 145 pairs plus coverage, with eight node orders grouped.
The full run passed 134 items, with the following five strict expected failures. The signed gaps are changed minus reference.

| Test | BASE witness | Equality mutation | Unrelated error |
| --- | --- | --- | --- |
| iptw-Y, X422 | ATE +0.0003131353. Scale alone passes | strict XPASS | failed |
| drtmle-Z, X423 | ATE +0.0000095625 | strict XPASS | failed |
| direct_ate-Zdefault, X423 | ATE −0.0188524 SE. Fixed dictionary passes | strict XPASS | failed |
| dose_response-Z, X421 | −0.05036, −0.01625, +0.05302 SE | strict XPASS | failed |
| node-shuffle, X410 | Order 4 narrowed both intervals at unchanged risk | strict XPASS | failed |

| Test | Mutation | Observed result |
| --- | --- | --- |
| test_coverage | Drop iptw | Missing route failed |
| test_coverage | Add method:phantom | Union failed |
| ordinary-S | Shift upper limit by twice its allowance | Numerical equality failed |
| ordinary-S | Drop OutcomeTailWarning | Emitted counts failed |
| ordinary-S | Flip result status | Metadata failed |
| test_X382_deletion | Set per_row to 1 | Both recursions failed the reach check |
| test_X388_term | Skip normalized fallback | Scaled fit raised the rank error |
| test_X356_basis | Keep raw terms and identity transform | Mapped slope failed |

All 18 changes were detected. The three source copies were restored. The harness mutations ran in isolated tests.
Rank at 49999 and 50001, score at 16 and 17 spacings and the floor, matched folds, swap and remaining matrix comparisons passed without a separate mutation.
The complete controls and BASE reproductions are in evidence/build/mutations.txt and red.txt.

## Exact comparison

The two source trees compare equal. For each of 29 routes, one reference fit per tree used S, or W for gformula.
The paired digests include the bytes of points, supplied errors and limits, predictions and fold vectors, plus labels, statuses, refusal reasons and emitted and stored warning counts.
All 29 matched. See evidence/build/base-bits.txt and build-bits.txt. The transformed pairs use the plan's numerical tolerances.

## Commands and outcomes

Scripts and condensed output are under evidence/build. Commands use the appropriate checkout's source and repository on the import path.

| Command | Last result |
| --- | --- |
| git clone --filter=blob:none --no-checkout for each repository, then sparse checkout | Library and comparison at ab7b9df6a, plans at 5353fb815 |
| uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project | + wcwidth==0.9.4 |
| python -c 'import cleverly; print(cleverly.__file__)' in each environment | Each resolved to its own src/cleverly/__init__.py |
| bash anchors.sh | estimates[name] = make_estimate( |
| python tags.py | exposure_ranking_ctmle, ExposureRankingResult |
| python red.py on BASE | tie RED, fifth of five |
| python mutate.py | All 18 mutations detected. Source copies restored. |
| python bits.py base and python bits.py tmle, then cmp | Equal, 29 lines each |
| python check_scope.py | every, no routed pages, unit cap 1500 |
| pytest -q tests/unit/test_estimator_invariances.py --tb=short --durations=4 -r fXx -v | 134 passed, 5 xfailed in 313.21s. Slowest 30.57s |
| ruff check --exclude tests/canonical . | All checks passed |
| ruff format --check --exclude tests/canonical . | 3471 files already formatted |
| mypy | Success, no issues found in 418 source files |
| CLEVERLY_TEST_TIER=static python -m pytest -q tests/unit --tb=short -rf | 2 failed, 12412 passed, 1 skipped in 701.73s |
| Same tier on BASE with only the two failing item IDs | 2 failed in 100.52s, same absent file |
| pytest -q tests/unit/test_refusal_codes.py -k 'reviewed or allow_list' | 3 passed, 73 deselected |
| pytest -v on nearest files, cut during continuous memory tracing | 129 passed, 1 skipped. Joint guard requires torch |
| pytest -v on projection units and coding, cut during histogram boosting products | 94 passed |
| pytest -v on 14 memory files with the filter in verify.sh | 132 passed, 721 deselected in 404.38s |
| pytest -v on score, sweep and remaining selected projection coding items | 138 passed, 26 deselected in 275.39s |

## Limits

Both failures are test_red_cell_ledger.py cases for continuous-time-longitudinal, the gated hook and failed probe. Both trees lack tests/canonical/continuous_time_longitudinal/longitudinal-rows.csv.gz. No absent data was fetched.
The route search exceeded 150 files. selection.txt names the 885 deferred matches and distinguishes the reviewed subset, static and nearest files. The near, core, related and guards logs list executed items.
The timing table already sums to 1754 seconds for known units in the 22 nearby files before unpriced cases. The local runs prioritize the changed checks and bounded subsets.
See runner-brief-checks.md for Google shards covering the longer checks, torch and the other interpreter environments.
The docs router ran on the changed path directly because the full worktree tool uses an unrestricted Git diff. The docs build would install the project and contact external inventory sites. Neither was run.
Git patch commands were restricted to tests/unit to avoid walking study artifacts. The only changed library file is the added test.
