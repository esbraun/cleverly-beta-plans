# X221 plan: support a survival estimate only where its own target was measured

Rev 1, 2026-12-22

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
  of section 4, test 1, run over those rows. It does not hold Part A.

**Out of scope.** Point-treatment rows (X239, X240, X271, X273, X287, X288); the guarded engine (X276);
where the G15 shortfall is quoted (X211); clustered reasons (X284); working-model, blip, structural
and parametric g-formula rows, whose parameters are not regimen risks. No label is upgraded.

**No refusal is added.** An unmeasured target is still computed and reported.

## 2. The rule

Estimand, identification, influence curve and remainder are unchanged, so the linear-remainder check
does not apply. What changes is the evidence claim.

A target is (statistic, regimens, cause, visit, interval type). It is **measured** when a gated,
passing cell or primary test of a study the row cites scored it on the row's own configuration, or
when a red cell did and the row already states that shortfall. Each part matters:

- **Level against difference.** An error common to both arms cancels in the difference, so a calibrated
  difference says nothing about either level. Two calibrated levels do not calibrate the difference
  either, because its variance reads their covariance.
- **Regimens.** Static arms compare by treatment code, never by label. A difference may be reversed:
  this flips the sign of the estimate and the curve and mirrors the interval. Arm 1 does not stand
  for arm 0, whose follow-up weights and risk differ. X220 applies the same rule.
- **Cause.** Position in the data's cause order, since that order sets the sequential risk sets.
- **Visit.** The node index. The row key fixes the number of nodes, so an index means the same thing
  in the fit and the study.

**Visits between two measured visits count as measured** for the same statistic, regimens and cause.
Lengthening the recursion or the walk is the only thing that changes along the curve, and a study that
passes at both ends brackets it. The package already reads `rr_delta` and `tilt_ratio` as ranges between
measured ends (`option_covered`, `_support.py:1098`). Visits outside the range are not measured: one
cell at visit 5 says nothing about visit 4. A passing joint-band cell over all reported names
also measures each name in it.

**Which kinds.** The rule applies when the estimate shows an interval (`wald`, `wald_t`, `bootstrap`,
`derived`). An estimate whose status already withholds the interval keeps its `point` reading.

## 3. Targets per row (Part A)

"All" means both statistics, every regimen and every cause the study declared. The implementer checks
every line against the artifacts through test 1 before relying on it; the artifact wins.

| row | targets |
| --- | --- |
| G11, G12, G13.*, G14.survival, G17.survival, G30.survival, G31.survival, G32.survival, G27, G37.in_sample, G38.in_sample, G44.law_s, G48.*, G49.*, G61.levels, G61.density, G61.classifier, G61.vector, G62.three_node, G62.four_node, G63.held.in_sample, G63.held.competing, G63.held.mtp, G63.multinode.in_sample, G24.survival.*, G34.survival.* | all, every visit |
| G18.stochastic, G18.policy | all, visits 1 to 5 |
| G14.competing, G30.competing | all, visits 2 to 4 |
| G45.mean_model, G45.hazard_model, G68 | all, visits 3 to 5 |
| G51.estimated, G51.declared | all, visit 5 |
| G15, G31.weighted, G31.weighted_per_horizon, G32.survival_per_horizon | difference 1 vs 0, visit 5 |
| G55.*.survival | difference 1 vs 0, visit 5; the arm-1 risk only if a gated check scores it under the rule |
| G31.competing, G32.competing | difference 1 vs 0 for the second cause, visit 4 |
| G14.three_arm | difference 2 vs 0, visit 3 |
| G17.three_arm | differences 1 vs 0 and 2 vs 0, levels of arms 0 and 2, visits 1 to 3 |
| G14.continuous_time | difference 1 vs 0, visit 4 |
| G14.end_of_study | difference 1 vs 0 |
| G16, G31.clustered, G31.clustered_per_horizon | level of arm 0, visit 5 (their labels are experimental already, by status) |
| G31.three_arm | difference of a known rule vs arm 0, and of a known stochastic policy vs arm 0, visit 3 |
| G31.isotonic | level of arm 1 at visit 2; level of arm 0 at visit 1 |
| G11.nodes4 | Wald: none. Percentile: level of arm 1, visits 2 to 4. Ratio at visit 4, 1 vs 0: risk ratio and survival ratio |
| G12.nodes4 | none. Its restricted means keep their own table |
| G24.competing | difference 1 vs 0 for the second cause, visit 2 |
| G34.competing | difference of the odds-doubling tilt vs the natural course, first cause, visit 3 |
| G61.cross_fitted, G63.held.cross_fitted | difference and the level of the intervened regimen, visit 5 |
| G63.multinode.cross_fitted | differences of always, rule and policy vs never and the level of always, visit 3, each only if its cell is gated |
| G37.cross_fitted, G37.bounded, G38.cross_fitted, G38.continuous | the declared labels, visit 3 |
| G50.*, G65.* | point kind only, so the rule does not apply; declared as such |

G11.nodes4's percentile visit-3 level follows from the bracket of visits 2 and 4.

## 4. Code

1. **`_support.py`.** Add a frozen `MeasuredTarget(statistic, regimens, visits, causes, interval, cell)`
   and a field `SupportRow.targets: tuple[MeasuredTarget, ...] | None = None` (`SupportRow` at `:3128`).
   `None` means the whole curve was measured. `cell` names the artifact row that measured it.
2. **`Support` (`:193`).** Add `row_record: Support | None = None` (`repr=False`): the record before the
   target check, set only when that check made the estimate experimental.
3. **`qualify_target(record, target, interval)` in `_support.py`.** Returns the record unchanged when the
   label is already experimental, the row has no `targets`, or a target matches. Otherwise returns an
   experimental record that keeps the row and its limits, carries the original as `row_record`, keeps the
   outcome conditions (as `_qualify_restricted` does), and reads, for example:
   "Row G15 did not measure this risk of static arm 0 at visit 5. It measured the difference between
   static arms 1 and 0 at visit 5." The evidence is empty.
4. **`longitudinal/estimator.py`.** One method maps a reported name to its target through
   `parameter_index`, never by parsing the name. Arms read the generalized `_static_arm` (`:3243`),
   extended from binary to any level code; other plans read their regimen kind.
   Apply the check once, after the last step that stamps a label (`sparse_history_labels`, `:8287`) and
   before the bands, to `estimates`, each draw's estimates, `unprojected`, and both
   `components` of a contrast. Components are levels, so they take the level's target.
   `_attach_bootstrap` (`:10220`) checks each percentile record with `interval="percentile"`.
   Replays carry the fitted record through `_with_support_of` (`:14579`); `replay_support` must keep
   `row_record`. `_replayed_history_labels` (`:14528`) rebuilds a label, so it applies the check again.
5. **Derived estimates.** `combine_support` (`_support.py:320`) reads `row_record` in place of a checked
   input only for the two restricted-mean kinds and for `LongitudinalResult.ratio()`, whose own target is
   then checked (X220's table for restricted means, `targets` for ratios). An odds ratio has no cell on
   the four-node rows. Every other derived estimate (`contrast()`, `incidence_total`, E-values)
   combines the checked labels, so an unmeasured input makes it experimental.
6. **`_support_rows.py`.** Declare section 3. X220's `RESTRICTED_CALIBRATIONS` stays as it is.

No support key, learner, option or saved-result compatibility path changes.

## 5. Tests

New module `tests/unit/test_measured_targets.py`; it joins its CI tier and an area of `tests/docs_map.py`.

1. **Inventory from artifacts.** For every row in Part A, read the cited studies' `performance-tests.csv`
   and `properties.csv` and the studies' own estimand maps. Every declared target must point to a gated
   check that scored it. Every row with `targets=None` must have a scored check for each statistic,
   regimen and cause at its first and last visit, or a joint-band cell. A new curve row that
   declares neither fails.
2. **Public fits** with the study helpers, fixed seeds, checking every reported name against section 3:
   G15, both weighted G31 rows, G32.survival_per_horizon beside G32.survival (iterative against one-step),
   G31.competing and G32.competing, G11.nodes4 and G12.nodes4, G14.three_arm, G31.three_arm.
   Controls: G14.survival, G30.survival and G31.survival keep all 15 labels; G11.nodes4 and G12.nodes4
   keep both restricted means; G11.nodes4 keeps its two ratios and its percentile level.
3. **Identity.** Estimates, standard errors, intervals and influence curves are equal, bit for bit, with
   the check switched off.
4. **Variants that must not leak:** regimen labels swapped (`arm0` naming code 1); the reference arm
   reversed (still supported); cause order reversed (the death difference becomes the first cause, so
   experimental); a subset of `horizons`; `result.contrast()` rebuilding a measured difference;
   components; `curve()`, `to_frame()`, `summary()` and the plots; a truncation replay; a repeated fit;
   save and load.
5. **Mutations, each of which must fail a test:** drop the statistic from the match; drop the cause; drop
   the visit; compare labels instead of codes; let `combine_support` ignore `row_record` for restricted
   means (they lose support); let it use `row_record` for `contrast()` (it gains support); skip the
   bootstrap check; widen the visit bracket to every visit.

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
  two risks behind it are experimental, and why.
- `docs/user-guide/survival.md`, `survival-fitting.md`, `survival-competing-events.md`: any claim about
  labels on absolute risks.
- `docs/technical-reference/inference.md` and `longitudinal-tmle.md` (the four-decision table, `:2371`).
- Method-evidence pages for each gated row: `point-treatment-survival`, its cross-fit page,
  `point-survival-curve`, its cross-fit page, `full-refit-bootstrap-and-derived-contrasts`.
- Notebooks whose printed labels move, `longitudinal-survival` first; then the slow notebook cells.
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
