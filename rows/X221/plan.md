# X221 plan: support a survival estimate only where its own target was measured

Rev 4, 2026-12-22

Code read at cleverly-tmle `4940e26b`. Audit finding EFA-038 (S1). X220 (#1253) fixed the same fault
for restricted means, and this plan extends its rule to the risks, incidences and differences.

## 0. Sources and evidence read

No paper is needed: the row changes no estimator, influence curve or interval. The evidence is the
repository's committed study tables.

| source | what it gives |
| --- | --- |
| `tests/studies/point_survival_properties.py:107-177` (`LABELS`), `point_survival_curve_properties.py:207-233` (`ESTIMAND`), `full_refit_bootstrap_properties.py:304-335`, `canonical_full_refit_bootstrap.py:69-90` | the one estimand each calibration cell scores |
| `tests/canonical/*/performance-tests.csv`, `properties.csv` | the names each primary scored, and every verdict |
| [scope.md](scope.md) and its linked audit runs | the finding and the acceptance criteria |

**Confirmed on `4940e26b`** with one fit per row (n = 2,000; seeds 191214, 712, 78026, 78024, 1). Every
reported estimate reads `supported`:

| row | supported now | measured by the row's own studies |
| --- | --- | --- |
| G15, G31.weighted, G31.weighted_per_horizon | 15 of 15 | difference, visit 5 |
| G32.survival_per_horizon | 15 of 15 | difference, visit 5 |
| G31.competing, G32.competing | 24 of 24 | death difference, visit 4 |
| G11.nodes4, G12.nodes4 | 12 of 12 | no Wald risk or difference at any visit |
| G12.nodes4 `ratio()` at visit 4 | supported | no ratio cell with folds |
| G14.three_arm, G14.continuous_time, G14.end_of_study | all | one difference each |
| G31.three_arm, G31.isotonic | all | rule and policy differences at visit 3; two levels |

The last three lines are not in the scope file. They have the same defect, so this row fixes them
([science](../../guide/science.md#defects-found-along-the-way)).

## 1. Scope

**Ships.** Each longitudinal support row states which targets its studies measured. An estimate whose
target is not among them reads `experimental`, with a reason naming what the row did measure. Estimates,
standard errors and intervals do not change.

- **Part A (this plan's first PR):** every row with a curve (`survival`, `competing`, `repeated`),
  and `G14.end_of_study`.
- **Part B (second PR, same mechanism):** the other end-of-study regimen rows. Several rest on one
  contrast (for example `G24.policy.*`, `G34.weighted`, `G40.*`). Part B starts from the inventory
  of section 4, test 1, run over those rows. It does not hold Part A. Where a
  fit evaluates rules on simulated histories (`simulated_rules`), a plan with a rule node stays `rule`,
  whatever it assigns on the observed rows.

**Out of scope.** Point-treatment rows (X239, X240, X271, X273, X287, X288); the guarded engine (X276);
where the G15 shortfall is quoted (X211); clustered reasons (X284); working-model, blip and structural
rows, whose parameters are not regimen risks. No label is upgraded. After PR A the user guide says that
end-of-study fits other than the held design are not yet checked by target; PR B removes the sentence.

**No refusal is added.** An unmeasured target is still computed and reported.

## 2. The rule

Estimand, identification, influence curve and remainder are unchanged, so the linear-remainder check
does not apply. What changes is the evidence claim.

A target is (statistic, regimens, cause, visit, interval type). It is **measured** when a gated,
passing cell or primary test of a study the row cites scored it **on a fit that reaches this row**, or
when a red one did and the row already states that shortfall. Each part matters:

- **Level against difference.** An error common to both arms cancels in the difference, so a calibrated
  difference says nothing about either level. Two calibrated levels do not calibrate the difference
  either, because its variance reads their covariance.
- **Regimens.** Each plan gets a descriptor for each visit t, never its label. The descriptor reads the
  decision nodes 1 to min(t, `data.n_decisions`), because the target at t depends on nothing later and a
  held node stores the observed decision, not the plan. At node k it reads only the rows still in the
  study, `uncensored_through(k-1) & event_free_through(k-1)`, because the others hold a filler code.

  Each node is described first, on the plan after `resolve_plans` has collapsed one-hot densities:

  | node | descriptor |
  | --- | --- |
  | not drawn, one code on every row read | the code: `0`, `1`, `2` |
  | not drawn, several codes | `rule` |
  | drawn (`is_policy_node`, `is_mtp_node`, `is_tilt_node`), and an identity policy, a `ModifiedPolicy` whose pieces are all the identity, a modified policy whose target equals the observed dose on every row, or a tilt that leaves the odds unchanged | `natural` |
  | odds tilt | its factors divided by the first level's, compared to rounding; on two levels, one odds ratio (`x2`) |
  | known stochastic policy; modified treatment policy | `stochastic`; `mtp` |
  | learned, tuned, fitted or unrecognized | a value that matches nothing |

  Then the nodes combine. Equal descriptors collapse to one. Codes and rules together give `rule`.
  Everything else, unequal codes included, is the tuple of node descriptors. A drawn node takes its kind
  from the plan and never from `Plan.values`, which stores the observed arm there. A plan in
  `config.separable` reads `separable(code for each cause by position, first cause)`.

  A tuple changes with the visit, so a tuple target is declared one visit at a time and never interpolated.

  So a studied rule that treats everyone first reads `1` at visit 1, where it is the always plan. A plan
  such as (1, 0) matches only if a study scored that tuple: its weights differ from both constant plans
  (standard error 0.032 against 0.018 for always on G11's law), and one scored rule does not stand for it.
  Descriptors live in a support-only helper; `is_identity_policy` keeps its other readers.

  **Class judgement.** `rule`, `stochastic` and `mtp` each name a class of which the study scored one
  member or a few. The estimator, influence curve and key treat the members alike, and no check compares
  the user's function with the study's. Each row that declares one of them gets a limit naming the
  plan that was studied (section 4.6), and the user guide says the same. A tilt factor is a number, so it must equal a scored factor: x1.5 becomes
  experimental between the scored x0.5 and x2. Interpolating visits has 145 readings behind it; nothing
  comparable exists for factors.

  A difference needs its own pair of descriptors. It may be reversed: this flips the sign of the
  estimate and the curve and mirrors the interval. Arm 1 does not stand for arm 0, whose follow-up
  weights and risk differ. X220 applies the same rule.
- **Cause.** Position in the data's cause order, since that order sets the sequential risk sets.
- **Visit.** The node index. The row key fixes the number of nodes, so an index means the same thing
  in the fit and the study.

**Visits between two measured visits count as measured** for the same statistic, regimens and cause.
This is interpolation, and the declaration and the docs say so. Its basis is the committed record: in the
ten studies whose primaries scored a name at three or more visits, all 145 interior readings passed, and
coverage fell at most 0.009 below the lower end visit (plan review, m2). Visits outside the range are not
measured: one cell at visit 5 says nothing about visit 4.

A passing joint band is **not** evidence for each member. Its critical value is far above 1.96, so it
dilutes one member's error.

**Every kind is checked, `point` included.** A bias common to both arms is a fault of the point estimate
too, and an exemption would call an arm risk supported exactly when its interval is withheld. A `point`
reading matches a declared target of any interval type, since each of them scored the same estimate.

## 3. Targets per row (Part A)

"Study plans" lists the descriptors whose levels were scored; the differences are each against the
study's reference. The implementer checks every line against the artifacts through test 1; the artifact
wins, and any change to this table is listed in the implementation review.

| row | targets |
| --- | --- |
| G11, G12, G13.*, G24.survival.in_sample, G48.in_sample, G48.cross_fitted | levels of 0, 1 and rule; 1 vs 0 and rule vs 0; every cause; visits 1 to 2 (the rule reads `1` at visit 1) |
| G27, G37.*, G38.* | study plans and their differences. In sample and cross-fitted: visits 1 to 3 (the rule reads `1` at visit 1). G37.bounded and G38.continuous: visit 3 |
| G14.survival, G17.survival, G30.survival, G31.survival, G32.survival, G63.held.in_sample | levels of 0 and 1, and 1 vs 0, visits 1 to 5 |
| G44.law_s | levels of 0 and 1, and 1 vs 0, visits 1 to 3 |
| G48.hazard | levels of 0, 1 and 2; 1 vs 0 and 2 vs 0; visits 1 to 3 |
| G49.* | levels of 0, 1, separable(relapse 1, death 0) and separable(relapse 0, death 1), and each against 0; both causes, visits 1 to 3. For separable(relapse 1, death 0) against 0, death starts at visit 2: its visit 1 value is exactly 0 and was not scored |
| G34.survival.* | natural, x0.5 and x2, and both differences against natural, visits 1 to 3 |
| G61.levels, G61.density, G61.classifier | natural and mtp, and their difference, visits 1 to 5 |
| G61.vector | natural and mtp, and their difference, visit 1 |
| G62.three_node | levels of 0, 1, rule and stochastic, and each against 0, visits 1 to 3. Also `stay`, level and against 0: (stochastic, rule) at visit 2 and (stochastic, rule, rule) at visit 3 |
| G62.four_node, G63.multinode.in_sample | study plans and their differences against 0, every visit of the study |
| G63.held.competing | levels of 0 and 1, and 1 vs 0, both causes, visits 1 to 4 |
| G63.held.mtp | natural and mtp, and their difference, visits 1 to 5 |
| G18.stochastic, G18.policy | natural and the study's policy, and their difference, visits 1 to 5 |
| G14.competing, G30.competing | levels of 0 and 1, and 1 vs 0, both causes, visits 2 to 4 |
| G45.mean_model, G45.hazard_model, G68 | levels of 0 and 1, and 1 vs 0, visits 3 to 5 |
| G51.estimated, G51.declared | levels of 0 and 1, and 1 vs 0, visit 5 |
| G24.survival.cross_fitted | difference 1 vs 0, visit 2 |
| G15, G31.weighted, G31.weighted_per_horizon, G32.survival_per_horizon | difference 1 vs 0, visit 5 |
| G55.scaled_var.survival | difference 1 vs 0 and level of arm 1, visit 5 |
| G55.sample_size.survival | difference 1 vs 0, visit 5 (its risk reading is a diagnostic) |
| G31.competing, G32.competing | difference 1 vs 0 for the second cause, visit 4 |
| G14.three_arm | difference 2 vs 0, visit 3 |
| G17.three_arm | differences 1 vs 0 and 2 vs 0, levels of arms 0 and 2, visits 1 to 3 |
| G14.continuous_time | difference 1 vs 0, visit 4 |
| G14.end_of_study | difference 1 vs 0 |
| G16, G31.clustered, G31.clustered_per_horizon | level of arm 0, visit 5 (their labels are experimental already, by status) |
| G31.three_arm | rule vs 0, and stochastic vs 0, visit 3 |
| G31.isotonic | level of arm 1 at visit 2; level of arm 0 at visit 1 |
| G11.nodes4 | Wald: none. Percentile: level of arm 1, visits 2 to 4. Ratio at visit 4, 1 vs 0: risk ratio and survival ratio |
| G12.nodes4 | none. Its restricted means keep their own table |
| G24.competing | difference 1 vs 0 for the second cause, visit 2 |
| G34.competing | x2 vs natural, first cause, visit 3 |
| G61.cross_fitted | mtp vs natural and the level of mtp, visit 5 |
| G63.held.cross_fitted | difference 1 vs 0 and the level of arm 1, visit 5 |
| G63.multinode.cross_fitted | 1 vs 0, and stochastic vs 0, visit 3 |
| G29.g3 | level of 1 for relapse at visits 2 to 4 and for death at visit 4; difference 1 vs 0 for relapse at visit 4 |
| G50.* (point only) | level of arm 1 and difference 1 vs 0 at visit 2, where a gated cell scored them |
| G65.* (point only) | levels of 1 and stochastic, visit 3 |

G11.nodes4's percentile visit-3 level follows from the bracket of visits 2 and 4.

## 4. Code

1. **`_support.py`.** Add a frozen `MeasuredTarget(statistic, regimens, visits, causes, interval, cell)`
   and a field `SupportRow.targets: tuple[MeasuredTarget, ...] | None = None` (`SupportRow` at `:3128`).
   `None` means "not declared" and `()` means "nothing measured" (G12.nodes4), so the code tests
   `targets is None`. Every row with a curve family and the `regimens` family declares its targets, so a
   new one that forgets them fails test 1. G60.*, G62.msm and G66.survival have no `regimens` family. Part B's rows sit on a pinned list of undeclared rows that PR B empties.
2. **`Support` (`:193`).** Add `row_record: Support | None = None` (`repr=False`): the record before the
   target check, set only when that check made the estimate experimental. Every later condition
   (`replay_support`, the sparse-history note, any `replace` of the label) applies to `row_record` too, so
   a reader of it never regains support past a truncation or sparse label.
3. **`qualify_target(record, target, interval)` in `_support.py`.** Returns the record unchanged when the
   label is already experimental, the row has no `targets`, or a target matches. Otherwise returns an
   experimental record that keeps the row and its limits, carries the original as `row_record`, and keeps
   the outcome conditions (as `_qualify_restricted` does). The reason is one sentence per row and
   interval type, so `_summary.py:1230` groups the names under it: "Row G15 measured only the difference
   between static arms 1 and 0 at visit 5, not this estimate." The evidence is empty.
4. **`longitudinal/estimator.py`.** One method maps a reported name to its target through
   `parameter_index` and the plan's descriptor, never by parsing the name. It reads the
   resolved assignment, so it replaces the declaration-based `_static_arm` (`:3243`) for this check. The
   Wald call passes `"point"` when the estimate's status supplies no interval. Apply the check once, after the last step that stamps a
   label (`sparse_history_labels`, `:8287`) and before the bands, to `estimates`, each draw's estimates,
   `unprojected`, and both `components` of a contrast. Components are levels, so they take the level's
   target. `_attach_bootstrap` (`:10220`) checks each percentile record with `interval="percentile"`.
   Replays carry the fitted record through `_with_support_of` (`:14579`) and need no second check.
5. **Derived estimates.** `linear_functional`, `smooth_contrast` (to which it delegates), `ratio_contrast`,
   `with_derived_bootstrap` and `derived_bootstrap` (`inference/results.py`) take an explicit argument that says to combine the `row_record` of each
   checked input. Only the restricted means and `LongitudinalResult.ratio()` pass it, for the Wald and
   the percentile record. Their own target is then checked: X220's table for restricted means, `targets`
   for ratios. No percentile ratio and no odds ratio is measured on the four-node rows. On a row with
   `targets`, an arbitrary `contrast()` reads experimental for both records, even when each input is
   measured, because no cell scored the combination. `LongitudinalResult.contrast` (`:2775`) applies
   this to its result. `incidence_total` combines the checked labels. The
   E-value of a curve reads `ratio()` (`evalue.py:1200`), so it takes the ratio's label.
6. **`_support_rows.py`.** Declare section 3. X220's `RESTRICTED_CALIBRATIONS` stays as it is.
   Each row that declares `rule`, `stochastic` or `mtp` gets a limit that names the studied plan, for G11
   "The rule studied treats at the first decision, then continues if L2 is positive." Today `limits` is
   empty on G11, G12, G13.in_sample, G18.*, G24.survival.in_sample, G27 and G31.three_arm. The new limits
   show in `support.limits` and are listed in the PR as changed output.

No support key, learner, option or saved-result compatibility path changes.

## 5. Tests

New module `tests/unit/test_measured_targets.py`; it joins its CI tier and an area of `tests/docs_map.py`.

1. **Inventory from artifacts.** Each scenario and cell is mapped to the support row its fit reaches, by
   running one small fit per scenario and reading the classification (55 s for every study in the plan
   review). The mapping is committed, and a cheap subset is recomputed in CI. A declared target passes
   only when a gated check that reaches the declaring row scored it, at both ends of a visit range.
   Every curve row with the `regimens` family must declare targets. The undeclared list for Part B is pinned.
   A row that declares `rule`, `stochastic` or `mtp` fails when no limit names its studied plan.
2. **Public fits** with the study helpers, fixed seeds, checking every reported name against section 3:
   G15, both weighted G31 rows, G32.survival_per_horizon beside G32.survival (iterative against one-step),
   G31.competing and G32.competing, G11.nodes4 and G12.nodes4, G14.three_arm, G31.three_arm,
   G61.cross_fitted (only the natural level is experimental), G34.competing (x0.5 is experimental), G29.g3, and
   G11 with plans (1, 0) and (0, 1) (experimental from visit 2; (1, 0) reads `1` at visit 1), G31.three_arm
   with arm 1 declared as a code, a constant rule and a one-hot density (all experimental), G49 with an
   unscored separable arm (experimental), and G34.survival with x1.5 (experimental at every visit), with tilts (2, 0.5, 2) and a tilt of 2 followed by
   codes (both read x2 at visit 1 and are experimental from visit 2), and with the mapping
   `{1: 4, 0: 2}` (reads x2). The natural level and the difference are checked with the studies' own
   declarations on G61.levels, G61.cross_fitted and G63.held.mtp. Every row that licenses `band` keeps a
   supported band on its study fit where it has one today, with G11, G13.in_sample, G27 and G62.three_node
   (its `stay` plan included) named.
   Controls: G14.survival, G30.survival and G31.survival keep all 15 labels; G11.nodes4 and G12.nodes4
   keep both restricted means; G11.nodes4 keeps its two ratios, its percentile levels at visits 2 to 4
   and its percentile restricted mean.
3. **Identity.** Estimates, standard errors, intervals and influence curves are equal, bit for bit, with
   the check switched off.
4. **Variants that must not leak:** regimen labels swapped (`arm0` naming code 1); the reference arm
   reversed (still supported); cause order reversed (the death difference becomes the first cause, so
   experimental); a subset of `horizons`; `result.contrast()` rebuilding a measured difference (experimental);
   a `contrast()` of the measured percentile risks at visits 2 and 4 (experimental); the E-value of the
   measured ratio; the arm-1 risk of G11.nodes4 at visit 4 with its interval withheld (supported,
   since the percentile cells scored that estimate); a truncated G15 arm risk (experimental, `point` reading); components; `curve()`, `to_frame()`, `summary()` and the plots; a replay of G15 past its bound (both
   reasons shown); a repeated fit with patched `targets`;
   save and load.
5. **Mutations, each of which must fail a test:** drop the statistic from the match; drop the cause; drop
   the visit; compare labels instead of codes; compare the regimen kind instead of the descriptor;
   read the whole plan at every visit; read every row, or the held
   nodes; read the declaration instead of the assignment; give (1, 0) the
   descriptor `rule`; test `not row.targets` instead of `is None`; exempt
   `point`; let the restricted means ignore `row_record`; let `contrast()` read it; skip the bootstrap check;
   skip `components`; skip the draws; skip `unprojected`; widen the visit range to every visit; declare
   G24.survival.cross_fitted as its in-sample twin.

Existing tests that pin `supported` on these outputs are updated to the new label, each listed in the PR.

## 6. Studies

None. No fit, interval, law, cell or verdict changes, so no study reruns. Labels appear in no
registered verdict; the implementer confirms it by grep before the PR.

Calibrating the unmeasured targets would return some labels to `supported`. The fits already
produce every name, so one new study could score them all. It is new evidence, not a repair, and
section 9 proposes it.

## 7. Plots and assessment

No new class, method, engine, option, estimand or support-key value, so no new sweep kind or plot matrix
entry. Every operation is **unchanged** in what it runs: it reads `support.label` and the reason. The
curve and forest plots and the E-value show the new label through the paths they use today; test 4 draws
the curve and the forest. `test_sweep_coverage.py` and `test_plotting_result_matrix.py` run as they are.

## 8. Docs

- `docs/user-guide/reading-output.md`, "Read the support label": a difference can be supported while the
  two risks behind it are experimental, and why; "a setup like your fit" becomes "this estimate in a setup
  like your fit"; a visit between two measured visits is covered by interpolation.
- `docs/user-guide/survival.md`, `survival-fitting.md`, `survival-competing-events.md`: any claim about
  labels on absolute risks.
- `docs/technical-reference/inference.md` and `longitudinal-tmle.md` (the four-decision table, `:2371`).
  The text after that table says a restricted mean "requires eligible input risks" and a percentile
  interval "supported input intervals"; both sentences change.
- `docs/user-guide/policies.md` (`:264`, the tilt range the studies reach): a factor between the scored ones
  is experimental on the survival rows.
- `reading-output.md` also says that a withheld interval can leave a supported point estimate, and names
  the class judgement for rules and policies.
- `docs/user-guide/plots.md`, `assessment.md`, `inference.md` and `capabilities.md`, read for label claims.
- Method-evidence pages for each gated row: `point-treatment-survival` and `point-survival-curve` with
  their cross-fit pages, `full-refit-bootstrap-and-derived-contrasts`, `hazard-mtp`,
  `hazard-time-varying`, `hazard-time-varying-multinode`,
  `longitudinal-incremental-interventions-dropout`, `option-stopping-ltmle`, `isotonic-binding`, and the
  sequentially doubly robust and parametric g-formula pages.
- Notebooks whose printed labels move: `longitudinal-survival`, `weekly-outcomes`, `separable-effects`
  and `plots` first; then the slow notebook cells.
- `docs/roadmap.md`: nothing to remove. `tests.docs_impact` gives the final list.

## 9. Order of work and open questions

1. Test 1's inventory reader and the declarations. 2. The check and its call sites. 3. Derived and
bootstrap paths. 4. Mutations and variants. 5. Docs, review, PR A. 6. Part B.

The 0.2.12 release holds cleverly-tmle PRs until the coordinator lifts it. X211 (batch C) edits the G15
limit and X276 the guard dispatch; neither blocks this row. Whoever lands second merges main.

| question | recommendation |
| --- | --- |
| Do bracketed visits count? | Yes, for the same statistic, regimens and cause (section 2). |
| Should Part B wait? | No. It is the same defect, and stays in this row as a second PR. |
| Should a study measure the missing risks? | Yes, as a new row opened when PR A merges. An honest label does not depend on it. |
