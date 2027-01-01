# X418 Keep the longitudinal cluster cautions
Rev 1, 2027-01-01

Close at S4. This is a decision record for review. No build or study launch.

## 0. Sources read

Library anchors relative to src/cleverly at 4faa773c80325bf8725ae1c7e796cf79ff622021.
CLAUDE.md and docs/architecture-invariants.md:33-51,421-434 separate validation
from theory and protect cluster centring. X413 plan:83,98,280 and independent-plan-review-2.md:56-64
explain why the earlier paired runs cannot retire a floor. The rev3 paired2.py
excludes stochastic plans. X414 plan at bba0bdbc:34,57,72-73 preserves the live map.
Read guide/cautions.md sections 1-5, science, early-challenge and studies rules.
No new inference claim or external theorem. X396 plan and row absent at the plans pin.

## 1. Scope and user impact

BASE show.py, three binary decisions, 12 equal clusters, never mean 0.256044,
95% interval [-0.076892,0.588980], experimental, no warning. The stored reason
compares 12 with 40. Display is off. X413 owns replacing labels and printing.
No refusal, change to values, widths, withholding or settings. No label work.

Ordinary subset chosen for simple binary panels, one visit without censoring and
two with censoring, both fold schemes and both size laws. First 96 screen fits,
960 shown rows. 72 fits have a cluster mark, 60 have a sole one somewhere,
54 change at 20. These are balanced design frequencies, not usage estimates.

## 2. Rule and theory

1. Compare coverage without poor_overlap by effective count first. Hits/shown in
the smoke, pooling correlated outputs descriptively. Below 20 versus at least 20

| kind | low | high |
|---|---:|---:|
| always/never mean |209/238|464/498|
| other static mean |106/119|242/267|
| rule mean |237/262|502/535|
| stochastic mean |156/172|290/309|
| always versus never |105/111|224/242|
| other static contrast |89/93|201/214|
| rule contrast |211/223|451/484|
| stochastic contrast |97/102|239/255|
| identity projection, unchecked |82/90|136/150|

By half count below 12 and shift above one SE respectively, same columns

| crossings | low | high |
|---|---:|---:|
| neither |1210/1320|2613/2804|
| shift only |4/5|12/15|
| half only |421/438|100/102|
| both |194/259|144/179|
| unavailable |82/90|136/150|

Few clusters with many followers can miss. Many clusters with few followers
can also miss. Counts overlap, different designs populate the bins, and
neither independence nor a within-design effect is established.

2. One line or none? Among 5362 shown rows, keep every other caution fixed.
Today's 4053 marks leave 49 misses in 955 silent rows. At 20, remove 1983
and add 42, leaving 139/2116. Capping instead leaves 143/2139. Removing
all leaves 190/2823. Silence increases, but so does the number of unmarked
misses. No evidence justifies the trade across every family.

3. Remove zero entries. Keep the X413 merged rule unchanged for each estimate.
On the clustered longitudinal design path use the estimate's effective count
(nominal only if absent), strict less than its shipped floor or 40 if absent.
Keep replicate df below 15 independent. No rounding, no substitution of a
follower count, no suppression when another reason fires. Preserve unmeasured
defaults, magnitude checks, inheritance and all existing bypasses. A diagnostic
never clears a key. No estimator, identification, influence curve or remainder
changes. No new estimated index, linear remainder or interval claim.

## 2a. Early challenge

1. Before designing a change, hold intervals and all other cautions fixed.
An oracle deletes only sole marks on hits. Among ordinary fits 411 sole marks
include 19 misses. At unchanged silent misses the oracle releases 392 hits.
The cap releases 250 hits and eight misses. Its released coverage 250/258
clears .90 pooled, so selective relief is possible in principle. Across the
whole smoke it releases 1090 hits and 94 misses. A warning cannot repair coverage.

2. attack.py on the repair branch covers reversed order (0.533685 both),
bounds (.48,1) adding limits_bind, independent rows (no cluster mark),
variance refit (no readings), same-version serialization, derived difference
0.038335 inheriting the mark, constant response 1 without interval and empty
treatment level refused. Five folds in screen.py. Leave failed solves, trimming,
bootstrap, bands, policy covariance, continuous shifts, learned rules, surveys,
ratios, jackknife and replicate refits untouched. No evidence transfer to them.

3. Hardest witnesses on d78172a38
- Competing risk, design 20, equal 20, in sample, draw 1, never relapse at visit
  one. Truth .300416, estimate .208054, followers 117.928, shift .1543 SE,
  effective 20. Miss with only few_clusters. A strict 20 line loses it.
- Design 4, five folds, unequal 20, draw 1. Projection terms s, r and q
  miss at effective 17.0925 with only few_clusters and neither overlap count.
  Removing every floor treats unavailable information as reassuring.
- Zero one cluster's mass in attack.py. Effective 20 becomes 19, value
  .538572 even scaling weights by 1000. Two splits on the original sample
  each have 20, yet their report has no aggregate count and retains the mark.
  Recomputing from nominal size or the aggregate alone loses information.

4. End without change when no matched evidence distinguishes safe silence from
missing readings and pooled results would be the only justification. Met here.

## 3. Code boundaries

No edits. _longitudinal_floors.py:58,233-282,351 and _inference_status.py:446-486,821-875,1088-1112
compose historical, raised, unverified and inherited entries. longitudinal/estimator.py:6976,7222,7375-7410,8698
stamps direct and projected results. The policy branch returns separately.
inference/_readings.py:178-199 makes the comparison. inference/results.py:358-397
handles derived status separately. Do not change cluster reference or df.
On d78172a38 inference/_readings.py:106-117,178-200,225-234,286-305 collapses
cluster-assigned mass, stores separate readings and refreshes parents.
longitudinal/estimator.py:6339-6352,7367-7406,7582-7600,8683,18331-18408
supplies counts and dependencies. inference/influence.py:3110-3117 retains df.
Recheck after X385 positive-weight and constant-node guards (plan:31-36,125,
branch b3db01331) and X396 hidden variance and repeats (b825d47a0,
inference/influence.py:3044,4394). Neither branch was combined here.

## 4. Tests

No changed mathematical term. Preserve truth from tests/studies/few_cluster_longitudinal_designs.py:489-509
and few_cluster_longitudinal_msm.py:164-201. The three nonzero witnesses above
distinguish deletion, nominal substitution and treating missing counts as passes.
Use stored parents with their own SE. A cumulative bias record has no overlap pair.

## 5. Studies and failure ledger

probes/inventory.py reads 759 committed tables, 426388 data lines from 253
registrations. No named caution/count columns sought were present. Zero numerical
or verdict moves by construction, zero X418 reruns or Recorded before entries
(docs/development/method-benchmarking.md:680-705). Keep the existing MSM obligation
in tests/canonical/reruns-pending.md:30. Never overwrite package_floor for a
display experiment (tests/studies/evidence/red_cells.py:314-336). 209 recorded
floors exceed 20. Of 628, 482 differ from the live value, 458 are unverified,
616 live at 40. Other live values are 5 twice, 6 once, 7 and 8 three each,
12 twice and 15 once. The lean checkout omits 15326 canonical files including
both studies' audit, look, lost and moment data. No draw-level recount from them.

Exhaustive index by physical line of tests/canonical/few_cluster_longitudinal_SUFFIX/point-floors.csv.
Read family, design, kind, floor and reds on that line. Red means owned rows
including open partners, not independent confirmed coverage failures.
Raised is the original route. Replay is additional evidence. Pending is the
unverified mask. Categories overlap. Every other line retains its record too.
Keep properties.csv, property-not-decided.csv, property-unreadable.csv and both
method-evidence pages visible (tests/studies/few_cluster_longitudinal_record.py:6-17,572-607).

    few_cluster_longitudinal_designs
    red 384 2-225 256-262 267-268 272-277 280-285 291-292 296 298-301 304-310 312-318 320-326 328-334 336-342 344-350 352 354-360 362-368 370-376 378-384 386-392 394-399 402-449
    raised 320 32-39 48-54 56-62 72-77 80-94 96-112 114-118 120-127 130-144 146-162 165-168 170-225 256-262 272-277 280-285 296 298-301 304-310 312-318 320-326 328-334 336-342 344-350 354-360 362-368 370-376 378-384 386-392 394-399 402-449
    pending 360 2-39 41 43-177 191 207 209 211 215 223 225-231 234-401 431 433 439 447 449
    below40 4 40 42 232-233
    replay 3 217 417 441
    few_cluster_longitudinal_msm
    red 180 2-181
    raised 139 4 7 15 17-19 21-28 32-52 56-91 94 105 107-109 113-118 122-142 146-181
    pending 98 2-14 17-34 41-43 50-53 59 61-64 71-73 92-104 107-124 128-129 131-133 140-143 149-154 158-163
    below40 8 15-16 54-55 105-106 144-145
    replay 65 2-16 20-25 29-31 38-40 47-49 53-55 59-61 68-70 98-104 106 110-112 119-121 128-130 137-139 143-145 150-151 160

Keep the earlier binary arm failure at 11 and its inherited protection
(_inference_status.py:459-466). docs/technical-reference/method-evidence/few-cluster-longitudinal-designs.md:201-215,357-362
gives 39 equal clusters, 3000 draws, stochastic means at three visits with three levels each.
Censored in sample, plain in sample and plain cross-fitted lose .231, .063,
.104 respectively, all-draw coverage .710, .879, .851. Withholding alone
decides 28 of 81 original 40s. The sibling few-cluster-longitudinal-msm.md:3-10
records 65 later raises. Preserve the 50541 owned rows across both studies.

Smoke on repair source over BASE, estimated mechanisms, public whole fits,
no dropped-plan retry. tests/studies/clustered_panel_laws.py:119-142,298-339
defines indices 0,5,8,10,11,12,20,4, 40 per cluster or uniform 10 to 70.
J=8,20,39,60, in sample or five folds, three fresh draws per cell. Design 4
uses an identity projection. One refused fit (10, unequal 8, five folds, draw 0)
cost 11 rows. Of 5941 returned, 579 lacked usable intervals. No calibration
claim from three draws. Timing 108.07 CPU seconds for 384 fits excluding imports.

No new threshold, gated study, comparator or calibration power claim. Conditional
Google diagnostic only if reopened for silent misses, runner-brief-coverage.md.
Same grid plus 30 and 40 clusters and log and logit projections, 3000 fresh
draws per cell, 56.3 CPU-hours extrapolated. Compare each named target within
family, size law and count band, tabulate both flags, missing, lost and withheld.
Report all-draw hits over requests separately. A cell below .90 shown coverage
without other marks in the band losing protection triggers diagnosis, never
deletion. Insufficient, unchecked or discordant cells keep protection. Even
unanimous reassuring results only justify proposing a registered threshold
study for those exact keys after review. No result removes a floor here.
Diagnose every red before any rerun. No extra looks, pooled rescue or weakened law.

## 6. Plots and assessment

All unchanged. No result, method, engine, option, target, support key, matrix
entry or capability added. No plot or assessment input changes.

## 7. Docs

Keep both evidence pages and failure links. No roadmap entry at BASE.
Suggested X413 reading note only if needed. A cluster caution can reflect
limited evidence for this design even when many people follow the plan.

## 8. Order

Close without code. Preserve X413 and X414 boundaries. Any reopening waits for
the merge, refreshed counts and independent challenge before implementation.

## 9. Questions

Is reduced warning volume enough? No. Are all 628 demonstrated failures? No.
Should missing overlap counts clear a floor? No. Retain S4.
