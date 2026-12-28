# Batch I | Reports, forests and quickstart

Stage 1 on `codex/batch-i` at `6c3037aebf37`, 2026-12-27. Paths below are in cleverly-tmle,
with Python modules relative to `src/cleverly`. Keep separate row commits. No statistical
change, study run, artifact edit or manifest correction is needed. Stop if a fix would move
any estimate, SE, interval, p-value, support label or refusal. Check rendered facts against
their sources, without wording snapshots. Build the generated API from docstrings with
warnings as errors and check edited pages with `tests.prose` and `tests.docs_impact`.

## X198 | Already repaired on the cited pages

`9b36d565e08` updated both examples. Running the README's seed 7, n = 2,000 linear fit
gave 1.51286512 and [1.42186332, 1.60389410]. The README prose and both tables
(README and `docs/user-guide/reading-output.md`) agree at their precision, including
1.513 [1.422, 1.604]. The reading guide and `docs/getting-started/quickstart.md`
round the limits to 1.42 and 1.60. X188 is closed. No public edit or new test.
The two repr examples in `estimators/_point_summary.point_repr` and
`inference/_summaries.estimate_repr` also quote this seeded fit. Per the build brief,
change only their upper limits from 1.603 to 1.604.
Checked on 2026-12-28: the example run from a built wheel gives 1.513 [1.422, 1.604].

## X257 | Already repaired in the same quickstart change

The details table now quotes 94.94% on a bounded varying-effect law and explicitly excludes
coverage for the example's unbounded score. It no longer calls this symmetric normal coverage.
In `tests/canonical/tmle3/replicates.parquet` filter implementation `cleverly`, scenario
`continuous`, estimand `ate`. The 1,600 keys are exactly replicates 0 through 1599, n = 1,000,
identity scale, estimate equal to inference estimate. Inclusive stored bounds match every
`covered` flag, 1,519 hits (94.9375%). Flipping one flag in memory gives exactly one mismatch.
Using estimate ± NormalDist().inv_cdf(.975) × std_error gives 1,518 (94.875%).
Only 706 drops out (truth .168057, stored lower .167924, normal lower .168081).
Retain this flipped-flag check in the review reproduction. The old 1,517 fails both counts.
`summary.csv`, `performance-tests.csv` (.949375, pass) and the generated
`canonical-point-treatment-tmle.md` (.9494) agree. No edit, hand-count test or verdict change.

## X245 | Confirmed, automatic method prefixes

With `make_longitudinal(n=300, seed=0)`, always vs never, GLM sequential fits and 20
g-formula draws, summary titles give g-computation, IPW and parametric g-formula.
`forest(*fits)` prefixes all three contrasts (.31616, .31173, .31244) and six means
with TMLE. Explicit G/I/P works on both panels. In `plotting/_forest.py::_method`
use `longitudinal/_summary.method_key` and vocabulary `LONGITUDINAL_SHORT_NAMES`
for LongitudinalResult, point short names for point fits. Fall back to the corresponding
plain name then the actual key, bypassing the default-to-TMLE helpers. Update the
`forest` labels docstring. Leave single fits, mappings, explicit labels and summaries alone.

In `tests/unit/test_plotting_core.py` match all nine ticks by panel and position to their
source methods, points, bounds and warning notes (automatic prefixes fail now). Include
repeated estimand names, a mixed TMLE comparison, an unmapped key and explicit labels.
Share the artist checks with X267, keeping row expansion and axis text separate.

## X267 | Confirmed, automatic quantity label

Seed 47610, 1,200 rows, three folds, CounterfactualMean, live and after parent save/load.
The guide's log-transformed quotient and built-in ratio both show 1.541 [1.305, 1.818].
Only the latter says Ratio (log scale). The former says Difference like the subtraction
.155 [.098, .212]. With `include_null=True` their references are absent, 1 and 0 respectively.

Distinguish omitted scale from an explicit difference at `contrast` entry. Use an internal
default marker normalized to the existing difference scale before computation. Carry a
display-only flag on `inference/influence.ParameterEstimate` through
`inference/results.smooth_contrast`, replacements and repeated draws. Keep it out of
`to_dict`, frames and inference. Keep the displayed default readable as `'difference'`.
Exclude the hint from comparison, hashing, repr and assessment cache keys. A pickled
estimate records it only when it is set, so a saved custom contrast keeps its label and a
fit saves as before. Forward omission through `estimators/base.py`,
`mediation.py`, `atmle_result.py`, longitudinal `estimator.py`, `blip.py`, `structural.py`
and survival `result.py` and `longitudinal_result.py` custom paths. Preserve explicit scales,
built-in effects and differences with recorded components. Never infer meaning from a name,
a log transform or a matching point value.

In `plotting/_forest.py` pass this bit through `_row` to `_panel` and `_axis_label`.
Use “Contrast” for an unknown quantity, including a shared axis with a custom row.
Keep caller overrides, panel grouping, numeric annotations, transforms and null logic.
Explain in `forest`, `docs/api/plotting.md` and `docs/user-guide/plots.md`, pointing to `ratio()` for ratio semantics.
Extend the X245 tests with the three live/restored controls above (neutral axis fails now),
an untransformed unknown, explicit difference and ratio, mixed rows, custom name and
xlabel, and a withheld greedy fit. Compare annotations and references to each source,
including the absence of a bar and limits when withheld.

## X246 | Confirmed, one-step Settings

Seed 0, 600 binary observations, logistic treatment and linear reduced regression, seven
rounds. Targeted (ey1, ey0, ATE) = (.595483, .541897, .053587), one-step =
(.595446, .541757, .053689). Both full adjustment records credit the last round.
`estimators/iptw.py::_ht_terms` and `_owner_values` use the initial propensity and initial
reduced regression for the one-step correction. The targeted mean uses the last tilt.

In `estimators/_method_summary.py::iptw_summary` branch Settings on `fit.form`, retaining
the initial weighted mean explanation. Share form text with `_iptw_facts` via
`_summary/vocabulary.py` for consistent full result and record reports. Follow
`docs/technical-reference/adaptive-iptw.md` steps 2 and 5. The settings guide already
distinguishes forms. In `tests/unit/test_adaptive_iptw_api.py` extend the form check with
this separating case. Check the mechanism attributed in rendered Settings (one-step
fails), both unrounded record pairs, selected arms and subtraction, diagnostics, main
and record tables, text/HTML and restored reports. Preserve rounds, stop and cap warnings,
draw caveats and `estimated_mechanism_plugin` withholding of CI and p-value.

## X268 | Partly repaired, comparison still incomplete

`docs/technical-reference/inference.md` now requires a common positive null.
`inference/results.py::smooth_contrast` still promises equal p-values unconditionally.
Specify in both the same positive quotient x/y, analytic gradient (1/y, −x/y²),
log slope 1/h and same null on the original scale. Show both `scale="ratio"` and
`transform=Transform.log()` with `wald_test(null=1)`. Put the executable comparison in the existing
`docs/user-guide/inference.md` example, which supplies the two risks, and link it from
the technical reference. On X267's fit these two custom calls agree at 1 (7.09188e-7) and 1.2
(.00335561). Implicit zero for the transformed call raises ValueError and exports NaN.
Run the worked comparison as a documentation check (the unqualified default comparison
fails today). Extend `test_contrast_conveniences.py::TestTransforms` to the second null,
retaining SE, interval, refusal and unavailable `p_value` checks. No test of prose or
change to derivatives, defaults, tests of hypotheses or tables.

## X281 | Already repaired by 1c7874c71e8

`sensitivity/missingness.py::missingness_tilt` now distinguishes the original fit at zero,
re-targeted intervals with their own SE and the diagnostic plug-in fallback. It separately
explains when an interval reads descriptive. The module, `assessment.py::missingness`
facade link, autosummary sources `docs/api/{sensitivity-validation.md,object-index.rst}`,
sensitivity guide and validation-methods reference agree. On X282's hospital fit,
2 vs 1 at zero gives .080057 (SE .023473), at +.7 gives .111748 (SE .023180,
CI [.065529, .157968]), descriptive. Free function and facade agree. The regime control
in `test_missingness_tilt_targeted.py` gives only a diagnostic off zero (rule at 1,
plugin SE .031266, CI fields empty). No separate edit or CDR-001 change.

## X282 | Confirmed, missing interval interpretation in exports

Weighted clustered hospital example, seed 48001, 3,600 rows, reference 1. Prime 0 vs 1,
then request 2 vs 1 at gamma 0 and .7 with arm 2 multiplier ±1 and the others zero.
Both shifted rows (.052655 and .111748) are descriptive in the object. Live and restored
pandas and Polars frames give only `is_mar` and numbers to interpret them.

In `sensitivity/missingness.py::missingness_tilt` materialize X286's readings once and
pass the same triples into `sensitivity/_objects.py::MissingnessTilt.build`. Append
`interval_status` to the column tuples before shared frame emission. Use `original`
at zero when the fit supplies inference, `diagnostic` for plug-in spreads including
withheld zero rows, and `targeted` or `targeted_descriptive` from
`Resolution.licensed` keyed by exact (estimand, nonzero gamma). Reuse a reading for
duplicates. Document all four values and that `descriptive` lists the
`targeted_descriptive` pairs. Use per-estimate statuses at zero. Leave `_tilt_payload`, tipping searches,
registry, support, summary and plot logic unchanged. Document the column on the function,
object, facade, `docs/user-guide/sensitivity.md` and `technical-reference/validation-methods.md`.

Extend `test_missingness_tilt_interval_registry.py` including its exact columns assertion
and save/pickle controls. Require the four statuses (column absent today), the hospital
sequence on both backends, a covered fit mixing 1 and −2, repeated unsorted gamma,
multiple estimands, zero and X281 fallbacks. Compare every prior column in order with
the source payload including NaNs, arm tilts and flags. Cross-check `column`, indexing,
assessment cache/report, `descriptive`, summaries and plot notes via
`test_sensitivity_summaries.py`. No old-format fixtures.

**Notebook review.** No changed output found in stored cells or `tests/unit/tutorial_semantics`
callbacks. In `docs/examples`, `model-based-over-time.ipynb` (compare) and
`sequential-offers.ipynb` (weighting) supply named mappings. `msm-projections.ipynb`
(saturated) compares point fits. Other forests use explicit labels or fitted quantities.
No custom quotient is plotted. `randomized-pilot.ipynb` (comparison) and `plots.ipynb`
(forest) do not print full IPTW Settings. `plots.ipynb` (tilt),
`population-impact.ipynb` (tilt) and `survey-nonresponse.ipynb` (sensitivity) select
existing columns or derived values. Their figures do not print the exported schema.
