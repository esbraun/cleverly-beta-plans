# Fix-14 plan: assessment and plot coverage of every estimator

## Rev 2 (2026-11-14), after `plan-review.md` and `implementation-review.md`

Plan review findings 1 to 5, adopted:

1. Result classes are an axis (`result:<class>`): every public `...Result` class that is not a
   protocol and not in the pinned `ASSESSMENT_OUTPUTS` set. `ContinuousSurvivalResult` is owned
   by X101, the other unswept classes by Fix-15.
2. Per-value option axes are added for the support key's `outcome`, `missing`, `treatment`,
   `weighting`, `splitting` and `dependence`. `qualifiers` is left out because it records study
   cell details. Ten gaps are seeded to Fix-15.
3. Owners must match the row-id pattern, and reasons are per category. Fix rows have no roadmap
   heading, so no heading check is done. The template's review checks list every added element.
4. The refusal wording follows `test_refusal_codes`: a roadmap id only on a gap code.
5. The plot axis is deferred to a follow-up PR after Fix-13 merges. Its key is agreed with
   Fix-13 then. contributing.md names the plot matrix only in that PR.

Implementation review majors 1 to 4 are resolved by the same changes. The minors are adopted:
a live control rebuilds coverage without the adaptive-IPTW kinds, and a method that no
capability row declares fails.


Rev 1.1, 2026-11-14 (scope: Eric 05:34Z, "focus on the process changes"; the coordinator's
division 05:34Z). This row ships the process and the coverage test only. It does not add sweep
kinds or plot fixtures: today's gaps are seeded as pinned `UNSWEPT` exemptions owned by the
refutation thread's row (sweep kinds) and Fix-13 (plot matrix). Item A3 below is superseded by
that seeding, and the coverage test gains a fifth axis, result families in Fix-13's plot matrix.

Rev 1, 2026-11-14. cleverly-tmle base `709e2207`. Eric 2026-11-14 05:22Z (via the coordinator):
"we also should add standing instructions these items are checked when adding new estimators".
Sibling rows: Fix-13 (plots thread, plans #617) audits plots and adds
`tests/unit/test_plotting_result_matrix.py`; the refutation thread audits refutation, validation
and sensitivity gaps. This row builds the standing check. It does not repeat either audit.

## 0. Sources read

Code only, at `709e2207`:

- `src/cleverly/assessment.py:250-320` `AssessmentCapability`; `:328-334` `_FAMILY_METHODS`;
  `:402` `ASSESSMENT_CAPABILITIES`; `:899` `assessment_capabilities`.
- `docs/architecture-invariants.md:497-640`: every result family answers every public diagnostic
  (supported, `deferred`, `not_applicable`, `unavailable`); the RM23 capability sweep.
- `tests/unit/_capability_sweep_support.py:941-1093` `Kind`, `KINDS` (58 kinds);
  `:1152` `problems`; `tests/unit/test_capability_row_sweep.py:36` the sweep test with the
  `must_run` nonzero witness and the `MUTATIONS` controls.
- `src/cleverly/_support.py:276` `KEY_AXES`, `:621-655` the target-family maps and constants,
  `:866` `REGIMEN_KINDS`; `src/cleverly/_support_rows.py:6136` `OPTION_ALLOWLIST`,
  `:6176` `FAMILY_THEORY`; `src/cleverly/targets` `TARGETS` (26 point estimands).
- `docs/development/contributing.md:192-208` "Add a method, or a validation study".
- Plans: `guide/step-prompts.md` sections 1, 2 and 5; `guide/process.md` "A row's path".

## 1. Scope

### The finding

Refutation, validation and sensitivity already carry a declaration per result family and operation.
The RM23 sweep asks every declared row about every kind of fit in `KINDS`, and fails when a row
reads available and its call crashes or refuses. Nothing makes a new estimator, engine or target join
`KINDS`. A new estimator therefore inherits its family's rows, and no test asks those rows whether
they work on it. Measured at `709e2207` (`/tmp` probe, every kind built in 5 s):

| axis | universe (read from code) | not fit by any kind |
| --- | --- | --- |
| (assessment family, method) | `ASSESSMENT_CAPABILITIES[*].methods` | `structural/snmm`, `augmented_trial/atmle`, `effect_modification/tmle`, `effect_modification/ep`, `longitudinal/sdr` |
| engine | `SupportKey.engine` of every `POINT_ROWS` and `LONGITUDINAL_ROWS` row | C-TMLE `greedy` (two spellings), `derivative`, `discrete`, `lasso`, `learners`, `oat`+`parametric_stack`; `drtmle`+`univariate`; `sdr`; `snmm` |
| target family | `FAMILY_THEORY` keys, `_ARM_FAMILIES` and `_AXIS_FAMILIES` values, `OPTIMAL_RULE_FAMILY`, `LOG_CRR_PROJECTION_FAMILY`, `REGIMEN_KINDS` | `P8`, `P12`, `P13`, `P14`, `blips`, `competing`, `learned`, `msm` (longitudinal), `mtp`, `repeated`, `separable`, `stochastic` (and `P6` if not in the maps) |
| registered point estimand | `cleverly.targets.TARGETS` | `ey_rr_tilt`, `ate_rr_tilt`, `ey_optimal_rule`, `ey_known_regime`, `ate_learned_rule`, `cate_projection`, `log_crr_projection` |

Plots have no declaration at all. Fix-13 adds one: a result matrix that runs every plot on one fit
per result family and pins each outcome (draws, or the refusal's roadmap id), plus a meta-test
that fails when a plot has no matrix entry. This row does not build a second plot sweep.

### What ships

A. **cleverly-tmle PR** (one PR):

1. `tests/unit/test_sweep_coverage.py`. For each of the four axes above, the universe is read
   from code at test time, so a new method, engine, family or estimand joins it with no edit
   here. The test fails when an element is fit by no kind of `KINDS`, unless `UNSWEPT` names it.
   A kind's coverage is read from the built result, not declared: `(assessment_family,
   fitted_method)`, `config.support_key.engine` and `.family`, and `config.estimands`, read
   from the existing builders.
2. `UNSWEPT: Mapping[str, Exemption]` in `tests/unit/_capability_sweep_support.py`, each with
   a reason and an owner (a row id or a thread's row). It is pinned both ways: an entry
   whose element left the universe fails, and so does an entry whose element some kind now fits.
   It starts empty if every gap gets a kind (item 3). An entry is allowed only where a kind
   cannot be built in the fast tier, or where the sweep exposes a defect another row owns.
3. **New kinds** for every gap in the table, each a small in-sample fit with the explicit linear
   learners, following the existing builders. Each new kind's `must_run` is the measured
   snapshot of the rows it answers, the same rule the existing kinds follow. Where the sweep then
   finds a row that reads available and crashes or refuses, the defect is fixed here if it is a
   gate or routing slip, or handed to the refutation thread under an `UNSWEPT` entry with its
   owner if it needs a method change. Expected new kinds, merged where one fit covers several
   gaps: `snmm` (structural, blips), `atmle`, `projection_cate` (effect modification by TMLE, P13),
   `projection_log_crr` (P14), `ep_projection` (method ep), `sdr`, the six C-TMLE strategies,
   `drtmle_univariate`, `rr_tilt` (P8), `optimal_rule` (P12), `known_regime`,
   `learned_rule_ate`, LTMLE `mtp`, `stochastic`, `learned`, `separable`, `competing`,
   `repeated` and longitudinal `msm`.
4. `docs/development/contributing.md` "Add a method, or a validation study": three table rows.
   (i) Declare the assessment rows of a new result family in `ASSESSMENT_CAPABILITIES`. (ii) Add
   a kind of fit to `KINDS` for each new method, engine, target family or registered estimand,
   with its `must_run` rows. `test_sweep_coverage` fails until you do. (iii) Add the new result
   family to the plot result matrix (Fix-13's wording, quoted exactly). Plus one paragraph:
   decide plot and assessment support for each new estimator, target or option. "Supported" needs
   a test. "Refused" needs a `Refusal` with its reason and a roadmap id. Nothing is left implicit.
   `docs/development/testing-strategy.md` gets one sentence naming the coverage test.

B. **Plans PR** (this repo):

1. `guide/step-prompts.md` section 1 `<plan_sections>`: new section "6. Plots and assessment"
   (docs move to 7, and so on). For each new estimator, engine, target or option: each public
   plot and each refutation, validation and sensitivity operation, marked supported (with its
   test), refused (with the refusal text and roadmap id), or not applicable. Also the kinds it
   adds to `KINDS` and its plot matrix entry.
2. Section 2 (plan review) `<checks>`: the plots and assessment section is complete. Every
   refusal has text and a roadmap id, and no supported claim lacks a test.
3. Section 5 (implementation review) `<checks>`: the new kinds and the matrix entries exist.
   `test_sweep_coverage` and the plot matrix pass without a new `UNSWEPT` entry, or each new
   entry names its owner. Each new refusal is reachable from its capability row.
4. `guide/process.md` "A row's path", step 4: one clause pointing to the section.

### Out of scope

- Auditing which plots or assessments *should* exist (sibling threads).
- An option-level axis. Options are key options in `SupportKey.options`, and
  `OPTION_ALLOWLIST` already forces each one into a support row or the allow-list. An option
  that changes what a plot or an assessment can read shows in the plan section (B1) and the
  review checks (B2, B3), not in a combinatorial test. The rejected alternative was a test over
  every key option value. It would add a fit per option value with no failure it could show
  that the engine, family and estimand axes miss.

## 2. Theory

No estimator changes. The coverage test has no statistical content. The sweep's checks are the
RM23 contract (`docs/architecture-invariants.md:612-620`).

## 3. Code

- `tests/unit/_capability_sweep_support.py`: new builders after `fit_gformula`, new `KINDS`
  entries, `UNSWEPT` and its `Exemption` dataclass, and a `covered(result) -> frozenset[str]`
  helper that returns the axis-tagged elements (`"method:point/tmle"`, `"engine:tmle"`,
  `"family:P1"`, `"estimand:ate"`).
- `tests/unit/test_sweep_coverage.py`: `universe() -> frozenset[str]` built from the code
  objects in section 0. Tests: every element is covered or exempt; every exemption is live, in
  the universe and uncovered; every exemption has a non-empty reason and owner.
- Any gate fix the new kinds expose, in the module that owns the row (decided per finding).

## 4. Tests and controls

- Nonzero witness for the coverage test: a mutation control that removes one kind (monkeypatch
  `KINDS` without `snmm`) must make the test fail naming `method:structural/snmm`. A second
  control adds a fake engine to the universe and must fail. A third adds a stale `UNSWEPT` entry
  for a covered element and must fail.
- Each new kind runs in the existing `test_every_row_a_request_resolves_available_answers_it`
  with its `must_run` snapshot. That is its nonzero witness.
- `KINDS` names are listed by `MUTATIONS[*].fails_on`. A new kind must not change any mutation's
  failing set. `TestEachMutationRestoresAMismatch` checks that and runs unchanged. Where a
  mutation's seam is reached by a new kind, the kind is added to its `fails_on` with a reason.

## 5. Studies

None. No result-determining code changes. Gate fixes, if any, change refusals, not estimates.

## 6. Docs

`docs/development/contributing.md`, `docs/development/testing-strategy.md` (A4). Then
`python -m tests.prose`, `--update`, and `nox -s docs`. No roadmap item: Fix rows have none.

## 7. Order and dependencies

1. Plans PR B with this plan (after plans #617 merges; it shares the TRACKER IDs line).
2. cleverly-tmle PR A. The contributing.md matrix row quotes Fix-13's file, `FAMILIES` and
   `EXPECTED` names. If Fix-13 has not merged when A is ready, the row names the file as
   "added by Fix-13". A follows Fix-13 if both touch `contributing.md`. Each adds its own row.

## 8. Open questions

1. CI cost. The sweep refits each kind under `include_refits=True`. Twenty new kinds add about a
   third to the sweep's time. Recommended: measure, and keep the new kinds at the smallest n the
   builders already use. If the sweep then costs more than 3 CI minutes, split it by
   `loadgroup` across workers rather than drop kinds.
2. Should `estimand` coverage also cover longitudinal targets (`RegimeMean`, survival curves)?
   Recommended: yes, through the `family` axis (`end_of_study`, `survival`, `competing`,
   `repeated` are families), which already covers them. No separate list is needed.
