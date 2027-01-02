# X423 build report

## Open questions
**Pending Google verification** in runner-brief-unit.md. Restart test_drtmle_projection_coding.py, test_projection_basis_longitudinal.py. Each shard uses the original test seeds. A build-only failure blocks acceptance. No owner decision identified. No registered run requested.

## Scope and departures
- BASE 7d97554d4, plans ae1837a7f, battery d03e08fc9. Rev 2 precedes all library edits. X372 and X379 merged without editing the target functions. Unmerged X421 added positive_rows and shifted anchors. The registration counts agree.
- The reviewed extension covers ordinary TMLE, collaborative TMLE and three longitudinal constructors. Sequential rescaling also has to preserve the mask. AdaptiveIPTW has no second prediction array to carry. Its solver keeps the prior default.
- Shared test_stopping_rule_longitudinal.py reanchors three source substitutions to the new constructor signature. They still remove clustering or span, preserving the positive mask. No existing assertion, cutoff, floor or label changed.
- Section 4's penalty edit is essential. On the untouched battery only drtmle-Z strictly XPASSes for this change. direct_ate-Zdefault with the old adjustment compares different penalties and fails its old signature (ATE gap −0.000764585). With 0.75 on both sides, both X423 cases and fixed-basis Z pass. The scratch diff removes only the two marks, their signature branch and compensation. No battery file in the library.
- The full adjusted scratch run had 136 passes, 2 expected failures (X422 iptw-Y and X410 node-shuffle), and X421 dose_response-Z strict XPASS, confirmed on BASE. BASE has both X423 expected failures.

## Library edits
Paths below start in src/cleverly.
- estimators/targeting.py:208,240,1972,2067,2241,2595,2841,2865,2933,3251,3420,3513 counts positive observations, scales both stall likelihoods, keeps raw traces and passes observation eligibility before restricting by arm.
- fluctuation/mechanism.py:644,735,797,819,863 restricts the bounded-branch decision and pinned fraction, retaining full carried arrays.
- estimators/tmle.py:11881 and longitudinal/{sequential.py:5098,5256, msm.py:791, estimator.py:4954} supply the shared mask. fluctuation/_score.py:633,679,765,847 rescales positive contributions before aggregation. fluctuation/iterative.py:847,903,1100,1498 centers equal-weight arm predictions and restricts pinned checks for mean solves.
- riesz/direct.py:227,284,684 and riesz/engine.py:304,363,443,639 use ordered positive moment rows for support, planning, memory sizing and fitting. riesz/longitudinal.py:273,321,432,486,1046 intersects node risk sets for training and retains the structural records.
- riesz/targeting.py:157 checks the direction on positive residuals. riesz/diagnostics.py:103,221,437 and engine.py:166, longitudinal.py:785 separate residual and plug-in clipping, tails and held-out balance. No penalty, serialization or variance formula edits.
- docs/technical-reference/{dr-tmle/targeting.md:84,point-treatment-tmle.md:1087,riesz-tmle.md:105,longitudinal-tmle.md:425,msm-projections.md:291,scope-and-refusals.md:1193}, docs/user-guide/{capabilities.md:152,longitudinal-estimators.md:27,longitudinal-plans.md:639,longitudinal.md:493}, docs/development/releases.md:9. Existing test modules retain their tiers and budgets.

## Regression checks
All test paths start in tests/unit. Evidence is in evidence/build. Red runs used the proposed tests in scratch against the comparison checkout.
- test_stopping_rule.py:887,920 checks both one-step rules, equal positive weights, centered arms, cluster sums, joint ratios and a one-unit spread refusal. Removing either aggregation mask or arm rescaling failed.
- test_stopping_rule_longitudinal.py:801 and test_hazard_targeting_rules.py:527 reproduced all three defects on BASE. Sequential gave 1/300 instead of 1/280, stacked MSM's first threshold was 0.00861641 instead of 0.01033969, hazard gave 1/2048 instead of 1/1861. All corrected.
- test_reduction_alternation.py:511,543,560,568 and test_drtmle_missing.py:1133 cover both orders, strata, projection, closing and MAR. Each of four count reversions fails the 240 vs 300 witness. Separate carry, pinned fraction, arm-loss mask and stall reversions failed.
- test_riesz_direct.py:2583–2701 checks tails, no direction, subnormal weight, ordered training rows, inner and final counts, ties, level set, pooled kind, 3124/3125 capacity, declared schedule, 1000/1001 inflation, empty training, four-unit refusal, clip shares, zero-only validation and finite MAR cell mass. Reverting each mask, rank side, level support, fifth-root input, schedule or either tuning count failed.
- test_riesz_longitudinal.py:1141 preserves at-risk records while excluding zero training rows. The existing exact nested solve checks each node against its true factor and perturbs the intervention moment. test_riesz_persistence.py:715 checks loaded evaluation and corrupt indices. Disabling the training digest failed.
- 12 initial reds became green. The extended selection passed 27 checks. mutations.py observed 24 failures, restored each function and reran the corresponding check successfully.

## Comparison and second paths
- bits.py on both trees, cmp base-bits.txt bits.txt silent. All 37 digests agree. Includes point estimates, curves, supplied SEs and limits, inference metadata, emitted and stored warnings, available fluctuation and stage arrays. This checks result fields, not file serialization bytes.
- pairs.py reproduced 20 DR and 20 direct matched pairs. Largest discrepancy across points, SEs and mapped limits was 2.21e-9 SE. Three-fold DR stopped on tolerance at 13 rounds on both sides. Clustered point differences stayed below 1e-8, including RR, OR, arm means, shifts, MAR, regimens, repeated CV and appendix tuning. The fixed basis retained its withheld interval.
- replay.py passed 13 cases including retargeting, saving, loading, bootstrap where supported, two- and three-arm missingness, ordered collaborative selection, representer evaluation, propensity refusal and longitudinal refits. JK1 positive row counts fell from 480 to 450 and 280 to 240. Clustered ordered C-TMLE and replicate variance refits of DR reductions retain their existing refusals.

## Registered cells
No demonstrated movers. probes/studies.py reproduced 253 registrations, 4,260 summaries and 421,129 properties. Of 37 method matches, nine also mention weights. Adaptive comparisons, positive lognormal weights and disjoint band inputs do not move. The added stopping scan found two option studies and a tuning extension without zero observation weights. Two survival curve references describe comparator settings. No registered keys drawn. Missing replicate files and dynamic calls preclude a draw-by-draw guarantee.

## Execution and limits
- The original shell terminated when I interrupted a blocked wait during verification. I restored the pinned checkouts and the locked environment in one replacement shell, repeated the amendment before library edits and verified all eight checkpoint hashes against the original messages. The progress logs record the restoration times. The current session remains open.
- Search found 847 files in tests/unit. Of those, 16 were in the static tier. I selected 43 nearby modules including the memory guards. The 788 others are named individually under cut in selection.txt. No claim of full suite coverage. I used serial pytest per job with one numerical thread.
- checks.sh records the commands. For red use the six initial test files at the first checkpoint. For docs the body reads “Count positive observations when fitting direct representers and testing convergence.”
- The locked environment excludes the installed distribution. No packaging checks or Sphinx build with external inventories. No simulation or registered draws. No claim across arbitrary option combinations, changed outer partitions or independent bootstrap samples. The final repair was checked with fresh mutation, stopping, digest, static, type and lint runs. The full battery and second-path runs preceded that equivalent lookup refactor.

## Commands and last lines
- git clone --filter=blob:none --no-checkout for each prescribed repository and sparse checkout at the two pins. git worktree add for the comparison checkout. git fetch origin for the specified battery branch. Source imports resolved inside each respective checkout.
- Network used github.com for those repositories and the Python package index for the locked environment. No push.
- pytest -q red -k zero_mass --tb=short on BASE ended with 12 failed, 402 deselected, 7 warnings.
- pytest of the three original marks on BASE ended with 1 failed, 2 xfailed. Original X423 marks on the change ended with 2 failed including strict XPASS. Adjusted battery ended with 1 failed, 136 passed, 2 xfailed.
- uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project ended with + wcwidth==0.9.4.
- mypy returned success for 418 source files. ruff check and ruff format --check with --extend-exclude tests/canonical returned All checks passed! and 3471 files already formatted.
- CLEVERLY_TEST_TIER=static python -m pytest -q tests/unit ended with 2 failed, 12412 passed, 1 skipped in 544.87s. Both test_red_cell_ledger cases require the omitted continuous_time_longitudinal/longitudinal-rows.csv.gz. The lean size check skipped. No artifact fetch.
- python mutations.py ended with appendix restored. python replay.py ended with replicatePoint OK. Both bits.py outputs had 37 lines and cmp returned 0.
- python pairs.py with the adjusted battery ended with scaled_var 0.21106917380105827 [0.00825115 0.00823405]. python assessment.py returned two axes, doubly robust nu2 4.6756097595826756 and simulated-outcome readings. Plasmode refused the weighted law as documented for X82.
- python probes/studies.py returned totals [[253,4260,421129,260,253],[37,542,120770,38,37],[9,262,373,9,9]]. python stopping_inventory.py ended with point-survival-curve-crossfit.
- python -m tests.docs_impact --worktree with the pinned base and body ended with PASS. python -m tests.prose --path for each changed page ended with “Split one only where it carries more than one idea.” Existing long sentences remain.
- Pytest -v --durations=10 on the first group recorded 725 passes in 12 modules. The original 19-file job was stopped near 20 CPU minutes after entering its final seven modules, which were also run separately.
- That separate run had 1 failure and 474 passes. TestMutationControls.test_the_score_column_on_an_arm_column_fails found two matches for the condition in iterative.py:904. BASE passed. I consolidated the arm lookup without editing the test. Five other source mutations failed only in the overlapping run with old functions in memory and edited source on disk. All five passed on BASE. See repair.txt and the fresh rerun.
- The clean seven-module run finished with 475 passed, 77 warnings in 208.38s. All 1,200 collected cases across the 19 closest modules passed in the two groups. One collection skip. After repair, mypy and both Ruff commands still passed. Both the 37 digests and 24 mutation results matched the earlier outputs exactly.
- The final static rerun reproduced only the same two missing inputs, with 2 failed, 12412 passed, 1 skipped in 565.89s. git diff --check on src, docs and tests/unit was silent.
- Related pytest groups were narrowed at the local CPU and time limits. The projection-coding group stopped at 19 minutes 52 seconds of CPU time. In total 41 of the 43 selected modules finished. The two incomplete modules are listed in remaining.txt. I counted the repeated parity cases only in the separate completed run. No finished case in those groups failed. These groups and the 1,200 closest cases yielded 2,546 passes in total.
- related recorded 513 passes. Last result was tests/unit/test_drtmle_projection_coding.py::test_product[hgb-foldwise-True].
- quick recorded 242 passes. Last result was tests/unit/test_projection_basis_longitudinal.py::test_the_scaled_rule_reads_the_reported_curves.
- extra recorded 339 passes. Last result was tests/unit/test_riesz_streamed.py::test_the_loss_from_moments_breaks_the_bound_under_cancellation.
- bounds recorded 199 passes. Last result was 199 passed, 76 warnings in 71.78s (0:01:11).
- two recorded 53 passes. Last result was 53 passed in 42.35s.
- git -C tmle add -A -N and git -C tmle diff --binary against BASE produced the final patch. No commit or push.

## After the join with pull request 1413

The library branch holds the head of that request (X421 and X422). One more commit takes the two marks of this row out of the shared battery, with the edit that `evidence/build/battery.diff` proposed.

**Why a penalty of 0.75 on both sides is a fair test.** The fitted penalty is the setting times a rate that falls with the number of training rows. The battery compares a sample of 320 training rows with the same sample plus 48 rows of weight 0. Before this row the rate counted all 368, so equal settings gave different penalties. The old test hid that with a factor of sqrt(368/320) on one side. Now the rate counts the 320 rows with weight in both samples, so equal settings give equal penalties. The factor would make the two sides differ. The value 0.75 is the one that the battery used before for the sample without extra rows. Before this change, equal settings fail (ATE gap -0.000764585).

The battery with four neighbouring test files ends with 369 passed and 1 expected failure, the rounding limit of X410.
