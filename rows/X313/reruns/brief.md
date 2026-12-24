# Runner brief: the X313 reruns on Claude Cloud

> `clustered-arm-reference` passed as declared on 2026-12-24 (one red, the expected one), so the rule ships. **`RUN` = `837c744627adf2f3361137192ec8e125d960ee1b`** on cleverly-tmle `claude/project-thread-751ciw`. R1 and R2 are running. R3 may start
> (2026-12-24): the rule lowers the standard errors of its over-wide cells at 8 to 10 clusters by 10 to 16%. `<plans commit>` is the head of plans `main` when the runner starts.

**Reason for the reruns.** X313 changes the interval of every clustered arm estimate. Each study below is a *fix* (it holds red keys under `X313-few-cluster-width`) or *invalidated* (a paired probe forecasts a new red).

Run-only, Sonnet at medium effort. Do not change code, seeds, thresholds, tests or replicate counts, and do not rerun to change a result. Report once, at the finish or on a failure, to the X313 row thread.

| runner | directories, in this order | reason | core-h | wall on 4 cores |
| --- | --- | --- | --- | --- |
| R1 | `clustered_unequal_cvtmle`, `few_cluster_fold_variance`, `clustered_site_composition`, `few_cluster_floor_stacked` | fix, fix, invalidated, fix | 28 | about 7 h |
| R2 | `few_cluster_floor_tmle` | fix | 61 | about 15.5 h |
| R3 | `few_cluster_arm_means` | fix | 64 | about 16 h |

Two studies are not here. `ltmle_few_cluster` (`clustered-few-cluster-tmle`, 1 red, 12 core-hours) builds R images, so the laptop runs it from [brief-laptop.md](brief-laptop.md). `few_cluster_point_estimands` has [its own brief](../rerun-fcpe/brief.md).

**Reds to expect.** They are results, not faults: keys at 6 clusters or fewer, and the 5 standing reds of `clustered_site_composition`.

## Commands

The scripts are in [scripts/](scripts/), taken from X151's reruns, where they were tested with a killed run, a lost machine and a failed push. For each directory in turn, one at a time:

```bash
cd /home/user/cleverly-beta-plans && git fetch -q origin && git checkout -q --detach <plans commit>
mkdir -p /tmp/claude-0 && cat > /tmp/claude-0/rerun.env <<'ENVFILE'
export DIR=<directory> RUN=<RUN>
S=/home/user/cleverly-beta-plans/rows/X313/reruns/scripts
ENVFILE
. /tmp/claude-0/rerun.env; bash $S/h_setup.sh      # must end with "set-up ok"
```

Smoke, a minute or two, never into the repository:

```bash
. /tmp/claude-0/rerun.env; . $S/h_env.sh; cd $R
$PY -m tests.canonical.$DIR.regenerate --replicates 2 --output $W/smoke --jobs $JOBS
git -C $R status -s      # must print nothing
```

Gate failures and a non-zero exit are normal in the smoke. It passes when `$W/smoke/manifest.json` exists.

Start the run, then repeat the second line until it prints `finished rc=…` (Bash timeout 600000):

```bash
. /tmp/claude-0/rerun.env; bash $S/h_start.sh
. /tmp/claude-0/rerun.env; bash $S/h_wait.sh
```

- **Keep the session active for the whole run; never end the turn mid-run.** A machine whose session sits idle restarts, and that kills the run.
- **Checkpoints** go to the plans branch `claude/x313-rerun-<directory>` every 40 minutes. `h_wait.sh` prints the age of the last push that the remote confirmed. Over 60 minutes: run `bash $S/h_push.sh` by hand as a background task. If that fails too, push the parts through the REST git data API (`guide/environment.md`) and say so in the report.
- **`stopped`** in the output: the process died. Run `h_start.sh` again. Finished replicates are reused.
- **After a machine restart:** write `rerun.env` again, run `h_setup.sh` (it restores the pushed checkpoints), then `h_start.sh`. Never pass `--fresh`.

## Finish

```bash
. /tmp/claude-0/rerun.env; bash $S/h_finish.sh <fix or invalidated>
```

It pushes the record to the cleverly-tmle branch `claude/x313-rerun-<directory>`. A non-zero `rc` with a manifest is a red verdict: it is committed as it is, and you report its rows. A non-zero `rc` without a manifest is a failed run: nothing is committed, and you report the end of the log. Open no pull request.

**Report:** per directory, the branch and last commit, the verdict lines of `run.log`, `stack.txt`, core count, wall time and restarts.

**Scratch:** `/tmp/claude-0/x313-rerun`, and the run caches `~/.cache/cleverly/runs/<slug>` of this brief's studies. Delete the first once the row thread confirms receipt, and a cache when its study's PR merges.
