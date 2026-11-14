# Fix-14 plan review

Verdict: **amend then implement**

Reviewed: `rows/Fix-14/plan.md` rev 1, then rev 1.1 (main `0a8242f`; process-only scope: the
gaps go in as `UNSWEPT` exemptions, no new kinds, and a fifth axis for result families in
Fix-13's plot matrix). cleverly-tmle at `709e2207`. Per the coordinator's scope change, this review
does not judge whether the A3 kinds can be built.

Counts: blocker 0, major 5, minor 7, nit 2.

## Verified plan claims

| claim | verdict |
| --- | --- |
| `assessment.py:250-320` `AssessmentCapability`, `:328-334` `_FAMILY_METHODS`, `:402` `ASSESSMENT_CAPABILITIES`, `:899` `assessment_capabilities` | correct |
| `_capability_sweep_support.py:941-1093` `Kind`/`KINDS`, 58 kinds; `:1152` `problems` | correct (probe: `kinds 58 {'point': 50, 'longitudinal': 8}`) |
| `test_capability_row_sweep.py:36` sweep test with `must_run` witness and `MUTATIONS` controls | correct |
| `_support.py:276` `KEY_AXES`, `:621-655` family maps and constants, `:866` `REGIMEN_KINDS` | correct |
| `_support_rows.py:6136` `OPTION_ALLOWLIST`, `:6176` `FAMILY_THEORY` | correct |
| `TARGETS` has 26 point estimands | correct (`estimand universe 26`) |
| method gaps: `structural/snmm`, `augmented_trial/atmle`, `effect_modification/tmle`, `effect_modification/ep`, `longitudinal/sdr` | correct |
| engine gaps: six C-TMLE strategies (greedy in two spellings), `drtmle+univariate`, `sdr`, `snmm` | correct (10 engine tuples) |
| family gaps: P8, P12, P13, P14, blips, competing, learned, msm, mtp, repeated, separable, stochastic | correct. "P6 if not in the maps" is moot: P6 is a `FAMILY_THEORY` key and a kind covers it |
| estimand gaps: the seven listed | correct |
| `architecture-invariants.md:612-620` is the RM23 sweep contract | correct (the paragraph at 612-618) |
| `contributing.md:192-208` "Add a method, or a validation study" | correct at `709e2207` |
| B1-B4 template edits | landed on plans main in `176f14e` (see implementation-review.md) |

Probe (`/tmp/claude-0/fix14/probe.py`, 7.4 s):

```
cd /home/user/cleverly-tmle && PYTHONPATH=. .venv/bin/python /tmp/claude-0/fix14/probe.py
kinds 58 {'point': 50, 'longitudinal': 8} no support_key: []
method universe 14 uncovered: ['augmented_trial/atmle', 'effect_modification/ep', 'effect_modification/tmle', 'longitudinal/sdr', 'structural/snmm']
engine universe 20 uncovered: [... 10 tuples as in the plan ...]
family universe 27 uncovered: ['P12', 'P13', 'P14', 'P8', 'blips', 'competing', 'learned', 'msm', 'mtp', 'repeated', 'separable', 'stochastic']
estimand universe 26 uncovered: ['ate_learned_rule', 'ate_rr_tilt', 'cate_projection', 'ey_known_regime', 'ey_optimal_rule', 'ey_rr_tilt', 'log_crr_projection']
covered-not-in-universe: [] on every axis
```

## Findings

### 1. Major: public result classes with no assessment family fall outside every axis

The four universes are read from capability declarations, support rows and `TARGETS`. A result
class that declares no `assessment_family` is invisible to all four, and also to a plot axis keyed
on assessment families:

- `ContinuousSurvivalResult`, which `CausalStudy(..., grid="continuous")` returns
  (`study.py:6627` `_estimate_continuous`). It has no `assessment_family`, no support key
  (`_support_rows.py:6121`: "no support key reads" it) and no facades. TRACKER row 69 (X101) owns
  its assessment.
- `DoseResponseResult` (exported in `cleverly.estimators`), which `plotting.curve` draws
  (`plotting/_curves.py:386`).
- `VariableImportanceResult` (exported in `cleverly`).

So "fails when a new estimator has no kind" holds only for estimators whose result already joins an
assessment family. A new result class, the most likely new estimator, adds nothing to the universe,
and the test stays green.

Remediation: add a sixth axis, `result:<class>`. Read the universe from the return annotations of
the public entry points: `typing.get_type_hints` of `IdentifiedEffect._estimate_*`, plus `fit` and
`fit_data` of every estimator class in `cleverly.__all__`, `cleverly.estimators.__all__` and
`cleverly.survival.__all__`. A class is covered when it declares `assessment_family` and a kind
builds it. Seed `result:ContinuousSurvivalResult` (owner X101) and the dose-response and
variable-importance classes with owners. A forward reference fails to resolve today
(`_estimate_effect_curve`: `name 'EffectCurveResult' is not defined`), so pass the module globals
as `localns`. Use the same class universe for the plot axis (finding 5).

### 2. Major: the rejected option axis has failures that the four axes miss

The plan says a test over option values "would add a fit per option value with no failure it could
show that the engine, family and estimand axes miss". The RM23 defects say otherwise. They live on
missing outcomes, cluster ids, stratified folds and cross-fitted refits (mutations M1, M6 and the
`*_missing`, `clustered` and `reconfigured_*` kinds). Marginal coverage costs one kind per
uncovered value, not a product over values. Measured over the non-engine, non-family key axes of
every registered row:

```
cd /home/user/cleverly-tmle && PYTHONPATH=. .venv/bin/python /tmp/claude-0/fix14/axes.py
70 uncovered 45     (most are treatment-arity tuples and qualifiers)
   dependence 't'
   missing ('censoring', 'eliminated')
   missing ('outcome', 'intermediate')
   splitting ('cross_fitted', 'repeated')
   splitting ('cross_fitted',)
   splitting ('fold_evaluated', 'repeated')
   splitting ('fold_targeted_evaluated',)
   splitting ('stacked', 'repeated')
```

No kind is a plain cross-fitted fit, a repeated cross-fit, or a dependence-`t` fit, yet the refit
and truncation rows branch on exactly these.

Remediation: add marginal axes `missing:`, `splitting:`, `dependence:`, `weighting:` and
`outcome:`. Each value in a registered row's key must appear in some kind's key; take each axis
value whole, or one element per tuple entry. Leave `treatment` arity and `qualifiers` out, and
give the reason. Seed the 7 gaps above to Fix-15. Keep the rejection of a combinatorial test.

### 3. Major: an exemption's owner and reason are not checked, so `UNSWEPT` is easy to game

The pin works both ways against staleness: an entry for a covered element fails, and so does an
entry for an element that left the universe. Nothing constrains a new entry, though. The owner is
free text (`owner.strip()` is the whole check), and all 34 seeded entries share one generic reason
("no kind of the capability sweep fits it yet"). The plan allows an entry only where a kind cannot
be built in the fast tier, or where another row owns the defect. That condition is unenforced, so
an author can silence the test with one line and any owner.

Remediation:
- The owner must match `^(Fix-\d+|X\d+|F\d+|P\d+|RM\d+)$`. An X, F or P owner must have a heading
  in `docs/roadmap.md`, using the same regex as
  `test_refusal_codes.py::test_every_roadmap_id_is_a_literal_with_a_heading`.
- The reason must be one of two enumerated causes (`not_buildable_in_fast_tier`,
  `defect_owned_elsewhere`) plus a sentence.
- Implementation-review check 7 must list every added `UNSWEPT` key from
  `git diff origin/main -- tests/unit/test_sweep_coverage.py` and confirm in `TRACKER.md` that
  its owner row exists and names the gap. Fix-15's TRACKER row already names the `UNSWEPT` map.

### 4. Major: "refused with a roadmap id" contradicts the refusal-code rule

Plan A4/B1/B2 and the new text in `contributing.md` require a refusal to carry "a roadmap id".
`tests/unit/test_refusal_codes.py` (`GAP_CODES`, `roadmap_code_findings`) allows a roadmap id only
on `IMPLEMENTATION_GAP` and `INFERENCE_GAP` refusals, and fails a literal roadmap id beside any
other code. A refusal for a target that is not identified, or an operation that is not applicable,
must not name one. An author who follows the new instruction literally breaks the fast suite or
invents a roadmap item.

Remediation: reword it everywhere as "a `Refusal` with its reason code and text, and a roadmap id
when the code is a gap code (`IMPLEMENTATION_GAP` or `INFERENCE_GAP`)". Add "not applicable" as a
third answer in `contributing.md`, matching the template's "unchanged ... (say why)" and the
assessment `NOT_APPLICABLE` status.

### 5. Major: the plot axis is designed against an interface nobody has written

Rev 1.1 adds "every result family has an entry in Fix-13's `FAMILIES`". That interface is
unwritten:

- No branch has a Fix-13 plan. `rows/Fix-13/` holds only `progress.md`; I checked every remote
  branch after a fetch.
- `tests/unit/test_plotting_result_matrix.py` is not on main.
- The key type of `FAMILIES` is unknown.

Per result family is also too coarse for the owner's ask, which is a check per new estimator.
Plots branch on the fitted method inside a family (`plotting/_curves.py:2238`, `:2450`, `:2473` on
`fitted_method == "ep"`; the collaborative branches in `plotting/_diagnostics.py:324`, `:749`). A
new point method gets no plot check from a family-keyed matrix.

Remediation:
- Agree the contract with Fix-13 now, and write it into both plans. `FAMILIES` keys are
  `(result class, fitted_method)` pairs drawn from the same universes as `method:` and `result:`.
  The coverage test imports `FAMILIES` and fails on any pair with no entry.
- Land the fifth axis only after Fix-13 merges, as a hard order in section 7. Until then, no doc
  may say the plot matrix exists (see implementation-review.md, finding 1).

### 6. Minor: the controls exercise set arithmetic, not the readers

Plan section 4 asked for a control that drops a real kind (`KINDS` without `snmm`). Under rev 1.1
`snmm` has no kind. The shipped controls subtract strings from the swept set and add strings to the
universe, so a broken `covered()` or `universe()` would still pass them. A real control works and
costs nothing, because the fits are cached:

```
kinds={k:v for k,v in KINDS.items() if not k.startswith("iptw")}
gaps(universe(), swept(kinds), UNSWEPT)
-> ['engine:adaptive_iptw: ...', 'family:P5: ...', 'method:point/adaptive_iptw: ...']
```

Remediation: use this subset control. Add a universe control that patches the names the test
module imported (`test_sweep_coverage.ASSESSMENT_CAPABILITIES`, `registered_rows`) to add a method,
an engine and a family. Patching `cleverly.assessment.ASSESSMENT_CAPABILITIES` is not seen
(control C2 printed `False`), because the names are bound at import.

### 7. Minor: an element a kind covers outside the universe is dropped silently

`TMLEResult.fitted_method` defaults to `"unknown"` (`estimators/base.py:589`). A kind built that way
yields `method:point/unknown`, which no axis reports. More usefully, a new method, engine or family
that a kind fits but no declaration or row names is the "undeclared" case, and it passes.

Remediation: also fail on `swept - universe`. That set is empty today on every axis (probe above),
so the check costs nothing.

### 8. Minor: the method universe reads declarations only

A new public `EstimationMethod` with no `ASSESSMENT_CAPABILITIES` declaration never joins the
universe. Remediation: add `{cls().name}` for every `*Method` class in `cleverly.__all__` and
require each name to appear in some `method:` element. All 11 names do today (`p3.py`:
`adaptive_iptw, atmle, collaborative_tmle, drtmle, ep, gcomp, ipsi, ipw, parametric_gformula, sdr,
tmle`).

### 9. Minor: open question 1 (CI cost)

Under rev 1.1 the row adds no kinds. The coverage test takes 5.7 s and reuses the per-process
`_fitted` cache (`pytest tests/unit/test_sweep_coverage.py --durations=3`:
`5.68s call ... 7 passed in 5.81s`). That is negligible against 51 min of CI. The estimate of
"about a third" for Fix-15's kinds ignores the cross-product: each kind runs once in the sweep and
once under each of the 10 `MUTATIONS` (`test_the_sweep_fails_on_exactly_the_named_kinds`), 11 sweeps
per kind. Measured: `-k binary`, 11 tests in 2.0 s; `-k "ordinary or ltmle_hazard]"`, 22 tests in
78.8 s. A heavy kind costs about a minute of CPU. Answer: moot for Fix-14. Pass the ×11 multiplier
to Fix-15, keep its kinds at the smallest n the builders use, and record `--durations`. With
`-n auto` the cost is spread across workers, well inside 1.5 h.

### 10. Minor: open question 2 (longitudinal estimands)

Agree: the family axis covers longitudinal targets (`end_of_study`, `survival`, `regimens` are
covered; `competing` and `repeated` are seeded). Say in the plan that the axis merges `RegimeMean`
and `RegimeContrast` into one family. That is acceptable, because the capability rows key on the
result family and the parameter axis, not on the target class.

### 11. Minor: process wording

`process.md` step 2 says "template section 6". `step-prompts.md` also has a heading
"## 6. Review remediation", so the pointer is ambiguous. Write "plan section 6 (Plots and
assessment) of step-prompts.md section 1".

### 12. Minor: the plan and the PR place `UNSWEPT` differently

The plan places `UNSWEPT` and `Exemption` in `_capability_sweep_support.py`. The PR defines them in
`tests/unit/test_sweep_coverage.py`, which is fine. Update the plan so that implementation-review
check 1 reads true.

### 13. Nit

Plan B4 points at `process.md` "step 4". The clause belongs at step 2, the plan step, which is
where the landed commit put it.

### 14. Nit

The template's new verify line in step 4 runs past the file's 100-column wrap.
