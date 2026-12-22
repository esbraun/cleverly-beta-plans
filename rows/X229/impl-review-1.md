**Verdict: merge after fixes.** The fixes are text only: docs, one docstring and the PR body. No second review is needed.

# X229 implementation review 1

Diff `4b1b2f40...d2a659fc`, read against plan Rev 1. Counts: blocker 0, major 0, minor 3, nit 1.

## Verified

- **Plan conformance.** Section 3 is built as written. Three files changed, none outside the plan. The one gap is finding 1.
- **Direct call.** I forced every estimate to `supported` and called both helpers on a repeated projection, with and without replicate weights, under `normal` and `t`. All eight bands are `UNCLASSIFIED`. This covers the replicate-weight branch of `median_bands` and every return path of `simultaneous_bands`.
- **Fitted paths** (read, not run base against head). `LTMLE._bands`, `StructuralNestedMean._bands` and `TMLE` replace the helper's label with `band_support(...)`, whose inputs did not change. `CausalStudy._narrow_bands` combines `bands.support` (the fit's own label) with `_NARROWED_BAND` and never reads the helper's label. No numeric line changed.
- **The equality is real.** All 12 fields of `SimultaneousBands` have `compare=True`. Changing any one of the 11 fields other than `support` makes two bands unequal.
- **PR body.** 536 is the test count of `test_longitudinal_repeats`, `test_band_defaults`, `test_band_reference`, `test_band_scale`, `test_inference` and `test_replicate_weights`, and all pass here. `docs_impact` passes against `4b1b2f40`. Ruff passes on `src` and the test file, and mypy on `multiplier.py`. I did not rerun ruff or mypy on the whole tree, or `tests.prose`.

| mutation in a detached worktree (cleverly imported from there) | `normal` case | `t` case |
| --- | --- | --- |
| none | pass | pass |
| base `multiplier.py` | fails at `rebuilt.support == UNCLASSIFIED` | fails at the same line |
| `combine_support` restored on the normal return only | fails, `supported != experimental` | pass |
| `combine_support` restored on the t return only | pass | fails, `supported != experimental` |
| `LTMLE._bands` returns the helper's label | fails, row `None` against `G44.law_d.tmle` | fails, the "repeated t band" reason is missing |

My first t-only mutation failed on a missing import. The row above is the corrected run.

## Findings

### 1. Minor: an existing docs sentence is now false for a direct `median_bands` call

`docs/technical-reference/inference.md:666-668`: "The band carries `support`, which combines the estimates' support with the `band` kind of the matching row." The sentence before it speaks of any simultaneous band. It describes the removed behaviour and contradicts the new paragraph at :1476. The plan review reported it too (its finding 3).

Fix: start it with "The band of a fit carries `support`, ...".

### 2. Minor: the new text leaves the estimates out of what a fit's label reads

`src/cleverly/inference/multiplier.py:451-455` says a fit sets the label "from its row, the band options, the draws and its own shape". `docs/technical-reference/inference.md:1479` says a fit sets it "from both", the row and the shape. `band_support` also combines the support of every estimate in the band (`_support.py:5012, 5019`), so one experimental member makes the band experimental. The old field text said this. The shape is read only for a t band (`_support.py:5010`).

Fix, field: "A fit sets it from its row, the band options, the draws, its shape for a t band, and the support of every estimate the band covers." Fix, docs: "A fit sets the label of its own band from its row, the band's options and the support of each estimate."

### 3. Minor: a direct band loses its outcome-assumption note, and the PR body does not say so

`bands_summary` prints the `outcome_assumption` note from `bands.support.reason` (`inference/_summaries.py:656`). The combined support carried that text. `UNCLASSIFIED` does not, so `median_bands(...).summary()` no longer prints it when the estimates carry an outcome condition. Each estimate keeps its own note, and `simultaneous_bands` never printed one. The behaviour is acceptable but undisclosed. The plan review measured it (its finding 1). I confirmed it by reading the code.

Fix: add one sentence to "What this changes" in `pr-body.md`.

### 4. Nit: no test holds the replicate-weight return

`test_t17_median_bands_draw_each_split_from_its_replicate_covariance` (`tests/unit/test_replicate_weights.py:1645`) builds that band and does not check its label. The label is right today.

Fix: add `assert bands.support == UNCLASSIFIED` there.

## Pattern search in `src/`

No other function returns a joint band with the combined support of its estimates. `bootstrap_band` and `simultaneous_bands` default to `UNCLASSIFIED`. The dose-response band reads its own measured configuration.

Functions that give a derived result its inputs' support with no classification:

| instance | owner |
| --- | --- |
| `smooth_contrast` (`inference/results.py:898`), `ratio_contrast` (:1661) | X225 (inputs with no row) and X271 (unmeasured functions) |
| `derived_bootstrap` (:1773), same `derived` rule for the bootstrap interval | X271 by its rule; its scope does not name this function |
| `transform_estimate` (:1055), copies the input's support | X271 by its "custom names and scales" criterion; not named |

Result methods that combine supports, listed for completeness. None needs a row:

- `StructuralNestedMeanResult.check_model` (`longitudinal/structural.py:4217`) gives a joint Wald test the combined support of its contrasts, with no reading of the test's own evidence. No row owns it. It does not overclaim today: it always mixes a structural row with an `LTMLE` row, and two different rows combine to `experimental`.
- The incidence totals (`longitudinal/estimator.py:3594`) pass `kind="derived"`. No row names them.
- `EffectCurveResult.status` (`estimators/base.py:1881`) is documented as the label of the coefficients, and the curve's band reads `band_support`.
- `survival/result.py:1454, 1565` add an explicit contrast or ratio support. `sensitivity/evalue.py:1085, 1182` pass `kind="derived"`.

One more observation, outside this row: `estimators/tmle.py:5217` calls `band_shape` without `repeated=`, so a repeated projection's t band does not give the "repeated t band" reason. Its label is still `experimental`, because the only repeated projection row with a band, `T49.repeats`, lists the Rademacher, identity, normal option alone.

## Remediation, 2026-12-22

| finding | answer | changed |
| --- | --- | --- |
| 1 | adopted | `inference.md`, inference statuses |
| 2 | adopted | `support` docstring, `inference.md` paragraph |
| 3 | adopted | PR body |
| 4 | adopted | `tests/unit/test_replicate_weights.py`, median-band test |
