# R X165-F10 independent main readout

**Hold for independent review.** Freeze this brief and
[processor](../probes/R/long_sampling_read165.py) before opening the
X165 outputs for analysis. No changes to the
[declaration](../R-long-sampling.md), [worker assignment](R-long-sampling-x165.md)
or [pilot gates](../R-long-sampling-results.md). No estimator calls,
new data draws, registered studies, partial inference or confirmations.
The only simulation here is the declared bootstrap plus a small fixed
arithmetic control. The processor reads deposited bytes and writes stdout.

## Assignment

The coordinator supplies REV containing the reviewed reader and the
complete reconciled deposit. On a fresh private GCP audit VM start in
`external-review/external-follow-up-audit` in the clean detached checkout.

```bash
test "$(git rev-parse HEAD)" = "$REV" || exit 64
bash briefs/short.sh long-read165 "$REV"
```

Use this arm before the generic `long-*` arm of short.sh.

```bash
long-read165)
    one long-read165 runs/R-long-x165/read165 480 -I probes/R/long_sampling_read165.py
    test "$(cat runs/R-long-x165/read165.status)" = 0 ;;
```

Use locked Python 3.13 and the existing library pin. No extra sparse
checkout paths. One process, native pools set to one, 480 s hard limit.
Capacity estimate under 1 GiB for the parsed records and batched
calculations. About 100 million bootstrap indexes, in blocks of 100
replicates, with a single matrix of sufficient statistics per cell.
Allow 30 minutes including setup and transfers on an 8-vCPU, 32-GiB
VM within the minimum one-hour launcher reservation. The wrapper monitors available memory
against a 3 GiB stop floor and records GNU time, peak RSS and status.

The coordinator verifies original upload checksums, complete worker
termination, clean provenance and the original `finished rmain-x165-a`
marker before release. The reader requires the original
`runs/wave-rmain-x165-a.txt`, the four directories under
`runs/R-long-x165/main` and final fit, verify and inventory logs including
status and stderr under `runs/R-long-x165/logs/rmain-x165-a`. Inflight log
copies cannot substitute for final logs. The reader does not need the
original fitting environment or its Git history. Source stamps are
fixed to plans `89e12e53d3abb79a8ae1d79d8271e8552b6fa438`,
library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`, pilot
`9a2998a7e749f1e996e971a58821367f5ae463e3` and the eleven Git blob
IDs recorded in the worker stamp.

Keep foreground sleep-and-check polling every few minutes until the
worker finishes. Check both private checksum-backed archives, environment
and `long-read165`. Preserve `runs/wave-long-read165.txt` and
`runs/R-long-x165/read165.{jsonl,stderr,time,status}`, even on a hold.
The coordinator checks contents, commits and pushes each checkpoint
and any partial output. On restart reconcile existing uploads and worker
state first. Never repeat a fit, replace data, change an artifact or retry
for a different outcome. A missing packet or interrupted calculation
requires coordinator review. Verify worker termination and backups before
cleanup.

## Reconciliation and holds

1. Independently reconstruct the four fixed-noise contrasts and rare-cell
   probability by tensor composite Legendre integration on 22 unit panels
   spanning [−11,11]. Use the binomial survival function for the K≥6 mass
   and PMF for the K=6 conditional probability. Check the pilot values and
   all 12 worker starts. Only exact targets 2, .7, .5 and 3.2 enter this
   analysis, in the declaration's order.
2. Check the four fit, verify and summary commands. Require matching
   stamps, empty stderr, status zero and completion markers. Match every
   compressed SHA256 with both publication and verification records.
   Independently require canonical payloads with no duplicate keys, exact
   metadata, 204 distinct 50-attempt chunks and every seed pair in order.
   This includes 200 historical, 4,000 tail, 4,000 milder and 2,000 dense.
   No eligibility filtering or performance calculation before global
   reconciliation. A missing or malformed attempt, unexpected exception
   or nonfinite field is a hold. No available-case replacement.
3. On all 4,000 tail attempts test P(K=6 | K≥6) by summing the binomial
   outcomes no more probable than observed, allowing the same 1e−7
   relative tie tolerance as the exact library test. Reconcile with the
   two-sided binomial test and worker summary. Require all K≥6, p>.001
   and p≤.001 when stuck at six. Rebuild all cell information from the
   four counts and require no accepted fit below the floor or below six.
   Failure of the sampler or floor implication suppresses the entire
   performance readout. Preserve the inventory and hold (exit 2).
4. Match the independent classifications to the worker inventories and
   report refusal names, messages, affected seeds, warning events, warned
   attempts by state, support rows, reasons, and withheld and issued
   counts. Cross-check statuses, scales and interval centers. An unexpected
   return, reporting flag or unclassified refusal makes the affected
   cell provisional until inspection. A structural, count or metadata
   mismatch fails closed. A successful exit does not override review flags.
5. The historical 200 supply flow only. Use separate masks on each target
   for all returned diagnostics, withheld diagnostics, all issued intervals,
   supported issued and experimental issued, plus presence and absence of
   any warning and of each named warning (always include PositivityWarning).
   Identical masks share arithmetic within a target only. The subsets
   field lists those names. Only the exact `supported_issued` subset can
   own a primary decision. The worker checks public CI and SE equality on
   issuance. The stored diagnostic triple then gives those same limits.
   All other diagnostic triples remain diagnostic.

## Computation and decisions

* Use unrounded inclusive limits. For rates give numerator, denominator,
  MCSE √(q(1−q)/m) and exact central 95% Clopper–Pearson endpoints.
  Flow frequencies use all attempts. Coverage uses its own subset count.
  The population fields multiply conditional acceptance and issuance,
  their errors and confidence bounds by the fixed K≥6 mass. Keep coverage
  conditional on issuance. Never pool ordinary and conditional draws.
  **No coverage rate or performance screen below 500** on any mask, even
  for diagnostics. Give m and the gap only. No clearance below 1,600.
* Bias is mean signed error. Give sample SD, bias MCSE SD/√m, mean SE,
  mean SE/SD, signed bias/SD and RMSE. Bootstrap the last three and
  their paired mutation differences using 10,000 resamples of the
  original attempt count per cell. The same attempt indexes apply to
  all targets and masks in that cell. Use default_rng(base+2,000,000),
  hence 32,700,000, 32,800,000 and 32,900,000 for tail, milder and
  dense. Tabulate multinomial counts from uniform integer indexes.
  Multiply counts by each mask, masked centered errors, their squares
  and masked SEs. This reapplies eligibility after resampling, including
  the effect of refusals on the resampled denominators. Use sample
  bootstrap SD as MCSE and linearly interpolated .005 and .995
  percentiles. Any undefined replicate is counted and suppresses its
  uncertainty interval. No resample replacement. No X164 paired-arm
  controls or within-SNMM comparisons across different targets.
* On each eligible mask halve both interval distances to the estimate and
  halve every SE. Require the shortened coverage to hit the same lower
  cutoff and the half-SE ratio's 99% upper limit below .93. Give paired
  coverage change MCSE from the SD of indicator differences divided by
  √m. Add half the original subset sample SD to every estimate, freezing
  that common mutation across its bootstrap draws. Require absolute
  standardized bias above .1 with its 99% interval wholly outside
  [−.1,.1] and higher RMSE. Failure makes a reassuring comparison
  inconclusive. It cannot erase a numerical signal or near-line trigger.
* Only the four supported issued targets in each of tail and milder are
  primary. Require m≥500. Let h be the greatest count with Binomial(m,.95)
  lower tail ≤.0002. Signal at hits≤h. Both sides are near when
  400(hits−h)²≤19m. Check cutoffs 455, 1,486 and 2,994 at m=500, 1,600
  and 3,200, respectively, plus the crossing, exact endpoints and a
  direct-index versus counted-weight control before opening the deposit.
  Never reallocate unused error budget. Dense and every other mask are
  descriptive. No automatic finding or equivalence verdict.
* Require terminal `complete` with 10,200 attempts and inspect all
  inventory holds, cell reviews, control failures, suppressed denominators,
  first-look signals and confirmation requests. At a near line preserve
  the first look and request a separate reviewed 16,000-attempt run per
  triggering cell for the triggering targets only. A confirmation adds
  5,000,000 to both seed streams and the bootstrap seed. Require that
  fresh test itself to signal before treating a near case as a signal.
  Never pool, add a third look or launch automatically. No confirmation
  is authorized by this brief.
