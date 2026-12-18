# X165-F10b runner brief: SNMM few-fold study (pilot, size, primary, decide)

PRIORITY: fix study

**HOLD: do not start any part of this brief yet.**
- The coordinator starts each part with a message.
- The first start message must confirm that Eric chose D9 option (b): a repeated fit redraws a
  split whose learner fails. The pinned code implements (b).
- If Eric chose another option, this brief is void. Stop and report.

**Runner rules.**
- Run-only. Never change code, thresholds, seeds, tests or artifacts.
- Never rerun a finished stage to change its result.
- You may commit the files this brief names and push them to the branches it names.
- Report to the X165 thread ("Deliver audit row X165"), once per part, when the part finishes or
  stops. Send nothing before that, and nothing about checkpoints.

**Declaration.**
- The declaration is `tests/studies/snmm_few_folds.py` on cleverly-tmle branch
  `claude/x165-few-folds`. Its module docstring is the declared design.
- The plan is [plan.md](plan.md) section 5 (Rev 3).
- Design reviews 1 (REVISE, remediated) and 2 (READY WITH CHANGES, folded in) are in the X165
  scratch notes.

**PIN.** cleverly-tmle commit `df6db2e799876cbe25ebf17998b9d95e8e26d496` (branch
`claude/x165-few-folds`). Every runner, every part, runs this commit detached.

**Checkpoint branch:** `claude/x165-few-folds-ckpt`. It already exists, at the pinned commit.
**Results branch:** `claude/x165-few-folds`.

Scratch: `/home/user/x165ff-run`, plus worktrees `/home/user/x165ff-ckpt` and
`/home/user/x165ff-results`. Delete all three at the end of your part (see "Finish").

## Placement

**Claude Cloud or Codex Cloud, 4-core sessions.**

| part | runners | estimator CPU-h per runner | expected wall per runner |
| --- | --- | --- | --- |
| 1 pilot | 2 (shards 1/2, 2/2) | 20.8, 18.7 | 5–6 h |
| 1 size | runner A | 0.5–3 | 0.5–3 h |
| 2 primary | 12 (shards 1/12 … 12/12; rev 2026-12-17, R = 7,200) | about 582 in all; 30–40 per n = 2,000 shard | 9–13 h |
| 3 decide | 1 | 20–50 (top-ups) | 3–13 h |

Notes on the estimates:
- The CPU-h are the declaration's `cpu_hours()`. It uses per-fit seconds measured by a 4-core
  Claude Cloud smoke on 2026-12-16.
- Realistic CPU time is about 0.75 times the estimator figure.
- Wall time is that divided over 4 workers, plus 20–40% for lockstep idle time.
- Add about 1 h per runner for setup and pushes.
- **Time to a pushed result:**
  - part 1 in about 7–10 h;
  - part 2 in about 12–15 h after its start message;
  - part 3 in about 4–14 h;
  - about 24–40 h in all, plus the row thread's reading between parts.
- Every runner's share is under 24 h.

**Why not the GCP study VMs** ([study-vm.md](../../../../../../guide/study-vm.md)). They do not fit
this run better.
- An 8-vCPU VM, at about 5.5 effective cores, runs a primary shard in about 8 h, so each needs a
  10-hour reservation.
- With at most 4 concurrent VMs, six shards go in two waves (4 + 2). That is about 18–20 h
  elapsed, against about 12–15 h for six parallel cloud sessions.
- It costs about 60 VM-hours (about USD 24) of the project's shared 100 VM-hours a month.
- The pilot would take 2 VMs × 5 h (10 VM-hours, about USD 4).
- GCP stays the fallback, only if the coordinator cannot start six cloud runners within a day.
  The row thread would then write the VM steps from study-vm.md. Nothing in this brief changes,
  except that checkpoints go through the operator's snapshots.

## Setup (every runner, every part, and again after any restart)

```bash
cd /home/user/cleverly-tmle && git fetch -q origin claude/x165-few-folds claude/x165-few-folds-ckpt
git checkout -q --detach df6db2e799876cbe25ebf17998b9d95e8e26d496
uv sync --frozen --python 3.13 --extra dev --extra study
PY=/home/user/cleverly-tmle/.venv/bin/python
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
  VECLIB_MAXIMUM_THREADS=1 PYTHONPATH=src:.
export OUT=/home/user/x165ff-run && mkdir -p $OUT
M="-m tests.studies.snmm_few_folds_run"
git status --short   # must print nothing: a declared run refuses a dirty tree
[ -d /home/user/x165ff-ckpt ] || git worktree add -q /home/user/x165ff-ckpt \
  origin/claude/x165-few-folds-ckpt -B x165ff-ckpt
git -C /home/user/x165ff-ckpt config core.autocrlf false
$PY $M environment
```

`environment` must print exactly these values. `cleverly_file` must be
`/home/user/cleverly-tmle/src/cleverly/__init__.py`. Any difference is a **STOP**: report it and
do not run.

```json
"code": {"src": "926e2a8cd7629afbd5a3641060d60921205f32c9",
         "tests/studies": "386cbdd16820140d42e9f4e929c613a339da70ef"},
"tree": "",
"libraries": {"cleverly": "0.2.11", "numpy": "2.5.4", "scipy": "1.18.1",
              "scikit-learn": "1.9.1", "pandas": "3.1.1"},
"lock": "c1227e79523fea90cb7774f9137988d476041c6c4f3bb8fd41f8b600d98fdc7e",
"tuning": "e22552d0986d2556eaadd391369c4582b69a6341d8bb56afe46e885743d624dc"
```

## Checkpoints (every part)

**What and when.** Push the driver's directories, as written, to the checkpoint branch:
- from the second worktree, never from the run checkout;
- at least hourly, and after each finished stage.

**What to leave out.** Chunks go unmodified: the hashes in `sizing.json` and `decision.json` are
recomputed from these bytes. Push every file except `reps.csv.gz` and `*.partial`.
`reps.csv.gz` is the chunks concatenated, can pass 100 MB, and its hash is recorded.

**The command.** Set `DIRS` to your part's directories, then define:

```bash
export DIRS="pilot-1"      # your part's directories, see each part
CKPT='cd /home/user/x165ff-ckpt && git pull -q --no-rebase origin claude/x165-few-folds-ckpt \
  && for d in $DIRS; do [ -d $OUT/$d ] || continue; D=ckpt/snmm_few_folds/$d; mkdir -p $D \
  && cp -a $OUT/$d/. $D/ && find $D \( -name reps.csv.gz -o -name "*.partial" \) -delete; done \
  && git add -f ckpt && (git diff --cached --quiet || git commit -qm "X165-F10b checkpoint: $DIRS") \
  && git push -q origin HEAD:claude/x165-few-folds-ckpt'
```

**Commit messages** end with the attribution lines your session gives.

**When a push fails:**
- If a file passes 90 MB, **STOP** and report.
- If `git push` fails server-side ("commit_refs"), push through the REST git data API (plans
  `guide/environment.md`, "Cloud sessions").
- If the push is rejected because the branch moved, rerun `$CKPT`: it pulls first.

## Running a stage, and keeping the session alive

**Launch.** Start each stage in the background. The log and pid go beside the output, never
inside it:

```bash
nohup $PY $M <stage args> > $OUT/<name>.log 2>&1 & echo $! > $OUT/<name>.pid
```

**Keep the turn going.** Cloud machines restart when a session sits idle, which kills background
jobs, so never end your turn while a stage runs. Keep the session active with foreground
sleep-and-check polling. Each check is one call:

```bash
python /home/user/cleverly-beta-plans/tools/wait_run.py --pid $(cat $OUT/<name>.pid) \
  --log $OUT/<name>.log --done-file <done file> --progress-cmd "<progress>" \
  --checkpoint-cmd "$CKPT" --checkpoint-every 60 --max-minutes 50
```

- Run it with the Bash tool's timeout at `3300000`. It polls the run every minute, pushes the
  checkpoint hourly, and prints one line.
- On `running`, call it again.
- If the long timeout is refused, or the session paused during a check, use `--max-minutes 9`
  with timeout `600000`, a check every few minutes. Say so in your report.
- On `ckpt-failed`, run `$CKPT` by hand to see why, then continue.

**After a restart, or `stopped`:**
1. Read the log tail. A driver refusal (`SystemExit` text) is a **STOP**: report it.
2. Otherwise rerun the Setup.
3. Restore any directory of yours that is missing from `$OUT`, from the checkpoint branch:
   `cp -a /home/user/x165ff-ckpt/ckpt/snmm_few_folds/<d>/. $OUT/<d>/`.
4. Relaunch the **same** command. The driver resumes from `run.json` and never refits a present
   chunk.

Never start the same shard twice, on any machine.

**Rate check.** Tell the X165 thread, and keep running, if a stage runs past 1.5 times its
expected wall time:
- a pilot shard not done after 9 h;
- a primary shard after 20 h;
- `decide` after 20 h.

## Part 1: pilot (runners A and B), then size (runner A)

**Pilot shard.** Runner A takes `i=1`, runner B `i=2`.

```bash
i=1   # runner B: i=2
export DIRS="pilot-$i"
nohup $PY $M pilot --output $OUT/pilot-$i --shard $i/2 --jobs $(nproc --all) \
  > $OUT/pilot-$i.log 2>&1 & echo $! > $OUT/pilot-$i.pid
```

- Done file: `$OUT/pilot-$i/done.json`.
- Progress: `"ls $OUT/pilot-$i/chunks | wc -l"`.
- Shard 1 draws r04, three_level and additive; shard 2 draws complement, product and balanced.
  Each draws both n.
- When it finishes, run `$CKPT` once more.
- **Runner B** then reports (shard, CPU-h from `done.json`, and its push commit) and finishes.

**Runner A, size.**

1. Wait for shard 2's `done.json` on the checkpoint branch. In the foreground, call
   `sleep 1500; git -C /home/user/x165ff-ckpt pull -q --no-rebase origin claude/x165-few-folds-ckpt; ls /home/user/x165ff-ckpt/ckpt/snmm_few_folds/pilot-2/done.json`
   (timeout 1800000), and repeat until the file exists. If it is missing after 12 h, report and
   stop.
2. Restore shard 2 and run size:

```bash
mkdir -p $OUT/pilot-2 && cp -a /home/user/x165ff-ckpt/ckpt/snmm_few_folds/pilot-2/. $OUT/pilot-2/
export DIRS="pilot-1 pilot-merge"
nohup $PY $M size --inputs $OUT/pilot-1 $OUT/pilot-2 --output $OUT/pilot \
  --checkpoint $OUT/pilot-merge --jobs $(nproc --all) > $OUT/pilot.log 2>&1 & echo $! > $OUT/pilot.pid
```

- Done file: `$OUT/pilot/sizing.json`.
- Progress: `"ls $OUT/pilot-merge/extension/chunks 2>/dev/null | wc -l"`.
- If the sizing rule names cells to extend, size draws them itself on the extension stream.
- A refusal is a **STOP**: a merge or environment mismatch, or fewer than 288 sized cells. Report
  it.

**Verify the checkpoint bytes.** Run `$CKPT`, then:

```bash
$PY -c "import json,sys; from pathlib import Path; from tests.studies.snmm_few_folds_run import checkpoint_record as c; r=c(Path(sys.argv[1]),'slim'); s=json.load(open(sys.argv[2]))['checkpoint']; sys.exit(0 if (r['chunks'],r['chunks_sha256'])==(s['chunks'],s['chunks_sha256']) else 'STOP: checkpoint bytes differ')" \
  /home/user/x165ff-ckpt/ckpt/snmm_few_folds/pilot-merge $OUT/pilot/sizing.json
```

**Commit the results** (see "Results"): `$OUT/pilot/` goes to
`tests/canonical/snmm_few_folds/pilot/`.

**Report Part 1.** Send the results commit, the checkpoint commit, the CPU-h, and these
`sizing.json` fields verbatim:
- `rule`, `replicates`;
- `family_pass`, `failure_bound_family_pass`, `family_pass_with_failures`;
- `threshold_in_primary`, `review_before_primary`;
- `g2_predictive`, `failure_weakest`, `primary_cpu_hours`.

**Stop here.** Part 2 starts only on the coordinator's message.

## Part 2: primary (runners 1 to 12, one shard each)

**Rev 2026-12-17.** The pilot's sizing rule set R = 7,200, not the 2,800 planned. The primary needs about 582 CPU-h (`sizing.json` `primary_cpu_hours`), so it runs on 12 shards, one `(law, n)` each, to keep every runner's share under 24 h. Sharding never changes a draw (`shard_of`).

**Gates.** Do not start unless the coordinator's start message says so. `primary` refuses to
start in two cases, and either refusal is a **STOP** to report:
- `sizing.json` has no R (`rule` review or extend);
- `review_before_primary` is non-empty.

**`--accept-review`.** It is allowed only when the coordinator's start message quotes Eric's
decision to run anyway.
- Pass that quote verbatim as `--accept-review "<quote>"`.
- The text must be byte-identical on all twelve shards: it enters the run key.
- Never write your own note.

```bash
i=1   # runner k: i=k, k = 1..12
export DIRS="primary-$i"
git -C /home/user/cleverly-tmle show origin/claude/x165-few-folds:tests/canonical/snmm_few_folds/pilot/sizing.json \
  > $OUT/sizing.json
nohup $PY $M primary --sizing $OUT/sizing.json --output $OUT/primary-$i --shard $i/12 \
  --jobs $(nproc --all) > $OUT/primary-$i.log 2>&1 & echo $! > $OUT/primary-$i.pid
# only with Eric's quoted decision: add  --accept-review "<quote>"  (same text on every shard)
```

- Done file: `$OUT/primary-$i/done.json`.
- Progress: `"ls $OUT/primary-$i/chunks | wc -l"`.
- Shard i draws one `(law, n)`: shards 1-6 are n = 500 and shards 7-12 are n = 2,000, each in
  the declaration's `LAWS` order (`shard_of(law, n, 12)`). An n = 2,000 shard takes the most time,
  about 30-40 CPU-h (9-13 h on 4 cores).
- After `done.json`, run `$CKPT`.
- **Report:** the shard, CPU-h, and the checkpoint commit. Then finish.

## Part 3: decide (one runner)

1. **Restore the shards.** Start on the coordinator's message, after all twelve shards report. Then
   pull the checkpoint branch and check that all twelve `done.json` exist.

```bash
export DIRS="primary-merge"
git -C /home/user/x165ff-ckpt pull -q --no-rebase origin claude/x165-few-folds-ckpt
for i in $(seq 1 12); do test -f /home/user/x165ff-ckpt/ckpt/snmm_few_folds/primary-$i/done.json \
  || echo "STOP: shard $i not done"; mkdir -p $OUT/primary-$i \
  && cp -a /home/user/x165ff-ckpt/ckpt/snmm_few_folds/primary-$i/. $OUT/primary-$i/; done
git -C /home/user/cleverly-tmle show origin/claude/x165-few-folds:tests/canonical/snmm_few_folds/pilot/sizing.json \
  > $OUT/sizing.json
```

2. **Run decide.**

```bash
nohup $PY $M decide --inputs $(for i in $(seq 1 12); do echo $OUT/primary-$i; done) --sizing $OUT/sizing.json --output $OUT/primary \
  --checkpoint $OUT/primary-merge --jobs $(nproc --all) > $OUT/primary.log 2>&1 \
  & echo $! > $OUT/primary.pid
```

- Done file: `$OUT/primary/decision.json`.
- Progress: `"ls $OUT/primary-merge/topup/chunks $OUT/primary-merge/confirm/*/chunks 2>/dev/null | wc -l"`.
- `decide` tops up the decisive unresolved cells (8,000 kept fits each), confirms failing arms'
  under-covering cells, and applies G1, G2 and the witnesses.
- A refusal is a **STOP**: the merge, the environment, or R or the threshold flag not matching
  `sizing.json`.
- A `return_to_review` or `inconclusive` entry in `decision.json` is a **result**, not a stop.
  Commit it and report; do not rerun.

3. **Verify the checkpoint bytes.** Run `$CKPT`, then run the verify command from Part 1 with
   `primary-merge` and `$OUT/primary/decision.json`.

4. **Commit the results.** `$OUT/primary/` goes to `tests/canonical/snmm_few_folds/primary/`.

5. **Report Part 3.** Send the results commit, the checkpoint commit, the CPU-h, and these
   `decision.json` fields verbatim:
- `g1`, the `pass` and `difference` of each `g2` entry, and `actions`;
- `inconclusive`, `return_to_review`, `repair_credit`;
- `failing_cells`, `conservative_cells`, `topped_up_first`, `topped_up_final`, `confirmed`;
- `checkpoint`.

## Results (Part 1 runner A, and Part 3)

The outputs decision, recorded here as the coordinator's call (it took the recommended option
on Eric's outputs card):
- **Commit:** the summaries and slim kept tables, exactly the files the driver writes to
  `--output`:
  - `run.json`, `sizing.json` or `decision.json`, `cells*.csv`, `g2.json`, `folds.csv`,
    `refusals.csv`, `failures.csv`;
  - `extension/` or `topup/` and `confirm/` with their `cells.csv`, `units.csv` and slim kept
    files;
  - `kept/<arm>.csv.gz`.
- **Not committed:** the raw chunks. They live only on the checkpoint branch, and their sha256
  is recorded in `sizing.json` and `decision.json`.

```bash
S=pilot   # Part 3: S=primary
[ -d /home/user/x165ff-results ] || git -C /home/user/cleverly-tmle worktree add -q \
  /home/user/x165ff-results origin/claude/x165-few-folds -B x165ff-results
cd /home/user/x165ff-results && git pull -q --no-rebase origin claude/x165-few-folds
D=tests/canonical/snmm_few_folds/$S && mkdir -p $D && cp -a $OUT/$S/. $D/
find $D \( -name "*.log" -o -name "*.pid" -o -name "*.partial" -o -name "chunks" -o -name reps.csv.gz \) -prune -exec rm -rf {} +
find $D -size +90M   # must print nothing, else STOP and report
git add -f $D && git commit -qm "X165-F10b few-fold study: $S results" && git push -q origin HEAD:claude/x165-few-folds
```

Do not open a PR. The X165 thread opens the tmle PR after reading the results.

## Finish (each runner, after its report)

- Remove the worktrees `/home/user/x165ff-ckpt` and `/home/user/x165ff-results` (if yours) with
  `git worktree remove`.
- Delete the local branches `x165ff-ckpt` and `x165ff-results`.
- Delete `/home/user/x165ff-run`.
