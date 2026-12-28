# Batch E | Available methods and the study API

Stage 1, 2026-12-28, library `codex/batch-e` at `1866b62e537`. One review, separate
changes by row. Preserve every fit and preview decision, exception type, code, guard
order, warning condition, numerical result, support and inference label and verdict.
No registry edits, study runs or study artifact updates.

## Current comparison for X277–X279

Rebuilt the inputs from plans `266c64519c86`, `external-review/external-follow-up-audit/probes/A/availability.py`
(`fresh()`, seed 72115197, 960 rows). Called `effect.available_methods()` and
`effect.planned_fits(method=record.name)` for **every** row. A number is an unrestricted
listing and the default total fits. A lowercase key means unavailable, no settings,
and the preview returns the keyed refusal with the method and estimand prefix.
An uppercase key means **listed available but defaults refuse**. Only cells with
brackets carry an existing `only` hint. Brackets give each advertised preview.

| Design | tmle | adaptive_iptw | collaborative_tmle | drtmle | sdr | ipsi | gcomp | ipw | parametric_gformula | riesz_tmle | ep | atmle |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Binary ATE |20|475|100|3170|p|p|p|p|p|730|e|t|
| Three arms vs 0 |20|685|100|4700|p|p|p|p|p|1090|e|t|
| Continuous shift contrast |30|a|v|v|p|p|p|p|p|730|e|t|
| Two visits, never vs always |60|l|b|b|80|80|6|2|4|1480|e|t|
| Two visits, fixed 1.4 vs 2.6 |D|l|b|b|D|D|D|D|4|r|e|t|
| Missing Y |30|530|M|N|p|p|p|p|p|730|e|t|
| Missing Y + shift |S|a|v|v|p|p|p|p|p|730|e|t|
| Event grid, horizons 2 and 4 |130|l|40|50|140|i|13|1|5|u|e|t|
| Two causes, same horizons |250|l|c|c|260|i|25|1|5|u|e|t|
| Separable, horizon 4 |H|l|s|s|h|h|h|h|h|u|e|t|
| Cluster |20|475|C [d10]|3170|p|p|p|p|p|730|e|t|
| Two-phase |70|P|P|P|p|p|p|p|p|P|e|t|
| Case-control |20|P|P|P|p|p|p|p|p|P|e|t|
| BRR, 32 PSUs, strata omitted |20|B|C [d10]|3170|p|p|p|p|p|730|e|t|
| BRR, 16 declared pairs |4|B|C [d2]|L|p|p|p|p|p|146|e|t|
| Real Y, binary ATE |Q [q20/f2]|475|Q [q100/f64]|Q [q3170/f308]|p|p|p|p|p|Q|e|t|
| Cluster + missing Y |30|530|C [d→M]|N|p|p|p|p|p|730|e|t|
| Cluster + real Y |Q [q20/f2]|475|C [dq10/df1]|Q [q3170/f308]|p|p|p|p|p|Q|e|t|
| Missing real Y |Q [q30/f3]|530|M [q→M/f80]|Q [q→N/f309]|p|p|p|p|p|Q|e|t|
| Cluster + known probabilities |10|420|k|3115|p|p|p|p|p|730|e|t|

- `api_redirection` — p needs longitudinal data, a needs treatment arms, l lacks
  longitudinal adaptive IPTW, i needs a decision per node, k has no mechanism to
  select, h/H needs cause-specific hazards, B redirects replicate weights to TMLE.
- `implementation_gap` — v lacks the collaborative score or DR correction for shifts,
  b needs a single baseline treatment and baseline covariates, c needs one event type,
  s lacks separable targeting, r has no Riesz adapter, u lacks audited at-risk stages,
  P lacks the sampling correction outside point TMLE, C lacks reviewed clustered
  selection or outcome-adaptive inference, M lacks the stacked missing-outcome
  contract for default C-TMLE, N lacks cross-validated missing-outcome DR,
  S falls outside both cross-fitted missing-outcome contracts.
- `different_estimand` — e needs ConditionalContrast, D fixes a continuous dose
  without a pathwise differentiable target. `invalid_declaration` — t needs trial
  membership, Q needs declared outcome bounds for cross-fitting, L leaves no
  training rows after excluding both folds.
- d = `CollaborativeTMLEMethod(strategy="derivative")` (no lambdas needed, flat
  `strategy=` fails with `invalid_declaration`), q = `q_bounds=(-3., 3.)` on these
  simulated scores, f = `cross_fit=False`. Direct Riesz is the default representer.
  Explicit `DirectRiesz()` reproduced 730 on binary ATE and Q on real Y, q gave
  730 and f gave `inference_gap` (direct learning needs splitting) on both.
  The other eleven methods take no representer setting.

On the first 16 designs, profiling listing and previews saw zero Python training
calls (`fit`, `partial_fit`, `fit_transform`, `fit_predict`, `train`). Warm listings
averaged 0.015–0.106 ms per design over 50 calls. Repeat with a fail-on-fit spy
and count calls to planners, fold draws and learner construction during listing.
Keep timings diagnostic only.

## X277 — Confirmed, incompatible designs

D, P and B above give five, eight and one false offers respectively per affected
design group (B on both BRR variants). Both direct and analytic Riesz hit P.
The binary regimen control has seven available methods. A shift changes the
question for D. Preserve the four-fit g-formula and ordinary TMLE alternatives.

Shared design for all three rows in `src/cleverly/study.py`: keep the current
functional admission records from `_listed_methods` as the input to both arms of
`IdentifiedEffect._method`. Today they read `available_methods()`. Separate this
gate **before** refining the public records, or new exclusions will pre-empt
option validation and replace engine exceptions. Refine admitted rows only in
`available_methods`, preserving backend, question, order and unbound effects.
Use pure guard results (existing Refusal plus any viable setting choices), with
the engine retaining all raises, logging and warning emission at their current
sites. Never call a planner, evaluate a user rule or build folds in the listing.

Extract the fixed-node decision from `longitudinal/regimen.py:refuse_continuous_assignments`
on the same normalized nodes, retaining policy exemptions. Share the engine-type
test and ESTIMATOR_REFUSAL from `estimators/two_phase.py:design_refusal` and
the adaptive branch of `estimators/tmle.py:_replicate_data_refusal` using
`inference/replicate.py:baseline_refusal`. Reuse the existing method-to-engine
dispatch. Clear `only` on exclusion. Explain design exclusions in
`IdentifiedEffect.available_methods` and `docs/user-guide/capabilities.md`.

Extend `tests/unit/test_causal_study.py:_listing_cases` and its preview test across
the matrix, including denied rows and typed methods. Fixed-dose SDR currently
lists true despite D. Compare structured reasons, alternatives and roadmap,
allowing only the known prefix. Pin pre-change refusal precedence with invalid
overrides, direct Riesz + f (split refusal before P) and adaptive IPTW with two
requested folds before B. Keep the existing X147-F8 projection and g-formula tests.

## X278 — Confirmed, settings on feasible methods

Use the same guard results to compose alternatives before formatting `MethodAvailability.only`
in `study.py:_listed_methods` and `_riesz_availability`. Carry typed settings alongside
the guard that knows the remedy. Intersect constraints, discard blocked choices,
and leave `only=None` whenever defaults pass. Update `methods.py:MethodAvailability`
and the capabilities guide with typed examples. In particular, verify these previews
in `test_causal_study.py:test_each_only_note_names_a_setting_that_previews` and
`test_point_targeting_settings.py` against the default refusal and both summary views.

- H currently has no hint. Share `longitudinal/estimator.py:_refuse_separable`
  and `longitudinal/separable.py` guards. Hazard alone redirects again to one-step.
  `survival_model="hazard", targeting="one_step"` gives 90. On ordinary single
  and competing events it gives 50 and 90, with no restriction on defaults.
- S needs f (4). M takes f (80) or `CollaborativeTMLEMethod(strategy="oat",
  oat_design="per_arm")` (70, point only). N takes f (309). Share TMLE's
  `_refuse_cross_fitted_missing_off_contract`, `_resolve_arm_indexed_missing_contract`,
  CTMLE's `_on_arm_indexed_stacked_surface` and `drtmle.py:_check_drtmle` predicates.
  For missing real Y require f or per-arm OAT with q for M, f alone for DR.
  Cluster + missing requires df (2), since d alone hits M and OAT hits C.
- Replace the separate scale heuristic with the predicate of `TMLE._outcome_scale_refusal`.
  Keep X150-F7 q/f for ordinary real outcomes on TMLE, C-TMLE and DR. Combine
  `riesz/adapters.py:availability` with the direct split guard (`riesz/_refusals.py:R_D1`).
  Offer bounds with splitting for direct learning or explicitly switch to
  `representer=AnalyticRepresenter(), cross_fit=False` (2, or 3 with missing Y).
  No blanket scale hint on adaptive IPTW or splitting hint on default-capable Riesz.
- L takes `DRTMLEMethod(reduced_crossfit="pooled")` (616, predictions can depend
  on the held-out fold) or f (308). Share the positive-PSU cap calculation from
  `learners/crossfit.py:psu_balanced_folds` and two-fold decision in
  `estimators/_strata.py:refuse_untrainable_leave_two_out`. Use the declared
  strata only, without inspecting realized splits or generalizing to all BRR.

Check `_summary/_setup.py` question and methods renderers, `test_setup_summaries.py`
and `summary_fixtures/_setup_readers.py`. Recheck notebook freshness and refresh
only affected tutorial outputs and stamps by the documented notebook procedure.
The real-outcome note occurs in `docs/examples/` cross-fitting, learner-choice,
msm-projections, point-treatment-tmle, sampling-weights and survey-nonresponse.
Also check separable-effects for H. Preserve all estimates and unrelated outputs.

## X279 — Confirmed, clustered C-TMLE wording

In `estimators/ctmle.py:CTMLE._resolve_estimands_for_data`, greedy and per-arm
OAT both say “C-TMLE has no clustered result” and recommend dropping id.
Name the requested strategy, keep the respective selection or outcome-adaptive
reason, `implementation_gap`, F22/X51 and recording site. Retain clusters.
Use the shared eligibility check for derivative and ordinary TMLE, qualifying
needed settings as above. No interval conclusion follows from preview counts.

In `test_clustered_ctmle_methods.py` inspect the exposed strategy and actionable
alternative (missing today), preview d at 10 and paired BRR at 2, ordinary TMLE
at 20 and 4, and check no derivative offer on known probabilities or P.
Exercise both strategy branches and the missing-outcome combination. Update
old message matchers in `test_fold_policy_rules.py`, `_capability_sweep_support.py`
and the clustered test without widening accepted errors. Correct the quote in
`docs/technical-reference/{collaborative-tmle,hard-stop-review}.md`, the point
comparison in `scope-and-refusals.md` and roadmap F22 overview. Leave the
survival search refusal, separate TMLE id guards and historical review logs alone.

## X248 — Already repaired, close

Printed both reports on the renamed quickstart (`make_linear_ate(n=2_000, seed=7)`,
linear and logistic models, in sample). The entire default block in
`docs/user-guide/assessment.md` matches after newline normalization. Eight ran
(seven results and equations solved), zero need attention, six deferred including
learners and three inapplicable. The note calls for explicit checks.
With both flags, seed 21, benchmark discharge_risk and prior_utilization as the
page specifies for this fit, and grid (0, .1) × (0, .5), 13 ran and four did
not. The quoted zero cap movement, three ungraded refutations and benchmark
and bounds pointers match. Simulated confounding also ran. Learners stayed
deferred, distinct from a warning. The page already explains
`result.diagnostics.learners(checks=...)`. Passing `checks=("calibration",)`
returned LearnerAssessment. No stale duplicate in README, quickstart, tutorials,
notebooks or tests. No change or new test.

## X249 — Confirmed, summary columns

On that same fit's question, both `print(effect.summary())` and
`print(effect.summary(detail="full"))` show “Causal question (ate)” and
“Methods” with `method  name`. Five fit, seven do not. Both name TMLE,
collaborative TMLE and DR-TMLE in the bounds-or-in-sample note. Full adds
“Why a method does not fit”. Only `print(effect.available_methods().summary())`
prints “Estimation methods”, `method  fits  name` and “yes, see note” on those
three. Riesz currently says “yes” despite Q.
In `docs/user-guide/reading-output.md`, assign `effect = study.identify(question)`
and show both print calls. Explain the two tables and X150-F7 note, using
TMLE as the example so X278 can add distinct Riesz advice. Replay the page
against quickstart and map each stated column to its rendered table (fails
today for fits). Use `test_setup_summaries.py` and `test_point_targeting_settings.py`
as controls. No renderer changes. README, workflow, quickstart and the
point-treatment notebook comment already use the effect. Stored notes above
belong to X278.

## X254 — Confirmed, fingerprint mismatch

Bound a five-fold `random_partition` (seed 42) via `SplitPlan.from_folds`
and `data_fingerprint` on 80 groups of 11. Unchanged validation returned one
repeat. Reversing each group fixed 80 positions and preserved every grouped
fold. Adding W to the adjustment alone moved no rows. Both raised DataError
claiming every label points to a different unit. Passing 879 rows instead
hit the count check first.
In `learners/crossfit.py:SplitPlan.validate` keep both fingerprints. Say
“The data fingerprints differ. Labels apply by position, so the same row
count cannot establish that the same units occupy those positions.”
Keep fresh drawing and deliberate `plan.unbound()` for verified same units
and order, and all validation. Align `estimators/base.py:TMLEResult.split_plan`,
the analogous resampling comment in `validation/refute.py`, and
`docs/technical-reference/{cv-tmle,scope-and-refusals}.md`. In
`test_split_plan.py` exercise the four cases and unbound same-order reuse.
Review the printed diagnosis against the fixed-position counterexample
(fails today). Retain the binding test without a prose snapshot.

## X256 — Confirmed, delegated result type

Repeated the narration example (seed 72113031, two causes, continuous grid,
horizons 3 and 5, in sample). `IdentifiedEffect.estimate` returned
ContinuousSurvivalResult with 12 rows from `curve()`. Inspected all overloads
and both implementations. In `study.py` add ContinuousSurvivalResult to
the delegated general overload and implementation union, and describe both
continuous survival and MediationResult in Returns. Mediation is already
typed. Preserve the delegated EP overload, all four direct overloads
(dose, mediation, EP and general), direct union and Returns, and
`_run_method` dispatch. In `test_continuous_survival.py` compare the runtime
type to both general overloads and implementations via `typing.get_overloads`
on the unwrapped methods (delegated pair fails now) and retrieve the curve.
Check mypy and both generated API signatures and Returns under warning-as-error
Sphinx, including mediation. No generated page edits.

## X280 — Confirmed, wrong receiver

Quickstart `study.available_methods()` raises AttributeError.
`study.identify(target).available_methods()` succeeds. For SDR on ATE both
preview and estimate give `api_redirection`, prepending
`method 'sdr' cannot estimate ATE: ` to the row condition via
`study.py:_method_refusal`. Correct the example in
`docs/technical-reference/scope-and-refusals.md` and `docs/roadmap.md`, and
the references in `longitudinal/collaborative.py:survival_design_refusal`
and `longitudinal/drift.py:drift_design_refusal`. Qualify “same record” in
the refusal guide, `docs/user-guide/capabilities.md` and
`methods.py:MethodAvailability`. Describe the shared reason and contextual
prefix where applied. Run the documented expression on the public fixture
(fails today), compare structured fields and condition suffix in
`test_causal_study.py`, and check generated docs. No alias or exception change.

For documentation and wording rows, use the failing live comparisons above
as review checks, without permanent sentence pins. Run prose checks on touched
pages and the targeted documentation and notebook checks after implementation.
No restricted support file is needed. No open questions.

## Build departures

- Neither public class has a `plan()` method here. Compare both public
  `planned_fits` entry points, and stop `estimate` at `_run_method` after admission.
- The existing `refuse_continuous_assignments` already checks normalized nodes
  without training or calling a rule. Reuse it directly. The public listing
  refines the functional records after admission so the engine still owns the
  order and text of its refusals. The direct split check stays in `methods.py`,
  which raises R_D1. Only the outcome scale determines the default Riesz note.
- X277 uses `resolve_estimands` for binary outcome requirements, including
  controlled direct effects. Use the default cluster refusal when strata or a
  conditional contrast also rule out the derivative strategy.
- X278 shares the missing natural-course bounds check and the conditional
  log ratio scale check. Exercise all listed methods and their settings against
  real previews for nine designs and both outcome families. Declare the modifier
  domain so EP reaches its method checks.
- Count positive PSUs using the same layout as the fold draw. On 100,000 rows,
  50 warm listings per timing, the best of three averaged 3.39 ms per listing
  for paired BRR and 0.11 ms for binary and missing-outcome ATEs.
- The impact review also calls for explaining `only` in
  `docs/user-guide/methods-learners.md`. The seven offline notebooks whose
  method notes changed need fresh outputs. TWINS downloads its inputs and
  cannot be regenerated offline. Its existing bounds or in-sample advice
  remains correct but lacks the added explanation of `cross_fit=False`.
- A controlled direct effect of a conditional contrast is a further case. The first
  build stopped with an error there, and `main` lists DR-TMLE and collaborative TMLE for it
  although every such fit is refused. The list now gives the engines' refusals, and the
  matrix test holds the case on both scales. Matrix rows whose first refusal is a missing
  outcome scale are checked again with `q_bounds`.
