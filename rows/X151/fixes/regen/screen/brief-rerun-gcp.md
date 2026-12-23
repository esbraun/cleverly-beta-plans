# Runner brief G: `few-cluster-point-estimands` property record, on Google Spot VMs

> **ON HOLD, do not launch.** The commands are final at `RUN` =
> `4940e26bc9fcdb626c9f03544899c95fdf31a680`, but the forecast says most of the study's red keys would
> stay red (`plan.md`, section 0, "The largest study is on hold"). That section names the fix
> and the check that release it. X187 part B (`6a08da3d`, merged 2026-12-23) is in and does not release
> it: the forecast is unchanged, 43 of 60 sampled keys still red. `RUN` must be re-pinned to the
> narrowing fix's merge commit, no earlier than `6a08da3d`, and the driver and the resume smoke
> checked again there.

**Reason for the rerun (rule: fix).** X151 F5's 0.2.12 constants are meant to clear this study's
`CLAIMS["X151-F5"]` red keys. Most are forecast to stay red, at 9 to 20 clusters. The change moves every fit's interval, so a targeted rerun of the
red keys alone is not allowed (cleverly-tmle `testing-strategy.md`, "Targeted reruns").

Run-only, Sonnet at medium effort (the version the project instructions name at launch). Do not change code, seeds, draws, keys or the shard count,
and do not rerun to change a result. Report once, at the finish or on a failure, to the thread
"Plan one consolidated study re-run" (`cmsg_013CscbJrJhves7imeu355zq8XQNyGfm2nikdfntLahcTy`).

## Placement, time and cost

- **Work:** 736 draw keys at 8,000 draws, 901 CPU-h of fits by the committed
  `property-timing.csv`, measured on Claude Cloud cores.
- **Why Google:** four Claude Cloud runners at 3 processes each need about 75 hours a runner,
  over the 24-hour line. Google needs about 47 hours of fits plus 5 of set-up, 52 in all, and the wait
  for an operator. The laptop must first run the five Docker studies of `brief-rerun-cloud.md`, so it
  needs (262 + 901) / 16 = 73 hours at full speed. The gap is over the guide's 12 hours.
- **Split:** `--shards 120`, zero-based in this driver. VM `v` of 15 (`v` = 1 to 15) runs the eight
  shards `v-1, v+14, v+29, ..., v+104`, all eight at once. By the committed timing the slowest VM
  takes 9.7 hours, the fastest 7.8, and the longest single key 7.5.
- **Waves:** five waves of three VMs (the region's limit), indices `1 2 3`, `4 5 6`, ...,
  `13 14 15`. About 2 to 2.5 days in all.
- **Reserve 12 hours a VM.** `plan.md` section 5 said 6 hours or less, to bound what a
  preemption loses. The 30-minute snapshots already bound it, and a finished VM is charged only
  the hours it ran, so longer reservations save set-up time.
- **Cost:** about 150 VM-hours with set-up, so about USD 15 to 20 (USD 0.10 to 0.13 an hour). The
  launcher counts each running wave at its full 36 hours. The shared cap is USD 50 a Pacific
  month. **Do not start a wave that would cross the month boundary.**

## The scripts

Every step is a script in `rerun/` (this folder), so nothing is typed from memory. They were tested
on 2026-12-22 in a Claude Cloud container with the real driver at main `570e28f6`: a run killed after
two blocks, restored from a live snapshot into an empty home folder, reused its blocks and gave
files identical to an uninterrupted run (CPU time excepted).

| script | what it does |
| --- | --- |
| `g_setup.sh` | swap file, the library at `RUN`, the locked Python 3.13 environment; refuses another stack |
| `g_start.sh` | starts, or restarts, this VM's eight shards and the snapshot loop; safe to repeat |
| `g_status.sh` | one look: finished keys, age of the last good snapshot, memory, failures |
| `g_snap.sh NAME` | one snapshot by hand; the loop takes one every 30 minutes, on a preemption notice, and at the end |
| `g_restore.sh OLD_VM SNAPSHOT` | unpacks another VM's snapshot into this VM's empty folders |
| `g_witness.py`, `resume_check.py` | the resume smoke's two checks |
| `g_merge.sh RUN KEYS` | the combine, the run-commit edit and the primary, on Claude Cloud |

A snapshot is a folder with `scratch.tgz` (blocks in flight), `out.tgz` (finished keys and logs) and
`sums.sha256`. The checksum file is written last, so a snapshot without it is incomplete: never use
it.

## Set-up (every VM)

From the operator machine, as `guide/study-vm.md` "Operator steps" says, previewing first:

```powershell
python tools/study_vm.py LABEL --shards 15 --indices 1 2 3 --hours 12
python tools/study_vm.py LABEL --shards 15 --indices 1 2 3 --hours 12 --launch
```

Wait for the VM's ready file. In the VM shell, with `V` the VM's index:

```bash
echo "V=<1..15> RUN=4940e26bc9fcdb626c9f03544899c95fdf31a680" > $HOME/vm.env
git init -q $HOME/plans && cd $HOME/plans      # the scripts only: a full clone would fill the disk
git remote add origin https://github.com/esbraun/cleverly-beta-plans.git
git sparse-checkout set rows/X151/fixes/regen/screen/rerun
git fetch -q --depth 1 --filter=blob:none origin <plans commit> && git checkout -q --detach FETCH_HEAD
ln -s $HOME/plans/rows/X151/fixes/regen/screen/rerun $HOME/rerun
bash $HOME/rerun/g_setup.sh
```

Go on only if the last line is `set-up ok`. Otherwise stop and report.

## Resume smoke (once, before wave 1)

Two VMs, one after the other, with `--hours 1` and labels `LABEL-sm-a` and `LABEL-sm-b`. Set each up
as above, but with ` SMOKE=1` added to the `vm.env` line.

1. **First VM.** Make the uninterrupted copy (about 3 minutes) and store it, then start a second
   run and take one named snapshot when its second block exists:

   ```bash
   bash $HOME/rerun/g_shard.sh 0 && mv $HOME/out $HOME/full && . $HOME/rerun/g_env.sh
   tar -C $HOME -czf $HOME/full.tgz full && gcloud storage cp $HOME/full.tgz "$BUCKET/$(hostname -s)/"
   bash $HOME/rerun/g_start.sh
   until [ "$(find $SCRATCH -name 'chunk-*.parquet' | wc -l)" -ge 2 ]; do sleep 0.5; done
   bash $HOME/rerun/g_snap.sh smoke-1      # must print "smoke-1 ok"
   ```

   Then delete the VM from the operator machine. The snapshot holds two blocks of an unfinished key,
   so it does not matter how soon the VM goes. A repeat of this step needs a fresh label
   (`LABEL-sm-a2`), because the launcher refuses a used one.
2. **Second VM.** Restore `smoke-1`, mark a restored block, finish and compare:

   ```bash
   . $HOME/rerun/g_env.sh; OLD=<first VM's name>; PY=$HOME/tmle/.venv/bin/python
   bash $HOME/rerun/g_restore.sh $OLD smoke-1
   $PY $HOME/rerun/g_witness.py mark $SCRATCH
   bash $HOME/rerun/g_start.sh; until [ -f $HOME/done.rc ]; do sleep 5; done
   gcloud storage cp "$BUCKET/$OLD/full.tgz" $HOME/ && tar -C $HOME -xzf $HOME/full.tgz
   $PY $HOME/rerun/g_witness.py check $O && $PY $HOME/rerun/resume_check.py $HOME/full $O
   ```

It passes when the last two lines start with `reused` and `identical`. Anything else: stop and
report. **Delete both smoke VMs.** Their 800-draw keys must never reach a real run.

## Run

```bash
bash $HOME/rerun/g_start.sh
```

**Check** every 5 to 10 minutes in the foreground from the operator session, which must stay
active for the whole wave: `bash $HOME/rerun/g_status.sh`.

- **Last good snapshot over 45 minutes old:** run `bash $HOME/rerun/g_snap.sh hand-$(date -u +%m%dT%H%M%S)`
  once. If that fails too, report.
- **A log listed (`FAILED TWICE`):** the other shards carry on. A shard retries once by itself, from
  its blocks, so a kill for memory needs no action. Once `finished` shows, run `g_start.sh` again: it
  skips finished keys. If a shard still fails, keep the final snapshot, delete the VM and report.
- **Rate, on wave 1 two hours in:** `committed CPU-hours covered` should be about 16. Under 14, the
  slowest VM may not finish inside its 12 hours: let wave 1 run on, and report before wave 2.
- **Memory:** the largest key peaks at 5.2 GB and the median at 1.1 GB, so eight at once fit in
  32 GB unless several large keys end together. The 12 GB swap file covers that.

**Push** at least hourly from the operator machine: download only `out.tgz` and `sums.sha256` of each
VM's newest snapshot, check the sum, and push the unpacked key folders to the plans branch
`claude/x151-rerun-fcpe-<V>` under `rows/X151/fixes/regen/screen/run/fcpe/`, with `git add -f`.
`scratch.tgz` stays in the bucket.

## Finish, and preemption

- **Finished** means `g_status.sh` prints `finished rc=0` and `snap.log` ends with a `final-… ok` line.
  Verify that snapshot from the operator machine, push it, then delete the VM and check for
  leftover disks.
- **Preempted, or out of hours:** launch the same index under a fresh label (`LABEL-r1`) with the
  remaining hours plus one, set it up with the same `V`, restore the newest complete snapshot
  (`g_restore.sh`), then start. A `preempt-…` snapshot counts only if it has its checksum file.
  Report before a third try. Without Spot capacity, retry another zone with `--zone`.

## Merge (a Claude Cloud runner the row names, after all 15)

```bash
cd /home/user/cleverly-beta-plans && git fetch -q origin
M=/tmp/claude-0/x151-rerun-fcpe-keys; rm -rf $M; mkdir -p $M
for V in $(seq 15); do
  git archive origin/claude/x151-rerun-fcpe-$V rows/X151/fixes/regen/screen/run/fcpe | tar -x --strip-components=7 -C $M
done
bash /home/user/cleverly-beta-plans/rows/X151/fixes/regen/screen/rerun/g_merge.sh 4940e26bc9fcdb626c9f03544899c95fdf31a680 $M
```

It refuses unless 736 keys are finished at 8,000 draws. It then combines them, and makes the one source
edit this brief authorises: `PROPERTY_RUN_COMMIT` in `tests/studies/few_cluster_point_estimands.py`
becomes `RUN`, because the manifest copies it. It pushes that, runs the declared primary and
pushes the record to `claude/x151-rerun-few_cluster_point_estimands`. If it stops, run it again: it carries
on from what it pushed. Run it in the background and
keep the session active with foreground checks of at most 9 minutes. Do not run it on a VM or the
laptop: `run.log` records paths, and a home folder there can name an account.

A red verdict is committed and reported as it is. Open no pull request: X151 reviews and registers,
and declares the `RUN`-to-primary difference in `provenance-revisions.md`.

**Scratch:** the VMs' disks, the operator's snapshot folders, `M` and `/tmp/claude-0/x151-rerun-fcpe*`.
Delete the local ones once the row thread confirms receipt.

**Report:** `RUN`; the branches and last commits; per VM its hours, its `stack-*.txt`, preemptions and the
snapshot it resumed from; the sum of `cpu_seconds`; keys with `lost` above 0; the smoke's last two
lines; the primary's verdict lines. No cloud identifiers, and never quote `gcloud.log`.
