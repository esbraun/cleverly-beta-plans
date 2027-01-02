# X436 repair, rev 3

## Open questions

None. The review resolves both questions. Supply centring mass for weighted withheld
longitudinal estimates even when every weight is positive. For separate fits with
different positive counts, retain the stored-length covariance convention. This
does not establish the validity of inference across unrelated fits.

## Scope and decisions

BASE ce32594540c99a11e161130fe237d02cbb90d106. The previous workspace was absent.
Recreated the lean checkouts at the requested commits and used a separate BASE tree.
No push, study run, registered draw, label, threshold, law or partition change.

I used the requirement in 2e74b848, extending its implementation for early point
preflight, ownership, prior plan support, resamples and integer coding.
The proposed set of tuples alone would check some point fits after learning began
and would read assignments outside a fitted longitudinal policy's validation fold.

- Eligible positive rows supply the categories. Demand reads only positive-probability
  branches at eligible positive rows. The public Randomizer already rejects probability
  zero. Internal inactive branches impose no requirement. A dose shift alone preserves
  the categorical cell. This check says nothing about dose support.
- One holder suffices. A combination held only in a different history, stratum or
  training fold remains a conditional overlap question in a pooled fit. A separate
  subset refit checks its own rows. No combination across visits is required.
- At a mixed visit, prior rules and stochastic policies restrict demand by plan support.
  The current visit does not require agreement. Earlier modified treatments follow
  the existing Plan.support convention. The observed holders are all at-risk rows
  with weight. Learned maps are checked once available, on their own validation rows.
  The point vector API already refuses whole-vector FittedPolicy. Point tuned maps
  tune only a dose and categorical maps read natural values.
- A single categorical component uses the same check. Labels absent from the encoded
  component already fail the level map. An all-categorical node already checks
  mappings against its tuple levels.
- The original fit fails before nuisance learning. A lost combination fails a bootstrap
  draw under existing handling. Both examples counted 8 failed draws out of 10.
  A sampled refutation names the lost requested cell before refitting. A retarget
  reuses the accepted assignments. Saved estimates retained their values and counts.

## Changes

Paths below are relative to src/cleverly unless stated otherwise.

- interventions/policy.py:5358,5655–5695,5737 checks the resolved assignments using
  mixed-radix integer codes. A product exceeding int64 uses arbitrary precision.
  estimators/tmle.py:13181 checks the point bootstrap fast path.
- longitudinal/regimen.py:1320,1840 applies the rule to the resolved plan and its owner.
  validation/_sampled_refute.py:418,454 compares distinct codes with the same prior
  support and preserves the first requesting policy and label order.
- longitudinal/estimator.py:7045,7079,7167 uses mass for withheld levels and contrasts.
  inference/influence.py:1407–1440 already restamps shown results, cumulatively
  bounded levels and levels withheld for few deciding units. Those latter two can
  supply a shown contrast. Its component variances are restamped as well.
- validation/nuisance.py:1835,1886 and estimators/ctmle.py:6557 pass the positive
  count to both slope sandwiches and the logistic plugin.
- sensitivity/_tilt_targeting.py:674,768,842 counts the actual rows of each report.
  longitudinal/structural.py:1836–1847,5373,5383 uses the count for the split check
  and its rank scale. inference/_projection_leverage.py:1935 fixes _reported.
- The reader inventory also found targets/builtin.py:954, the reference variance of
  a learned contrast. Its scale must use the same count as the contrast.
  Remaining calls in readers.txt are clustered, unweighted, special variance rules
  or the augmented two-phase cohort. The count of a second pass is not its cohort size.
  inference/results.py:915 documents the mixed-count fallback. No covariance code changed.
- docs/development/releases.md, docs/user-guide/data-design.md and the point,
  longitudinal and scope-and-refusals technical references give the categorical limit.
  The survey citation page from the original review remains unchecked.

## Verification

Scripts and concise outputs are in evidence/repair. Run from the library root with
source and repository on the import path. Use the comparison tree's paths for BASE.

| Witness | Result |
| --- | --- |
| tests/unit/test_required_cells.py:59 | Both ratios at both sites refuse absence and zero-only before a learner. Restoring the exclusion-only condition let learners start at both sites. Removing the weight filter let one start on the padded panel. |
| :70,79,89,106 | One holder fits. The conditional, random, dose, zero branch, eligibility and ownership controls pass. |
| tests/unit/test_positive_observations.py:109 | Review's unequal cluster weights pass. Restoring the old mass fails. |
| :251 | A symmetric padded example repeats the exact public and leverage-adjusted zero-tilt SE. Removing the count fails. |
| tests/unit/test_calibration_slope_rule.py:292,336 | Two assertions used the full stored row count. Both now use the independent kept-row sandwich. Same tolerance, negative control and public finding. The three related BASE cases passed with the old convention. |
| paths.py | Pooled strata, folds, conditional history, learned folds, subset, bootstrap, save, retarget, refutation, missing outcomes, clusters and one-component guards exercised. |
| compare.py | All 54 digests identical, including labels, statuses, warnings and curve bytes. Six shown cluster results including contrast components match. |
| intervals.py | The only moving entry was the unpadded withheld SE, 0.01350962151 to 0.01354474122. Padded SE 0.01354474371, relative difference 1.84e-7. |
| benchmark.py | 200,000 rows, two branches, median of five. BASE 0.8321 s, repair 0.0265 s. |
| audit.py | Static source and registry dependency scan of 253 studies. No new refusal found. |

The audit found 34 test or helper files with direct joint constructors, two study
modules and one notebook. One committed negative fixture already refuses a pair
held at zero weight. No previously successful test, example, notebook or registered
design was found to require an absent cell. The schedules notebook shifts doses.
The vector-mtp and hazard-mtp mixed designs have at most one flag per visit. The
two-flag categorical design takes the existing discrete route. This is a review of
declarations and laws, not empirical enumeration of random realizations.

## Commands and limits

- python red.py on BASE gave four learner starts and two failed numerical tests.
- python mutate.py ended with all restored. python compare.py gave 54 identical digests.
- bash target.sh gave 131 passed, 1 skipped, 1007 deselected. Torch was unavailable.
  A broader run was cut for local cost. nearest.sh records its scope. The two
  calibration failures were repaired and the whole calibration file passed.
  Excluded tests that reconstruct registered draws. No full suite or documentation site build.
- python -m tests.docs_impact --base BASE --worktree with docs-waivers.md gave PASS.
  Ran tests.prose on each changed page. git diff --check was clean.
- ruff check . gave All checks passed. ruff format --check . gave 4152 files
  already formatted. mypy src found no issues in 412 source files.
- CLEVERLY_TEST_TIER=static pytest -q -n 0 tests/unit --tb=short --disable-warnings
  gave 2 failed, 12439 passed, 1 skipped. Both ledger tests raise FileNotFoundError
  for continuous_time_longitudinal/longitudinal-rows.csv.gz, absent on both lean
  trees. The same failures are in evidence/build/static.txt. No artifact fetched.
- The workspace did not retain the previous shell. The original version of this
  report is in the plans BASE. Aggregate CPU time across overlapping checks was
  not metered and may have exceeded the approximate 20-minute allowance.
