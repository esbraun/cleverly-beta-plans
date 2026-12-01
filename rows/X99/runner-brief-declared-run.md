# Runner brief: X99 declared run of `blip-projection` (3 shards) and `blip-projection-ladder` (1 runner)

Kind: **declared run**, on **four cloud runners** (Sonnet 5.5, medium effort). Runners A1, A2 and A3
each run one shard of the gated record `blip-projection`. Runner B runs the reporting record
`blip-projection-ladder`.

This is a run-only task. Change no code, threshold, seed, test or artifact, and do not change the
plan. Never rerun anything to change a result. The X99 thread ("X99 history-dependent treatment
effects") reads every gate.

**Why.** The study is declared at `08459dcf`, after the pilot path of plan 5.4:

- no step-3 leg is confirmed over the 37 gated rows, and neither step-4 stop fires
  (`tests/studies/blip_projection_pilot/declaration-reading/`);
- N-sl's paired oracle diagnostic reads as N-sl does (`blip_projection_pilot/nsl-cloud/oracle.csv`);
- the design reviews are remediated (plans `rows/X99/study-design-review.md` and
  `study-design-review-2.md`).

## Placement

**Cloud, four runners.**

- **Work.** About 97 CPU-h for the gated record and 27 CPU-h for the ladder. The rates are:
  - N-sl and the ladder: CatBoost Super Learner fits at 58-66 s a fit at n = 4,000, measured by
    the N-sl cloud pilot runners in-run (their smokes ran 48-61 s);
  - the other cells: 0.13-6.7 s a fit, measured locally (plan 5.6).
- **Gated record (A1-A3).** Each shard holds a contiguous third of every scene's replicates.
  - Each shard is about 32 CPU-h, almost all of it 1,467 N-sl fits.
  - On 4 workers that is about **8-9 h wall**, plus about an hour to set up and push.
  - Shard 3 also fits the primary's 4,400 replicates, about 1 CPU-h.
- **Ladder (B).** Two shards run one after the other on one runner, then merge:
  - shard 1/2 is 500 L-2000 fits;
  - shard 2/2 is 500 L-2000 fits and the 1,000 L-1000 primary fits;
  - about 27 CPU-h in all, so **about 7 h wall**.

  The ladder's rates (46 s at n = 1,000 and 51 s at 2,000) are scaled from a smoke, not measured
  in the cloud. Report the measured rate at the first check after 30 minutes.
- **Local.** Queue item 63 still holds all 16 local CPUs, and these are about 124 CPU-h. **Choice:
  cloud.** No runner's share is near 24 h.

## Setup (every runner)

1. **Check out the commit.** Check out **`claude/x99-study-wt` at
   `08459dcfd234cafbb32c5d46989041d6b8d9262b`** in esbraun/cleverly-tmle.
   - Create a local branch at that commit that tracks `origin/claude/x99-study-wt`, so `HEAD`
     equals its upstream: the run guard refuses otherwise.
   - If origin has moved past `08459dcf`, check out `08459dcf` anyway, make the local branch's
     upstream a new branch pushed at that commit, and tell the X99 thread.
   - Keep the tree clean, and don't pull while the run goes. The merge refuses shards from
     different commits.
   - **Do not push to `claude/x99-study-wt`.**
2. **Build the environment.** Build it from the lock, with CatBoost's `study` extra, at about the
   same time as the other runners, so that the library versions match. The run key includes them.

   ```bash
   uv sync --locked --extra dev --extra study
   source .venv/bin/activate
   export PYTHONPATH=src:.
   export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
   L=$(nproc --all); echo "nproc --all = $L"
   uv pip freeze > $HOME/freeze-<runner>.txt
   python -c "import catboost, sklearn, numpy; print(catboost.__version__, sklearn.__version__, numpy.__version__)"
   ```

   The drivers refuse to start unless all five thread variables are 1 and CatBoost imports. If
   either check fails, stop and report.
3. **Check the design.** Stop and report if the last line differs:

   ```bash
   python -m pytest -q -n 2 tests/unit/test_blip_projection_design.py tests/unit/test_blip_projection_run.py -p no:cacheprovider 2>&1 | tail -1
   # 84 passed
   ```

4. **Check memory.** N-sl's fits are small (well under 1 GB a worker). If free RAM is below
   1 GB × `$L`, lower `--jobs` and report it.

## Runners A1, A2, A3: one shard of the gated record

Runner A*i* runs shard *i*:

```bash
O=$HOME/x99-main-<i>; mkdir -p $O   # $O stays empty: the run guard refuses a non-empty --output
nohup python tests/canonical/blip_projection/regenerate.py --shard <i>/3 --jobs $L --output $O \
  > $O.stdout.log 2>&1 &
```

- **Keys.** The first line of `$O/run.log` names the shard's keys. One checkpoint is written per
  key, under `$O/checkpoints/`:

  | shard | property keys | primary keys | checkpoints in all |
  | --- | --- | --- | --- |
  | 1/3 | 22,207 | 0 | 22,207 |
  | 2/3 | 22,204 | 0 | 22,204 |
  | 3/3 | 22,189 | 4,400 | 26,589 |

- **A failed fit.** It is recorded and judged against the declared failure bound. That is a
  result. Do not rerun it.
- **A crash.** If the process exits with a traceback, stop and report it unchanged.

### Shard checkpoints and relaunch

- **To resume after a stop or a restart,** run the same command with the same `$O`. Finished keys
  load from their checkpoints.
- **Never** pass `--fresh`, edit or delete a checkpoint, or relaunch into a new directory.
- **The relaunch trap.** A shard copies nothing into the checkout. Even so, check that
  `git status -s` is empty before any relaunch. If it lists anything, move those files out of the
  tree and report what it listed.

### When a shard is complete

The shard is complete when `$O/shard.json` says `"complete": true`. Then pack it and push it to
its own orphan branch:

```bash
cd $HOME && tar czf x99-main-<i>.tgz x99-main-<i> && cd <checkout>
git checkout --orphan claude/x99-main-shard-<i>
git rm -rf --cached . > /dev/null
cp $HOME/x99-main-<i>.tgz $HOME/freeze-A<i>.txt .
git add -f x99-main-<i>.tgz freeze-A<i>.txt
git commit -m "X99 declared run, blip-projection shard <i> of 3"
git push -u origin claude/x99-main-shard-<i>
git checkout -    # back to the run branch; the tree must be clean again
```

The tarball should be a few MB. Report to the X99 thread:

- the shard and its branch;
- the wall time and `$L`;
- the failed fits from `shard.json` and the log;
- any restart.

### The merge (runner A1, after A2 and A3 report)

1. Stay on the run branch at `08459dcf` in A1's environment, with `HEAD` equal to its upstream and
   a clean tree.
2. Fetch `claude/x99-main-shard-2` and `-3`, and unpack each tarball into `$HOME`, so that
   `$HOME/x99-main-2` and `$HOME/x99-main-3` exist. Compare the three freeze files. If they
   differ, stop and report the difference.
3. Run the merge. It fits nothing. It refuses on a mismatch of commit, run key, overlap, gap or
   completeness. It warns if the shards' machines differ: report that warning.

   ```bash
   python tests/canonical/blip_projection/regenerate.py \
     --merge $HOME/x99-main-1 $HOME/x99-main-2 $HOME/x99-main-3 --jobs $L --output $HOME/x99-main-merged
   ```

## Runner B: the ladder

Run the two shards one after the other, then merge them on the same runner:

```bash
for i in 1 2; do
  O=$HOME/x99-ladder-$i; mkdir -p $O
  python tests/canonical/blip_projection_ladder/regenerate.py --shard $i/2 --jobs $L --output $O \
    > $O.stdout.log 2>&1 || break
done
python tests/canonical/blip_projection_ladder/regenerate.py \
  --merge $HOME/x99-ladder-1 $HOME/x99-ladder-2 --jobs $L --output $HOME/x99-ladder-merged
```

Start the whole block under `nohup sh -c '...' > $HOME/x99-ladder.nohup.log 2>&1 &`. Keep every
log outside the output directories: the run guard refuses a non-empty `--output`, and every runner
of this run hit that with the first version of this brief. The shards expect these checkpoints:

| shard | checkpoints |
| --- | --- |
| 1/2 | 500 |
| 2/2 | 1,500 (500 property keys and the 1,000 L-1000 primary fits) |

Resume, the relaunch trap and failed fits work exactly as for runners A1-A3.

## Keepalive (every runner)

Cloud machines restart when a session sits idle, and a restart kills background jobs. Keep the
session active for the whole run:

- poll in the foreground every 3 minutes, one `sleep 180; <check>` command per call;
- never end your turn while a shard runs;
- after a restart, relaunch the same command, which resumes.

Each check prints one short line. Never print a log tail:

```bash
sleep 180; echo "$(pgrep -f blip_projection >/dev/null && echo alive || echo stopped)" \
  "$(find $O/checkpoints -name '*.pkl.gz' 2>/dev/null | wc -l)/<expected>" \
  "$(tail -n 1 $O/run.log 2>/dev/null | cut -c1-120)"
```

## Budget

If a runner passes either limit, stop and report where it stands:

| runners | CPU-h | wall clock |
| --- | --- | --- |
| A1-A3, each shard | 45 | 13 h |
| B, both ladder shards | 36 | 11 h |

## Outcomes, after a merge

- **Pass.** The merge copies the artifacts and the manifest into the record's directory in the
  checkout:
  - `tests/canonical/blip_projection/` for runner A1;
  - `tests/canonical/blip_projection_ladder/` for runner B.

  Create **`claude/x99-declared-main`** (A1) or **`claude/x99-declared-ladder`** (B) at the
  current commit. Commit only the copied files there, and push. Open no PR.
- **A gated red** (A1 only; the ladder has no gate). The merge still copies the artifacts and the
  manifest, then exits with the gate table. Commit the copied files anyway, push them as above,
  and report the table. Do not rerun, re-draw or change anything. The X99 thread reads every red
  against the declared red-cell reading (`tests/studies/blip_projection.py`, `RED_READING`).
- **A crash or refusal.** Report the message and change nothing.
- **Push fallback.** If `git push` fails server-side ("commit_refs"), push the same files to the
  same branch through the GitHub REST API with `gh api`, and report that you did.

Keep every shard branch until the registration PR merges.

## Report to the X99 thread

Each runner reports:

- its branch or branches and their commits;
- each shard's wall time and `$L`;
- the measured seconds a fit for N-sl or the ladder, from the checkpoint rate;
- the fits lost per cell;
- any restart, and any machine warning;
- after a merge, the gate table or "all gates pass".
