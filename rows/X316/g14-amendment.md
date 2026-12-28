# X316 G14 historical width amendment · 2026-12-27

**Corrected per [review](g14-review.md) for G14 implementation only. The hold stays.** [Eric's decision](g14-decision.md#erics-answers-2026-12-27)
permits one exception to [plan rev 4 §§1, 9](plan.md) and the frozen deployment
boundary in [width-plan §4](width-plan.md). This proposal changes no baseline yet.
No registration, launch, adaptive implementation or merge. G51 and new levels
are separate. The independent review of the finished change is still required.

## Exact additional answer

Keep the old answers. Apply this additional predicate to **each past-limit read**
of an estimate, before deciding which ratios remain open. Here `t` is its resolved
`Target`, `plans` its ordered contributor descriptors through the target visit,
`fit` the actual contributor and `r` its node read, with both horizons preserved.
Resolve plan identity from the fitted plan, never its display name or array position.

    before.row == r.row == "G14.three_arm"
    and (kind, interval) == ("wald", "wald")
    and (t.statistic, t.visit, t.cause) == ("difference", 3, 0)
    and t.regimens in (("2", "0"), ("0", "2"))
    and plans == t.regimens
    and r.plan == fit.regimen.label and fit.descriptor in plans
    and fit.cause is None and r.cause is None and r.cause_index == 0
    and r.role == "outcome" and r.shared is False
    and r.visit == 3 and r.fitted_horizon == 3 and fit.horizon == r.horizon == 3
    and r.unread is None and not r.lower_bound
    and 0 < r.columns <= 31
    and ((r.unit == "plan_rows" and r.units >= 348 * (1 - 1e-9))
         or (r.unit == "events" and r.units >= 164 * (1 - 1e-9)
             and r.units >= 4 * r.columns))

These are logical fields to carry or validate at construction. Require complete,
consistent identities, known integer non-intercept width and finite units.
The two alternatives select the unit of **one** read. Require both row and event
checks on each terminal arm, using that regression's own columns and units.
Never pool across arms or let a missing mate count as a pass. Keep all earlier
checks. Ordinary inside means `columns / units <= .02 * (1 + 1e-9)` here.
Plan rows are effective followers. Event units are four times the smaller
effective event and non-event counts (41 at 164). The exact one-per-column
floor for the new credit is redundant at 31 since 124 < 164 even with tolerance.
Keep the exact study floor separately from the existing tolerant live matcher.
No change to generic thresholds or old matches.

Only widths **24–31** gain eligibility. At 23 or below the old visit-3
pairs already cover every new match, with identical minima and tolerance.
At 24 on 500 rows with 100 minority events both ratios exceed .02 and
the old caps fail. Both new answers apply. Only a previously supported
pre-width estimate with no remaining open read can return to supported.
This applies to future fits too. No sample-size, study-ID or learner gate.

No new credit for arm risks (including components), another pair, ratio,
other cause, earlier or later visit or horizon, pooled or shared regression,
hazard, mechanism, continuation, another row, split fit, bootstrap, band
or other instrument. Point and suppressed-interval behavior stays as before.
No new measured target, inference status, estimator, interval, warning or
regularity claim. All existing restrictions including nuisance rates remain.

## Evidence and its reach

Library paths below use `42b6aabcc3b3075e6deeb0a48a461db03fb56e9f`.
`S` means `tests/studies`, `A` means `tests/canonical/point_survival`.
Census paths are relative to **plans commit
`dd68127d496a365fa6e056478ef0df770f916b84`, `rows/X316/width-census/`**.
`meta/final.json` pins `meta/report.json` and `meta/ledger.json` by SHA256.
Both hashes match. The only blocker is `deployed`. Retain the [width](g14-width-review.md)
and [confidence](g14-evidence-review.md) reviews and [first stop](census-attempt.md).

* `S/point_survival_properties.py` binds `three_arm_t3` to
  `ate_regimen[arm2 vs arm0 @ t=3]`. `S/longitudinal_width_cells.csv`
  has one G14.three_arm Wald/Wald entry, `point-treatment-survival`,
  `interval_calibration/three_arm_t3__correctly_specified`, 1,600 draws,
  0 inside, .995 kept historically. `S/longitudinal_width_designs.csv`
  records the four old caps below. `A/properties.csv` gives a passing positive
  and passing noise and shrunken-SE controls. `A/property-replicates.parquet`
  gives IDs 0–1599, n=2,000 each, zero failures, truth −0.06651745003361109,
  1,516 covered (.9475), 1,080 rejecting zero (.675), mean SE / empirical
  SD .993609. The CSV gives the coverage interval [.93144, .96082] and
  SE-ratio interval [.95130, 1.04002]. These are archived results on all draws.
* `shard-{base,head}-NNNN/IIII.json.gz` (four-digit ID i in shard
  1 + i mod 6), `value.capture.key`, `views.report`, `views.repeat`,
  `catalog` and `nodes` identify the in-sample iterative survival TMLE,
  three static arms, the actual ordered reads and their masks. Both terminal
  Q fits ran on every ID. Head has unshared single-outcome reads with null
  cause label, position zero and fitted and read horizon 3. The widths
  through that horizon are 7, 15, 31. `S/point_survival_common.py`,
  `CellMeans` and `THREE_ARM`, explain why. Eight baseline strata and two
  evolving binary covariates give 8 × 2 × 2 − 1 = 31 offered columns.
  Counting those covariates as one three-level block gave 23.
* `meta/report.json` fields `historical_designs`, `empirical_candidates`,
  `cap_links` and `ledger` agree with recomputing from head reads.
  Take the smallest raw units across past-limit reads in each group per ID,
  rank ascending within group (ties in ID order, absent last), then rank IDs
  by their smallest rank, breaking ties by ID. Set aside eight only for
  construction, floor remaining minima to hundredths and check all 1,600.

| Outcome at horizon 3 | Old columns | Earned columns | Raw retained minimum and witness ID | Minimum used |
| --- | ---: | ---: | --- | ---: |
| Visit 2 events | 15 | 15 | 432.61841008797313 on 1054 | 432.61 |
| Visit 2 plan rows | 15 | 15 | 448 on 300 | 448 |
| Visit 3 events | 23 | 31 | 164 on 580 | 164 |
| Visit 3 plan rows | 23 | 31 | 348 on 90 | 348 |

The head catalogs give terminal rows 443–569 for arm 0 and 341–454
for arm 2. Both fall short of 31/.02 = 1,550. Even two disjoint arms
alone cannot each have that many of 2,000 people. Neither old terminal
cap answers 31. The four earned pairs dominate the old pairs numerically
at the measured nodes. Keep the old registry for its wider timing domain.

`meta/report.json` (`results`, `ledger`, `both_final`, `losses`,
`constant_paths`, `no_regressions`) gives zero losses, constants, empty
fits, inside draws or event-floor misses. Historical rounded, former raw,
corrected empirical and restricted proposal each retain **1,592/1,600**,
exactly the required 99.5%. The limits were set so that all but eight of the 1,600 fits qualify. Corrected widths under frozen deployment
retain **0/1,600**, failing every ID. Both report passes exited 2
([decision record](g14-decision.md#reproduction-and-custody)).
The other four readings miss exactly these arm-2 cases under the proposal.

| ID | Visit 2 open | Visit 3 open |
| ---: | --- | --- |
| 84 | 446 rows | |
| 97 | 427.41551613090496 event units | |
| 124 | | 156 event units |
| 305 | | 341 rows |
| 986 | 445 rows | 344 rows |
| 1364 | | 156 event units |
| 1417 | 419.0385374271666 event units | |
| 1585 | 445 rows | |

**What the fits cannot establish.** Only 2 minus 0 was scored. Reversing
negates the difference and influence curve, preserves SE and uses the same
two regressions. The reverse is a projection, with no independent calibration.
Only 31 was observed at the terminal head node. Widths 24–30 follow the
existing monotone design rule. The common minima are separate marginal
bounds. Arm 2 had (rows, event units) (348, 220) on ID 90 and (374, 164)
on 580. No measured terminal pair attained (348, 164) together. Arm 0
never fell below 443 rows or 252 event units. Applying both minima to
either arm, especially together, extrapolates beyond direct observation.
The fits cannot justify a claim of calibration at those boundaries, for
another law or size, or for any particular nuisance learner. They also
cannot test the necessity of keys that never varied, such as shared status.
Those keys restrict use to the measured design.

`meta/ledger.json` joined by shard ID to the Parquet (exclude two smoke
records) gives identical base/head confidence records. At .05 current
endpoints cover 1,517 times (+4, −3) and exclude zero 1,075 times (−5).
Keep all 12 crossings including ID 44 and `tests/canonical/recorded-before.md`
for `point_survival`. The Wald key does not identify the current scale.
Actual scale and current p-values were not saved. No new interval calibration,
comparator evidence or independent replication follows from the recount.

## Wording for users

> For the visit-3 risk difference between static arms 2 and 0 in either
> direction, the three-arm study measured 2 minus 0 on simulated samples
> of 2,000 people. For Wald inference we allow each arm's separate visit-3
> outcome regression for that horizon up to 31 columns, with at least
> 348 effective plan rows and 41 effective events or non-events, whichever
> is fewer. Both limits apply. Every fit in the study had 31 columns at visit 3. No
> smaller width was tested, and no fit was at both limits at once. Both limits come from arm 2. Arm 0
> never had fewer than 443 plan rows or 63 events. The opposite direction is the same number with its
> sign changed, and was not studied separately. The limits were set so that all but eight of the 1,600 fits
> qualify. The regressions at visits 1 and 2 keep their tighter limits. Here arms 2 and 0 are the
> third and the first treatment level in the data's order. This exception does not cover either arm's risk alone. The recorded
> study used an earlier interval calculation. Support does not guarantee
> coverage on your data. You choose and validate your nuisance fits.
> Use the assessment tools to check them.

## Implementation after review

Paths here are under `src/cleverly` unless prefixed otherwise.

1. In `longitudinal/_target_descriptors.py` reuse `reported_targets` and
   `fit_descriptors`. In `longitudinal/estimator.py` pass the map built at
   `_checked_targets` and actual contributor identities to `_FitWidths.label`
   and `ratios`. Resolve each component separately. Preserve contributor
   order and the original `NodeRatio.horizon` from `longitudinal/_node_widths.py`
   `NodeWidths.read/of` alongside the reading fit's horizon. Today the
   conversion keeps only `fit.horizon` and a shared flag. Carry the node cause
   position and resolved plan with the read. Validate both unit records
   before filtering to past-limit ratios. Withhold extra credit on ambiguity.
   Do the mate check once, when the reads are built and before filtering. A mate
   inside the ordinary limit counts as present and passing. Store the outcome of the check on the estimate
   scope. Later steps read that outcome and never infer a missing mate from the past-limit list.
2. In `_support.py` store immutable estimate scope on `WidthLayer`, pass
   it through `with_width`, `under_width` and same-estimate replay including
   `longitudinal/estimator.py::_with_support_of`. Preserve all raw past-limit
   reads even when answered. In `combine_support` and derived views in
   `inference/results.py` recompute for the output's own target and shown
   instrument. Never inherit a parent's answer. Unknown scope gets no extra
   credit. Check repeats, unprojected views and post-fit relabelling.
3. In `_studied_widths.py` add a separate immutable scoped table with the
   two terminal pairs. In `_design_width.py` extend `RegressionWidth` or
   its accompanying context and have `open_regressions` try the predicate
   above alongside the old answers, using `_answers` for tolerance.
   Leave `StudiedDesign.answers`, `LONGITUDINAL_DESIGNS` and
   `_support_rows.py::STUDIED_DESIGNS` intact. Their later-node matching
   would leak a row-wide replacement. Keep `_support_rows.py`'s measured
   difference unchanged. Tailor `width_limits` for G14 and mirror the
   wording in `docs/technical-reference/inference.md`, `longitudinal-tmle.md`
   and `method-evidence/point-treatment-survival.md`.
4. Preserve `S/curve_levels_recount.py` v2 `check_history`, `derive`,
   `_scope`, `_overlay`, `_compare_views` and `audit` at their original
   pins as the adverse control. Keep both existing CSV slices as the
   historical and generic registry reference. Add a versioned scoped
   companion to `S/longitudinal_width_designs.csv` and a matching cell
   ledger beside `S/longitudinal_width_cells.csv`. Include full keys,
   source, raw witnesses, empirical links, ID decisions and separate
   frozen and amended counts. In `S/longitudinal_width_counts.py`
   `scored/collect/derive` join this one existing source once and check
   both tables bidirectionally. Derive the amended share from actual
   live answers on original full-precision captures. Never copy .995
   from the proposal or feed this cell through the shortened walk.
   Keep a compact lossless fixture of the required reads and views with
   source hashes for offline tests. No study regeneration or restamp.

**Baseline transition.** First require a clean independent scope review.
Keep B `db5a9683934d` (old widths), P `4332c5dfc772` (corrected widths,
frozen caps), verifier `8f693ae556ce` and the failed census immutable.
After implementation passes the checks below, pin the reviewed amended
library commit and its actual label matrix as the starting point for later
X316 level-only comparisons. Record both B → P and P → amended alongside
B → amended. Only the two scoped directions may regain support against P.
Require zero label differences against B on the census. Keep the future
24–31 expansion explicit even though that last difference is empty.
Do not overwrite the adverse count, change historical verdicts, or let
later level work claim the restoration. This document clears no hold.

## Acceptance tests and withdrawal

Extend `tests/unit/test_curve_levels_recount.py`, `test_design_width_studies.py`,
`test_design_width_longitudinal.py`, `test_measured_targets.py` and
`test_measured_target_inventory.py`. Use independent expected keys and
decisions, with no simulated redraws.

* Join every ID 0–1599 once, checking seeds, input hashes, archive,
  both capture sides and full `meta/report.json:ledger[i].views`.
  Replay the real label writer from pre-width records. Check raw reads,
  ordered open indices, reasons, evidence, labels and unchanged numbers,
  influence hashes, warnings and inference. Compare fields explicitly
  since support equality ignores the width layer. Require the four pairs
  and exact memberships above. Reject rounding before ranking, missing,
  duplicate or replaced IDs, omitted losses, lost ratios and a stale cap.
* Per report **and** repeat require 43,200 actual checks plus 1,600
  reverse projections. Each direction must give 1,592 supported →
  experimental → supported and the same eight experimental throughout.
  All target open lists return to B. B-to-amended reasons differ only
  on 124, 305, 986 and 1364 (31 columns). Reverse the contributor blocks
  as well as the descriptors. Pin P's tied warning on 389 and 713 to
  arm 2 forward and arm 0 reverse. Also exercise a real reversed reference
  and renamed static plans in targeted fixtures.
* The three terminal risks, 1 minus 0 and all four contrast components
  stay experimental. B → P changes 12,800 neighbour reasons and 12,798
  open lists per phase (two exceptions on 1112). P → amended changes
  none of those fields. All 28,800 earlier checks stay identical.
  Reject any other change, including in saved round trips, alternate
  reference, bands, bootstrap, point, split, suppressed, unprojected,
  derived and missing-identity paths. Preserve unrelated G11 later matches.
* Start with one isolated past-limit terminal read, its mate passing,
  other arm and earlier reads clear. Repeat on both arms in both directions.
  Check the extra answer **directly**, then open indices and the final
  support. For **each** field below independently remove just its check
  and require the corresponding negative to turn into a false answer,
  failing the test. Inject inconsistent records at the predicate boundary
  where real routing or another guard would mask a missing check.

| Guard to mutate independently | Witness with other inputs fixed |
| --- | --- |
| Pre-width row, read row | Change each separately to G14.survival |
| Kind, interval | Change only kind to bootstrap, only interval to percentile |
| Statistic, target visit, target cause | Ratio, 2 or 4, position 1 respectively |
| Ordered pair, each arm slot in each direction | Substitute 1 in each slot, also reject (2,2), (0,0), levels and mixed prefixes. Delete each valid direction separately and lose its positive |
| Contributor order, membership, node plan | Swap contributors alone, insert an outside fit, bind the read to a different plan respectively |
| Fit cause, node cause, cause index | Named cause on each separately, then index 1 alone |
| Role, shared, node visit | Hazard, true, then 2, 4 or pooled null |
| Fitted horizon, contributor horizon, read horizon | Move each alone to 2 or 4. Reject a null fitted horizon |
| Readability, lower bound, width | Unread reason, lower-bound flag, then 32. Test 23 old, 24 through 31 new, malformed zero and missing width |
| Unit and pairing | Unknown unit, missing mate, wrong-arm mate, swapped thresholds. A 200-row read must not use the event minimum |
| Row minimum, event minimum | 347/348/349 rows and 163/164/165 event units independently at 31. Also 40/41/42 minority events. Drop each minimum or accept either mate alone and fail |
| Relative tolerance on each minimum | At each scaled minimum accept equality and reject the next float below. Removing tolerance must lose the equality case |

Also pin visit 2 at 15 versus 16, 448 and 432.61 and just below each
tolerated minimum. Isolate the ordinary .02 test without credit at
1,549/1,550 rows and 387/388 minority events for 31 columns. A floor
deletion cannot be detected through the 164 minimum. Mutate the separate
study floor using a synthetic 31/124 pair at 123.99999995 (live tolerance
answers, exact study floor fails), 123.99 and 124. Mutate the column cap
in each unit branch, remove each pair separately and widen scope to the
generic later-node matcher. Require a failing witness for each mutant.

Test the 7,000-person seed 5 fit, stored copy and replay with arm 0 rows inside
and its events past the limit. Refit recorded IDs 0 (31 columns, supported)
and 124 (156 event units, experimental). After release, a failure of this test or of the study's positive cell removes the two scoped pairs in the
same change.

**Withdraw the exception** if the exact live rule keeps fewer than 1,592,
changes even one ID relative to the required membership, breaks a neighbour
or old match, changes numerical inference, or fails to reproduce the earned
pairs, provenance or scope. An unexplained discrepancy, surviving key
mutation or evidence invalidating the sole historical positive also blocks
adoption. Preserve the failure and hold, return to Eric and the coordinator
for replanning, and seek no wider cap, lower floor or replacement run.
