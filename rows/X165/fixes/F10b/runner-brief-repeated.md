# X165-F10b runner brief: SNMM repeated two-fold study (pilot, size, run, decide)

PRIORITY: fix study

**Model:** Sonnet 5.5, medium effort.

**HOLD lifted (2026-12-17).**
- Eric chose the 2x11 rerun on 2026-12-17 at 21:01Z.
- cleverly-tmle PR #1201 (the repeated-key options, PR-1) merged to main at `f0df0f6318`.
- `claude/x165-repeated-study` was brought up to main by a merge commit, and that commit is
  PIN 1. PIN 1's `src` tree equals main's at `f0df0f6318`: both are
  `a84a98b3e624ebf72d4c87c7f601423f581fb9b4`.
- The run branch and the checkpoint branch were reset to PIN 1.
- The coordinator still starts each part with a message.

**Runner rules.**
- Run-only. Never change code, thresholds, seeds, tests or artifacts.
- Never rerun a finished stage to change its result.
- You may commit the files this brief names and push them to the branches it names.
- Report to the X165 thread ("Deliver audit row X165"), once per part, when the part finishes or
  stops. Send nothing before that, and nothing about checkpoints.
- Shell variables do not carry between Bash calls. Every block below starts with
  `source /home/user/x165rs-env.sh`; keep that line.

**Declaration.**
- The declaration is the module docstring of `tests/studies/structural_nested_mean_repeated.py`
  on cleverly-tmle branch `claude/x165-repeated-study`. The driver's docstring
  (`tests/studies/structural_nested_mean_repeated_run.py`) declares the pilots and the sizing
  rule.
- The plan is [plan-decision-records.md](plan-decision-records.md) (rev 3), section 2, PR-2.

**PIN 1** (Part 1): cleverly-tmle commit `c1e096a417443238004041a4b950fefb95ba574c`. It is the
head of `claude/x165-repeated-study`, `claude/x165-repeated-run` and `claude/x165-repeated-ckpt`.

**PIN 2** (Parts 2 and 3): the Part 1 results commit. Part 1 reports it, and the coordinator's
Part 2 start message quotes it. It is PIN 1 plus three files under
`tests/canonical/structural_nested_mean_repeated/pilot/`, and nothing else.

**Run branch:** `claude/x165-repeated-run`, at PIN 1.
- Every part runs on a local branch that tracks it, never detached. The declared run refuses a
  `HEAD` that is not its pushed upstream.
- Results are pushed to it.

**Checkpoint branch:** `claude/x165-repeated-ckpt`, at PIN 1.

Scratch: `/home/user/x165rs-run`, plus worktrees `/home/user/x165rs-ckpt` and
`/home/user/x165rs-results`, and the env files `/home/user/x165rs-part.sh` and
`/home/user/x165rs-env.sh`. Delete them all at the end of your part (see "Finish").

## Placement

**Claude Cloud or Codex Cloud, 4-core sessions.**

| part | runners | estimator CPU-h per runner | expected wall per runner |
| --- | --- | --- | --- |
| 1 pilot, then size | 1 | 1.01 (pilot) + under 0.1 (size) | 25–45 min |
| 2 run | 2 (shards 1/2, 2/2) | about 3.4 (shard 1) and 4.2 (shard 2) at R = 8,000 | 1–2 h |
| 3 decide | 1 | under 0.5 | 15–45 min |

Notes on the estimates:
- The CPU-h are the design test's figures (`SECONDS_PER_FIT` in
  `tests/unit/test_structural_nested_mean_repeated_design.py`). They are per-fit seconds in the
  plan's 4-core Claude Cloud container (Xeon 2.1 GHz). The L sizes 500 and 8,000 are scaled by
  ratios measured on 2026-12-17.
- In all:
  - pilots 1.01 (n = 2,000: 0.69; n = 500: 0.24; n = 8,000: 0.09);
  - primary 0.80;
  - calibration (2 x 11) 3.98;
  - five-fold arm 1.09;
  - ladders 1.68 (S2, H and L at 1,500 per rung).
- That is 8.55 estimator CPU-h. Allow 1.3 times for drawing, writing and the support records:
  about 11.1 CPU-h.
- The sizing rule sets one calibration count for both arms. It may exceed 8,000 (at most
  12,000), and Part 2 then grows up to 1.5 times. `sizing.json` `cpu_hours` gives the sized
  figure.
- Shard 2 also fits the primary (5 scenarios x 1,600 replicates at n = 2,000). At R = 8,000,
  shard 1 holds 46,750 keys and shard 2 54,750.
- Add about 30 min per runner for setup and pushes.
- **Time to a pushed result:**
  - part 1 in about 1 h;
  - part 2 in about 2–3 h after its start message;
  - part 3 in about 1 h;
  - about 4–5 h in all, plus the row thread's reading between parts.

## Setup (every runner, every part, and again after any restart)

**1. Write the part file.** Use your part's values:

| part | `PIN` | `I` | `DIRS` |
| --- | --- | --- | --- |
| 1 | PIN 1 | `0` | `pilot pilot-size` |
| 2 | PIN 2 | `1` or `2`, your shard | `shard-$I support-$I` |
| 3 | PIN 2 | `0` | `decide decide-support` |

```bash
cat > /home/user/x165rs-part.sh <<'EOF'
export PIN=c1e096a417443238004041a4b950fefb95ba574c   # Parts 2 and 3: PIN 2 from the start message
export I=0                                             # Part 2: your shard, 1 or 2
export DIRS="pilot pilot-size"                         # see the table
EOF
```

**2. Write the env file.** It is the same for every part.

```bash
cat > /home/user/x165rs-env.sh <<'EOF'
source /home/user/x165rs-part.sh
export PY=/home/user/cleverly-tmle/.venv/bin/python
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
  VECLIB_MAXIMUM_THREADS=1 PYTHONPATH=src:.
export OUT=/home/user/x165rs-run
export M="-m tests.studies.structural_nested_mean_repeated_run"
export C=/home/user/x165rs-ckpt/ckpt/structural_nested_mean_repeated
export CKPT='cd /home/user/x165rs-ckpt && git pull -q --no-rebase origin claude/x165-repeated-ckpt \
  && for d in $DIRS; do [ -d $OUT/$d ] || continue; mkdir -p $C \
  && case $d in support-*) tar czf $C/$d.tar.gz -C $OUT $d ;; \
  *) mkdir -p $C/$d && cp -a $OUT/$d/. $C/$d/ && find $C/$d \( -name "*.partial" -o -name ".*.tmp" \) -delete ;; esac; done \
  && git add -f ckpt && (git diff --cached --quiet || git commit -qm "X165-F10b repeated checkpoint: $DIRS") \
  && git push -q origin HEAD:claude/x165-repeated-ckpt'
cd /home/user/cleverly-tmle
EOF
```

**3. Check out the pin.**

```bash
source /home/user/x165rs-env.sh
mkdir -p $OUT
git fetch -q origin claude/x165-repeated-run claude/x165-repeated-ckpt
git checkout -q -B x165rs-run --track origin/claude/x165-repeated-run
test "$(git rev-parse HEAD)" = "$PIN" || echo "STOP: the run branch is not at PIN"
uv sync --frozen --python 3.13 --extra dev --extra study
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

**4. Check the environment.** `environment` must print exactly these values:
- `cleverly_file` must be `/home/user/cleverly-tmle/src/cleverly/__init__.py`;
- `head` must be `$PIN`;
- `python` must start with `3.13.`.

Any other difference is a **STOP**: report it and do not run.

```json
"code": {"src": "a84a98b3e624ebf72d4c87c7f601423f581fb9b4",
         "tests/studies": "e69954a6ba30d9232125688f60350da56682f760"},
"libraries": {"cleverly": "0.2.11", "numpy": "2.5.4", "pandas": "3.1.1",
              "scikit-learn": "1.9.1", "scipy": "1.18.1"},
"lock": "c1227e79523fea90cb7774f9137988d476041c6c4f3bb8fd41f8b600d98fdc7e",
"tree_clean": true
```

The `code` values are the same at PIN 2: Part 1 adds files under `tests/canonical/` only.

## Checkpoints (every part)

**What and when.** Push the driver's directories (`$DIRS`) to the checkpoint branch:
- from the second worktree, never from the run checkout;
- at least hourly, and after each finished stage.

**What goes.**
- Directories named `support-*` hold the support records, one append-only `.jsonl` per worker
  process. They go as one `support-<i>.tar.gz` each.
- Every other directory goes as written, except `*.partial` and `.*.tmp` files.
- The command stages with `git add -f`, so `.gz` and `.parquet` files are never skipped by an
  ignore rule. Keep the `-f`.

**The command** is `$CKPT` in the env file. To run it by hand:

```bash
source /home/user/x165rs-env.sh
bash -c "$CKPT"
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
source /home/user/x165rs-env.sh
nohup $PY $M <stage args> > $OUT/<name>.log 2>&1 & echo $! > $OUT/<name>.pid
```

**Keep the turn going.**
- Cloud machines restart when a session sits idle, and a restart kills background jobs. So never
  end your turn while a stage runs.
- Keep the session active with foreground sleep-and-check polling, a check every few minutes.
- Each check is one call:

```bash
source /home/user/x165rs-env.sh
python /home/user/cleverly-beta-plans/tools/wait_run.py --pid $(cat $OUT/<name>.pid) \
  --log $OUT/<name>.log --done-file <done file> --progress-cmd "<progress>" \
  --checkpoint-cmd "$CKPT" --checkpoint-every 60 --max-minutes 50
```

- Run it with the Bash tool's timeout at `3300000`. It polls the run every minute, pushes the
  checkpoint hourly, and prints one line.
- `wait_run.py` on plans main keeps the last push's time across calls (`<log>.ckpt.stamp`), so
  the hourly push happens even though one call lasts 50 minutes. If your `tools/wait_run.py`
  has no `ckpt.stamp`, pull plans main first; if it still has none, pass
  `--checkpoint-every 40`, below `--max-minutes`.
- On `running`, call it again. Never end your turn on `running`.
- If the long timeout is refused, or the session paused during a check, use `--max-minutes 9`
  with timeout `600000`, a check every few minutes. Say so in your report.
- On `ckpt-failed`, run `$CKPT` by hand to see why, then continue.
- On `finished`, check the stage's completion test (each part names it). If it fails, treat the
  stage as `stopped`.

**After a restart, or `stopped`:**
1. Read the log tail. A driver refusal (`refused:` text) is a **STOP**: report it.
2. Otherwise rerun the Setup, all four steps.
3. Restore each directory of yours that is missing from `$OUT`, from the checkpoint branch:

```bash
source /home/user/x165rs-env.sh
git -C /home/user/x165rs-ckpt pull -q --no-rebase origin claude/x165-repeated-ckpt
for d in $DIRS; do case $d in
  support-*) [ -d $OUT/$d ] || { [ -f $C/$d.tar.gz ] && tar xzf $C/$d.tar.gz -C $OUT; } ;;
  *) [ -d $OUT/$d ] || { [ -d $C/$d ] && mkdir -p $OUT/$d && cp -a $C/$d/. $OUT/$d/; } ;;
esac; done
```

4. Relaunch the **same** command.
   - `pilot` resumes from `run.json` and never refits a present chunk.
   - A shard resumes from `shard.json` and its `checkpoints/`, and never refits a present key.
   - A key fitted twice across a restart only adds a duplicate support record, which is
     harmless.

Never start the same shard twice, on any machine.

**Rate check.** Tell the X165 thread, and keep running, if a stage runs past 1.5 times its
expected wall time:
- the pilot after 1 h;
- a shard after 3 h;
- `decide` after 1.5 h.

## Part 1: pilot, then size (one runner)

Part file: `PIN` = PIN 1, `I=0`, `DIRS="pilot pilot-size"`.

**Pilot.**

```bash
source /home/user/x165rs-env.sh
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

**Size.** It takes minutes, so run it in the foreground with timeout `1800000`.

```bash
source /home/user/x165rs-env.sh
$PY $M size --inputs $OUT/pilot --output $OUT/pilot-size 2>&1 | tee $OUT/pilot-size.log
```

- It prints one JSON line: `rule`, `replicates`, `family_pass`, `review`.
- `replicates` holds one count, the same for `repeated` and `five_fold`.
- A `refused:` line is a **STOP**: report it.
- `"rule": "review"` is a **result**, not a stop. Commit it and report; do not rerun.
- Then run `$CKPT`.

**Verify the checkpoint bytes.**

```bash
source /home/user/x165rs-env.sh
$PY -c "import json,sys; from pathlib import Path; from tests.studies.structural_nested_mean_repeated_run import checkpoint_record as c; r=c(Path(sys.argv[1])); s=json.load(open(sys.argv[2]))['pilot'][0]['checkpoint']; sys.exit(0 if r==s else 'STOP: checkpoint bytes differ')" \
  $C/pilot/chunks $OUT/pilot-size/sizing.json
```

**Commit the results** (see "Results"). `$OUT/pilot-size/` goes to
`tests/canonical/structural_nested_mean_repeated/pilot/`. That commit is PIN 2.

**Report Part 1.** Send:
- the results commit (PIN 2) and the checkpoint commit;
- the pilot CPU-h (`done.json` `cpu_hours`);
- these `sizing.json` fields verbatim: `rule`, `review`, `replicates`, `family_pass`,
  `family_pass_one_grain_less`, `ladder_pass`, `designed_red_chance`, `cpu_hours`.

**Stop here.** Part 2 starts only on the coordinator's message.

## Part 2: run (runners 1 and 2, one shard each)

Part file: `PIN` = PIN 2, `I` = your shard (runner 1: `1`, runner 2: `2`),
`DIRS="shard-$I support-$I"`.

**Gates.** Start only on the coordinator's message, which quotes PIN 2. Run the Setup with
PIN 2. Then check that PIN 2 adds only the pilot files:

```bash
source /home/user/x165rs-env.sh
git diff --name-only c1e096a417443238004041a4b950fefb95ba574c $PIN
# must print exactly these three lines, else STOP:
# tests/canonical/structural_nested_mean_repeated/pilot/readings.csv.gz
# tests/canonical/structural_nested_mean_repeated/pilot/shifts.csv
# tests/canonical/structural_nested_mean_repeated/pilot/sizing.json
```

`run` refuses to start when `sizing.json` holds no sized counts (`rule` review). That refusal is
a **STOP** to report.

```bash
source /home/user/x165rs-env.sh
mkdir -p $OUT/support-$I/studies/structural_nested_mean_repeated_shard_$I
CLEVERLY_SUPPORT_RECORD=$OUT/support-$I/studies/structural_nested_mean_repeated_shard_$I \
  nohup $PY $M run --shard $I/2 --output $OUT/shard-$I --jobs $(nproc --all) \
  > $OUT/shard-$I.log 2>&1 & echo $! > $OUT/shard-$I.pid
```

- On a restart, relaunch with the same `CLEVERLY_SUPPORT_RECORD` and the same command.
- Done file: `$OUT/shard-$I/shard.json`. It exists from the start, so `finished` means only that
  the process ended.
- Completion test, which must print `True`. Otherwise the shard stopped early: follow "After a
  restart".

```bash
source /home/user/x165rs-env.sh
$PY -c "import json; print(json.load(open('$OUT/shard-$I/shard.json'))['complete'])"
```

- Progress: `"find $OUT/shard-$I/checkpoints -type f | wc -l"`. The first line of the shard's
  log gives how many keys it holds (`shard i/2: N keys`).
- Shard 1 holds every replicate with an even index (0, 2, ...) of every calibration, five-fold
  and ladder fit set. Shard 2 holds the odd ones and the primary.
- After the completion test passes, run `$CKPT`.
- **Report:** the shard, `complete`, the runtimes in `shard.json`, and the checkpoint commit.
  Then finish.

## Part 3: decide (one runner)

Part file: `PIN` = PIN 2, `I=0`, `DIRS="decide decide-support"`.

**1. Restore the shards.** Start on the coordinator's message, after both shards report. Run the
Setup with PIN 2, then:

```bash
source /home/user/x165rs-env.sh
git -C /home/user/x165rs-ckpt pull -q --no-rebase origin claude/x165-repeated-ckpt
for i in 1 2; do test -f $C/shard-$i/shard.json || echo "STOP: shard $i missing"
  mkdir -p $OUT/shard-$i && cp -a $C/shard-$i/. $OUT/shard-$i/ && tar xzf $C/support-$i.tar.gz -C $OUT
  $PY -c "import json,sys; sys.exit(0 if json.load(open('$OUT/shard-$i/shard.json'))['complete'] else 'STOP: shard $i incomplete')"; done
```

**2. Run decide.** It fits nothing. It joins the shards' checkpoints, runs the property phase
from them, and copies the artifacts into
`/home/user/cleverly-tmle/tests/canonical/structural_nested_mean_repeated/`.

```bash
source /home/user/x165rs-env.sh
nohup $PY $M decide --merge $OUT/shard-1 $OUT/shard-2 --output $OUT/decide --jobs $(nproc --all) \
  > $OUT/decide.log 2>&1 & echo $! > $OUT/decide.pid
```

- Done file: `/home/user/cleverly-tmle/tests/canonical/structural_nested_mean_repeated/manifest.json`.
- Progress: `"tail -c 200 $OUT/decide.log"`.
- A `refused:` line is a **STOP**. It means the shards ran at different commits, under another
  run key, or incompletely, or the tree is not clean.
- **After a restart, mind the relaunch trap.** `decide` may have begun copying into the study
  directory. That leaves the tree dirty, and a dirty tree refuses the relaunch. So:
  1. Run `git -C /home/user/cleverly-tmle status --short`.
  2. Move every untracked file under `tests/canonical/structural_nested_mean_repeated/` out of
     the tree, into `$OUT/decide-partial-<k>/` (k = 1, 2, ...). Do not delete them. A tracked
     file shown as modified there is a **STOP**: report it.
  3. Run `git -C /home/user/cleverly-tmle status --short` again. It must print nothing.
  4. Relaunch with `--fresh` and a new empty output: `--output $OUT/decide-2`, then `-3`, and so
     on. `--fresh` only clears the merge scratch under `~/.cache/cleverly/runs/`; it refits
     nothing.
- A failing verdict in `properties.csv` is a **result**, not a stop. Commit and report; do not
  rerun.
- **How to read the `indep` rows.**
  - `indep` is the must-fail witness: its SE ratio must lie wholly below the band.
  - In `properties.csv` an `indep` row reads `passed=True` when it did fail the band, as
    designed.
  - An `indep` row with `passed=False` is the red outcome. Report it like any other failing row.

**3. Measure the support records.** In the foreground:

```bash
source /home/user/x165rs-env.sh
mkdir -p $OUT/rec/studies && cp -a $OUT/support-1/studies/. $OUT/support-2/studies/. $OUT/rec/studies/
$PY -m tests.studies.support_measurement --records $OUT/rec --out $OUT/decide-support/measurement.md
```

Then run `$CKPT`. The measurement goes to the checkpoint branch only.

**4. Commit the results.** The study directory goes to the run branch (see "Results").

**5. Report Part 3.** Send the results commit, the checkpoint commit, and the output of the
command below. Its second table lists every row with `passed=False`. For an `indep` row, that is
the red outcome (the witness read inside the band), not the designed failure.

```bash
source /home/user/x165rs-env.sh
$PY -c "
import pandas as pd; p=pd.read_csv('tests/canonical/structural_nested_mean_repeated/properties.csv')
print(p.groupby(['property','role'])['passed'].agg(['count','sum']).to_string())
print(p.loc[~p['passed'].astype(bool), ['property','cell','role','replicates','se_ratio','coverage','standardized_bias']].to_string())"
tail -n 30 $OUT/decide.log
```

## Results (Part 1 and Part 3)

- **Part 1 commits** the three files `size` writes: `readings.csv.gz`, `shifts.csv` and
  `sizing.json`. The pilot chunks live only on the checkpoint branch, and `sizing.json` records
  their sha256.
- **Part 3 commits** every file `decide` copied into
  `tests/canonical/structural_nested_mean_repeated/`, and nothing else. `git status --short` in
  the run checkout lists them. Shard checkpoints and support records stay on the checkpoint
  branch.
- Both stage with `git add -f`, so `.gz` and `.parquet` files are never skipped by an ignore
  rule.

```bash
source /home/user/x165rs-env.sh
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
- Delete the local branches `x165rs-ckpt` and `x165rs-results`.
- Check out another branch, then delete `x165rs-run`.
- Delete `/home/user/x165rs-run`, `/home/user/x165rs-part.sh` and `/home/user/x165rs-env.sh`.
- Keep `~/.cache/cleverly/runs/structural-nested-mean-repeated` until the X165 thread says the PR
  merged (audit).
