# H2 final disposition review

**Accept the metadata for one separately released final read.** The reviewed working snapshot at plans base `46810970998a8a056c80667ee2e51a9fed36dd39` closes all 544 keys. Include the [dispositions](runs/H-post-dispositions.jsonl), [additional approval](runs/H-post-approvals.jsonl), this review and the [run-b host evidence](H-post-run-b-results.md) in the clean release revision. This was a static review of deposited evidence. I did not run the reader, inspect private storage or independently determine available funds.

| Level | Measured | Budget deferred | Forecast hold | Blocked | Pending |
|---|---:|---:|---:|---:|---:|
| L0 | 88 | 68 | 0 | 116 | 0 |
| L1 | 36 | 63 | 4 | 169 | 0 |
| Total | 124 | 131 | 4 | 285 | 0 |

## Reconciliation

I compared the [ordered manifest](runs/H-post-main/scale-post-main-run-b/check.jsonl) against measurement names, both decision trees and the metadata in ledger order. Removing measured keys yielded exactly the 420 disposition labels in sequence, with no duplicate, smoke label, extra key or decision overlap. The 124 measured keys comprise 66 pilots, [two run-a starts](runs/H-post-main/scale-post-main-run-a/order) and [56 run-b starts](runs/H-post-main/scale-post-main-run-b/order). Preserve all five smoke records separately, including the expected raw refusal.

- The [reader](probes/H2/post_final.py) embeds [price-a quote 3](reviews/H-post-price-a.md). The sole additional approval has exactly seven fields and matches [price-b quote 17](reviews/H-post-price-b.md), both environment headers, the historical dispatcher digest and the run-b receipt review. The two order folders exhaust the approved attempts. No approval is needed for an unused price scenario.
- All 416 nonforecast entries contain only label, state, reason and review. Each blocked reason names a direct required predecessor already assigned an unmeasured terminal state earlier in the [ledger](probes/H2/post_routes.py). No blocked entry relies on a pending key. All 131 budget deferrals have measured predecessors. Their reason is the coordinator's allocation decision that no further timing hours were reserved after orders a and b. This makes no claim that these calls failed, exceeded resources or exhausted an account.
- The four forecast records add only host_job, total and projection. Each uses the independently reviewed [run-b boot](H-post-run-b-results.md#host-eligibility), `scale-post-main-run-b`, with integer total 33,664,737,280 bytes. The [check packet](runs/H-post-main/scale-post-main-run-b/check.jsonl#L1) establishes eight CPUs in affinity, no tighter listed ancestor quotas and the required environment. The absolute RSS threshold is 30,443,511,808 bytes after the 3 GiB reserve.

## Four immediate holds

Each full projection matches the corresponding [numeric](runs/H-final/scale-routes-hfinal-r1-a.jsonl#L45) or [grouped](runs/H-final/scale-routes-hfinal-r1-a.jsonl#L75) R1 scenario verbatim, including the path and recorded precision. The [gate](probes/H2/post_main_plan.py#L130-L154) uses same-kind P whole elapsed and whole peak, axis 0, power one, step three to A or ten to B without a narrower-width discount. Each reaches the 3,300 s limit on time alone.

| Disposition line | L1 refutation | Forecast seconds | Forecast bytes |
|---|---|---:|---:|
| 22 | Grouped A | 7,537.006 | 1,644,023,808 |
| 26 | Numeric A | 7,310.207 | 1,574,940,672 |
| 76 | Grouped B | 25,123.353 | 5,480,079,360 |
| 80 | Numeric B | 24,367.357 | 5,249,802,240 |

The ten remaining R1x keys lack required predecessors. Preserve them as blocked. All 420 exceptions are unmeasured.

The reviewed LF file SHA-256 values are `24d1631fdb44ffd249d055913f0a7e493269719e5bbdb99790cd26818f3c494d` for dispositions and `c1810a32562ce556be8936c768a77a41d4c36d1e607bc43873636c26a19cf272` for approvals. Reconcile any intervening attempt or evidence change before release. Under the [brief](briefs/H-post-final.md), require the 680-line final ledger, both approvals, totals above, no pending key, full exit and transfer checks and independent interpretation. No timing, restart, statistical or performance clearance follows.
