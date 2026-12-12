# PRIORITY: fix study. X164-F5 runner brief: `cumulative-bound-rate` (pilot, 4 shards, merge) and the footprint dry run

**Placement.** Cloud. All figures below were measured on this machine, unloaded, at one thread
per process (Xeon @ 2.10 GHz, `nproc --all` = 4). Expect 1.2-1.5x more under 4 parallel jobs.
The runner has `nproc --all` = 4, so `J` is 4 in every command below; the wall figures assume
it.

| stage | keys | core-h (unloaded) | wall on 4 cores |
| --- | --- | --- | --- |
| pilot (`pilot`, `pilot_c4` reread; `pilot_c7` fitted) | 350 new, plus 4 verify refits | about 0.5 | 12-20 min |
| each of the 4 shards | about 5,375 property keys | about 16 | 4-6 h |
| merge | none | minutes | minutes |
| dry run (section F) | 31 studies x 5 replicates, twice | 2-10, plus borderline refits | separate job |

The study is about 63 core-h of fits plus about 0.5 for the rest of the pilot (the first pilot
run already fitted `pilot` and `pilot_c4`; their rows are restored, not refitted). One runner
doing all four shards in sequence needs about 18-24 h wall. Use four runners, one shard each, when the coordinator has
them. The dry run does not block the study.

**Branch and commit.** Branch `claude/x164-f5`, commit `634a64bbb6b2cd673f4fce825bca5ce5bea9fe06`. That is the pushed head of
`claude/x164-f5` after the study commit; the row thread fills it in before it hands this brief out.
Every stage runs at exactly that commit on a clean tree. The shards refuse anything else, because the
run guard needs HEAD to equal its pushed upstream and `git status --porcelain` to be empty. The
pilot does not refuse, but it records `head` and `clean` in each `<stage>-run.json`, and section A
rejects a pilot whose record does not match.

**Checkpoints and results** go to the checkpoint branch **`claude/x164-f5-ckpt`**
(`<run branch>-ckpt`, as guide/studies.md requires). Push them from a second worktree, never from
the running tree. Never write into `/mnt/project-files`.

`Scratch: /root/f5runs, /root/f5runs-push, /root/.cache/cleverly/runs/cumulative-bound-rate, /root/f5dry`
(the last one is for section F only). Section E deletes the first three, and section F deletes
`/root/f5dry`.

## 0. Setup (every runner, and again after any restart)

```bash
git clone <cleverly-tmle remote> /root/cleverly-tmle   # or reuse the session's clone
cd /root/cleverly-tmle
git fetch origin claude/x164-f5 && git checkout --detach 634a64bbb6b2cd673f4fce825bca5ce5bea9fe06
git status --porcelain            # must print nothing
# environment as README.md says (a .venv with the dev extra); every stage uses this interpreter
# then pin scikit-learn to exactly 1.9.1: the pilot reread was verified on it (cleverly-tmle
# issue #1120 rules out 1.10)
.venv/bin/python -m pip install -q 'scikit-learn==1.9.1' \
  || uv pip install -q --python .venv/bin/python 'scikit-learn==1.9.1'
.venv/bin/python -c 'import sklearn; assert sklearn.__version__ == "1.9.1", sklearn.__version__'
mkdir -p /root/f5runs
cat > /root/f5runs/env.sh <<'EOF'
PY=/root/cleverly-tmle/.venv/bin/python
PUSHED_HEAD=634a64bbb6b2cd673f4fce825bca5ce5bea9fe06
export PYTHONPATH=src:.
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
J=$(nproc --all)                  # the job count of every command below
CKPT_BRANCH=claude/x164-f5-ckpt
EOF
. /root/f5runs/env.sh

# the push worktree, on the checkpoint branch (the first runner creates the branch)
if git fetch -q origin $CKPT_BRANCH; then
  git worktree add -B $CKPT_BRANCH /root/f5runs-push origin/$CKPT_BRANCH
else
  git worktree add -b $CKPT_BRANCH /root/f5runs-push $PUSHED_HEAD \
    && git -C /root/f5runs-push push -q origin $CKPT_BRANCH
fi
```

Every section below starts with `. /root/f5runs/env.sh` and `cd /root/cleverly-tmle`. A resumed
runner reruns this section first, which recreates the file.

The pin is part of the environment, not of the tree, so it leaves `git status --porcelain` empty.
Every runner must use the same Python and library versions. The shards' resume key records them,
and the merge refuses shards whose keys differ. Build the environment the same way on each runner.
Record `$PY -c "import numpy, scipy, sklearn, pandas; print(numpy.__version__, scipy.__version__, sklearn.__version__, pandas.__version__)"`
in your report.

**Checkpoint push** (`CKPT` below; it is passed to `wait_run.py --checkpoint-cmd`, and you also run
it by hand after each finished stage). It snapshots one output folder as a tarball, so the branch
carries one file per stage rather than thousands of checkpoint files. GNU tar exits 1 when a file
changed while it read it (a live checkpoint folder), which is harmless; any other failure, a failed
pull or a failed push makes the whole command fail:

```bash
CKPT='cd /root/f5runs-push && mkdir -p runs/cumulative-bound-rate \
  && { tar --warning=no-file-changed -C /root/f5runs -czf runs/cumulative-bound-rate/$STAGE.tar.gz $STAGE; [ $? -le 1 ]; } \
  && git add runs && { git diff --cached --quiet || git commit -qm "X164-F5 runs: $STAGE checkpoint"; } \
  && git pull -q --rebase origin claude/x164-f5-ckpt \
  && git push -q origin HEAD:claude/x164-f5-ckpt'
```

Set `STAGE` to the folder name (`pilot`, `shard-1` … `shard-4`, `merged`) and `export STAGE` before
the run. If `git push` fails server-side ("commit_refs"), push the files through the REST git data
API (guide/environment.md, "Cloud sessions").

**Waiting.** Launch each stage in the background with `nohup`. The launch writes its PID, and it
writes a done file only when the stage exits 0. Then make one check at a time:

```bash
python /home/user/cleverly-beta-plans/tools/wait_run.py --pid $(cat /root/f5runs/$STAGE.pid) \
  --log /root/f5runs/$STAGE.stdout.log --done-file /root/f5runs/$STAGE.done \
  --progress-cmd "<the stage's progress command>" --checkpoint-cmd "$CKPT" \
  --checkpoint-every 8 --max-minutes 9
```

- Run this with the Bash tool's `timeout: 600000` (the environment caps a foreground call at
  600000 ms, so a longer `--max-minutes` cannot be used). Exit 0 means still running, so call it
  again at once.
- `wait_run.py` measures `--checkpoint-every` from the start of each call, so with 8 and 9 each
  call that runs past 8 minutes pushes one checkpoint. A long stage therefore pushes about every
  9 minutes; that is expected.
- Exit 10 means finished. Exit 11 means stopped, so read the log tail and relaunch (section C),
  unless section A says the stop is the pilot's decision. Exit 12 means the checkpoint push
  failed, so run `$CKPT` by hand and fix it.
- **Never end your turn while a stage is running.** Cloud runners restart when idle, and a
  restart kills background jobs.
- After a restart, resume from the checkpoints (section C). Do not start over.

## A. Stage 0: the pilot (one runner, before any shard)

**Restore the first pilot.** The first pilot run (at `3c204177a6c1b78fe4140616bcd0f111270fbf24`) fitted
`pilot` and `pilot_c4`; `pilot_c4` did not proceed because its multipliers did not match (no
stop rule fired), and the row has since revised the rules. Its rows and
checkpoints are in `runs/cumulative-bound-rate/pilot.tar.gz` on `claude/x164-f5-ckpt` (commit
`bf346cb067026c6ddbf59e27bb497645f4513270`). Restore them into the output folder before launching:

```bash
. /root/f5runs/env.sh
git -C /root/f5runs-push pull -q origin $CKPT_BRANCH \
  && git -C /root/f5runs-push merge-base --is-ancestor bf346cb067026c6ddbf59e27bb497645f4513270 HEAD \
  && tar -C /root/f5runs -xzf /root/f5runs-push/runs/cumulative-bound-rate/pilot.tar.gz \
  && ls /root/f5runs/pilot/pilot-rows.csv.gz /root/f5runs/pilot/pilot_c4-rows.csv.gz \
  && find /root/f5runs/pilot -name '*.pkl.gz' | wc -l     # 800
rm -f /root/f5runs/pilot.pid /root/f5runs/pilot.done /root/f5runs/pilot.stdout.log
```

If the ancestor check fails, either file is missing or the count is not 800, stop and report.

```bash
. /root/f5runs/env.sh && cd /root/cleverly-tmle
export STAGE=pilot
nohup sh -c "$PY -m tests.studies.cumulative_bound_rate_pilot --stage pilot --output /root/f5runs/pilot --jobs $J \
  && $PY -m tests.studies.cumulative_bound_rate_pilot --stage pilot_c4 --output /root/f5runs/pilot --jobs $J \
  && $PY -m tests.studies.cumulative_bound_rate_pilot --stage pilot_c7 --output /root/f5runs/pilot --jobs $J \
  && touch /root/f5runs/pilot.done" > /root/f5runs/pilot.stdout.log 2>&1 &
echo $! > /root/f5runs/pilot.pid
```

- **`pilot` and `pilot_c4` reread the restored rows.** A stage whose folder already holds
  `<stage>-rows.csv.gz` does not refit. It refits its first 2 keys without the checkpoint and
  compares their rows with the saved ones (relative tolerance 1e-9; fit timings excluded). On
  agreement its `<stage>-run.json` reads `"rows": "reread"`, `fitted_head` names the first
  pilot's commit and `verify_differs` is `[]`. On a difference it refits the whole stage into
  `/root/f5runs/pilot/refit-634a64bb` and reads `"rows": "refitted"`; that costs the first
  pilot's 25 min again and is not a failure, but report it with `verify_differs`. `pilot_c7` has
  no saved rows and fits (`"rows": "fitted"`).
- Progress command: `find /root/f5runs/pilot -name '*.pkl.gz' | wc -l`. It starts at 800 and
  reads 1,150 after `pilot_c7` (more if a stage refitted).
- The chain takes 12-20 min on 4 cores. A relaunch runs the same command into the same
  folder; it rereads the saved rows and reuses every checkpointed key.
- Each stage exits 3, and the chain then stops before the next stage, so `pilot.done` is never
  written, when its decision is not `proceed`. **Exit 11 from `wait_run.py` with a
  `<stage>-run.json` written is the pilot's decision, not a crash: do not relaunch.** Read the
  last `<stage>-run.json` written in `/root/f5runs/pilot/`.

**Publish the pilot's records** (on any outcome, before the decision is read anywhere else):

```bash
. /root/f5runs/env.sh
mkdir -p /root/f5runs-push/runs/cumulative-bound-rate/pilot \
  && cp /root/f5runs/pilot/*-run.json /root/f5runs/pilot/*-readings.csv \
        /root/f5runs-push/runs/cumulative-bound-rate/pilot/ \
  && STAGE=pilot sh -c "$CKPT"
```

**Pilot check.** This one command accepts a stage only when it ran at the pushed head on a clean
tree, is not a smoke, has every key and says proceed, and its rows were either fitted at the
pushed head or reread from the first pilot and verified. The pilot runner runs it on the pushed
records; every shard runner runs it again before launching (section B):

```bash
. /root/f5runs/env.sh
git -C /root/f5runs-push fetch -q origin $CKPT_BRANCH && for s in pilot pilot_c4 pilot_c7; do
  git -C /root/f5runs-push show origin/$CKPT_BRANCH:runs/cumulative-bound-rate/pilot/$s-run.json \
  | $PY -c 'import json, sys
d = json.load(sys.stdin)
rows = (d.get("rows") in ("fitted", "refitted") and d.get("fitted_head") == sys.argv[1]
        or d.get("rows") == "reread" and d.get("fitted_head") in (sys.argv[3], sys.argv[1])
        and d.get("verify_differs") == [])
ok = (d["clean"] is True and d["head"] == sys.argv[1] and d["smoke"] is False
      and d["failed_keys"] == 0 and d["proceed"] is True and rows)
print(sys.argv[2], "OK" if ok else "REFUSE",
      {k: d.get(k) for k in ("head", "clean", "smoke", "failed_keys", "proceed", "stopped",
                             "rows", "fitted_head", "verify_differs")})
sys.exit(0 if ok else 1)' $PUSHED_HEAD $s 3c204177a6c1b78fe4140616bcd0f111270fbf24 || { echo "PILOT CHECK FAILED"; break; }
done
```

Any `REFUSE`, or a missing file, means **no shard runs**. Then:

1. **`clean` false or `head` not `634a64bbb6b2cd673f4fce825bca5ce5bea9fe06`, or the rows neither fitted at it nor reread and
   verified.** The pilot ran on the wrong tree. Report; the
   row decides whether to rerun the pilot. Do not rerun it on your own.
2. **`failed_keys` > 0.** Stop and report the `failed` list and the log lines of those keys.
3. **`pilot`, `"stopped": true`.** A stop rule fired: for an estimand, the paired auto-minus-ref
   SE-ratio difference has a 95% upper bound below -0.03, or the ref arm's SE ratio has a 95%
   upper bound below 0.97. **The study stops here.** Report. The row decides the fallback
   (Option B, plan section 7).
4. **`pilot` or `pilot_c4`, `"multipliers_match": false`** (with `"stopped": false`). The
   stage's MCSE_pair, scaled to the declared replicate count, calls for a multiplier other than
   the declared one on a relative metric of a cell it governs (declared: C1 and C2 2/2/2 for
   coverage/SE ratio/bias; C4 3/2/2; the first pilot's rows give exactly these). **Stop.** Report the `multipliers` and `mcse_pair_scaled` blocks. The
   row commits the new values and issues a new commit for this brief. You change nothing.
5. Withdrawn. The C4 shown-fit stop (rule `c4_shown_vs_ref`) no longer exists: the comparison is
   a reading, published as `c4_shown` in `pilot_c4-run.json`, and cannot stop the stage.
6. **`pilot_c7`, `"stopped": true`.** A C7 withheld share is below 0.85: the floor gate cannot
   pass. **Stop** and report `c7_withheld`.
7. **Any `<stage>-run.json` whose `versions` does not read `"scikit-learn": "1.9.1"`.** The
   reread was verified only on that version. **Stop** and report every stage's `versions`.

When every stage reads `OK`, also report, without stopping:

- from `pilot-run.json`: `bias_vs_ref` (auto minus ref absolute bias per estimand, against the
  main margin) and `c1_shown` (the C1 auto shown share against the declared 0.55-0.90 band);
- from `pilot_c4-run.json`: `c4_shown` (auto minus ref coverage on the draws auto shows, with
  the number shown; the first pilot's rows give 0 on both estimands, 11 and 7 shown);
- from `pilot_c7-run.json`: each `c7_withheld` band. A `warn` (withheld share in 0.85-0.95)
  is a reading, not a stop;
- from `pilot_c7-readings.csv`: the largest `max_weight`, and that every `c7_cf`, `c6_is` and
  `c6_cf` row of both estimators has `fits` > 0 (the cross-fitted and SDR feasibility check).

**Cost check before the shards.** Compare the pilot's measured seconds per fit with this brief's:

```bash
. /root/f5runs/env.sh
$PY -c 'import pandas as pd
ref = {("pilot", "c1_is"): 1.46, ("pilot_c4", "c4_is"): 0.45}
for (stage, group), seconds in ref.items():
    r = pd.read_csv(f"/root/f5runs/pilot/{stage}-readings.csv")
    r = r[(r.group == group) & (r.estimator == "ltmle")]
    ratio = r.seconds_per_fit.mean() / seconds
    print(stage, group, round(r.seconds_per_fit.mean(), 3), "s per fit, ratio", round(ratio, 2),
          "REPORT BEFORE SHARDS" if ratio > 1.5 else "ok")'
```

If either ratio exceeds 1.5, the shards will take more than 1.5 x 16 core-h each. Report the
ratios and wait for the row's go before launching any shard; this is the one message besides the
final report.

The shards may start once the pilot check prints `OK` three times on the pushed records and the
cost check is `ok` (or the row has answered it).

## B. Stage 1: the shards (one per runner, or in sequence on one)

Each shard runner first runs section 0 and the **pilot check** of section A against the
checkpoint branch, and launches only after three `OK` lines. For shard `i` of 4:

```bash
. /root/f5runs/env.sh && cd /root/cleverly-tmle
i=1    # 1..4
export STAGE=shard-$i
nohup sh -c "$PY -m tests.canonical.cumulative_bound_rate.regenerate --shard $i/4 --output /root/f5runs/shard-$i --jobs $J \
  && touch /root/f5runs/shard-$i.done" > /root/f5runs/shard-$i.stdout.log 2>&1 &
echo $! > /root/f5runs/shard-$i.pid
```

- The stdout log and the done file sit **beside** the output folder, never inside it. A shard
  refuses an `--output` that holds strangers.
- Progress command: `find /root/f5runs/shard-$i/checkpoints -name '*.pkl.gz' | wc -l` against
  `"keys"` in `/root/f5runs/shard-$i/shard.json`. Each shard is about 5,375 property keys; shard 4
  also fits the 400-replicate primary.
- `shard.json` reads `"complete": true` at the end.
- The run writes nothing into `tests/canonical/cumulative_bound_rate/`. Check
  `git status --porcelain` before any relaunch anyway: it must print nothing.

After each shard finishes, run `$CKPT` with `STAGE=shard-$i`. Check the first push of a run against
this brief's rate. A shard on track to take more than 50% over 16 core-h (more than about 24
core-h) is reported in the final message, not as a separate one.

## C. Relaunch after a stop or a restart

1. On a new machine, redo section 0 at the same commit. Then restore the latest snapshot:
   `git -C /root/f5runs-push pull -q origin claude/x164-f5-ckpt && tar -C /root/f5runs -xzf /root/f5runs-push/runs/cumulative-bound-rate/$STAGE.tar.gz`.
2. Delete the stale `$STAGE.pid`, `$STAGE.done` and `$STAGE.stdout.log` beside the folder. Keep
   the folder itself.
3. Check `git status --porcelain` is empty.
4. Rerun the **same** command into the **same** `--output`. The log must say it reuses the
   checkpointed replicates (for example "reusing N checkpointed replicates").
5. Never pass `--fresh` unless a refusal names a different resume key, and in that case stop and
   report instead.
6. A pilot stage that exited 3 after writing its `<stage>-run.json` is never relaunched (section A).
7. To resume the pilot on a new machine, restore `pilot.tar.gz` as in item 1; the snapshot
   holds the saved rows, so the relaunch rereads them as section A describes.

## D. Stage 2: the merge (one runner, after all four shards are complete and pushed)

```bash
. /root/f5runs/env.sh
cd /root/f5runs-push && git pull -q origin claude/x164-f5-ckpt
for i in 1 2 3 4; do tar -C /root/f5runs -xzf runs/cumulative-bound-rate/shard-$i.tar.gz; done
cd /root/cleverly-tmle && git status --porcelain   # empty
export STAGE=merged
nohup sh -c "$PY -m tests.canonical.cumulative_bound_rate.regenerate --merge /root/f5runs/shard-1 /root/f5runs/shard-2 /root/f5runs/shard-3 /root/f5runs/shard-4 --output /root/f5runs/merged --jobs $J \
  && touch /root/f5runs/merged.done" > /root/f5runs/merged.stdout.log 2>&1 &
echo $! > /root/f5runs/merged.pid
```

- The merge fits nothing. It refuses unless every shard is complete, ran at this commit under one
  resume key, and the shards hold every key once. On a refusal, stop and report its text.
- It writes `properties.csv`, `gates.csv`, `readings.csv`, `summary.csv`, `equivalence.csv`,
  `performance-tests.csv`, `replicates.parquet`, `property-replicates.parquet` and
  `manifest.json` into `/root/f5runs/merged`.
- Push the plain files, not a tarball:

  ```bash
  mkdir -p /root/f5runs-push/runs/cumulative-bound-rate/merged \
    && cp /root/f5runs/merged/* /root/f5runs-push/runs/cumulative-bound-rate/merged/ \
    && cd /root/f5runs-push && git add runs && git commit -qm "X164-F5 runs: merged" \
    && git pull -q --rebase origin claude/x164-f5-ckpt && git push -q origin HEAD:claude/x164-f5-ckpt
  ```

## Report (one message to the row thread, at finish or at a failure)

Send one message only, either when the merge is pushed or when a stage stops or fails. The only
other message is the cost check of section A, when it fires. Do not send progress messages:
checkpoints are on the checkpoint branch. The message gives:

- the commit, the checkpoint-branch head, `nproc --all`, the library versions;
- per stage: wall time, core-h (`seconds` and `runs` in each `shard.json`, `seconds` and `jobs`
  in each `<stage>-run.json`), failed keys;
- the pilot check's three lines, with each stage's `rows`, `fitted_head` and `verify_differs`;
  the pilot's `stops`, `mcse_pair_scaled`, `multipliers`, `bias_vs_ref`, `c1_shown` and
  `proceed`; `pilot_c4`'s `stops`, `c4_shown`, `mcse_pair_scaled` and `multipliers`; each
  stage's `versions`; `pilot_c7`'s
  `c7_withheld` bands and feasibility readings; the cost check's two ratios;
- the merged `gates.csv` verdicts, as a count of pass, red and reading by gate kind (`absolute`,
  `relative`, `control`, `identity`, `trigger`, `floor`, `shown_coverage`; `shown_coverage`
  is a reading only), with each red row quoted;
- from the merged `readings.csv`: the two `t2_selectivity` rows (stratum, value, low, high,
  `gap`, `gap_mcse`). A `not_selective` stratum is not a stop for you, but quote it first: it
  obliges the row to fix T2 before F5 merges;
- anything this brief did not foresee, quoted from the log.

## Prohibitions

- No change to code, thresholds, multipliers, seeds, replicate counts, cells or arms. If the pilot's
  rule calls for a change, the row makes it, not you.
- No rerun, `--fresh`, or extra shard to change a result. A relaunch only resumes. A red gate is
  reported as it is. A pilot that stopped is not rerun. Rereading the first pilot's rows under
  the revised rule (section A) is the row's order, not a rerun; do not delete the restored rows
  to force a refit.
- No `--replicates` or other flag on a declared stage beyond those shown. No commit to `claude/x164-f5`.
- Nothing in `/mnt/project-files`. No checkpoint written into the running tree.

## E. Last step

After the row thread confirms it has the results, delete the study's `Scratch:` folders:

```bash
rm -rf /root/f5runs /root/.cache/cleverly/runs/cumulative-bound-rate
git -C /root/cleverly-tmle worktree remove --force /root/f5runs-push
```

---

## F. Dry-run runner (separate job; no clean tree or shard guard needed)

This job decides which footprint studies the default moves (plan section 3, M6). It refits
replicates 0-4 of every property cell and primary scenario of 31 studies, once at the PR and once
at its merge base. It records:

- the min fitted cumulative g per regimen and horizon;
- the clipped share at 0.01 and at the fit's bound;
- each row's `inference` status;
- each row's estimate and SE, compared with main's and with the committed artifacts.

The script is scratch, not part of the cleverly-tmle tree. Its copy is
`/home/user/cleverly-beta-plans/rows/X164/fixes/F5/f5_dry_run.py`. Copy it only into the two dry-run
worktrees below, never into a study runner's tree, where it would dirty the guarded tree.

```bash
. /root/f5runs/env.sh   # section 0 writes it; this job needs only $PY, $PUSHED_HEAD and the thread caps
SRC=/home/user/cleverly-beta-plans/rows/X164/fixes/F5/f5_dry_run.py
mkdir -p /root/f5dry
git -C /root/cleverly-tmle worktree add --detach /root/f5dry/pr   $PUSHED_HEAD
git -C /root/cleverly-tmle worktree add --detach /root/f5dry/main 828bb2c7057686e1421a8d21023eb10b642066e9   # merge base
for t in pr main; do cp $SRC /root/f5dry/$t/tests/studies/f5_dry_run.py; done
cat > /root/f5dry/dry.sh <<'END'
. /root/f5runs/env.sh
# dry LABEL OUTPUT TAG [SLUG ... --replicates R]: one background fit, with its pid, log and done file
dry() { label=$1 out=$2 tag=$3; shift 3
  ( cd /root/f5dry/$label && nohup sh -c "PYTHONPATH=src:. $PY -m tests.studies.f5_dry_run fit $* --label $label --output $out --jobs $J \
      && touch /root/f5dry/$tag.done" > /root/f5dry/$tag.log 2>&1 & echo $! > /root/f5dry/$tag.pid ); }
END
. /root/f5dry/dry.sh && dry pr /root/f5dry/out pr     # then wait; then, in a new call:
. /root/f5dry/dry.sh && dry main /root/f5dry/out main
```

- Run the two labels one after the other, since both use every core: launch `pr`, wait on it with
  `wait_run.py` (`--pid $(cat /root/f5dry/pr.pid) --log /root/f5dry/pr.log --done-file
  /root/f5dry/pr.done`, progress command `ls /root/f5dry/out/pr/*/done.json | wc -l`, 31
  studies), then launch and wait on `main` the same way. The checkpoint command tars
  `/root/f5dry/out` to `runs/f5-dry-run/out.tar.gz` on `claude/x164-f5-ckpt`, with the same
  exit-code handling as `CKPT`.
- A rerun into the same `--output` skips finished studies, and the keys of a partial study resume
  from `/root/f5dry/out/cache`.
- Then: `. /root/f5runs/env.sh && cd /root/f5dry/pr && PYTHONPATH=src:. $PY -m tests.studies.f5_dry_run summarize --output /root/f5dry/out`.

`summary.csv` gives one line per study, with a `verdict` and a `reason`:

- `failed`: a key failed; see `out/pr/<slug>/errors.txt`.
- `moves`: a mechanism has `min_g < 0.0125`, or a row's status differs from main's, or a row's
  estimate or SE differs from main's by more than the replay tolerance (`1e-9 x max(1, |main|)`,
  columns `rows_off_main` and `max_abs_d_est_main`/`max_abs_d_se_main`), or a PR row has no main
  row.
- `needs-main`: there is no main run for the study. Not a pass; run `main`.
- `no-mechanism`: nothing moved against main, but no fit built a cumulative mechanism, so the
  `min_g` reading is vacuous. Report it with its `reason`; a `MISSING` reason is for the row to
  fill in, not you.
- `borderline`: nothing moved, but the smallest `min_g` is in 0.0125-0.03 at 5 replicates. Refit
  that study at 50 replicates, both labels, into a separate output, and summarize that:

  ```bash
  . /root/f5dry/dry.sh && dry pr /root/f5dry/out50 pr-50 <slug> --replicates 50     # wait, then:
  . /root/f5dry/dry.sh && dry main /root/f5dry/out50 main-50 <slug> --replicates 50  # wait, then:
  . /root/f5runs/env.sh && cd /root/f5dry/pr && PYTHONPATH=src:. $PY -m tests.studies.f5_dry_run summarize --output /root/f5dry/out50
  ```

  This costs about 10 times the study's 5-replicate figure per label.
- `unmoved`: none of the above.

The `max_abs_d_est_committed` and `max_abs_d_se_committed` columns show drift against the committed
rows; they are readings, not part of the verdict.

Smoke result (sequential-baselines, PR tree only, 4 jobs): 95 keys, 440 rows, 475 CPU-s, 220 s
wall. Replay against the committed rows was exact (|d| ≤ 2e-16), nothing was clipped, and min g was
0.020. Under these verdicts it reads `needs-main` without the main run, and `borderline` with an
identical main run, so it needs the 50-replicate refit (about 1.3 core-h per label).

Push `/root/f5dry/out/summary.csv` (and `out50/summary.csv`) and every `*/*/done.json`, `rows.csv`,
`mechanisms.csv` and `errors.txt` to `claude/x164-f5-ckpt` under `runs/f5-dry-run/`. Report once to
the row thread with the summary table. Then delete the dry run's scratch:

```bash
git -C /root/cleverly-tmle worktree remove --force /root/f5dry/pr
git -C /root/cleverly-tmle worktree remove --force /root/f5dry/main
rm -rf /root/f5dry
```

The same prohibitions apply: no code or seed changes and no reruns to change a result.
