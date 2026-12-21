# Runner brief: sparse-arm-support revision F18, the registered run on GCP (DRAFT)

> **DRAFT. Do not launch from this brief.** It needs three things first:
>
> - a privately provisioned runner with the launcher's private settings and a signed-in gcloud
>   (`guide/study-vm.md`, "Access and cost");
> - a Remote Control session on Eric's laptop, which acts as the operator machine;
> - the finished step 6. That means the ATT input read is refiled and `PENDING` is empty (the
>   pilot sizes are filled: every pilot cell sized at its base R), the
>   Opus design review has passed, and Eric has approved the run.
>
> The coordinator fills `RUN` and `LABEL` and removes this banner.

This is F18 plan step 7, the one registered run, at the sized R of `declaration.md`.
`guide/studies.md` ("Where a study runs") sends it to GCP because of wall time: two Claude Cloud
runners would take about 14-17 hours (`declaration.md` section 8), and four Spot VMs take about
7. Eric prefers Claude Cloud and keeps GCP as the fallback. The row thread records why it uses
GCP here.

- **Placement:** 4 Spot `c3d-standard-8` VMs at once (32 vCPUs, the launcher's limit), one per
  shard index. Use the launcher `tools/study_vm.py` and nothing else.
- **Library:** cleverly-tmle `RUN` = the step 6 commit with the ATT read refiled, on branch
  `claude/x151-f5-v0212`. It must be a clean checkout: `run` refuses a dirty tree, and it refuses
  while `PENDING` names anything.
- **Driver:** `python -m tests.studies.sparse_arm_support`. It has two blocks, each with its own
  `--shard i/k`, and k = 4 for both. A VM runs its core shard, then its sl shard. The driver skips
  every unit already written, so a resumed shard picks up where it stopped.
- **Seeds:** the study's registered streams. They are fixed in the code; pass no seed flags.
- **Output:** each VM writes to its own empty directory `$O = $HOME/out`, outside the checkout.
  The layout is `<head12>/<cell>/<a>-<b>.npz`. Each unit is written atomically.
- **Model:** Sonnet 5.5, medium effort, run-only.
- **Report:** to the X151 row thread, once at the finish or on a failure.

## Cost and reservation

The study's `COST` basis comes from `plan --shards 4 --sl-shards 4`, with the sized R. The
figures below are at the R the pilots sized (`declaration.md` section 8):

| block | core-hours (`COST` basis) | planning (× 1.5) | per VM at 8 vCPUs |
| --- | --- | --- | --- |
| core | 11.4 | about 17 | about 0.5 h |
| sl | 114 (SL_scale's 51 is scaled; P04 a10's measured 296 s a fit puts it at 33, the block at 96) | up to 170 | 3.0-5.3 h |

- **Reserve 7 hours a VM:** about 6 hours of work plus 1 for set-up and upload, so 28 VM-hours,
  about USD 3 (`guide/study-vm.md`, "Cost policy").
- **Preview the wave first.** Check private billing and the month's reservation ledger before
  launch. Do not cross the Pacific month boundary.
- **Timing check before the shards run.** On VM 1 only, run the smoke for the unmeasured kinds
  (`run --smoke --cells SL_scale,scale_n32000,DRTMLE_scale,A3_ATT --reps 2`, into a scratch
  directory that is never uploaded). If SL_scale's cpu/rep is over 700 s, the sl shards would pass
  the reservation. Stop and return to the row before any shard starts. Do not change k.

## Operator steps (on the laptop, through Remote Control)

Follow `guide/study-vm.md` "Operator steps" exactly, with:

```powershell
python tools/study_vm.py LABEL --shards 4 --hours 7
python tools/study_vm.py LABEL --shards 4 --hours 7 --launch
```

Wait for each VM's own ready file. Then, on VM `i` of 4, in the VM shell:

```bash
git clone https://github.com/<public cleverly-tmle repository>.git tmle && cd tmle
git fetch origin claude/x151-f5-v0212 && git checkout --detach RUN
test "$(git rev-parse HEAD)" = RUN && test -z "$(git status --porcelain)"
# the locked environment of guide/environment.md (cloud sessions), Python 3.13
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
O=$HOME/out; mkdir -p "$O"
python -m tests.studies.sparse_arm_support run --output "$O" --block core --shard i/4 --jobs 8 > $HOME/core.log 2>&1
python -m tests.studies.sparse_arm_support run --output "$O" --block sl --shard i/4 --jobs 8 > $HOME/sl.log 2>&1
python -m tests.studies.sparse_arm_support status --output "$O" --block core --shard i/4
python -m tests.studies.sparse_arm_support status --output "$O" --block sl --shard i/4
```

Replace `i` with the VM's index: 1, 2, 3 or 4. Never start the same shard twice.

- **Snapshots:** at least hourly, and after the core block finishes. Use the snapshot command of
  `guide/study-vm.md` on `$O`, with a unique `$snapshot` each time (`core-done`, `h1`, `h2`, …,
  `final`). `$O` holds only complete `.npz` units, because the driver writes each one atomically.
- **Preemption:** start a fresh attempt label with the same template. Restore the latest verified
  snapshot into `$O`, then rerun the same commands; the driver skips the units it finds. If a
  shard is preempted twice, return its unstarted units to the row. Do not re-shard on your own.
- **Merge:** the driver has no merge command. Its `summarize` reads one directory. On the merge
  machine:
  1. Download each VM's `final` snapshot and verify its checksum.
  2. Extract every snapshot into one fresh directory `M`. The four shards' unit files never
     collide.
  3. Run `python -m tests.studies.sparse_arm_support summarize --output M --json summary.json`
     at the same `RUN` and environment.
  4. `summarize` refuses mixed HEADs, other seeds, other pins and incomplete cells, so a refusal
     means a shard is missing. Report it; do not use `--allow-partial`.
- **Push:** push only the declared results to the results branch the coordinator names:
  `summary.json`, the report text and the provenance. Keep the checkpoints private, or push them
  only if the coordinator asks. Report the commit and the relative snapshot labels.
- **Clean up:** delete each VM as soon as its `final` snapshot is verified. Then check for
  leftover disks (`guide/study-vm.md`).

## Rules

- Run only. Do not change code, seeds, R or the shard count. Do not rerun a unit to change a
  result.
- Keep cloud identifiers, bucket URIs, console links and raw CLI output out of Git, this brief
  and the report.
- On any refusal or error from the driver, stop and report the shard and its latest verified
  snapshot.
