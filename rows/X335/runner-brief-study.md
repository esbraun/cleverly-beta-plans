# X335 runner brief: study learned-regimen-fold-covariance, 8 shards

Eight runners, one shard each. Your shard number `i` (1 to 8) is in the message that started you. Never start another shard, and never the same shard twice.

**Rules.** Change no code, threshold, seed, cell, count, test or artifact. Never rerun anything to change a result. Do not read or comment on results. You may commit the files this run writes and push them to your checkpoint branch. Open no pull request. Both repos are public: no credentials, account details or personal details in a commit or a log.

**PIN.** cleverly-tmle branch `claude/project-thread-o6u2nc`, commit `5638348d4f01a1da8106b3aa52d8e26e23d534c4`. Nobody pushes to that branch while the study runs.
**Checkpoints.** cleverly-beta-plans branch `x335-run-<i>`, folder `ckpt/x335/shard-<i>/`.
**Size.** About 37,000 fits, 30 CPU-hours: about 7.5 hours on 4 cores. Cells of very different cost come one after another, so the count alone does not give the time left.

## Set up (and again after any restart)

```bash
i=1   # your shard
cat > $HOME/x335-env.sh <<EOF
export i=$i REPO=/home/user/cleverly-tmle PLANS=/home/user/cleverly-beta-plans CK=/home/user/x335-ckpt RUN=/home/user/x335-run
export PY=/home/user/cleverly-tmle/.venv/bin/python PYTHONPATH=src:. PYTHONWARNINGS=ignore
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
EOF
. $HOME/x335-env.sh
B=claude/project-thread-o6u2nc
cd $REPO && git fetch -q origin $B:refs/remotes/origin/$B
git checkout -q -B x335-pin --track origin/$B
uv sync -q --locked --python 3.13 --extra dev
git rev-parse HEAD '@{u}'; git status --short; nproc --all
$PY -c "import cleverly, sklearn, numpy, scipy, pandas; print(cleverly.__version__, sklearn.__version__, numpy.__version__, scipy.__version__, pandas.__version__)"
```

Both hashes must be the pinned commit, `git status` must print nothing, and the last line must be `0.2.12 1.9.1 2.5.4 1.18.1 3.1.1`. Anything else is a **STOP**: report it and do not run. Fetch branches by name only.

```bash
. $HOME/x335-env.sh
git -C $PLANS fetch -q origin main
git -C $PLANS fetch -q origin x335-run-$i 2>/dev/null && S=FETCH_HEAD || S=origin/main
[ -d $CK ] || git -C $PLANS worktree add -q --no-track -B x335-run-$i $CK $S
cat > $HOME/x335-ckpt.sh <<'EOF'
set -e
. $HOME/x335-env.sh
D=$CK/ckpt/x335/shard-$i; mkdir -p $D
new=$HOME/x335-new; old=$HOME/x335-old; touch $old
(cd $RUN && find checkpoints -name '*.pkl.gz' | sort) > $new
comm -13 $old $new > $HOME/x335-add
if [ -s $HOME/x335-add ]; then
  (cd $RUN && tar -czf $D/part-$(date -u +%m%d%H%M%S).tar.gz -T $HOME/x335-add); mv $new $old
fi
for f in shard.json run.log; do [ -f $RUN/$f ] && cp $RUN/$f $D/ || true; done
tail -c 20000 $HOME/x335-shard.log > $D/driver-tail.log
cd $CK && git add -f --sparse ckpt/x335
git diff --cached --quiet || git commit -qm "X335 study checkpoint: shard $i"
for t in 1 2 3 4; do git push -q origin HEAD:refs/heads/x335-run-$i && exit 0; sleep $((t*10)); done
exit 1
EOF
```

Commit messages end with the attribution lines your session gives: add them to the `-m` text.

## Run

```bash
. $HOME/x335-env.sh; cd $REPO
setsid nohup sh -c '$PY -m tests.canonical.learned_regimen_fold_covariance.regenerate --shard $i/8 --output $RUN --jobs $(nproc --all) && touch $HOME/x335-done' >> $HOME/x335-shard.log 2>&1 &
echo $! > $HOME/x335-pid
```

The log stays outside `$RUN`, because the driver refuses an output that holds anything it did not write. After three minutes `find $RUN -name '*.pkl.gz' | wc -l` must print more than 0. A log line that starts with `refused:` or a Python traceback is a **STOP**: report the last 20 log lines and do not relaunch.

**Stay active for the whole run and never end your turn before it ends**: a cloud machine restarts when its session sits idle. Each check is one call with the Bash timeout at 600000:

```bash
. $HOME/x335-env.sh
python $PLANS/tools/wait_run.py --pid $(cat $HOME/x335-pid) --log $HOME/x335-shard.log --done-file $HOME/x335-done \
  --progress-cmd "find $RUN -name '*.pkl.gz' | wc -l" --checkpoint-cmd "sh $HOME/x335-ckpt.sh" --checkpoint-every 45 --max-minutes 9
```

**After a restart**, or when the check says `stopped` with no `refused:` line and no traceback: set up again. If `$RUN` lacks files that your checkpoint branch has, unpack every `part-*.tar.gz` of your folder into `$RUN`, and copy `shard.json` and `run.log` there. Then run the same command. A fit that has a file is never fitted again.

**Budget stop:** 16 hours of run time. Then stop the process, push and report.

## Finish

When `$HOME/x335-done` exists, run `sh $HOME/x335-ckpt.sh` once more. Check that `shard.json` on the branch says `"complete": true` and `"declared": true`, and that the files in all parts together equal `find $RUN -name '*.pkl.gz' | wc -l`. Send one message to the thread "Review learned-regimen interval fix [X335]" (cmsg_013CscbJrJhves7imeu355zqKKsKXJwBQncQvrpLmSz7aJ): shard, file count, checkpoint commit, wall time, relaunches, last 3 log lines. Send nothing before that unless you stop. Then remove the worktree `$CK`, `$RUN` and the `x335-*` files in `$HOME`.

Note on the file count: after a restart the first checkpoint packs every file again, so count distinct names over the parts.
