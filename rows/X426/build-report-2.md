# X426 repair at 99358f3ed

## Open questions and release conditions

**Google pending after independent review.** Use `runner-brief-mar.md` for the coverage claim and `runner-brief-width.md` for the missing_2k width check. No registered study ran. No unresolved choice about the rule.

The MAR declaration requires 2,560 blocks and 1,536,000 output rows across eight shards. The six ordinary gates require 14,886 hits each. The 30 existing thin gates and the new difference in 14 require 14,809 each. The six existing controls and the difference in 15 require fewer than 14,809. Hold on any failure. Report the other small12 outputs without gates. Review the existing width verdict if the separate projection threatens 1.07.

## Scope and departures

- The finished-build review supersedes the squared-move rule in the plan. X399, X424, labels, statuses, t factors and all three X428 signatures stay unchanged. The six X435 tests were excluded by name. X413 caution counts remain unavailable.
- The width table uses the review's 150-fit results, including the 2.92 median and 6.41 upper percentile for the rare, poor-overlap mean. Those numbers describe the review trial, which lacked linear means.
- For a valid empty logit move I used the specified logit displacement even when smaller than the linear one. The trial took the larger before adding noise. The slope floor remains a separate minimum. A new interior test distinguishes these rules.
- I combined the signed curves directly for means and differences. This equals the Gram quadratic form but avoids cancellation between nearly identical curves. Ratios retain the Gram calculation.
- Interrupting a blocking wait ended access to the original shell. I reconstructed the two lean checkouts, environment and patches in a replacement shell. All eight checkpoint hashes through step 7 matched. Original scratch files could not be recovered. First-session summaries in results.txt and smoke.txt are transcribed from terminal output. I regenerated the fit comparisons, option and mutation evidence and reran the required files. No push.

## Join

BASE joins 6773ab0c and 77aa2aa2. Only X399 entered since review. Its scalar observed_variance replaces the pair and the withholding check is gone. Anchors and parent comparisons are in evidence/build-2. I reconstructed parent sources by replacing every differing source file with its Git blob.

On two-success and empty fixtures, ordinary fits and zero tilt agree with 6773ab0c. At nonzero tilt the joined results agree with 77aa2aa2. At gamma 2 the first fixture goes from two withheld intervals to PAR [0.047394, 0.140455] and descriptive PAF [0.383664, 0.752628]. Against 77aa2aa2 the empty fixture changes the intervals for ATE, RR, OR and the treated mean at fit and zero tilt. Points stay fixed.

## Rule check

At the endpoint, the required one-sided reach is the absolute displacement D plus z times the moved standard deviation S'. The existing squared reach already pays z²S². The balance is (D + zS')² − z²S². S' is a nonnegative norm in either direction. Keep signs in component gradients and fold changes until aggregation. Reversing the sign of the noise would shrink the far endpoint.

For a range-logit mean multiply both logit displacement and moved standard deviation by x(1−x). The derivative at x' gives S' = S x(1−x)/[x'(1−x')]. The guard falls back to linear displacement with S' = S. The same linear formula applies to differences and linear means. The slope floor competes with the whole squared reach. Responders keep the previous calculation.

Use each already weighted component curve divided by its fold size and fold count. Sum within unit across folds before taking the norm. Keep node variance outside the norm and deduct it once after follower credit. Recompute per split before pooling. Transport a mapped estimate by the squared slope at its original value. A custom transform inherits the allowance and gets no new endpoint scan. I found no disagreement with these conventions. For bounded gradients, D = o_p(n^−1/2) and S' = O_p(n^−1/2) imply a negligible cross term. Selection prevents a finite-sample guarantee.

## Files and functions

- src/cleverly/inference/_hidden.py:962 _mar_reach docstring, :976 new _mar_nonratio_reach, :1103 _mar_bound (unit norm at :1141, block calculation at :1216). No change to _cluster_credit, _qualifying_cuts or _risk_moves.
- tests/unit/test_policy_ratio_interval.py:1952 _direct_mar now enumerates both noise scales, :2311 test_empty_linear_reach, :2331 test_empty_interior_logit_reach. The shared oracle changes because BASE omitted the empty noise. Tolerances unchanged.
- tests/studies/mar_hidden.py:41 cells, :48 design, :78 one and :135 its nested fit, :222 verdict. Cell 15 restores the former mean and difference reach alone. tests/studies/mar_hidden.md:37 specifies small12 and the two gates.
- tests/unit/test_mar_hidden_design.py:10 test_mar_cutoffs checks both sides of both gates, :28 test_mar_synthetic_shards now merges 9,600 synthetic rows. Same tiers, docs mapping and 1,500-second group budget.
- docs/technical-reference/inference.md:365 rule, policy-ratio-interval.md:8 widths, point-treatment-tmle.md:140 interpretation, evidence.md:83 evidence status. Both runner briefs and release-note.md in the row reflect the repair.

## Tests and mutations

Four red cases on joined source. The existing direct unclustered mean expected .1594383051 versus .1124486548. The new linear, guarded and difference fixtures expected .1552732917, .1552732917 and .2454671405 versus .0650794429 each. A blocked scan exposed a local name collision with the slope carry. BASE passed that test. I separated the variables and the rerun passed.

| Test | Mutations, applied separately | Result |
| --- | --- | --- |
| test_mar_direct RR | initial predictions, omit missing rows, freeze moved gradient, omit credit | four red, restored green |
| test_mar_direct natural ratio | fitted chance for receipt, move one side | two red, restored green |
| test_mar_arithmetic | remove cross product, accept pole equality | two red, restored green |
| test_mar_prefixes | count rows instead of units | red, restored green |
| test_mar_signed_folds | keep first fold only | red, restored green |
| test_empty_linear_reach | drop mean cross term, drop difference cross term | two red, restored green |
| test_empty_interior_logit_reach | freeze gradient, take larger raw move | two red, restored green |

The branch-specific mutations in more_mutations.py also dropped the product separately for the direct mean and synthetic difference and subtracted noise at the guarded pole. Each failed and passed again on restoration.

Three additional weighted laws with focal proportions .035, .22 and .43 gave 24/24 direct matches to 1e−11, including clusters of three. Three comparisons disagreed before repair. The .035 weighted difference SE rose from .041739 to .046046, and with clusters from .041425 to .045020. The slope floor can mask the change.

## Unchanged routes and second fits

All 17 parity digests (76 estimates) match BASE, including point, curve bytes, variance, addition, spread, limits, p where supplied, inference status, scale, support label and reason, and captured warnings. Cases include disabled, natural/PAR/PAF, complete and known policies, nonzero tilt, smooth, ATT, shift, learned, mediation, survival, longitudinal, adaptive IPTW, incremental, continuous, empty ratios and mixed responders.

All 15 option fixtures, six combined fixtures and two controlled direct effect levels passed. These exercise strata, clusters, weights and rescaling, missing treatment and outcome, shuffle, multi-arm, rules, mixtures, stacking, fold evaluation, calibration, repeats, bands, bootstrap point reads, save/load, retarget, later contrasts and ratios. The transport check compared weighted single and three-repeat fits with and without clustering, including mapped means and differences. Zero tilt and node accounting also have direct unit tests.

100,000 rows, eight outputs, one numerical thread, one process per measurement. The initial comparison was 8.383 s and 349.902 MiB on 6773ab0c versus 8.163 s and 357.684 MiB repaired. On replay the parent took 9.307 s wall, 9.292 s CPU and 350.324 MiB peak RSS. Repair took 10.487 s wall, 10.428 s CPU and 357.453 MiB peak. Timing varied under concurrent checks.

## Registration

The new groups use 16,000 draws each, P(W=1)=.012, P(A=1)=.5, risk .9 and response .02 at A=W=1, .05 and .9 elsewhere. True ATE .0102. Cells 0–13 retain laws, keys and gates. The new production rule can change means and differences in 0–4 and 8–14 where empty cuts win. Controls 5–7 stay disabled. Group 15 uses the former rule. Ratio reaches remain unchanged. At the declared alternatives including .952 and .88, joint power is at least .9999999999985711.

The 253-registration scan reproduces 2,211,000 candidate reads including controls and duplicates. Potential gated rows are tmle_mar 22, tmle_mar_attributable 20, tmle_cde 46, drtmle_mar 17 and in_sample_design_width 5. Reporting candidates are ctmle_derivative 2, tmle_mar_arm_indexed_cvtmle 62, drtmle_mar_multi_arm 31, drtmle_composite 60, composite_tmle_targets 182, small_sample_wald 2, drtmle_one_wrong 3, drtmle_oat_per_arm_strata_missing 48 and default_bands 4. These are the same 14 entries already in recorded-before.md. Exact changed registered cells are unknown without the omitted rows and cut inputs.

## Commands and verification

Run the scripts in evidence/build-2 with the locked environment. The two filtered no-checkout clones and lean worktrees resolved to the supplied pins. The locked dev sync resolved 173 packages. Both import checks resolved to the intended source tree.

- `bash anchors.sh` and `python join.py` with each source root produced anchors.txt and the three revision tables. Use `bash parents.sh` before `bash replay.sh` to prepare parent sources.
- `python mutations.py` ended with difference restored green. `python more_mutations.py` ended with subtract noise restored green. `python laws.py` ended with a matching clustered OR. `python folds.py` matched all six unequal-fold checks with common units and opposing signs.
- `python parity.py` twice and `diff` gave no difference. `python routes.py`, `python combined.py`, `python cde.py` and `python transport.py` passed. See the matching text outputs and bench files from `python benchmark.py`.
- `python -m tests.studies.mar_hidden smoke` used only stream 42682137. Last line 24.088186082 17.84310080148148 (CPU seconds, projected CPU hours). Synthetic design tests passed in isolation and in the final batch.
- `python -m tests.docs_impact --base HEAD --worktree` passed. Prose read on four pages. The offline Sphinx build stopped at missing myst_nb in the requested dev extra. No extra package installation.
- `ruff check` and `ruff format --check` excluding tests/canonical passed, 3,483 files formatted. `mypy` found no issues in 418 source files. `git diff --check` clean.
- `bash checks.sh static` gave 12,442 passed, one skip and two failures. The two continuous-time-longitudinal cases in test_red_cell_ledger.py failed identically when rerun alone on BASE. Both require the omitted longitudinal-rows.csv.gz. The lean-size check skipped.
- `bash checks.sh near` gave 714 passed and 23 deselected. The six prohibited functions stayed out. The warm executor test runs separately for the process cap.
- `bash checks.sh invariant` gave 134 passed and five expected failures (X410, X421, X422, X423).
- `bash checks.sh final` gave 231 passed, one deselected. This is the eight requested files excluding X424 committed results. Collection alone (collect.sh) resolves the supplied 203 as including the excluded test. BASE has 202 eligible cases, plus four new cases and 25 in hidden_variance_refits.
- `python search.py` found 613 candidate files. I applied the 150-file cutoff. selected.txt lists 68 files including static site checks. deferred.txt names the 575 unmatched candidates left out. Capability and plotting files use the selectors in checks.sh. The fixtures cover selected combinations, not the full Cartesian product.
- `bash checks.sh matrix` gave 667 passed, 4,804 deselected. The repeat of the eight-file batch also gave 231 passed and one deselected.
- `bash checks.sh warm` passed the isolated two-worker memory check in 1.10 seconds.
