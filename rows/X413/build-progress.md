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

## Third build · mapping and variance work

Checked the two earlier reports, the current plan and the rule. Held all four decisions. The prior 265-case audit now checks whole normalized reason clauses. It passed on all 820 records. A new reason after a known opener is rejected. Retained scalar measurements through variance changes, separated the fold report, and changed the learned-rule average to read the shown splits. The first 35 checks passed. In follow-up checks 147 passed and then 83 passed, each with two failures of a new synthetic test. Corrected its floating input and expected ordering. The next run checks those corrections and fold isolation.

The archived X352 plan explicitly excludes disjoint static arms from its widening. Keep inference unchanged. Show the difference with a script and compare the interval names on both disjoint arms and shared policies.

## Third build · step 1 checkpoint

The focused selection passed 57 tests. Fold/CV selection passed 109. Corrected the score-span gap, incremental note and one-sided rule assumption. Tested separate BH and max-T columns, top groups, structural floors 0/24/40, policy counts 23/24, weighted and missing-width fits, static mediation with and without splitting, and linearized and refitted BRR. The paired capability reader in evidence/build-3/pairs.py passed on the prior 265-case file. Repeat on the final audit. These comparisons include unlike configurations and are not isolated switches for every reason. The report must distinguish those and uncovered mappings, including quadrature, score limits and nondefault options. Next verify both interval names.

## Third build · step 2

The static disjoint cases stayed on log Wald, including the fitted t reference where applicable. Both interval names agree on all 15 reads of intervals.py. BASE exactly reproduces the difference between first fit and retarget. Saved and loaded values agree. A comparison to plain log Wald catches an unwidened read for the shared-policy ratios. The direct test passed. Tightened the control to use the same t reference as the shared-policy interval. X412 helpers and check_interval are absent. No display or interval change.

## Third build · step 3

The reader inventory and deterministic clipping example in evidence/build-3/reach.py give ratio 0.539530356275313 and infinite error and reach. The warning suppresses the reach. Both summaries and the .ci refusal describe a numeric crossing. The ratio-alone decision is intentional per longitudinal/_omission.py. No repair here. Next replay, then static, route and tooling checks.

## Third build · first full sweep

The first compact pass reached all 653 cases, 21 refusals, 2,144 estimate records and 491 distinct reason texts. Added destinations for new normalized clauses, including the restored-level reasons and truncation. The sweep comparison to the prior audit found two missing marginal theory marks after the fold isolation change. Recombined them from the stratum estimates. Kept the continuous-time bootstrap's annotations out of its diagnostic dictionary so the rebuilt interval and band can read them. Added the missing covariance assumption. Test these changes and repeat the build pass before accepting the comparison.

## Third build · follow-up to the paired checks

All 653 compact snapshots matched the BASE bytes. The paired check covered 2,144 records with 491 distinct reason texts and no unmapped keys. The first 253-case grid reached all 232 assessment calls without an exception at the report level. Added effective PSU counts, rate assumptions for sequential g-computation and EP rule learners, and longitudinal assumptions. Extended the existing shipped-floor test to check the pooled and fold-evaluated reports independently. Added controlled visits, caps, floor, jump, design, and Riesz comparisons. The initial Riesz comparison requested only contrasts and the g-computation note was missing. The new mean pair and the corrected note passed both targeted tests. Repeat the final comparison, including the grids. The score case in evidence/build-3/score.py leaves a question about the absence of a bias reading on a narrowed score assessment.


## Third build · completed controls before the last compact comparison

The expanded selection passed 88 tests. It covers the distinction between a median flag and a one-decision addition, under-4,000 max-T, fixed alongside learned rules, concentration with large design df, score weights, dose kernels, patience, percentile columns, E-values and continuous restricted means in both directions. The continuous-time rebuild and reversal now carry their input readings. One dose witness gives effective df 186.16 and no design df, leaving mapping 81 open. All 253 grid cases matched BASE, with 232 successful assessments, 4,660 assessment items and 220 plot calls. The final compact pass was started again to include the last survival changes.


## Third build · step 4

Final compact snapshots and both full grids match BASE byte for byte. The compact file covers 253 constructors and 400 random cases, with 21 matched refusals. All 491 distinct reason texts in 2,144 records mapped. The grid and extra prefix returned 232 and 177 assessments, totalling 8,200 items, with 397 plot calls. All five controls were detected both directly and through capture. Comparisons, split audit files and checksums are under evidence/build-3. Next run the static tier, configured tools and route tests.


## Third build · step 5 in progress

Static tier once, 12,396 passed, one skipped, the 13 known Bash and two ledger failures only. Both docs_map checks passed. Ruff checked and formatted 3,469 files without changes. A single mypy reached the memory limit. The same configuration passed all 419 inputs in batches of at most 80. Route testing found four continuous survival and one continuous longitudinal identity failure that passed on BASE. The annotations formerly returned copies. The shared private initializer now finishes both fresh time-coordinate estimates before publication. Rerun both files, rerun the final comparisons and check the changed files again. Memory-intensive tests have been split and some excluded. The lean score-assessment parquet failure has S status.


## Third build · route verification

Both repaired identity files passed together, 170 selected tests. A further 93 passed across the caution and bootstrap files. The final nonduplicated selection in evidence/build-3/checks.txt has 5,307 passes in 108 distinct route files. One of the wider runs exceeded the requested per-process memory target between observations. Stopped it and split the selection under an automatic cutoff. Some large fixtures and study-dependent tests remain outside the selection. The final source passes the configured Ruff checks, and mypy on the two repaired files after the six passing batches. Repeating the exact snapshot comparison after the identity repairs.


## Third build · final comparison

The repaired build again matches BASE on all 653 compact records, all 253 capability grid cases and 177 random grid cases. All controls and reason checks passed. No display switch or study registration. See build-report-3.md for the outstanding interval, score, dose and reach issues, the earlier review questions, and the limits of the route checks.
