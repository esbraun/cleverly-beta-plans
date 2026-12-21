# Runner brief for X151-F5 0.2.12, the fresh pilots (plan 5.7; run-only, Sonnet medium)

Eric chose "Corrected rule on the same draws" on 2026-12-21 at 16:06Z. Rule v3 chose the constants
(`results-v3.md`) and library step 5e ships them. The fresh pilots are the first independent check
of that choice: draws on a seed stream no selection read, at the shipped library. They select
nothing and register nothing. Plan 5.7 declared their responses before the selection.

- **Placement:** Claude Cloud, two runners (shard 0 and shard 1), each with 4 cores, 16 GB and at
  least 4 GB of free disk. The coordinator starts both with this brief and tells each its shard and
  wave.
- **Script:** `d2_select.py` and `../../F18/d1/d1_select.py` at plans commit
  `PILOT_REV` = `5c48d6ba65951bdab81d6a61c88a7ff36aa34bea` (branch
  `claude/x151-f5-v0212-diag`). The `pilot` command runs a wave; nothing else in the script is
  run.
- **Library:** cleverly-tmle `LIB` = `96d25cc5a922a92cb3005d010d42cfc53523874d` (step 5e, branch
  `claude/x151-f5-v0212`). Each draw still sets every candidate's constants explicitly, as in the
  step 5c run, so a draw here is comparable with a held draw: from `RUN` to `LIB` the library
  changes only the shipped defaults, the docs, and two arm identity keys (strata and regimes) that
  no S or W cell reads.
- **Seeds:** `[18, 7, root, rep]` (`FRESH_SEED`), beside dev (5) and held (6). Output goes to
  `pilots/fresh/`.
- **Model:** Sonnet 5.5, medium effort.
- **Report:** to the X151 row thread `cmsg_013CscbJrJhves7imeu355zqK4qysP7NHDfcEpbg2dn886`, once
  per wave, at the finish or on a failure.

## The cells

**Wave 1** (`PILOT_WAVE1`):

| cell | draws | why | read on |
| --- | --- | --- | --- |
| `S:scale_L0.0065_id`, `S:scale_L0.0065_noid`, `S:scale_IS`, `S:scale_rigidQ`, `S:scale_noise30` | 1,200 each | plan 5.7: each scale cell's filed forecast reads fresh draws alone | fresh only |
| `W:ladder_n4000` | 2,400 | held plug-in under 0.90 at R 2,000 (EY1 0.78, ATE 0.86) | held + fresh |
| `W:A3_ATT` | 2,400 | held plug-in 0.69 on `att[1.0 vs 0.0]`. Eric chose "Report it with its 3% shortfall" (2026-12-21 16:06Z): its ATT contrasts are reported, not gated, in the step 6 declaration, a stated limit for three-arm ATT contrasts. The pilots still read it | held + fresh |
| `S:IS_S0.03_3` | 2,400 | the step 5c read flagged its ATT; held plug-in 0.905, predictive 0.62 | held + fresh |
| `S:L0.04_id` | 2,400 | held predictive cannot reach 0.95 by N_max (0.77 at R) | held + fresh |
| `S:ATT30_0.6_noid` | 2,400 | held predictive cannot reach 0.95 by N_max (0.85 at R); its EY0 is the one held failure (SE/SD 0.927, routed to X151-F18) | held + fresh |

These cover every gated reading the v3 forecast flagged under either form (`results-v3.md`,
"Held gated readings"). `S:scale_IS` is unread at F_is 160 and is reported (card O-3); it is still
drawn, as plan 5.7 names all five scale cells.

**Wave 2** runs only if wave 1 flags a scale reading: its fresh plug-in at R 2,000 is under 0.90.
Each flagged scale cell, at most three, gets draws 1,200 to 2,399. The row thread runs
`pilot-read` after wave 1. It commits the `wave2` list as `pilots-wave2.json` beside the script
and gives the runners that commit as `PILOT2_REV`. If the list is empty, there is no wave 2. Then,
per plan 5.7: a flagged reading whose plug-in reaches 0.90 at some N up to N_max registers at that
N; one that does not is confirmed, is diagnosed before the declaration, and card O-4 applies
(gate at sized N up to 6,000).

## Cost and wall time

Per-draw cost on the step 5c runners' machines, measured on the held block (`seconds` of each
record, 600 draws a cell): scale cells 0.96 to 2.99 s, `ladder_n4000` 1.50, `A3_ATT` 0.72,
`IS_S0.03_3` and `ATT30_0.6_noid` 0.94, `L0.04_id` 0.40.

| wave | units | measured basis | planning basis (`HCell.cost`) | cap (`PILOT_CAPS`) |
| --- | --- | --- | --- | --- |
| 1 | 720 (360 a shard) | **7.1 core-h** | 14.4 core-h | 18 |
| 2 (at most) | 144 | **2.9 core-h** | 4.6 core-h | 6 |

Step 5 may spend 130 core-hours. It has spent 93.7 (smoke 0.6, shard 0 46.3, shard 1 46.8). The
pilots add about 10 at most on the measured basis, and the caps hold them to 24 at worst, so
step 5 stays under 118.

**Wall time, two Claude Cloud runners (8 cores):** wave 1 is about 0.9 h of compute a shard, plus
about 0.3 h of set-up, so **about 1.2 h**. `pilot-read` takes a few minutes (0.6 GB). Wave 2, if
any, is about 0.4 h plus a restart, so the pilots finish in about 2 to 2.5 hours end to end.

**Wall time on GCP:** four Spot `c3d-standard-8` VMs (32 vCPUs, the launcher's limit) would run
wave 1's compute in about 15 minutes. But `guide/study-vm.md` reserves set-up and upload time per
VM (about an hour), so wave 1 takes about an hour either way. The saving is 15 to 30 minutes a
wave, for about 8 VM-hours (about USD 1), a runner with private GCP access, and a `--shard i/k`
wrapper this driver does not have (its shards are `pilot <wave> <i> <k>`). `guide/studies.md`
("Where a study runs") sends work to GCP only when Claude Cloud would take too long, and Eric
(2026-12-18) prefers cloud runners with GCP as the fallback. **Use the two Claude Cloud
runners.**

## Rules

The rules of `runner-brief.md` ("Rules") hold, with these changes:

- Run only `pilot`. Do not change the script, the library, the seeds, the draw counts or the caps.
  Do not edit tests. Never delete an output file. Do not rerun a draw to change a result.
- Keep the session active: poll in the foreground every 8 minutes with `timeout: 600000`, and
  never end the turn mid-run.
- Push the output at least every hour to the plans branch `claude/x151-f5-v0212-pilots-<shard>`
  (`git add -f`: the repository ignores `*.gz`). Never force-push.
- Stop only your own processes, by PID. Never use `pkill -f`.
- **Caps.** Each wave stops at its share of `PILOT_CAPS` (wave 1: 9 core-h a shard; wave 2: 3).
  A cap stop writes `pilots/cap-stop-pilot-<wave>-<shard>.json`. It is a normal outcome: report it
  and do not relaunch to finish it. If the poll's shard total passes 12 core-h, stop the driver by
  its PID, push, and report.
- Do not run `pilot-read`, `select` or `forecast`. The row thread reads the pilots.

## Set-up (on the first start, and again after every restart)

1. Write the env file. Set `SHARD` to 0 or 1 and `WAVE` to 1 or 2, and for wave 2 set `PREV` to
   the `PILOT2_REV` the row thread gives (for wave 1 it stays `PILOT_REV`).

```bash
SHARD=0   # or 1
WAVE=1    # or 2
PREV=5c48d6ba65951bdab81d6a61c88a7ff36aa34bea   # wave 2: the PILOT2_REV the row thread gives
S=/tmp/claude-0; mkdir -p $S; ENVF=$S/x151-f5p.env
cat > $ENVF <<EOF
S=$S; ENVF=$ENVF; SHARD=$SHARD; WAVE=$WAVE; export S
LIB=96d25cc5a922a92cb3005d010d42cfc53523874d
PREV=$PREV
CTMLE=/home/user/cleverly-tmle; PLANS=/home/user/cleverly-beta-plans
PBR=claude/x151-f5-v0212-pilots-$SHARD; BASEREF=main; DIAG=claude/x151-f5-v0212-diag
P=rows/X151/fixes/F5/v0212; P1=rows/X151/fixes/F18/d1
Q=rows/X151/fixes/F5/v0212/pilots
LQ=rows/X151/fixes/F5/v0212/pilots/run-$SHARD-wave$WAVE.log
R=$S/x151-f5p-tmle; export R; STAGE=$S/x151-f5p-stage; IDX=$S/x151-f5p.index
OUT=$S/x151-f5p-stage/rows/X151/fixes/F5/v0212/pilots
SCRIPT=$S/x151-f5p-script/rows/X151/fixes/F5/v0212/d2_select.py
LOG=$S/x151-f5p-wave$WAVE.log; PIDF=$S/x151-f5p.pid; DONE=$S/x151-f5p-wave$WAVE.rc
PY=/home/user/cleverly-tmle/.venv/bin/python
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH=$S/x151-f5p-tmle/src:$S/x151-f5p-tmle
EOF
```

2. Check the machine and the environment: `runner-brief.md` set-up step 2, with `$ENVF` as here.

3. Make the tmle worktree at `LIB`, and copy the two scripts at `PREV` into one tree. The harness
   finds `d1_select.py` from its own path, so keep the folder layout.

```bash
. $ENVF
git -C $CTMLE fetch -q origin claude/x151-f5-v0212 && git -C $CTMLE worktree prune
[ -d $R ] || git -C $CTMLE worktree add -q --detach $R $LIB
[ "$(git -C $R rev-parse HEAD)" = "$LIB" ] && [ -z "$(git -C $R status --porcelain)" ] || { echo "tmle worktree not clean at LIB: stop and report"; exit 1; }
git -C $PLANS fetch -q origin main; git -C $PLANS fetch -q origin $DIAG 2>/dev/null; git -C $PLANS cat-file -e $PREV || { echo "PREV missing: stop and report"; exit 1; }
mkdir -p $S/x151-f5p-script/$P $S/x151-f5p-script/$P1
git -C $PLANS show $PREV:$P/d2_select.py > $SCRIPT || { echo "copy failed: stop and report"; exit 1; }
git -C $PLANS show $PREV:$P1/d1_select.py > $S/x151-f5p-script/$P1/d1_select.py || { echo "copy failed: stop and report"; exit 1; }
if [ "$WAVE" = 2 ]; then git -C $PLANS show $PREV:$P/pilots-wave2.json > $S/x151-f5p-script/$P/pilots-wave2.json || { echo "no pilots-wave2.json at PREV: stop and report"; exit 1; }; fi
grep -q 'PILOT_CAPS: dict\[str, float\] = {"1": 18.0, "2": 6.0}' $SCRIPT || { echo "caps differ from this brief: stop and report"; exit 1; }
cd $R && $PY -c "import cleverly, os; assert cleverly.__file__.startswith(os.environ['R'] + '/src'), cleverly.__file__; print('imports from', cleverly.__file__)"
cd $R && $PY -W ignore -c "import sys; sys.path.insert(0, '$(dirname $SCRIPT)'); import d2_select as d; u = d.pilot_units('$OUT', '$WAVE'); print(len(u), 'units in wave $WAVE')"
```

Wave 1 must print 720 units. Wave 2 prints 48 per flagged cell.

4. Write the push script: `runner-brief.md` set-up step 4, with these files and the commit
   message "X151-F5 0.2.12 fresh pilots: shard $SHARD wave $WAVE checkpoint". Save it as
   `$S/x151-f5p-push.sh`. Every name it reads comes from `$ENVF`, so the body is unchanged.

5. Restore the output already pushed: `runner-brief.md` set-up step 5, unchanged (it reads `$Q`,
   `$STAGE` and `$PBR` from `$ENVF`). On wave 2, this brings back wave 1's units, which the script
   then skips.

## Launch

```bash
. $ENVF
rm -f $DONE
nohup bash -c "cd $R && $PY -W ignore $SCRIPT pilot $WAVE $SHARD 2 4 $OUT >> $LOG 2>&1; echo \$? > $DONE" > /dev/null 2>&1 &
echo $! > $PIDF; sleep 5; tail -3 $LOG
```

## Poll

`runner-brief.md`'s poll, with `$S/x151-f5p-stage/rows/X151/fixes/F5/v0212/pilots` as the folder it
sums, the shard limit 12 core-h, `$S/x151-f5p-push.sh` and the stamp `$S/x151-f5p.pushstamp`.
After a restart run set-up 1 to 5 and the launch block; the script resumes every partial unit, and
the seconds already spent count against the cap.

## Finish and report

When `$DONE` holds 0, push (`$S/x151-f5p-push.sh $ENVF`) and send one message to the row thread
with: the shard, the wave, the plans branch and its last commit, `LIB` and `PREV`; per cell, the
units done and their draws; any `cap-stop-pilot-*.json` file and its count; the shard's core-hours;
`$DONE`'s exit code; and each relaunch with its reason. On a failure, send the last 40 lines of
`$LOG` instead and stop. Keep the scratch under `$S` until the row thread confirms receipt.

## The read (row thread)

After both shards of a wave are in, from the `claude/x151-f5-v0212-diag` folder with the `RUN`
library on `PYTHONPATH`:

```bash
python d2_select.py pilot-read constants-v3.json pilots-read-wave<N>.json \
  <held root 0> <held root 1> -- <pilots root 0> <pilots root 1>
```

The held roots are the step 5c output folders (`out/` on `claude/x151-f5-v0212-out-0` and `-1`), and
the pilots roots are `pilots/` on `claude/x151-f5-v0212-pilots-0` and `-1`. A scale cell reads its
fresh draws alone; every other cell reads held and fresh together. Each reading reports its
plug-in and predictive pass at its declared R, the N the plug-in sizes to 0.90 (B-1) and the N the
predictive form sizes to 0.95 (step 7's sizing, `diagnosis-5c.md` section 6), both up to N_max
(6,000 on the scale cells, 12,000 otherwise). `flagged` lists the scale readings whose plug-in at R
is under 0.90; `wave2` lists up to three cells, the lowest first.

Responses (plan 5.7, declared before any draw):

- a scale reading's filed forecast reads its fresh draws only;
- a flagged scale reading gets wave 2, then registers at the N its plug-in reaches 0.90, or is
  confirmed and diagnosed, and card O-4 applies;
- `A3_ATT`'s ATT contrasts are reported with their shortfall (Eric's choice), whatever the pilots
  read;
- the step 6 declaration sizes every gated reading by the predictive form on held plus fresh draws
  to at least 0.95 and states the figure (`diagnosis-5c.md` section 6).
