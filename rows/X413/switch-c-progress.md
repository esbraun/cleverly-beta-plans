# X413 build progress

## Step 0 · BASE ed1d27b3

Checked plan rev 3 relative to 83bee4ba. See [anchor and mapping inventory](evidence/build/anchors.txt) and [script](evidence/build/anchors.py). The inventory prints the first line of each translated range. Read the enclosing function, especially for ranges starting before the export or at a blank line. No edit to a classifier, floor or licence.

- Sections 3.1 and 3.2 are new modules. Raw inputs are propensity.values and the cumulative chances beside the limited path. Follow visits4.py for the conditional probability and prior weight, paired2.py for clustered variance and x357b.py for policy cells. X412's interval_check_call and interval_check_refusal stay external.
- Section 3.3 has the same 8 shown and 20 withheld statuses. Estimate 2442, hidden reasons 532, export region 4243–4394. Side report 441. For dose response use the estimators module, subset at 1462. Section 3.5 cache 4001, exact replay 17370, sensitivity reads 789 and 1866. Check median_estimates explicitly.
- Mapping 8–12 and 39–43 retain configuration omissions and input inheritance. Use _configuration_support at 4846 and the target checks below 6639, not the learned-rule line 4870. Keep the in-sample learner branch separate. Lines 13–22 retain arm, history, node, dose, continuous-time and score reasons, including the separate tied-edge note. Lines 23–38 retain weight, theory, adjustment, width, limits, solver and assumption destinations. No change to sparse warnings.
- Lines 49–61 retain hidden variance, policy overlap, side reports, options, rate condition, refits, score configuration, sweeps and licences. Lines 71–87 retain the independent review's refinements. In particular distinguish unreadable from zero, failed draws from incomplete and nonfinite draws, and a narrowed limit from an unstudied setting. These are source comparisons, not route tests.
- X352 adds incompatible or missing policy records (few_events not checked), identical policies (few_rows 0 plus sentence), hidden variance for ratios and attributable measures (few_events, preserve added versus flagged), withheld tilt (no interval). See inference/results.py 1187, 2594 and inference/influence.py 3142.
- X385 constant levels withhold the mean. A shown difference reading the level gets few_events 0, inference/influence.py 3047–3120. Floors pending verification still belong to few_clusters. Leave ratio text open at ratio_contrast, ratio_estimates, _resolve_level, smooth_contrast.level_difference, estimators/tmle.py 13540–13614 and longitudinal/estimator.py 3119, 7207–7247.
- X338 extends truncated_cumulative_plugin to coefficients. Keep withholding and use limits_bind on shown high reach. X408 all followers failed uses constant_node_plugin, no interval. X392 changes log-ratio projections and floors, no new caution code. X393 warnings stay.
- Open boundary in 2.2 for limits at exactly 0.65. See report. No ratio text chosen.

## Step 1 · Counts and type

New modules only. No estimator imports either. Nine focused tests pass. Ruff and mypy passed for those three files. See [mutations](evidence/build/mutations.txt) for ten caught changes. The review trial uses eligible counts 27, 33, 33 and gives 11.30390625 in three orders. [Comparison](evidence/build/compare.txt) covers 1,250 visits of 500 synthetic panels. No decision differences. The constant-chance timing is 1.32% of cached retarget. A general timing for varying scores remains unknown.

Next is step 2. Start with ParameterEstimate and its synthetic signature, _cache_token, _exact_replay_equal and median_estimates, then the routes of 2a. Test the real exports, reversed sweep, withheld and zero-width fits with the fields in place. Code in _cautions.py only reads overlap and a group's fold size so far. Count unavailability needs a note separate from findings. Do not turn None into silence in a study. No study seed has been selected. No BASE edits or commits.

## Step 2 in progress

The owner settled the limit line at 0.65 inclusive. Registered the two existing modules and test first. Estimate annotations, identity exclusions, repeated readings, joint and column propagation, point and longitudinal readings are in progress. Initial 12 arithmetic and identity checks passed. A fitted probe caught the learned rule code colliding with control arm zero. Corrected that case. The 9 versus 10 non-event fits behaved as expected. Do not treat this as a completed step. Final variance, fold and route coverage and the mapping tests are still under review. No study keys chosen or drawn.

## Step 2 first integration and checks

The estimate, cache exclusions, columns and repeated and derived readings are in place. The policy and rule witnesses and the nine versus ten non-events are fitted tests. The centring scan found three additional variance calls. Supplied their target masses and reran the scan. The BASE comparison passed that case and the three mediation cases. After repair all 23 focused checks passed. The first sweep of live constructors gave 232 fits and 21 few-fold refusals out of 253. It did not change production thresholds. More changes followed, so use the A/B replay for the comparison.

Next is the replay. Keep the initial integration under review. Unresolved readings include an arm-specific standard error for a trial reporting only a working-model difference, incremental mediation, and the display for constant-level ratios. Additional work needed on final variance paths, repeated folds, registry literals, tests of all mapping rows and output validation. No numerical test or support classification intentionally changed.

## Step 3 compact comparison

Compared 253 live constructors and 12 development rare-group draws with BASE. 21 matching refusals. The first comparison hashed an address for UnitVariances. Compared its storage instead and replayed all 15 affected cases on both sides. No differences. The compact run leaves plots, assessments, documentation and broader random fits open. Five synthetic comparator controls were caught. Step 4 next. The one-visit list has 26 names including F16 for a budget stating 25. R6491 and R8641 have the same inputs but different original questions. Keep both pending review.

## Step 4 design draft

The development smoke covered all 38 names once with readable counts on all three estimates. No production key drawn. The reporting declaration is staged in the study module. The published register and artifacts are pending design review. See runner-brief.md and evidence/build/law_count.py for unresolved decisions. The smoke used the proposed never reference for the X357 witnesses. Next check options, derived fields and regression tests.

## Step 5 checks

The first checks for save and load, retarget, bootstrap suppression, narrowed bands, a two-phase remap and an unbounded longitudinal difference passed. Found bootstrap annotations inside a diagnostic dictionary and moved them to non-comparing fields with the other annotations. The exact cache and replay tests now cover the bootstrap record. All 13 tests of test_cautions passed. Other checks pending include the option matrix, final-SE changes and broader memory tests. The first A/B comparison predates these follow-ups, so repeat it after the changes.

## Step 6 registration

Mapped the readings module and its tests in tests/docs_map.py. Added the study gate test to the static tier. The sites test follows the suffix rule. The fitting module stays on every interpreter. The CI default of 1,500 seconds applies without an exemption. No documentation page changed. Test tier checks passed. Step 7 under way.

## Step 7 first results

Memory-guard selection gave 569 passes, one missing Torch skip and 19 deselections. Weighted, clustered, stratified, missing and multi-arm counts passed both at first fit and retarget. The final compact replay in headC against baseB had zero differences, including texts and refusals, and detected all five planted changes through capture. The earlier headB was before the bootstrap and longitudinal repairs. Remaining checks include amended test collection and final lint.

The final metadata selection caught a redundant explicit glob for the untracked readings file. The BASE test passed. Removed that glob because inference/* already covers the module. Froze the 424 reviewed row identifiers and moved the synthetic study gate tests into STATIC. The focused run of caution, replay and licence tests passed 42 cases.

The separate internal audit revealed 67 infinite stored reaches over 14 kinds. The engine uses infinity for undefined reach. Emit an unavailable note only in that case. A finite 0.65 still crosses. The direct regression passed. The shared bootstrap worker now suppresses readings within each draw. The four bootstrap tests and ten trim, replay, conditional centring, within-draw contrast and band checks passed. Added live status, row and opening-clause validation to the optional audit.

## Final local checks

The final compact comparison headE against baseB matched all 265 cases. auditE has 820 records and 322 distinct texts. The old infinity sentinel is no longer counted as a measured limit crossing. No unmapped status, row or reason opening. The full mapping, replay and option matrix remain incomplete. Start with the unresolved questions and remaining work listed in build-report-2.md before a display change. Production keys remain undrawn.

## Handoff

The last focused run passed 48 tests and the metadata and regression selection passed 90. Ruff, format and mypy passed on the 32 files. The plans checker had no errors and five archive warnings. The 125-line report and evidence are in place. No commit, push or documentation switch. The report lists the remaining checks and open design points. See runner-brief.md and runner-brief-replay.md for the Google work.

## X413 notebook switch

- Sat Jan 2 02:04:19 UTC 2027 - Step 0 started. Next clone and read repository instructions.
- Sat Jan  2 02:09:01 UTC 2027 Step 0 26 sources name labels, all 28 store outputs. X352 X396 X384 population impact, X413 dose. Next red checks. e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855  patch-0.diff 0 bytes
- Sat Jan  2 02:09:25 UTC 2027 Step 1 BASE label reads fail source check, next code cells and BASE caution witnesses. e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855  patch-1.diff 0 bytes
- Sat Jan  2 02:11:01 UTC 2027 Step 2 Code cells revised. Dose counts 34.20781 and 27.84905 at 30%. Next callback checks. 09b39fd9d072df771db699d9281cbdbe01713140b32b84935291f8b491a19b07  patch-2.diff 49069 bytes
- Sat Jan  2 02:13:07 UTC 2027 Step 3 Seven notebook leak mutations detected and removed. Callback fit checks running. Next bit comparison. 5d4e1d53f6b4cc72344bf951aaf3518841f0573b8690531ecec32ff19b4471f6  patch-3.diff 85622 bytes
- Sat Jan  2 02:13:34 UTC 2027 Step 4 Raw comparison passed for all notebooks and source library identical. Next option review. 5d4e1d53f6b4cc72344bf951aaf3518841f0573b8690531ecec32ff19b4471f6  patch-4.diff 85622 bytes
- Sat Jan  2 02:14:04 UTC 2027 Step 5 Notebook options inventoried, classifier retained at team floor. No new fitting or second paths. Next study scope. 7908b055cb386040cdd650bf352fa72daa62586bc025c605ab7e6cbd80c6250c  patch-5.diff 85922 bytes
- Sat Jan  2 02:14:12 UTC 2027 Step 6 No study belongs to C. TWINS download and plots CoverageStudy excluded. Next prose and docs. 7908b055cb386040cdd650bf352fa72daa62586bc025c605ab7e6cbd80c6250c  patch-6.diff 85922 bytes
- Sat Jan  2 02:20:57 UTC 2027 Step 7 Prose and contributor guide revised. Reading guide anchor pending. Raw equality passed. Next static, lint, docs and runtime gates. c00de835cfb338bfaaa0f7240cfce6cae57732cfc80ff883f3b205ce4459e0f5  patch-7.diff 258692 bytes
- Sat Jan  2 02:27:07 UTC 2027 Step 8 22 live callbacks passed. Static and reader failures recorded, BASE compared. Next report and second-turn regeneration. 1c66f552eeef20d642c90dbfddcbbc402730aadda1c30c43d249110443e37460  patch-8.diff 263415 bytes
- Sat Jan  2 02:28:57 UTC 2027 Report and evidence ready. Next join the library and guide, then regenerate outputs and rerun the gates.
- Sat Jan  2 02:32:57 UTC 2027 Revision 2 checked at 814cc63517c8be4e660f3e944680db408e4e9262. Updated step 8 and patch-rev2.diff, b740c5c32e6ed3dd31fda27a3151ab15b0e4d04145ca20e1a6160154ad333a0f  patch-rev2.diff 267165 bytes. Seven fresh callbacks passed. Next join, regenerate and verify.
