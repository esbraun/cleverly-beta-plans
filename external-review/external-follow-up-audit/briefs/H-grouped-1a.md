# H supplement 1a · paired panel pilots only

**Hold.** This is a candidate mechanical brief under the [reviewed design](H-supplement-design.md) and [review conditions](../reviews/H-supplement-design.md). No release, reservation or acceptance. Protect H1, H2 including its reader, A and R first. Require independent implementation, controls, manifest and price review, live ledger and private attempt reconciliation, clean pushed plans SHA, verified numeric receipts and explicit coordinator release for this one attempt. No changes to H1, H2 or the library. No descendant authorization.

## Conditional price

[Numeric H1 pilot files](../runs/H-ladder-pilot/) at P are proxies only. Seconds below are rounded. U includes plan and startup. Peak is sampled estimate tree bytes. Before approving the price, independently confirm the status sidecars, pin, environment, four calls, plan, startup and peaks against the files. The prepare step repeats those checks and preserves exact totals and SHA-256. Stop on disagreement.

| Route | Four fit walls | U | Peak | Allowance |
| --- | --- | ---: | ---: | ---: |
| GL L0 | .558, .421, .421, .421 | 10.78 | 332693504 | 120 |
| GS L0 | .538, .396, .393, .394 | 10.71 | 332394496 | 120 |
| GL L1 | 27.861, 27.787, 27.862, 27.861 | 11.87 | 525254656 | 450 |
| GS L1 | 22.631, 22.622, 22.624, 22.622 | 12.14 | 529862656 | 450 |

Use max(11,U) + 1.5 × (1.48 × sum of four fits + 30) as a lower bound on these allowances. The extra 30 s budgets 6 s per frame for label construction, encoding and streamed audit over at most 1.48 million baseline entries per pass, against numeric L0 full calls under one second. The 450 s allowances leave additional room for nonlinear CatBoost changes. For **each** raw route allow 90 s for two separate fresh processes including both construction refusals. This covers twice the numeric L0 startup per path plus 20 s per path for 100k numeric entries, 1k labels, a 500-level sort, rejection before expansion and receipt checks. The largest numeric peak times 1.48 stays below 1 GiB. The gate requires at least 4 GiB available, including 3 GiB protected, with no reduced-work fallback. These are planning estimates. Admission rests on live resources.

Two hours on one isolated Linux GCE worker, eight vCPUs and 30–33 GiB. Six ordered launches total 1,320 s. Add 180 s for prepare and read, 240 s for the six gate and verification pairs, 880 s for 22 archives at 40 s each including environment, and 180 s extra for pins, polling and contingency. With 300 s setup and 120 s dispatch, both tests pass at these assumptions. The first gives 1 + ceil(2800/3600) = 2. The second gives ceil((420 + 2800 − 450 + 3500)/3600) = 2. Reprice both if anything changes. Extra snapshot transfers during overruns consume contingency and may force a stop. No assumed refund.

## Mechanical sequence if separately released

Use a new worker and empty private object prefix. Check at least 6,720 seconds of remaining lifetime immediately before invoking short.sh. Use the pinned checkout's audit directory and replace PLANS_SHA with the released full revision. The only initial command is

```bash
bash briefs/short.sh scale-grouped-1a-a PLANS_SHA 6600
```

The [arm](H-grouped-1a.sh) uses the shared locked study environment and library e42b72ba6b8aea7dde178f4c02ab8eb85654a62e. The [manifest and independent reader](../probes/H2/grouped_read.py) fix the order. Run GL then GS at raw L0 1000×100, then GL and GS grouped L0 10000×100, then that pair grouped L1. Keys are versioned h1a. No aliases, partial order or automatic relaunch. Review all previous prefixes and the new namespace for collisions before reserving. The two raw keys each bundle one fresh plan process and one fresh estimate process. At the pin, construction rejects x99 before either subsequent call. An unexpected path, admitted raw input, learner, missing remedy or wrong cardinality blocks progression.

The [driver](../probes/H2/grouped_cell.py) uses H1 inputs, index, folds, seed, models and supplied weights. Only x99 changes. Each call starts at study construction. Separate frame, call and audit samples include worker descendants. Compact column digests test the prepared baseline including every indicator row. The reader reconstructs the untouched frame, ordered indicators, actual fold assignments and contrast. L0 consumes the first five numeric columns of the baseline-first history under the pin. Record model input and fitted widths. Inspect any departure from the numeric node pattern and any change in width or column order before interpreting the result. Retain warnings, stderr, learner intervals, prediction calls, raw and supplied design units, native pool limits and resident thread maxima. Resident thread count alone cannot establish simultaneous CPU use. Reconcile with affinity, quotas and observed CPU use before acceptance. Audit work contributes to whole elapsed and whole peak only. The raw controls have no timing verdict.

The worker repeats admission after immutable gate transfer. Require at least 3,500 seconds remaining under the 6,600 s shell limit, available machine and cgroup memory at least 4 GiB, the live 3 GiB floor and the strict RSS cap. The 3,300 s watchdog covers both processes. Allowances never terminate a case. Stop on any failed verification. Planted failures mutate records only, including shuffled columns, altered labels and untouched data, late refusal, hidden preview fit, wrong width, wrong reference, fold drift, interrupted sequence, duplicate manifest and stale warm summary. Require passing controls before accepting any output.

## Custody and recovery

Runner stays active with foreground checks every few minutes until deletion, including after any restart. Verify, commit and push checkpoints and partials immediately as received on the authorized plans branch. Preserve the immutable per-worker archives and their SHA-256 files. Expect environment, prepare, then gate-KEY, cell-KEY and verified-KEY for each key, then read and exit. Inflight snapshots occur at 1,600 s intervals while running. A transfer failure, nostart, anomalous stderr, guard, timeout, crash or missing part stops the sequence. Preserve exit and any partials immediately. After interruption reconcile local storage, private generations, hashes, started markers and cloud logs. A transferred start decision without definitive evidence of nonstart is uncertain. Never repeat a started or uncertain key. Recovery requires separate review of untouched keys, new suffix, amended manifest, new prices and fresh release. Confirm VM and disk deletion and charge the reservation.

Coordinator independently validates hashes, exact archive membership, identical overlapping files, revision, clean logs, zero statuses, six distinct starts and receipts, gates, all planted failures and final read against the immutable packets under runs/H-grouped-1a/scale-grouped-1a-a. Require the reviewed timing and count checks, both per-path raw refusals, a manual warning-order and CPU review, and comparison with the runtime guide and method pages before a finding. Escalate rises above eight design units, unexplained count changes and possible oversubscription. The paired comparison changes a predictor and width together. No encoding-only, slope, simultaneous-copy or joint-size claim follows. Leave §7 open.
