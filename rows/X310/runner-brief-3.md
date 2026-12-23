# X310 runner brief 3: `SequentialDR`, `LongitudinalIPSI` and `BlipProjection` with adaptive learners

Rev 3, 2026-12-23 (workers start with one CPU each). Study `two-fold-single-split`, stage 2, Google part. [Brief 2](runner-brief-2.md) is the cloud part.

**Operator:** the thread with the signed-in Google Cloud CLI. **Runner:** Sonnet 5.6 (`claude-sonnet-5-6`),
medium effort, run-only. Read [the VM guide](../../guide/study-vm.md) first.

**Rules.**
- Never change code, thresholds, seeds, cells, draw counts, tests or artifacts. Never rerun anything to
  change a result.
- You may commit the files this run writes and push them to the checkpoint branch, without a further
  OK. Nothing else is committed and no PR is opened.
- Do not read the verdicts. The row thread runs the `read` stage.
- Report to the thread "Build two-fold coverage study (X310)" when the run finishes or stops for good. Send nothing
  about checkpoints.
- Both repos are public: put no credentials, project names, bucket names, account details or personal details in a commit or a log.

**PIN.** cleverly-tmle branch `claude/x310-run-2`, commit `feec0717c49d73530bb4b739d3d995f65c5f2300`.
Nobody pushes to that branch.

**Checkpoint branch.** plans `claude/x310-stage-2-ckpt`, folder `ckpt/x310-stage-2/google-shard-<i>/`. The first runner to push
creates it from `main`; the cloud runners of brief 2 push to other folders of it.

## Placement

**Google, twelve shards on Spot `c3d-standard-8`, three at a time** (guide/studies.md, "Where a study runs", option 3).

| cell | draws | CPU-h at the smoke rate |
| --- | --- | --- |
| `sdr:ad` | 5,000 | 242 |
| `ipsi:ad` | 4,000 | 219 |
| `blip:ad` | 6,000 | 272 |
| **total** | | **733** |

- One shard is 61 CPU-h: 7.6 hours on 8 vCPUs at the cloud rate, the stand-in while no Google rate for this study exists. Reserve 10 hours a VM.
- Four waves of three take about 36 hours. The laptop is busy with X151's re-runs until about 2026-12-23 05:00Z
  and would then need about 46 hours at 16 cores, so it would finish about 20 hours later. Four cloud sessions would need 45 hours, over the limit.
- **Cost:** 12 VMs x 10 h x USD 0.13 = **about USD 16** at most, inside the USD 50 monthly cap. If the launcher refuses a wave, do not
  raise the cap: return the unstarted shards to the row thread.

## Launch (operator)

```powershell
python tools/study_vm.py x310-a --shards 12 --indices 1 2 3 --hours 10
python tools/study_vm.py x310-a --shards 12 --indices 1 2 3 --hours 10 --launch
```

Then `--indices 4 5 6`, `7 8 9` and `10 11 12`, one wave after another or one VM as soon as another is deleted. At most three VMs
run at once across the project. Never change the 12. A shard that is relaunched after a preemption takes a new
label (`x310-b`) and its latest verified snapshot.

## Each VM

```bash
export i=1   # the shard of this VM: 1 to 12
git clone -q --branch claude/x310-run-2 --single-branch https://github.com/esbraun/cleverly-tmle.git ~/cleverly-tmle
cd ~/cleverly-tmle
uv sync --locked --python 3.13 --extra dev --extra study
git rev-parse HEAD '@{u}'
git status --short
export PYTHONPATH=src:.
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
.venv/bin/python -c "import catboost, cleverly, sklearn; print(cleverly.__version__, sklearn.__version__, catboost.__version__)"
```

Both hashes must be the pinned commit, `git status` must print nothing, and the last line must be `0.2.11 1.9.1 1.2.10`. Anything
else is a **STOP**: report it and do not run.

```bash
nohup taskset -c 0 .venv/bin/python -m tests.studies.two_fold_run draw --cells sdr:ad,ipsi:ad,blip:ad --look 1 \
  --shard $i/12 --output ~/x310-out --jobs 8 >> ~/x310.log 2>&1 &
```

**Spread the workers** over the CPUs, 20 seconds after every launch or relaunch:

```bash
D=$(pgrep -o -f "two_fold_run draw"); n=0
for p in $(pgrep -P $D); do taskset -acp $n $p; n=$((n+1)); done; echo $n
```

It must print 8; if not, wait 10 seconds and run it again. `taskset -c 0` at the start matters: CatBoost starts one thread per allowed
CPU at a worker's first `predict` and keeps them, so a worker that has predicted cannot be repaired by pinning. Without it `blip:ad` costs about
7,300 CPU-seconds a chunk instead of 1,630. In the blip phase the load should be about 8, with every worker's main thread near 100% of a CPU. It changes
no number: the predictions are bit-identical at any thread count, and whole `blip:ad` rows agree pinned and unpinned.

The log stays outside `~/x310-out`, because the driver refuses an output that holds anything it did not write.

- A shard has 125 chunks of 10 draws. The files appear in `~/x310-out/chunks/`; `~/x310-out/done.json` is written last.
- **Rate check** after the first hour: a chunk of `sdr:ad` should take about 1,740 CPU-seconds, `ipsi:ad` 1,970 and `blip:ad`
  1,630. If a shard would pass 9 hours, tell the row thread, reserve 12 hours for the next waves and keep running.
- **Snapshot every 30 minutes** and at the end, with the VM guide's commands. Stage only `run.json`, `done.json` and
  `chunks/*.parquet`; leave `*.partial` out.
- A log line that starts with `UNEXPECTED` is an error that the driver recorded and went past. Do not stop. Send the row
  thread the first such line at once, and list the others in the final report.
- A line that starts with `refused:`, or a Python traceback, is a **STOP** for that shard: report it with the last 30 log lines
  and do not relaunch it.
- After a preemption, restore the latest snapshot into an empty `~/x310-out` on the new VM and give the same command. A chunk that
  exists is never refitted.

## Finish

1. For each shard, verify the final snapshot's checksum, that it holds `run.json`, `done.json` and 125 parquet files, and
   push them to `ckpt/x310-stage-2/google-shard-<i>/` with `git add -f`. Then delete the VM.
2. Do this wave by wave, so that finished shards are on GitHub before the next wave ends.
3. Report to the row thread: the shards, the checkpoint commit, wall time and CPU-hours per shard (the sum of the log's
   CPU-seconds), VM-hours used, and any preemption.
4. Check for leftover VMs and disks, and remove your scratch copies.
