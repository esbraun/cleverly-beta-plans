# H2 main post-fit preflight and supervised batches

**Hold. No dispatch, live pilot acceptance or timing release.** This implements the [revised design](H-post-main-design.md) through preflight, reservations and individual measurement receipts. The frozen [pilot](H-post-pilot.md) owns the smoke and P records, even when interrupted. This brief cannot authorize their replacement. Actual smoke and pilot reconciliation, independent implementation and price review, approved input and command SHAs, live budget and fleet checks and the coordinator's explicit release remain necessary. The route-specific final reader, segment slopes, evidence decisions and supplemental tools remain separate work. Library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`, read-only. These are fixed-input resource checks.

## Interface and environment

Use only a reviewed, pinned, clean GCP checkout under the [VM guide](../../../guide/study-vm.md) and [handoff](../handoff.md). Dedicated 8-vCPU 32-GiB Spot worker, one assignment, no concurrent work. Stay within the shared three-worker quota. The new [supervisor](H-post-main.sh) is sourced in the existing shell. The coordinator must separately install and review this arm **before** the broader `scale-post-*` arm of [short.sh](short.sh).

```bash
    scale-post-main-*) source briefs/H-post-main.sh ;;
```

No dispatcher change is included here. Keep the common environment backup and the fourth-argument attempt suffix. `short.sh` sets the working directory, native pools at one, Agg, locked Python 3.13 dev and study environment, `pin`, `root`, `py`, `job`, `dest` and the pilot's library setup. Require the full audit directory including tracked pilot and H1 JSONL/status pairs, all prior main decisions, no-start markers and verification receipts. Verify full pushed plans REV and library pins and no conflicting job, private prefix or partial on any VM. Never run on a desktop. The preflight checks GCE DMI, CPU count, affinity, cgroup v2 ancestor CPU quotas and memory ceilings, host memory, recorded threads and package versions. Stop if the effective launch resources differ from the guide. A worker has to match the priced RAM total exactly.

## Mechanical commands after release only

Each dispatcher line denotes a **different** fresh lease. From the audit directory use a unique private launcher label and lowercase attempt suffix for each job. REV is the coordinator's exact approved plans SHA for that command. LIMIT is remaining lifetime at dispatch less 120 s, in seconds. It includes setup. The outer launcher and operator must enforce expiry and monitor the common environment upload as well as the new bounded uploads. No examples below grant permission to execute them.

First validation on an approved GCP worker uses no timing cells. Before dispatch on that worker syntax-check the files in its plans checkout. Compile in memory only.

```bash
bash -n briefs/H-post-main.sh
bash -n briefs/short.sh
python3 -B -c 'import pathlib; files=list(pathlib.Path("probes/H2").glob("post_main*.py")); assert len(files)==3; [compile(f.read_bytes(),str(f),"exec") for f in files]'
bash briefs/short.sh scale-post-main-check "$REV" "$LIMIT" a check
```

Allow one hour for a short check or inventory, including installation and backups. The [checks](../probes/H2/post_main_checks.py) run on every mode before access to current H2 measurements. Expect 546 lines in `check.jsonl`, comprising host evidence, 544 ordered keys and a final control marker. Confirm 66 original pilots, R1 2, A0 170, Z0 68, A1a 18, A1b 63, A1c 15, M1 64, J1 12, R1x 14, N1 and W1 26 each. This covers the manifest, both arms of J, time and memory equality, R1 price, blocked versus missing dependencies, scheduling, price binding, synthetic zero/positive model and prediction access and original pilot arithmetic controls. It does not test the future final reader.

After separate pilot completion, validate and price with no estimator calls. Inventory is optional as a standalone job since price and run repeat it. Allow one hour per read-only job, subject to setup and transfer checks. Review the complete manifest and choose exact slices. These example alternatives price both deferred P keys separately and together and the first A1a, A1b and A1c coordinates. They do not release those subsets.

```bash
bash briefs/short.sh scale-post-main-inventory "$REV" "$LIMIT" a inventory
bash briefs/short.sh scale-post-main-price "$REV" "$LIMIT" a price \
    'R1:1-1+R1:2-2+R1:1-2+A1a:1-6+A1b:1-21+A1c:1-5' "$T"
```

Use T at least eight seconds per key and no less than the observed allowance for **all** gate, verification and checkpoint work outside the measurement clock. Price the added decision and verification transfers, not just the pilot's single result upload. Increase setup and reader margins separately if needed. The [planner](../probes/H2/post_main_plan.py) accepts one-based inclusive slices within each group. A comma combines disjoint slices in manifest order into one proposed assignment. A plus separates up to 64 mutually independent price scenarios using a common input snapshot. Never run overlapping scenarios. Use only one proposal per run. R1 is dedicated, numeric then categorical. No R1x until the corresponding P result, block counts and actual gating projections receive separate independent review.

The [driver](../probes/H2/post_main.py) writes 550 inventory lines, five smoke controls, 544 keys and one footer. Each record gives the label, state and measured aggregate or reason. A clean inventory can include pending keys. Pricing requires the five successful smoke checks (including the raw refusal) and 66 pilot receipts, with original verification, correct status, order, environment, count, peak and denominator checks. Independently inspect every warning, member status, deferred analysis, no-refit prediction access, preview, failure, result and planned bound before approval. A clean process exit cannot establish those conclusions.

`price.jsonl` has one JSON object per scenario with `sheet` and its canonical `sha256`. It binds the selected keys, code identities, pilot digests, measured dependencies, machine RAM, cost inputs and hours. Review per-kind R1 inputs F, U, r and V, peak forecasts, first-step holds, route uncertainty and full-clock gates separately from lease prices. Confirm actual hardware, credential scope, ledger, upload allowance, 3,500 s final start reserve and setup. Use shorter subsets if more than 12 h, underfunded or uncertain. No all-blocked lease. A1 has three independent price groups. Prefer joint defaults and comparable points on both axes before more edges. The prior blanket four-hour A1 proposal is withdrawn.

For the subsequent reviewed batch use the single literal SPEC, unchanged T, reviewed PRICE digest and approved HOURS (1–12), with new REV containing any required deposits. Reserve at least the priced hours and do not exceed the approved hours. No command starts any cell until the coordinator has approved the exact proposal and all its prerequisites.

```bash
bash briefs/short.sh scale-post-main-run "$REV" "$LIMIT" a run \
    "$SPEC" "$T" "$PRICE" "$HOURS"
```

Validate on GCP with negative checks before any timing release. In a separate check environment the coordinator can inspect the rejection controls in the check marker and code. Independently verify the order, matching projections and the formula for the chosen reservation. The driver recalculates the exact proposal at order creation. A changed fingerprint, wait, empty lease, overlap, unresolved attempt, failed receipt or underfunding stops it. Each prospective R1 needs its own price review. At measured P ≥ 330 s B holds, and at ≥ 1,100 s A holds as well. Keep all declared draws and sizes. Reassess smaller matched ladders in a separate design.

## Receipts and custody

- `runs/H-post-main/JOB-ATTEMPT/` is exclusive. `reviewed.json` and `order` freeze the proposal before launch. `ready` means directly priced. `conditional` means that an earlier key in this same list must first supply its actual receipt. `wait` needs an external predecessor. `hold` and `blocked` distinguish a forecast stop from an ineligible ancestor. Pricing alone leaves a key unattempted. Retain a price-only hold in the report when all are held. A missing key without a decision is pending until the coordinator supplies a budget or other disposition.
- `decisions/LABEL.json` records a fresh projection with verified predecessors, inputs and environment before every admission. The real gate uses elapsed and absolute RSS, never a proxy price. At J take independent directional maxima, at K require E and J plus 31,061,225,472 available bytes. The original cell enforces its live entry check and watchdog. The supervisor checks the start margin before and again after the durable gate. A valid `nostart/LABEL.json` matching the decision digest records a lease boundary after the gate. A start receipt without a verified result or explicit no-start is uncertain. Never assume an interrupted worker did no work.
- Attempted inputs retain exclusive `runs/H-post/LABEL.jsonl` and `.jsonl.status`. One process plans and a separate work process runs one cold plus three warm repeats, each with a fresh fit and first tool call. No stored fits or shared tools. Use the unchanged 3,300 s whole-cell cap and 3 GiB floor. The 3,340 s outer backstop allows shutdown. A failed call, supervisor or upload stops the assignment. Preserve and verify `logs/LABEL.started` against the immutable decision digest and the additional `logs/LABEL.verified` aggregate against the original pair before using a result downstream. Preserve stderr and partials. Summaries preserve learner interval unions only at stage level. Report model fits by serial block only on the complete ordered default refutation path.
- Backups use unique private prefixes and immutable uploads with paired SHA-256 files. Expect environment, main-check, main-inventory, main-price or main-order as applicable, gate-LABEL, attempted cell-LABEL and verified-LABEL or a no-start packet and main-exit. Live partial copies every 1,650 s are separate evidence. Check archive names, paths, hashes, statuses, stage order, stderr, ledger and exit receipt. Keep any private logs private. Stop on any discrepancy. The coordinator commits and pushes verified checkpoints and partials through the audit branch as they arrive.
- Keep foreground sleep-and-check polling every few minutes through completion, including after restart. Never end a runner turn mid-run. Reconnect to a surviving job first. Reconcile branch, private storage, process tree, new worker and old partials before resuming. Exit 75 from the supervisor is a reservation stop, distinct from a recorded forecast hold. Never repeat a started key or fill missing repeats. An invalid or failed original pair stops further automatic release until separately reviewed recovery. No implicit exemption. Resume only untouched keys with a new price, approved SHA, identical measurement code and fresh private prefix. Check for surviving sessions including isolated planning and work children. Verify final VM and disk deletion.

All launch and recovery decisions remain with the coordinator. Report preliminary costs and open keys without fitting slopes here.
