# Runner brief H: the other re-runs, on Claude Cloud and the laptop

> **DRAFT. Do not launch.** It launches only when `RUN` is filled in (C, the merge commit of
> X151's library PR), the row thread has settled the "if X151 names it" rows, and the Opus design
> review of this brief is answered.

**Reason for the reruns.** Rows marked *fix* hold `CLAIMS["X151-F5"]` red keys that the 0.2.12
constants are meant to clear. Rows marked *invalidated* are the two pending rows whose leverage and
cluster corrections are first-order (`rerun-rule-scope.md`). No other study runs: a study that the
change only moves stands.

Run-only, Sonnet 5.5 at medium effort. Do not change code, seeds, thresholds, tests or replicate
counts, and do not rerun to change a result. Each runner reports once, at the finish or on a
failure, to the thread "Plan one consolidated study re-run"
(`cmsg_013CscbJrJhves7imeu355zq8XQNyGfm2nikdfntLahcTy`).

## Runners

Core-hours are from `../inventory.md`, at Claude Cloud rates for the cloud rows.

| runner | where | directories, in this order | core-h | wall |
| --- | --- | --- | --- | --- |
| H1 | cloud, 4 cores | `few_cluster_arm_means` (fix) | 64 | about 16 h |
| H2 | cloud, 4 cores | `few_cluster_floor_tmle` (fix) | 61 | about 15.5 h |
| H3 | cloud, 4 cores | `ctmle_oat_per_arm_parametric`, `few_cluster_floor_stacked`, `few_cluster_fold_variance`, `clustered_unequal_cvtmle`, `learner_assessment_reassignment`, `learner_assessment_point`, `case_control_known_prevalence`, `case_control_known_prevalence_small` (all fix) | 12 | about 3.5 h |
| H4 | cloud, 4 cores, **only the rows X151's library PR names** | `few_cluster_floor_ltmle` 19, `few_cluster_arm_means_ltmle` 4.8, `few_cluster_crossfit_ltmle` 0.9, `continuous_time_longitudinal` 16, `few-cluster-confirm` 1.5 | 0 to 42 | up to 11 h |
| L | laptop, Docker | `two_phase_tmle` 43 (invalidated), `ltmle_few_cluster` 12 (invalidated), `drtmle_stratified` 51 (fix), `tmle_mar_arm_indexed_cvtmle` 3 (fix), `adaptive_iptw_pairing` 154 (fix) | 262 | about 16 h at 16 full cores, longer if throttled |

The laptop rows need R images, which do not build in the cloud. `few_cluster_point_estimands` has
its own brief, `brief-rerun-gcp.md`. Studies that X151 promotes, or that an audit row classes as
rerun before launch, are added to H4 by the row thread.

## Set-up (cloud, once per directory, and again after a restart)

```bash
SLUG=<directory>; S=/tmp/claude-0; mkdir -p $S; ENVF=$S/x151-rerun-$SLUG.env
cat > $ENVF <<ENVFILE
SLUG=$SLUG; DIR=$SLUG; S=$S; ENVF=$ENVF
RUN=<C, filled in by the row thread>
CTMLE=/home/user/cleverly-tmle; PLANS=/home/user/cleverly-beta-plans
BR=claude/x151-rerun-$SLUG
R=$S/x151-rerun-$SLUG
O=$S/x151-rerun-$SLUG-out
LOG=$S/x151-rerun-$SLUG.log; PIDF=$S/x151-rerun-$SLUG.pid; DONE=$S/x151-rerun-$SLUG.rc
P=$S/x151-rerun-push-$SLUG; Q=rows/X151/fixes/regen/screen/run/$SLUG
RSLUG=$(awk -F'\t' -v d=$SLUG '$1==d{print $2}' /home/user/cleverly-beta-plans/rows/X151/fixes/regen/slugs.tsv)
J=$(nproc --all)
export UV_PROJECT_ENVIRONMENT=$S/x151-rerun-venv PY=$S/x151-rerun-venv/bin/python
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH=$S/x151-rerun-$SLUG/src:$S/x151-rerun-$SLUG
ENVFILE
echo "CK=\$HOME/.cache/cleverly/runs/\$RSLUG" >> $ENVF
. $ENVF; [ -n "$RSLUG" ] || echo "no record slug: stop and report (few-cluster-confirm excepted)"
git -C $CTMLE fetch origin; git -C $CTMLE worktree prune
git -C $CTMLE ls-remote --exit-code --heads origin $BR >/dev/null || git -C $CTMLE push origin $RUN:refs/heads/$BR
git -C $CTMLE fetch origin $BR
[ -d $R ] || git -C $CTMLE worktree add -B x151-rerun-$SLUG --track $R origin/$BR
[ "$(git -C $R rev-parse HEAD)" = "$RUN" ] && [ "$(git -C $R rev-parse @{u})" = "$RUN" ] || echo "NOT AT RUN: stop and report"
(cd $R && uv sync --frozen --extra dev)
git -C $PLANS fetch origin; git -C $PLANS worktree prune
[ -d $P ] || { git -C $PLANS ls-remote --exit-code --heads origin $BR >/dev/null \
  && git -C $PLANS worktree add -B $BR $P origin/$BR || git -C $PLANS worktree add -B $BR $P origin/main; }
mkdir -p $O $P/$Q
if [ -n "$RSLUG" ] && [ -d $P/$Q/runs ]; then mkdir -p $CK && cp -rn $P/$Q/runs/. $CK/ && rm -f $CK/*/_lock; fi
[ -z "$(git -C $R status --porcelain)" ] || echo "DIRTY: see Restart"
(cd $R && $PY -c "import cleverly, os; assert cleverly.__file__.startswith(os.getcwd()), cleverly.__file__")
```

The last lines also restore the checkpoints after a restart.

## Smoke, run, checkpoints

Smoke first, one or two minutes, never into the repository:
`. $ENVF; cd $R; $PY -m tests.canonical.$DIR.regenerate --replicates 2 --output $S/x151-rerun-smoke-$SLUG --jobs $J`.

```bash
. $ENVF
cat > $S/x151-rerun-$SLUG.run.sh <<RUNFILE
#!/bin/bash
. $ENVF; cd \$R; rm -f \$DONE
\$PY -u -m tests.canonical.\$DIR.regenerate --output \$O --jobs \$J >> \$LOG 2>&1
echo \$? > \$DONE
RUNFILE
cat > $S/x151-rerun-$SLUG.push.sh <<PUSHFILE
#!/bin/bash
. $ENVF
[ -d "\$CK" ] && mkdir -p \$P/\$Q/runs && tar -C \$CK --exclude=_lock -cf - . | tar -C \$P/\$Q/runs -xf -
cp \$LOG \$P/\$Q/; cd \$P && git add -f \$Q && { git diff --cached --quiet || git commit -q -m "X151 rerun \$SLUG: checkpoint"; }
for t in 1 2 3 4; do git push -q -u origin HEAD:\$BR && exit 0; sleep \$((t*15)); done; exit 1
PUSHFILE
chmod +x $S/x151-rerun-$SLUG.*.sh
nohup setsid $S/x151-rerun-$SLUG.run.sh > /dev/null 2>&1 & echo $! > $PIDF
```

**Keep the session active for the whole run; never end the turn mid-run.** Cloud machines restart
when a session sits idle, and that kills the run. Check with this call, repeated until the done
file exists (Bash timeout 600000):

```bash
. $ENVF; python3 $PLANS/tools/wait_run.py --pid $(cat $PIDF) --log $LOG --done-file $DONE \
  --max-minutes 9 --checkpoint-every 40 --checkpoint-cmd "$S/x151-rerun-$SLUG.push.sh"
```

The run is finished only when `$DONE` exists. If four pushes fail, push through the REST git data
API (`guide/environment.md`) and say so in the report.

**Restart.** Run the set-up again (it restores the checkpoints), then relaunch `run.sh`. If the
worktree is dirty, the run had begun to copy its artifacts: move the untracked files out of `$R`,
`git -C $R checkout -- tests/canonical/$DIR`, check that `git -C $R status -s` is empty, empty `$O`,
and relaunch. The log must say that finished replicates were reused. Never pass `--fresh`.

**Special rows.** `continuous_time_longitudinal` runs three shards one after another, each with
`--shard i/3` and its own `$O-i`, then `--output $O-merged --merge $O-1 $O-2 $O-3`; the push script
also copies the shard folders. `few-cluster-confirm` runs
`$PY -m tests.studies.few_cluster_confirm run --output $O --jobs $J`, then `summarize --output $O`;
it has no smoke, no checkpoint and no record slug.

## Laptop rows

The local Remote Control thread runs these one at a time through its Study queue, in the table's
order, following `../runner-brief.md`, "The local machine", with this brief's `RUN`, `BR` and `Q`,
and `uv sync --frozen --extra dev` in place of its `uv pip install` line. Every row is the declared
command above. `tmle_mar_arm_indexed_cvtmle` is the shared form: copy `$O` into
`$R/tests/canonical/$DIR/` before committing. If an image does not build, stop and report. Do not
drop the reference.

## Finish

A declared run has already copied its artifacts into `$R/tests/canonical/$DIR/`.

```bash
. $ENVF; $S/x151-rerun-$SLUG.push.sh
git -C $R add -A tests/canonical/$DIR && git -C $R commit -m "Regenerate $SLUG at $RUN (X151 F5: <fix or invalidated>)" && git -C $R push origin HEAD:$BR
```

Commit a red verdict exactly as produced and report its rows. Open no pull request: X151 reviews
and registers, and removes the pending rows.

**Report:** per directory, the branch and last commit, the verdict lines of `run.log`, core count,
wall time and restarts.

**Scratch:** `$R`, `$P`, `$O*`, `$S/x151-rerun-*`, and `$CK`. Delete all but `$CK` once the row thread
confirms receipt; delete `$CK` when the row's registration PR merges.
