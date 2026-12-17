# X165-F10b runner brief: SNMM repeated two-fold study (pilot, size, run, decide)

PRIORITY: fix study

**HOLD: do not start any part of this brief yet.**
- The coordinator starts each part with a message.
- Part 1 waits for all of these:
  - cleverly-tmle PR #1201 (the repeated-key options, PR-1) is merged;
  - `claude/x165-repeated-study` has been brought up to main after that merge, and PIN 1's `src`
    tree equals main's `src` at the merge (`git rev-parse <PIN 1>:src` equals
    `git rev-parse <merge commit>:src`);
  - PIN 1, the run and checkpoint branches, and the `environment` values below have been reset
    to that commit, and this brief says so.
- **PROVISIONAL PIN.** PIN 1 below (`2ee53eb287`, design review 1 remediated) and the
  `environment` values are **not final**. The run branch `claude/x165-repeated-run` and the
  checkpoint branch `claude/x165-repeated-ckpt` still sit at the earlier `047751eb9e`, and are
  reset only after #1201 merges and the study branch is brought up to main. Do not run against
  them before then. If the start message does not quote a final PIN 1 that matches this brief,
  **STOP**.

**Runner rules.**
- Run-only. Never change code, thresholds, seeds, tests or artifacts.
- Never rerun a finished stage to change its result.
- You may commit the files this brief names and push them to the branches it names.
- Report to the X165 thread ("Deliver audit row X165"), once per part, when the part finishes or
  stops. Send nothing before that, and nothing about checkpoints.

**Declaration.**
- The declaration is the module docstring of `tests/studies/structural_nested_mean_repeated.py`
  on cleverly-tmle branch `claude/x165-repeated-study`. The driver's docstring
  (`tests/studies/structural_nested_mean_repeated_run.py`) declares the pilots and the sizing
  rule.
- The plan is [plan-decision-records.md](plan-decision-records.md) (rev 3), section 2, PR-2.

**PIN 1** (Part 1, PROVISIONAL, see HOLD): cleverly-tmle commit
`2ee53eb28766de9cbaafdc336208cb978f72083c` on `claude/x165-repeated-study`.

**PIN 2** (Parts 2 and 3): the Part 1 results commit, which Part 1 reports and the coordinator's
Part 2 start message quotes. It is PIN 1 plus three files under
`tests/canonical/structural_nested_mean_repeated/pilot/`, and nothing else.

**Run branch:** `claude/x165-repeated-run`. It exists; it is reset to PIN 1 before Part 1 (see
HOLD). Every part runs on a local
branch that tracks it, never detached: the declared run refuses a `HEAD` that is not its pushed
upstream. Results are pushed to it.
**Checkpoint branch:** `claude/x165-repeated-ckpt`. It exists; it is reset to PIN 1 before
Part 1 (see HOLD).

Scratch: `/home/user/x165rs-run`, plus worktrees `/home/user/x165rs-ckpt` and
`/home/user/x165rs-results`. Delete all three at the end of your part (see "Finish").

## Placement

**Claude Cloud or Codex Cloud, 4-core sessions.**

| part | runners | estimator CPU-h per runner | expected wall per runner |
| --- | --- | --- | --- |
| 1 pilot, then size | 1 | 1.01 (pilot) + under 0.1 (size) | 25–45 min |
| 2 run | 2 (shards 1/2, 2/2) | about 3.4 (shard 1) and 4.2 (shard 2) at R = 8,000 | 1–2 h |
| 3 decide | 1 | under 0.5 | 15–45 min |

Notes on the estimates:
- The CPU-h are the design test's figures (`SECONDS_PER_FIT` in
  `tests/unit/test_structural_nested_mean_repeated_design.py`): per-fit seconds measured on a
  1-core Claude Cloud container (Xeon 2.1 GHz) on 2026-12-17. A 2 x 11 fit at n = 2,000 takes
  about 0.37 s.
- In all: pilots 1.01 (n = 2,000: 0.69; n = 500: 0.24; n = 8,000: 0.09), primary 0.80,
  calibration (2 x 11) 3.98, five-fold arm 1.09, ladders 1.68 (S2, H and L at 1,500 per rung).
  That is 8.55 estimator CPU-h, about 11.1 with 1.3 times for drawing, writing and the support
  records.
- The sizing rule sets one calibration count for both arms. It may exceed 8,000 (at most
  12,000); Part 2 then scales up to 1.5 times. `sizing.json` `cpu_hours` gives the sized figure.
- Shard 2 also fits the primary (5 scenarios x 1,600 replicates at n = 2,000). At R = 8,000,
  shard 1 holds 46,750 keys and shard 2 54,750.
- Add about 30 min per runner for setup and pushes.
- **Time to a pushed result:** part 1 in about 1 h, part 2 in about 2–3 h after its start
  message, part 3 in about 1 h; about 4–5 h in all, plus the row thread's reading between parts.

## Setup (every runner, every part, and again after any restart)

`PIN` is PIN 1 in Part 1 and PIN 2 in Parts 2 and 3.

```bash
PIN=2ee53eb28766de9cbaafdc336208cb978f72083c   # PROVISIONAL PIN 1; Parts 2 and 3: PIN 2 from the start message
cd /home/user/cleverly-tmle && git fetch -q origin claude/x165-repeated-run claude/x165-repeated-ckpt
git checkout -q -B x165rs-run --track origin/claude/x165-repeated-run
test "$(git rev-parse HEAD)" = "$PIN" || echo "STOP: the run branch is not at PIN"
uv sync --frozen --python 3.13 --extra dev --extra study
PY=/home/user/cleverly-tmle/.venv/bin/python
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
  VECLIB_MAXIMUM_THREADS=1 PYTHONPATH=src:.
export OUT=/home/user/x165rs-run && mkdir -p $OUT
M="-m tests.studies.structural_nested_mean_repeated_run"
git status --short   # must print nothing: a declared run refuses a dirty tree
[ -d /home/user/x165rs-ckpt ] || git worktree add -q /home/user/x165rs-ckpt \
  origin/claude/x165-repeated-ckpt -B x165rs-ckpt
git -C /home/user/x165rs-ckpt config core.autocrlf false
$PY $M environment
```

- In Part 1, the run branch moves only when Part 1 pushes its results, after `size`. If the
  branch is not at PIN 1 before that, **STOP** and report.
- In Part 3, after the results push, the branch is ahead of PIN 2. That is expected; do not rerun
  Setup after the results push.

`environment` must print exactly these values (PROVISIONAL: they are rewritten with PIN 1). `cleverly_file` must be
`/home/user/cleverly-tmle/src/cleverly/__init__.py`. `head` must be `$PIN`. `python` must start
with `3.13.`. Any other difference is a **STOP**: report it and do not run.

```json
"code": {"src": "4be02403a79b2a7d5312bee8de809ab45c13b9c6",
         "tests/studies": "5074a9c8fc62ec192909c4ca1ffc9f863646ef73"},
"libraries": {"cleverly": "0.2.11", "numpy": "2.5.4", "pandas": "3.1.1",
              "scikit-learn": "1.9.1", "scipy": "1.18.1"},
"lock": "c1227e79523fea90cb7774f9137988d476041c6c4f3bb8fd41f8b600d98fdc7e",
"tree_clean": true
```

The `code` values are the same at PIN 2: Part 1 adds files under `tests/canonical/` only.

## Checkpoints (every part)

**What and when.** Push the driver's directories to the checkpoint branch:
- from the second worktree, never from the run checkout;
- at least hourly, and after each finished stage.

Directories named `support-*` hold the support records, one append-only `.jsonl` per worker
process. They go as one `support-<i>.tar.gz` each; every other directory goes as written, except
`*.partial` and `.*.tmp` files.

**The command.** Set `DIRS` to your part's directories, then define:

```bash
export DIRS="pilot"      # your part's directories, see each part
CKPT='cd /home/user/x165rs-ckpt && git pull -q --no-rebase origin claude/x165-repeated-ckpt \
  && for d in $DIRS; do [ -d $OUT/$d ] || continue; C=ckpt/structural_nested_mean_repeated; mkdir -p $C \
  && case $d in support-*) tar czf $C/$d.tar.gz -C $OUT $d ;; \
  *) mkdir -p $C/$d && cp -a $OUT/$d/. $C/$d/ && find $C/$d \( -name "*.partial" -o -name ".*.tmp" \) -delete ;; esac; done \
  && git add -f ckpt && (git diff --cached --quiet || git commit -qm "X165-F10b repeated checkpoint: $DIRS") \
  && git push -q origin HEAD:claude/x165-repeated-ckpt'
```

**Commit messages** end with the attribution lines your session gives.

**When a push fails:**
- If a file passes 90 MB, **STOP** and report.
- If `git push` fails server-side ("commit_refs"), push through the REST git data API (plans
  `guide/environment.md`, "Cloud sessions").
- If the push is rejected because the branch moved, rerun `$CKPT`: it pulls first.

## Running a stage, and keeping the session alive

**Launch.** Start each long stage in the background. The log and pid go beside the output, never
inside it:

```bash
nohup $PY $M <stage args> > $OUT/<name>.log 2>&1 & echo $! > $OUT/<name>.pid
```

**Keep the turn going.** Cloud machines restart when a session sits idle, which kills background
jobs, so never end your turn while a stage runs. Keep the session active with foreground
sleep-and-check polling, a check every few minutes up to the call's limit. Each check is one call:

```bash
python /home/user/cleverly-beta-plans/tools/wait_run.py --pid $(cat $OUT/<name>.pid) \
  --log $OUT/<name>.log --done-file <done file> --progress-cmd "<progress>" \
  --checkpoint-cmd "$CKPT" --checkpoint-every 60 --max-minutes 50
```

- Run it with the Bash tool's timeout at `3300000`. It polls the run every minute, pushes the
  checkpoint hourly, and prints one line.
- On `running`, call it again. Never end your turn on `running`.
- If the long timeout is refused, or the session paused during a check, use `--max-minutes 9`
  with timeout `600000`, a check every few minutes. Say so in your report.
- On `ckpt-failed`, run `$CKPT` by hand to see why, then continue.
- On `finished`, check the stage's completion test (each part names it). If it fails, treat the
  stage as `stopped`.

**After a restart, or `stopped`:**
1. Read the log tail. A driver refusal (`refused:` text) is a **STOP**: report it.
2. Otherwise rerun the Setup.
3. Restore each directory of yours that is missing from `$OUT` from the checkpoint branch:
   - `cp -a /home/user/x165rs-ckpt/ckpt/structural_nested_mean_repeated/<d>/. $OUT/<d>/`;
   - for `support-<i>`: `tar xzf /home/user/x165rs-ckpt/ckpt/structural_nested_mean_repeated/support-<i>.tar.gz -C $OUT`.
4. Relaunch the **same** command. `pilot` resumes from `run.json` and never refits a present
   chunk. A shard resumes from `shard.json` and its `checkpoints/`, and never refits a present
   key. A key fitted twice across a restart only adds a duplicate support record, which is
   harmless.

Never start the same shard twice, on any machine.

**Rate check.** Tell the X165 thread, and keep running, if a stage runs past 1.5 times its
expected wall time: the pilot after 1 h, a shard after 3 h, `decide` after 1.5 h.

## Part 1: pilot, then size (one runner)

**Pilot.**

```bash
export DIRS="pilot pilot-size"
nohup $PY $M pilot --output $OUT/pilot --jobs $(nproc --all) \
  > $OUT/pilot.log 2>&1 & echo $! > $OUT/pilot.pid
```

- Done file: `$OUT/pilot/done.json`.
- Progress: `"ls $OUT/pilot/chunks | wc -l"`, of 296.
- The pilot draws, on this study's own `pilot_sample` stream:
  - `n2000`: S2, H, P, M and L, 800 draws each; arms r11, k10 and k5;
  - `n500`: S2, H and L, 1,000 draws each; arms r11 and k10;
  - `n8000`: S2 and H, 200 draws each; arm r11 only.
- When it finishes, run `$CKPT` once more.

**Size.** It takes minutes; run it in the foreground with timeout `1800000`.

```bash
$PY $M size --inputs $OUT/pilot --output $OUT/pilot-size 2>&1 | tee $OUT/pilot-size.log
```

- It prints one JSON line: `rule`, `replicates`, `family_pass`, `review`. `replicates` holds one
  count, the same for `repeated` and `five_fold`.
- A `refused:` line is a **STOP**: report it.
- `"rule": "review"` is a **result**, not a stop. Commit it and report; do not rerun.
- Then run `$CKPT`.

**Verify the checkpoint bytes.**

```bash
$PY -c "import json,sys; from pathlib import Path; from tests.studies.structural_nested_mean_repeated_run import checkpoint_record as c; r=c(Path(sys.argv[1])); s=json.load(open(sys.argv[2]))['pilot'][0]['checkpoint']; sys.exit(0 if r==s else 'STOP: checkpoint bytes differ')" \
  /home/user/x165rs-ckpt/ckpt/structural_nested_mean_repeated/pilot/chunks $OUT/pilot-size/sizing.json
```

**Commit the results** (see "Results"): `$OUT/pilot-size/` goes to
`tests/canonical/structural_nested_mean_repeated/pilot/`. That commit is PIN 2.

**Report Part 1.** Send the results commit (PIN 2), the checkpoint commit, the pilot CPU-h
(`done.json` `cpu_hours`), and these `sizing.json` fields verbatim: `rule`, `review`,
`replicates`, `family_pass`, `family_pass_one_grain_less`, `ladder_pass`,
`designed_red_chance`, `cpu_hours`.

**Stop here.** Part 2 starts only on the coordinator's message.

## Part 2: run (runners 1 and 2, one shard each)

**Gates.** Start only on the coordinator's message, which quotes PIN 2. Run the Setup with
`PIN=<PIN 2>`, then check that PIN 2 adds only the pilot files:

```bash
git -C /home/user/cleverly-tmle diff --name-only 2ee53eb28766de9cbaafdc336208cb978f72083c $PIN   # PIN 1 (PROVISIONAL)
# must print exactly these three lines, else STOP:
# tests/canonical/structural_nested_mean_repeated/pilot/readings.csv.gz
# tests/canonical/structural_nested_mean_repeated/pilot/shifts.csv
# tests/canonical/structural_nested_mean_repeated/pilot/sizing.json
```

`run` refuses to start when `sizing.json` holds no sized counts (`rule` review). That refusal is
a **STOP** to report.

```bash
i=1   # runner 2: i=2
export DIRS="shard-$i support-$i"
mkdir -p $OUT/support-$i/studies/structural_nested_mean_repeated_shard_$i
CLEVERLY_SUPPORT_RECORD=$OUT/support-$i/studies/structural_nested_mean_repeated_shard_$i \
  nohup $PY $M run --shard $i/2 --output $OUT/shard-$i --jobs $(nproc --all) \
  > $OUT/shard-$i.log 2>&1 & echo $! > $OUT/shard-$i.pid
```

- On a restart, relaunch with the same `CLEVERLY_SUPPORT_RECORD` and the same command.
- Done file: `$OUT/shard-$i/shard.json`. It exists from the start, so `finished` means only that
  the process ended.
- Completion test: `$PY -c "import json; print(json.load(open('$OUT/shard-$i/shard.json'))['complete'])"`
  must print `True`. Otherwise the shard stopped early: follow "After a restart".
- Progress: `"find $OUT/shard-$i/checkpoints -type f | wc -l"`. The shard's log first line says
  how many keys it holds (`shard i/2: N keys`).
- Shard 1 holds every replicate with an even index (0, 2, ...) of every calibration, five-fold
  and ladder fit set. Shard 2 holds the odd ones and the primary.
- After the completion test passes, run `$CKPT`.
- **Report:** the shard, `complete`, the runtimes in `shard.json`, and the checkpoint commit.
  Then finish.

## Part 3: decide (one runner)

1. **Restore the shards.** Start on the coordinator's message, after both shards report. Run the
   Setup with `PIN=<PIN 2>`, then:

```bash
export DIRS="decide"
git -C /home/user/x165rs-ckpt pull -q --no-rebase origin claude/x165-repeated-ckpt
C=/home/user/x165rs-ckpt/ckpt/structural_nested_mean_repeated
for i in 1 2; do test -f $C/shard-$i/shard.json || echo "STOP: shard $i missing"
  mkdir -p $OUT/shard-$i && cp -a $C/shard-$i/. $OUT/shard-$i/ && tar xzf $C/support-$i.tar.gz -C $OUT
  $PY -c "import json,sys; sys.exit(0 if json.load(open('$OUT/shard-$i/shard.json'))['complete'] else 'STOP: shard $i incomplete')"; done
```

2. **Run decide.** It fits nothing: it joins the shards' checkpoints, runs the property phase
   from them, and copies the artifacts into
   `/home/user/cleverly-tmle/tests/canonical/structural_nested_mean_repeated/`.

```bash
nohup $PY $M decide --merge $OUT/shard-1 $OUT/shard-2 --output $OUT/decide --jobs $(nproc --all) \
  > $OUT/decide.log 2>&1 & echo $! > $OUT/decide.pid
```

- Done file: `/home/user/cleverly-tmle/tests/canonical/structural_nested_mean_repeated/manifest.json`.
- Progress: `"tail -c 200 $OUT/decide.log"`.
- A `refused:` line is a **STOP**: the shards ran at different commits, under another run key,
  incompletely, or the tree is not clean.
- **After a restart** (the relaunch trap: `decide` may have begun copying into the study
  directory, which leaves the tree dirty, and a dirty tree refuses the relaunch):
  1. Run `git -C /home/user/cleverly-tmle status --short`.
  2. Move every untracked file under `tests/canonical/structural_nested_mean_repeated/` out of
     the tree, into `$OUT/decide-partial-<k>/` (k = 1, 2, ...). Do not delete them. A tracked
     file shown as modified there is a **STOP**: report it.
  3. Run `git -C /home/user/cleverly-tmle status --short` again; it must print nothing.
  4. Relaunch with `--fresh` and a new empty output, `--output $OUT/decide-2` (`-3`, ...).
     `--fresh` only clears the merge scratch under `~/.cache/cleverly/runs/`; it refits nothing.
- A failing verdict in `properties.csv` is a **result**, not a stop. Commit and report; do not
  rerun.
- **How to read the `indep` rows.** `indep` is the must-fail witness: its SE ratio must lie
  wholly below the band. In `properties.csv` an `indep` row reads `passed=True` when it did
  fail the band, as designed. An `indep` row with `passed=False` is the red outcome. Report it
  like any other failing row.

3. **Measure the support records.** In the foreground:

```bash
mkdir -p $OUT/rec/studies && cp -a $OUT/support-1/studies/. $OUT/support-2/studies/. $OUT/rec/studies/
$PY -m tests.studies.support_measurement --records $OUT/rec --out $OUT/decide-support/measurement.md
export DIRS="decide decide-support"
```

   Then run `$CKPT`. The measurement goes to the checkpoint branch only.

4. **Commit the results.** The study directory goes to the run branch (see "Results").

5. **Report Part 3.** Send the results commit, the checkpoint commit, and the output of the
   command below. Its second table lists every row with `passed=False`; for an `indep` row that
   is the red outcome (the witness read inside the band), not the designed failure.

```bash
cd /home/user/cleverly-tmle && $PY -c "
import pandas as pd; p=pd.read_csv('tests/canonical/structural_nested_mean_repeated/properties.csv')
print(p.groupby(['property','role'])['passed'].agg(['count','sum']).to_string())
print(p.loc[~p['passed'].astype(bool), ['property','cell','role','replicates','se_ratio','coverage','standardized_bias']].to_string())"
tail -n 30 $OUT/decide.log
```

## Results (Part 1 and Part 3)

- **Part 1 commits** the three files `size` writes: `readings.csv.gz`, `shifts.csv`,
  `sizing.json`. The pilot chunks live only on the checkpoint branch; `sizing.json` records their
  sha256.
- **Part 3 commits** every file `decide` copied into
  `tests/canonical/structural_nested_mean_repeated/` (`git status --short` in the run checkout
  lists them), and nothing else. Shard checkpoints and support records stay on the checkpoint
  branch.

```bash
S=pilot   # Part 3: S=study
[ -d /home/user/x165rs-results ] || git -C /home/user/cleverly-tmle worktree add -q \
  /home/user/x165rs-results origin/claude/x165-repeated-run -B x165rs-results
cd /home/user/x165rs-results && git pull -q --no-rebase origin claude/x165-repeated-run
D=tests/canonical/structural_nested_mean_repeated
if [ $S = pilot ]; then mkdir -p $D/pilot && cp -a $OUT/pilot-size/. $D/pilot/ && rm -f $D/pilot/*.log
else (cd /home/user/cleverly-tmle && git status --porcelain --untracked-files=all -- $D | cut -c4-) \
  | while read f; do mkdir -p "$(dirname "$f")" && cp -a "/home/user/cleverly-tmle/$f" "$f"; done; fi
find $D -size +90M   # must print nothing, else STOP and report
git add -f $D && git commit -qm "X165-F10b repeated study: $S results" && git push -q origin HEAD:claude/x165-repeated-run
git rev-parse HEAD
```

Do not open a PR. The X165 thread registers the study and opens the tmle PR after reading the
results.

## Finish (each runner, after its report)

- Remove the worktrees `/home/user/x165rs-ckpt` and `/home/user/x165rs-results` (if yours) with
  `git worktree remove`.
- Delete the local branches `x165rs-ckpt` and `x165rs-results`. Check out another branch and
  delete `x165rs-run`.
- Delete `/home/user/x165rs-run`. Keep `~/.cache/cleverly/runs/structural-nested-mean-repeated`
  until the X165 thread says the PR merged (audit).
