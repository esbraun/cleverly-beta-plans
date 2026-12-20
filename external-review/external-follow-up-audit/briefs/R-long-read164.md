# R X164-F5 read-only q05 and numeric-twin diagnostics

**Hold for independent review and complete collection.** Freeze this
[reader](../probes/R/long_sampling_read164.py) and brief before opening
any main results. Follow the [declaration](../R-long-sampling.md),
[pilot scope decision](../R-long-sampling-results.md) and
[eight assignments](R-long-sampling-x164.md). All workers use plans
`89e12e53d3abb79a8ae1d79d8271e8552b6fa438`, library
`e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`, and the unchanged pilot
at `9a2998a7e749f1e996e971a58821367f5ae463e3`. No estimator imports,
new data draws, study launch, partial readout, 128k test or confirmation.

## Release and command

After checking the eight original finish markers, archive SHA256 sidecars,
backup receipts, worker terminations and assignment ledger, the coordinator
supplies one readout revision REV containing the reviewed files and all
deposits. Start in `external-review/external-follow-up-audit` in a clean
detached checkout on a fresh private GCP worker. Use the locked Python
3.13 environment, NumPy and SciPy. No extra sparse checkout paths.

```bash
test "$(git rev-parse HEAD)" = "$REV" || exit 64
bash briefs/short.sh long-read164 "$REV"
```

Dispatch before the generic long-* arm of short.sh.

```bash
long-read164)
    one long-read164 runs/R-long-x164/read164 780 -I probes/R/long_sampling_read164.py
    test "$(cat runs/R-long-x164/read164.status)" = 0 ;;
```

One 8-vCPU, 32-GiB VM for a one-hour lease including preparation,
transfer and cleanup. One reader, one thread per native pool. Hard cap
780 s. Plan under 3 GiB RSS for roughly 46,000 decoded fits and
bootstrap workspaces. The largest multiplicity matrix is 240 MB,
10,000 × 3,000 float64 entries. In total about 38 million uniformly
drawn indexes plus fixed self-checks. Capacity estimates only. The
wrapper records GNU time and peak RSS and stops at 3 GiB available RAM.

Keep the session active with foreground sleep-and-check polling every
few minutes through cleanup. Check the environment and `long-read164`
private uploads. Preserve `runs/wave-long-read164.txt` and
`runs/R-long-x164/read164.{jsonl,status,stderr,time}` even on failure.
The coordinator verifies checksums, checks contents, commits and pushes
checkpoints and preserves partials. Reconcile any interruption with
the private spool and uploaded records. No fit retries, replacements,
seed changes, manual amendments or reruns for a different outcome.
Hold on incomplete output. Require verified backups and no surviving
worker before removing VM and disk.

## Independent ledger

Each job is named rmain-x164- followed by the suffix below. Intervals
are half-open. The seed equals both the data and split seed.

| suffix | chunk indexes | fit and verify window starts | frame seeds |
| --- | --- | --- | --- |
| q05-a | [0,200) | 0,100 | [220000,220200) |
| q05-b | [200,400) | 200,300 | [220200,220400) |
| q05-c | [400,600) | 400,500 | [220400,220600) |
| q05-d | [600,800) | 600,700 | [220600,220800) |
| twin-a | [0,250) | 0,100,200 | [30300000,30300750) |
| twin-b | [250,500) | 250,350,450 | [30300750,30301500) |
| twin-c | [500,750) | 500,600,700 | [30301500,30302250) |
| twin-d | [750,1000) | 750,850,950 | [30302250,30303000) |

* Require each original `runs/wave-<job>.txt`, exact environment and
  thread records, the two full cell directories under
  `runs/R-long-x164/main` and the eight folders under
  `runs/R-long-x164/logs`. Validate each final fit and verify log,
  empty stderr, zero exit status, complete markers, matching start
  and stop indexes and exact worker stamps including twelve source
  and pilot blob IDs. Inflight copies cannot replace final logs.
* Match chunk bytes with **both** SHA256 ledgers and the exact sequence
  of 12 paired attempts per frame, crossing LTMLE and SDR, one and
  five folds, auto, old and either small (q05) or explicit (twin).
  Require canonical JSON, unique keys, pinned metadata, one frame per
  q05 chunk, three per twin. Require 40 finished commands, 1,800
  distinct chunks, 3,800 frames and 45,600 attempts before performance.
* Recompute truth via a backward recursion integrating L and Y conditional
  on the previous Y at each node with 32-point Legendre quadrature in
  each of 22 unit normal panels from −11 to 11. Check the original
  enumeration, independent forward recursion and deleted-lag control
  against the pinned truths. Use the recorded unrounded targets for
  coverage. Check all paired follower counts, maximum inverse weights
  and sub-.01 shares. Preserve every refusal. No silent exclusions.
* Recompute T1 (>5% clipped among scored rows for a node), the auto-only
  T2 (bounded probability below .01 and relative variance SD >.125)
  and inheritance by the contrast from a blocked level. Levels come
  first. Compare the exact flag and trigger counts to each chunk's
  independent verify record. Check status, interval scale, label, reason,
  bounds, finite positive SE, ordered interval, estimate inside limits
  and PositivityWarning on withheld targets. Inventory warning events
  by state. Record how many withheld readings the diagnostic-as-issued
  mutation would misclassify. Require a withholding witness.
* On twin check exact equality of auto and explicit bounds, estimate,
  diagnostic SE and limits by frame. A difference in issuance requires
  auto withholding from T2 or inheritance and explicit issuance. Require
  a T2 witness. Report paired issuance on all attempts, the 2×2 counts,
  and a separate difference where both fits returned. The all-attempt
  definition counts a refusal as no issuance.
* Malformed data, unresolved pending files, bad digests or disagreement
  with a verification log stop the reader. Statistical flags, refusals,
  unexpected labels, reporting issues, missing witnesses and failed
  mutations remain review holds even with status 0. No automatic finding.
  Require final complete record and inspect every hold.

## Frozen calculations

For the first 400 q05 five-fold LTMLE frames retain a separate fidelity
record with counts only. The 800-frame q05 replay is descriptive. Keep
n, arm, estimator, target, fold setting and label separate. No available
denominator below 500 may produce a coverage number, including a paired
intersection, diagnostic or warning subgroup. Give counts and gap alone
for those comparisons. Never use a withheld diagnostic as an issued
interval. The pilot driver checked the equality of the public and stored
limits and SE when issued. Stored plug-in values are all that remain when
withheld. Keep all returned diagnostics, withheld diagnostics, issued,
experimental issued, supported issued, quiet, any warning and individual
warning-class strata including PositivityWarning. Identical masks within
one arm and target can share arithmetic. A common-pair mask identifies
the same frames on both sides, irrespective of the marginal groups.

Report exact two-sided 95% Clopper–Pearson limits and binomial MCSE on
each rate. Use inclusive unrounded limits. On each eligible mask give
bias, sample SD, bias MCSE SD/√m, mean SE, SE ratio (mean SE/SD), signed
bias/SD and RMSE. For the last three metrics and differences give the
bootstrap SD and linearly interpolated .005 and .995 quantiles from
10,000 whole-frame resamples. Use default_rng(2220000) on q05 and
default_rng(32300000) on twin. Resample the original 800 or 3,000
frames with replacement. Apply one multiplicity matrix per stream
across all fits, multiplying the mask, masked centered errors, their
squares and masked SEs. Recompute all denominators. Flag undefined
bootstrap values without replacing them or presenting partial limits.
Paired comparisons use the intersection on all returned diagnostics
and each issued group. Report first minus second on these exact shared
frames. Use sample SD of within-frame indicator differences/√m for
paired coverage and issuance MCSE.

* For each otherwise reassuring reading halve both CI distances to the
  estimate and halve SEs. Require mutation coverage at or below the exact
  .0002 lower cutoff and 99% upper SE ratio below .93. Add half the
  observed subset SD to every point, keeping that shift fixed across
  resamples. Require |standardized bias|>.1, its 99% interval outside
  [−.1,.1], and larger RMSE. A failed control leaves the affected reading
  inconclusive. Before opening inputs the reader checks these operations,
  exact critical counts, resampling weights and exact confidence endpoints.
* At 32k separately tabulate historical never and contrast benchmarks
  .935 coverage, SE ratio [.93,1.07] and signed bias [−.1,.1]. Mark
  overlap with uncertainty unresolved. Require old plug-in ratio below
  small on never by >2 paired MCSE in each estimator/fold, actual old
  clipping and zero small-arm clipping before attributing the difference
  to truncation. Inspect always as a comparator and remember dense fits
  were excluded pilot controls only. No dense calibration claim.
* At 8k note auto minus old coverage below −2 paired MCSE and RMSE
  above +2 paired MCSE separately, for diagnostics and matched public
  subsets. Double auto errors in the paired RMSE comparison. Require
  the mutated RMSE excess above two of its own paired MCSE.
* No supported primary result is expected. Preserve any supported label
  and hold it for review. For unexpected ≥500 supported issued twin never
  or contrast intervals, retain the declaration's conditional screen
  only, with no primary verdict. Use the largest h with Binomial(m,.95)
  lower tail ≤.0002. Hits≤h is a numerical signal. Either side is near
  when 400(hits−h)²≤19m. Escalate every such near case for independent
  review even if a control failed. Any applicable 4R confirmation
  would need a new reviewed brief, 12,000 paired frames with both seeds
  starting at 35,300,000 and bootstrap seed 37,300,000. Never pool looks,
  make new comparisons on confirmation, or launch automatically. The
  q05 historical replay, experimental strata, always and diagnostics
  have no alarm. No clearance below 1,600 eligible observations.
