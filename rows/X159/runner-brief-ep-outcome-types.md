# Brief: declared run of `ep-outcome-types` (X159, groups (A) and (B)), three cloud shards

**Pinned commit: `f984d290c6186112b7909faf703f558b5224a764`** on
`claude/x159-ep-outcome-types-run` (esbraun/cleverly-tmle). The Opus design re-review of (A) and
(B) and its confirming review passed the code at this commit (plans
`rows/X159/review-ep-outcome-types-rev41.md`). The coordinator starts the three runners only
after the X159 thread clears this brief. **Cleared by the X159 thread, 2026-12-07 13:4xZ.** (C) is declared and not run (`NOT_RUN_READING` in
`tests/studies/ep_outcome_types.py`), so this brief has no (C) cells.

Kind: **declared run**, split across **three cloud runners**, one shard each. Run-only threads:
change no code, threshold, seed, test or artifact, and never rerun to change a result. Runner
model and effort follow Eric's project instructions for study runners.

**Variables.** A fresh shell keeps no variables, so every command block below begins with
`I=<i>; R=<repo root>; O=$HOME/x159-shard-$I;`. `<i>` is your shard (1, 2 or 3), and
`<repo root>` is your clone of esbraun/cleverly-tmle (for example `/home/user/cleverly-tmle`).
Write them out each time.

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

0. Confirm the run branch is at the pin. This must print `f984d290c6186112b7909faf703f558b5224a764`.
   If it prints nothing or another commit, stop and report to the X159 thread.

   ```bash
   I=<i>; R=<repo root>; O=$HOME/x159-shard-$I; cd $R
   git ls-remote origin claude/x159-ep-outcome-types-run
   ```

1. Check out the pin so that `HEAD` equals its upstream. The run guard refuses otherwise. Keep
   the tree clean, and don't pull while the shard runs. The two hashes this prints must both be
   the pin.

   ```bash
   I=<i>; R=<repo root>; O=$HOME/x159-shard-$I; cd $R
   git fetch origin claude/x159-ep-outcome-types-run
   git checkout -B claude/x159-ep-outcome-types-run --track origin/claude/x159-ep-outcome-types-run
   git rev-parse HEAD @{u}; git status -s
   ```

   If origin's branch moves past the pin later, stay on the pin: the merge refuses shards from
   different commits.
2. Install from the repository's committed lock, `uv.lock` at the pin. This gives every shard,
   every successor and the merge the same library versions, which the resume key and the merge
   read.

   ```bash
   I=<i>; R=<repo root>; O=$HOME/x159-shard-$I; cd $R
   uv sync --frozen --python 3.13 --extra dev
   { uv pip freeze --exclude-editable --python .venv/bin/python; .venv/bin/python -V; } > $HOME/x159-freeze-$I.txt
   ```

   Use `.venv/bin/python` for every command. Never run `uv lock`, `uv pip install -U` or a plain
   `pip install`. If `uv sync --frozen` fails, stop and report.
3. Run your shard into an empty directory outside the repository, with every thread variable set
   to 1. Stdout goes beside `--output`, never into it, and the pid goes to `$O.pid`.

   ```bash
   I=<i>; R=<repo root>; O=$HOME/x159-shard-$I; cd $R
   OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
   VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
   nohup .venv/bin/python -u -m tests.canonical.ep_outcome_types.regenerate \
       --shard $I/3 --output $O --jobs $(nproc --all) >> $O.stdout.log 2>&1 &
   echo $! > $O.pid
   ```

   The output is under `$HOME`, so its checkpoints survive a machine restart. Shard 3 also fits
   the primary ((B)'s TMLE, R = 2,400). A worker uses about 0.25 GB.
4. **Keepalive.** Keep the session active for the whole run, and never end your turn mid-run.
   Wait with a foreground `sleep 240` and then run the status command. Where a foreground `sleep`
   is blocked, use a Monitor whose command is the same status command inside
   `until ! kill -0 $(cat $O.pid) 2>/dev/null; do <status>; sleep 240; done` (with the variables
   set first). The status command prints one line:

   ```bash
   I=<i>; R=<repo root>; O=$HOME/x159-shard-$I
   echo "$(kill -0 $(cat $O.pid) 2>/dev/null && echo alive || echo DEAD)" \
     "ckpt=$(find $O/checkpoints -type f 2>/dev/null | wc -l)" \
     "keys=$(python3 -c "import json;print(json.load(open('$O/shard.json'))['keys'])" 2>/dev/null)" \
     "last=$(tail -n1 $O.stdout.log)"
   ```

   Never print the whole log. If it prints `DEAD` before `$O/shard.json` says
   `"complete": true`, relaunch (step 6).
5. **Checkpoint pushes**, at least hourly and when the shard completes, to
   `claude/x159-ep-outcome-types-run-ckpt-s<i>`. Push from a second worktree, never from the
   running tree, whose hash the run key reads. Post each push's commit to the X159 thread.

   The first push:

   ```bash
   I=<i>; R=<repo root>; O=$HOME/x159-shard-$I; cd $R
   git worktree add --detach $HOME/x159-ckpt-$I && cd $HOME/x159-ckpt-$I
   git checkout --orphan claude/x159-ep-outcome-types-run-ckpt-s$I && git rm -rfq --cached .
   tar czf x159-shard-$I.tgz --exclude='*.tmp' --warning=no-file-changed -C $HOME x159-shard-$I
   cp $HOME/x159-freeze-$I.txt .
   git add -f x159-shard-$I.tgz x159-freeze-$I.txt
   git commit -qm "X159 ep-outcome-types shard $I/3 checkpoint" && git push -u origin HEAD
   git rev-parse HEAD; cd $R
   ```

   Every later push:

   ```bash
   I=<i>; R=<repo root>; O=$HOME/x159-shard-$I; cd $HOME/x159-ckpt-$I
   tar czf x159-shard-$I.tgz --exclude='*.tmp' --warning=no-file-changed -C $HOME x159-shard-$I
   git add -f x159-shard-$I.tgz
   git commit -qm "X159 ep-outcome-types shard $I/3 checkpoint" && git push origin HEAD
   git rev-parse HEAD; cd $R
   ```

   A successor whose checkpoint branch already exists sets up its worktree from it, not with
   `--orphan`, and then uses the later-push commands:

   ```bash
   I=<i>; R=<repo root>; O=$HOME/x159-shard-$I; cd $R
   git fetch origin claude/x159-ep-outcome-types-run-ckpt-s$I
   git worktree add --detach $HOME/x159-ckpt-$I FETCH_HEAD && cd $HOME/x159-ckpt-$I
   git checkout -B claude/x159-ep-outcome-types-run-ckpt-s$I
   git branch --set-upstream-to origin/claude/x159-ep-outcome-types-run-ckpt-s$I; cd $R
   ```

   **Push fallback.** If `git push` fails server-side ("commit_refs"), push through the REST git
   data API instead. Create a blob of each file
   (`gh api repos/esbraun/cleverly-tmle/git/blobs -f encoding=base64 -f content="$(base64 -w0 <file>)"`),
   then a tree with those blobs (`git/trees`, with `base_tree` set to the branch's last commit
   if it has one), then a commit on that tree (`git/commits`, with the last commit as its
   parent). Then move the branch with
   `gh api -X PATCH repos/esbraun/cleverly-tmle/git/refs/heads/claude/x159-ep-outcome-types-run-ckpt-s<i> -f sha=<commit>`,
   or create it with `POST git/refs` the first time. Report the commit as usual.
6. **Relaunch.** After a stop or a restart, rerun step 3 unchanged: same `--output`, no
   `--fresh`, and the log appends. A successor on a new machine does steps 0 to 2, then restores
   the latest checkpoint and checks its freeze before step 3. The `diff` must print nothing. If
   it prints anything, stop and report.

   ```bash
   I=<i>; R=<repo root>; O=$HOME/x159-shard-$I; cd $R
   git fetch origin claude/x159-ep-outcome-types-run-ckpt-s$I
   git show FETCH_HEAD:x159-shard-$I.tgz > $HOME/x159-shard-$I.tgz
   git show FETCH_HEAD:x159-freeze-$I.txt > $HOME/x159-freeze-$I.prev.txt
   diff $HOME/x159-freeze-$I.prev.txt $HOME/x159-freeze-$I.txt
   tar xzf $HOME/x159-shard-$I.tgz -C $HOME
   git status -s
   ```

   `git status -s` must print nothing. A shard writes nothing into `tests/canonical/`.
7. When `$O/shard.json` says `"complete": true`, make the final checkpoint push (step 5). Then
   report to the X159 thread: the shard, its wall time, cores, any failed fits in the log, and
   the branch.

## The merge (shard 3's runner, after all three shards report)

1. In shard 3's environment, with `I=3; R=<repo root>; cd $R`, check that
   `git rev-parse HEAD @{u}` prints the pin twice and `git status -s` prints nothing. If origin
   has moved past the pin, stop and report.
2. Restore shards 1 and 2 and compare the three freeze files:

   ```bash
   R=<repo root>; cd $R
   for s in 1 2; do
     git fetch origin claude/x159-ep-outcome-types-run-ckpt-s$s
     git show FETCH_HEAD:x159-shard-$s.tgz > $HOME/x159-shard-$s.tgz
     git show FETCH_HEAD:x159-freeze-$s.txt > $HOME/x159-freeze-$s.txt
     tar xzf $HOME/x159-shard-$s.tgz -C $HOME
   done
   diff $HOME/x159-freeze-1.txt $HOME/x159-freeze-3.txt && diff $HOME/x159-freeze-2.txt $HOME/x159-freeze-3.txt
   ```

   If either `diff` prints anything, stop and report the difference. Check each
   `$HOME/x159-shard-<s>/shard.json` says `"complete": true`.
3. Run:

   ```bash
   R=<repo root>; cd $R
   OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
   VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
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
  `tests/canonical/ep_outcome_types/regenerate.py` names what each red means. A red primary
  coverage or SE-ratio row (the projection TMLE's `cate_projection[...]` rows) is a finding
  against the TMLE on this law. It moves no EP verdict. The pilot recorded no TMLE intervals,
  so the design's whole-study number holds only the primary's bias rows.
- **A crash or refusal.** Report the message in full and change nothing.

Commit trailers: put no model name in any commit message.

## Report to the X159 thread

Report the merge commit, each shard's wall time and cores, the fits lost per cell, any machine
warning, and the gate table or "all gates pass". Keep the `-ckpt-s<i>` branches until the
registration PR merges.

## Scratch

Scratch: `$HOME/x159-shard-<i>`, `$HOME/x159-shard-<i>.stdout.log`, `$HOME/x159-ckpt-<i>`,
`$HOME/x159-shard-<i>.pid`, `$HOME/x159-freeze-<i>.txt` (and the restored `.tgz` and `.prev.txt` files), and on the merging runner also `$HOME/x159-merged` and
`$HOME/x159-merged.stdout.log`, plus the driver's run scratch that the merge prints ("merging
… through <scratch>").

Last step: once the X159 thread confirms it has received the results, delete every Scratch
folder and file above and remove the worktree (`git worktree remove $HOME/x159-ckpt-<i>`).
