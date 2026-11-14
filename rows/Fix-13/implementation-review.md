# Fix-13 implementation review

Reviewed: commit `2b989cb1` on `claude/project-thread-oeq4qj` (one commit on main `709e2207`),
`git diff origin/main...HEAD`. Scratch probes: `/tmp/claude-0/fix13-impl-review/`.

## Verdict: fix then merge

| severity | count |
| --- | --- |
| blocker | 1 |
| major | 4 |
| minor | 8 |
| nit | 3 |

The fixes the commit makes are correct where they land: every cell the matrix pins is
reproduced, `repeats()` on a longitudinal fit draws the right numbers, and lint, types and
numpydoc are clean. But the matrix can pass a crash as a refusal, and the families it does not
cover still crash (`balance`, `bootstrap`) or get a false X100 claim (`overlap`). Both gaps come
from denylist dispatch plus a family list nothing ties to the shipped result types.

## Baseline runs

- `pytest -q tests/unit/test_plotting_result_matrix.py tests/unit/test_refusal_codes.py` →
  `148 passed in 32.18s`.
- Existing plotting and balance tests (`-n 4 --dist loadgroup`, the seven `test_plotting_*`
  files plus every unit file that calls `covariate_balance`) → `1 failed, 452 passed`. The one
  failure is `test_plotting_targeting.py::test_band_marks_sit_at_grid_points_only`
  (`0.782716155557` vs `0.782716155558`). It passes alone (`1 passed in 0.55s`), and this
  diff does not touch targeting. It is not this row's problem (nit 3).
- `ruff check` / `ruff format --check` on the 7 changed files → `All checks passed!`,
  `7 files already formatted`. `mypy` → `Success: no issues found in 7 source files`.
- numpydoc `validate()` under `docs/conf.py`'s checks (GL06, GL07, PR01, PR02, PR04, PR10,
  RT01) for `curve`, `calibration`, `learners`, `repeats`, `weights`, `overlap`, `influence`,
  `covariate_balance` → no errors. Doctests of the five changed modules → `11 passed`.
  `test_documentation_api.py -k "numpydoc or plotting or docstring"` → `15 passed`.
- Module docstring table: docutils reports no warning except the unknown Sphinx roles
  (`:func:`), so the merged table parses.
- `test_roadmap_layout.py` → `5 passed`. `test_documentation_prose.py` → `25 passed`.

## Findings

### 1. blocker: the matrix counts any `ValueError` or `TypeError` as a refusal, including a crash

`outcome()` maps every `ValueError`/`TypeError` to `"refuses"`. A plot that crashes inside
the library with `TypeError: 'NoneType' object is not iterable`, or with a `ValueError` from
`float("...")` or a numpy broadcast, passes every `"refuses"` cell. Of the 21 `"refuses"`
cells, 14 are built-in exceptions. The module docstring promises that a crash fails the matrix,
and that holds only for `AttributeError`/`KeyError`/`IndexError`. The mutation control
(`test_a_crash_is_not_a_refusal`) tests only an `AttributeError`.

Reproducer (`/tmp/claude-0/fix13-impl-review/gate.py`):

```python
from tests.unit.test_plotting_result_matrix import outcome
class Broken:  estimates = {"psi": 0.0}; repeats = None              # tuple(None) -> TypeError
class Broken2:
    estimates = {"psi": 0.0}
    class _D: psi = {"psi": "not a number"}                           # float(...) -> ValueError
    repeats = (_D(), _D())
outcome("repeats", Broken())   # -> 'refuses'
outcome("repeats", Broken2())  # -> 'refuses'
```

No current cell passes this way. All 21 `"refuses"` cells come from an explicit `raise` in
`src/cleverly` (`cells.py` checks each traceback's last frame). The gate can still pass for the
wrong reason, and other threads will extend it.

Remediation:
- Pin the exception class in `EXPECTED`, e.g. `"CapabilityError"`, `"ValueError"`,
  `"TypeError"` or a roadmap id, instead of one `"refuses"` bucket.
- For a built-in exception, assert that the innermost traceback frame is a `raise` statement in
  `src/cleverly`, and not a frame in numpy, pandas or Python.
- Recommended: for every cell, the input is a valid fit of a shipped family, so a refusal is
  a capability statement. Require `CapabilityError` with a `refusal.reason`, and keep a short
  allowlist in the test for the built-in cells that stay, each with its reason. Today that list
  is: `curve` `TypeError` on ATE/adaptive, `learners` "no Super Learner",
  `bootstrap` "no replicates", `repeats` "one repeat", and `influence` "interval withheld".
- Extend the mutation control with the `TypeError` and `ValueError` cases above.

### 2. major: `balance()` still crashes on three shipped families

`covariate_balance` refuses through a denylist (`refuse_augmented_trial`, then
`_refuse_sequential` for `LongitudinalResult`/`ContinuousSurvivalResult`), then reads
`result.nuisance`. Any other family crashes:

```
snmm          StructuralNestedMeanResult  balance CRASH AttributeError: ... no attribute 'nuisance' @ cleverly/sensitivity/balance.py:431
dose_response DoseResponseResult          balance CRASH AttributeError: ... no attribute 'nuisance' @ cleverly/sensitivity/balance.py:431
ep_effect_curve EffectCurveResult         balance CRASH AttributeError: ... no attribute 'nuisance' @ cleverly/sensitivity/balance.py:431
```

Commands: `.venv/bin/python /tmp/claude-0/fix13-impl-review/probe.py` (SNMM: `snmm(_simulated(),
regimens=REGIMENS, n_folds=2, **GLMS, **SIM)` from `test_structural_nested_mean.py`; dose
response: `_fit(_sample(600, 3), FIT_CURVE)` from `test_dose_response.py`) and `probe2.py`
(EP: `ep_curve()` from `test_plotting_curves.py`).

Remediation: refuse by an allowlist, as plan §3 asked for `learners` ("detect by type, not by
duck attributes, so a future report type fails into the refusal"). Accept a point-treatment
`TMLEResult`; give every other type a coded `CapabilityError` with a true reason. A
DoseResponse fit should get the existing continuous-treatment `DataError`, either moved ahead
of the `nuisance` read or raised by type. SNMM and EP should get `INVALID_DECLARATION`, or an
`IMPLEMENTATION_GAP` that names an item that lists them. Add the three families to the matrix
(finding 5).

### 3. major: `bootstrap()` crashes on an `EffectCurveResult`

`bootstrap()` treats anything without `.estimates` as a `BootstrapResult`:

```
ep_effect_curve EffectCurveResult  bootstrap CRASH AttributeError: 'EffectCurveResult' object has no attribute 'draws' @ cleverly/plotting/_diagnostics.py:1332
```

Reproducer: `cleverly.plotting.bootstrap(ep_curve())`. This crash predates the row, but the
row's aim is that no plot crashes on a shipped family. Remediation: when `source` is neither a
fit with `.estimates` nor an `isinstance(..., BootstrapResult)`, raise a coded refusal that
names what the plot takes.

### 4. major: `overlap()` falls through to a false X100 claim for three families

`_unread_overlap` has a fallback for unknown types: "this {type} holds no point-treatment
propensity, which this plot does not draw yet", with `IMPLEMENTATION_GAP`, roadmap `X100`.

- `EffectCurveResult` (EP learner): the reason is false. The fit holds a treatment model, and
  `calibration(ep_curve())` draws its probability model (probe2: `calibration draws`).
- `DoseResponseResult`: its treatment is continuous. `overlap` on a continuous dose is refused by
  design (`positivity_report`: "a continuous dose"), so this is not an implementation gap.
- `StructuralNestedMeanResult`: X100 does not list it.

X100 in `docs/roadmap.md` names survival, adaptive and longitudinal fits only, so for these
three types the message says an item tracks the request when no item does. Remediation: only
types X100 lists get roadmap X100. DoseResponse gets the continuous-dose refusal
(`INVALID_DECLARATION`). The EP curve gets either a true gap (add it to X100, since overlap of a
point-treatment propensity is well posed) or a route to its nuisance. Any unknown type gets
`INVALID_DECLARATION` with no roadmap. Pin each in the matrix.

### 5. major: the matrix covers 7 families, and nothing ties `FAMILIES` to the shipped result types

`test_every_family_pins_every_plot` checks `EXPECTED` against `FAMILIES`. No test checks
`FAMILIES` against what the package ships, so findings 2 to 4 went unseen. Also, no family has
`n_bootstrap > 0`, so the `bootstrap` "draws" path is never exercised: every family's
`bootstrap` cell is `"refuses"`.

Families probed outside the matrix (probe.py, probe2.py, probe4.py):

| family | result | crashes | other |
| --- | --- | --- | --- |
| point CTMLE | `TMLEResult` | none | `influence` refuses (interval withheld), `learners` draws |
| point, `n_bootstrap=50` | `TMLEResult` | none | `bootstrap` draws |
| LTMLE, `n_bootstrap=20` | `LongitudinalResult` | none | `bootstrap` draws |
| IPSI; IPSI `repeats=3`; SDR | `LongitudinalResult` | none | same row as `_LONGITUDINAL` except `curve` (one end-of-study outcome: `different_estimand`) |
| SequentialGComputation, SequentialIPW | `LongitudinalResult` | none | see minor 6 |
| SNMM | `StructuralNestedMeanResult` | `balance` | `overlap` false X100 |
| DoseResponse | `DoseResponseResult` | `balance` | `overlap` false X100 |
| EP curve | `EffectCurveResult` | `balance`, `bootstrap` | `overlap` false X100 |

Not probed: `TMLEResultSet`, `VariableImportanceResult`, and MTP with a continuous treatment.
A `Shift` on the binary panel is not a valid fit.

Remediation:
- Add at least SNMM, DoseResponse, the EP curve, a point fit with `n_bootstrap`, and an
  LTMLE or IPSI fit with `n_bootstrap`. The point and LTMLE `n_bootstrap` fits make the
  `bootstrap` cell draw.
- Add a meta test that lists the public result classes and fails when a class has no family
  and is not in an explicit `NOT_PLOTTED = {cls: reason}` map. Candidates: the classes in
  `cleverly.__all__` and the subpackage `__all__`s whose names end in `Result`, or the classes
  that satisfy `cleverly.study.CausalResult`.

This meta test is what lets other threads extend the matrix safely.

### 6. minor: refusal conditions without a full stop, which breaks the message

`Refusal.condition` must end with a full stop (`_refusal.py`), and `message()` appends
"X100 in docs/roadmap.md tracks this." Observed:

- `overlap`: "...which this plot does not draw yet X100 in docs/roadmap.md tracks this."
  (`_overlap.py:219-221`, no period).
- `covariate_balance`: "...it does not weigh a longitudinal fit, whose weights multiply a
  treatment and a censoring model at each node yet." Here "yet" attaches to "node". Write "it
  does not yet weigh ...".
- `weights` and `repeats` refusals also end without a period (`INVALID_DECLARATION`, so nothing
  is appended, but the rule is the same).

### 7. minor: `_refuse_unread` puts the working call in the condition and declares no alternative

The message reads "...read them with the fit's diagnostics.nuisance_models() or
summary(detail='full'). X100 in docs/roadmap.md tracks this. No call in this package answers
this request." The last sentence contradicts the one before it. Move the read path into
`alternative=` and drop `NO_ALTERNATIVE`.

### 8. minor: the matrix reads the roadmap id by regex over the message text

`_ROADMAP_ID.search(str(error))` would also match an id the condition mentions for another
reason. Read `error.refusal.roadmap` instead, and also pin `error.refusal.reason`
(`implementation_gap` against `invalid_declaration`), which today moves without failing.

### 9. minor: the repeats and influence tests in the plan are thinner in the test file

The plan (§4) asked that the reference line equal the reported estimate, and for an influence
check on continuous survival. `test_repeats_draws_each_longitudinal_draw` checks the points
only. I checked the rest by hand (`probe2.py`, repeats=3 so the median is a draw):

```
ipsi_repeats3 ate_regimen[odds x2 vs natural course] draws [0.066151, 0.067249, 0.072363] plotted==draws True ref [0.067249] median 0.067249 reported 0.067249 span [(0.044661, 0.089837)] ci (0.04466, 0.08984) legend 'Reported estimate (median of repeats)'
ltmle_rep3 ey_regimen[never] draws [0.476946, 0.309703, 0.396881] plotted==draws True ref [0.396881] median 0.396881 reported 0.396881 span [(0.196729, 0.638742)] ci (0.19673, 0.63874)
ltmle_rep3 ate_regimen[never vs always] draws [-0.360234, -0.507634, -0.477319] plotted==draws True ref [-0.477319] median -0.477319 reported -0.477319
```

A repeated longitudinal fit reports the coordinatewise median of the draws
(`LongitudinalResult._draw_estimates` / `median_estimates`). The label "median of repeats" and
the interval (the reported split-adjusted interval) match it, and contrasts are read per draw.
Check (3) therefore finds nothing wrong. Remediation: add the reference-line equality (`ref ==
result.estimates[name].psi == median(draws)`) and the span equality to the test, on a fixture
with 3 repeats so the median is a draw rather than the mean of two. Add the influence share
check from plan §4.

### 10. minor: the style checks do not run on drawn figures, and one would false-fail

Plan §4 said `assert_no_note_text` and `assert_short_title` run on the newly drawn figures.
Running both on every matrix cell that draws (`cells.py`): `assert_short_title` passes
everywhere. `assert_no_note_text` fails on `continuous_survival` × `forest`: "the figure draws
its note 'rr_regimen[treated vs control, relapse @'". The note starts with the estimate
name, which is also the row's tick label, so this is a false positive of the 40-character
heuristic and not a real note on the figure. Remediation: strip a leading
"`<estimate names>`: " prefix before comparing, or compare the text after the first ": ".
Then call `assert_style` (`tests/unit/_plotting_checks.py`) on every drawn cell in the matrix.

### 11. minor: g-computation fits get refusal reasons about weights they do not use

On `SequentialGComputation`, `balance` says the fit's "weights multiply a treatment and a
censoring model at each node", and `overlap` says it "has one treatment probability per time
point". `weights()` on the same fit already says, correctly (`api_redirection`), "a
g-computation or parametric g-formula fit divides by no treatment mechanism ... Fit
SequentialIPW or LTMLE". Mirror that check in `_refuse_sequential` and `_unread_overlap`.

### 12. minor: the `Raises` sections do not name the new refusal

`covariate_balance` (`balance.py:388-397`) and `plotting.balance` (`_weights.py`, Raises
section) still list only "no treatment mechanism" / "no `ate`-weighted estimand". Add "When the
result is a longitudinal or continuous-time survival fit (X100)".

### 13. minor: the `weights()` refusal promises that `overlap()` draws

For any point fit with `nuisance` and `repeats`, the message says "so overlap() draws its
treatment probabilities". That is false when `overlap` itself refuses: no fitted treatment
(`fits_treatment=False`), or a continuous treatment. Say "overlap() is the plot of a
point-treatment fit's treatment probabilities", or test `fits_treatment` and the treatment type.

### 14. nit: `calibration`/`learners` on SNMM and DoseResponse

`calibration` falls back to `models = [source]`, the result itself, and refuses with "no
nuisance model here reports a calibration table" (`invalid_declaration`). The statement is
true, but only because the result object is treated as a model. SNMM fits a binary treatment
GLM that could be calibrated. A type check that names the family would be clearer.

### 15. nit: test-file and module tidiness

- `_unread_overlap` sits after `__all__` in `_overlap.py`.
- `EXPECTED["time_to_event_ltmle"]` and `EXPECTED["time_to_event_drtmle"]` alias the same
  `_LONGITUDINAL` dict. Copy it with `{**_LONGITUDINAL}`.
- The `fits` fixture is annotated `dict[str, Any]` but returns a function (`type: ignore`).
  Annotate it `Callable[[str], Any]`.

### 16. nit: an unrelated flaky test

`test_plotting_targeting.py::test_band_marks_sit_at_grid_points_only` compares `round(y, 12)`
by set membership, and fails under xdist (`0.782716155557` vs `0.782716155558`). It breaks the
CLAUDE.md rule that tests tolerate rounding. It belongs in a separate fix, not this row.

## Checks with no finding

- (3) `repeats()` on a longitudinal fit: no finding in the code (numbers above). The test gap
  is minor 9.
- (4) Refusal-code rules: `test_refusal_codes.py` passes. Every `IMPLEMENTATION_GAP` names
  X100 and an alternative (`NO_ALTERNATIVE` or `forest()`). No literal roadmap id sits beside a
  non-gap code. The wording problems are minors 6, 7 and 13.
- (7) numpydoc, ruff, mypy: no finding.
- (8) Roadmap edits: the X100 index row and section agree. X92 now says "Three requests" and
  lists three. Nothing else in `docs/`, `src/` or `tests/` quotes the changed messages ("one
  treatment probability per time point", "repeats=3 or more", "or a fitted result",
  "conditional-mean (continuous outcome)"); the notebook hits are inside image data. The
  `Raises` gap is minor 12. The X100 scope should grow, or the refusals shrink, per finding 4.
- The `learners` refusal on a survival CTMLE fit (X100, "the collaborative selection path of a
  time-to-event TMLE") matches the X100 text. The point-CTMLE selection path still draws.
- The `calibration` reason change (`mean_only`) is correct where it fires. On continuous
  survival, though, `_refuse_unread` now refuses before that code runs, so
  `test_calibration_does_not_call_a_hazard_library_a_continuous_outcome` passes through the
  type refusal and not through the reworded reason. Point a test at a point fit whose models
  are all non-mean (e.g. a continuous treatment density) to cover the `mean_only` branch.
