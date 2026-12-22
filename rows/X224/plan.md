# X224 plan: mediation support reads the confounder design

Rev 2, 2026-12-22. Code at cleverly-tmle `4940e26b`.

## 0. Sources read

- EFA-041 and its [independent review](../../external-review/external-follow-up-audit/reviews/R-mediation.md).
- The declaration `tests/studies/mediation_static.py:517-525` (`labels`): ratio labels for law S only.
- `docs/technical-reference/method-evidence/mediation-effects.md`, the calibration rows by law.
- No paper is cited anew. The change is to a support label.

**Finding confirmed on main.** The study's S0 generator and truth learners, seed 440062, n = 2,000:
the natural and the interventional fit agree bit for bit in estimate, standard error and interval
for all three blocks and all three ratios. The natural ratios read `experimental`, the
interventional ones `supported`, and so does `interventional.ratio(...)`.

**Same defect, second configuration.** `MEDIATION_MEASURED` (`src/cleverly/estimators/mediation.py:121`)
is keyed by `(functional, outcome)`. An interventional fit of a bounded continuous outcome with no
Z therefore reads `supported` for its blocks and differences. S-cont, the only continuous law, has
Z. The natural fit of the same data, the same computation, reads `experimental`.

## 1. Scope

The evidence table reads whether the design declares Z. What each static law measured:

| law | Z | outcome | measured |
| --- | --- | --- | --- |
| S | yes | binary | blocks, differences, ratios |
| Sv | yes | binary | blocks, differences |
| S-cont | yes | continuous | blocks, differences |
| S0 | no | binary | blocks, differences |

Labels that change, all `supported` to `experimental`:

1. `ide_rr`, `iie_rr`, `ite_rr` with no Z, a binary outcome;
2. `result.ratio()` of two blocks of such a fit, on either fit scale, and `ratio_contrast` of those
   blocks (through `Support.derives`);
3. every estimate of an interventional fit with no Z and a continuous outcome.

Labels that stay: everything with Z; interventional blocks and differences with no Z and a binary
outcome (law S0 ran this computation: without Z the two functionals share every nuisance fit, tilt
and influence curve, and differ only in the causal reading); natural and incremental labels
(`mediation-incremental` ran S and S0). `smooth_contrast` and `result.contrast()` read
`experimental` on every mediation fit, before and after.

No estimate, standard error, interval, influence curve, name or refusal changes.

Out of scope: a new calibration study. Item X5 part (b) of the roadmap already owns the natural
ratios, and section 7 adds these two configurations to it. Reading a ratio calibration from the
committed S0 rows after the fact is rejected: no such cell was declared before the run.

## 2. Theory

Nothing new. The remainder and rate conditions of the shipped static effects are unchanged, so the
linear-remainder question does not arise. No label reads a learner (nuisance standard, point 2).

## 3. Code (`src/cleverly/estimators/mediation.py`)

- Replace `MEDIATION_MEASURED` and `MEDIATION_MEASURED_SCALES` (:121, :132) with one table,
  `MEDIATION_MEASURED: Mapping[tuple[str, bool, str], MeasuredMediation]`, keyed by
  `(functional, has_confounder, outcome)`, whose value holds `study` and `scales`. Two separate
  tables are what let a scale measured on one design license another. Entries:
  interventional/True/binary {difference, ratio}; interventional/True/continuous {difference};
  interventional/False/binary {difference}; natural/False/binary {difference};
  incremental/True/binary and incremental/False/binary {difference}.
- `mediation_support` (:200) takes a required keyword `confounder: bool`. Required, so no caller can
  omit the design. Reasons:
  - no entry: "No registered study measures {functional} mediation effects of a {outcome} outcome
    {with|without} a mediator-outcome confounder yet."
  - scale not in the entry, or no entry and the ratio scale: "No registered study measures
    {functional} mediation effects of a {outcome} outcome on the {scale} scale {with|without} a
    mediator-outcome confounder: no registered law of that configuration has a {scale} calibration
    row." It names the outcome, because law S has ratio rows for a binary outcome only.
  - With no entry the difference scale gives the first sentence alone, and the ratio scale both.
  - `derives=("risk ratio",)` only when the entry's scales hold `ratio`.
- `_result` (:1411-1440) passes `confounder=data.has_confounder`.
- `MediationResult.ratio` (:584-608) looks the same entry up with `self.data.has_confounder` and
  adds the scale sentence only, from one shared helper: the blocks already carry the configuration
  sentence. The odds-ratio branch stays first. The continuous-outcome branch (:601-607) goes, since
  the table covers it.
- Module docstring (:36-41), comments and the `ratio` docstring state the design.

## 4. Tests

- `tests/unit/test_mediation_refusals.py`: `mediation_support` over the full grid
  functional x confounder x outcome x scale against a literal expected set, so any widened entry
  fails; reason text for the two new gaps. `:284` checks a two-part key, which would pass for any
  table: check `("natural", False, "continuous")`. `:303` here and `test_mediation_result.py:143`
  pin the old wording; both take the new one, which keeps the phrase "ratio calibration row".
- A tie from table to study in `tests/unit/test_mediation_registry.py`, both studies. The rule is
  stated in the test: a law with Z licenses `interventional`; a law without Z licenses `natural` and
  `interventional`, because the two fits are equal (the equality test below is the ground); each
  incremental law licenses `incremental` at its `has_z`. The scales come from the calibration
  labels. The table must equal the result.
- `tests/unit/test_mediation_result.py`: one no-Z binary frame fitted as natural and as
  interventional on the ratio scale. All three ratios: equal estimate, standard error, interval and
  influence curve; both `experimental`. Blocks `supported` in both. The wrong-pairing control: the
  reversed order of the three ratios differs by more than 1e-5. `result.ratio()` on a
  difference-scale interventional fit is `experimental` for each pair and its reciprocal, and the
  fit's own differences stay `supported`.
- `tests/unit/test_support_reason_text.py`, `TestMediationDerived`: a no-Z interventional case in
  `test_a_ratio_helper_agrees_with_the_result`. It checks that `result.ratio()` gives the scale
  sentence once, not `NO_ROW_DERIVED_REASON`, with evidence `("X5",)`, and that `ratio_contrast`
  reads `experimental`. The label alone cannot see a wrong design in `ratio`.
- The measured Z case: the three ratios and `result.ratio()` stay `supported`.
- Continuous outcome without Z: every interventional estimate `experimental`; with Z `supported`.
- The route through `CausalStudy` with `InterventionalMediation(scale="ratio")` and no
  `intermediate_confounder` reads the same labels.
- Mutation controls, run by hand and recorded in progress.md: pass `confounder=True` always in
  `_result`; the same in `ratio`; keep `derives` unconditional. Each must fail a test.
- Other callers to update: `test_incremental_tilt_range_support.py`, `test_truncation_label.py`,
  `test_support_reason_text.py`, and the doctest of `mediation_support`.

## 5. Studies

None. No fitted number moves, so no study has a reason to rerun and no row of
`recorded-before.md` is due. The studies fit S, Sv and S-cont as interventional and S0 as natural,
whose labels do not change.

## 6. Plots and assessment

Unchanged: no new engine, target, option, result class or support-key value. Plots, summaries and
assessments print the label an estimate carries and read neither table. A result saved before the
fix keeps its old labels; the version warning on load covers it.

## 7. Docs

- `docs/technical-reference/mediation.md`: a status row for the interventional effects without Z
  (:17-24) that cites law S0 and the shared computation; the ratio row; the support table (:378-383)
  split by Z; `MEDIATION_MEASURED_SCALES` (:376) and the `result.ratio()` rule (:385-392).
- `docs/user-guide/mediation.md`: the label section (:168-185).
- `docs/technical-reference/evidence.md:663-666`: S0 for the interventional blocks and differences
  without Z, and both gaps under "not covered".
- `docs/technical-reference/natural-extension-verdicts.md` (aw), line 83.
- `docs/technical-reference/method-evidence/mediation-effects.md`: the Limits row that lists the
  experimental configurations gains both.
- `docs/roadmap.md` X5 part (b): add the interventional ratios without Z and the interventional
  effects of a bounded continuous outcome without Z.
- Then `python -m tests.docs_impact --worktree`.

## 8. Order and dependencies

Independent of X220, X221 and X231. X225 (closed) added `Support.derives`, which this uses. The
cleverly-tmle PR waits for the 0.2.12 release PR.

## 9. Open questions

None.
