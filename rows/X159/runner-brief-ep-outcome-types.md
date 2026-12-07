# Brief: declared run of `ep-outcome-types` (X159, groups (A) and (B)), three cloud shards

**Not cleared to run yet.** Runners start only after the Opus design re-review of (A) and (B)
is clean (X159 decision 7). After that review the X159 thread fills in the pinned commit below,
and the coordinator then starts the three runners. (C) is declared and not run
(`NOT_RUN_READING` in `tests/studies/ep_outcome_types.py`), so this brief has no (C) cells.

Kind: **declared run**, split across **three cloud runners**, one shard each. Run-only threads:
change no code, threshold, seed, test or artifact, and never rerun to change a result. Runner
model and effort follow Eric's project instructions for study runners.

## Placement

- Work, from the pilot's per-replicate cost (`cost_hours` in `design_numbers()`, read from
  `tests/studies/ep_outcome_types_pilot.csv`): **51.8 CPU-h** for the declared run. That covers
  six binary curve laws at R = 300 each (d = 3 at n = 1k/2k/4k, d = 20 at n = 1k/4k, with the
  T-, DR- and oracle learners and the complex-limited offset rescue), and (B) at R = 2,400 at
  n = 4,000 (EP, TMLE, rescue EP, plug-in control, plus the primary).
- Cloud estimate: three shards of about 17 CPU-h each, about 4.5 to 5 h wall on 4 cores, plus
  about 1 h to set up, merge, commit and push. About **6 h to a pushed result**.
- Local estimate: one machine at about 8 to 12 cores, about 5 to 7 h, but only after the local
  queue's current item and an RC session approval. It is not faster than the cloud.
- Choice: **cloud, three shards.** Two shards (about 6.5 h each) are an acceptable fallback if
  only two runners are free. Then use `--shard <i>/2` throughout and merge two directories.
- Smoke (run by the X159 sibling thread at 63e9a001): `--shard 1/2` and `--shard 2/2` with
  `--replicates 2 --jobs 1` each completed in about 700 s. `--merge` of the two wrote the
  artifacts and stopped on the primary gates, as expected at R = 2. The property summary from
  the merged checkpoints gave exactly the declared cells.

## Every shard

1. Check out **`claude/x159-ep-outcome-types-run` at `<PINNED COMMIT, filled in after the
   re-review>`** in esbraun/cleverly-tmle. Create a local branch at that commit that tracks the
   origin branch, so `HEAD` equals its upstream: the run guard refuses otherwise. Keep the tree
   clean, and don't pull while the shard runs. If the branch moves on origin, stay on the pinned
   commit, because the merge refuses shards from different commits.
2. `uv venv --python 3.13 && uv pip install -e ".[dev]"`, and use `.venv/bin/python`. Save
   `.venv/bin/python -m pip freeze > $HOME/x159-freeze-<i>.txt` (or `uv pip freeze`). All three
   shards install at about the same time, so the library versions match (the resume key
   includes them).
3. Run your shard into an empty directory outside the repository, with every thread variable set
   to 1, and send stdout outside `--output` (the run refuses a non-empty `--output`):

   ```bash
   O=$HOME/x159-shard-<i>
   OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
   VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
   nohup .venv/bin/python -u -m tests.canonical.ep_outcome_types.regenerate \
       --shard <i>/3 --output $O --jobs $(nproc --all) > $O.stdout.log 2>&1 &
   ```

   The output is under `$HOME`, so its checkpoints survive a machine restart. Shard 3 also fits
   the primary ((B), R = 2,400). Each worker uses well under 1 GB. If free RAM is below 1 GB ×
   jobs, lower `--jobs`.
4. **Keepalive.** Keep the session active for the whole run by polling in the foreground every
   few minutes (sleep, then check). Each check prints one short status line: whether the process
   is alive, the number of checkpoint files under `$O/checkpoints` out of the shard's total (the
   first progress line of `$O/run.log` names the shard's keys), and the last line of
   `$O/stdout.log`. Never print the whole tail, and never end your turn mid-run.
5. **Checkpoint pushes**, at least hourly and when the shard completes. From a second worktree,
   never from the running tree (the run key hashes it), push to
   `claude/x159-ep-outcome-types-run-ckpt-s<i>`:

   ```bash
   git worktree add --detach $HOME/x159-ckpt-<i> && cd $HOME/x159-ckpt-<i>
   git checkout --orphan claude/x159-ep-outcome-types-run-ckpt-s<i> && git rm -rfq --cached .
   tar czf x159-shard-<i>.tgz -C $HOME x159-shard-<i> && cp $HOME/x159-freeze-<i>.txt .
   git add -f x159-shard-<i>.tgz x159-freeze-<i>.txt
   git commit -m "X159 ep-outcome-types shard <i>/3 checkpoint" && git push -u origin HEAD
   ```

   For later pushes, re-pack the tarball and commit and push again. Post each push's commit to
   the X159 thread. If `git push` fails server-side ("commit_refs"), push through the REST git
   data API, as plans `guide/environment.md` describes.
6. **Relaunch.** After a stop or a restart, rerun step 3 with the same `--output` and no
   `--fresh`. A successor on a new machine first restores the latest tarball from its `-ckpt-s<i>`
   branch into `$HOME` (`tar xzf x159-shard-<i>.tgz -C $HOME`) and then relaunches. A shard writes
   nothing into `tests/canonical/`, but still check that `git status -s` is empty before you
   relaunch.
7. When `$O/shard.json` says `"complete": true`, make the final checkpoint push (step 5) and
   report to the X159 thread: the shard, its wall time, cores, any failed fits in the log, and
   the branch.

## The merge (shard 3's runner, after all three shards report)

1. Return to `claude/x159-ep-outcome-types-run` at the pinned commit, with `HEAD` equal to
   upstream and a clean tree. If origin has moved past the pinned commit, stop and report.
2. Fetch `claude/x159-ep-outcome-types-run-ckpt-s1` and `-s2`, and unpack each tarball into
   `$HOME`. Compare the three freeze files. If they differ, stop and report the difference.
3. Run, with the same thread variables:

   ```bash
   .venv/bin/python -m tests.canonical.ep_outcome_types.regenerate \
       --merge $HOME/x159-shard-1 $HOME/x159-shard-2 $HOME/x159-shard-3 \
       --output $HOME/x159-merged --jobs $(nproc --all) > $HOME/x159-merged.stdout.log 2>&1
   ```

   It fits nothing. It refuses on a commit, key, overlap, gap or incompleteness mismatch, and it
   warns if the shards' machines differ (report the warning).

## Outcomes

- **Pass.** The driver writes the artifacts and the manifest into
  `tests/canonical/ep_outcome_types/`. Commit only the files `git status` shows there, push to
  `claude/x159-ep-outcome-types-run`, and open no PR.
- **A gated red.** The driver still writes the artifacts and the manifest, then exits with the
  gate table. Commit the written files anyway, push, and report the table. Don't rerun, re-draw
  or change anything. The X159 thread reads every red. The red-cell reading in
  `tests/canonical/ep_outcome_types/regenerate.py` names what each red means.
- **A crash or refusal.** Report the message in full and change nothing.

Commit trailers: put no model name in any commit message.

## Report to the X159 thread

Report the merge commit, each shard's wall time and cores, the fits lost per cell, any machine
warning, and the gate table or "all gates pass". Keep the `-ckpt-s<i>` branches until the
registration PR merges.

## Scratch

Scratch: `$HOME/x159-shard-<i>`, `$HOME/x159-shard-<i>.stdout.log`, `$HOME/x159-ckpt-<i>`,
`$HOME/x159-freeze-<i>.txt`, and on the merging runner also `$HOME/x159-merged` and
`$HOME/x159-merged.stdout.log`, plus the driver's run scratch that the merge prints ("merging
… through <scratch>").

Last step: once the X159 thread confirms it has received the results, delete every Scratch
folder and file above and remove the worktree (`git worktree remove $HOME/x159-ckpt-<i>`).
