# X316 — Count the histories fitted by each regression
Rev 4, 2026-12-24

Supplement to [plan rev 4](plan.md) §§1–5, [scope](scope.md), [nuisance review](nuisance-review.md)
finding 1 at plans `b0170f47c228` and [Wave A](wave-a-nuisances.md) lines 170–298 at
`b4c409803c60`. This is a design for review. No fits, measurements, permission to launch or
new support claims. Finish the historical correction and its review **on the X316 branch**
before adaptive implementation. The library PR still waits for the row's Python evidence.

## 0. Sources and scope

Library locators are at `fe4325f3f1d` including X237 `92073d3da04`. C denotes
`src/cleverly`, L its `longitudinal` directory, S and U denote `tests/studies` and
`tests/unit`. Reconcile later changes before implementation. The G51 prose change at
`a34772db386` does not enter these counts. The sources below are the actual laws, fitting
code, registered readings and project rules. No new literature claim.

* `docs/architecture-invariants.md:10–73`, `docs/roadmap.md:225–241,364–380`,
  `docs/development/contributing.md:273–291`, `testing-strategy.md:443–446` and
  `method-benchmarking.md:673–711` in that directory require independent checks,
  justified reruns and explicit claim boundaries. Apply `guide/science.md`,
  `guide/studies.md` and `guide/study-vm.md:10–93` subject to X316's GCP-only instruction.
* `docs/technical-reference/inference.md:718–790`, C/_design_width.py:301–388,399–452,
  605–624,722–772,863–866,1225–1256 and L/_node_widths.py:90–158,202–273,422–500
  fix the width rule. S/longitudinal_width_counts.py (below, **counts**) and
  U/test_design_width_studies.py:293–421,471–end fix the empirical evidence check.
  The closed X237 plan survives in plans history at `8008d5708130:rows/X237/plan-b.md`,
  §4 lines 304–322. Its 99.5% check uses all the row's pairs together. Losing an
  interval kind's entire evidence triggers replanning and notification to Eric.

## 1. What changes

Correct the widths **offered** by the study regressions, redo the affected historical
width audit and isolate the evidence for each newly proposed level. Keep the deployed
support domain of every old target fixed. No new estimator, target type, refusal, support
key, learner-dependent label, fit option, regularity assumption or width threshold.
Preserve predictions, influence curves, targeting steps, warnings, intervals and inference
statuses. An unanswered wide interval retains the existing experimental wording from
C/_design_width.py:1259ff. A point view keeps the ratios and no width sentence.

## 2. Statistical argument and affected designs

The estimands, assumptions, curves and remainder in plan §2 are unchanged. This audit
changes no estimating equation and introduces no estimated-index or other linear remainder.
CellMeans predicts a separate weighted mean for each distinct history and uses the training
marginal for an unseen cell (S/point_survival_common.py:540–620). For a full finite support
of H distinct rows the indicator design has rank H including the intercept. The offered
width is H−1 even on draws that omit a row. A coefficient of zero in a convex stack does
not shrink the widest offered candidate. The dimension check is a safeguard on in-sample
inference. Calibration, overlap, support and theory remain independent obligations.

S/point_survival_common.py:124–176 and C/datasets/survival_point.py:49–119,159–170,
465–480,569–598 give eight W strata and, on the evolving law, binary L at each visit
after the first. The transition, assignment, survival and retention probabilities make
all those histories possible. L/data.py:3535–3574,4245–4262 and L/sequential.py:3867–3907,
4095–4189 give a static plan's entire covariate prefix on its own observed followers.
Only a policy contributes treatment blocks here. A held treatment adds no fresh block.
Hence the existing `8*(columns−1)−1` misreads two independent binary L columns as
two indicators of **one** three-level treatment. Both inputs have four columns.

| Source and scope | Required non-intercept counts and consequences |
| --- | --- |
| S/point_survival_properties.py:116–175,261–302, G14.three_arm | At node t of every horizon k ≥ t use H = 8 × 2^(t−1), widths **7, 15, 31**. This applies to terminal and earlier Q. No A block. Recount the scored contrast below. |
| Same factory on the remaining no-L static properties | G14.survival, competing, continuous_time, end_of_study, G15 and G16 keep 7 for these cell fits. Fixed weights and cluster membership change units, never columns. Keep wrong-model controls and separate primary learners unchanged. |
| S/canonical_point_survival_crossfit.py:150–164 and S/point_survival_crossfit_properties.py:180–187 | Use the same law-specific Q declaration for G17, including its primary. No in-sample count or allowance on outer splits (L/estimator.py:8454–8463). This also applies to the split hazard study. |
| S/point_survival_policies_properties.py:75–89, S/canonical_point_survival_policies.py:92–117 | G18.stochastic and G18.policy use one policy block. K = 2 or 6 yields 15 or 47 overall, 7 within. Keep natural-course and intervention designs, including actual policy masks. Check against C/_studied_widths.py:211–236. |
| S/point_survival_hazard_properties.py:121–171, S/point_survival_curve_properties.py:168–207,280–327, L/hazard.py:1664–1719 | G30/G31 competing cell hazards on the binary law keep 15 overall, 7 within. Owner one-cause AdditiveLogistic returns c+2, hence 5 or 6 overall and 4 within. Preserve the engine's conservative treatment-products check. G31 S3 has no L. The selecting hazard stacks offer 15 or 23 overall and 7 within. The isotonic multinode learner is different. |
| S/survival_node_bounds_law.py:4–18,53–72, S/survival_node_bounds_properties.py:207–220,299–310,421–424 | G45.mean_model's **bound_necessity** positive and excluding-bound control have two binary W's. Correct 7 to **3** on both Q slots. Neither supplies a width design. The calibrated and primary mean and pooled hazard fits use other models (S/canonical_survival_node_bounds.py:145–221). No G45 design recount. |

## 3. Implementation contract

1. Give S/point_survival_common.py CellMeans a clone-safe, explicit design specification
   passed by the factories above. Bind baseline cardinality, permitted L prefixes and the
   single K−1 treatment block by law and role. Validate total and within-arm calls, including
   c=2 on a policy or hazard learner. Reject unknown combinations. Do not infer the law
   from c, empirical distinct values or fitted coefficients. Keep class marker, fitting and
   prediction code intact. Pass the actual scenario from `fit_label` into `learners` and
   reconcile every direct caller. Audit imports by identity, including aliases. Other
   modules' homonymous learners are outside this change. Preserve the hazard class assertion
   in U/test_point_survival_hazard_study.py:206–207.
2. Distinguish mechanism roles explicitly. W-only assignment has diagnostic width 7,
   retention with j actual L columns and one K-level block has 8 K 2^j−1 overall and
   8 × 2^j−1 within on these laws. Bind the node when counting the actual design. Keep
   mechanisms out of the outcome/hazard log. Never give an ambiguous retention instance
   an outcome declaration. Keep structural constants, absent events and missing observations
   distinct. A constant path with no regression contributes no invented ratio.
3. Capture each actual result, before and after the width overlay. Use L/estimator.py:
   5483–5560,8639–8670,10680–10690, not the support key alone. Join each estimate to its
   original contributors and all `NodeWidths.read` entries, including those within limits.
   Save full precision, the Wave A lines 209–261 fields, fitted and read horizons separately,
   shared and plan-specific identity, exact cause label and index, original weight and mask
   checksums, constant-path reason, warning, inference and failure records. Trace components,
   repeats and unprojected views separately without multiplying the number of draws.
   Recompute the pre-declaration and final support decisions separately. A claimed
   in-sample target with no regression cannot pass on an empty list.
4. Independently reconstruct masks, target before node rescaling, actual weights and units.
   Q reads only its plan, cause and k, nodes 1…k. A difference reads both arms. Hazards
   read all contributing causes through k, excluding earlier causes' events on their node,
   with the correct policy-level minimum on the contributing plan. Preserve pooled,
   cluster and continuation semantics for subsequent waves. For one row per person use
   (Σw)²/Σw² and event units 4 min(E(y), E(1−y)), E(y)=(Σwy)²/Σ(w²y), zero on zero
   denominator, including fractional pseudo-responses clipped as in the engine. Positive
   width with zero units fails. Use the actual unit limit (ordinary .02) and relative
   tolerance 1e−9. A lower bound cannot earn an allowance. Unread, unexpected lower bound,
   malformed or missing records block use.

## 4. Historical recount and the deployment boundary

Only one X237 counted target changes input width. Verify this by joining the full
factory audit to `counts.scored()`, the inventory and both count CSVs before proceeding.
U/test_measured_target_inventory.py:150–159 and S/longitudinal_width_cells.csv give
`point-treatment-survival`, `interval_calibration/three_arm_t3__correctly_specified`,
`ate_regimen[arm2 vs arm0 @ t=3]`, G14.three_arm, Wald/Wald. Its old record has 1,600
draws, zero inside, .995 kept. C/_studied_widths.py:188–197 gives four outcome pairs
at horizon 3. At visit 2 these are 15 columns on 432.61 event units and 448 plan rows.
At visit 3 they are 23 on 164 and 348 respectively. All four depend on the same tail
ranking. Recompute all four and any other needed pairs. Never relabel 23 as 31 by hand.

* Implement a focused, versioned recount in S alongside **counts**. Freeze a manifest of
  the exact 1,600 original property keys, n=2,000, `both_correct`, indices 0…1599,
  `_seed("interval_calibration", "three_arm_t3", i)`, from S/point_survival_properties.py:
  78–89,317–350,463–479,510–534,574ff. Call the owner's draw and full unmodified fit
  with all three plans, iterative targeting and simultaneous off. Score only the stated
  difference. No pilot filtering, reduced walk, suppressed exceptions, substitute fit,
  successful-draw indexing or new seeds. Join to committed positive replicate and loss
  records and verify the target, n, truth, estimate, SE, confidence decision and verdict.
  Apply the [two confidence checks](width-design.md#confidence-checks) to every ID.
  Reproduce both archived bits exactly under the original identity Wald rule from
  archived and each side's numbers. Independently check both current flags against
  each reported interval. Require exact current base/head decisions and paired
  interval witnesses on identical inputs. Retain all numeric comparisons and
  tolerances. Explain every transition between rules in a separate ledger. Any
  unexplained discrepancy stops the audit. Use a separately pinned verifier for
  all original and resumed blocks with the same capture driver and owner pins.
  The [recorded-before judgment](rejection-diagnosis.md#disposition-for-review)
  stands. This width audit does not establish calibration of current intervals.
* On identical raw logs reproduce the old count from its original declaration, three-decimal
  units and original algorithm as a negative control. It must reproduce both CSV slices.
  Independently derive the corrected empirical designs on **unrounded** units using the
  frozen rule in §5 and X237's historical later-node matching. Require ≥1,592 of 1,600
  complete draws, honoring the event floor and all losses. Retain per-draw bits and
  reasons under both algorithms. Report and explain every changed membership.
* Separate what ran from what ships. Record actual measured widths, thresholds and raw
  retention in a versioned evidence table. Require every old deployed pair to be dominated
  by an earned pair in the same scope with at least its columns and no higher minimum units.
  Prove set inclusion for all admissible inputs via the monotone inequalities, including
  visit, horizon and event floor. Recheck the old envelope against raw historical draws
  at its former dimensions. Pin the exact old four deployed pairs as the conservative
  restriction of this evidence. Keep the deployment CSV and C/_studied_widths.py equal,
  documenting explicitly that 23 is a **deployment cap**. Link every deployed pair to
  the corrected empirical table and source cell. No obsolete 23-column measurement.
* **Require ≥1,592 of the actual corrected draws to clear the live width rule.**
  U/test_design_width_studies.py:3–6,369–402 enforces this via equality of deployed
  pairs to the design CSV and the kept share in the cells CSV. Its single live smoke
  at lines 322–353 covers primaries, so cannot detect a stale property count here.
  Strengthen this by reconstructing the kept share from actual raw draws and
  deployed pairs. Keep that share in the cells CSV. Never substitute the unrestricted
  empirical share or the old 23-column replay. No new gate on unrelated reasons a
  fit can be experimental.

**Anticipated scope conflict.** With both visit-three Q regressions active, one
of the two disjoint sets of followers has at most 1,000 of the 2,000 units. Width
31 needs 1,550 without an allowance. Neither old pair can answer 31. Thus even
nine such draws preclude the required retention. Count those masks and any constant
paths explicitly. Publishing a 31-column pair would newly support some old difference
fits at widths 24…31. For example hold all other checks inside and vary a final
node's width from 23 to 24 on 500 rows with 100 events. Both dimensions exceed
.02, the old pairs answer 23 only, and a corrected pair with the old unit floors
would answer both. This is a change even when the measured-target list is identical.

If that conflict occurs, **stop registration and adaptive implementation**. Keep
the failed live count visible on the audit branch. G14.three_arm has just this one
scored Wald target. Apply X237's stop rule and give the coordinator and Eric the
three retention counts, failed draws, candidate boundaries and exact label diff.
Recommend approval of a separate historical correction restricted to that measured
difference and its reverse at visit 3. Limit any extension to G14.three_arm,
Wald/Wald, difference (2,0) or (0,2), cause 0, visit and contributing horizon 3,
outcome role, plan_rows and events separately. Offer at most 31 columns and
require at least the larger of each recomputed and old minimum (348 plan rows,
164 event units = 41 effective minority events), with the usual tolerance and
event floor. Recheck the 1,592-draw gate and all old labels against that exact
proposal. If insufficient, return the shortfall for replanning. Rebase the
no-other-label comparison only after explicit scope revision and independent
review. No such change is authorized by this plan. Also block on failed domination,
unexplained drift or any other label change. No study-only answer, learner check,
lowered threshold or automatic expansion.

## 5. Evidence for new levels

Apply §§5–7 to [Wave A](wave-a-nuisances.md) and [Waves B–D](width-revision.md)
under [plan rev 3](plan.md). The historical audit through §4 retains its original
pins and decision boundary. No census result or permission to proceed is implied.

**Complete roster.** Before any pilot freeze an independent table of all positive
target IDs, fitted designs, expected readings, checks, dependency edges, constants
and loss rules. Reconcile S/curve_levels.py:52–171,194–263,
S/curve_levels_properties.py:95–145,191–264,350–422 and the Wave A joins. Before
additional horizon variants each phase has 143 in-sample positives and 12 G17
split positives (286 and 24 across both phases). Include all 29 required
saturated hazard positives per phase. Use the [paired data and separate
fits](wave-a-nuisances.md#paired-sampling) throughout.
Use every declared primary and independent calibration draw per size and arm, including
losses. Add every variant within the block before locking its design. G17
has an explicit split disposition and no ratios. A replay, pilot, extra diagnostic run, unscored
arm or derived control never contributes another positive. Record the control's links,
failures and verdict. Keep all draws in the calibration and coverage harness regardless
of width. No inference from the surviving subset.

**Deterministic rule.** Partition by full positive ID including phase, size, nuisance arm,
variant and target. For each draw require each expected fit and every read ratio to
pass its own limit or have an applicable answer. Use the exact unrounded ratio test and
the paired width and units of each regression, never a width from one regression and
units from another. With R requested draws require at least R−floor(R/200) fully answered.
The primary at 1,600 allows eight misses, calibration at 4,800 allows 24. Use integer
counts. Missing fit IDs are errors. Each explicitly logged whole-vector loss counts as
one unanswered draw in every dependent cell. An all-lost cell fails without attempting
a minimum or dropping its ID.

1. Record inside-only counts. For every drawn regression requiring an allowance with
   event units below 4 × columns, the entire draw is ineligible. Charge the union of
   these draws and losses once against the same budget. No other design may rescue
   them. Preserve the engine's event test separately from row, level and cluster tests.
2. For a cell needing a design follow **counts**:469–548. Group past-limit ratios by
   role, unit, visit, contributing horizon and columns within the target. Keep the
   smallest units per draw and group. Rank eligible draws by their worst ascending
   units rank across groups, absent groups last, stable replicate order for ties.
   Discard only the remaining tail budget from **candidate construction**. Keep all
   draws for verification. Floor the retained minima to hundredths and require event
   floors again. Keep full precision for the inside, floor and final answer tests.
   Recheck each cell independently before combining evidence. No borrowing a pass
   from another size, arm, phase or target.
3. Only passing required positives of eligible groups may supply indispensable designs.
   Verify eligibility independently of all [diagnostic positives](nuisance-revision.md).
   Construct and prune on required evidence alone. Freeze the answer set
   before checking companions. Check mandatory width on every arm.
   Every in-sample positive, including a diagnostic or reviewed shortfall, must meet the
   share under the final answers. A shortfall can use only the ordinary limit or
   independently earned answers for that exact target. Combine intact pairs of the
   passing cells and prune deterministically in the existing order, preserving every
   dependent cell's share. For new levels use exact scope (§6) throughout candidate
   selection, pruning and verification. Never pool denominators. Recompute final
   open sets per draw with the live matcher. Publish raw and answered counts, event
   failures, losses, verdicts and reason for every held or licensed group. A failed
   required share holds the dependent level under plan §3, even if calibration passes.
   Held groups supply no designs or declarations. Retain proposed designs and scores
   for diagnosis apart from live ones. A verified width hold must remain reproducible
   from the full proposed evidence, never from removing its own answer.

**Sizing.** The historical replay is a census of fixed original draws. Its outcome
is deterministic given those records, with no prospective pass probability, new R,
calibration test or R comparator. For new levels apply [block sizing](sizing-revision.md).
Include the exact retention decision for every in-sample cell in each search and validation
trial of that block. Preserve paired loss and ratio vectors and recompute candidates,
eligibility and decisions. Report pilot and final inside and answered shares, mandatory
losses and dependence on each design. Charge required width failures to all gates
and calibration failures to both intersections under the assigned shares.
For a fixed independent per-draw mandatory
miss probability p the probability of at most floor(R/200) such misses is the
Bin(R,p) CDF there, an upper bound on the chance to pass. Assess sensitivity to rare
misses from exact history laws and pilot uncertainty, including unobserved tails.
For example, compute the arm-specific visit-three event and non-event probabilities
by the Wave A history sum and the multinomial probability either count is below 31,
separating the engine's constant paths. A zero observed pilot count alone cannot
exclude a binding tail. Diagnose before declaration and use only reviewed prospective
shortfall readings under plan §5.3. No extension of certification after seeing results.

## 6. Match the actual estimate

Carry the existing C/_support.py:3498–3600 `Target` from
L/_target_descriptors.py:247–end through L/estimator.py:8639–8670 to `_FitWidths.label`.
Store estimate scope on `WidthLayer` and pass it explicitly through `with_width`,
`under_width`, `open_regressions` and same-estimate replay (C/_support.py:269–382,
5962–6005, L/estimator.py:15013–15020). Ratios alone cannot identify a shared hazard's
reader. Never parse printed names. When building a new estimate, clear the input
allowances, combine its raw ratios and check its own target and kind. Audit the
combination, band, bootstrap, post-fit and component paths (C/_support.py:550–617,
C/inference/results.py:2199, L/estimator.py:5535–5560). Preserve the identity on
same-estimate transformations. A missing or inconsistent required identity blocks
credit and triggers an audit failure.

Use a separate immutable table in C/_studied_widths.py keyed by row, statistic,
canonical descriptor prefix, target visit, cause position, kind and interval. Match
actual role, unit, regression visit (including pooled null), contributing horizon,
shared status and regressed cause position where applicable **exactly**, then apply
the existing known-width, maximum-column and minimum-unit inequalities. No user
key or lookup by learner, scenario, sample size or study identity. Pin **every**
new target in this table even if its list of answers is empty. For that domain use
only the ordinary limits and its own designs. No fallback to the row-wide registry,
later-horizon matching or interpolation. For pre-existing targets preserve the old
lookup, including reverse differences. A component level uses its own identity.
If an identity is ambiguous, withhold the allowance and block any claim needing it.
The existing G11 later-node tests and point behavior stay in force.

Extend **counts**:103–166,562–617 and U/test_design_width_studies.py:293–421 with
an independently enumerated X316 ledger. Keep full ID coverage for *all* attempted
groups and a separate licensed-passing projection into `scored()`. Check equality both
ways at target, design, evidence, draw and failure levels. Use stored certification
ratios for new studies, with direct live verification on frozen representative keys
including failures and tails. Do not send these records through the generic shortened
walk, pilot screen, lossy three-decimal export or its three-row property summaries.
Preserve the original primary smoke and CSV checks for older studies. For each new
primary check the actual decision against its recorded first draw even when that
draw is among the permitted misses. Never choose a replacement passing seed.
Pin G15's old red `weighted_t5` in the inventory and its row limits
(U/test_measured_target_inventory.py:159,515, C/_support_rows.py:6134–6142).
Remove its Wald `UNCOUNTED` entry exactly when a licensed passing positive enters
the projection, even if it needed no pair. Otherwise require the explicit current
reason, including any holds. Apply the same bidirectional check to G11.nodes4 and
all other affected row/kinds. No stale reason and no deletion of adverse results.

## 7. Tests and documents

* Add independent finite-grid rank and live masked-fit witnesses to U for every row
  of §2. Compare clone, fit and held-out predictions, class alignment, weights and
  unseen fallback. Exercise the same four inputs as L2/L3 and as two A indicators,
  binary-W necessity, no-L mean, six-level policy and both owner and selecting hazards.
  Mutate missed L, pooled A, wrong plan, dropped level, cause, event or fractional
  response, earlier horizon, split, saturated weight zero and constant-path handling.
* Extend U/test_design_width_longitudinal.py:486ff,900ff,1235–1320 and the Wave A
  threshold fixtures. At 31 columns isolate 1,549/1,550 rows and 387/388 minority
  events, and test 123.99/124 event units for the allowance floor. For a synthetic
  pair of 31 columns and 124 event units, the live tolerance admits 123.99999995
  (above 123.999999876). The study gate must count that draw as ineligible even
  after combining pairs. Pin both decisions and keep the draw in the denominator.
  Vary one unit
  or column around each historical and new boundary. Assert exact raw ratios, open
  set, final reason and label with identical keys. Include 23/24/31 on the old
  difference, an alias, reversed reference, neighboring level and late shared hazard.
  Recheck serialization, repeats, projection, components, derived estimates, bands,
  point views and suppressed intervals. Compare identical-input estimates and the
  full old-label matrix against base. Only plan §4's earned level changes may appear.
* Require stable serial, sharded, resumed and permuted-input counts. Mutate rounded
  thresholds, loss as success, 995/994 of 1,000, all lost, absent ratio, duplicate
  seed, missing phase or cell, incorrect pruning, cross-target credit, stale cap,
  unsupported pair, held green sibling and retained red owner. Verify the count files
  from raw records and reject any changed unrelated entry. Check the G45 paired
  control's original displacement and convergence accounting on exact fixtures.
  Include affected owner tests, U/test_measured_targets.py, inventory, provenance,
  row limits, docs and CI budget checks. Map new files in tests/tiers.py and
  tests/docs_map.py. List and justify every shared edit in implementation review and PR.
* Correct the wording of **counts**, the study test, C/_studied_widths.py:1–5 and
  `width_limits`, C/_support_rows.py:10043,10565–10580. Update
  `docs/technical-reference/inference.md:718–790`, `longitudinal-tmle.md:2319–2330`,
  `nuisance-learners.md:634–657`, evidence and affected method pages including
  `point-treatment-survival.md:174–179,219–227`. Explain retained historical caps,
  actual rechecked counts, target scope, adverse evidence and user responsibility
  for nuisance validation. Follow plan §§6–7 for generated pages, examples, docs
  impact and warnings-fatal build. No plot, assessment, refusal, KINDS or matrix
  changes. The displayed support annotation alone can change on earned levels.

## 8. Review, cost and order

Classify the X237 **width count** as invalidated for the single §4 slice. It is
an auxiliary audit of registered evidence. Neither X237 simulation study, nor
`point-treatment-survival`, its crossfit and policies studies, `point-survival-hazard`,
`point-survival-curve`, its crossfit study or `survival-node-bounds` changes a
registered statistical input or verdict. Classify those studies as unaffected,
confirm in review and the PR and preserve all manifests. No regeneration or
restamping. Reclassify any actual numerical movement under the rerun rules first.

After clean plan and implementation reviews require independent study-design review
of the recount driver, manifest, mask checks, budget and controls before **any**
smoke or recount. Use a separate run-only thread and the GCP Spot launcher
`tools/study_vm.py` exclusively under plan §5.4. Freeze commit, sparse inputs,
environment, exact commands and thread limits. Deterministically assign original
indices i modulo k to shard 1+(i mod k). Write immutable completed blocks with
hashes of declaration, source, draw IDs, evidence and results. Resume only verified
blocks, merge once by original ID with exact set equality, compare to a serial
smoke of at least two draws per group. Preserve failures. Push the sanitized logs,
designs, count ledger, verification and provenance to the branch. No public cloud
identifiers. The brief must name merge owner, empty outputs, external logs, scratch,
foreground polling every few minutes through completion, snapshot and checkpoint
pushes at least hourly and per part (half-hourly beyond six hours), restart recovery
and verified cleanup. No runner changes to code, artifacts, seeds or thresholds.

At an illustrative 5 CPU-seconds per fit, allow 3,200 paired base/head
calls = 4.45 core-hours, plus 1 core-hour for joins and checks. Six effective workers
and one setup/upload hour suggest a two-hour reservation. Allow separately two hours
for smoke and two for interruption recovery, USD 0.78 total at USD 0.13/VM-hour.
Replace with measured rates, overhead, peak RSS, storage, checkpoint and upload
cost before booking the full job. Check the live Pacific-month ledger, billing,
stop signals, USD 50 shared cap, three-VM and 1–12 hour limits before each wave.
No reservation here. Capture new widths during the planned fits. Multiply 143
Wave A in-sample cells by the sum of primary and calibration counts for target-draw
joins before variants. Budget capture, storage, rechecks and trial-by-trial sizing
separately from the recount using measured pilot costs. Block each declaration
until its reviewed budget and block probability calculation are feasible.

## 9. Decision

Resolve historical evidence first, then the target-aware matcher, independent
verification, adaptive studies and registration in plan §8 order. The outstanding
empirical question is whether the corrected draws support every frozen cap and
meet the retention obligations in §4. Do not infer this from the old summary.
An irreconcilable boundary goes to the coordinator before relying on the affected
claim. No change in labels outside X316's scope is authorized here.
