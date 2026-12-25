# X316 G14 historical width census and separate serial smoke

Rev 2, 2026-12-24

Proposed recovery only. The census remains stopped. Apply
[width plan](width-plan.md) rev 4 §§2–5, 7–9, [studies](../../guide/studies.md)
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
* Allow only truth, estimate and SE differences ≤1e−9 × max(1, absolute
  reference) against committed rows on each side and across sides as
  in P._compare. Require exact field set, IDs, role, counts and all
  other metadata. Check both bits below. P._pair additionally requires exact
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

## Confidence checks

Apply both checks at alpha .05 to every block, including smoke, on
first read, resume, merge and each verification. Require binary flags,
finite numbers, positive SE and ordered finite limits. Retain P._evidence
and the unchanged archive verdict. Never alter a row to pass a comparison.

1. **Publication.** At library `35c27d86c80`, src/cleverly/inference/delta.py:
   217–278 and S/evidence/properties.py:320–359 give the identity Wald rule.
   For estimate d and SE s compute q = stats.norm.ppf(1.0 − .05/2.0),
   [d − q×s, d + q×s] and p = 2.0 × stats.norm.sf(abs((d − 0.0)/s)).
   Coverage includes both endpoints at the row truth. Rejection requires
   p < .05 against zero. Require the archived pair of bits exactly, first
   using archived values and again using each current row's own values.
   No rounding, tolerance on decisions or allowance for a boundary crossing.
2. **Current.** Bind each side's scored row to the named report and
   repeat numbers (exact psi, plugin SE, alpha and matching limits).
   Independently compute covered as L ≤ truth ≤ U and rejected as
   U < 0 or L > 0 from those saved plugin limits. Require exact equality
   to the owner's two flags, which use inclusive coverage and strict
   plugin p < .05. This checks consistency with interval inversion.
   A tie, numerical inversion or fallback that causes disagreement stops
   for review. Never infer an exact p-value or actual scale from endpoints.
   Require P._pair unchanged, including exact current flags and numbers.

Write a deterministic ledger for all 1,600 IDs plus distinct smoke
witnesses. Include block hashes, inputs to each calculation, Wald
limits, p and bits, current limits and bits, and signed changes in
each decision. For every change identify the endpoint crossing truth
or zero and its direction, checking the crossing on the same side's
numbers. Tabulate both directions and joint transitions once per census
ID. Require review of every change against the [documented interval
change](rejection-diagnosis.md). Mark actual scale and current p unavailable.
The bounded contrast is eligible for correlated MOVER under the cited
conditions. The Wald/Wald support key alone cannot establish the branch.
Any unexplained transition blocks acceptance. No new calibration verdict.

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

* Add verifier controls for ID 44 (archive 1/1, base 1/0), both
  directions for each bit, truth and zero at endpoints, p = .05,
  one-bit corruption in each source, nonfinite values, near-tolerance
  shifts flipping a decision, mismatched pairs and wrong targets.
  Reject stale context, changed inherited bytes even if rehashed,
  gaps, losses, side swaps and ledger or report drift. Interrupted
  and uninterrupted synthetic fixtures must agree through verification
  including an adverse result.

## Recovery and verification

Use a separate verifier V in a third clean pushed checkout. Pin its
commit and SHA256, reviewed plans revision and input manifests in the
new brief. Load P by absolute path from original head, SHA256
`68d522b835a566acee35e4e4f0f0d823130490624ae91f01fe3755f03fb358d2`.
Keep P._declaration schema 1 and P._checkpoint, _capture and _write
unchanged for every new record. Run from the selected owner tree with
all P._run checkout, isolation, module-origin, payload, evidence,
environment and launcher checks. Verify all pins before and after.
No runtime overrides or exception bypass.

V implements a versioned reader following P._block:601–608 with the
two checks above for the archive comparison. Use it throughout V's
worker, smoke validation, merge and verified reader. Preserve every
other P._run and P._merge invariant. Use head C.audit and C._compare_views
unchanged through V's equivalent of C.main:533ff with V's verified
reader. The old CLI entry points still enforce the old comparison.

Keep immutable verification metadata outside P's exact part root.
Bind V, P, both owners, evidence, environment, declaration, six-shard
layout and these plans trees by full commit, paths and byte SHA256s
in a versioned context before continuation.

* `6719a962452d970e8d21dc0560bb7333ca057476`, rows/X316/width-smoke,
  both headers and four serial captures. Preserve [acceptance](smoke-evidence-review.md).
* `ffb443b058e9b34aa53018e64df35f911d4092a5`, rows/X316/width-census,
  six base headers and 79 captures including shard 3 ID 44. Preserve
  the failed postcheck and logs. No head shard existed at this checkpoint.

Restore exact bytes into clean external storage on one hard-link capable
filesystem. Check all inherited files, smoke pairs and prefixes before
any fit. Push context and verified inventory. At each checkpoint push
an immutable receipt binding context, prior receipt, headers and ordered
file hashes. On restart restore the latest verified snapshot, reconcile
surviving suffixes without overwrites, reverify all prefixes and receipt
recovered blocks before advancing. Stop on conflict, missing committed
bytes, unexpected files, bad keys, loss or failed verification.

Continue each base prefix at its first missing ID (1,521 calls total).
After base verifies run 1,600 head calls. Assign 1+(i mod 6), four
parts of 267 and two of 266 per side, serial within index, up to six
concurrent indices. Validate each block immediately after publication.
No repeat of smoke or completed captures. Merge once from head with
12 complete parts plus both smoke parts, exact smoke/census equality
per side, ordered hashes, all pairs and original projections. Bind final
receipt, context, merge, ledger and report hashes together. Verify from
source bytes twice per report pass as in C.main including ordered view
coverage. Require exclusive output and byte-identical fresh verification
with the same disposition even on an adverse exit. After interruption
verify existing outputs from scratch and exclusively add missing ones.

Require clean plan, implementation, independent study-design and
operations reviews and a new brief and assignment before continuation.
GCP Spot only via tools/study_vm.py, isolated Python, locked matching
environments and five one-thread caps. Rebudget from [smoke](smoke-readout.md)
and census measurements including verification, transfers and recovery.
Recheck billing, stop signals, Pacific-month USD 50 ledger, three-VM
and 1–12 hour limits. No reservation.
