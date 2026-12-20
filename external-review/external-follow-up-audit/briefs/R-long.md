# R fixed-input checks for X163 through X172

Audit cleverly-tmle at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.
[Case ledger](../R-long.md) and [source pins](../probes/R/long.py).
One GCP audit worker has two hours including setup. Run one cell at a time.
These checks compare exact responses on fixed frames. Bootstrap resamples,
multiplier draws and placebo permutations are internal to the original calls.
No new simulation, scale measurement, registered study, pytest or library edits.

## Assignment

The coordinator supplies the approved full plans revision as `REV`. Begin in
`external-review/external-follow-up-audit` in a clean detached checkout.

```bash
test "$(git rev-parse HEAD)" = "$REV" || exit 64
bash briefs/short.sh long-all "$REV" categories,views,separate,hazard,classes,trim,identity,bca,blip,control,placebo,keys
```

Use [short.sh](short.sh) with Python 3.13, the locked dev and study extras,
one thread per native pool, Linux /proc, GNU time, timeout and setsid. CatBoost
is used on the two classifier cases only. The worker needs authenticated read
access to both Git origins and private artifact upload access.
[long.sh](../probes/R/long.sh) fetches five historical **plans** revisions with
`--depth 1 --filter=blob:none`. It uses `git show` on those revisions, the
approved plans checkout and the pinned **library** for the named files only.
The driver checks Git blob IDs before executing selected lines. No older library,
expanded checkout or additional download is needed. A missing or mismatched
source blocks its case. Keep the failure and report any unstarted cases.

| task | cap in seconds | fixed input | required records |
| --- | ---: | --- | --- |
| categories | 300 | n=500, 2,000, 4,000 and 1,500 panel units | Inline fit, p05, alternative types, three r12 values, panel histories |
| views | 300 | n=2,000, 1,500 and 600 | Point and discrete survival strings, integer and categorical codes, two continuous-time results |
| separate | 360 | n=2,000 before r07 restriction | r06 folds 1, 2 and 3, two repeats on 3, r07 point and one node, restored treatment |
| hazard | 360 | n=1,500 | Iterated and hazard warnings and support tables on three settings, point comparator |
| classes | 420 | n=2,000 and 600 | Three pseudo-regression routes, four count routes, positive fits and refusal counters |
| trim | 780 | n=1,200 | Both estimators, four fixed index draws where eligible, B=60 SDR intervals and draws, two trim settings |
| identity | 420 | n=1,200 | Three identities and two unbounded mutation gaps |
| bca | 780 | n=1,200 | B=60 LTMLE ordinary and forced-refit tables plus retained differences |
| blip | 240 | n=300 and 1,200 | 10, 39 and 40 clusters, 40 with bands off |
| control | 360 | n=400 | Three classifier fits, planned and actual refusals, regressor controls and fit counts |
| placebo | 240 | population n=2,000 | Two sampling fractions, placebo summaries, permutation and within-outcome mutation counts |
| keys | 90 | n=1,000 | Original comparisons, pandas and polars copies, label edits |

Caps total 4,650 seconds. The historical q04 was about two minutes and q02
under a minute. Expect seconds to a few minutes per case. No current pilot
timings. Each case stops before 20 minutes. The dispatcher tests elapsed shell
time before acquisition and again before launch, with 600 and 180 seconds
of reserve respectively beyond the case cap before 6,750 seconds. End before
lease expiry. No timeout extensions. The supervisor checks 3 GiB of available
memory before launch and polls at 0.25 second intervals during each case.

## Checkpoints and recovery

Check the environment upload and each `long-<task>` upload at completion.
`one` writes `runs/R-long/<task>.{jsonl,status,stderr,time}`. Stdout is text.
Record the status, stderr, final `finished <task>` and any missing observations.
A zero status alone cannot establish success because some scripts catch exceptions.
Preserve all partials, including status 77 on low memory and 124 or 137 on timeout
or kill. Exit 75 can indicate an existing output or insufficient time.

Keep the session active with foreground sleep-and-check polling every few minutes.
After a restart, check the worker and reconcile partials and verified uploads
with the coordinator. On a fresh worker resume only unstarted task IDs, same REV,
new suffix such as `long-rest1` and a comma list limited to those IDs. Never
repeat a completed or interrupted case to change a result. Make no design, seed,
threshold, source or Git changes. The coordinator verifies, commits and pushes
checkpoints, handles cleanup and interprets the evidence.
