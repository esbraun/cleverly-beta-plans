# X182-F5 paired eligibility controls

**Proposal for separate review. Hold execution.** Library
`e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. Freeze the full plans SHA
containing [the controls](../probes/R/bounds_control.py), this brief, the
dispatcher and the [original pilot review](../R-bounds-pilot-results.md).
The original auto and autoomit eligibility requirements failed. Leave all
30 attempts, their flags and both zero supported counts intact.

These 12 additional fits test the live support and warning paths on fixed
frames. Exclude them from all outcome summaries, comparisons of coverage,
bias alarms, replication counts and confirmation decisions. No stochastic
accuracy conclusion or MCSE. No historical command, original pilot, worker
smoke, production or confirmation release. No p12 rerun. Do not execute
the archived study or modify the library. The import of
`bounds_main.environment` authenticates the original records and environment
only. Neither its statistical driver nor its smoke runs.

## Interventions on a common frame

Hold n=2,000, binary outcome, ATE reference 0, in-sample estimation,
CausalStudy, PointTreatment and both logistic learners fixed as in
[the p13 protocol](R-bounds-main.md). Use C=np.inf, max_iter=500 and
no declared propensity. Vary the assignment profile without changing
the covariate counts or the arm totals.

| W | total rows | treated, k=125 | treated, k=40 |
| ---: | ---: | ---: | ---: |
| −1 | 500 | 125 | 40 |
| 0 | 1,000 | 500 | 500 |
| 1 | 500 | 375 | 460 |

In each block assign the first specified rows to treatment. For k=125
and k=40 use data seeds 18,300,000 and 18,300,001 respectively, disjoint
from all earlier p13 stages. Draw the outcome from the original conditional
Bernoulli law with logit .5 A + 1.5 W − .8 W² using default_rng, then
apply one permutation from that stream to the complete frame. Within
a profile hold all three vectors and random_state fixed across all six
fits. The fit seed equals the data seed plus 100,000. Use adjustment
(W,W²) and then W alone. In each adjustment run auto, (.05,.95), (.3,.7)
in that order. The quadratic term is identifiable on the three W values.

The conditional treatment fractions (a,.5,1−a), a=k/500, are exactly
logistic with intercept 0, W coefficient log((1−a)/a) and W² coefficient
0. Both regressions can reproduce all three group fractions. Their
unpenalized treatment likelihood reaches its maximum there because every
group has both outcomes of A and the model can attain all three empirical
maxima at once. Check both raw propensity columns against these fractions
with maximum absolute difference ≤.002 for optimizer tolerance. Confirm
the configured bound pair to 10⁻¹², using 5/(√n log n) for the lower
auto bound. The fitted treatment probabilities are never passed in as a
known mechanism, which would turn off the truncation check.

For either arm at the ideal fractions the multiplicities for the
probabilities (a,.5,1−a) are (k,500,500−k). With inverse bounded
probabilities h compute (Σh²)²/Σh⁴. Check the ideal count below 110 in
the sparse cases and above 400 otherwise. The in-sample label floor is
160. Independently recompute both actual arm counts from raw probability
columns, the assigned rows and explicit clipping. Both must lie on the
intended side of 160 and their minimum must agree with the estimate's
label count within 10⁻⁷ absolute. The auto and mild counts must agree
within 10⁻⁷. Tight must move the count by at least 50 relative to auto.
Read the [pilot review](../R-bounds-pilot-results.md) for the pinned
source locations.

## Expected returns for each adjustment

| k | bound | count vs 160 | clipped rows | expected T01.binary label | explanation |
| ---: | --- | --- | ---: | --- | --- |
| 125 | auto | above | 0 | supported | ordinary row coverage |
| 125 | mild | above | 0 | experimental | truncation only |
| 125 | tight | above | 1,000 | experimental | truncation only |
| 40 | auto | below | 0 | experimental | sparse only |
| 40 | mild | below | 0 | experimental | truncation and sparse |
| 40 | tight | above | 1,000 | experimental | truncation only |

This separates the two label conditions in a full two-by-two comparison
using auto and mild. Neither option clips any fitted probability. Tight
additionally tests binding clipping, the positivity warning and a case
where stronger bounding lifts an arm above the floor. It must still
retain the fixed-bound explanation. Check both fit and estimate statuses
against sparse_arm_plugin below 160 and influence_curve otherwise.
Require the ordinary coverage sentence for the supported rows, F44 and
the correct rounded count and floor for sparse rows, and the exact
bound, first-order remainder and lost double robustness for fixed
bounds. Exactly one PositivityWarning reporting 50.0% and [.3,.7] on
tight. No other warning on these frames. Require issued 95% intervals
with finite positive SEs and finite ordered endpoints spanning their
estimates. No threshold is based on a pilot outcome estimate.

On every clean return flip its label, change its estimate status, move
the reported count to the opposite side, invert warning presence and
remove or insert each applicable reason marker in separate copies.
For a supported return also replace its coverage sentence. Require the
corresponding check itself to fail for every edit. Opposite-reason checks
must work even when two genuine reasons coexist. Preserve source
observations. Neither the copied edits nor the counts compare any estimate
with a causal truth. These fixed allocation frames cannot validate
population interval coverage.

## Command for separate release

One private incremental GCP 8-vCPU 32-GiB worker, one serial process.
Use the same clean full audit checkout plus
`external-review/library-audit-2026-12-06/evidence/X182/probes`, locked
Python 3.13 environment and native thread settings as the excluded pilot.
From the audit directory on the separately approved SHA run

~~~bash
bash briefs/short.sh bounds-control "$AUDIT_SHA"
~~~

The dispatcher calls
`one bounds-control runs/R-bounds/control 150 probes/R/bounds_control.py "$2"`.
Its destination parent already exists. Do not use the pilot job name.
The serial projection is under 3 s fitting from the original cold maximum
with 50% reserve, plus startup and transfer. Reserve one worker hour
including setup, transfer, verification and removal. Command cap 150 s,
stop below 3 GiB available. Keep the session active and check in foreground
every few minutes through completion and backup. Keep all partial files.
If interrupted, reconcile observed records with the coordinator before
any recovery. No retries to change results.

Require `runs/wave-bounds-control.txt` and
`runs/R-bounds/control.{jsonl,status,stderr,time}`. Check both exits zero,
empty stderr, 14 ordered JSONL records, a start recording the original
failed gate, all 12 unique profile × adjustment × bound records with no
errors and all mutation flags true, and end with 12 attempts, zero
failures and both release indicators false. Inspect all warning texts and
reasons. The coordinator verifies packet checksums and contents and commits
and pushes each packet and partial to the audit branch as received. Verify
worker and disk cleanup. The runner reports observations only.

## Interpretation boundary

A clean result can establish that the two auto configurations can receive
a supported label when the arm floor is independently satisfied. It cannot
supply even one eligible draw to the original pilot or establish that a
supported comparison on the p13 law will reach 500. Keep the original
failed gate and every production hold. Before reconsidering the historical
replay or fresh work require a new reviewed decision on the viable
estimands, controls and effective sample size. Retain the original planned
eligibility filters and alarm thresholds in that review. The conditional
power and budget projections are in the [original pilot review](../R-bounds-pilot-results.md).
No credit for an unavailable supported comparison.
