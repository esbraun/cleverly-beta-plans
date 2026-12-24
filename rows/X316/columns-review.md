Needs another review after the mask assertions are strengthened. No launch clearance.

# X316 study columns and mask review

2026-12-24. Zero blockers, one major, one minor, zero nits. Static review of library
`34e8fdc4647`, `560ec7e061f`, `610c42556c5` and `1bd6d617751` against plans
`ca69a76d4ad5`, [width plan](width-plan.md) §§2–4, 7–8, [review](width-review.md)
and [incident](early-fit.md). S and U mean tests/studies and tests/unit, L means
src/cleverly/longitudinal. No Python, fits, tests or dispatch. Mutation examples
below follow from the assertions. No claim of runtime success or historical retention.

## Verified, no finding

* S/point_survival_common.py:540–666 retains the family, training, weighted fallback
  and class order. Constructor arguments are stored unchanged. On held static plans
  L/sequential.py:4095–4189 uses W and actual L history on followers. The two binary
  L columns at visit three multiply eight possible W rows by four, yielding 31 after
  removing the intercept. Earlier widths are 7 and 15. A three-level reference-coded
  treatment with the same input count gives 23. U/test_curve_levels_columns.py:20–139
  compares independent grids, held-out predictions and clones. Assignment gets 7.
  Evolving retention requires the visit, distinguishing 23 overall at one from 31
  within arm at three. Neither mechanism supplies Q or hazard evidence.
* S/point_survival_properties.py:261–302 routes the actual law through both Q slots,
  including no-L weighted, clustered, competing, continuous and terminal cases.
  G17 primary and property paths use that design with five folds. G32 survival uses
  the matching default and its properties pass through the curve factory. L/estimator.py
  excludes outer splits from the log. The L4 option-stopping helper also uses the
  binary survival default. The isotonic learner is a different class. No orphan
  zero-argument constructor for this CellMeans, class-based credit, changed controls,
  new default library, certification, support rule or exemption.
* S/point_survival_policies_properties.py:75–91 gives both G18 slots one block,
  15 or 47 overall and 7 within. L/regimen.py:1004–1030 keeps observed dose five
  under minus one and drops zero-density stochastic followers. S/point_survival_hazard_properties.py:155–203
  and S/point_survival_curve_properties.py:302–326 retain 15/7 for competing hazards,
  5/4 or 6/4 for additive hazards. The conservative product rule survives.
  The zero-weight stack check is a declaration check only. Live selecting-stack
  coverage remains part of the later adaptive stage, which is on hold.
* S/survival_node_bounds_properties.py:207–220 corrects the two binary-W necessity
  slots to 3. The exact fixture checks convergence and the same 0.604 displacement
  as U/test_survival_node_bounds_design.py:127. The calibrated mean still has
  width 2 in the design table. No G45 necessity entry supplies a design.
* The X237 preflight reads summary tables via S/longitudinal_width_counts.py:126–202
  and U/test_measured_target_inventory.py:607–609,644–654. These and the two width
  CSVs survive .lean-checkout. Grouped CSV inspection agrees with one G14.three_arm
  target and two pairs each at 15 and 23. The 1,600 draws and .995 are historical.
  Only that auxiliary count is invalidated. No numerical input to the seven owner
  studies or X237 simulations changed. Preserve manifests and verdicts subject to
  paired verification. No new transitive study module, R source or container change.
* Fixtures use direct fits on enumerated data, no checkpoint worker or study draw.
  The retired stream is absent here. Keep fit execution on GCP under the separate
  review gate. Tier integration is tracked separately. At this pin U/test_test_tiers.py:36–46
  requires both files listed. Use ONCE for curve_levels_columns (study declarations
  and census) and EVERY_WITH_STUDY_IMPORTS for curve_levels_masks (live library
  behavior). No change to plots, assessments, public APIs or refusal text.

## Findings

1. **Major. U/test_curve_levels_masks.py:120–176. Missing ratios can escape the
   plan and hazard checks.** Removing just the baseline policy's level ratio at
   visit two leaves both global sets intact. Removing all competing level ratios
   leaves every cause/visit represented by risk and event rows, so the 7-column
   branch never runs. Even when present, substituting pooled risk for arm-zero
   level units also passes. Removing the S3 rule at one visit leaves its name at
   other visits. Compare exact multisets of plan, cause, fitted horizon, visit
   and unit before checking values. Require each policy node's three units,
   shared hazard risk and event units and one level ratio per contributing plan.
   Check the competing level count against the arm-specific risk set after
   excluding prior causes at that node, including relapse alone at four. Retain
   the absent-death and horizon-three checks. Exercise deletion of a single
   ratio and substitution of pooled for arm-specific units.
2. **Minor. U/test_curve_levels_masks.py:103–116. The weighted check can be
   vacuous.** With only event ratios remaining, width 7 passes and the Kish
   assertion is skipped. The clustered sibling accepts any one cluster suffix.
   Require the expected plan-row keys before comparing Kish units and pin at
   least one known unequal-share plan's cluster unit and count from grouped
   fixture masses. The general cluster tests in U/test_design_width_longitudinal.py
   cover the engine separately.

## Remediation

Library `b078f391ffa7d605a0bcc2f1682dc98267e94f1c` on `codex/x316-risks` changes
only U/test_curve_levels_masks.py. Both findings await independent repeat review.

| Finding | Library commit | Change and verification |
| --- | --- | --- |
| Major 1 | `b078f391ffa` | Compare exact multiplicities by plan, cause, fitted horizon, visit and unit before checking columns and units. Reconstruct both G18 follower sets and per-level minima, all three S3 masks and each competing arm after earlier causes leave. Pin relapse alone at four and both causes through three for the arm-zero death read. Negative controls delete one intervention level ratio and substitute the pooled death risk count for arm zero. |
| Minor 2 | `b078f391ffa` | Require both arms at every visit of every fitted horizon, including their event ratios. Compute weighted Kish counts on the fixture followers and clustered counts after grouping their mass by ID. The first follower indicator separates the two-person clusters by arm at every prefix. Reconstruct effective minority counts using the uncensored saturated strata, where both weights and squared weights are constant. |

Ruff check (one comparison reordered), Ruff format check and git diff --check passed.
No Python, tests, fits, studies or dispatch. The controls are unexecuted. No change to
the evidence, scope, support rules or launch gate.
