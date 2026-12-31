# Environment

Setup, limits and known traps of the places the work runs. A line here states a fact or a rule
with its reason; the incident that taught it is in git history.

## Google study VMs

Use the [placement rule](studies.md#where-a-study-runs) and [VM guide](study-vm.md).
The following cloud session limits and preinstalled paths apply to hosted agent sessions.

## Cloud sessions

- **Start.** Pull the plans repo (`git -C <plans clone> pull --rebase`); the container snapshot
  can be a week old. In the cleverly-tmle clone build a venv:
  `uv venv --python 3.13 && uv pip install -e ".[dev,docs]" "scikit-learn<1.10"`, then use
  `.venv/bin/python`. Install with `uv sync --locked` before trusting a local test failure: a
  newer pandas changes the last digit of seven published tables.
- **scikit-learn 1.10.** Commits before the 1.10 port have no upper bound on scikit-learn, and
  1.10 removed `LogisticRegression(penalty=...)` and changed newton-cg's stopping point, so a
  fresh unlocked venv at such a commit refits differently or crashes. Every runner venv built
  with `pip install -e` or `uv pip install -e` adds `"scikit-learn<1.10"` and then checks it:
  `.venv/bin/python -c "import sklearn,sys; v=tuple(map(int,sklearn.__version__.split('.')[:2])); sys.exit(0 if v<(1,10) else 'STOP: scikit-learn>=1.10')"`.
  `uv sync --locked` and `uv sync --extra dev` read `uv.lock` (1.9.1) and need no change. A
  study's RUN pin stays as declared; this bound only reproduces the environment it ran in.
- **Layout.** Both repos are cloned under `/home/user`. The session starts there, above both
  clones, so project hooks come from `/home/user/.claude/settings.json`, which the environment's
  setup script writes.
- **GitHub.** The built-in GitHub MCP tools are retired (2026-11-30), apart from
  `subscribe_pr_activity` to watch a PR. Use `gh api` REST for everything else: open a PR with
  `gh api -X POST repos/<owner>/<repo>/pulls -f title=... -f head=<branch> -f base=main -F
  body=@<file>`, merge with `gh api -X PUT repos/<owner>/<repo>/pulls/<n>/merge -f
  merge_method=merge -f sha=<head>` (a plans PR only with `python tools/merge_pr.py <n>`), read checks with `gh api
  repos/<owner>/<repo>/commits/<sha>/check-runs`, and job logs with `gh api
  repos/<owner>/<repo>/actions/jobs/<id>/logs`. GraphQL and the `gh pr` and `gh issue` porcelain
  are refused. Page with `per_page=100&page=N`, because `--paginate` can stop after one page.
  Cloud sessions cannot push tags, create releases, change rulesets or delete remote branches (403);
  the repos delete merged branches automatically, and the local thread does the rest. For a
  release, get Eric's OK for the exact commit while the gate runs go: the local session won't tag or
  publish on an approval that another session quotes. When a push fails server-side
  ("commit_refs"), push the files through the REST git data API: `git/blobs`, then `git/trees`,
  then `git/commits`, then `-X PATCH git/refs/heads/<branch>`.
- **Limits.** About 4 cores and 16 GB. A foreground command stops at the timeout you give it, at
  most 60 minutes (`BASH_MAX_TIMEOUT_MS` on Eric's Claude environment; other environments may
  allow less). The full test suite would take about 6 hours, so CI runs it
  ([rules](rules.md#tests-and-dependencies)). A container restarts after its session sits idle; see the keepalive rule in
  [studies](studies.md#runner-briefs).
- **Network.** Journals and PMC are blocked. arXiv is reachable on some days and not others, so
  try it first; when it or a journal is blocked, first-hand reads go to the local thread. R package
  downloads are blocked.
- **Plans clone.** The full history of every plans branch is about 8 GB of study records. Fetch
  one branch by name, clone with `--filter=blob:none`, and read a study branch with `git show` or
  `git archive <branch> <path>` rather than checking it out. When a pull of the preinstalled
  clone hangs, make a [lean clone](#checkouts-and-disk-space) beside it, which takes seconds.
- **Docker** works: start `dockerd` by hand with `--registry-mirror https://mirror.gcr.io`, and
  build with `--secret pip_cert=/root/.ccr/ca-bundle.crt`.
- **Project files.** `/mnt/project-files` holds at most 50,000 files and silently drops new files
  once full. Keep handoffs and shared notes in this repo. Copy only finished deliverables there,
  never checkpoints or other scratch ([scratch and caches](studies.md#scratch-and-caches)).
- **Blocked installs.** Tools that rewrite commands or model traffic to save tokens (rtk,
  headroom) were assessed on 2026-11-28 and are not used: they miss most of the context here, and
  their lossy filtering can hide what a review needs.
- Never `pkill -f` a pattern that also matches your own command line.

## Checkouts and disk space

These rules hold on every machine that outlives a session, for every agent and tool. Full
checkouts and second clones filled the local disk in 2026-12: a full cleverly-tmle checkout is
3.9 GB and a full clone's history 8 to 14 GB, against 0.4 GB and 0.25 GB for lean ones.

- **One clone of each repo per machine**, lean and blobless. A study, an audit, a queue or a probe
  gets a worktree of it, never a clone of its own. The one exception is a
  [throwaway clone](#throwaway-clones-for-bulk-data). To make the clone (Git Bash on Windows):

  ```bash
  git clone --filter=blob:none --no-checkout <repo url> <folder> && cd <folder>
  lean=$(git show origin/main:./.lean-checkout) &&
    printf '%s\n' "$lean" | git sparse-checkout set --no-cone --stdin
  git checkout main
  ```

  Keep the `./` (Git Bash rewrites the name without it) and the `&&`: patterns read from a failed
  `git show` would empty the checkout, and git reports that as clean.

- **A worktree is lean by itself.** `git worktree add` copies the patterns of the checkout it runs
  in, so worktrees that Claude Code or Codex make on their own are lean too. If one is not,
  run `git fetch origin main` and the `lean=...` command in its top folder. That shrinks the files,
  not a full clone's `.git`; only a new clone in its place does.
- **Bring back the data a step reads**, in that worktree only:
  `git sparse-checkout add 'tests/canonical/<study>/**'` in cleverly-tmle, `'rows/<ID>/**'` here.
  Keep the quotes and the `/**`. A brief for a study run or an evidence review names these lines
  for its study and for each other study it reads. The cleverly-tmle driver refuses a study whose
  data is partly absent. Its other tests do not all refuse, so a pass of an artifact test in a
  lean checkout is not evidence; CI's full checkout is.
- **Adding row data.** Here `git add` skips `.gz`, `.parquet` and `.npz` files silently, because
  `.gitignore` drops them: use `git add -f --sparse <path>`. In cleverly-tmle it exits 1 on a new
  file that the patterns leave out and stages the rest: bring the study back, then add again. In
  both, read `git status --ignored` before you commit results.
- **Reading old data.** The clone delays a download, it does not avoid it: a command that needs a
  file's content or size fetches the file, and `.git` keeps it for good. `git gc` does not remove
  it. `git show <commit>:<path>` fetches one file. Never run `git ls-tree -l`, `git grep` over an
  old commit, or `git log -p` or `git diff` across study data without a path. For names and hashes
  use `git ls-tree -r` without `-l`: two files with one hash are the same file.
- **Remove the worktree when its branch merges or its job ends**: check that `git status
  --ignored` shows only tool caches and that its HEAD is pushed, then `git worktree remove <path>`.
  That command deletes ignored files without a warning, uncommitted `.gz` results included.
- **No caches or scratch inside a clone.** They go to a folder that a `Scratch:` line names
  ([scratch and caches](studies.md#scratch-and-caches)), or the weekly sweep cannot clear them.
- **Environments.** A copied environment costs 0.7 to 2 GB, and one per run filled the local disk in
  2026-12. So builds, targeted tests and reviews on one machine share an environment that holds the
  locked dependencies and tools of cleverly-tmle's main, but not `cleverly` itself. Build it from a
  checkout of main with `uv sync --locked --extra dev --no-install-project --link-mode copy` and
  `UV_PROJECT_ENVIRONMENT` set to the shared folder.
  - Each run sets `PYTHONPATH` to the `src` and top folders of its own worktree (separated by `;` on
    Windows) and `PYTHONDONTWRITEBYTECODE=1`, and checks `cleverly.__file__` before it trusts a
    result: a `PYTHONPATH` left from another worktree imports that one's code.
  - Never install into it or change it. When main's dependencies change, make a new one beside it,
    and delete the old one when no run uses it.
  - Tests that need `cleverly` installed fail in it, among them some in `test_package_metadata.py`,
    `test_plotting_diagnostics.py` and `test_refute_checkpoint.py`. Rerun such a failure in the
    worktree's own `.venv` or let CI decide. Leave the full suite to those two as well.
- **A worktree's own `.venv`** is for a run that changes dependencies, and for a study run, which
  needs `cleverly` installed at its commit. Make it with `uv` on the same drive as the uv cache and
  delete it when the run ends. `uv` then hard-links the files, which costs about 0.1 GB, but a run
  that writes into linked packages changes them for every environment. If a run may do that, use
  `--link-mode copy`.

### Throwaway clones for bulk data

Every worktree of a clone shares its `.git`, so bulk data that passes through one worktree stays
after the worktree is gone. By 2026-12-28, six days after they were made, the two lean clones on
the local machine held 5.0 and 5.5 GB in `.git`: pushed study results in one, downloaded row data
in the other. So on a machine that outlives a session, use a throwaway clone when a job

- commits more than about 100 MB of results or checkpoints in all, or
- reads the row data of many files or old commits, such as a check of a run branch against main.

This is the one exception to the single-clone rule in cleverly-tmle's `CLAUDE.md`. Make it with the
lean clone commands above and bring back only the data the job uses. Name its folder on the job's
`Scratch:` line ([scratch and caches](studies.md#scratch-and-caches)). Never put it under
`cleverly/runs`, where the weekly sweep deletes idle folders without a git check. On the local
machine put it directly in `~/x151-regen`, where the sweep lists it. Commit and push
from it, and make the job's checkpoint worktree from it too. A small job keeps using a worktree of
the lean clone.

**Before you delete any clone**, this one or an old one, check in every tree that `git worktree
list` shows:

- `git status --ignored` shows only tool caches. Uncommitted `.gz` results show up only there.
- HEAD, detached or not, is on GitHub.

Then check in the clone that `git stash list` is empty and that every local branch is on GitHub.
Check too that no other clone borrows its objects: a clone made with `--shared` or `--reference` names
the lender in `.git/objects/info/alternates`, and breaks when the lender goes. Read that file in every
other clone on the machine. To make a borrower stand alone, run `git repack -a -d` in it. Only if
that succeeds, move the file aside and run `git fsck --connectivity-only`. If either fails, put the
file back and keep the lender. If the lender is a lean clone, first point the borrower's `origin` at
GitHub and set `remote.origin.promisor` to `true` and `remote.origin.partialclonefilter` to
`blob:none`.
Remove the linked worktrees first, then the clone. A throwaway clone goes when the run is
registered, or when the check has reported.

If a lean clone's `.git` has grown past about 2 GB, only a new clone in its place shrinks it.
Replace it when no process or open job uses it or its worktrees, and it passes the same checks.

## The local machine

The local Windows machine (eudaimonia) has 16 cores, 34 GB and a 24 GB Docker VM. Its threads run
through Remote Control. The clones are `C:/Users/erics/Documents/Projects/cleverly-tmle` and
`C:/Users/erics/Documents/Projects/cleverly-beta-plans`.

- Claude's auto mode there refuses some steps, PowerShell launches among them, and an approval
  relayed from a cloud session does not count. It reads plain-English rules under `autoMode.allow`
  in the user's Claude settings, not `permissions.allow`. Give Eric the exact command, or the
  sentence to add, and start a fresh session after he saves it.
- One heavy job at a time: a study, a determinism check, Docker smoke tests or a full suite.
- The clone uses `autocrlf=true`. Verify `git ls-files --eol` before committing hashed artifacts.
- An environment with `cleverly` installed (`.venv/Scripts/python.exe`) can import the checkout it
  was made for, not the one you are in. Check `cleverly.__file__`.
- `/tmp` in Windows Python and in Git Bash are different directories.
- The Bash tool collapses `\` inside a heredoc, even with a quoted delimiter. Write generated code
  with backslashes using the Write tool.
- Never use bare `git stash`.
- The plans hooks reach a local session only when it starts in the plans clone (its
  `.claude/settings.json`). To get them in a session that starts in the cleverly-tmle checkout,
  copy the `hooks` block of `cloud-setup.sh` into that checkout's `.claude/settings.local.json`
  with the local plans path.
- Probes beside a running study stay under n = 8,000 and 4 GB: the binned-density design costs
  about n × bins² × 8 bytes.

## Traps on every machine

- **Line endings.** Hashed artifacts must be LF. `.gitattributes` and the evidence `write_csv` and
  `write_lines` keep them so; a CRLF hash passes on Windows and fails on Linux CI.
- **Floats.** CI runs Linux on Python 3.11, 3.12 and 3.13 (a PR runs 3.11 and 3.13; 3.12 runs in
  the daily full run on main). Pin with `rtol` (1e-12), never
  `float.hex()` or exact equality. Read committed CSVs with
  `pd.read_csv(path, float_precision="round_trip")`.
- **Python versions.** Stdlib errors differ (`dataclasses.replace` raises `ValueError` before 3.13,
  `TypeError` from 3.13). Before 3.12 a runtime-checkable Protocol `isinstance` calls `hasattr` on
  each member, so a member whose read raises anything but `AttributeError` breaks it on 3.11.
- **Exit codes.** Never pipe a run into `tail` or `head`; the pipe reports the last command's
  status and hides a traceback. Redirect to a file and check `$?`.
- **Notebooks.** Execute them with `python scripts/execute_notebook.py <path>`; `jupyter
  nbconvert` exits 0 without running anything. The notebook gate hashes only code cells, so stale
  outputs pass CI; re-execute every notebook whose code or library behaviour changed. Run them
  from a `uv.lock` environment: scikit-learn 1.10 prints a `C` FutureWarning into the notebooks
  that pass `C=`. A page that refits for long needs a larger `--timeout` than the default 900 s
  (cleverly-tmle `docs/development/example-notebooks.md`).
- **Hashed reference files.** `manifest.json` hashes each study's `Dockerfile` and `run_*.R`. An
  edit keeps LF bytes and rewrites the manifest by rerunning the study's `regenerate`
  (`--skip-r --skip-properties` is enough). Verify the digest against the staged blob
  (`git cat-file -p :<path>`).
- **Roadmap anchors.** A `####` heading in `docs/roadmap.md` gets no MyST anchor
  (`myst_heading_anchors = 3`); a link to it needs an explicit `(label)=` above it.
- **Failing tests.** Check whether main fails the same way (its latest CI run) before blaming a
  diff.
- **Source mutations.** Before mutating source to prove a witness, copy the file outside the repo
  with its sha256, then restore it and verify. Never run two mutation-probing agents in one tree.
- **Parallel agents.** Serialize agents that share a fact (an order, a count, a name or an exact
  string), even when they edit different files. A `Plan` subagent cannot write files; save its
  plan yourself.
- **Cores.** Use all cores for long work, but never two parallel layers on the same cores (nested
  pools, or a Python phase beside a container phase). Use `tests/parallel.py:available_cores()`.
- **Stacked branches.** Deleting a merged base branch closes the next PR, so retarget it to main
  first; retargeting does not run CI.
