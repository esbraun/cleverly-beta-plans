# X413 final join

The library branch then also holds `529c41f9` (X427). The first commit of the join is the automatic merge; its conflicts are settled in the second, so read the two together.

## Open questions and Google checks

- Should a score slope use the centred derivative or the derivative on the reported scale? Answer 2's script and explicit target require the centred numerator. Applying the back transformation too gives 1.00 and 1.08 instead of 0.17 and 0.18 and changes the caution. The patch reproduces the requested numbers. Treat the scale decision as open. Run the third control in evidence/build-5/mutations.sh against test_score_limit_readings.
- Answer 3 limits heavy_tail to nonbinary outcomes. Answer 8 names a binary dose sweep witness. The patch follows that specific requirement for dose windows. Does it apply to every binary dose curve? Run the dose_response case of test_shown_interval_has_reading with binary detection restored at estimators/dose_response.py:2305. The two counts are 7.96 and 7.83.
- X385 changes eight replay contrasts against BASE. The X413 comparison against the merge is exact there. A statement of unchanged intervals against BASE would be false.
- runner-brief-remaining.md lists Google checks. The earlier join reported three failures at 67% on 1e0aa8e17b without names. I cannot identify those tests.

## Scope and join

Only build-answers-3 applies. BASE 37bf3f394 includes the third part, repaired counts and earlier X385 through ed1d27b30. The shared influence and score history includes X338, X408, X392, X352, X385 and X413. The old join report at 5048613b8 was named build-report-4.md. Answer 5 retains the repair including R6491 and the removal of R8641.
Local merge 58e0504eb has first parent 37bf3f394 and second parent 3433b5da7. No push. Five content conflicts, resolved by evidence/build-5/resolve.py, with paths relative to src/cleverly except tests.

- estimators/iptw.py keeps the repaired readings and X385 pair calculations without the superseded branch.
- estimators/two_phase.py combines measurement handling and the new contrast construction.
- inference/influence.py keeps the level loss, restoration and split inheritance alongside the repaired counts.
- inference/results.py constructs the policy contrast once and retains the X413 readings and X385 level data.
- tests/docs_map.py retains coverage of both sets of tests.

The original shell closed during an interrupted source archive after step 3. The replacement retained the reconstructed step 0–3 patches and continued. A promisor request reported “not our ref” for 09170a56b9d5f8834487983183507a60450f7a1c. Both parents, lean checkouts and the locked sync succeeded. The untouched merge comparison uses a source copy. No extra study data was intentionally requested. The combined local checks across the two sessions exceeded the approximate CPU allowance. I cut the remaining selection to the nearest tests.

## Changes and witnesses

1. tests/unit/test_cautions.py:890 exercises ey1 against ey_obs both ways on fit, save/load and retarget. test_interval_aliases_and_widening_control passed with the plain log control. No disjoint rule changed.
2. effect_curves.py:2990–3048 forms weighted signed derivatives and compares fitted and limited chances separately. Truncation remains internal. A score reports poor_overlap not checked. Ran score_bias.py first. test_cautions.py:1884 gives exact zeros at (0.2, 0.8). At (0.3, 0.7) the risk, paired risk and slope counts are 1.06/1.29, 1.39/0.92 and 0.17/0.18. Replacing h with 1 failed at 3.23/3.26. Replacing g with the limited chance failed at 0/0. Restored both. See reference.txt, library.txt and mutations.txt.
3. estimators/dose_response.py:570,2305 takes sparse names from windows, retaining df for display. test_cautions.py:1902 checks 186 df and 36 effective rows. The old df reading failed. The new window reading passed.
4. _inference_status.py:1635–1652 explains the ratio-only refusal when reach is unavailable. test_cautions.py:1913 checks the upper-limit case in summaries and refusal. Old explanation failed, replacement passed. No decision changed.
5. The earlier repair stays in place. No new gate or study.
6. inference/influence.py:3084,3211 and _summary/_estimates.py:771 use _restored to identify a constant level once. test_level_bound.py:524 failed before the change and passed after it. Clearing _level_loss removes the same zero-event record from difference, risk ratio and odds ratio. One event restores the generic variance sentence. The level file passed 19 tests.
7. _inference_status.py:2781 maps the eight shown statuses once. Raw attributes remain separate. See inference/_summaries.py:262, assessment.py:5515 and inference/results.py:3349 for display and the 10-cluster point bootstrap line. Longitudinal floors stay with X418. Marginal refusal drops the private name. test_cautions.py:1926,1939 verifies all status records and both bootstrap accessors at 8, 10, 14, 20 and 39 clusters.
8. longitudinal/blip.py:2127 and estimators/dose_response.py:2305 call the common reading. _summary/_estimates.py:756 prints one direct Riesz note. test_capability_row_sweep.py:206 initially failed on both blips, dose and direct ATE. Five selected cases passed after repair. Bypassing the blip call failed both projections again. Restored it. direct.txt counts one note in nine direct fits.
9. inference/influence.py:4135 takes the square root of variance or the split base before the unseen-outcome addition. _cautions.py:167 uses that divisor for poor_overlap. test_cautions.py:1952 keeps 1.5 when the supplemented SE is 0.1. X424 and X426 are absent so their future integration remains untested.

Shared expectations changed in test_inference_status_reach, test_estimated_weight_status, test_cluster_status, test_longitudinal_cluster_status, test_simulation_summary and _inference_status_support for public exports and assessment. test_dose_response_intervals and tutorial_semantics/dose_response use window counts. tests/caution_homes.py maps the additional reason. test_hidden_variance_compatibility_and_median now checks X385's paid variance separately from inherited flags. See median.py and median.txt.
The docs search found 50 files including the dose notebook. Technical reference inference.md:2216 distinguishes raw names from exports. Updated the guides, technical pages and dose notebook. Historical and internal references remain. No new test module or tier. The release draft is release.md. No independent CI timing certification.

## Replay and registered cells

From the parent of the trees, use evidence/build-5/run.sh joined base tmle, then compare.py and direct.py with the build import path. Start with empty replay outputs. replay.md lists allowed text and export differences. check.py applies exact display substitutions before hashing. It does not discard inference columns. Direct note comparison is separate.
The compact replay covered 253 named fits and 400 unregistered samples, including 21 matching refusals. The planted controls detected changes. After display adjustments, the only differing sections were the regimen contrast export and frame at samples 26, 137, 174, 211, 248, 285, 322 and 359. All eight matched the untouched merge exactly. For example sample 137's p-value moved from 0.12707815754683846 to 0.12707828386018935. No estimate or withheld status moved. No unexplained warning or support difference. See compare.txt.
This was a compact replay before final sentence edits, with targeted follow-ups for reach and Riesz. It was not a final exhaustive run of every assessment, option, refit, bootstrap or saved path. No registered key was drawn for a new study. No study ran. No independent registered-cell result is inferred. ledger.txt extracts 20 changed entries from tests/canonical/recorded-before.md for X385, including 1,953 constant-level pairs in correlated_contrast_interval. No additional numerical movement was identified for X413.

## Commands and last lines

All evidence names refer to evidence/build-5. See checks.txt for individual failing nodes.
- bash tests.sh ran caution, level, hidden variance, policy, adaptive repeat, bootstrap and status tests with both requested exclusions. 633 passed, 2 failed, 2 deselected. The two nodes passed on BASE. Fixed the reason destination and split expectation above.
- CLEVERLY_TEST_TIER=static python -m pytest -q --tb=short tests/unit gave 12,447 passed, 1 skipped, 4 failed. The reason and transient named-test lookup passed on recheck. Both red_cell_ledger cases need the absent continuous longitudinal rows file.
- bash recheck.sh gave 8 passed. A later wrapped score message exposed a whitespace assertion. After normalizing wrapping, the score and direct selections gave 3 passed. The entire suites were not repeated.
- ruff check . gave All checks passed! ruff format --check . gave 4158 files already formatted. mypy found no issues in 421 source files. git diff --check on source, unit tests and docs was clean.
- scripts/execute_notebook.py ran the dose notebook. Offline docs.py stopped at missing myst_nb in the locked dev environment.
- python compare.py gave 653 cases, 21 refusals, 8 paired export/frame differences, unexplained 0.
- The search yielded 171 files in candidates.txt. The complete sweep, remaining memory guards, export suites, full docs and registered-fixture checks are unverified. Google shards cover priority follow-up checks. No package installation or external publication.
