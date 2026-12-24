# X316 G14 historical width census and separate serial smoke

Declared for pre-queue review, 2026-12-24. Neither phase is cleared to run.
Apply [width plan](width-plan.md) §§2–5, 7–9 at plans
`ca69a76d4ad5681322571d97e14cbc89b75dc10c`, [studies](../../guide/studies.md)
and [step 7](../../guide/step-prompts.md#7-pre-queue-study-design-review).
Read the [columns](columns-review2.md), [reduction](recount-review2.md)
and [replay](replay-review.md) reviews with this declaration. The
warning fix keeps stage, category, count and message digest on success and
failure. Verify remediation and the final mechanical brief before launch.

## Question and inputs

Can the corrected G14.three_arm outcome dimensions justify the old deployed
answers **and** keep the measured difference under those unchanged answers?
Only the X237 width count for this one positive is invalidated. No primary,
new simulation, validation-grid row, adaptive arm, estimated index, new
remainder, R comparison, restamp or regeneration. No statistical gate,
owner artifact or live support rule changes. This auxiliary audit is gated.

* Library base `db5a9683934db995ba3cf55a94ab8915f22b5108`, comparison head
  `4332c5dfc7721a44a5da9f863219f77b1f2d248a` after X237. Use head
  `tests/studies/curve_levels_replay.py` (P) to load each side's own owner,
  then head `curve_levels_recount.py` (C) and `longitudinal_width_counts.py`
  from that directory. S denotes tests/studies and U tests/unit.
* P._evidence checks both trees' tests/canonical/point_survival/manifest.json
  slug `point-treatment-survival` and SHA256 against file bytes and P.HASHES.
  For properties.csv require
  `379ad06243350ced1878e4f27488bf01d918b5e319a1b353200799129ec53174`,
  for property-replicates.parquet
  `3538e9b62ca283117bbce541de58ce8f016379f0f6900d2f0f687720674c16b4`.
  Require the single positive summary, n=2,000, 1,600 requested, no failures,
  passed and property_passed true. Read every original replicate.
* S/point_survival_properties.py:78–89,143–149,181–207,261–314,353–354,
  470–473,514–533,578–585 fixes `interval_calibration`,
  `three_arm_t3__correctly_specified`, payload
  `(interval_calibration, three_arm_t3, both_correct, i, 2000, 1600, three_arm_t3)`.
  Require P._declaration to match the owner's complete ordered payloads and
  1,600 distinct seeds from `_seed("interval_calibration","three_arm_t3",i)`,
  stream property_sample, root 2026106001, i=0…1599. No seed search, pilot
  filter, redraw after failure, successful-ID indexing or reduced walk.

## Law, estimand and cell sizes

Use owner _draw on both sides. In src/cleverly/datasets/survival_point.py:
55–119,159–170,465–480,569–598, independent people have independent uniform
W1 in {0,1}, W2 in {0,1,2,3}. Baseline A has probabilities .25+.1W1 for 1,
.25+.04W2 for 2 and the remainder for 0. Set B=1[A>0], L1=0 and C1=1.
At visits t=2,3 while still followed, draw binary L with logit
−.5+.6W1−.5B+.8L(previous), then drop with probability
.03+.02B+.02W1+.01W2+.02L. Among those retained (C=1) at each t=1…3
the single event has logit −2.3+.08(t−1)+(0,−.45,−.2)[A]+.35W1+.15W2+.5L.
Dropout and events remove subsequent observations. Assignment ≥.25 and
retention ≥.88, with all binary histories possible.

Score only `ate_regimen[arm2 vs arm0 @ t=3]`, cause position zero,
Wald/Wald. For each static a, average 1 minus the product of three
conditional survival probabilities over W and the two L transitions
under a without dropout. Subtract risk(0) from risk(2). Owner truth
−0.06651745003361109, efficiency SD 1.228538336985197
(S/point_survival_common.py:254–439,682ff and owner EFFICIENCY_SD).
These anchor the original reading. No efficiency or power test is added.

For observed counts start with 2,000/8 × assignment in each W stratum.
Propagate prior survival, L transition and current retention before
multiplying by the current hazard for events. Expectations from
U/test_curve_levels_support.py, _COUNTS and _PLAN_COUNTS, are given as
retained / events. Minima are over individual W,L prefixes within arm.

| Arm | Visit 1 | Visit 2 | Visit 3 | Terminal minima |
| --- | ---: | ---: | ---: | ---: |
| 0 | 780 / 99.69 | 638.95 / 106.20 | 500.03 / 90.41 | 5.142 / 1.067 |
| 1 | 600 / 54.80 | 499.81 / 57.91 | 404.89 / 51.18 | 4.725 / .481 |
| 2 | 620 / 70.49 | 503.96 / 71.63 | 396.36 / 61.09 | 5.275 / .578 |

Thus a particular terminal arm-2 event cell is empty with probability
(1−.5782430951/2000)^2000 ≈ .561. An absent history leaves the offered
rank intact. The original marginal fallback for unseen histories stays.
Only a whole-node constant response can remove a regression. There is
one inherited size, no fold reduction and no larger rung to rescue it.

## Paired witnesses

P._capture calls fit_label with all three static plans, arm0 reference,
both_correct, one fold and repeat, simultaneous off, iterative iterated-mean
TMLE, horizons 1,2,3, max_iter=100, tol=1e−10, random_state=0, no node
bounds, bootstrap or isotonic projection. Keep CellProbabilities for A,
CellMeans for retention and both Q slots. Only Q contributes to this
audit. Use all 9 plan/horizon fits, 18 node slots and up to 36 ratios.
The difference reads only the two ordered contributors (2,0) at fitted
horizon 3 through visit 3, up to 12 ratios.

* P._nodes starts risk at everyone. At t train on risk AND A=a AND C_t=1.
  Include current events, then set next risk to trained AND Y_t=0.
  Require nonempty exact masks, unit observation weights, one step per
  visit and original unscaled target z=Y_t+(1−Y_t)×next targeted Q for
  this horizon, with zero carry at its end. Only all zero or all one
  omits both units, with reason. Require all other reads exactly once.
* For y=clip(z,0,1), E(s)=(Σws)²/Σ(w²s), zero for zero denominator.
  Check plan_rows=E(1), events=4 min(E(y),E(1−y)), including fractional
  earlier Q, against live values with relative and absolute tolerance
  1e−12. Require outcome, unshared, cause None/index 0, exact plan,
  fitted and contributing horizon and visit, no unread or lower bound.
  With 8×2^(t−1) possible histories, rank less intercept is 7,15,31.
  Base must report 7,15,23. Two L columns distinguish four histories
  per W, unlike two indicators of one three-valued A.
* P._compare permits only truth, estimate and SE differences ≤1e−9 ×
  max(1, absolute reference) against committed rows and across sides.
  Require exact field set, IDs, role, counts and both binary confidence
  decisions (owner alpha .05). P._pair additionally requires exact
  input, risk, training, weight, target, initial and targeted array
  digests, support key, warnings including fit counts, node records
  and aligned ratio records except columns, excess and past.
* For report and repeat independently check all nine risks, six
  differences and both components per difference. Require identical
  pre-width support, descriptors, contributor order, catalog indices,
  kind, interval, name, psi, IC digest, inference, plugin SE, interval
  and alpha. Verify adding and removing width, actual returned views,
  matching pairs, open indices, reasons and labels. No unprojected
  companion. An open interval is experimental. Preserve unrelated
  experimental reasons even when width clears. Document every changed
  view. A numerical or unexplained difference stops for investigation
  and rerun classification before making any claim.

## Fixed gates, controls and disposition

This is a census of fixed IDs. The two-ID smoke tests execution only.
For smoke, each census check and their intersection the result conditional
on the fixed inputs is a deterministic indicator. Prospective pass
probability, calibration-family sizing, sequential looks and statistical
control power do not apply. Mutations below have exact required outcomes.
The comparisons reuse the same inputs deliberately. No additional random
draws, independent confirmations or fresh calibration claims.

C.check_history and main require both entire S/longitudinal_width_cells.csv
and S/longitudinal_width_designs.csv byte-identical to base, the unique
source slice, live .02 and the same ordered four outcome pairs for
G14.three_arm Wald/Wald at horizon 3. Visit 2 caps 15 columns on 432.61
event units and 448 plan rows respectively. Visit 3 caps 23 on 164 and
348. These are deployment limits. Keep the following readings separate.

| C.audit reading | Input and comparison | Required result |
| --- | --- | --- |
| historical | Base with units rounded to three decimals through X237 past, pruned and answered | All 1,600 complete, zero inside, exactly 1,592 kept and exact four pairs. Reproduce the old error as a control. |
| former_raw | Base unrounded under those four caps | ≥1,592 kept and opens match live base. Isolate rounding and exact floor. |
| empirical | Corrected unrounded with independently derived pairs | ≥1,592 kept and every old cap dominated by an earned pair. |
| deployed | Corrected unrounded with frozen caps | ≥1,592 kept and opens match live head. This is the binding live count. |
| proposal | Corrected unrounded with exact restricted additions if available | Diagnostic only. Report against 1,592 including any shortfall. Cannot clear a blocker. |

For each raw reading, excess = columns / units / .02, infinite at zero.
Past means excess > 1+1e−9. Group past reads by role, unit, visit,
horizon and columns, taking the least units per draw. Ordinary answers
need no pair. Otherwise match same role and unit, actual visit and
horizon at least the pair's, columns at most its ceiling and units
at least its minimum × (1−1e−9). Separately require past event units
≥4 × actual columns **without tolerance**. Keep only complete nonempty
regression evidence with no open reads and no floor failure. Do not gate
on unrelated support conditions. Charge the union of losses, entirely
constant targets and other misses once per ID. The 99.5% rule allows
floor(1600/200)=8 misses. 1,591 fails. Missing or duplicate keys,
bad hashes, malformed reads or failed captures stop immediately. Preserve
the failed block and diagnostics. Never replace a loss. Even a paired
loss in the reducer would break historical reproduction and stay in
every denominator.

C.derive subtracts mandatory misses from eight. If negative or already
enough inside, construct no pairs. Otherwise rank eligible IDs ascending
by units within each group, missing last, stable in original order.
Take each ID's smallest rank and omit only the remaining budget of
worst IDs for construction. Floor retained group minima to hundredths,
recheck event floors and prune in descending visit then horizon and
ascending minimum order only while the full census passes. Recheck all
IDs including the tail. C.dominates requires same role/unit, no later
visit or horizon requirement, no smaller ceiling, no higher minimum and
both event pairs admissible. These monotone inequalities preserve every
old answer under the common tolerance and actual-width floor. No credit
from a failed empirical set.

**Expected adverse live result.** If both terminal regressions run,
disjoint masks sum to at most 2,000. One has ≤1,000 rows whereas 31
columns need 1,550 and exceed both caps. Nine such draws suffice to
fail. Count both-active IDs and exceptions explicitly. Never infer a
count from expected masses. The proposal needs both unique terminal
31-column pairs, retaining the larger of each derived minimum and
164 event units (41 effective minority events) or 348 plan rows.
Add only to the same row, Wald/Wald, cause zero, visit-three difference
2 vs 0 and reverse, unshared outcome reads at visit and horizon 3.
C._compare_views checks report and repeat including the marked reverse
projection with reversed contributor order for ties. Four scoped checks
per ID, no new fits. Require agreement with grouped opens and no
proposal effect on any neighbor. Compare labels, reasons and open sets
even when another reason keeps a label experimental.

On any blocker, unexpected label movement or failed verification,
**stop registration and adaptive implementation**. X316 owns diagnosis.
Preserve the adverse branch record and send the coordinator and Eric
the full counts, failures by ID, tail, constants, open and floor reasons,
changed memberships, pairs, domination links and exact view differences.
This is G14.three_arm's sole scored Wald target. Losing the kind's
evidence requires replanning. Even a successful diagnostic needs explicit
scope revision and independent review before any extension. No automatic
change to answers, CSVs or claims. Even a clean audit goes to post-run
review first.

## Design checks for review

Use the following U modules at the pinned revision. These are required
witnesses, not a report of execution or permission to run fits.

* test_curve_levels_support.py and test_point_survival_method_study.py
  anchor the law and owner. test_curve_levels_columns.py checks offered
  ranks despite omitted cells, invalid widths, unchanged prediction and
  the unique affected counted target. test_curve_levels_masks.py tests
  evolving and constant paths against independent masks, with no-L,
  weighted, clustered, policy, competing, split and bound controls.
* test_curve_levels_replay.py checks original IDs, prefix integrity,
  failure refusal, current event and fractional carry, identity, zero
  units, independent smoke, exact part set and merge verification.
* test_curve_levels_recount.py isolates 1,549/1,550 rows, 387/388
  minority events, 123.99/124 event units and 123.99999995 (live
  tolerance can answer, exact floor fails). Vary each cap and unit.
  On 500 rows and 400 event units the old answer reaches 23 only,
  the diagnostic reaches 24 and 31 but fails 32. With 160 event
  units one contributor still fails 164. Test aliases, wrong targets,
  role, shared status, interval and timing, 995/994 of 1,000, all lost,
  constants, paired loss, malformed reads, ranking ties, permutation,
  rounding, stale live answers, unrelated CSV mutations and byte-exact
  verification of an adverse report. Retain U/test_design_width_studies.py
  and U/test_measured_target_inventory.py as cross-checks.

## Two distinct launch decisions

Use the separate mechanical brief after clean review, GCP Spot only
through tools/study_vm.py, clean pushed trees including canonical
Parquet on both, locked identical environments and five P.THREADS
limits of one. Use isolated Python with absolute head driver from each
side, external empty output on one hard-link capable filesystem, logs
outside. Freeze `--shards 6` from smoke onward.

1. Smoke only, serial `smoke --index 1` per side, original IDs 0 and 1,
   four owner calls. Require both complete immutable parts and successful
   owner checks. Preserve both. P._run validates their provenance, original
   rows and paired equality before any shard fit. No merge or census
   reduction from smoke. Read timing, memory, storage, checkpoint,
   transfer and setup measurements before a separate full brief.
2. Only after a new go decision, `shard --index j`, j=1…6 per side.
   Assign 1+(i mod 6), four parts of 267 and two of 266 per side.
   Each worker runs serially, budget six concurrent indices with the
   two sides in sequence. Resume only a verified prefix. Require
   12 full parts plus both smoke parts with identical declaration,
   driver, environment and evidence. Merge once on head by original
   index, checking independent smoke equality for each side, all pairs
   and ordered hashes. C.main verifies the merge twice, checks ordered
   view coverage and identical projections, creates one exclusive report,
   then require byte-identical `--verify` with the same disposition.
   An adverse exit after writing is evidence to preserve.

Illustrative 5 CPU seconds per call gives 20 seconds smoke compute,
3,200 census calls × 5 / 3,600 = 4.444… core-hours. Six workers need
at least 2×267×5 = 2,670 seconds for the longest index at that rate.
Allow one additional core-hour for joins and checks. If serial, budget
.742 + 1 + 1 setup/upload = 2.742 VM-hours, round to three. With two
hours each for smoke and recovery, seven hours at USD .13 = USD .91.
This conservative allowance supersedes the fully parallel illustration
in the width plan. No reservation. Replace with measured costs including
queue and push time before the census. Recheck billing, stop signals,
Pacific-month USD 50 ledger, three-VM and 1–12 hour limits each wave.
