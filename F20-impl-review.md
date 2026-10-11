# F20 implementation review (missing-outcome PAR/PAF)

Reviewer: implementation reviewer, 2026-10-03. Scope: `git diff agent/beta-x23...HEAD` in
`cleverly-tmle-beta-f20` (693f3add D7, 6642e65c engine, c345e743 study declaration, 4353a76f docs).
No source edit, no commit. Probes (plans dir, single process): `_f20_impl_review_probe.py`,
`_probe2.py` ... `_probe6.py`, `_f20_impl_review_limits.py`, `_f20_impl_review_mut.py` (mutations
by monkeypatch only, no file edit; `git status` clean afterwards).

Verdict: the engine is correct and well witnessed. **One High finding blocks the study run** (the
declared cells do not satisfy the truth-binding gate). Two Medium findings (a capability row that
disagrees with its call, and unregistered band shapes) should be fixed before the declaration is
final. The rest are Low.

## What was verified (no finding)

| check | evidence |
| --- | --- |
| joint route: separate fluctuations, one stack | `_retarget_detailed` runs `["natural_course", *groups]`; the natural-course iteration builds no target (`continue`) and hands `natural_course_mean(...)` (same arguments as the scalar `TargetContext.observed_mean`) to the `mean` context only. Fluctuations recorded as `("natural_course", "mean")` |
| `natural_course` hook | `TargetContext.natural_course: ArmMean | None`; `observed_mean` returns it under missing outcomes. Generic for a future DR-TMLE parent |
| centered rule, cross-covariance | every joint estimate is finished by the `mean` context, rule `centered`; scalar stacked `ey_obs` keeps `second_moment` (test). PAR variance = centered var of `D_obs - D_0` (rel 1e-12); `covariance(["ey_obs","ey0"])` equals the same-row covariance and the exact law moment |
| PAF delta method, zero denominator | shipped `_paf` unchanged; Gateaux test at all 18 support points to 1e-12; remainder test checks the exact delta-method identity in three nuisance cases; `ArmMean(psi=0)` raises the shipped `ValueError`, `par` still builds |
| K >= 3, `reference=` | probe: K = 3, `reference=2.0`, names `par[2.0]`, `paf[2.0]`, band builds; stack test pins the declared reference (M8 witness) and bit identity of every arm mean, in sample and stacked |
| `id=`, `weights=` (in sample) | weighted Gateaux equality under two weight functions; cluster-sum variance with 50 (influence_curve) and 20 (`few_cluster_plugin`) clusters; stacked `id=`/`weights=` refuse before any learner with exact messages |
| continuous PAR with other `q_bounds` | probe at `q_bounds=(-5, 12)` and `(-20, 30)`: joint `ey_obs` equals the scalar fit exactly; `par == ey_obs - ey0`; curve identity holds |
| D7 | replicate closure gets the point fit's tuple; `n_arms` is read from the declared support, so a replicate missing an arm cannot resolve a different name set. Tests (a)-(c) present. No registered study sets `n_bootstrap` (grep) |
| refusals and owners | probes: DRTMLE (both guards, `guard=()` remedy), CTMLE (its own `ctmle_estimand` check first), strata -> X8, bootstrap -> F2, stacked weights/id, `cv_evaluation`, one-step, linear, stacked continuous, stacked `att` (arm-indexed message), missing treatment (X23 gate). All `CapabilityError`, before learners (`NeverFit` pins in `test_natural_course_boundary.py`, exact strings) |
| post-fit readers | E-value on `par`/`paf` (complete and MAR) gives the new sentence, `not_applicable`; explicit `missingness(estimands=["par","ey0"])` refuses; default sweep skips and the row names the skipped targets; bare `tipping_gamma()` refuses instead of substituting; OVB pointer names the arm means and is stripped for a `par` request; simulated confounding keeps F12; refute placebo/subset run; save/load keeps both fluctuations |
| control limits (deviation a) | independent 1,000,000-row oracle fit vs `stack_limit`: treatment_wrong PAR -0.1354 vs -0.1354; observation_wrong -0.1974 vs -0.1968; product_only -0.1249 vs -0.1243; mechanisms_correct -0.0005 vs 0 (SE about 0.001). Accept the exact targeted limits; the plan's first-order numbers read the remainder at the untargeted regression |
| R reference arm via per-arm population-mean path (deviation b) | clever covariate `1{A=a}Delta/(g_a pi_a)` is the arm-mean covariate; in R's two-arm path the two logistic covariates have disjoint support, so the epsilons decouple. Still R's shipped code, documented in `CONFIGURATION["reference_arguments"]` and the page. Accept |
| band labels `attributable_*` (deviation c) | accept; descriptions resolve; the `_ARM` regex gains `par`/`paf`, and no committed property file has a cell starting `par__`/`paf__` (stratified uses `v0_par__...`, which the longest-first regex keeps distinct) |
| no shipped number changes | scalar `ey_obs` and arm-only paths pinned bit for bit (in sample and stacked); complete-data `observed_mean` unchanged; `estimands="all"` keeps dropping `ey_obs`/`par`/`paf`. Every other study's published-table and description test passes except the X23-owned `multi-arm-mar-drtmle` and `composite-missing-drtmle` (artifacts not yet generated on the base branch). No registered study moves |
| tests are witnesses | my two extra mutations (monkeypatched `natural_course_mean` in the joint call): drop the weights -> killed by the weighted Gateaux test; complete-case mask -> killed by `test_each_curve_is_the_gateaux_derivative[ey_obs]`. Implementer's M1-M10 record is consistent with the test bodies |
| study module list | `_required(STUDY)` minus `STUDY.modules` is empty |
| tooling | ruff check clean; ruff format: only the two X23 base-drift files; mypy clean; `python -m tests.prose` no unjudged finding; 217 F20 tests pass at -n 2 |

## Findings

### 1. High: `declared_cells()` cannot pass the truth-binding gate; it will fail after the full run

`tests/unit/test_method_evidence.py::TestPropertyTruthsAreTheDeclaredLawsOwn::test_each_committed_truth_is_the_declared_laws_integral`
is parametrized over every study whose properties module defines `declared_cells`, so
`mar-attributable-tmle` is now in `TRUTH_BOUND`. `_truth_findings` requires (a) the published
`(property, cell)` set to equal the declared set exactly, and (b) `cell.dgp.truth()[cell.estimand]`.

`mar_attributable_properties.declared_cells()` declares one cell per `ReplicationSpec`
(15 cells): `targeting_necessity/targeted`, `missingness_necessity/declared`,
`simultaneous_coverage/attributable_binary`, ... The rows publish `par__targeted`,
`par__untargeted`, `par__declared`, `par__complete_case_control`, `paf__complete_case_control`,
`paf__correctly_specified`, `par__inflated_se_control`, `paf__inflated_se_control`,
`par__shrunken_se_control`, `par__noise_control`, and `<label>__simultaneous_band` /
`<label>__pointwise_joint_control`. And every `dgp` is `SimpleNamespace(name=...)` with no
`truth()` (checked: `hasattr(cells[0].dgp, "truth") is False`). The siblings follow the
"every published cell" pattern (`stratified_tmle_properties.declared_cells`, which declares the
derived calibration controls too, and `multi_arm_tmle_properties`, which uses
`joint_property_cells` for the band pair).

Required fix (before compute; test-side only, moves no data):
- Declare every published `(property, cell)`, including the derived calibration controls and the
  complete-case and untargeted controls, each with its estimand (`par` or `paf`).
- Give each a `dgp` object with `name` and `truth()` returning the scenario's `TRUTHS` dict
  (in-sample L1 for the non-band families). Use `joint_property_cells(label, ...)` for the three
  band pairs (its `JointLaw` and `estimand="max_t"` are what the gate expects).
- Keep `test_property_families_do_not_reuse_a_law_and_seed` green (derived controls share their
  source cell's stream; check how stratified handles the same-stream pairs).
- Add a pre-run unit test that builds rows from `declared_cells()` the way `_rows_from` does and
  from a 2-replication `generate_property_rows(budget=2)` call, and asserts the two `(property,
  cell)` sets are equal. That makes the mismatch visible before the multi-hour run.

### 2. Medium: the `tipping_gamma` capability row says available while the bare call refuses

Probe `_f20_impl_review_probe6.py`: on a joint fit (`ey_obs, ey0, par, paf`) and on
(`ey0, par`), the row reads `available=True`, `status=passed`, `requires_arguments=()`, but
`result.sensitivity.tipping_gamma()` raises the new natural-course `CapabilityError`. The facade
check sits in `_substitute_estimand` (assessment.py ~4325), after the row was computed.
`docs/architecture-invariants.md` ("Availability is authoritative before execution"; "A facade may
not fill in an estimand a fit leaves ambiguous ... otherwise the analysis refuses by name") wants
the row to declare what the call does. The two-arm-mean fit shows the expected shape:
`requires_arguments=('estimand',)` with reason "tipping_gamma answers for one estimand; choose an
explicit estimand from [...]".

Required fix: when `reads_natural_course_mean(result)` holds, the `tipping_gamma` row declares
`requires_arguments=("estimand",)` and a reason that names the natural-course targets and the
tiltable arm names (one spelling with `natural_course_tilt_refusal`). Add a row-versus-call test in
the `TestTheTiltRowsReadTheCallsPredicate` style. Check what `run_all(include_retargets=True)` does
on a joint fit after the change.

### 3. Medium: two new default-band shapes are neither measured nor mapped in the band gate

Plan 2.5 (Q5, finding 11) requires every F20 band shape in RM36's gate, and "a clustered in-sample
joint fit with at least 40 clusters ... map it to the clustered primary scenario's band in the same
gate". The diff adds three `EXACT` entries (binary, binary_cvtmle, three_arm) and a code comment for
stacked K = 3. There is no entry or recorded mapping for:
- the clustered in-sample joint fit (probe: `simultaneous=True` with `id=` builds `SimultaneousBands`);
- the weighted in-sample joint fit (probe: builds a band; RM36 treats `weighted` as its own shape).
The primary weighted and clustered scenarios run with `simultaneous=False`.

Required fix: either add band cells for the weighted and clustered joint fits (cheap in-sample
oracle fits; add to the declaration before the run) or record each mapping with its reason beside
the `EXACT` entries, in the form RM36 uses for mapped shapes. Make the stacked K = 3 mapping
equally explicit (a named mapping, not only a comment).

### 4. Low: the stacked `att`/`atc` refusal advises estimands the natural-course contract refuses

`_ARM_INDEXED_ADMITTED` now always contains `ey_obs`, `par`, `paf`. Probe
(`_f20_impl_review_probe4.py`): a stacked bounded-continuous fit with `("ate", "att")` says
"Request estimands from ['ate', 'ey', 'ey1', 'ey0', 'ey_obs', 'par']", and requesting `par` or
`ey_obs` then refuses ("the cross-fitted estimator requires a binary outcome").
Required fix: add the natural-course names to the admitted list only for a binary outcome; pin the
continuous message.

### 5. Low: an evidence claim cites mutation proofs that are not in the repository

`docs/technical-reference/evidence.md`, `par` row: "ten deliberate mutations, each failing a named
test of these files". The record exists only in `F20-progress.md` (plans dir, never committed).
CLAUDE.md requires each material claim to name a test or artifact. Required fix: reword to name the
in-repo witnesses (M1's `test_dropping_the_cross_covariance_moves_the_standard_error`, the W1/W2
witnesses, the M7/M8/M9 witnesses in `test_attributable_mar_stack.py`) or commit the mutation
record where the repository keeps such records.

### 6. Low: the internal invariant in `observed_mean` is a `ValueError`, which `drop_undefined` swallows for `paf`

`TargetContext.observed_mean` raises `ValueError("observed_mean needs the natural-course ...")`.
`_estimates_for(..., drop_undefined=True)` catches `ValueError` for targets with `undefined_when`,
which includes `paf`. Today no admitted path reaches a fold or stratum slice on the joint route, but
if one did, `paf` would drop silently while `par` raises. The sibling guard in `_estimates_for`
already uses `RuntimeError`. Required fix: raise `RuntimeError` (internal invariant, not a
user-facing undefined value) and update the unit test.

### 7. Low: `evalue("ey_obs")` on a joint fit gives an internal-sounding reason

Probe: `estimand 'ey_obs' has no structured parameter key` (`unavailable`). The new branch tests
`POPULATION_INTERVENTION_TARGETS` only. Required fix: test `NATURAL_COURSE_READERS` and give
`ey_obs` the same `not_applicable` sentence form ("... and ey_obs is the natural-course mean, not a
two-arm contrast"); pin it.

### 8. Low: the tilt rule for a PAR/PAF-only fit and its documented test

Plan 2.6 rule (3) asked for the natural-course sentence when no tiltable parameter is reported. The
code keeps the generic rule-7 sentence ("... A ratio, a regime mean, and an MSM coefficient have no
derived tilt"), which does not name the natural course. `scope-and-refusals.md` adds
"PAR-and-PAF-only fit" to the row that says `TestTheTiltRowsReadTheCallsPredicate` "checks each
kind", but that test class was not extended (only `test_attributable_mar_capabilities.py` checks the
row's reason fragment, and neither entry point). Required fix: extend the test class with the
PAR/PAF-only kind (both entry points and the row), and either name the natural course in the rule-7
sentence or note the deviation in the plan.

### 9. Low: `_bound_dr_condition` hardcodes `A`, `Y` and `g(a0 | W)`

The new branch writes "m(A, W) = E(Y | {missingness} = 1, A, W)" and the product with "a0", while
the sibling branches use `design.treatment`. A design with other column names prints wrong names.
Required fix: use the design's outcome and treatment names; add a test with non-default names.

### 10. Low: weighted and clustered bit identity of `ey_obs` is claimed, not pinned

`evidence.md` `ey_obs` row now says "the MAR intervals cover the ordinary-TMLE fit, with fixed
weights and clusters", and the method page says the joint `ey_obs` equals the scalar fit bit for bit.
The scalar weighted/clustered `ey_obs` has no study of its own, so its interval evidence comes from
the joint weighted and clustered scenarios through that identity. `test_the_joint_ey_obs_is_the_scalar_fit`
covers unweighted rows only. Required fix: parametrize it over `weights=` and `id=` (cheap).

### 11. Info: deviations and study-design notes

- Deviations (a), (b), (c) and (d): accepted (see the verified table).
- `observation_wrong` moves `ey_obs` by only -0.014 at its limit (1,000,000-row fit and
  `stack_limit`); its PAR bias comes from the reference arm (+0.18). Only `product_only` witnesses
  the natural-course failure. The page does not over-claim. The properties docstring calls it
  "both-wrong for the natural-course coordinate", which is true but should add that the cell's
  displacement is carried by the reference arm.
- Study design otherwise sound: truths exact (L1, L3, tilted law for weights of W, cluster sampler
  keeps the marginal law); MC error as planned; pass rules are the shared machinery's; R comparator
  reads `fit$estimates$IC$IC.EY1`, asserts non-null, applies `id=`/`obsWeights=`; payload refuses
  binding response or product bounds (minimum `g pi` is 0.12 on L1 and 0.1125 on L3); seeds
  20262021/20262022 unique; stacked scenarios and the weighted scenario paired by seed owner; red-cell
  policy declared before any run; budget matches the plan.
- Remaining before merge (already in `F20-progress.md`): X20 `ratio("ey0","ey_obs")` test, X18 phase
  J (roadmap F20 row and section out, F5 paragraph and table, cross-references), full fast suite,
  then the single study run and page fill.
