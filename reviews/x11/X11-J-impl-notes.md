# X11 PR J, part (j): the learned rule at A with the intermediate held at each level

Branch `x11-pr-j` (base 099c064, which stacks on PRs H and I, not merged). Worktree
/home/user/x11-pr-j. Plan: `X11-wave2-plan.md` rev 2.1, section 7, with review finding 7. The
study `learned-rule-intermediate` is **not** declared: every CDE learned-rule fit reads
experimental (key `missing=("intermediate",)`, which no P11 row declares).

## What was built

- **Estimand.** `TMLE(learned_rule=LearnedRule()).fit(..., intermediate="Z")` returns the usual
  CDE `TMLEResultSet`, one result per level z. Each level's fold rules are
  d^z_nv(w) = argmax_a Qbar_nv(a, z, w), ties to the lowest arm code. Target per level
  V^-1 sum_v E_0 Qbar_0(d^z_nv(W), z, W) under the shipped CDE identification. The clever
  covariate is the shipped CDE regime covariate at d^z, 1{A=d^z}1{Z=z}/(g q); no new submodel,
  fluctuation or curve.
- **Nuisances (`_nuisance.py`).**
  - `fit_nuisances(fold_plug_in_rules=True)` no longer refuses `has_intermediate`. It computes
    one (n, V) int8 matrix per requested level from the outcome predictions at (a, z), in the
    same fold loop: pooled path via `_pooled_rule_arm(..., levels=)` (companion designs
    `_rule_key(arm, level)`), per-arm path via a per-level running best in
    `_by_arm_rule_step` (companion designs `_rule_design_key(level)`, design (W, z)). The old
    per-arm path used `train_design` (observed Z), which would have been wrong for a CDE; this
    is the `_fit_outcome_by_arm` companion lift, for this case only.
  - New `NuisanceEstimates.fold_plug_in_rules_by_level` and `regimes_by_level`.
    `at_level(z)` now swaps `regimes` and `fold_plug_in_rules` with the outcome regression when
    the fit kept them per level.
- **Engine (`tmle.py`).** `_fit_nuisances` builds one regime set per level
  (`self._regimes(data, estimates.at_level(z))`) when a learned rule meets an intermediate, and
  stores them on `regimes_by_level`; the shared-nuisance CDE path then hands each level its own
  rules via `at_level`. Each level's `_fit_single` builds its own `LearnedRuleRecord`, which
  now carries `intermediate_name` and `intermediate_level`; `describe()` appends a sentence
  naming the level ("not the best pair of treatment and intermediate").
- **Rule L4 per level** is a unit witness (longhand refit, pooled, per arm, three arms).

## Composition decisions

| composition | decision | test |
| --- | --- | --- |
| plug-in rule, fold-evaluated | admitted, experimental | W-j1/W-j2/W-j3, label |
| stacked report (cv_evaluation=False) | admitted, experimental | W-j1 bit for bit |
| in sample (cross_fit=False) | admitted, experimental (C5a warning as usual) | W-j1 bit for bit; Gateaux |
| fold targeting | admitted, experimental | W-j1 bit for bit |
| repeats > 1 on rows | admitted, experimental; mean per level | mean of single-split fits at each level |
| known regimes beside it (contrasts) | admitted, experimental (`known_regimes` qualifier too) | W-j1: every name equals the Rule+Static(1) CDE fit bit for bit |
| more than two arms | admitted, experimental (`arms3`) | rule L4 at each level, all arms used |
| outcome_by_arm=True | admitted, experimental | rule L4 per arm per level |
| known weights / id= / known treatment probabilities | admitted, experimental | label tests |
| strata= under the stacked report | admitted, experimental (the known-rule CDE runs there too) | W-j1 bit for bit with a strata stub |
| strata= under cv_evaluation=True | refused by the existing X28 intermediate refusal; remedy stacked report (runs) | refusal test |
| rule learners (blip, weighted_classification) | refused, row 6, new X11 (j2); remedy LearnedRule() (runs) | refusal tests |
| ey_optimal_rule / OptimalRuleValue | refused, row 6, X11 (f3); remedy the learned-rule value at each level | refusal test |
| delta= | row 5 (F27) kept | refusal test |
| bootstrap | row 12 (F27) kept | refusal test |
| omitted-variable bound (every name, incl. known-regime values) | refused by name, X11 (n2); remedy the known-rule CDE bound (runs) | refusal tests |
| simulated_confounding | already refused (engine fit has no identification metadata; method layer cannot spell it) | refusal test |
| E-value | F27 learned-rule refusal kept | refusal test |
| refute | runs, frozen at the level | refute test |
| FrozenLearnedRule | carries `intermediate_level`; replay at its own level runs and reproduces; another level, or no intermediate, refuses (`frozen_level_refusal`, INVALID_DECLARATION); `TMLE.fit(intermediate=)` with a frozen rule refuses before any learner | frozen tests |
| method layer: LearnedRuleValue + PointTreatment(intermediate=) | refused at identify (IMPLEMENTATION_GAP, X11 (j2)); remedy the engine spelling. OptimalRuleValue meets (f3) first, a rule learner meets (j2) first | refusal test |
| CTMLE / DRTMLE | row 1 unchanged | (existing) |

## Deviations from the plan

1. **Refusal table not renumbered.** Row 6 now has two sub-rows: a rule learner with
   `intermediate=` (X11 (j2)) and `ey_optimal_rule` with `intermediate=` (X11 (f3)). The plan
   does not mention the optimal value; I refused it under (f3) rather than admit it untested,
   and widened the (f3) roadmap row ("with an intermediate").
2. **(j2) is wider than the plan's wording.** It holds the rule learners and a method-layer
   estimand (no `ControlledDirectEffect` wrapper for a learned rule exists). The plan puts the
   method layer nowhere; the identify-time refusal names (j2). Readiness: natural extension.
3. **Frozen-rule level guard** (new, not in the plan): a frozen rule of level z replayed at
   level z' would silently estimate the value of the wrong level's rules.
4. **OVB (n2) refusal** is fit-wide (every name of a CDE learned-rule fit, including the known
   regime value beside it), placed after the optimal-rule refusal in `_refuse_learned_rule_bound`.
5. **Record fields.** `LearnedRuleRecord.intermediate_name` / `intermediate_level` are new
   (default None), so non-CDE records and keys are unchanged.
6. **Gateaux check** was cheap enough: the complete-outcome rows of `tests/discrete_law_cde.py`
   form an exact law; an in-sample fit at oracle nuisances gives each level's curve as the
   complex-step derivative of sum_w p(w) Qbar(d(w), z, w), with a total-effect-functional
   control (Z following A) that fails. At level 0 the oracle law has an exact tie in cell w=0
   (0.75 vs 0.75); the fit assigns the lowest code, as asserted.
7. **W-j3 uses the W-j1 stub fit**, not the learner fit: on the learner fit the score of the
   mutated covariate is only 0.005 to 0.006 (epsilon is small), too weak to declare. On the
   stub fit it is 0.026 and 0.048 (declared floor 0.015). The full covariate's score is
   < 1e-10 on both fits.
8. The hard-stop review paragraph in the roadmap ("adds the parts below") was rewritten, since
   its table's only row was (j).

## Witnesses (`tests/unit/test_learned_rule_intermediate.py`, 75 tests)

Fixture law: W1~U(-1,1), W2~Bern(.5), logit g0 = 0.3W1-0.2W2, logit P(Z=1|A,W) = 0.2+0.6A-0.4W1,
logit Qbar0 = 0.2+0.5W1-0.3W2+0.3Z+A(0.1+W1-0.9Z); n = 400, V = 5. The learner's rules at the
two levels differ on 0.36 of the fold-rule entries.

- **W-j1 (reduction).** `LevelStub(0)`: logit = 0.4w1 + 0.3z + a w1, blip sign(W1) at both
  levels. Under fold-evaluated, stacked, in-sample and fold-targeted fits, each level's regime
  densities and fold rules equal the known `Rule(1{W1>0})` CDE fit's, and psi, variance and
  curve are equal **bit for bit** (`==`, `assert_array_equal`). |epsilon| 0.035 to 0.16 (floor
  0.01). Also bit for bit beside `Static(1)` (all three names) and with strata under the
  stacked report (all three names).
- **W-j2 (nonzero).** `LevelStub(0.5)`: rule at Z=1 is 1{W1>0.5}. Stored rules equal
  1{W1>0} and 1{W1>0.5}; they differ on 0.25 of the rows (declared 0.15). Level 1 equals the
  known `Rule(1{W1>0.5})` CDE fit bit for bit; the fit that ignores Z (the level-0 rule at
  level 1) misses it by 0.019 (declared 0.01).
- **W-j3 (mutation).** Fold-average score of H = 1{A=d}1{Z=z}/(g q) < 1e-10 at each level (learner
  and stub fits); without 1{Z=z}/q the score is 0.026 and 0.048 (declared 0.015). Longhand curve
  gives the variance at rel 1e-12; fold values average to psi.
- **Rule L4 per level.** Pooled, per-arm, and three-arm stored fold rules equal a longhand refit
  (`fit_on_rows`) and argmax at (a, z); diagonal = realized rule.
- **Gateaux** (see deviation 6).
- **Refusals, frozen rule, label, record, round trip (save and dumps), retarget,
  `regimes_by_level`.**

Library mutations (scratch, by hand, each reverted): see "Mutation results".

## Open questions for the study design (`learned-rule-intermediate`, not declared)

- Truth per level: refit each fold's rule at (a, z) (rule L4 per level) and integrate
  Qbar0(d^z_v(W), z, W) over W by quadrature; `learned_rule_truth` is not generalised.
- The registered rows must declare `missing=("intermediate",)` (and family P11), or every fit
  reads experimental. The known-rule fold-evaluated CDE cell (plan) would be the first evidence
  for that path; T30 is in sample with missing outcomes.
- The invalid inference control (curve without 1{Z=z}/q) needs a pilot for power.
- Positivity at z: the law's q should stay away from 0 and 1 at both arms.

## Mutation results

Each mutation was applied to the library, `tests/unit/test_learned_rule_intermediate.py` was
run, and the file was restored with `git checkout`. Every mutation was caught:

| mutation | caught by |
| --- | --- |
| M1 `at_level` does not swap the regime set | 12 failed |
| M2 pooled rule at the primary level for every level | 51 failed |
| M3 per-arm rule read at the observed Z (the old `train_design`) | 3 failed |
| M4 no (j2) rule-learner refusal | 2 failed |
| M5 no (f3) optimal-value refusal with an intermediate | 2 failed |
| M6 no (n2) bound refusal with an intermediate | 2 failed |
| M7 no frozen-rule level check | 1 failed |
| M8 no method-layer refusal | 1 failed |
| M9 every level's regimes built from the primary-level nuisances | 12 failed |

## Checks

- New file: 75 passed.
- `tests/unit/test_learned_rule_*.py`, every unit file that greps `intermediate`,
  `test_support_*.py`, `test_rule_and_intervention_declarations.py`,
  `test_simulated_confounding_attributable.py` (123 files): 9,532 passed, 6 failed. Four were mine
  and are fixed: `test_learned_rule_refusals.py`'s data row `intermediate` became
  `intermediate_blip` (X11 (j2)), and the H tie mutation in `test_learned_rule_arms.py` now
  lowers the per-level `best` dict. The two in `test_registry.py` (`ey_known_regime`,
  `ate_learned_rule` have no oracle or evidence row) also fail at 099c064, PR G's known gap.
  Rerun of the refusals and arms files: 158 passed.
- `test_documentation_*.py` and `test_study_provenance.py`: 4,178 passed.
- ruff format and ruff check over the tree are clean; mypy finds no issues in 191 files.
  `sphinx-build -W` gives only intersphinx and site-packages warnings (offline inventories).
  `python -m tests.prose` found nothing new in the touched pages, and `--update` left the
  ledger unchanged.

## Review fixes

Commit `c44b067` on `x11-pr-j`, after `X11-J-impl-review.md` (APPROVE WITH CHANGES).

- **Finding 1 (MAJOR, placebo reference).** `refute.py` gains `_is_learned_rule_level` and the
  request rule `learned_rule_placebo` (`_refuse_learned_rule_intermediate_placebo`), placed just
  before `no_effect_null`. It refuses the placebo of a level-scale name of a learned-rule fit
  with `declares_intermediate(result)`: the learned-rule value, a known-regime value beside it,
  and their stratum aliases. The reason is `IMPLEMENTATION_GAP`, the condition gives the true
  placebo value $E_W E(Y\mid Z=z,W)$ and says it needs its own regression, and the remedies are
  `tests=("random_common_cause", "subset")` or the placebo of a contrast beside a known regime.
  `_placebo_null` also returns `None` there, so no path reads $E[Y]$. The contrast keeps null 0.
  The guard checks the learned-rule level before `declares_intermediate`, because the latter
  reads `has_intermediate`, which `LongitudinalData` lacks (the first ordering broke 96
  capability-row tests). The rule-order pin in `test_capability_row_predicates.py` is updated.
  New `TestThePlaceboWithAnIntermediate` on a strong-Z law
  (`logit Qbar0 = -1 + 0.5W1 + 2.5Z + A(0.1 + W1 - 0.9Z)`, n = 600): the exact placebo values
  are 0.295 and 0.731 against $E[Y] = 0.563$ (teeth, floor 0.1); the level placebo refuses for
  both names at both levels; default `refute(result, estimand=NAME)` refuses; the stratum
  aliases refuse; the contrast placebo runs with null 0 and mean refit near 0; and a control
  without an intermediate still reads $E[Y]$. `test_refute_runs_on_a_level` became a stability
  test run. Mutations: the rule off (generic refusal) fails 6 of 9; the old behaviour in full
  fails 6 of 9. Docs corrected: the `scope-and-refusals.md` sentence and refused-list, the
  `refute` row of the composition table and the frozen-rule paragraph in
  `point-treatment-tmle.md`, the `_learned_rule_reference` and `_placebo_null` docstrings, and
  the evidence row.
- **Finding 2.** `_describe_level` on a frozen replay (`self._frozen()`) says "Every rule holds
  the intermediate at Z = z, where the original fit learned it: the replay reads no outcome
  regression for the rules and holds the frozen rules of that level." The replay test checks
  `again.extra["learned_rule"].describe()`, and that the learned fit keeps its sentence.
- **Finding 3.** `_scores` reads $g(A\mid W)$ and $q(z\mid A,W)$ at each row's arm index, takes
  the rule as the argmax arm of `regimes.values`, and keeps the binary complement bound. The
  solved-score test runs on `_three_arms()` at both levels (score below 1e-16), and a new
  mutation control drops $1\{Z=z\}/q$ over three arms (observed 0.013 and 0.011, floor 0.005).
- **Finding 4.** `hard-stop-review.md` F27 row 6 refusal column now reads "the plug-in rule runs
  (X11 (j)); a rule learner meets the (j2) data refusal".
- **Finding 7.** I split (j2). The roadmap now has (j2) rule learners with an intermediate
  (natural extension), (j3) a study estimand for the fit (no new theory; `study.py` and its test
  cite (j3)), and (j4) the placebo of a level (natural extension: the reference is a regression
  functional of $(W, Z, Y)$ that is constant across permutations, and it needs its own witness).
  I chose the split because the two halves have different readiness labels in the roadmap's own
  vocabulary, and the finding 1 refusal needed a part to cite anyway. B5, the intro sentence
  listing refusing parts, the "now ships" paragraph, `scope-and-refusals.md`, `evidence.md` and
  `point-treatment-tmle.md` follow.
- **Finding 5 (optional), not made.** `outcome_by_level` keeps both levels' regressions on a
  stored result, so clearing `regimes_by_level` in `at_level` would let a later
  `result.nuisance.at_level(other)` pair one level's regression with the other level's rules
  without error. Keeping both regime sets keeps that call correct.
- **Finding 6.** Left for the study step, as directed.

Checks: `test_learned_rule_*.py`, `test_capability_row_{predicates,sweep}.py`,
`test_refute_learned_rule.py`, `test_refusal*.py`, `test_documentation_{links,prose,api,examples}.py`,
`test_simulated_confounding_learned_rule.py`, `test_support_{rows,key,label}.py`,
`test_adaptive_iptw_refute.py`: 6,700 passed and 97 failed on the first run (96 from the guard
order above, 1 the (j3) regex); after the fix the three affected files gave 1,097 passed. The new
file has 86 tests (75 before). ruff format and check are clean over the tree, mypy finds no issues in 191
files, `sphinx-build -W` gives only the offline intersphinx warnings, and `python -m tests.prose
--update` left the ledger unchanged.
