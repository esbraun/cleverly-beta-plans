# R longitudinal sampling pilot · X164-F5 and X165-F10

**Hold for independent design review and coordinator release.** This brief
allows only the excluded feasibility pilot. [Declaration](../R-long-sampling.md),
[driver](../probes/R/long_sampling.py), [dispatcher](R-long-sampling.sh).
No historical stream, inference run, registered study, tests, library changes
or other worker tasks. A clean pilot does not release a main run.

## Assignment

Use one fresh 8-vCPU, 32-GiB GCP audit VM. Allow 45 min including setup,
transfer and shutdown. Run serially in one isolated Python process with
no worker children. The coordinator supplies the full approved plans SHA
as REV. Start inside `external-review/external-follow-up-audit` in its clean
detached checkout. Use only the existing worker service account and private
audit storage. No historical fetch or extra sparse paths.

```bash
test "$(git rev-parse HEAD)" = "$REV" || exit 64
bash briefs/short.sh long-sampling-pilot "$REV"
```

[short.sh](short.sh) checks the clean revision and library
`e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`, locks Python 3.13
and dev/study dependencies via uv, sets native thread pools to one,
captures an environment record, and invokes
`one long-sampling-pilot runs/R-long-sampling/pilot 1080 -I probes/R/long_sampling.py pilot`.
The cap includes imports and truth checks. The wrapper polls available
RAM at 0.25 s with a 3 GiB stop guard and records GNU time and peak RSS.
At the published C2 five-fold LTMLE mean of about 11.5 seconds, eight
such large five-fold fits plus eight in-sample fits should leave room for
the smaller cases. This is a planning extrapolation using the pin's
`tests/canonical/cumulative_bound_rate/readings.csv`, not a current timing.

## Excluded observations

No pilot draw enters a statistical estimate or test. Do not calculate
coverage, bias, RMSE, SE ratios, pilot pass fractions or MCSEs. These
attempts are deterministic wiring checks and serial resource observations.

* X165 uses eight attempts i=0…7 per case j=0…5 in order weak, tail,
  milder, dense, K=5 and K=6. Data seed 8,165,000 + 100j + i and fit seed
  9,165,000 + 100j + i. K controls use the same conditional construction
  as tail with K fixed, never changing an observed treatment after Y.
* X164 uses two attempts i=0,1 per combination below. Data and fit seed
  8,164,000 + 100j + i. Cross each row with LTMLE and SDR, one and five
  folds, and every listed bound, paired within seed. Grid indexes start at
  zero. The [declaration](../R-long-sampling.md) defines these names.

| j | law | n | arms |
| --- | --- | ---: | --- |
| 0 | dense always | 2,000 | auto, old |
| 1 | dense never | 2,000 | auto, old |
| 2 | A1 | 2,000 | auto, old |
| 3 | A1 | 8,000 | auto, old, explicit |
| 4 | rare | 8,000 | auto, old |
| 5 | A1 | 32,000 | auto, old, small |
| 6 | A1 | 128,000 | auto, old |

## Checkpoint and recovery

Keep the session active with foreground sleep-and-check polling every few
minutes until all processes finish. Check the separate environment upload
and the single `long-sampling-pilot` upload with their SHA256 sidecars.
Preserve `runs/wave-long-sampling-pilot.txt` and
`runs/R-long-sampling/pilot.{jsonl,status,stderr,time}` even on failure.
The coordinator verifies the hashes, commits and pushes each checkpoint
including partials to the audit branch. Verify no surviving process before
VM and disk removal. On restart reconcile the worker and saved partials
before any action. Resume by retrieving pending uploads. An interrupted
attempt needs a new reviewed continuation covering only unstarted IDs.
Never replace a failed, timed-out or completed draw or edit a seed, law,
threshold, probe or artifact. Report the counts, exit code and missing
records without interpreting study results.

## Review before main design release

Require status 0, one truth record, 48 distinct X165 and 128 distinct X164
attempts with exactly the IDs above, one terminal count of 176 and the
wrapper finish marker. Check finite ordered diagnostics, positive SEs,
reported labels, reasons, warnings, statuses and all expected names.
Any unexpected result holds release for investigation. Specifically check

* both independent quadratures and structural contrasts agree at the
  tolerances in the declaration, the deleted-lag mutation fails and
  the conditional sampler produces exactly its requested K,
* each K=5 control returns the node-2 weak-information DataError, K=6
  exercises the other side of the floor, and all below-floor histories
  refuse by name. Inspect any fit error on the eligible side, record
  other refusals and require actual interval issuance in tail, K=6,
  milder and dense before declaring a feasible coverage design,
* X164 has at least one actual clipped prefix with withholding and one
  unflagged interval. Recompute the flags as declared. Verify each
  numeric-bound identity. Check the 32k small bound really doesn't clip,
  both dense routes run, and the explicit 8k arm exercises the numeric
  twin of auto. Inspect at least one T2-only difference in issuance at
  8k, and at least one rare follower weight above 1,000. A missing
  witness leaves its control open. No discretionary pilot extension.

Record GNU-time peak and the serial cumulative process high-water values.
Per-attempt seconds include generation and extraction. They are capacity
inputs only, with no scale claim. Before main release apply the memory,
wall-time, checkpoint and confirmation reserves in the declaration.
A separate reviewed production dispatcher and brief must be frozen first.
