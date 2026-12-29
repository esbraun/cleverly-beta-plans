# Batch M build on ecfaa552

The six patches in `tmp/rows` apply in the order below. X373 became a separate row after
review. No study, seed, threshold, support rule or public option changed.

## Evidence and controls

The unchanged worktree ran with its own `src` and root first on the import path. Each
comparison checked the imported path. Separate runs wrote the names and binary64 bytes
for the same inputs and seeds. The checks compare the reported estimate, standard
error and two interval endpoints, using the retained plug-in values for a diagnostic.
The measurements below also compare the bootstrap draws. Temporary source mutations
ran against the named tests and were removed after each run.

### X367

Dose balance reads the stored held-out maps through the calibration reader. Each
branch contributes its probability times the function at its assigned treatment.
A single branch keeps the original calculation. Categorical visits supply mapped arm
masses to calibration and no dose row. The other validation resolutions found were the
fallback for absent recipes and the plasmode's new simulated histories.

Both estimators matched the baseline in 46 fit records. The old reader refused those
fitted declarations. The tests cover exhausted fitting callbacks, equal and unequal
probabilities, a zero branch, deterministic shifts, rowwise linear and squared functions,
a default transformed column, aggregate moments and the three mapped arm masses.
Taking just the first branch broke the equal-probability dose law. Reversing the
probability rows broke its unequal-fold case. Ignoring the weights also failed.

### X370

A blocking reason supersedes the descriptive categorical-map reason, including at either
missing matrix. The mixed reason now requires emitted categorical cells. The classifier
uses the density-ratio reason. The categorical control has no groups under identity and
nonzero moments under a map to zero. Both missing-matrix branches were exercised by
substituting an empty second score matrix, including a stand-in tilt at that visit.

All 32 estimate records matched across eight cases, one and four folds, LTMLE and SDR.
The public checks cover learners, nuisance diagnostics and the combined report.
Keeping the first reason or skipping the dose reached the forbidden cumulative builder
on the map-then-dose test. Omitting every modified plan lost the nonzero categorical
witness. The redraw and family rules are unchanged.

### X375

The declaration pass checks each regimen's target, outcome use and one-fold restriction
before inspecting validation mass. The point path checks every target too. A fold-average
parameter requires positive mass on every validation fold of the realized split. The
error identifies the zero-based indices and suggests fewer folds or removing zero-weight
units. Nominal replicate counts and population means keep their former treatment.

Preview and fit cover both fitted maps and tuned caps on all three estimators, a clustered
split, a later affected regimen and both declaration conflicts. Eight records from fitted
maps and zero-mass population controls and four from the unequal-fold history test
matched the unchanged results. Using training mass or global mass failed the fitted-policy
preview. Disabling the preview check failed the longitudinal preview. Ignoring caps
failed its cap case. Checking all targets failed the population preview. Weighting
population folds equally failed the added unseen-history control.

### X376

The per-arm outcome-adaptive fit and preview now raise the listing's sample refusal.
A training complement alone still raises plain `ValueError` with its split remedy.
Cross-fitting with missing treatments retains its earlier refusal. Reverting the sample
type failed the coincident-missingness test. Treating a training split as a sample
failure broke the lone-nonrespondent test. The admitted two-fold control used split
seed 41 and fit seed 0. Its ATE and both arm means, diagnostic standard errors and
diagnostic interval limits were byte-identical.

### X371

The bootstrap result retains five flags per name from finished summaries. Restricted
means and differences extend the mapping with their own summaries. Continuous survival
uses the existing unstable decision even for empty draws. Recomputing an interval never
copies support between methods.

The paired percentile and BCa examples retained the original standard errors, limits,
one-sided endpoints and draws. The restricted calculations also matched each reader's
own baseline. The two readers can differ by a last bit because the stored draws use a
separate matrix product. Tests check flags after serialization, a boundary node, a cluster
floor and survival failures of 1, 2 and 100 out of 100. Removing storage, sharing one
name's flags and bypassing the early return each failed the two-name test. Dropping the
restricted extension failed the restricted round trip. Clearing the unstable withholding
flag failed the survival failure-share test.

### X358

Both working-model forecasts add the retained parent design, records, arrays and
generated key sizes once before the existing margin. Concurrent refit workspace is
unchanged. Point preview reports the forecast even below budget. Longitudinal preview
and both fits enforce it. Both tests check the increase over ten additional replicates
after worker saturation for one and two jobs and two and eight coefficients. They
compare equal-width models with a 4,096-character name extension and check the forecast
and one byte below it before a learner runs.

Removing the records, charging at most two active jobs and charging only the arrays each
failed both growth tests. Omitting the key sizes failed the name-length comparison on
each route. Ordinary and projection bootstrap record allowances remain outside this
repair. The blip and structural routes do not accept the full-refit option.

The 48-row fits used the plan's data, dummy learners, one job, no band, one fold,
seed 0 and a 32 GiB budget. Each ran warm without bootstrap, then under tracemalloc
from fit entry. All entries below are bytes. The long case extends one term by 4,096
ASCII characters and keeps two coefficients.

| Route | Refits | Names | Original forecast | Original peak | New forecast | New peak |
| --- | ---: | --- | ---: | ---: | ---: | ---: |
| Point | 2,500 | short | 21,773 | 3,545,974 | 5,988,773 | 3,547,578 |
| Longitudinal | 2,500 | short | 1,000,896 | 4,010,276 | 7,032,021 | 4,007,173 |
| Point | 500 | long | 21,773 | 2,804,984 | 3,979,973 | 2,807,633 |
| Longitudinal | 500 | long | 1,000,896 | 3,102,568 | 4,971,921 | 3,098,453 |

The estimates, plug-in standard errors and endpoints, bootstrap standard errors and
endpoints and every retained draw matched byte for byte. The peaks measure traced
allocations above entry, not process RSS or a guarantee for arbitrary learners.

## Integration and limits

The profiler in `test_planned_fits_parity.py` found one necessary list change beyond
the plan. Its three longitudinal cases passed on base and reported one stale entry
after X375. The only direct refusal in `_resolve_tuned_plan` had moved into the shared
declaration pass, so the preview no longer defers that check. X375 removes that
function from both the emitted list and its pinned expectation. The profiler, exact
set comparisons and mutation gates are intact. All three cases passed on rerun.
This adds a second, separate edit to `longitudinal/estimator.py` before X371.

Additional paired runs on 20 ordinary control fits compared the balance columns and
ratios, calibration family sizes and full member records. The three survival failure
counts also matched on status and numerical output. The learner regression test
requests calibration directly to avoid unrelated refits. The initial run also exercised
the default learner call on the failing order.

The 27 planned interval and related modules gave 3,571 passes and one failure.
`TestTheReplicates.test_the_fit_matches_a_committed_canonical_row` in
`test_ltmle_bootstrap.py` failed identically on base because
`tests/canonical/ltmle/replicates.parquet` is absent. The five additional memory
modules gave 366 passes and two existing platform skips for sysconf and malloc_trim.

The documentation impact scan used the two local source trees and patch paths.
The pages changed cover balance, cumulative calibration, weightless folds, missingness,
stored intervals and memory. The other routed pages describe general estimator choice,
cross-fitting, study questions, learner setup, refutation or plotting and did not need
a new rule. No waiver was added. Prose reports were reviewed. Sphinx ran with
`-W --keep-going` on scratch copies with external inventories disabled to stay offline.
Both builds failed with the same 623 external-reference warnings after normalizing
checkout paths and line numbers. No online build or inventory lookup was attempted.

The fitted-policy, tuning, C-TMLE, capability and assessment groups produced 6,924
passes and nine missing-file failures. Each failed identically on the unchanged tree.
One needs `inverse_weight_calibration_longitudinal/property-replicates.parquet`,
seven need `learner_assessment_dose/property-replicates.parquet` and one needs
`learner_assessment_dose/supplement/readings.parquet`, all under `tests/canonical`.
The memory, preview and reviewed-list group had 2,031 passes plus the three corrected
cases above. The extra caller selection used source references and local helper calls
in unit and end-to-end tests. It gave 1,371 passes plus seven fixture setup errors
because the argument file and temporary directory had the same name. Giving the
directory a separate path cleared all seven on rerun. These are run counts, with
overlap between groups. No test was disabled.

The paired comparisons cover the named controls, not every possible fit or platform.
No study was rerun, no unavailable canonical data was fetched and the full fast suite
was not run. The memory measurements cover serial fits. Parallel checks exercise
the forecasts after worker saturation. The ordered patch replay used the unchanged
files as input, checked hunk context and compared the resulting contents with the
working tree for all 42 changed paths.

## Repository checks

The static tier on each tree gave 11,868 passes, one existing lean-checkout skip and
the same 15 failed node IDs. Thirteen are the WSL bash stub in `test_ci_scope_sites.py`
and two are missing continuous-time longitudinal rows in `test_red_cell_ledger.py`.
No repair to either was attempted. Ruff reported one long line in the new point-memory
docstring. Wrapping it cleared `ruff check .`. `ruff format --check .` passed for
3,981 files.

The configured full mypy check stopped inside mypy 1.19.1 at
`validation/_density_checks.py:1096`, an unchanged NumPy tuple assignment.
Both trees produced the same assertion traceback with fresh caches. The full check
also stopped there using the editable installation alone and an explicit file list.
The checks confined to the 14 changed source modules passed before and after integration. No ignore,
dependency change or edit to the unrelated assignment was made.

The plans checker reported zero errors and five warnings for unavailable archive
commits in `archive/INDEX.md`. No commit or push was made.
