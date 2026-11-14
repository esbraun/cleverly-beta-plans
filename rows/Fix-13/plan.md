# Fix-13 plan: plot crashes and misleading refusals

Rev 1, 2026-11-14, against cleverly-tmle main `709e2207`. Owner: cloud thread "Review plots for
new estimators". No statistical change: no estimate, interval, band or status moves, so no study.

## 0. Sources read

None needed. The defect is in plotting dispatch, not in a method. Evidence is a probe that runs
every public plot on one small fit of each shipped result family: `rows/Fix-13/probe.py`, output at
`709e2207` in `rows/Fix-13/probe-709e2207.txt`.

## 1. Scope

### The defects (probe at 709e2207)

| plot | result | today | fix |
| --- | --- | --- | --- |
| `repeats` | `LongitudinalResult` with `repeats=2` | `AttributeError: 'LongitudinalRepeat' object has no attribute 'psi'` (`_diagnostics.py:986-990` reads `draw.psi[label]`) | **draw**: read each draw's value from `draw.estimates[label].psi` when the draw has no `psi` mapping. `LongitudinalRepeat.estimates` holds every estimate per draw (`longitudinal/estimator.py:1650`) |
| `repeats` | `ContinuousSurvivalResult`, `AdaptiveTMLEResult` | `AttributeError: ... no attribute 'repeats'` | **refuse**: `CapabilityError`, `INVALID_DECLARATION`: "repeats() draws the estimate of each cross-fitting split of a fit run with repeats=; a {type} has no repeated splits" |
| `repeats` | any fit with one draw | `ValueError` says "fit with repeats=3 or more" while the check is `len(draws) < 2` | message says "repeats=2 or more" (match the check; the docstring's advice to use 3+ for a readable spread stays in Notes) |
| `influence` | `ContinuousSurvivalResult` | `AttributeError: ... no attribute 'data'` (`_diagnostics.py:1558` reads `result.data.cluster`) | **draw**: `getattr(getattr(result, "data", None), "cluster", None)`. Each estimate carries its influence curve, so the plot is well posed. A continuous-survival fit has no cluster option today, so `None` is correct |
| `weights` | `TMLEResult` (point) | `AttributeError: 'RepeatFit' object has no attribute 'fits'` (`_weights.py:235`) | **refuse** before any attribute read when the result is not a `LongitudinalResult`: "weights() draws the cumulative inverse-probability weights of a longitudinal fit at each time point; a {type} fits its treatment once, so read overlap() for its weights" (point TMLE) or "...; a {type} has no sequential weights" otherwise. `INVALID_DECLARATION` |
| `weights` | `ContinuousSurvivalResult`, `AdaptiveTMLEResult` | `AttributeError: ... no attribute 'repeats'` | same refusal |
| `balance` | `LongitudinalResult`, `ContinuousSurvivalResult` | `AttributeError: ... no attribute 'nuisance'` (inside `sensitivity/balance.py:covariate_balance`) | **refuse** in `covariate_balance` at its entry, as the adaptive fit already does through `_trial_family.refuse_augmented_trial`: `CapabilityError`, `IMPLEMENTATION_GAP`, roadmap `X100`: "covariate balance reads a point-treatment fit's treatment model and weights; a {type} fits its treatment mechanism per time point (longitudinal) / with a censoring mechanism over continuous time (continuous survival), which this report does not weigh yet" |
| `learners` | `LongitudinalResult`, `ContinuousSurvivalResult`, `AdaptiveTMLEResult` | `TypeError` that claims the function takes "a fitted result", then rejects the fit's own `nuisance_models()` report (`_diagnostics.py:855-858`) | **refuse** with `CapabilityError`, `IMPLEMENTATION_GAP`, roadmap `X100`, naming the report type it got and saying the per-node / per-hazard learner choices are not drawn yet. The `TypeError` stays for objects that are not a fit or a report at all, and its text drops "or a fitted result" in favour of "a point-treatment fit" |
| `overlap` | `LongitudinalResult`, `ContinuousSurvivalResult`, `AdaptiveTMLEResult` | `CapabilityError` that says every such fit "has one treatment probability per time point" (`_overlap.py:214-225`). False for a `TimeToEvent` or continuous-survival fit (one baseline treatment) and for an adaptive fit | a true reason per family, roadmap `X100` (moved from `X92`): longitudinal with treatment nodes > 1 "one treatment probability per time point"; a baseline treatment held over time (`TimeToEvent`, continuous survival) "the treatment model of a survival fit is not drawn yet"; adaptive "the treatment and trial-membership probabilities of an adaptive fit are not drawn yet" |
| `calibration` | `ContinuousSurvivalResult` | `CapabilityError` that calls every model "a conditional-mean (continuous outcome) model" (`_diagnostics.py:256-260`) | the reason names what is true: "no nuisance model here reports a calibration table of predicted probabilities" (the Cox hazard library reports none), keeping the continuous-outcome clause only when every model's `kind` is `"mean"` |
| `curve` | `ContinuousSurvivalResult` | `TypeError` listing what it draws | `CapabilityError`, `IMPLEMENTATION_GAP`, roadmap `X100`: "curve() does not draw a continuous-time survival fit yet; forest() draws its risks and contrasts at the fitted horizons". X100 replaces this with the drawing |
| module docstring | `cleverly/plotting/__init__.py:13-33` | two RST tables run together; the second has a wrong closing rule and five plots (`calibration`, `learners`, `repeats`, `bootstrap`, `influence`) sit outside the first | one table of all fourteen plots |

### Out of scope

New drawings (`curve` for continuous survival, `overlap` for baseline and per-node treatments,
`learners`/`calibration` per node, the survival CTMLE path) are X100. Sensitivity and refutation
plots belong to the thread that reviews those methods.

## 2. Theory

None. The two plots that now draw (`repeats` on a longitudinal fit, `influence` on a continuous
survival fit) draw numbers the result already holds and already prints (`repeat_spread` in the
longitudinal nuisance report; each estimate's influence curve). No interval is added.

## 3. Code

- `src/cleverly/plotting/_diagnostics.py`: `repeats` (draw value reader, single-draw message, refusal
  for results without `repeats`), `influence` (cluster lookup), `learners` (refusal for longitudinal,
  continuous-survival and adaptive nuisance reports; detect by type, not by duck attributes, so a
  future report type fails into the refusal, not into an AttributeError), `_calibration_models`
  reason text.
- `src/cleverly/plotting/_weights.py`: type check at the top of `weights`.
- `src/cleverly/sensitivity/balance.py`: entry refusal in `covariate_balance` for the two families.
- `src/cleverly/plotting/_overlap.py`: per-family reason; `roadmap="X100"`.
- `src/cleverly/plotting/_curves.py`: refusal for `ContinuousSurvivalResult` before the final `TypeError`.
- `src/cleverly/plotting/__init__.py`: docstring table.
- Refusal construction reuses `cleverly._refusal` (`RefusalReason`, `NO_ALTERNATIVE`) as
  `_overlap.py:214-225` does. Where an alternative exists (forest for curve, overlap for point weights)
  pass it as the alternative.

## 4. Tests

New `tests/unit/test_plotting_result_matrix.py`: module-scoped fixtures fit one small result of each
family (point TMLE with `repeats=2`, LTMLE with `repeats=2`, `TimeToEvent` hazard LTMLE, survival
CTMLE, survival DR-TMLE, continuous survival, adaptive TMLE; plain sklearn learners, n of 300 to 600,
the probe's settings). Total fit time target under 30 s; mark the module `loadgroup` if needed.

- **The matrix.** For every public plot in `cleverly.plotting.__all__` (minus `PALETTE`, `notes`,
  `style`, and `zipper`, `targeting`, `sensitivity`, `confounding`, which take other objects) and every
  fixture, the call returns a `Figure` or raises `CapabilityError`, `ValueError` or `TypeError`. Any
  other exception fails, naming the cell. This is the guard that would have caught every defect above.
  A new plot or result family is added to the two lists; a meta-test fails when `__all__` gains a plot
  that is neither in the matrix nor in the declared exclusions, so the list cannot go stale silently.
- **Expected outcomes pinned.** The matrix also pins, per cell, "draws" or the refusal's roadmap id, so
  a cell that silently changes from draws to refuses fails.
- **Truth of the reasons.** The overlap refusal on a `TimeToEvent` fit does not contain "per time
  point"; the calibration refusal on a continuous-survival fit does not contain "continuous outcome".
- **repeats on LTMLE.** The drawn points equal `[draw.estimates[name].psi for draw in result.repeats]`
  (read off the artists), and the reference line equals the reported estimate. Mutation control: a
  reader that takes draw 1's value twice fails the equality (two draws differ on the fixture; assert
  that first so the control can show).
- **influence on continuous survival.** Draws without error and its plotted shares come from the
  chosen estimate's influence curve (compare with the point-TMLE path on the same helper).
- **Docstring table.** A test parses the module docstring's table and checks it lists every plot in
  `__all__` (minus the helpers).
- Existing style checks (`assert_no_note_text`, `assert_short_title`) run on the newly drawn figures.

Run: `pytest -q tests/unit/test_plotting_result_matrix.py tests/unit -k "plot or balance or refusal"`,
`python -m tests.prose` if any doc changes, and `nox -s docs` (the docstring table is rendered).

## 5. Studies

None: no estimate, interval or status changes.

## 6. Docs

- `docs/api/plotting.md`: no change unless a plot's list of accepted results is stated there; check
  and correct it.
- `docs/roadmap.md`: new item **X100. Plots for survival, adaptive and longitudinal fits** (the
  refusals name it); move X92's "overlap of a longitudinal fit's treatment probabilities" bullet into
  X100 and leave X92 with its remaining three requests.
- Release notes / changelog entry per `docs/development/pull-requests.md`.

## 7. Order and dependencies

One PR, independent of every in-flight row (no in-flight branch touches `plotting/`; checked X6
`claude/project-thread-jceyf4`, X70 parts a, b1, c). `sensitivity/balance.py` is shared with the
sensitivity-review thread: tell it through the coordinator before pushing. X100 builds on this PR.

## 8. Open questions

1. Should `learners()` on a longitudinal fit draw now, since each `LongitudinalNuisanceRow` carries
   a `NuisanceModelReport` (`validation/longitudinal.py:532`)? Recommendation: no, keep it in X100,
   where the per-node layout (many nodes, causes and regimens) needs a design; Fix-13 only removes
   crashes and false reasons.
2. Matrix fixture cost in the fast tier. Recommendation: one module-scoped fit per family, small n;
   if the module exceeds 30 s, drop the CTMLE fixture to two covariates rather than skip it.
