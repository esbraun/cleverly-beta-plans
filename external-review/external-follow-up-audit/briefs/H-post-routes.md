# H2 post-fit route and ledger reader

**HOLD for independent review and separate coordinator release per command.** This is a read-only check of the [approved design](H-post-main-design.md#reader-and-acceptance) and frozen measurements at library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. No fit, timing cell, replacement, replay, price approval, downstream release or inferential decision. Retain the [main remediation gates](../reviews/H-post-main-remediation.md) including the separate shell transfer controls, original smoke and pilot reconciliations, R1 decisions by kind, private evidence, fleet and budget checks.

## Mechanical handoff

One assignment per otherwise idle private GCE Spot worker, 8 dedicated vCPUs, 32 GiB, one hour including setup, external expiry, at most three workers project-wide. Use the [guide](../../../guide/study-vm.md) and [short dispatcher](short.sh) with a fresh private prefix, full reviewed pushed plans SHA in REV, clean complete plans and library pins, locked Python 3.13 dev/study extras, matplotlib 3.11.2, native pools at one, Agg and hash seed zero. From the audit directory on that worker alone run the syntax checks. The original H1 environments are needed even for the host check.

```bash
bash -n briefs/short.sh
python3 -B -c 'from pathlib import Path; [compile(p.read_bytes(),str(p),"exec") for p in Path("probes/H2").glob("post_routes*.py")]'
```

First approval candidate is only

```bash
bash briefs/short.sh scale-routes-check "$REV" check
```

Later alternatives each require a separate release on an immutable snapshot after timing stops. Select exactly one.

```bash
bash briefs/short.sh scale-routes-partial "$REV" partial
bash briefs/short.sh scale-routes-pilot "$REV" pilot
bash briefs/short.sh scale-routes-final "$REV" final
```

Keep the runner session active with foreground sleep-and-check polling every few minutes through exit and uploads. Reconnect after restart and reconcile existing work first. Never end a turn mid-run. Enforce lifetime through installation and transfer. The reader command has 600 seconds. Preserve environment, status, timing, stderr, complete or partial JSONL and archive hashes. Verify the dispatcher completion, status zero, empty stderr and exact output under `runs/H-routes/scale-routes-MODE.*`. The coordinator verifies, commits and pushes checkpoints and partials to the audit branch as received. Stop on discrepancies. Verify cleanup of processes, VM and disk. No automatic retry or overwrite. Keep job prefixes and outputs from different snapshots separate.

## Receipt checks

[Reader](../probes/H2/post_routes.py) check mode emits **two lines** with host evidence then passing controls and 544 keys. The other modes repeat that prelude then give five smoke records, 544 unique manifest records, 60 numeric n and 60 numeric p rows, eight categorical summaries and one footer, **680 lines**. The footer counts only the 544, lists unresolved keys including absences and flags further price review. Require every count independently. No synthetic control reads a live H2 pair. Temporary synthetic pairs and supervisor receipts are isolated.

Restore complete original pairs to `runs/H-post` and prior main attempt trees to `runs/H-post-main`. Independently reconcile all private prefixes, exits, inflight partials, no-start markers, hashes and clean pins against the branch. Missing private evidence is invisible here. Partial requires all smoke including the raw refusal and allows pending original pilots. Pilot requires the original 66 too. Neither mode silently skips a malformed pair. Main attempts must pass [prior](../probes/H2/post_main.py), prerequisite, gate and identity checks for measured credit. Keep started, failed or interrupted original pilot evidence outside measured credit and stop for independent recovery when it cannot verify. Final refuses pending rows. A clean exit can still leave evidence unresolved.

For exceptional dispositions only, use a separately reviewed tracked `runs/H-post-dispositions.jsonl` with one record per affected main label, fields `label, state, reason, review` where review names the independent decision. Never duplicate an existing automatic disposition or assign smoke or original pilots here.

* For untouched keys use `budget_deferred`, `blocked` with a terminal predecessor, or `forecast_hold` with host `total` bytes and full recomputable `projection`. These are unmeasured.
* For a reconciled unsuccessful main start add `attempt`, `sha256` of retained measurement bytes (empty input if absent), and `exit` as trimmed status text or null if missing. A matched start and absence of successful verification are required. Use `timeout`, `library_guard`, `refusal`, `crash`, `external_stop` or `invalid_or_partial` as supported by the summary. With no summary allow only external stop or invalid/partial after independent review. No completed summary can be overwritten. Retain raw failed and partial records and inspect discarded stages, warnings, stderr, active stage and recovery evidence directly. Uncertain starts or contradictory evidence stop review. These dispositions authorize no restart or automatic progression.

## Reading the evidence

[Work rules](../probes/H2/post_routes_work.py) retain the raw per-stage rows including warning categories. Read nested calls with the fixed [inputs and dispatch](../probes/H2/post.py) and report membership. Observed fields cover only stored evidence. The selected public call and deterministic policy are inferred from that code. The balance scenario assumes two arms and all numeric columns eligible, applies the batch rebuild and redraw cap and never substitutes for measured eligibility. Neither a table length nor drawing counts identify a reference. Calibration needs tested members, slopes and eligible work rows, including omission information. A drawn calibration plot, nuisance warning or completed assessment cannot supply these. Robustness limit solving, tipping probes, tilted and truncated targeting, and inner replay paths remain unresolved where required. A null crossing is valid. Distinguish the analytic binary bounds from continuous work.

Review every `unpriced_reasons` entry, especially `review_price` where the scheduling sheet used pilot_fixture. Compare planned and actual included members, omitted or deferred work, solver, redraw regime and preparation, including the input to plot_sensitivity. Do not advance a scheduling slope through unresolved work. Require separate conservative repricing under the design, full cap absent a defensible allowance, and review actual receipts before successors. This reader changes no gate or reservation. Compare each tool with [algorithm counts](../H-post-theory.md), its method guidance and advance cost statement separately. No documentation, warning timing, thread compliance, exact simultaneous copy count or defect verdict follows automatically.

Check cold and componentwise medians of warm repeats 1 through 3, estimates, separate previews or preparations, and operation. A refutation first call follows the preview and may benefit from imports. For each repeat divide operation wall by actual full refits if any, then divide by paired fit wall. Inspect ratios above one including isolated cold and noisy short calls. Retain prediction-only positive learner time for review. Residual wall less stored learner union includes instrumentation and unwrapped work. Raw intervals and warning text are absent. Reconcile the 60 ordered successful serial refits to the preview by 20-entry **model fit** sums only. Never assign per-test predictions, wrapper times or calls. Inspect any discrepancy including failed verifier pairs, comparing to the exact prediction or nearest licensed endpoint. Flag strictly beyond twofold. Inspect stage increments above eight times eight bytes per element of the larger of the encoded design and largest supplied matrix.

Read axis points in size order within the fixed series. Compare only uninterrupted matched operations with agreeing repeats, separately from their preparation. Regress log warm median operation overhead and log maximum sampled operation RSS increment separately on log size with intercept. Keep zero values and withhold the affected metric across the segment. Require three positive points for each fit. Unknown points carry reasons and split both series. Segment contributor labels and sizes record the policy used. No extrapolations are issued. Categorical maxima include nondominated observed coordinates. Read both joint decisions separately.

## Negative controls

[Controls](../probes/H2/post_routes_checks.py) include the original pilot mutations and [main synthetic checks](../probes/H2/post_main_checks.py) for manifests, measured gates, opposite J projections, missing dependencies, unknown successor charges, changed prerequisites, orphan and contradictory packets, interrupted starts, no-start and successful verification. Additional mutations cover duplicate dispositions, kind and width, warm order and median, empty reports and figures, fit and refit counts, positive prediction clocks and absent access, failures, wrong design denominator and peaks, serial order and shifted block sums, null crossing, count boundaries, full/reduced/normal crossing, calibration omissions and floors, unresolved nested work, changed solver, two-point withholding, known quadratic log slope, zero RSS and missing axes. The original monitor runs against substituted memory, poll, clock and child at the live limits. Available RAM equality passes entry. The separate main shell check remains required for post-transfer 3,499/3,500 seconds and failed transfer. No synthetic pass establishes actual durability or workload eligibility.
