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
Sat Jan  2 02:09:07 UTC 2027 Step 0. Pinned both revisions. X352, X384, X385, X395, X396 and X413 changed the estimate and variance notes. X355 and X372 touched assessment. BASE includes the reviewed slope and dose fixes. See switch-texts.md. Next five BASE witnesses. e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855  patch-0.diff 0 bytes
Sat Jan  2 02:10:45 UTC 2027 Step 1. Five BASE failures reproduced. Point range boundary and mutation, longitudinal withholding and DR score expectations corrected. Dose template reads declared floor. Seven selected tests pass. Next render and export. 120dc0df910d068617c1dfcec420fe27f62ddb7510a247a61c86a0aee92ac6d2  patch-1.diff 6086 bytes
Sat Jan  2 02:14:27 UTC 2027 Step 2. Table smoke passed after grouping note codes. Added annotation records and frame cells. Sweep still to verify. Next plots and reports. 569fca2d97397fbb0495f3a4ed6a0424cf2ae1362ff7e9dc61d6e0f1b30d3ec0  patch-2.diff 78699 bytes
Sat Jan  2 02:17:21 UTC 2027 Step 3. 52 small replay hashes equal BASE. Added plot and report annotations. Broader checks pending. Next method texts and docstrings. 02215f07a7c111d93f203d9884df26123c07138da86c8513d7d752243a11d270  patch-3.diff 127391 bytes
Sat Jan  2 02:20:22 UTC 2027 Step 4. Updated methods, theory and count texts. Further output and docstring checks pending. Next remove tail warning. 736d5d933297a07ff05ff973fbc34243073864e579d6b2f2f933e0770810738a  patch-4.diff 164643 bytes
Sat Jan  2 02:20:48 UTC 2027 Step 5. Removed warning, both call sites, reexports and suppression sites. Continuous outcome note retained. Next test updates. cc4b3ce488ba17847934bc4d46ed9c10416a18591f8eeddea0dc349673767591  patch-5.diff 173333 bytes
Sat Jan  2 02:39:01 UTC 2027 Step 6. Updated public contract tests. Fifteen broader failures passed on BASE. Repaired cluster counts and retargeted findings. All 20 follow-up cases passed. Next audit outputs, replay and verification. 737fe1a694e02c0f5f9b034ca238b852b6698fe393631578a5af182ce811d299  patch-6.diff 363808 bytes
Sat Jan  2 02:53:54 UTC 2027 Step 7. Audited 253 kinds and 699 shown intervals, 14 calls. Replay controls caught. See switch-a-report.md. Next independent review and Google checks. cb64e9c8c4345de0f33195d5795de2932fe8519f30cf22caf0b79a0a72127b14  patch-7.diff 422013 bytes
Sat Jan  2 02:58:23 UTC 2027 Step 7. Final checkpoint supersedes the initial one. Updated helper examples and the in-sample mediation warning. 29 examples and five exact cases passed. Next independent review and Google checks. e04e6f9dc55a42b29532504418e7d395f4fdb09eb215107392f361fefaaa15f8  patch-7.diff 479489 bytes
Sat Jan  2 03:07:12 UTC 2027 Step v3. Revision 3 items 1 to 3. Eleven red cases now pass with seven related checks. Sweep and broader retries running. Next DR score source. 585c9aa29dc924111499e7165da1c936bc56d0ee32434ff4471543e10f288bb2  patch-v3.diff 504946 bytes
Sat Jan  2 03:09:48 UTC 2027 Step v3-4. DR score witness failed then passed. Ten score and export checks passed. Sweep covered 699 intervals. Next default dose line. 429841b087c078dbee8aac5b4ba1277d7980ce27aaba1f00d523146b6e565086  patch-v3-4.diff 506419 bytes
Sat Jan  2 03:10:27 UTC 2027 Step v3-5. Reproduced wrong declared floor in dose note. All three checks passed. Next cluster and bound witnesses. 544278f9e57403ff6a7bf8ac8dc4e92314af6a42a81d4fba7ac05d6cac49a273  patch-v3-5.diff 507834 bytes
Sat Jan  2 03:12:09 UTC 2027 Step v3-6. Six old-rule failures replaced. All fourteen boundary, refusal, score and mutation checks passed. Next paired fold-record failure. 48f0b13910003351e5a32b238baf0da48562c49045e7d08c6eb8fa3402951978  patch-v3-6.diff 517057 bytes
Sat Jan  2 03:12:34 UTC 2027 Step v3-7. Identical added variance 4.2672610749374e-06 on BASE and switch. Left test intact. Next custom fold family. 48f0b13910003351e5a32b238baf0da48562c49045e7d08c6eb8fa3402951978  patch-v3-7.diff 517057 bytes
Sat Jan  2 03:13:15 UTC 2027 Step v3-8. Half-ATE reproduced the binary tail error. Six fold checks now pass. Next public retarget checks. 909df24eef4b0e2ed95f754b34cd63e604644c5d1b6738995f7a312b4f8ddeec  patch-v3-8.diff 521029 bytes
Sat Jan  2 03:14:30 UTC 2027 Step v3-9. X427 counts matched directly. Six-step replay failed before the fix. All 21 retarget checks passed. Next mixed-plan numerator review. c88c61e7b25b186045c5994267cbdd357ae4a8c6a338af71be06ce0e3ffb6b22  patch-v3-9.diff 525021 bytes
Sat Jan  2 03:15:15 UTC 2027 Step v3-10. IPSI fails in clipped_mass on both orders and works with the guard. G-formula independently reaches the numerator early at gformula.py:2647 in both orders on BASE and switch. Next final verification. c88c61e7b25b186045c5994267cbdd357ae4a8c6a338af71be06ce0e3ffb6b22  patch-v3-10.diff 525021 bytes
Sat Jan  2 03:23:09 UTC 2027 Step v3-final. Final revision 3 verification, see switch-a-report.md. Next independent review and Google checks. ae2df65808cc714173224df248163363779e225901dcfe13ff2b34d1d9b59846  patch-v3-final.diff 549445 bytes
