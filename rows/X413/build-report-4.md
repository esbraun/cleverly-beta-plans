# X413 build 4

## Open questions

- Which three tests failed at 67% on 1e0aa8e17b? That run left no names. The JOIN selections below cannot establish their identity.
- Report 3 entries 1–4 and 6 remain with review (X352 ratios, score bias, dose df, undefined reach and X385 wording). REPAIR resolves the four earlier questions in entry 5 and takes precedence on all four. R6491 supplies both means and the difference, X357 uses the zero comparator and cell fits, trial and incremental mediation follow the reviewed counts, and the constant-level decision awaits the X385 record.
- **Duty for the later X424 and X426 join.** Keep the SE immediately before their variance addition for the poor_overlap count. The addition can otherwise turn the caution off in a fit with no responder. Retain the last applicable divisor through other variance replacements. No change to either interval here.

## Join

PART3 4faa773c8 first, REPAIR d78172a38 second, common base be5b42774. Local JOIN 83f057d76913873c26a8918d7cf9237dbac9a1f5. No main merge.
Each line gives PART3, REPAIR and the resolution in order. Locations are in the final src/cleverly tree unless marked tests.

1. _cautions.py:129 — private candidate / variance-independent count / one frozen _Reading for both.
2. _cautions.py:139 — error and bias location / unscaled shift and bias / store share times error once, divide both numerators by the latest usable SE and retain unavailable notes.
3. estimators/_arm_leverage.py:1171 — refresh shared inputs / finish named means / copy final crossings from linked means after leverage.
4. estimators/iptw.py:2087 — outcome-scale error / one measurement list per owner / unscale first and keep a single list.
5. iptw.py:2138 — curve SE and retain / reported level SE and measures / use level SE when present, otherwise curve SE, one read per owner.
6. iptw.py:2149 — attach shared objects / attach source names / share each owner's object across outputs without rerunning inference.
7. estimators/tmle.py:12939 — preserve embedded links / rename sources by stratum / retain links unique to the stratum.
8. tmle.py:14419 — retained list / measurement cache / one cache per arm and conditioning population.
9. tmle.py:14550 — retain candidates / save measurements / populate that cache in the fitted-record call.
10. tmle.py:14559 — joint references / shallow annotation of levels and named sources / shallow-copy references to levels and joint estimates.
11. estimators/two_phase.py:1485 — restore record and annotations / remeasure rebuilt estimate / restore once, let the interval hook evaluate at rebuilt variance.
12. two_phase.py:1526 — refresh linked inputs / finish named inputs / use rebuilt means, including disappeared marks.
13. inference/_readings.py:11 — private candidate / separate overlap evaluator / keep a single candidate and the review's observable evaluators.
14. _readings.py:152 — reverse visits with located cumulative bias / sum eligible levels per live person / propagate that stay chance, bundle cumulative bias on visit one.
15. _readings.py:242,269 — fold average and identity links / final parent marks / independently read the averaged record, propagate final marks and notes by link.
16. inference/cluster_jackknife.py:817 — refresh links / remeasure then finish / interval hook on replacement, then refresh the joint report.
17. inference/influence.py:2891 — private readings / readings plus source names / one identity-excluded tuple, no parallel source field.
18. influence.py:3133 — suppress obsolete places / suppress stale components by source / suppress only measured places, leaving other components intact.
19. influence.py:4181 — omit readings from cache / omit both fields / exclude the sole retained tuple.
20. influence.py:4639 — omit readings from comparisons / omit names too / keep the one private exclusion.
21. inference/replicate.py:1023 — refresh linearized inputs / remeasure then finish / replacement evaluates levels, refresh joins them.
22. replicate.py:1119 — refresh refit inputs / remeasure then finish / same sequence with the refitted variance.
23. longitudinal/estimator.py:18414 — retain visit records / collect measured visits / one list after plan-specific retention, keep analytic Riesz separate.
24. estimator.py:18441 — combine level references / link means by name / link both objects even where bounded components are absent.
25. tests/unit/test_cautions.py:555,1359 — mapping and replacement tests / count and score tests / keep both suites intact.

The caller audit followed repair-report's inventory. Removed a duplicate embedded IPTW field and redundant longitudinal attachment. No raw_tilt caller remains.
tmle.py:11433,12623 separates calibration refits and hidden variance from fitted counts. _readings.py:103 weights cluster chances by target mass. estimator.py:18307 uses the requested plan, including held visits.
estimators/mediation.py:1614 passes the nuisance input. At 1680 the unchecked note refers to the mediator ratio because exposure is now measured. Trial counts use the difference SE. Score marks retain the worst equation and independent separation.

## Reproduction on JOIN

- [join.sh](evidence/build-4/join.sh) runs route, design (retention, pol and order), contrast, score and jack. In variance.py the old remeasure call is redundant after dataclass replacement, so the script returns the replacement. [Output](evidence/build-4/join.txt).
- Five routes reproduce half counts 1275.1 except default AdaptiveIPTW 1458.1, shifts 1.474, 1.408, 1.852, 1.593, 1.853. The independent pre-adjustment TMLE shift is 1.478. Adaptive marks change order only.
- Two retention fits, one natural policy and two cluster orders reproduce 1.649 longitudinal, 1.469 point, stay 1 twice, 1.646 twice. The weighted difference matches both means. Nine small/large SE probes cross and clear. The two visit cases store one fewer object each because the total shares the first reading. Both jackknife replacements behave as expected. One score fit counts twice and keeps 0.5 once per estimate.
- [Pairs](evidence/build-4/pairs.txt) and [audit](evidence/build-4/audit.txt) read report 3's four archived readings files. Both outputs match exactly, 653 cases, 2,144 estimates, 491 reasons, no unmapped keys.
- [Intervals](evidence/build-4/intervals.txt) match [local PART3](evidence/build-4/intervals-p3.txt) exactly, five ratios at three stages. The saved report 3 endpoints differed at machine precision. The same-machine control rules out the join.
- [Fresh JOIN](evidence/build-4/fresh.sh) runs the 253 capability fits only. The other 400 archive cases stay on disk to avoid the study sampler. [Audit](evidence/build-4/fresh.txt) 784 records, 311 texts, unmapped keys []. The unmodified pairs script fails only at row 24. It demands an unchecked trial shift. REPAIR measures it at atmle_result.py:1256, tested at test_atmle_workflow.py:808. [Control](evidence/build-4/pair-check.sh) reverses only that obsolete expectation in a scratch copy. All other pair and mutation lines match.
- [Exact differences](evidence/build-4/deltas.txt) 172 match archived PART3 directly. Of 81 discrepancies, 36 disappear on same-machine PART3. Among 45 remaining cases, 20 differ only in annotation order after final marks are merged. No changed status, row or reason.
- The other 25 comprise six IPTW cases now testing limits from fitted chances, seven longitudinal or survival cases using plan retention and summed stay probabilities, three incremental regimens explicitly missing retention by level and the measured trial. Three score cases retain the furthest equation. One clustered case uses mass-weighted chances. Two constant-arm cases use fitted instead of calibrated chances. Two weighted or ID cases differ in the last digits from the single final division.

## Findings and controls

- Finding 11, estimators/iptw.py:2143 and inference/_readings.py:161. Fitted g versus initial limited g measures clipping. Followers still divide by the mechanism used in the chosen form. tests/unit/test_cautions.py:1675 requires exact zero on each arm in both forms. Reverting to final g gave 0.007181555644666625 instead of zero. All six routes at :1391 still give both marks.
- tmle.py:12629 includes ipsi. Plan 2.1 and 2a cover policies on discrete treatment. The outcome is continuous, the treatment discrete. Use one cell per level, shifted policy mass, raw g times observation chance, actual targeting denominator and twice the observed outcome SD. :1693 tests complete and missing outcomes with a single call. No hidden-variance record added.
- Mapping references use pinned line numbers. :1800 (8) contrasts a custom functional with a measured ratio. :1750 (9,35) puts the only event of one arm in a single fold, then checks withholding and the separation mark against ordinary outcomes. :1784 (13) varies clipping across the history floor.
- :1812 (40,52) changes density bins and selection folds. :1831 (77–79) uses 20 versus 80 clusters, withheld versus finite band and a measured cluster caution. :654 checks the top groups, :719 the discarded span and :1187 weights versus duplication. :1846 (82) changes one to four causes. :1859 (84) crosses twelve adjusted rows. The small-sample note stays on both families and :639 checks its removal.
- Rows mapped to silence have no positive caution to switch off. The fit option, old reason or support changes and the theory mark stays absent. Row 39 is evidence only. Row 60 needs the deferred display. Row 81's design df cannot be reached on the refused clustered and replicate dose designs. No exhaustive claim per subreason.
- tests/studies/curve_levels_replay.py:319,361–370 passes the contributing fit's scope to both checks, accounting for answered terminal widths in the open set. tests/unit/test_g14_width.py:586 uses 31 columns and 164 events. False mate completeness fails the overlay. No gate change.

## Lost failures and memory

[JOIN results](evidence/build-4/join-tests.txt) total 487 passes across six selections. These include all 253 capability constructors, excluding the separate 3,542 mutation combinations. The other files cover caution sites, documentation map, tiers, replay readers, result frames and coverage. No failure reproduced after restoring missing data.
The initial lean run had two setup errors in test_replay_committed.py (test_write_stores_the_rows_and_the_source and test_a_written_side_equals_itself_only_as_a_declared_a_a_run), missing lmtp_shift/replicates.parquet. test_shared_oat_replay.py::test_replication_zero_refits_to_the_committed_rows failed for canonical-ctmle-oat and canonical-multi-arm-ctmle-oat, missing ctmle3_oat and multi_arm_ctmle3_oat replicates.parquet. All four passed in the 52-test replay group.
[Memory](evidence/build-4/memory.txt) uses tests/memory_budget.py:75, maximum recorded increase per file, not total RSS. Six exceed 2 GiB even before interpreter and collection. Values below are MiB.
- test_interval_audit.py 5827, test_few_cluster_adaptive_design.py 4871, test_method_evidence.py 3498.
- test_band_rerun.py 3486, test_band_scale.py 3458, test_adaptive_tmle_trial_design.py 3128.
- At 2 GB also isolate test_projection_thin_cells_design.py 1877, test_two_phase_tmle_design.py 1717, test_few_cluster_longitudinal_committed_record.py 1681, test_parametric_gformula_design.py 1588 and test_mtp_pricing_design.py 1561. Their safety depends on baseline RSS. No new full memory census.

## Checks

Commands in [checks.sh](evidence/build-4/checks.sh). Locked Python 3.13, source imports, no project installation. Only invented tables in the caution_counts unit tests. Neither excluded constant-level test ran. No change to display, threshold, law, gate, floor or seed in the follow-up.
- [Mutations](evidence/build-4/mutations.txt) all three failed as intended. The restored diff was byte-identical. The eleven new caution tests took 13.54 s and the new scope test 6.47 s.
- [Comparison](evidence/build-4/comparison.txt) every third capability constructor on this tree and PART3. 85 cases, 79 returns, 6 refusals, 0 changes. Captured estimates and intervals, inference, warnings, support and exports. All five planted differences caught directly and through capture. No full assessment grid or study replay.
- The first shell disconnected. Two earlier test processes survived and overlapped the replacement jobs above the worker cap until discovered and stopped. Their queued static run was stopped too. Only completed results are counted.
- [Caller scan](evidence/build-4/callers.txt) lists references, including unrelated local fold_average and _distance names. [Routes](evidence/build-4/routes.sh) and [other selections](evidence/build-4/more.sh) exercise the library callers. Trial planning uses the matching tests. Study helpers run through unit tests.
- tests/unit/test_fold_average_record.py:329 failed on all eight routes on REPAIR and the joined code, passed on PART3. The second call described targeting inputs using the calibrated variance context. tmle.py:12634 supplies the targeting submodel only to that count. The calibrated residuals and their assertions are intact.
- tests/unit/test_projection_deciding_outputs.py:466 failed on both parents. Its test double returned None, with no rows for longitudinal/estimator.py:7808. At :472 the test now returns an actual failed solver row and requires its mark on estimates and components as well as all existing support assertions.
- Static initially failed two continuous-time-longitudinal probes in test_red_cell_ledger.py. Restoring secondary-rows.csv.gz fixed both. The replicate-weight designs lacked both pilot-rows.csv.gz files, causing one missing-file error, a contradictory pilot flag and one skip. [Recheck](evidence/build-4/recheck.sh) restores both and selects those three cases.
- Updated projection file 27 passed, targeting group 257 passed, changed suites 222 passed. Pilot checks 3 passed. Other groups passed 320 weights, 165 levels, 268 other scores, 146 other designs, 167 rebuilt estimates, 298 covariance, 265 repeated, 5 trial, 115 retention. Groups overlap on reruns.
- [Last lines and all failing node IDs](evidence/build-4/checks.txt). Static rerun 12415 passed, 1 skipped in 247.14s (0:04:07). test_lean_checkout.py:74 cannot measure omitted artifacts. No whole-suite claim.
- Ruff check returned “All checks passed!” and format returned “4143 files already formatted”. Mypy returned “Success: no issues found in 419 source files”. git diff --check was silent.
- [Library file hashes](evidence/build-4/library-files.txt). Binary diff from PART3, 66,359 bytes, SHA256 6fa24ac7bbe4fc1e93b384f81e975ef4779d5b7bc38b53e377886b42c1b98fd0.
