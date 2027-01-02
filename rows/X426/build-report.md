# X426 rev 3 build with the X424 repair

## Open questions and release conditions

**Seed breach for review.** I ran six existing test functions in test_missingness_tilt_targeted.py that drew the registered missingness_tilt_inference key in_sample, n=1000, replicate 0, root 2026111001. I missed the indirect calls at lines 670 and 775. See seed-audit.txt. The same key was reused. I excluded these tests from reruns. I cannot certify the absence of other indirect draws. I ran no study and used no registered draws as coverage evidence.

**Google only after independent review.** No X426 registered keys drawn. The stress claim waits for `runner-brief-mar.md` and the reviewed declaration. Eight shards must deliver 1,344,000 rows. Require 14,886 hits per ordinary output, 14,809 per thin production output and fewer than 14,809 in the six named omission controls. Hold on failure or incomplete output. The separate 150-fit missing_2k check in runner-brief-width.md also awaits Google. Report the good-law widths, the RR slope comparison and coverage by observed focal outcomes under misspecification. None decides acceptance.

**X413 integration.** Compute poor_overlap before X426 from `ParameterEstimate._pre_mar_std_error()` on each solve, after previous corrections and before pooling repeats. BASE has no count. Recheck parent inheritance, refits and restamps after the join. Suggested wording for users follows.

> The fitted response model can smooth away a group with very few responders, so
> poor_overlap can stay silent even when the interval often misses the truth.

With a wrong response model, the review found difference coverage of 93/110 on few and 88/110 on ref_p2. Nothing in the fit identifies that failure. Median width factors for treated risk, difference and RR were 1.15/1.10/1.03 at 2,000 with 2% events and good overlap, 1/1/1 at 500 with 10% and good overlap, and 1.26/1.21/1.14 at 1,000 with 10% and poor overlap. These are review examples, not results from the pending study.

## Repair join

**New BASE b4128695871e1eb5bab9aae2ef072053450eea54.** The branch appeared on the third fetch. It includes array moves, the cleared X424 design and compensated fold sums with bounded candidate blocks. The saved original patch against 12affa5ef was 157,845 bytes, SHA-256 a6b34aac2bdcf9434c634794063698e747a9f1ba468f736b2f08736d2f3dc327.

- Inference now uses X424's 8,192-cut slices and separate carry for each order and for the slope floor. A cut with no responses gives two candidates. The links, gradients, pole decisions and squared reaches operate on arrays. Folds occupy the last axis. Unit credit reduces grouped signed residuals before squaring. No new loop visits rows or candidates.
- Before and after the join, witnesses.py collected 362 focused bounds, 868 route bounds, 512 combined and 30 CDE bounds. Maximum absolute difference 5.55e-17. edges.py compared 1,473,546 values, including 1, 3 and 7 folds, 8-ulp ties, empty directions, mixed groups, signed cancellation, grouped rows, and 18,001 ordered rows over five folds at three tilts. Maximum absolute difference 2.78e-17.
- smoke_compare.py paired 504 results from 84 smoke draws with unchanged labels. Maximum difference divided by one plus the absolute reference was 7.23e-17 or less. The original parity hashes match again. See comparison.txt.

## Refresh and departures

- Pinned plans ed6b138ca has rev 1. Used the review's 899587f5 plan and matching probe and applied the three later edits to rev 3. S1. No overlap gate or firing bit.
- Library 12affa5ef after f53face3e includes X424 and PR 1401 on these paths. X424 added the natural surface, signed fold moves and guarded ratio arithmetic. PR 1401 corrected endpoint double counting and pooled-component handling. See evidence/build/anchors.txt. All 253 registrations and 2,211,000 candidate reads agree.
- Used X424's actual positional helpers. Extended _qualifying_cuts with optional units, retaining the four returns and count_at_end. Its q already uses distinct counts. X428 can use _cluster_credit and this keyword. The proposed fifth return and Move adapter are absent at BASE. No change to _risk_moves, _moved_means or attributable logic.
- Existing split, retarget, leverage and refit code already calls the estimate builders. Kept those callers. Native fold-evaluated nonlinear ratios remain refused. Checked later ratios of averaged levels. The scalar MOVER union uses the same normal upper-tail quantile as the inversion grid to avoid subtraction error at tiny alpha.
- Extended test_policy_ratio_interval.py and adapted two shared files as detailed below. The release bullet awaits the merged change link. The once tier fits the 1,500-second CI budget.

## Implementation

Paths below omit src/cleverly.

- estimators/tmle.py:12460,12785,13459,13501,14086 retains the targeted matrix or observed prediction, unit IDs, means and component curves. Uses ordered native codes, including ratios alone. The weighted surface must reproduce the substitution.
- inference/_hidden.py:65,190,404,915,937,972,980,994,1006,1063 combines validation blocks, scans whole ties and distinct units, recomputes links with moved gradients and credits combined follower residuals once. Empty cuts include the noise cross term.
- inference/influence.py:3035,3479,3590,3832 finalizes after the legacy checks, nets node variance once and unions the MOVER limits on both scalar and grid paths.
- inference/results.py:1602,1836,2615 handles later differences, maps and log ratios. sensitivity/_tilt_targeting.py:945 restores the original split supplement at zero.
- tests/studies/mar_hidden.py:46,73,193,206,212 and mar_hidden.md define the guarded study and its verdicts. The synthetic boundary test draws no keys.
- Technical reference inference.md:326, point-treatment-tmle.md:142, policy-ratio-interval.md:8, evidence.md:83 and 14 method notes describe scope and limits.

## Checks and mutations

Numbers refer to tests/unit/test_policy_ratio_interval.py.

| Test | Witness or mutation | Result |
| --- | --- | --- |
| 1988 direct | Extrap draw 4, grouped and iid, five outputs | 10 red on original BASE, 10 green |
| 1988 RR | Initial regression, omit missing, freeze gradient, remove credit | Each failed |
| 1988 natural ratio | Fitted chance, move only one operand | Each failed |
| 2006 arithmetic | Drop cross term or admit eight ulps | Each failed |
| 2006 arithmetic | .45 vs .21, upper pole, tiny risk, overflow, .0001 vs .0013 | Pass |
| 2030 prefixes | Count rows instead of units | Failed |
| 2030 prefixes | Both empty directions, zero, one, mixed, tied and infinite | Pass |
| 2057 folds | Replace average with first block | Failed |
| 2090 readers | MOVER limits, inversion, tenfold map, withheld status | Pass |
| 2116 node | .04 gross, .01 existing, .02 prior gives .03 | Pass |
| 2133 laws | few, ref_p2 and extrap, reverse and complement | Pass |
| 2166 replays | Weight times 37, reversal, save, retarget, zero tilt | Pass |
| 2189 splits | Three repeats, native and later ratios | Pass |
| 2201 blocked links | One-cut blocks, empty then observed, mixed pole masks and signed fold cancellation | Pass |

All ten mutations were applied separately in memory, killed and removed. Each restored test passed. See evidence/build/mutations.py and mutations.txt. Direct enumeration uses the reviewed formula and independent sorted prefixes at 1e-11 absolute and relative.

## Shared tests

All 11 original failures passed on the original BASE. The revised assertions passed here.
- test_attributable_mar_capabilities.py:284, test_the_ratio_of_the_two_means_is_one_minus_the_paf now checks the original curve and leverage error before X426 and the total by direct enumeration.
- test_missingness_tilt_targeted.py:280,637, test_the_curve_is_continuous_at_zero and test_off_zero_every_target_keeps_the_fits_interval_scale each cover in-sample, stacked, repeated, fold and natural fits. Original continuity and near-zero tolerances apply to the control. Production must match off-zero spread and the revised fit exactly at zero within the stated tolerances. Limits can jump there, as documented in sensitivity.md and validation-methods.md. The former production continuity expectation cannot hold together with zero parity and unchanged nonzero tilts.

## Comparisons and registered cells

- parity.py hashes numeric bytes, curves, interval type, status, support label and reason, and captured warnings. base.txt and build.txt match across 78 estimates in 15 fixtures including off, natural/PAR/PAF, complete, fixed, nonzero tilt, smooth, ATT, shifted, learned, mediation, survival, longitudinal, adaptive IPTW, incremental and continuous.
- routes.py and cde.py checked 15 fixtures and two intermediate levels. They include clusters, strata, zero weights, missing treatment, three arms, fixed rules and mixtures, stacking, validation folds, calibration, repeats, bootstrap and bands. Checked retained splits, saved calls, retargeting and curve-only bootstrap spread where applicable.
- Exact moved registered fits are unknown. The lean checkout lacks replicate rows and cut inputs. No rerun trigger established. Ledger and records.txt pin all 14 candidates. Counts are candidate summary or property rows and include controls.
- Gated stands include tmle_mar 22, tmle_mar_attributable 20, tmle_cde 46, drtmle_mar 17 and in_sample_design_width 5. Reporting stands include ctmle_derivative 2, tmle_mar_arm_indexed_cvtmle 62, drtmle_mar_multi_arm 31, drtmle_composite 60, composite_tmle_targets 182, small_sample_wald 2, drtmle_one_wrong 3, drtmle_oat_per_arm_strata_missing 48 and default_bands 4.

## Integration conflicts

Fetched both tips. See conflicts.txt for function comparisons against the shared ancestors. Both overlap in tmle.py at _estimates_for, _stratum_estimates, nested embedded and _with_arm_components, in influence.py at __post_init__ and interval_reference, and in results.py at ratio_contrast. Neither changes the same _hidden.py functions.
- X385 ce2f794c4 also overlaps at transform_estimate. Preserve level-pair endpoint and withholding decisions while carrying the surface and scaling added variance once.
- X413 37bf3f394 also overlaps at _average_over_folds. Combine metadata and parent propagation without counting a widened interval in poor_overlap. Neither join was run.

## Original checks and last lines

- git clone --filter=blob:none --no-checkout twice, sparse checkout and worktree checks gave 12affa5ef on both library trees and ed6b138ca on plans. git fetch origin for X424 gave FETCH_HEAD. Fetch for X385 and X413 gave the tips above.
- uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project ended with + wcwidth==0.9.4. Both imports resolved to their own src/cleverly/__init__.py.
- python -m tests.studies.mar_hidden smoke ended 41.221501944 CPU seconds, projected 30.5344 CPU hours. Six pairs per group on smoke seeds. Synthetic design tests passed 2.
- python parity.py with each import root and cmp returned 0. python routes.py passed 15. python cde.py passed 2. python combined.py passed 6 weighted combinations with strata, clusters, missing treatment and repeats. For single solves only the diagonal changed by the supplement. Checked the saved matrix and one-name diagonals after pooling.
- CLEVERLY_TEST_TIER=static python -m pytest -q tests/unit gave 12,429 passed, 1 skipped, 2 failed in test_red_cell_ledger.py. Both require omitted longitudinal-rows.csv.gz.
- ruff check passed. ruff format --check reported 3,220 formatted. mypy found no issues in 418 source files. git diff --check clean. docs.py --worktree passed with docs-waivers.md. Final links, map, prose and tiers passed 8,772. Sphinx lacks myst_nb.
- pytest -q with policy_ratio_interval, hidden_variance_refits, hidden_flag and x424_design passed 178. Nearest 15 files including point memory and reviewed sites gave 1,143 passed, 11 failed before repair. Reran those 11 on BASE and after repair.
- test_constant_level.py is absent on BASE. Ran the X385 tip file with -k 'not whole_family and not level_pair_reader'. 26 passed, 163 failed, 2 deselected. BASE --lf failed the same 163 with identical short summaries. X385 behavior and imports such as _row_support need its implementation. test_estimator_invariances.py is absent. X413 caution counts await integration.
- search.py found 611 candidate modules. Used the 150-file cutoff. Selected capability and plotting tests passed 667, 4,804 deselected. See evidence/build/deferred.txt for 582 deferred modules and two partial modules, nearest.txt and checks.txt for scope, and recheck.sh for commands with registered callers excluded. No exhaustive product of options, full study evidence, or joined-branch validation. Nothing pushed.

## Time and peak memory

The same 100,000 rows had 82,393 observed outcomes and nine events. The timed fit requests both arm means, their difference, RR, OR, the natural mean, PAR and PAF. All eight points and the warning category matched. Three fresh processes per version, one numerical thread each, alternating the order. The peak is the highest process RSS including imports and data.

| Source | Median elapsed | Median CPU | Peak RSS |
| --- | ---: | ---: | ---: |
| main 3fc04a60bbcbe42a3de34842f7ff9ca7e4495550 | 5.196 s | 5.180 s | 326.711 MiB |
| X426 on b41286958 | 10.728 s | 10.701 s | 350.766 MiB |

bash time-fits.sh and python time-summary.py ended with eight identical point estimates. The joined fit took 2.06 times as long and used 24.055 MiB more at peak. Times varied across runs. This comparison includes both X424 and X426. It cannot isolate the speedup of either change or reproduce the reviewer's timing on a different fixture. See benchmarks.txt and times.txt.

## Checks after the join

- Fetching the X424 repair from origin resolved to b41286958. The scoped diff against 12affa5ef showed three paths, 202 insertions and 54 deletions. X424's design and six new regression cases remain intact. See join-anchors.txt.
- python witnesses.py and edges.py on each version followed by compare.py passed at the original absolute and relative tolerances of 1e-11. python smoke_compare.py used smoke draws only. No study started. No registered callers from the earlier breach were rerun.
- python mutations.py killed and restored all ten mutations. The script now selects the lower pole comparison explicitly and substitutes the first fold for the array average.
- pytest -q on policy_ratio_interval, hidden_variance_refits, hidden_flag and x424_design passed 185. The two mar_hidden_design cases passed. All 11 corrected shared cases and 111 point memory checks passed together.
- CLEVERLY_TEST_TIER=static python -m pytest -q tests/unit ended with 2 failed, 12,429 passed and 1 skipped in 473.16 s. Both failures again require the same omitted longitudinal rows. No new static failure.
- ruff check passed, ruff format --check reported 3,220 formatted, mypy found no issues in 418 source files. The documentation impact check passed against the new BASE. git diff --check clean.
- The filtered X385 constant-level file gave 26 passed, 163 failed, 2 deselected. Rerunning only failing IDs against b41286958 gave the same 163 failures with identical short summaries. See join-checks.txt. No new failure was identified. The broader 611-module search and deferred list are from the original build. No branch was pushed.
