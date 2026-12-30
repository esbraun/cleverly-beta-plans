<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_013CscbJrJhves7imeu355zq?thread=cmsg_013CscbJrJhves7imeu355zqQyBvSwDcwwzPAYVZXdcJen)_

## What this changes

When nobody at risk in a treatment group has the event at a visit, a longitudinal `LTMLE` fit holds the
risk there at 0. The interval added a variance for that visit, but it could still be too short: with one
to three people at risk it covered 0.56 to 0.87 instead of 0.95 on a fit that read `supported`. The
interval now reaches the error that such a group can hide. It uses the group's share of the estimate and
counts the people who follow the plan, group by group in the order of their weights. With clusters it
also counts clusters.

Point estimates do not change. Intervals of estimates with such a visit get
wider, and no interval gets narrower. The rule that withholds an interval for treatment histories that
nobody has keeps reading the former variance, so it withholds the same intervals.

**Support labels.** The studies `hazard-multinode`, `hazard-time-varying` and `survival-node-bounds` left out
every sample with such a visit. An estimate that reads one, under a support row that rests on these studies
alone, now reads `experimental` instead of `supported`.

**Floors for few clusters.** The study behind the longitudinal floors ran before this change and before
the outcome limits of X337. A wider interval can fail its upper limit on the SE ratio. So 358 of the 364
floors below 40 now read 40, with the status `unmeasured_estimand_plugin` and the reason "floor not
verified for this version". Estimates and intervals do not depend on a floor. The other six are the entries that
can give an estimate a supported label. They were measured in full on this version, and all 912 gated cells pass,
so they keep their number.

Read `src/cleverly/inference/node_variance.py` first.

Row: X353

## Evidence

New study `thin-node-supplement` ([evidence page](docs/technical-reference/method-evidence/thin-node-supplement.md)):
29,800 samples of 2,000 rows on twelve laws. All 37 gates, declared before the run, pass. In samples where a
visit shows no event, the interval covers 0.95 to 1.00 at the gated visit. The former variance covers 0.01 to
0.85 there on the six laws that show the defect. No interval that was withheld is shown again.

The page also reports where the interval still covers too rarely: 0.73 to 0.88 with a wrong hazard model and few
treated rows, or by an earlier visit with one or two people. Where the treated truly have no event, the interval
is 11 times as long as with the hazard known. Such estimates stay `experimental`.

The property check (`tests/canonical/property_differential.py`) reads the 35 cells that the gates of this study
use, not all 86. The other cells carry no verdict, and all of them together took hours.

Recorded studies that stand, each with a row in `tests/canonical/recorded-before.md`:
`boundary-node-ltmle` (all 1,000 primary draws refitted at both versions),
`outcome-floor-targeting` (all 604 draws with such a visit refitted at both versions, no gate turns),
`few-cluster-longitudinal-designs`, `few-cluster-arm-means-cross-fitted-ltmle` and
`few-cluster-floor-cross-fitted-ltmle`.

## Docs

Updated: the longitudinal and inference references, scope and refusals, the architecture invariants, the
roadmap (F31), the user guide pages on inference and survival, and the evidence pages of the six studies.

Docs-waiver: docs/technical-reference/point-treatment-tmle.md: a docstring changed in the shared score module, no point-treatment number moves
Docs-waiver: docs/user-guide/longitudinal-estimators.md: names no rule for a visit without an event
Docs-waiver: docs/user-guide/longitudinal-plans.md: covers histories nobody has, whose rule does not change
Docs-waiver: docs/user-guide/results-assessment.md: links to result methods, whose names and output columns stay
Docs-waiver: docs/user-guide/survival-competing-events.md: explains the questions about competing events, not the interval
Docs-waiver: docs/user-guide/survival-fitting.md: describes fitting choices, none of which this changes
Docs-waiver: docs/development/pull-requests.md: routed by the test tier list alone, whose rules stay
Docs-waiver: docs/development/testing-strategy.md: the tier list gains one module under the same rules

## Checks

CHECKS

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Ln1E4YoY8576mXCYYXRjav
