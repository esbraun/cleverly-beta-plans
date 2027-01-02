# X422 build report

## Open questions

None. X429 owns the inner solver's absolute tolerance.

## Decision and scope

Rev 2 applies all four independent review points. In 12 designs with up to 500
pairs each, neither method consistently won on error. Centring took more rounds
and showed more bias under weak overlap with fitted probabilities. Scaling the
direction cleared the ordinary misses caused by the inner tolerance. These are
review findings, not a new run. See plan.md §§5,7 and comparison.md.

The only intervening row was X415 (448c5bcc1 and d03e08fc9). It added the
shared test and contributor guidance. No implementation or study anchor moved.
No departure from the amended plan. No library code, support, threshold,
warning, default, interval or refusal changed. No registered cell moves in
adaptive_iptw, adaptive_iptw_pairing, adaptive_iptw_regime_missing_crossfit
or adaptive_iptw_repeats. No study, smoke run, calibration or runner is due.

## Changes

- docs/technical-reference/adaptive-iptw.md:100 explains the single score,
  gives the converged +7 example and observed size (usually about 0.05 SE,
  reaching about a third in small samples), and gives the conditional one-step remedy.
- docs/development/releases.md:27 links the guidance under Next release.
- tests/unit/test_estimator_invariances.py:78,308,362,496,1097,1132 replaces
  only the targeted Y expected failure and drift signature with an omission reason.
  The single score does not enforce equal arm masses. A required one-step
  case checks 4Y + 7 with the existing inverse map. The targeted 4Y control,
  tolerances and unrelated expected failures remain. No new module or budget change.

## Witnesses and mutations

- BASE with --runxfail failed on targeted iptw-Y. The mapped ATE drift
  was +0.0003131353. No estimator repair or new red one-step behavior was expected.
- The declared 600-person public fits solved in 7 and 6 rounds. Adding 7 moved
  1.1533 [0.8333, 1.4718] to 1.1434 [0.8170, 1.4663]. All six numbers
  passed the 0.0001 check. Subtracting the sample mean before fitting gave
  1.13316 and failed the witness. Removing centring restored the pass.
- Switching the one-step case to targeted failed on the mapped estimates.
  Restoring one_step gave 8 focused passes including coverage and 4Y.
  The unchanged exact suite contains first-step, nonzero remainder and sign checks.

## Bit comparison

The complete source trees matched byte for byte. compare.py also matched all
20 fit records across the two pins, including hexadecimal points, available SEs
and limits, labels, statuses, stops and captured warnings. Each saved point
round-tripped. Cases include both forms and mechanism sources, +7, row reversal,
zero weights, repeated folds, clusters, constant arms and 4Y. The common SHA-256
was 9c6ec371490c7d5058c83cc59797132c578547eeb8cb147668a48659213c640a.
Other routes rely on source identity. No new first-fit or replay path exists.
Bootstrap remains refused.

## Commands and last lines

Commands use the locked Python 3.13 environment with checkout imports.
Reproduction scripts and outputs are in evidence/build. The search covered 81
unit modules. search.txt lists the hits, core.sh and design.sh give the main
selection, and related.py selects related nodes. The first 14 related passes
are in partial.txt.

- git clone --filter=blob:none --no-checkout for both repositories and lean
  checkouts succeeded. Library and comparison imports resolved to their own src.
- uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project
  ended with wcwidth 0.9.4. Adding the locked docs extra ended with zipp 4.1.2.
- pytest --runxfail on the original iptw-Y ended with 1 failed as expected.
  probes/public.py ended with cap 1000 and ConvergenceWarning on the separate
  small centred example. The two origin fits had no warnings.
- bash mutations.sh ended with 8 passed, 131 deselected. cmp returned 0.
- tests.prose on both pages returned 0. Its paragraph finding and listed long
  sentences predate the note. tests.docs_impact --worktree --base d03e08fc9
  with a draft body returned PASS.
- ruff check . returned All checks passed! ruff format --check . reported
  4146 files already formatted. mypy found no issues in 418 source files.
- CLEVERLY_TEST_TIER=static python -m pytest -q tests/unit ended with
  2 failed, 12414 passed, 1 skipped. Both red_cell_ledger failures reproduced
  on BASE because longitudinal-rows.csv.gz is absent. The skip measures
  checkout size and needs the missing files.
- bash design.sh ended with 14 failed, 111 passed, 24 deselected. All 14
  need omitted property or sizing Parquet files, absent in both trees.
  No data fetched. The exclusions avoid study draws, seed checks and simulation.
- Offline Sphinx with warnings as errors reported 626 warnings. All point
  to six external references in unchanged or shared API sources (verify.txt).
  No external inventories were fetched. The focused rebuild of both pages and
  their indexes ended with build succeeded. The rendered formula, example,
  option and release link checked out.
- bash core.sh ended with 1069 passed, 4 xfailed, 11 warnings. The four
  expected failures belong to X410, X421 and X423. This includes the full
  shared battery, AdaptiveIPTW implementation files, and point and baseline
  memory guards. The longest test took 102.76 seconds.
- bash docs.sh ended with 78 passed, 318 deselected. The reference page
  runtime case also passed. No unrelated package doctest sweep.
- Related checks yielded 198 distinct passes including the default
  missing-outcome fit. The first selection stopped at the band harness
  after 14 passes. It needs an absent file before it can draw. The resumed
  run stopped after 101 passes when it reached work already covered in a
  separate run of 89 passes (six overlaps). The scripts split the selections
  for replay. No registered draw or study ran.
- git diff --check produced no output. The patch contains three files.

## Limits and execution notes

Only the changed paths and their relevant cases were checked outside the
static tier. The remaining study harnesses and evidence modules in search.txt
were out of scope or require excluded data or draws. No full suite, registered
rerun or online site build. The offline build used the locked docs extra and
Sphinx directly with external inventories disabled. The full build was not
repeated on BASE. The warning inputs were compared against BASE instead.

The combined core command took 28m53s across independent unit checks.
The offline site build ran just over 20 minutes. An existing two-job test
briefly put concurrent work over the three-process limit. I monitored its
workers and limited subsequent runs. These are execution departures.
