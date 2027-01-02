# X436 build

## Open questions

1. Should the withheld cluster repair also move positive-only fits with unequal cluster mass?
   The instruction to keep them identical to BASE conflicts with a universal deletion comparison.
   In `evidence/build/questions.py` the same unpadded curve gives SE 0.01428157 on BASE arithmetic
   and 0.01431734 with centring mass. The patch leaves positive-only fits alone. It passes mass
   with excluded rows. Unequal-mass deletion equality remains unresolved. Equal-mass pairs pass.
2. What should a low-level joint call on unrelated fits with different counts report?
   A shared count is defined for a jointly fitted vector. One count per fit cannot recover an
   intersection. The initial first-input approach changed with order, as shown in
   `questions-initial.txt`. I left mixed counts on BASE arithmetic, with no domain matching.
   This does not establish valid cross-fit inference. Fit-level contrasts use the common count.

## Scope and departures

Rev 2 follows the independent review on BASE 327146d171eed9694d2605e7eac592d2d1067ce6.
No study, rerun, random study key, new threshold, split, level, outcome family, multiplier or label change.
The network restriction prevented checking the cited page number. The documentation paraphrases the review.
The original terminal connection ended during checks. I reconstructed the checkpoints and environment in a replacement shell.
Patches 0 and 1 reproduced exactly. Patch 2 was regenerated with a non-mutating eligibility intersection.
The sample test uses the first draw satisfying the existing probe's loss condition, 74360506.
The initial candidate 74360502 held the required pair.

## Anchors and implementation

Paths below are relative to the library, with source paths relative to `src/cleverly`.
`evidence/build/anchors.txt` records the merged history and refreshed lines.
X421 and X422 changed density and calibration readers, X423 changed scores and fold scaling,
X429 adaptive IPTW, X432 positive-row trimming, X437 arm support. The latter refusal stays.
X423 also changed the shared invariance suite. No split, density grid or score repair was reapplied.

- `inference/cluster.py:489,1425` uses m positive weights. For u and v equal to full curves divided by N,
  the covariance is m/(m−1) times (sum uv − sum u sum v/m). The all-positive path keeps its arithmetic.
  Only included observations estimate the mean. A zero residual still counts.
- `inference/influence.py:2888,5908,6076,6501` carries the count through construction and split aggregation.
  `inference/results.py:915,998,1410,1539,1773,2538` carries it through covariance, delta methods,
  omissions and ratios. `inference/replicate.py:1338,1368` uses the base count for ordinary spread.
- `targets/base.py:845,891`, `estimators/tmle.py:12947,13702,14193` and `estimators/_strata.py:977`
  use the common sample for embedded strata. A separately fitted subset counts its own rows.
  Each split's centered variance enters before the split allowance. Raw second moments stay raw.
  Aligned curves multiply observation weights, and linear combinations preserve exact zeros.
  Saved objects retain the count. Each bootstrap draw counts positive occurrences.
  A survey refit uses the column's positive rows. The outer variance retains the design.
- `longitudinal/estimator.py:6452,6871,7078,7166,8163` supplies mass for withheld estimates
  and uses the count in bound diagnostics. Available cluster calculations retain their existing path.
- `longitudinal/sequential.py:1181,2974,3700` filters overlap and declared followers,
  and cancels only certified joint identities for each owner on valid support.
- `validation/longitudinal.py:1009,1126,1161` and `longitudinal/sdr.py:851` restrict summaries.
  In the paired example the spurious binding shares 0.156 and 0.421 both become zero.
- `validation/_sampled_refute.py:384,424,466`, `_planned_refits.py:865`, `refute.py:7030`
  compare retained cells and read saved assignments. `interventions/policy.py:5655` and
  `longitudinal/regimen.py:2090` catch required cells held exclusively at zero weight at fit time.
- `docs/technical-reference/inference.md:59` distinguishes this convention from random survey domains.
  See also the release note at `docs/development/releases.md:9` and sampled refutation guide at
  `docs/user-guide/refutation.md:584`. New library tests use the default every tier, under the CI cap.
- Review overlap with X385, X413 and X438 in `make_estimate`, `ParameterEstimate`,
  `median_estimates`, `_rule_covariance`, `smooth_contrast`, `ratio_contrast`,
  `influence_variance` and `influence_covariance`. No other branch was merged or tested.

## Tests and mutations

`tests/unit/test_positive_observations.py` supplies the focused witnesses.
`evidence/build/mutate.py` replaces live function bodies one at a time and restores each in finally.
All 13 failed under mutation and passed after restoration.

| Test | Mutation caught |
| --- | --- |
| test_centering | Count N in variance or covariance, separately. Both fail. The padded variance is 1/3 instead of 7/15. |
| test_zero_curve | Add 1e−16 to stored entries |
| test_cluster | Remove withheld centring |
| test_identity | Suppress declared cancellation |
| test_moving | Cancel a moving policy |
| test_declared | Read all followers, raising a spurious refusal |
| test_counts | Remove overlap, follower or SDR target filters separately |
| test_required | Skip tuple comparison |
| test_owned_cells | Keep sampled rows of zero weight |
| test_missing_before_sample | Disable the fit check |

The strict-trim test keeps a one-step excess. The sampled tests cover unused and required cells,
inactive branches, ownership and zero-only copies. Seven original focused witnesses failed on BASE.
Shared `test_estimator_invariances.py` replaces predicted padding and X382 corrections with deletion equality,
checks exact zeros and aligned IC/N, and adds clustered and multi-arm pairs.
`test_refute_sampled.py` supplies the result wrapper to the new internal signature.
`test_cluster_centring_sites.py` removes the obsolete exception for two calls now naming mass.
`test_weighted_estimand.py` tightens the oracle comparison.

## Comparisons and studies

`unchanged.py` compared 27 routes with positive weights and without weights. All 54 digests matched
for recorded estimates, supplied intervals, statuses, labels, curves and warnings.
`paths.py` and `panels.py` exercise missingness, clusters, strata, repeats, bootstrap, serialization,
retargeting, bound replay and replicate weights. See the corresponding text outputs.
The static audit found 253 registrations, 4,260 summary rows and 421,129 property rows.
No registered cell identified as reading a changed SE. BRR, JKn and JK1 consume refitted values
and eligibility. Two-phase inference uses the cohort. Joint policies and ratio trim had no common
registration. Sampled refutation uses an unweighted binary treatment. No recorded-before entry.
260 absent property files and indirect calls limit this static assessment.

## Commands and limits


- `bash red.sh` from the workspace root with the evidence script path gave 7 failed, 4 deselected.
- `python mutate.py` gave all restored. `cmp base.txt tmle.txt` exited 0.
- `python studies.py` ended with refits read point and eligibility, no numerical SE. 44.945 seconds.
- `ruff check .` gave All checks passed. `ruff format --check .` gave 4151 files already formatted.
- `mypy` gave Success, no issues found in 418 source files before final count and mass refinements.
- `CLEVERLY_TEST_TIER=static pytest -q -n 0 tests/unit --tb=short` gave 3 failed, 12436 passed, 1 skipped.
  Two ledger failures require the absent continuous-time-longitudinal compressed rows.
  The third was the now removed exception. See the focused rerun below.
- `nearest.sh` gave 44 passed, 1 skipped, 705 deselected. The joint memory module requires torch.
- `python -m tests.docs_impact --worktree` initially reported missing pages. Added weight guidance and
  recorded proposed waivers in docs-waivers.md. Prose reviewed. No final impact rerun or Sphinx build.
- `git diff --check` exited 0. No push. The uninstalled package and lean artifacts limit verification.

The 966-file search exceeded the cutoff. See candidates.txt for all names, nearest.sh and checks.sh
for selections. I did not run the full matrix, every memory guard, all interpreter versions,
all intervention and option combinations or every mutation example in rev 1.
The exact-zero and deletion evidence covers the exercised routes, not an exhaustive proof.
The original terminal loss prevents a reliable total CPU measurement. Combined checks may have
exceeded the approximate local allowance. No study was run.

Final focused rerun of the cluster call inventory and positive observations module gave
13 passed, 2 warnings in 10.34s. The inventory alone on BASE gave 1 passed in 8.75s.

## Addition

The seven-file patch matches the accepted SHA-256. BASE is cfe250ab2956f4543ea64f3a42f9936f85c38519.
The guard check in `estimators/drtmle.py:1314` runs across all repeats before learning.
Counts below are learner starts before refusal. Weight means giving the arm positive weight.
Plain means either TMLE or DR-TMLE with `guard=()`.

| Request | BASE | Rebuild | Verified remedies |
| --- | --- | --- | --- |
| ey0 declared / estimated | 5 / 6 | 0 | Weight, plain |
| One stratum | 9 | 0 | Weight |
| Missing declared / estimated | 9 / 7 | 0 | Weight, plain |
| B versus A with C weightless | 13 | 0 | Weight, delete C, plain |
| Fold declared / estimated | 21 / 26 | 0 | Weight, plain |
| Fold within stratum | 41 | 0 | Weight, plain |
| Bootstrap unused / needed | 5 / 0 | 0 / original refusal | As ey0 / weight |
| Fixed stochastic | CapabilityError at 0 | Unchanged | TMLE |

The late ValueErrors and the flexible missing-outcome ZeroDivisionError now identify the
arm and location. Deletion breaks binary requests or requires redrawing the fixed split.
Complete-data custom regressors may predict empty cells. Unknown ones can still fail late.
The fallback and empty guard are unchanged. The new refusal has a docs and release entry.

`interventions/policy.py:5721` lists up to three missing combinations with component
levels and the first requesting policy, then counts the rest. `longitudinal/regimen.py:1339`
adds time and regimen. Eligibility and DataError are unchanged.

Local BASE psi and plugin SE with no extra rows were 0.5439761775478742 and 0.013544741220313163.
With 80 extra rows they were 0.5439762814906819 and 0.013544743714833761.
The original 480 rows shared one fold. Both density designs used the same 5016 positive rows.
Mean-one normalization scales weights to 480 or 560. Outcome and pseudo regressions see the
extra rows at zero weight. Both score and scale divide by n, which cancels in relative stopping.
The common factor cancels in unpenalized fitting up to rounding. The density designs had
ranks 21/22 and 24/25. Cholesky fell back to L-BFGS, which hit 99 iterations or stopped
at 94 on function reduction with gradients above 1e-11. Maximum coefficient differences
in fit order were 1.39e-17, 1.26e-5, 5.55e-17, 8.84e-8, 1.39e-16 and 1.07e-7.
Raw ratios moved by 7.94e-5. Positive-only 85th percentiles were 1.3964973365 and 1.3964973421.
Trimmed cumulative ratios moved by 1.62e-5 and the time-2 target by 1.10e-7. Each target took
one iteration. Test-only Newton-CG in `test_positive_observations.py:109` kept the objective
and tolerance. Windows was unavailable.

Six guard tests and three label tests failed on BASE. Bypassing preflight broke six and
removing policy names broke two. Both mutations were reversed. All nine earlier digests
matched including labels, statuses, warnings, fit calls and saved retargets.
All 56 successful matrix cases matched, including four extra custom regressions.
Relative differences for psi and SE fell below 2e-13 on Linux with native BLAS and SciPy Haswell.
Ruff passed, format verified 3488 files and mypy passed on 412 source files.
Static ran 31 modules. 1094 passed and two ledger tests lacked longitudinal-rows.csv.gz.
Ten broad scans were excluded. No registered draw or study ran.
Scoped docs impact passed with waivers for unchanged pages. No full docs build ran.
During setup two anonymous clone attempts used the wrong plans repository name and
failed because Git could not prompt for a username. The requested clone then succeeded.
Nearby tests passed 312 with 14 study-related deselections. The patch applies cleanly to BASE.

## Join with main

Branch head d8e3f25c0b holds main 23fa09e1. Three repairs followed the join's test run (306 test files: 23,292 passed):

- `validation/_sampled_refute.py` read `result.repeats`, which shows a point and spread only since X403. With two or
  more splits at a mixed longitudinal node it raised an `AttributeError`. It reads `_repeats` now, with a test that
  failed before (`test_sampled_cells_every_split`).
- **DR-TMLE with a missing treatment and its default target list refused ATT and ATC** instead of leaving them out.
  The fault came with this build, which took the filter out of `_check_drtmle`, and the build's own tests missed it:
  `test_composite_missing_data.py::test_dr_tmle_default_targets_drop_the_unidentified_ones` passes on main and failed here.
  The filter is back (`estimators/drtmle.py:2192`).
- Two tests held the old finite-sample count, which counted rows of weight zero. `test_structural_leverage.py` now asks for
  the same variance with and without such rows. `test_positive_weight_nodes.py` reads 0.031658 where main gives
  0.031651: 466 of its 600 rows have a positive weight.

All other failures of that run come from study files that the checkout leaves out. Static tier: 12,458 passed, with the
15 failures this machine shows on main too.
