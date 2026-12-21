# Runner brief: sparse-arm-support revision F18, the registered run on GCP (step 7)

> **Launch gate.** Final at the run commit, but do not launch until all three hold:
>
> - **Eric's go** on the go/no-go card (`declaration.md` section 7.5);
> - a **privately provisioned runner**: a Remote Control session on Eric's laptop, which acts as
>   the operator machine, with the launcher's private settings and a signed-in gcloud
>   (`guide/study-vm.md`, "Access and cost"). No cloud identifier or credential goes in this
>   brief, in Git or in the report: the repositories are public;
> - the coordinator has named the run label `LABEL` (a unique, non-sensitive attempt label such
>   as `x151f18-s7-a`).

This is F18 plan step 7, the one registered run, at the sized R of `declaration.md` (section 5).
`guide/studies.md` ("Where a study runs") sends it to GCP because of wall time: two Claude Cloud
runners would take about 14-17 hours (`declaration.md` section 8), and four Spot VMs about 5-7.
Eric prefers Claude Cloud and keeps GCP as the fallback; the row thread records why it uses GCP
here.

- **Placement:** 4 Spot `c3d-standard-8` VMs at once (32 vCPUs, the launcher's limit), one per
  shard index. Use the launcher `tools/study_vm.py` and nothing else.
- **Library:** cleverly-tmle (public, `https://github.com/esbraun/cleverly-tmle`), branch
  `claude/x151-f5-v0212`, commit
  `RUN` = **`0d99f0708cb29cd344fc5cd0d58c24dec888008a`**: the step 6 study with the ATT read
  refiled and `PENDING` empty. It must be a clean checkout: `run` refuses a dirty tree, a commit
  other than a clean HEAD, other pins, and anything left in `PENDING`.
- **Driver:** `python -m tests.studies.sparse_arm_support`. It has two blocks, `core` and `sl`,
  each with its own `--shard i/4`. VM `i` runs core shard `i/4`, then sl shard `i/4`.
- **Cells:** every cell of `CELLS` at its registered R (194,000 replicates), split by the driver
  alone. The `core` block holds every cell but the default-learner ones; the `sl` block holds
  `SL_L0.02_noid` (2,000) and `SL_scale` (400). The split per VM (`plan --shards 4 --sl-shards
  4`):

  | VM | core shard | core units / replicates | core-h (`COST`) | sl shard | sl units / replicates | sl core-h (`COST`) |
  | --- | --- | --- | --- | --- | --- | --- |
  | 1 | 1/4 | 261 / 47,800 | 2.9 | 1/4 | 60 / 600 | 28.5 |
  | 2 | 2/4 | 261 / 47,800 | 2.9 | 2/4 | 60 / 600 | 28.5 |
  | 3 | 3/4 | 264 / 48,000 | 2.9 | 3/4 | 60 / 600 | 28.5 |
  | 4 | 4/4 | 264 / 48,000 | 2.9 | 4/4 | 60 / 600 | 28.5 |

- **Seeds:** the study's registered streams, fixed in the code. Pass no seed flags.
- **Output:** each VM writes to its own empty directory `$O = $HOME/out`, outside the checkout.
  The layout is `$O/<head12>/<cell>/<a>-<b>.npz`, with `<head12>` = `0d99f0708cb2`. Each unit is
  written atomically (a temporary file renamed into place) and is skipped on a rerun when present.
- **Model:** Sonnet 5.5, medium effort, run-only.
- **Report:** to the X151 row thread, once at the finish or on a failure.

## Cost and wall time

| block | core-h (`COST` basis) | planning (× 1.5) | per VM at 8 vCPUs |
| --- | --- | --- | --- |
| core | 11.4 (2.9 a shard) | about 17 | about 0.5 h |
| sl | 114 (28.5 a shard; SL_scale's 51 is scaled; P04 a10's measured 296 s a fit puts it at 33, the block at 96) | up to 170 | 3.0-5.3 h |

- **Wall time:** about 0.5 h core + 3.0-5.3 h sl + up to 1 h of set-up, snapshots and upload, so
  **about 4.5-7 hours** end to end, all four VMs in parallel. The ATT read ran at 0.78 times the
  `COST` smoke's per-draw time on Claude Cloud, so the low end is the likelier.
- **Reserve 7 hours a VM:** 4 × 7 = **28 VM-hours**, USD 3.64 at the launcher's planning allowance
  (USD 0.13 an hour), **about USD 3** at the typical USD 0.10 (`guide/study-vm.md`, "Cost
  policy"). A preemption's resume costs a fresh reservation for that shard (see below).
- **Preview the wave first.** Check private billing and the month's reservation ledger before
  launch. Do not cross the Pacific month boundary.
- **Timing gate (VM 1, before any shard).** On VM 1 only, run the smoke for the unmeasured kinds
  into a scratch directory that is never uploaded:

  ```bash
  python -m tests.studies.sparse_arm_support run --smoke --output "$HOME/smoke" --cells SL_scale,scale_n32000,DRTMLE_scale,A3_ATT --reps 2 --jobs 4
  ```

  If `SL_scale`'s `cpu/rep` is over **700 s**, the sl shards would pass the reservation. Stop all
  four VMs before any shard starts and return to the row. Do not change k. VMs 2-4 wait for VM 1's
  result before they start their core shard.

## Operator steps (on the laptop, through Remote Control)

Follow `guide/study-vm.md` "Operator steps" exactly, with:

```powershell
python tools/study_vm.py LABEL --shards 4 --hours 7
python tools/study_vm.py LABEL --shards 4 --hours 7 --launch
```

Wait for each VM's own ready file. Then, on VM `i` of 4, in the VM shell:

```bash
RUN=0d99f0708cb29cd344fc5cd0d58c24dec888008a
git clone https://github.com/esbraun/cleverly-tmle.git tmle && cd tmle
git fetch origin claude/x151-f5-v0212 && git checkout --detach $RUN
test "$(git rev-parse HEAD)" = $RUN && test -z "$(git status --porcelain)" || { echo "not clean at RUN: stop"; exit 1; }
# the locked environment of guide/environment.md (cloud sessions), Python 3.13, from uv.lock
uv sync --frozen --extra dev && . .venv/bin/activate
python -c "import sklearn, cleverly, os; assert sklearn.__version__ == '1.9.1', sklearn.__version__; assert cleverly.__file__.startswith(os.getcwd()), cleverly.__file__"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
O=$HOME/out; mkdir -p "$O"
nohup bash -c "python -m tests.studies.sparse_arm_support run --output $O --block core --shard i/4 --jobs 8 >> $HOME/core.log 2>&1 && \
  python -m tests.studies.sparse_arm_support run --output $O --block sl --shard i/4 --jobs 8 >> $HOME/sl.log 2>&1; echo \$? > $HOME/done.rc" > /dev/null 2>&1 &
```

Replace `i` with the VM's index: 1, 2, 3 or 4. Never start the same shard twice. The first log
line prints the provenance: it must show `"head": "0d99f0708cb2..."`, `"dirty": false` and
`"sklearn": "1.9.1"`. A `run guard` line means stop and report.

**Poll** every 5-10 minutes in the foreground, in each VM's shell through the laptop's SSH
session (the Remote Control session must stay active for the whole run):

```bash
tail -2 $HOME/core.log $HOME/sl.log 2>/dev/null
python -m tests.studies.sparse_arm_support status --output "$O" --block core --shard i/4
python -m tests.studies.sparse_arm_support status --output "$O" --block sl --shard i/4
[ -f $HOME/done.rc ] && echo "finished rc=$(cat $HOME/done.rc)"
```

- **Snapshots (checkpointed resume):** at least every 30 minutes (the run is close to six hours),
  after the core block finishes, and at the end. Use the snapshot command of
  `guide/study-vm.md` on `$O`, with a unique `$snapshot` each time (`m030`, `m060`, …,
  `core-done`, `final`). `$O` holds only complete `.npz` units, because the driver writes each one
  atomically; never snapshot the logs into `$O`.
- **Spot preemption:** the VM and its disk are gone, and its reserved hours stay charged.
  1. Start a fresh attempt label (`LABEL-r1`, …) with the same template, for that index only
     (`--shards 4 --indices i`, 7 hours, or the remaining work plus 1 hour, rounded up).
  2. Download the shard's latest verified snapshot, check its checksum, and restore it into an
     empty `$O` on the new VM.
  3. Rerun the same commands at the same `RUN`. The driver skips every unit whose file exists,
     so the shard resumes where the snapshot stopped; units fitted after it are refitted on the
     same seeds.
  4. If the zone has no Spot capacity, retry another zone of the same region with `--zone`.
  5. If a shard is preempted twice, stop and return its unstarted units to the row. Do not
     re-shard on your own, and never move a started shard to another platform.
- **Merge** (on the laptop, or a runner the row names, at the same `RUN` and environment):
  1. Download each VM's `final` snapshot and verify its checksum.
  2. Extract every snapshot into one fresh directory `M`. The four shards' unit files never
     collide.
  3. Run `python -m tests.studies.sparse_arm_support summarize --output M --json summary.json >
     report.txt`.
  4. `summarize` refuses mixed HEADs, other seeds, other pins and incomplete cells, so a refusal
     means a shard is missing. Report it; do not use `--allow-partial`.
- **Push** (from the laptop's plans checkout; the declaration, section 8, "Where the results go"):
  - each VM's extracted `final` units to the plans branch `claude/x151-f18-step7-out-<i>`, under
    `rows/X151/fixes/F18/step7/out/shard-<i>/`, with `git add -f` (the repository ignores
    `*.npz`), plus that VM's `core.log` and `sl.log`;
  - `summary.json` and `report.txt` to the plans branch `claude/x151-f18-step7-results`, under
    `rows/X151/fixes/F18/step7/`.
  Never force-push. The row thread reviews the results and then commits the record to the
  library branch `claude/x151-f5-v0212` (`tests/canonical/sparse_arm_support/`).
- **Clean up:** delete each VM as soon as its `final` snapshot is verified. Then check for
  leftover disks (`guide/study-vm.md`).

## Rules

- Run only. Do not change code, seeds, R, the cells or the shard count. Do not rerun a unit to
  change a result, and never delete a unit file.
- Keep cloud identifiers, project and bucket names, console links and raw CLI output out of Git,
  this brief and the report. Report snapshot labels relative to the VM (`s2/final`), not as URIs.
- On any refusal or error from the driver, stop that shard and report the shard and its latest
  verified snapshot.

## Report

One message to the X151 row thread with: `RUN`; the plans branches and their last commits; each
shard's `status` lines for both blocks; units whose log line reports `errors` above 0, with their
cells; every preemption and resume, with the snapshot it resumed from; the timing gate's
`SL_scale` `cpu/rep`; the VM-hours used; `summarize`'s `gates:` and `verdict:` lines.
