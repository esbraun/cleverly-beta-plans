# X443 build

## Open questions

None on the reviewed arithmetic or support rule. A preliminary contrast without a level
record can still emit NumPy's invalid-division warning at extreme spacings. The new tests
allow that operation and inspect the final estimates. Production warning handling is unchanged.

## Scope and anchors

BASE 2552e5e6c41b06dd810a35ddacf531b16e57d3c0. The plan already existed.
The build revision records all three review decisions. No split, threshold, support,
caution, stored field, fit, matcher or veto change.

From the plan anchor e9dd2343, X399 and X420 touched both inference files,
X403 touched results and X420 touched the test file. X438 supplies signed
ordering. No conflicting rule found in the current functions. The partial clone
lacked the original source blobs, so file history and direct inspection at BASE
establish the overlap, without a historical function diff. See evidence/build/anchors.txt.
At BASE the level resolution, bound and two readers are at influence.py:3220,
3389, 3438 and 3446. The signed lookup is at results.py:1532,1582.
X403's public repeated splits omit the replay recipe. Replay uses the retained draws.

## Change and tests

- src/cleverly/inference/influence.py:3427–3435 scales only the local curve
  for a level loss with components, spacing strictly between zero and one and
  normal variance. The row mask precedes the exact binary shift. The cubic and
  fourth-order ratios cancel the shift, including under fold centring.
- tests/unit/test_level_bound.py:619–656 adds a signed comparison with the
  unit risk difference. BASE gave infinite degrees of freedom at 1e-90 and
  invalid division at 1e-150. Removing the shift failed both cases, including
  loss of restoration at 1e-150. The restored build passed both. It compares
  the point, standard error, allowance, acceleration, degrees of freedom and
  both limits at rtol 2e-12, atol 1e-14. The unit allowance is 5.9642242e-5
  to the stated precision. Both time directions, both risk orders, reload,
  reversed mapping and bound replay are covered.
- tests/unit/test_level_bound.py:659–666 checks withholding at 1e-160.
  Dropping just the variance guard exposed an interval. Restoring it passed.
  No existing assertion or fixture changed. The 53 selected controls passed,
  including disagreement, lost records, separation, diagnostic and hazard cases.
- docs/technical-reference/inference.md:449–454 advises subtracting original
  risks and describes identity copies, conflicting mappings, near subtraction
  and nonlinear functions. The next-release paragraph at docs/development/releases.md:67
  includes the fix under step 7. No roadmap, new tier, area or CI allowance.
- At X413 integration check the same inference paragraph and release paragraph,
  the stored and derived pair support in results.py:1532–1660 and the level
  resolution in influence.py:3220. Inherit thin_data/few_events and heavy_tail
  once per finding. X413 is outside this BASE.

## Exact comparisons and options

Two pairs of output files matched byte for byte. The record digests include
raw float bytes for curves, moments and available inference, support, statuses
and bootstrap representation. Ordered warning categories and messages are hashed.
The 554 time and hazard records cover 1/3, 0.1, 0.5, 1/365, 1e-6, 0.7,
1, 2, 30, 365, the withheld 1e-160 case and hazard shares 0.3 and 0.5.
Another 352 point records include unchanged ordinary differences, no-level,
clustered and repeated controls. These are fixture comparisons, not a census.

Positive and zero weights, reversed rows, strata, missing outcomes and five
folds retained unit limits when eligible. Clusters and pooled repeats stayed
withheld. The point checks include reload and retargeting each split. Nine
point bootstrap configurations had zero failed draws. The panel checks include
both signs, saved fits, replay and bootstrap limits at 1e-90 and 1e-150.
Longitudinal repeats refuse bootstrap, so the three repeats were replayed
without bootstrap. Strata apply to the point route.

No registered cell identified as moving under plan §5. No new pairing,
statistic or default. No census rerun, screen, study, registered draw or runner brief.

## Commands and limits

From the library root, E denotes the row's evidence/build directory.
The scripts, raw comparisons, sanitized test logs and file lists are there.

- Both filtered clones and their lean checkouts succeeded. HEADs verified at
  2552e5e6c and f50e3e8c2. The comparison worktree is detached at BASE.
- `uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project`
  ended with `+ wcwidth==0.9.4`. Both imports resolved to each tree's own source.
  The locked docs extra supplied the missing myst_nb extension. No library install.
- `python -m pytest -q tests/unit/test_level_bound.py -k tiny_spacing` before
  implementation ended with 2 failed, 79 deselected. `python E/mutate.py`
  gave 2 failed, 1 failed, then 3 passed. The focused command in commands.sh
  gave 53 passed, 272 deselected.
- `bash E/both.sh E compare` and the same with `unchanged` gave empty diffs.
  `options.py`, `bootstrap.py` and `panel.py` completed with assertions intact.
- `python -m tests.docs_impact --worktree --body-file E/body.md` ended PASS.
  Both prose scans found nothing on the added lines. Existing module tier
  `every` stays within the 1,500-second group budget.
- `ruff check . --exclude tests/canonical` ended All checks passed!
  `ruff format --check . --exclude tests/canonical` gave 3491 files already formatted.
  `mypy` found no issues in 418 source files. `git diff --check` was silent.
- `CLEVERLY_TEST_TIER=static python -m pytest -q -n 0 --dist loadgroup --disable-warnings tests/unit`
  gave 12,477 passed, 1 skipped and 2 failed. Both failures repeated on BASE.
  The two continuous-time-longitudinal ledger cases need longitudinal-rows.csv.gz,
  absent by design. The lean checkout cannot measure excluded files.
- The search in selection.py found 591 modules. selected.txt names 16 nearby
  modules, including both callers' moment tests and point, baseline and longitudinal
  memory guards. deferred.txt names the other 575. Static includes the reviewed
  site lists. The registered draw in test_constant_level.py:2153 excludes
  test_level_pair_whole_family from this run. No full-suite or study verdict.
- `bash E/routes.sh E/selected.txt` gave 1,278 passed, 1 skipped, 1 deselected,
  591 warnings in 710.71 seconds. The joint longitudinal memory module needs optional
  Torch. No route failures to rerun.
- Used the locked Sphinx API instead of installing the project with nox. No
  external inventories were fetched. `python E/docs.py OUTPUT` rendered HTML
  and ended Sphinx status 1. BASE reference resolution with the dummy builder
  gave the identical 623 sorted docstring warnings. Neither edited page was
  named. The online warning-free gate remains unverified.
- Up to three checks ran concurrently. Test workers were disabled. Helper
  processes also appeared, so a strict three-process total was not maintained.
