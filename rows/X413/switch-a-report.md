# X413 switch A

## Open checks

- **Join follow-up.** Should ParametricGFormula handle a policy combined with an unresolved odds tilt? Both orders fail on BASE and the switch. longitudinal/estimator.py:16685 leaves the tilt unresolved and longitudinal/gformula.py:2874,2647 requests its numerator before clipped_mass. The four-line join change cannot reach this reader. See evidence/switch-a/mixed.py and mixed-base.txt.
- test_fold_average_record.py:270 test_longitudinal_parts[True-1-False] fails identically on both trees, 4.2672610749374e-06 versus 3.52652e-06. See paired-fold.txt.

- **Google verification remains open.** Use runner-brief-switch-a.md for the assembled replay and remaining tests. No registered study was run. Keep the planned poor_overlap wording until the counting study decides whether the replacement sentence is needed.
- I have no proposed change to a line, threshold, law, interval, gate or classification. There is no local evidence for a change in any registered cell. The small replay cannot rule out changes outside its cases.
- The lean checkout lacks continuous_time_longitudinal/longitudinal-rows.csv.gz. Both static failures in test_red_cell_ledger.py require that file.
- The switch is not certified clean throughout. The live sweep covered default output and assessment details, with explicit choices for three plots. The full suite, every alternate plot and refit, reversed-order sweep, all docstrings and all secondary exports were not verified. Some classifier and helper docstrings and unused vocabulary still contain old terminology.

## Scope and departures

- Built from c3d7e472c513834c5aa78efbe65f2458d642a0d8 using the reviewed switch brief at 0bd720ef5ab984e9c9c61bcae03dab5e30c2288b. The first commit is empty in the library because the text contract belongs in the plan. Eighteen local commits, no push.
- X352, X384, X385, X395, X396 and the joined X413 touched estimate or variance notes. X355 and X372 touched assessment. The reviewed score-scale and binary-window repairs were already present.
- Only library source and tests in scope changed. No notebook, release note, evidence page, threshold or CI allocation was changed. No new test module was added. The review of pages belongs to the separate documentation work.
- Restored the quantitative cluster-population explanation when a count is available. It replaces the generic cluster assumption in that summary. The export retains the assumption. On the sweep 39 intervals received this explanation.
- Replayed every nineteenth kind locally. The full replay with 400 independent samples, all secondary readings and exact sensitivity licences remains for Google. Local batches were separate, with one test worker per batch and one numerical thread. Combined local CPU time exceeded 20 minutes over the batches. No single local check used 20 CPU-minutes.
- The search found 936 candidate files. The broad list is evidence/switch-a/candidates.txt. I cut to static checks and nearby runtime cases. The static pass and full output sweep preceded some late wording, marker and test edits. Seven affected sweep kinds were rerun. Tests were run in batches, with failures rerun separately.

## Initial implementation

Paths in this section start in src/cleverly. The complete list is evidence/switch-a/changed.txt.

- _cautions.py:339,364,407 builds records, maps internal places to public text, groups by estimate and code, and consults interval_check_refusal before suggesting a call. utils/frames.py:123 writes JSON arrays to dataframe cells.
- _summary/_estimates.py:529 drops the label column, keeps withholding and adds the dagger. inference/influence.py:4710 exports findings. inference/_summaries.py:234 and estimators/_point_summary.py:505 cover repr, bands and bootstrap. inference/results.py:2810,3048,3416 retains bootstrap counts and input findings.
- inference/influence.py:1569 and longitudinal/drift.py:2302 separate known from estimated mechanisms. methods.py:371 and study.py:8124 supply method notes. exposure_ranking.py:749,1021 separates the adjustment from marginal results.
- plotting/_core.py:1805, plotting/_forest.py:562 and plotting/_targeting.py:324 carry plot findings. assessment.py:5466 adds conditions without altering the verdict. sensitivity/evalue.py:379, sensitivity/marginal.py:541 and sensitivity/positivity.py:1553 cover derived quantities, refusals and retargeting.
- survival/result.py:1541,1747 and survival/diagnostics.py:1801 cover survival exports. validation/refute.py:753,850 and validation/simulation.py:479 attach evidence to report rows.
- exceptions.py:293 removes OutcomeTailWarning. The warning calls, public import and suppressions were removed. Continuous outcomes without declared bounds retain the assumption. The hidden support field and classification readers stay for X414.

## Five BASE failures

Each reproduced before the switch. The final selected run passed all five.

1. test_cluster_status.py:830 protected the arm bootstrap boundary. The obsolete floor expectation changed to the common cluster caution.
2. The default-floor mutation in the same file now checks both sides of the 20-cluster line on the bootstrap.
3. test_longitudinal_cluster_status.py:871 retains the zero-threshold witness and drops only the second half.
4. test_estimated_weight_status.py:109 exposed a library error. The score verdict must not attribute the plug-in interval to the DR curve or deny that an interval exists.
5. test_summary_contract.py exposed a hard-coded dose count in the library. The constant test stayed in force.

## Initial controls and results

- test_cautions.py:23,303,622,683,1949,1988 covers equality and caching, retargeting and persistence, side reports, hidden variance, refusal status and multi-place readings. A nextafter variance breaks equality. Removing a place drops its sentence. Removing both drops the dagger. The new fixture initially injected a stored reading that rebuilding discards. Supplying omission_reach to the normal builder fixed all three backend cases.
- test_support_surfaces.py and the plotting tests remove findings from copied records. E-values, bootstrap, bands, adjustment, assessment, simulation, positivity and figure captions must name the remaining inputs. The 80-cluster population fixture has no count crossing. A separate 400-row clustered fit exercises that crossing.
- test_cluster_population.py retained the counts, percentages and single population explanation. test_score_label.py caught a missing inherited score verdict on a retarget. test_truncation_label.py now checks each fitted bound. The ATE bound was 0.022889328967617566, the conditional bounds were 0.025. The off-bound readings in bounds.txt legitimately differ.
- The bootstrap, band, score, targeting, policy and structural tests keep internal classification, interval, refusal, reference and saved-result checks where applicable. Public expectations move to findings or absence of the retired field. The fold covariance test checks the additional assumption separately and compares every other field. tests/studies/ovb_limit_plain.py drops the retired suppression.
- The static tier included the reviewed-function guards. Selected point and longitudinal memory calibration checks and the level-set review passed. No claim is made for all memory peaks or all mutation witnesses outside the switch.
- audit.py planted a nested key for each of six prefixes and probed both retired words. The output review covered repr, both summaries, frames, dictionaries where available, notes, figure text, warnings, fit refusals and assessment details. The lexical check has a four-match display cap and the theory check groups by kind. This is not a proof against a second unrelated leak inside an allowed kind.
- 253 kinds yielded 232 fits and 21 single-split MethodConfigurationError refusals. All 699 shown intervals were inspected. No missing reading, sentence or advice remained in the combined check. The only word matches were the theory cases in combined.txt. low_support is a dose diagnostic. All 14 suggested calls returned IntervalCheck with one smoke draw, without a coverage claim.
- replay.py compared 814 entries including 52 interval hashes, 53 influence curves, 16 bootstrap draw arrays and 260 verdicts. The original comparison differed only in the removed BCa label sentence of one SparseInfluenceWarning. Removing that precise suffix for comparison left zero differences. The numeric hashes and hidden records also matched in the separate 52-row comparison. The variance, refusal, warning, licence-record and verdict mutations were each detected and removed.
- The last pass corrected remaining public examples, including study.py:3558, survival/result.py:620 and exposure_ranking.py:202. Three draft examples wrongly assumed that an unmeasured configuration erased the study reference. The retained reference is now shown. Of 27 source files in this pass, the only runtime difference was estimators/mediation.py:1679. The in-sample warning now names the same rows and the Donsker condition. test_mediation_exact.py:103 checks the warning and retains all numerical checks. This warning text change postdates the sweep and small replay.
- The first step 7 checkpoint was superseded in the same local commit slot. verify_docstrings.py compares to its original local object. It requires that object in this session.

## Initial commands and last lines

The test command was `python -m pytest -q --tb=short --disable-warnings` with the arguments in checks.sh or the repair lists. The table uses the batch names from that script. See test-results.txt for times and intermediate failures.

| Command or selection | Last result |
| --- | --- |
| initial | BASE 5 failed, 2 passed. After repair 7 passed |
| nearest | 5 failed, 82 passed. Retry 5 passed |
| targeting and surfaces | 1 failed, 154 passed and 4 failed, 83 passed. Follow-up 72 passed |
| static | 2 failed, 12452 passed, 1 skipped |
| reports | 15 failed, 615 passed. BASE 15 passed. Repair run 20 passed |
| controls | 3 failed, 112 passed. All three new backend cases passed after correction |
| plots | 1 failed, 138 passed |
| other-repairs.txt | BASE 11 passed. Follow-up with added witnesses 50 passed |
| legacy, bootstrap and final selections | 20 passed, 20 passed and 48 passed |
| python docchecks.py | TestResults(failed=0, attempted=29) |
| test_mediation_exact.py::test_estimate_is_the_enumerated_truth | 5 passed in 4.20s |
| python verify_docstrings.py | 27 source files agree outside docstrings and one warning string |
| python audit.py 0 1 and python audit.py 0 1 fixed | complete.txt and seven replacements in fixed.txt |
| python calls.py 0 1 complete.txt and python results.py complete.txt fixed.txt calls.txt | All suggested calls returned an IntervalCheck |
| python replay.py check base.json tmle.json | verdict detected and removed verdict clustered+adaptive_nuisance diagnostics corrections |
| cmp base-numbers.txt head-numbers.txt | Exit 0, 52 equal rows |
| ruff check src tests/unit tests/studies | All checks passed! |
| ruff format --check src tests/unit tests/studies | 2816 files already formatted |
| mypy before the last documentation pass | Success: no issues found in 421 source files |
| git diff --check on source and tests | Exit 0 |

## Third revision and review decisions

The text contract at 1f44a484c4df3736df850860752cf44a83583e11 supersedes the initial examples. The following checks supersede earlier results where the text changed.

- 1–3. _cautions.py:328,344,489,498,538 shares lines across printers. It groups like sentences, selects the worst reading, limits the name list, gives units and the record's line, and chooses advice by place. utils/frames.py:136 joins codes and serializes record and assumption lists. Dictionaries keep lists, including exact counts. The same rules apply to prefixed columns.
- _summary/_estimates.py:651, _summary/vocabulary.py:915,4570,5110, plotting/_forest.py:476,565, plotting/_zipper.py:266, plotting/_sensitivity.py:278, exposure_ranking.py:746,1022,1069, validation/_interpretation.py:4122,4500,4975 and assessment.py:6122 cover the dagger, adjustment, plot, sensitivity and assessment wording. inference/_readings.py:199, estimators/mediation.py:1661 and estimators/atmle_result.py:1276 preserve which outcome was rarer.
- test_cautions.py:2056,2079,2170. The prior rendering failed 11 cases. All 18 selected checks passed, including eight differing numbers yielding one sentence and eight exact records. Real fits covering ten codes caught “measured” in the bounds advice. After its removal the real-fit test passed.
- 4. validation/_score_summary.py:414 restricts dr_curve to a correction using that curve. The eight shown statuses get neither spurious note. assessment.py:5506,5513 and validation/_nuisance_summary.py:279 and nuisance.py:808 omit inappropriate notes for shown estimates. _score_summary.py:286 describes the residual without claiming a curve source. test_estimated_weight_status.py:109 and test_drtmle_fit.py:249 caught the false notes. Two failed before, ten selected checks passed after.
- 5. estimators/_dose_response_summary.py:99 and estimators/dose_response.py:2278 use DEFAULT_SUPPORT_FLOOR for the note and count. test_cautions.py:2097 set the configurable floor to zero and exposed the wrong zero in the note. Three passed after repair, including the unchanged constant check.
- 6. test_cluster_status.py:830, test_estimand_floors.py:998,2100,2377 and test_support_review_fixes.py:128,142 check 19 and 20 on point and bootstrap results. A weighted effective 19.872 still warns with 20 observed. The nine-cluster diagnostic range remains separate. test_longitudinal_cluster_status.py:871 retains the first half. test_score_assessment_tmle.py:1267 uses a stronger cut for limits_bind and keeps the light cut as a control. Six obsolete expectations failed. All 14 selected checks passed.
- 7. The paired fold failure above was left intact.
- 8. estimators/tmle.py:10480,10899,13114,14241,14354 passes the resolved binary flag through _average_over_folds to inference/_readings.py:252. test_cautions.py:2114 caught heavy_tail on the custom binary half-ATE when the first target carried no family. Six selected cases passed after repair.
- 9. test_arm_leverage.py:1361,1396 uses public retarget. X427 already applied the leverage correction once. Fit and replay agree once per place on thin_data and few_rows at 8 and 142.7711831725628, few_events at 2 and poor_overlap at 4.01031585220197 or 4.041895189057677. The missing iteration warning failed at cap six. estimators/tmle.py:10200 now records not_solved on a capped step or fold. Cap ten converged in nine with no such caution. All 21 selected cases passed.
- 10. Read 38d874adbc334ba452714371abf79776ae1e5772 without merging. The exclusion is right for an unresolved mixed plan. longitudinal/_omission.py:195 asks for every numerator before the tilt check at 204. regimen.py:1082,1116,1183 raises even for an unresolved tilt beyond the prefix. Neither order could return a mass. A resolved known mechanism at estimator.py:9735 no longer has both flags. The in-memory guard let both IPSI reports at estimator.py:18485 finish. The separate reader above still fails.
- The shared _inference_status_support.py:350 expectations now distinguish joined codes from JSON records. test_binary_band_family.py:94,129,133,217 retains membership, levels, counts and reasons. Seven cases passed on BASE and failed on obsolete text in the switch. The note now describes target joint coverage. All 35 selected band and printing cases passed.
- audit_v3.py 0 1 removed the earlier display cap. The 253 kinds yielded 232 fits, 21 single-split refusals and 699 shown intervals. No unapproved matches or missing grouped readings were found. There were 32 theory kinds and 39 quantitative population explanations. calls.py and results.py returned “All suggested calls returned an IntervalCheck” for eight grouped calls.
- replay.py check base.json tmle-v3.json found 814 equal entries after stripping only the retired BCa sentence. All five mutations were caught again. The sweep and replay preceded later score, family, iteration and wording repairs. The corresponding tests were rerun separately. Neither complete command nor the static tier was repeated on the last commit.
- checks-v3.sh and test-results-v3.txt list the selections and batch endings. The nearby batches went from 14 failures to three, covered by the ten passing score and reporting checks. All four revised-test failures passed on retry. final-checks.sh ended with 23 passed, 4705 deselected. Ruff passed and reported 2816 files already formatted. Mypy reported no issues in 421 files. The final git diff --check exited zero.
