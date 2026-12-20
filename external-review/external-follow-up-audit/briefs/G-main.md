# G · Independent refutation calibration

Proposed production declaration for independent review. No runs until released by
the coordinator. Library pin `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. Use the
reviewed plans SHA on `external/follow-up-audit-2026-12-19` containing [main.py](../probes/G/main.py)
and [calibration.py](../probes/G/calibration.py). The coordinator records that SHA
before launch. Use the pilot's Python 3.13 source environment and numerical package
versions. Preserve the read-only library and [handoff](../handoff.md). No registered
studies. The coordinator owns GCP provisioning, transfer, verification and Git.

## Pilot assessment

All nine [pilot cells](../runs/G-pilot-v2/) completed with status zero and complete
stages under seed base 7121901. None counts in production. These observations
establish wiring and feasibility only.

* All four stale placebo mutations ran 20 times and triggered their intended L2
  decisions. The hidden-cause negative controls triggered L2 failures. The later
  treatment control stayed descriptive. All eight rescaled subset p-values were
  below .05. Only survival gives a subset verdict. Its original placebo p was .05535
  and subset p was .27065. The panel's primary estimate was experimental, while its
  placebo and negative-control verdicts were L2. Preserve its one refit warning
  (`SparseInfluenceWarning` on the always mean) alongside the pilot.
* Bootstrap row and seed identities matched. Zero-error draws coincided exactly,
  large-error drift was +.2802 and stability SD was .06464. The added-column means
  were about .48 and .02 without and with leakage.
* Each of the three generated-outcome probes cleared all bands on its unaltered
  records. The estimate shift failed bias and coverage together. Halving SE failed
  SE ratio and coverage together. Either pair could hide a disconnected decision,
  motivating the single-band controls below.
* Reassignment's null selected main effects, recorded the tie and issued no
  confident fail. The interaction selected pairwise terms and failed bias and
  coverage. Its bias interval was [11.24,12.75] in draw SDs and its SE ratio was
  inside the band. The primary interaction fit deliberately omits the shared
  interaction in both learners. Its error is a plant. No claim about calibration
  follows from one realization.

## Frozen cells and endpoints

Incorporate [G-pilot-v2](G-pilot-v2.md) in full for laws, independent truths, learners,
units, test counts, warning and eligibility checks, mutations, MCSEs and follow-up.
Call its unchanged `trial(cell, 7121902, i, controls=i < 100)`. The same zero-based
position in the nine-name tuple and the same spawned streams apply regardless of
execution order or shard count. Draw one independent outer sample per index. No
replacement draws or sequential stopping by result. All intervals of the primary
estimate are contextual. No primary bias or interval coverage test.

| Cell | n | Indices | Clean truth and controls on indices 0–99 |
| --- | ---: | --- | --- |
| continuous | 2,000 | 0–499 | ATE .6, negative control 0 versus adjusted 25/24, stale placebo and two SE rescalings |
| binary | 2,000 | 0–499 | ATE .2, negative control 0 versus adjusted .28 × 25/24, same perturbations |
| panel | 1,000 | 0–499 | SDR contrast 1.2, baseline and later control 0 versus adjusted 25/24, same perturbations |
| descriptive | 1,000 | 0–99 | ATE .6, actual versus leaked noise column, paired bootstrap draws at relative SD 0 and 4 |
| dummy_outcome, simulated_outcome, plasmode | 1,000 | 0–499 each | Generated ATE 0, .5, .5 respectively. Re-score with +.3 shift and halved SE separately |
| reassignment | 1,000 | 0–499 | Imputed ATE 0 in both cases. Main effects versus shared omitted interaction |
| survival | 1,000 | 0–499 | Risk difference .5(1−exp(−.8)), stale placebo and two SE rescalings |

Retain each printed p and verdict separately. Count two-sided p < .05 on the original
placebo, control and subset readings, including descriptive ones. Use .122 as the
gross-error benchmark for **both** survival screens. Report their nominal .05
comparisons separately. Point and panel subset and future treatment remain
descriptive. On each generated process count any actual joint failure. On
reassignment count any actual confident failure under the null. Count alternative
detection only when the report fails **and the bias interval lies wholly outside
[−.20,.20]**. A coverage or ratio failure alone cannot detect this plant. Keep all
ties in the denominator and tabulate both null and interaction outcomes by tie.
This design measures power against bias only on reassignment.

### Extra checks of verdict code

Run these on the first 100 indices only. The empirical controls from the pilot
remain in place. These checks add no new outcome or treatment draws.

* Feed each original subset's 20 fitted pairs, sizes, normalization and eligibility
  back through `validation/refute.py:5173–5220` with half or twice its full SE. The
  survival adapter imports these builders at call time
  (`validation/_continuous_survival_refute.py:276–294,496–506`). Check rho and
  both p-values against the pilot formula, tolerances 1e−10 absolute or 1e−9
  relative. Require the same rejection indicator. Preserve the original rung and
  require a matching survival verdict or a descriptive reading elsewhere.
* For all four 400-draw tests run four deterministic record substitutions through
  the original public call, requiring identical replicate IDs and seeds. Use
  estimates truth + .06(d + z) with equal positive and negative signs for each
  magnitude. For m draws use magnitude a, for the others
  √((399−m a²)/(400−m)). Hence the sample SD is .06 and standardized bias d.
  Set reported SE to .06 times the ratio below. Reassignment reuses its frozen
  null and uses its true propensity and identical arm means as synthetic nuisance
  records. In `validation/_reassignment.py:1003–1048` both the effect deviation and
  the propensity residual vanish. No correction remains except rounding.

| Required decision | m | a | d | SE ratio | Coverage by counting absolute deviations within 1.96 SE |
| --- | ---: | ---: | ---: | ---: | ---: |
| all inside | 20 | 2.5 | 0 | 1 | .95 |
| bias alone outside | 20 | 2.5 | .4 | 1 | .95 |
| ratio alone outside | 20 | 2.5 | 0 | .65 | .95 |
| coverage alone outside | 72 | 2.2 | 0 | 1 | .82 |

Require point readings within 1e−9 of these values, the indicated interval wholly
outside its band and all others wholly inside. Require L2 and the correct aggregate
decision, including no confident fail for the reassignment anchor. See
`validation/_readings.py:408–529`, `validation/refute.py:4762–4800` and
`validation/_reassignment_test.py:344–404`. This checks the logic linking each
reading to a verdict. No power estimate uses these manufactured records.

## Screening probabilities and interpretation

For each rate h report hits, denominator R, MCSE √(h(1−h)/R) and 99% equal-tailed
exact binomial limits. At R = 500 the reference MCSEs in table order are .00975,
.0146, .0134 and .00626. At R = 100 MCSE is at most .05 and .03 at .90.
Preserve each cell, primary support label and refutation rung separately. A mixed
label or missing reading prevents a full-denominator decision for that endpoint.
Report strata descriptively and preserve all incomplete counts.

The first alarm is the least k with P[Bin(500,p) ≥ k] < .001. These are binomial
sums evaluated before production, rounded for display. For p = u/1000 each sum
uses terms choose(500,j) u^j (1000−u)^(500−j) / 1000^500, from j = k through 500.

| Endpoints | Count | p | k | Tail at k−1 | Tail at k | Departure | Alarm probability there |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Point and panel L2 placebo and negative controls | 6 | .05 | 42 | .001545554 | .000863287 | .15 | .999996698 |
| Survival placebo and subset | 2 | .122 | 86 | .001054505 | .000690201 | .22 | .996670828 |
| Generated joint failures | 3 | .10 | 73 | .001143814 | .000726546 | .20 | .999275032 |
| Reassignment confident failures | 1 | .02 | 22 | .001407755 | .000606082 | .10 | .999998808 |

The sum of the twelve reference tails is .009345844872, an upper bound on any
initial alarm under the reference rates. A tail in [.0001,.01] requires the
separate reviewed confirmation from G-pilot-v2, base 7121903 and 2,000 trials,
400 paired controls. Report both and require the repeat tail < .001. Do not
launch confirmations under this brief.

Require at least 80/100 detections separately for each plant. At power .90 this
gate accepts with probability .9991924261. For p-based plants require p < .05.
For generated shifts require a failed report and failed bias reading. For halved
SE require a failed report and tally failures of SE ratio and coverage separately.
For reassignment apply the bias-only alternative criterion above. For descriptive
checks count an absolute difference between clean and leaked means above .2 and
a paired SD-4 drift above .10. Require positive stability spread and a zero-noise
maximum discrepancy below 1e−10 in all 100 pairs. A missed control gate precludes
clearance. An alarm requires investigation by the auditor. Runners make no verdict.

## Mechanical execution after review

Use expiring eight-vCPU, 32 GiB GCP workers, at most seven separate serial processes
per worker, single-threaded numerical libraries. Confirm capacity, setup, versions,
source import and pin before launch. Preserve 2 GiB free memory and poll aggregate
RSS. The largest observed single-process RSS was 413,768 KiB on survival. The other
peaks were below 289,000 KiB. Pilot elapsed seconds inside the probe were about
1.54, 2.03, 4.56, 3.26, 3.74, 3.67, 3.85, 19.15 and 98.03 in cell order.
Survival without the stale control took 64.30 seconds, reassignment without the
interaction 9.73. Imports added about five seconds per process. Extrapolation from
one trial per cell gives about 14 serial core-hours total or roughly two hours
with seven processes, before contention, setup and transfers. The pilot includes
no timing for the new decision-only replays. Check the first chunk timings before
assigning larger ranges.

Run from the audit directory. Set py to the pinned absolute interpreter, cells
to one comma-separated group below, lo and hi to one listed half-open interval,
and k to the worker's zero-based shard number. A group uses one command per
k = 0,…,6. Each process handles indices i with i mod 7 = k, sharing the imports.
Across VMs assign disjoint ranges. Never dispatch overlapping triples.

```bash
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export NUMEXPR_NUM_THREADS=1 BLIS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
timeout --foreground -k 10 3300 "$py" -u -B probes/G/main.py "$cells" "$lo" "$hi" --shards 7 --shard "$k"
```

* `continuous,binary,panel,descriptive,dummy_outcome,simulated_outcome,plasmode,reassignment`
  on [0,7), then [7,100). Validate the first seven production indices before
  continuing. They belong to the fixed production denominator.
* `continuous,binary,panel,dummy_outcome,simulated_outcome,plasmode,reassignment`
  on [100,200), [200,300), [300,400), [400,500).
* `survival` on [0,7), then [7,56), then ranges starting at 56,112,…,448
  and ending at min(start+56,500). Validate its first seven before continuing.
  A 56-index survival group projects to about 13 minutes or less on seven
  processes before contention. Run no other group on its worker concurrently.

Every trial uses an exclusive `runs/G-main/CELL/NNN.part`, flushes the stages and
publishes one verified `NNN.json.gz` through a temporary `NNN.pending`. Gzip stores
no source name or timestamp. Keep raw data and host details private. The coordinator
snapshots completed files every few minutes and at every range boundary, verifies
checksums, contents, expected index set and status, and commits and pushes each
checkpoint. Keep the session active with foreground polling every few minutes
through completion. Never end a turn mid-run.

On error stop assigning new indices in the affected group. Preserve all incomplete
markers, failed stages and statuses and report them to the coordinator. Check the
live job and private snapshots before any relaunch. Restore verified outputs and
reissue the same command on equivalent compute only for a range with no unresolved
partials. The driver verifies and skips completed indices and refuses a partial
or corrupt checkpoint. No rerun to change a result, no silent retries, no changes
to design, seeds, gates, tests or artifacts. Only unstarted work can resume
automatically. Verify final snapshots, clean library and worker/disk removal.

After collecting the full set of 4,100 files on the reviewed environment, run the
read-only summaries with the same exports. Save stdout to separate new JSONL files
under `runs/G-main/`. The summaries re-read each checkpoint and compute rates and
tails, leaving judgment to the auditor.

```bash
"$py" -B probes/G/main.py continuous,binary,panel,dummy_outcome,simulated_outcome,plasmode,reassignment,survival 0 500 --summarize
"$py" -B probes/G/main.py descriptive 0 100 --summarize
```
