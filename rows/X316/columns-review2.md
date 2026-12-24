Merge after fixes. Both prior findings are resolved in the reviewed diff. No launch clearance.

# X316 repeat review of the mask assertions

2026-12-24. Zero blockers, zero majors, zero minors, zero nits.
Static review of library `b078f391ffa` against the [remediation table](columns-review.md#remediation)
at plans `8d49d7b0fbce`. Scope limited to the changed checks in
`tests/unit/test_curve_levels_masks.py` and their inputs. No Python, fits, tests,
workers or study dispatch. The mutation traces below are by inspection.

## Verified, no finding

* **Major 1 resolved.** After the role and lower-bound checks, the counter compares
  multiplicities across plan, cause, fitted horizon, visit and unit. Each G18 fit
  needs 90 ratios across two plans and 15 horizon/visit pairs. At visit two the
  binary policy excludes 18 untreated rows, leaving 50 untreated and 60 treated.
  The modified policy retains all six observed doses. Deleting the intervention
  level entry at horizon five and visit two leaves 89 entries and fails the roster
  assertion. S3 requires five entries per visit. At visit one the static, rule and
  stochastic counts are respectively 68, 64 and 52.
* Each competing fit requires 28 entries across seven cause/visit pairs, including
  only relapse at four. The arm-zero death read through three requires 18 entries
  across both causes under `NodeRatio.read_by`. At death visit two arm zero has
  100 initial rows less 16 prior events and eight current relapses. Substituting
  the pooled 160 for 76 retains the key but fails the units assertion. Both
  nested replacements operate on frozen dataclasses.
* **Minor 2 resolved.** Each weighted or clustered fit needs 30 plan entries
  and 30 event entries. At visit one arm zero has 36 unit weights and 40 weights
  of 1.5, giving weighted Kish size 96 squared over 126. Its unweighted 38 pairs
  give cluster size 38. Pure-arm pairs give a first-indicator chi-square of 160
  on 79 degrees of freedom, so every prefix requires `plan_clusters`. Later
  visits regroup surviving mass by ID before squaring. The event check uses
  person weights as in `event_units`. With uncensored saturated strata, summing
  the fractional targets preserves both weighted and squared-weighted event
  totals within each stratum. Event-only logs and equal-share substitutions fail
  the roster check.
* The diff changes only the fixture assertions and helpers. No learner, exemption,
  threshold, study declaration, public claim or support change.

## Findings

None. Runtime verification remains separate.
