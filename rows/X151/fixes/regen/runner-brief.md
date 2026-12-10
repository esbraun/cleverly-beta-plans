# Runner brief: the joint X151 F1 + F5 regeneration

**Status: draft, awaiting the Opus design review. Launch nothing until the row thread clears
it and the items under "Before launch" are settled.**

This brief replaces F1 Part 2 (`fixes/F1/runner-brief.md`, "Part 2", runners G1 to G11) and the
F1 property brief (`fixes/F1/property-brief.md`, R0 to R11). Both were pinned at `a8e33bfe`, which
is before F5. `inventory.md` lists every record and its runner.

These are run-only jobs (Sonnet, medium effort). Do not change code, seeds, thresholds, floors,
tests or replicate counts, and do not rerun to change a result. Poll in the foreground every few
minutes for the whole run, and never end the turn mid-run: a cloud machine restarts when its
session idles, and the restart kills background jobs. Push checkpoints at least hourly. Report
once, at finish or failure, to the X151 row thread `cmsg_01SGEzGjUnRawkmyRzYxJfL9KVJxEJRMa3Uicmqt1v8LnR`.

## Before launch (row thread)

1. **Replay.** Replay one replicate of `omitted_variable_bound`, `omitted_variable_bound_plugin`
   and the `analytic_*` cells of `riesz_weak_overlap` at `RUN` with
   `tests/canonical/replay_committed.py`. Drop any row whose columns reproduce; A3 then does not
   launch. Also replay one replicate each of `tmle3`, `drtmle` and `multi_arm_tmle3`, to confirm
   that the se and status columns move as `fixes/F5/regen-inventory.md` says.
2. **ctmle per-arm decision (settled at tmle `be3d6cce`).** The three
   `ctmle_oat_per_arm_parametric*` runners now admit `influence_curve` and `sparse_arm_plugin`; a
   shipped-curve fall back still fails the replicate. Each property row records `sparse_arm`, the
   gates read every shown interval as before, and the summary adds `sparse_arm_replicates`,
   `sparse_arm_coverage` and `supported_coverage` per cell. Labelled fits were not dropped from
   the gates: on the registered seeds the label is data-dependent (bounds_active 100%, kappa cubic
   about 92%, three_arm_shared about 50%), so dropping them would empty cells and void every
   unit's sizing and the replicate accounting. The unconditional gate is the stricter one, and the
   supported-only coverage is reported beside it. Thresholds, seeds and budgets are unchanged.
3. **Docker.** A2, D1, D2, D3 and D4 need `docker info` to succeed on the runner. The thread that
   wrote this brief had no Docker. If no Docker-capable runner exists, those 15 directories (about
   333 core-h) cannot regenerate. Settle that before launching anything, because a partial run
   leaves the records at two commits.
4. **Constants.** A change to any F5 constant or floor (D7, the registered study, the ATT floor
   selection) moves every row again. Pin `RUN` only once they are final for this release.
5. **Pin `RUN`.** Every tmle commit that lands before launch moves `RUN`: the ctmle decision, any
   review fix or a constant. The row thread rewrites the `RUN=` line below and commits it before
   any runner starts.

## Values and set-up (every job, and again after every restart)

```bash
SLUG=<the directory of the row>; DIR=$SLUG
RUN=9029c60edcc18b29f7da62a8c22462064330eaaa   # tmle head; re-pin per "Before launch" 5
CTMLE=/home/user/cleverly-tmle; PLANS=/home/user/cleverly-beta-plans; S=/tmp/claude-0; mkdir -p $S
BR=claude/x151-regen-$SLUG                     # results branch, in both repositories
R=$S/x151-regen-$SLUG                          # own tmle worktree, never written before the run ends
O=$S/x151-regen-$SLUG-out                      # empty scratch --output outside the repository
LOG=$S/x151-regen-$SLUG.log
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH=$R/src:$R
PY=$CTMLE/.venv/bin/python   # if missing: cd $CTMLE && uv venv --python 3.13 && uv pip install -e ".[dev]" "scikit-learn<1.10" catboost psutil
$PY -c "import sklearn; from packaging.version import Version as V; assert V(sklearn.__version__) < V('1.10'), sklearn.__version__"
git -C $CTMLE fetch origin
git -C $CTMLE ls-remote --exit-code --heads origin $BR >/dev/null || git -C $CTMLE push origin $RUN:refs/heads/$BR
git -C $CTMLE fetch origin $BR
[ -d $R ] || git -C $CTMLE worktree add -b x151-regen-$SLUG --track $R origin/$BR
[ "$(git -C $R rev-parse HEAD)" = "$RUN" ] && [ "$(git -C $R rev-parse @{u})" = "$RUN" ] || { echo "not at RUN: ask the row thread"; exit 1; }
mkdir -p $O; cd $R
```

The results branch starts at `RUN`, so `HEAD` equals its pushed upstream, and `RUN` stays pinned
even after `claude/project-thread-rnoq4v` moves on. A declared run refuses to start unless
`cleverly` is imported from `$R/src`, the tree is clean, `HEAD` equals its upstream and every
thread variable is 1. The sklearn assert keeps every record of the joint run on one stack. A
failure there is a stop and a report, never an upgrade.

**Smoke first** (about a minute, never into the repository):
`$PY -m tests.canonical.$DIR.regenerate --replicates 2 --output $S/x151-smoke-$SLUG --jobs 4`.
Add the row's `--skip-reference` flag where the command below has it.

## Commands

`J=$(nproc --all)`. Each command is launched with
`nohup <command> >> $LOG 2>&1 &` and then polled.

| form (`inventory.md`) | command |
| --- | --- |
| declared | `$PY -u -m tests.canonical.$DIR.regenerate --output $O --jobs $J` |
| declared, Docker reference | the same; the driver builds the image from `tests/canonical/<reference>` on first use, and runners that share an image build it once |
| shared, `--skip-reference` | `$PY -u -m tests.canonical.$DIR.regenerate --output $O --jobs $J --skip-reference` |
| shared, no reference, or Docker reference | `$PY -u -m tests.canonical.$DIR.regenerate --output $O --jobs $J` |
| `replicate_weight_tmle` (C3, C4) | shard `i` of 2: the declared command plus `--shard i/2`, with `O=$S/x151-regen-$SLUG-out-$i`; then C4 runs `$PY -m tests.canonical.replicate_weight_tmle.regenerate --output $S/x151-regen-$SLUG-merged --merge <O1> <O2>` once both shards are pushed |
| `continuous_time_longitudinal` (F) | shards 1/3, 2/3 and 3/3 one after another, each with `--shard i/3` and its own `O`; then `--output $S/x151-regen-$SLUG-merged --merge <O1> <O2> <O3>` |
| `learned_rule_stacked` (F) | `$PY -u -m tests.canonical.learned_rule_stacked.regenerate --jobs 4 --output $O` (RM30 run form) |
| `few-cluster-confirm` (F) | `$PY -m tests.studies.few_cluster_confirm run --output $O --jobs $J`, then `... summarize --output $O`; push the summary files, not `rows-0.csv.gz`, to `rows/X151/fixes/regen/few-cluster-confirm/`. It does not resume |
| property rerun (P0 to P11) | `fixes/F1/property-brief.md`, with these changes: `RUN` from this file (its detached library worktree checks it), `BR=claude/x151-regen-property-P$I`, `OUT=$P/rows/X151/fixes/regen/property`, and the commit message `X151 regen property P$I: checkpoint` |

A `--skip-reference` row whose driver refuses the flag at run time stops before it fits. That
happens when the reference input comes from the subject fit and a subject fit failed. Report the
refusal and do not drop the flag on a machine without Docker.

**Polling** (every 4 minutes, in the foreground, for the whole run):

```bash
while kill -0 $(pgrep -f "tests.canonical.$DIR.regenerate" | head -1) 2>/dev/null; do
  sleep 240; echo "$(date +%H:%M) $SLUG | $(tail -n 1 $LOG | cut -c1-140)"; done; tail -n 20 $LOG
```

## Checkpoints, resume, finish

**Push checkpoints** hourly, through a plans worktree on the results branch, so `$R` stays clean:

```bash
P=$S/x151-regen-push-$SLUG; Q=rows/X151/fixes/regen/$SLUG
[ -d $P ] || { git -C $PLANS fetch origin; git -C $PLANS ls-remote --exit-code --heads origin $BR >/dev/null \
  && git -C $PLANS worktree add -B $BR $P origin/$BR || git -C $PLANS worktree add -B $BR $P origin/claude/project-thread-rnoq4v; }
mkdir -p $P/$Q/runs && cp -rn ~/.cache/cleverly/runs/. $P/$Q/runs/ && cp $LOG $P/$Q/
cd $P && git add -f $Q && git commit -q -m "X151 regen $SLUG: checkpoint" && git push -q origin $BR
```

If a push fails on size or `commit_refs`, push the files with the GitHub contents API and report
it.

**Resume after a restart.** Rerun the set-up block, then copy the pushed checkpoints back with
`mkdir -p ~/.cache/cleverly/runs && cp -rn $P/$Q/runs/. ~/.cache/cleverly/runs/`. Make a new
empty `O` (`$S/x151-regen-$SLUG-out2`, and so on) and relaunch the same command. `run.log`
records what was reused. A sharded run resumes into its own shard `O` instead. Never pass
`--fresh`.

**Finish, declared form.** The artifacts are in `$R/tests/canonical/$DIR/`.
**Finish, shared form.** Copy them first: `cp -r $O/. $R/tests/canonical/$DIR/`.
Then, for both forms:
`git -C $R add -A tests/canonical/$DIR && git -C $R commit -m "Regenerate $SLUG at $RUN (X151 F1+F5)" && git -C $R push origin HEAD:$BR`.
A shard pushes its `O` under `rows/X151/fixes/regen/$SLUG/out-<i>/` on the plans results
branch, and the merging runner fetches it from there.

**Report** (once per runner, at the end): each row's branch and final commit, the last
`run.log` lines (verdict and runtime), `nproc --all` and the wall time.

**Scratch.** Delete it after the row thread confirms receipt:
`git -C $CTMLE worktree remove --force $R; git -C $PLANS worktree remove --force $P; rm -rf $S/x151-regen-$SLUG-out* $S/x151-smoke-$SLUG $LOG`.
The checkpoints under `~/.cache/cleverly/runs` stay until the row's PR merges (`declared_run.py`).
They are already pushed.

## Runner assignments

Core-hours come from the committed runs. Wall times assume a 4-core, 16 GB runner unless the row
says otherwise. A runner with several rows runs them in the order listed, each under the rules
above, and reports once.

| runner | rows (in order) | core-h | wall |
| --- | --- | --- | --- |
| P0 to P11 | property rerun of `few_cluster_point_estimands`, shards `8i` to `8i+7` | 919 (about 77 each) | about 26 h each |
| A1 | `few_cluster_adaptive_learners` (unsharded; its driver offers no shard) | 376 | about 23.5 h on 16 cores; 94 h on 4, resumed across restarts |
| A2 | `adaptive_iptw_pairing` (Docker, drtmle image) | 154 | about 19 h on 8 cores |
| A3 | `omitted_variable_bound_plugin`, only if the replay shows it moves | up to 228 | about 14 h on 16 cores |
| C1 | `few_cluster_arm_means` | 64 | 16 h |
| C2 | `few_cluster_floor_tmle` | 61 | 15 h |
| C3 | `replicate_weight_tmle` shard 1/2, `refuter_calibration_point` | 65 | 16 h |
| C4 | `replicate_weight_tmle` shard 2/2, then the merge; `riesz_direct`, `riesz_point`, `riesz_weak_overlap` | 68 | 17 h |
| D1 | `drtmle_stratified`, `drtmle_mar_multi_arm` (Docker, drtmle image) | 77 | 19 h |
| D2 | `adaptive_iptw`, `drtmle_composite`, `drtmle_oat_per_arm_strata_missing`, `drtmle`, `drtmle_oat_per_arm`, `multi_arm_drtmle` (Docker, drtmle image) | 35 | 9 h |
| D3 | `two_phase_tmle` (txshift image), `ltmle_few_cluster` (ltmle image) | 55 | 14 h |
| D4 | `tmle_mar_attributable`, `tmle_mar_arm_indexed_cvtmle`, `ctmle_derivative`, `ctmle_sequences` (Docker, four images) | 12 | 4 h, plus image builds |
| S1 | the 15 `--skip-reference` rows, then `omitted_variable_bound`, `cvtmle_fold`, `multi_arm_ctmle_selector`, `default_bands` (`inventory.md`, runner S1) | 40 | 10 h |
| S2 | `stratified_drtmle_foldwise`, `small_sample_wald`, `marginal_bound_limit_coverage`, `drtmle_foldwise`, `band_t_reference`, `drtmle_foldwise_n1500` | 56 | 14 h |
| S3 | the 27 small declared rows of `inventory.md` (runner S3), then the three `ctmle_oat_per_arm_parametric*` rows, once "Before launch" 2 is settled | 40 | 10 h |
| F | `continuous_time_longitudinal` (3 shards, then the merge), `few_cluster_floor_ltmle`, `learned_rule_stacked`, `few_cluster_arm_means_ltmle`, `few_cluster_crossfit_ltmle`, `few-cluster-confirm` | 51 | 13 h |

**Total:** about 2,301 core-h on 27 runners, or 2,063 if A3 drops out. Every runner except A1
and A2 fits in 4 to 26 h on 4 cores. A1 needs 16 cores and A2 needs 8 to stay inside 26 h. On
smaller machines they resume across restarts from pushed checkpoints.

## After the runners (row thread)

- **Property, then primary.** Merge the twelve property branches and run `--combine`
  (`property-brief.md`), then commit the combined record onto a tmle branch at `RUN`. The
  `few_cluster_point_estimands` declared primary (under 0.1 core-h) runs after that, from that
  commit, because it reuses the committed property summary. Its commit differs from `RUN` only by
  that data.
- **Collect.** Cherry-pick each results branch's artifact commit onto
  `claude/project-thread-rnoq4v` and remove the `continuous_time_longitudinal` row of
  `tests/canonical/reruns-pending.md` in the same change. Regenerate the method-evidence pages
  with `python -m tests.studies.evidence.document`, then run the fast suite's verdict tests.
