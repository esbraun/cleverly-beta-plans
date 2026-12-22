# Runner brief G: `few-cluster-point-estimands` property record, on Google Spot VMs

> **DRAFT. Do not launch.** It launches only when all of these hold:
>
> - `RUN` below is filled in: C, the merge commit of X151's library PR (row thread);
> - the Opus design review of this brief is answered;
> - the coordinator has agreed the share of the monthly cap and named `LABEL`;
> - the resume smoke below has passed on the same VM template.

**Reason for the rerun (rule: fix).** X151 F5's 0.2.12 constants are meant to clear this study's
`CLAIMS["X151-F5"]` red keys. The change moves every fit's interval, so a targeted rerun of the
red keys alone is not allowed (cleverly-tmle `testing-strategy.md`, "Targeted reruns").

Run-only, Sonnet 5.5 at medium effort. Do not change code, seeds, draws, keys or the shard count,
and do not rerun to change a result. Report once, at the finish or on a failure, to the thread
"Plan one consolidated study re-run" (`cmsg_013CscbJrJhves7imeu355zq8XQNyGfm2nikdfntLahcTy`).

## Placement, time and cost

- **Work:** 736 draw keys at 8,000 draws, 901 CPU-h of fits by the committed
  `property-timing.csv`, measured on Claude Cloud cores.
- **Why Google:** four Claude Cloud runners at 3 processes each need about 75 hours a runner,
  over the 24-hour line. The laptop has the five Docker studies of `brief-rerun-cloud.md` (about
  262 core-h) first, so it would finish later.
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

## Resume smoke (once, before wave 1)

Two VMs, one after the other, `--hours 1` each, labels `LABEL-sm-a` and `LABEL-sm-b`. Set each up
as below, then on the first:

```bash
. $HOME/env.sh; cd $HOME/tmle
printf 'law,option,clusters\nequal10,projection_difference,6\nequal10_share,projection_difference,7\n' > $HOME/keys.csv
smoke() { python -m tests.studies.few_cluster_point_estimands --stream property --replicates 800 \
  --keys $HOME/keys.csv --shard 0 --shards 1 --output "$1" --scratch "$2"; }
time smoke $HOME/full $HOME/full-scratch        # the uninterrupted run, about 3 minutes
nohup bash -c "$(declare -f smoke); smoke $O $SCRATCH" > $HOME/smoke.log 2>&1 &
until [ "$(find $SCRATCH -name 'chunk-*.parquet' | wc -l)" -ge 2 ]; do sleep 1; done
bash $HOME/snap.sh smoke
tar -C $HOME -czf $HOME/full.tgz full && gcloud storage cp $HOME/full.tgz "$BUCKET/$(hostname -s)/" --if-generation-match=0
```

Delete the first VM while its second run is still going. On the second VM, restore the `smoke`
snapshot (Restore, below), run `smoke $O $SCRATCH`, fetch and unpack `full.tgz` in `$HOME`, copy
`resume_check.py` (this folder) to the VM and run `python resume_check.py $HOME/full $O`. It must
print `identical: 15 files`. Anything else: stop and report. The same test passed in a
Claude Cloud container on 2026-12-22 at main `570e28f6`, with the process killed instead of the VM.
If the file count differs only because C changes how many fits are lost, the comparison itself
still decides.

## Set-up (every VM)

Launch from the operator machine as `guide/study-vm.md` "Operator steps" says, previewing first:

```powershell
python tools/study_vm.py LABEL --shards 15 --indices 1 2 3 --hours 12
python tools/study_vm.py LABEL --shards 15 --indices 1 2 3 --hours 12 --launch
```

Wait for the VM's ready file. In the VM shell, with `V` set to the VM's index:

```bash
V=<1..15>; RUN=<C, filled in by the row thread>
sudo fallocate -l 12G /swapfile && sudo chmod 600 /swapfile && sudo mkswap /swapfile && sudo swapon /swapfile
git clone https://github.com/esbraun/cleverly-tmle.git $HOME/tmle && cd $HOME/tmle && git checkout --detach $RUN
test "$(git rev-parse HEAD)" = "$RUN" && test -z "$(git status --porcelain)" || echo "NOT CLEAN AT RUN: stop"
uv sync --frozen --extra dev
cat > $HOME/env.sh <<ENVFILE
V=$V; RUN=$RUN; O=$HOME/out; SCRATCH=$HOME/scratch; LOGS=$HOME/logs
BUCKET=$(curl -fsS -H 'Metadata-Flavor: Google' http://metadata.google.internal/computeMetadata/v1/instance/attributes/study-artifacts)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
. $HOME/tmle/.venv/bin/activate
ENVFILE
cat > $HOME/snap.sh <<'SNAPFILE'
#!/bin/bash
# snap.sh NAME: scratch first, then finished keys, so a key that ends in between is in one of them
. $HOME/env.sh; set -u; T=$HOME/$1.tar
tar -C $HOME --exclude='*.partial' --warning=no-file-changed --warning=no-file-removed -cf $T scratch; [ $? -le 1 ] || exit 1
tar -C $HOME --warning=no-file-changed --warning=no-file-removed -rf $T out logs; [ $? -le 1 ] || exit 1
tar -tf $T > /dev/null && gzip -1 -c $T > $HOME/$1.tgz && rm $T || exit 1
cd $HOME && sha256sum $1.tgz > $1.sha256
gcloud storage cp $1.tgz $1.sha256 "$BUCKET/$(hostname -s)/$1/" --if-generation-match=0 && rm $1.tgz
SNAPFILE
. $HOME/env.sh; mkdir -p $O $SCRATCH $LOGS
python -c "import cleverly, sklearn, os; assert cleverly.__file__.startswith(os.getcwd()); print(sklearn.__version__)"
```

## Run

```bash
. $HOME/env.sh; cd $HOME/tmle
cat > $HOME/run.sh <<'RUNFILE'
#!/bin/bash
. $HOME/env.sh; cd $HOME/tmle; rm -f $HOME/done.rc
seq $((V-1)) 15 119 | xargs -P 8 -I{} sh -c \
  "python -u -m tests.studies.few_cluster_point_estimands --stream property --replicates 8000 --shard {} --shards 120 --output $O --scratch $SCRATCH >> $LOGS/shard-{}.log 2>&1"
echo $? > $HOME/done.rc
RUNFILE
cat > $HOME/loop.sh <<'LOOPFILE'
#!/bin/bash
# a snapshot every 30 minutes, and one within 5 seconds of a Spot preemption notice
. $HOME/env.sh; n=0
while [ ! -f $HOME/done.rc ]; do
  for k in $(seq 360); do sleep 5; [ -f $HOME/done.rc ] && exit 0
    [ "$(curl -fsS -H 'Metadata-Flavor: Google' http://metadata.google.internal/computeMetadata/v1/instance/preempted)" = TRUE ] \
      && { bash $HOME/snap.sh preempt; exit 0; }; done
  n=$((n+1)); bash $HOME/snap.sh $(printf 'c%03d' $n); done
LOOPFILE
nohup bash $HOME/run.sh > /dev/null 2>&1 &
nohup bash $HOME/loop.sh > $HOME/snap.log 2>&1 &
```

A preemption gives about 30 seconds, so the `preempt` snapshot may be incomplete. Use it only if
its checksum verifies.

**Poll** every 5 to 10 minutes in the foreground from the operator session, which must stay
active for the whole wave:

```bash
. $HOME/env.sh; ls $O/*/done 2>/dev/null | wc -l; tail -n 2 $HOME/snap.log; free -g | sed -n 2,3p
grep -l Traceback $LOGS/*.log; [ -f $HOME/done.rc ] && echo "finished rc=$(cat $HOME/done.rc)"
```

**Rate check on wave 1, two hours in.** Compare the finished 200-draw blocks with the committed
timing:

```bash
. $HOME/env.sh; python - "$SCRATCH" "$O" <<'PYEOF'
import sys, pathlib, pandas as pd
t = pd.read_csv("tests/canonical/few_cluster_point_estimands/property-timing.csv")
hours = {f"{a}__{b}__j{int(c)}": s / 3600 for a, b, c, s in zip(t.law, t.option, t.clusters, t.cpu_seconds)}
spent = sum(hours[p.parent.name] for p in pathlib.Path(sys.argv[2]).glob("*/done"))
spent += sum(hours[p.parent.name[:-7]] / 40 for p in pathlib.Path(sys.argv[1]).glob("*.chunks/chunk-*.parquet"))
print("committed CPU-hours done:", round(spent, 2))
PYEOF
```

Eight processes for two hours should show about 16. **Under 13** means the slowest VM would not
finish in its 12 hours: let wave 1 run on (it resumes from its snapshot), and report before
launching wave 2.

**Memory.** The largest key peaks at 5.2 GB and the median at 1.1 GB, so eight at once fit in 32 GB
unless several large keys end together. The 12 GB swap file covers that. If the kernel kills a
process, its shard stops: rerun `run.sh` once `done.rc` exists. It skips finished keys.

## Finish, and preemption

- **Finished** means `done.rc` holds 0 and no log has a traceback. Run `bash $HOME/snap.sh final`,
  verify the checksum from the operator machine, then delete the VM and check for leftover disks.
- **Shard failure:** rerun `run.sh` once. If the same shard fails again, take the `final` snapshot,
  delete the VM and report.
- **Preempted, or out of hours:** launch the same index under a fresh label (`LABEL-r1`), with the
  remaining hours plus one. Set it up, then **Restore**, then Run. A VM preempted twice is
  reported before a third try. Without Spot capacity, retry another zone with `--zone`.
- **Restore:** list the old VM's snapshots, take the newest whose checksum verifies, and unpack it
  into the empty home folder:

```bash
. $HOME/env.sh; OLD=<old VM name>; SNAP=<snapshot name>; cd $HOME
gcloud storage cp "$BUCKET/$OLD/$SNAP/*" . && sha256sum -c $SNAP.sha256 && tar -xzf $SNAP.tgz && rm $SNAP.tgz
```

- **Push** at least hourly from the operator machine's plans checkout, as `guide/study-vm.md` says:
  the finished keys (the `out/` part only) of each VM's newest verified snapshot go to the plans
  branch `claude/x151-rerun-fcpe-<V>` under `rows/X151/fixes/regen/screen/run/fcpe/`, with
  `git add -f`. Do not push `scratch/`; the bucket holds it.

## Merge (operator or a cloud runner the row names, after all 15)

Unpack the `out/` part of all 15 `final` snapshots into one empty folder `M`. No key appears twice.
Then, in a clean cleverly-tmle worktree at `RUN` on the results branch
`claude/x151-rerun-few_cluster_point_estimands`, with the environment above:

```bash
python -m tests.studies.few_cluster_point_estimands --combine --output "$M"
git add -A tests/canonical/few_cluster_point_estimands && git commit -m "Regenerate the few-cluster-point-estimands property record at $RUN (X151 F5, fix)"
git push -u origin HEAD:claude/x151-rerun-few_cluster_point_estimands
python -u -m tests.canonical.few_cluster_point_estimands.regenerate --output "$HOME/fcpe-primary" --jobs "$(nproc --all)"
git add -A tests/canonical/few_cluster_point_estimands && git commit -m "Regenerate the few-cluster-point-estimands primary at $RUN (X151 F5, fix)" && git push
```

`--combine` refuses a missing, repeated or unknown key. A red gate is committed and reported as it
is. Open no pull request: X151 reviews and registers.

**Scratch:** the VMs' disks, the operator's snapshot folders, `M` and `$HOME/fcpe-primary`. Delete
the local ones once the row thread confirms receipt.

**Report:** `RUN`; the branches and last commits; per VM its hours, preemptions and the snapshot it
resumed from; the sum of `cpu_seconds`; keys with `lost` above 0; the smoke's line; the verdict lines
of the primary's `run.log`. No cloud identifiers.
