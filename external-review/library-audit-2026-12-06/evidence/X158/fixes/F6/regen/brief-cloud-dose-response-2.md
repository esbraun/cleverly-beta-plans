# X158-F6 cloud runner brief: regenerate `dose-response` (declared run), rerun 2

**Supersedes `brief-cloud-dose-response.md` (12-11).** The first run was stopped: the local
npcausal regeneration found a regression, now fixed by the score-weight cap (Eric's card 12-11,
`../npcausal-triage/README.md` Rev 2-4). Start fresh at the new pinned commit below, with a new
checkpoint branch; do not restore anything from `claude/x158-f6-dr-ckpt`.

PRIORITY: fix study, gates release 0.2.11 (audit fix X158-F6).

**Placement: one cloud runner, at the coordinator's call (12-10).** The laptop's X151 queue is
the 0.2.11 long pole. `dose-response-npcausal` (R) still runs locally per
`brief-local-npcausal-2.md`.

- Work: about 110 cloud core-hours. Per replicate, measured on a 4-core cloud container at this
  commit:

  | family | seconds per replicate | replicates |
  | --- | --- | --- |
  | primary | 48 | 4,000 |
  | band | 12 | 8,000 |
  | calibration | 9 | 8,000 |
  | robustness | about 9 | 800 per cell |

- Estimate: about 28 hours at 4 workers. That is over the 24-hour guide line, but the declared run
  has no shard flag. It resumes from its run cache, which this brief checkpoints to a branch.
- Memory: about 0.7 GB per worker (measured peak at n = 8,000), so use every core.

Runner: Sonnet 5.5, medium effort, run only. Do not change code, thresholds, seeds, tests or the
declaration. Do not rerun anything to change a result.

Scratch (delete at the end): `$HOME/f6dr` (output, logs, pid, done marker), `$HOME/ckpt`
(checkpoint worktree), `$HOME/ckpt.sh`, `~/.cache/cleverly/runs`.

## Commit

Use cleverly-tmle `d04af48c35f5f27587d864a1c52791e950df2aec` on the pinned branch
`claude/x158-f6-regen2`. It stays at this commit, so never commit into this checkout during the
run. The declared run refuses any of these:

- a dirty tree;
- a `HEAD` that differs from its pushed upstream;
- thread variables not set to 1.

The run cache key includes the commit and the library versions. A restore only resumes on the
same versions.

Setup:

1. Clone cleverly-tmle.
2. `git fetch origin claude/x158-f6-regen2 && git checkout -B claude/x158-f6-regen2 origin/claude/x158-f6-regen2`.
3. Confirm `git rev-parse HEAD` is the commit above. If it is not, stop and ask the row thread.
4. Create the venv per the README (`pip install -e ".[dev]"`, no scikit-learn cap).
5. Record the versions for the report:

```bash
python -c "import platform,numpy,scipy,pandas,sklearn; print(platform.python_version(), numpy.__version__, scipy.__version__, pandas.__version__, sklearn.__version__)"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
J=$(nproc --all); echo "J=$J"
```

## Launch

`--output` must be an empty folder outside the repository. Keep logs beside it, not in it.

```bash
mkdir -p $HOME/f6dr && rm -rf $HOME/f6dr/out
nohup sh -c "python -m tests.canonical.dose_response.regenerate --output $HOME/f6dr/out --jobs $J; echo \$? > $HOME/f6dr.exit; touch $HOME/f6dr.done" > $HOME/f6dr/stdout.log 2>&1 &
echo $! > $HOME/f6dr/pid
```

The run prints `run scratch: ~/.cache/cleverly/runs/dose-response/<key>`. That folder is the
resume cache.

## Checkpoints

Checkpoint worktree:

```bash
git worktree add $HOME/ckpt -B claude/x158-f6-dr2-ckpt d04af48c35f5f27587d864a1c52791e950df2aec
git -C $HOME/ckpt push -u origin claude/x158-f6-dr2-ckpt
```

Never push to `claude/project-thread-gkxxdp` or `claude/x158-f6-regen2`. Save this as
`$HOME/ckpt.sh`:

```bash
#!/bin/bash
set -e
mkdir -p $HOME/ckpt/f6dr-cache
cp -r $HOME/.cache/cleverly/runs/dose-response/. $HOME/ckpt/f6dr-cache/
find $HOME/ckpt/f6dr-cache \( -name '*.tmp' -o -name '_lock' \) -delete
cp $HOME/f6dr/stdout.log $HOME/ckpt/f6dr-stdout.log
cd $HOME/ckpt && git add -f f6dr-cache f6dr-stdout.log && (git diff --cached --quiet || git commit -qm "X158-F6 dose-response checkpoints") && git push -q origin claude/x158-f6-dr2-ckpt
```

Each check is one call, with the Bash tool's timeout at `3300000`:

```bash
python /home/user/cleverly-beta-plans/tools/wait_run.py --pid $(cat $HOME/f6dr/pid) \
  --log $HOME/f6dr/stdout.log --done-file $HOME/f6dr.done \
  --progress-cmd "find $HOME/.cache/cleverly/runs/dose-response -type f | wc -l" \
  --checkpoint-cmd "bash $HOME/ckpt.sh" --checkpoint-every 60 --max-minutes 50
```

What to do with each return value:

- `running`: call it again.
- `finished`: go to Results.
- `ckpt-failed`: run `bash $HOME/ckpt.sh` by hand and fix the push. On a `commit_refs` failure,
  push the files with the GitHub API.

The cloud machine restarts when the session sits idle, and the restart kills background jobs.
Keep the session active for the whole run: call `wait_run.py` again each time it returns, and
never end the turn mid-run. If the long timeout is refused, use `--max-minutes 9` with timeout
`600000` and say so in the report.

**After `stopped` or any restart:**

1. Redo setup if the clone is gone, at the same commit and versions.
2. Restore the cache: `mkdir -p ~/.cache/cleverly/runs/dose-response && cp -r $HOME/ckpt/f6dr-cache/. ~/.cache/cleverly/runs/dose-response/`. Fetch `claude/x158-f6-dr2-ckpt` into the worktree first if needed.
3. Delete `$HOME/f6dr.done` and `$HOME/f6dr.exit`.
4. Relaunch with the same launch block. It empties `out`, and the run reuses the cached replicates.
5. Never pass `--fresh`.

If the run fails twice at the same point, push what exists and report the log tail to the row
thread. Do not relaunch with other options.

## Results

The declared run copies its outputs into `tests/canonical/dose_response/` in the checkout.
Exit 0 means every gate passed. Non-zero can still be a complete run with red cells, so read the
`run.log` tail.

1. Commit those files on a new branch: `git checkout -b claude/x158-f6-regen2-results`, then
   `git add -f tests/canonical/dose_response`, commit, and push.
2. Do not open a PR.

## Report

Send one report, at the finish or on a failure, with no progress reports before then. Send it to
the row thread "Implement X158-F6 dose-curve fix". Include:

- the exit code and wall time;
- the `run.log` tail;
- the results commit;
- the ckpt commit;
- `J`;
- the five versions.

Cleanup, after the push and the row thread's receipt:

```bash
rm -rf $HOME/f6dr $HOME/f6dr.done $HOME/f6dr.exit $HOME/ckpt.sh ~/.cache/cleverly/runs
git worktree remove --force $HOME/ckpt
```

The row thread deletes `claude/x158-f6-dr2-ckpt` at row close.
