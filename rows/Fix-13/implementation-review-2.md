# Fix-13 implementation re-review (rev 2)

**Verdict: fix then merge.** Every blocker and major from both earlier reviews is resolved. One new
finding, N1, is a false "X100 tracks this" claim on two shipped longitudinal estimators. Major 4
was this same defect class, so I rate it major. N1 and N2 are small fixes in files this row
already touches. Every other item below is minor and does not block.

Reviewed: `claude/project-thread-oeq4qj` at `16f268d9` (remediation) on `2b989cb1`, base main
`709e2207`; `git diff 2b989cb1 HEAD`. Scratch probes are in `/tmp/claude-0/fix13-rereview/`:
`probe_detector.py` with `fake/src/cleverly/fakemod.py`, `messages.py`, and `messages.txt` (the
full message of every non-drawing cell).

## Runs

- `pytest -q -n 4 --dist loadgroup tests/unit/test_plotting_result_matrix.py tests/unit/test_refusal_codes.py` → `249 passed in 39.56s`.
- `pytest -q -n 4 --dist loadgroup tests/unit/test_plotting_*.py` (8 files) → `631 passed in 52.72s`. The flaky targeting test from nit 16 did not recur.
- Other unit files that call `covariate_balance`, plus `test_roadmap_layout.py` → `5 passed`. `test_documentation_prose.py` and the numpydoc/plotting subset of `test_documentation_api.py` → `40 passed`.
- `ruff check` and `ruff format --check` on the changed files → clean. `mypy` (project config, `src/cleverly` and `scripts`) → `Success: no issues found in 240 source files`.

## Earlier blockers and majors

| review | item | status | evidence |
| --- | --- | --- | --- |
| plan | F1 blocker: any ValueError/TypeError counts as a refusal | resolved | `EXPECTED` pins `draws`, the X100 roadmap id (read from `error.refusal.roadmap`), or the class plus its first five words. `_raised_by_cleverly` sends any exception that no `raise` line in `src/cleverly` made through as a crash. Mutation controls cover an AttributeError, a built-in TypeError (`tuple(None)`) and a built-in ValueError (`float("not a number")`). |
| plan | F2 major: crash cells and false reasons on dose, effect curve, SNMM | resolved | Families `effect_curve`, `dose_response` and `structural_nested_mean` were added, and none of their cells crashes (`messages.txt`). `balance` refuses any result without `nuisance`. `bootstrap` raises a TypeError on an object with no `draws`. `overlap` gives a continuous-dose reason and an effect-curve reason (pass the parent fit). See N2 on the balance wording. |
| plan | F3 major: the family list can go stale | resolved, with a gap (N3) | `test_every_public_result_class_has_a_family_or_a_reason` plus `NOT_FITS`, and `test_no_plot_crashes_on_a_capability_sweep_kind` over all 58 `KINDS`. |
| plan | F4 major: false reason for continuous-survival `weights` | resolved | `IMPLEMENTATION_GAP`, X100, with a true description of the weights. X100 has a matching bullet. |
| plan | F5 major: continuous survival keeps no nuisance report | resolved in code; roadmap text inconsistent (N4) | `calibration` → `INVALID_DECLARATION`, "keeps no nuisance report, only its library selections in result.record" (true: `ContinuousSurvivalRecord.hazards/censoring/propensity`). `learners` → X100 with the alternative "Read them in result.record." |
| plan | F6 major: X100 must exist and list every refused capability | resolved, except N1 and N4 | X100 row and section exist. They list curve, overlap (now including SNMM), continuous-survival weights, learners/calibration and balance. |
| impl | 1 blocker: matrix passes crashes as refusals | resolved | Same as plan F1. Probes `Broken`/`Broken2` now propagate. |
| impl | 2 major: `balance` crashes on SNMM, dose, effect curve | resolved (crash); wording N2 | The three families get `CapabilityError` `invalid_declaration`. |
| impl | 3 major: `bootstrap` crashes on EffectCurveResult | resolved | `TypeError: bootstrap() takes a fitted result or its BootstrapResult; got EffectCurveResult`. |
| impl | 4 major: false X100 in `overlap` for three families | resolved for those three | Dose and effect curve → `INVALID_DECLARATION`, no roadmap. SNMM → X100, which now lists it. An unknown type → `INVALID_DECLARATION`. The same defect class remains on g-computation fits (N1). |
| impl | 5 major: 7 families, nothing ties FAMILIES to shipped types; bootstrap never draws | resolved, with a gap (N3) | 11 families, including `point_tmle_bootstrap`, whose `bootstrap` cell draws. The result-class guard and the KINDS sweep are in place. No LTMLE `n_bootstrap` family was added; the `bootstrap` drawing path is covered for point fits only (minor). |

## Crash detector `_raised_by_cleverly`

I probed it with a module at a path containing `/src/cleverly/` (`probe_detector.py`):

| case | classified as | correct? |
| --- | --- | --- |
| `raise _refuse(...)` (helper returns the error; the `_curve_assessment`/`cox._gap` pattern) | refusal | yes |
| helper that raises inside itself | refusal | yes |
| `raise ValueError(...) from exc` | refusal | yes |
| multi-line `raise CapabilityError(\n ...)` (Python 3.13) | refusal | yes |
| bare `raise` re-raising a numpy ValueError | crash | yes |
| multi-line raise whose argument crashes on a continuation line | crash | yes |
| one-line `if bad: raise ValueError(...)` or `def f(): raise ...` | crash | no, but safe: the test fails loudly. Ruff format never leaves these forms, and `src/cleverly` has none. |
| a TypeError from evaluating arguments on the raise line itself (`raise ValueError(f"{None:.3f}")`) | refusal | no |
| a malformed refusal (`CapabilityError("x.", reason=None)` → TypeError inside `exceptions.py`) | refusal | no |

A genuine refusal raised through a helper or re-raised is never counted as a crash. A built-in
error can pass as a refusal only when it arises on a `raise` line in cleverly (the last two rows).
In the matrix, the pinned class and prefix still catch both, because the message differs. The
KINDS sweep pins nothing, so there they pass silently (N5).

## New findings

### N1. major: g-computation and g-formula fits get `overlap` and `balance` refusals that claim X100 tracks them

Evidence: `KINDS["gcomp"]` and `KINDS["gformula"]` (`LongitudinalResult`, `config.estimator in
("gcomp", "parametric_gformula")`):

- `overlap`: "a longitudinal fit has one treatment probability per time point, which this plot does not draw yet. X100 in docs/roadmap.md tracks this."
- `balance`: "it does not yet weigh a longitudinal fit, whose weights multiply a treatment and a censoring model at each node. X100 in docs/roadmap.md tracks this."

These fits estimate no treatment mechanism. `weights()` on the same fit already says so correctly
(`longitudinal/weights.py:241`, "divides by no treatment mechanism ... Fit SequentialIPW or LTMLE",
`api_redirection`). X100 can never deliver either drawing, so `Refusal.message()` states a false
claim. Major 4 was the same defect on three other families. This is the earlier minor 11, which the
remediation left open.

Remediation: in `_unread_overlap` (`plotting/_overlap.py`) and `_refuse_sequential`
(`sensitivity/balance.py`), check `result.config.estimator in ("gcomp", "parametric_gformula")`
first. Raise the same `API_REDIRECTION` as `node_weights`: no treatment mechanism; fit
SequentialIPW or LTMLE. Add a `gcomp` family (or a `KINDS["gcomp"]` cell) to the matrix that pins
it.

### N2. minor (fix with N1): the `balance` reason for a dose-response fit and a result set is misleading

`covariate_balance` on a `DoseResponseResult` says "this DoseResponseResult holds no such model".
The fit does hold a treatment (density) model. The true reason is that a continuous dose has no
groups to compare, which is the `DataError` text `covariate_balance` already raises for a
continuous treatment. On a `TMLEResultSet`, both `balance` and `overlap` ("is not a point-treatment
fit") would be truer if they said to pass one level (`result_set[level]` or `.single()`). For an
effect curve, use the `overlap` wording: pass the fit it came from. Remediation: give
`DoseResponseResult`, `EffectCurveResult` and `TMLEResultSet` their own wording in
`_refuse_sequential`, and keep the generic text as the fallback.

### N3. minor: the result-class guard misses `TMLEResultSet`

`_public_result_classes` keeps only `__all__` names that end in `Result`. `TMLEResultSet` is
public (`estimators/base.py:1749`, the return type of `TMLE.fit`) and contains "Result" without
ending in it. No `KINDS` kind returns one: all 58 return `TMLEResult` (50) or `LongitudinalResult`
(8). So neither the guard nor the sweep covers it. My probe (`fit_cde`) found no crash on any plot
(forest draws; the rest refuse with a coded or typed reason). Remediation: match `"Result" in name`,
or iterate `cleverly.study.CausalResult` implementers, and add a `TMLEResultSet` family or a
`NOT_FITS` reason.

### N4. minor: X100 still promises `calibration` for a continuous-time survival fit

The roadmap bullet says "`learners` and `calibration` for ... a continuous-time survival fit (its
hazard and treatment library selections)". The refusal now says `calibration` is
`INVALID_DECLARATION`: the fit keeps no report to calibrate. Remediation: limit that bullet's
continuous-survival clause to `learners`, or have X100 say it first needs the fit to keep a
nuisance report. Update the TRACKER X100 row to match: it lists neither SNMM overlap nor this
change.

### N5. minor: the KINDS sweep pins no outcome, and the raise-line check has no control

- `test_no_plot_crashes_on_a_capability_sweep_kind` accepts any cleverly-raised ValueError or
  TypeError. That includes a malformed `Refusal` (TypeError from `exceptions.py`) and a formatting
  error on a raise line (detector table). It also cannot see false reasons such as N1. That is
  acceptable for a no-crash net, but the docstring should say that the sweep checks crashes only.
- The built-in-error mutation controls crash in a frame of the test file, so they exercise only
  the `/src/cleverly/` path check. The `line.startswith("raise")` branch has no control.
  Remediation: monkeypatch `_estimate_of` to call a cleverly helper with bad input, so that a
  built-in error comes from a non-raise line in `src/cleverly`.

## Minors from the earlier reviews left open (none blocks)

| item | status |
| --- | --- |
| plan F8: survival LTMLE x-label "Mean Y2" for a risk (shared with `forest`) | not asserted and not filed in TRACKER. File it. |
| plan F10 / impl 9: influence share check on continuous survival; span equality in the `repeats` test | not added. The reference-line equality to the median of 3 draws was added. |
| plan F11: survival DR-TMLE fixture costs 10.8 s of the matrix's fits | unchanged (n=600, 2 horizons). Shrink it or drop it: its matrix row is identical to `time_to_event_ltmle`'s. |
| impl 8: the refusal reason is not pinned for prefix cells | partial. X100 cells imply `implementation_gap` through `test_refusal_codes`. CapabilityError prefix cells do not pin `refusal.reason`. |
| impl 10: `assert_no_note_text` not run on drawn cells | partial: only `assert_short_title` runs. |
| impl 11: g-computation reasons | open, raised to N1. |
| impl 14 nit: `calibration` on SNMM/dose treats the result as a model | open, true but opaque. |
| impl 15 nits | `EXPECTED` aliasing fixed. The `fits` fixture is still annotated `dict[str, Any]` with a `type: ignore`. `_unread_overlap` still sits after `__all__`. |
| impl 5: no LTMLE `n_bootstrap` family | open. The bootstrap drawing path is covered for point fits only. |
| new `bootstrap` TypeError message has no full stop | nit. It is not a `Refusal` condition. |
