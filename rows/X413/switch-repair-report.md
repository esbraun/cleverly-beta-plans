# X413 switch repair

## Open questions and limits

No unresolved decision on a gate, count or label. No study, registered draw or registered cell change.
The lean checkout lacks continuous_time_longitudinal/longitudinal-rows.csv.gz. Two static
ledger checks need it. The full suite, docs site build and notebook execution remain unchecked.

## Scope and departures

The switch review is already at b37aa71d1. X385 and X416 were merged before that review.
The initial sweep reproduced 253 kinds, 21 refusals, 59 kinds with internal names and a
142-line maximum. No subsequent merged row moved those anchors.
I used the repair order and left the X385 decision and internal support calculation unchanged.
The route search returned 434 files. I selected nearby checks, listed below. The full list
is in evidence/switch-repair/candidates.txt. The shell recorded about 28 CPU minutes overall, exceeding 20 minutes in aggregate.
No individual check approached 20 CPU minutes.
I inspected examples and grouped patterns across the dumps. I did not read every line of
both dumps individually. The option checks are targeted, not a complete cross-product.
The heading requested by the review introduces the study discussion. A short subsection
for older reports retains the heading anchor used by a protected evidence page.

## Changes

Paths in this section are relative to src/cleverly unless stated otherwise.

- _cautions.py:317,371,552,569,614,632,675 names levels, describes measurements, exports
  non_events and level_outcome, checks pairs, distinguishes duplicate names, groups the
  worst readings, skips withheld rows and refers to inherited findings.
- estimators/tmle.py:14618, estimators/iptw.py:2220, estimators/atmle_result.py:1252,
  estimators/mediation.py:1634, effect_curves.py:3004 and longitudinal/estimator.py:18466
  use treatment or plan labels. inference/_readings.py:137 adds the visit.
- plotting/_forest.py:478, plotting/_curves.py:146,2003, msm.py:2533 and
  longitudinal/structural.py:5308 carry row, predictor and model-check findings.
  plotting/_sensitivity.py:287 keeps the direction on a truncation plot.
- survival/longitudinal_result.py:1124 counts events of the cause by the target time
  for the under-ten caution. The study range still feeds the original inner label.
- sensitivity/marginal.py:553 gives the reason for refusing a bound. sensitivity/evalue.py:549
  and inference/sparse.py:437 correct wording. _summary/_effect_curve.py:416 removes the
  empty list. estimators/_dose_response_summary.py:97 and plotting/_curves.py:2100
  remove repeated window notes.
- estimators/_point_summary.py:529,641, exposure_ranking.py:1077, longitudinal/_summary.py:1025
  and _summary/_continuous_survival.py:78 refer to shared findings.
- docs/user-guide/reading-output.md:255, docs/user-guide/results-assessment.md:90,
  docs/technical-reference/continuous-time-longitudinal.md:255, continuous-time-survival.md:313,
  evidence.md:639, validation-methods.md:89 and inference.md:2304 explain the counts and fields.
  docs/development/example-notebooks.md:468 and releases.md:15 cover exports.
  No matching change was found in README.md or the writing rules. No prose cell in the
  28 notebooks quoted changed output. notebooks.txt lists the nearby matches.

## Regressions and mutations

All four review cases failed on BASE. Each in-memory mutation failed its test,
then the restored function passed. See mutations.py and mutations.txt.

| tests/unit/test_caution_display.py | Fault |
| --- | --- |
| 32 named levels | use the code for the label |
| 44 equal forest rows | convert pairs to a dictionary |
| 53 truncation direction | always export non_events as false |
| 66 sweep | show findings on a withheld estimate |
| 90 grouped measurements | choose the opposite extreme |

Shared tests changed to follow public names and the single dose note in test_cautions.py:190,
258,1148,1447,1477,1532,1817,2113 and test_dose_response_intervals.py:356,367.
test_continuous_longitudinal.py:353 adds a count check beside the existing support check.
No numerical, refusal or interval check was removed. tests/docs_map.py:374 maps the new
test. It uses the default library tier. No tier or budget increase was needed.

## Comparison and commands

Evidence is in evidence/switch-repair. Run instructions are in its README.
- dump.py and stat.py over four shards, then blocks.py. The longest block went from 142
  to 23 lines, the median from 5 to 4. No matches remained for the review's internal
  names or repeated blocks. The exports retained findings on 39 withheld estimates.
  before.blocks.txt and after.blocks.txt hold the blocks. The longest files hold the top ten.
- num.py over two shards per checkout and audit.py gave 813 entries on both, zero
  differences, including estimates, intervals, errors, p-values, statuses, labels, bands,
  bootstrap results and influence-curve hashes. All 21 refusals matched. Captured warnings
  matched except for the requested sparse.py wording on categorical_mtp.
- pytest -q tests/unit/test_caution*.py initially gave 25 failed, 362 passed. This ran
  across edits. All failed nodes plus selected label, dose and event cases passed on retry,
  31 passed. The initial run included split, bootstrap, saved fit, refit and retarget checks
  across strata, weights, clusters, missing outcomes and multiple arms in test_cautions.py.
- CLEVERLY_TEST_TIER=static pytest -q tests/unit gave 6 failed, 12484 passed, 1 skipped.
  Four links were checked against the heading index from before the docs edits.
  The other two failures read the absent study file named above.
- pytest with cacheck on the complete link module, level-mean plots, the structural
  check, point and structural memory guards, grouped readings and the vector route gave
  8918 passed, 1 warning. This includes all four links above. The plugin recorded
  only the deliberately invalid object in the refusal test.
- A projection term and a vector treatment initially reached a scalar arm lookup.
  Both paths were repaired. The four refreshed dumps are listed in refresh.py.
  Mypy found two missed plot calls in plotting/_continuous_curve.py:429,436.
  Both now pass the displayed estimates to the band printer.
- pytest on the continuous-time bootstrap band plot and the new tests except the
  sweep gave 7 passed, 253 deselected. The final sweep check used audit.py over the
  actual fits. The entire parameterized module was not run again in one invocation.
- The numerical comparison preceded only type annotations and the final plot caller fix.
  I did not run the full interpreter matrix, the prose tool or a separate BASE run of
  missing-artifact tests. I did not separately verify every restored-level label,
  replay, warning surface or policy composition.
- mypy succeeded on 422 source files. Ruff check passed for src, tests/unit,
  scripts and tests/docs_map.py. Ruff format --check reported 45 files already
  formatted. The final git diff --check was clean.
