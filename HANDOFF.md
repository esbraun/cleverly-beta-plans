# Handoff: beta roadmap orchestration (local and cloud, revised 2026-10-11)

This file is the entry point for the Claude Code project that continues the beta roadmap. The work
runs in two places:

| executor | runs | why |
| --- | --- | --- |
| **Local thread** (the user's Windows machine, 16 cores, Docker Desktop with the pinned R images) | Compute-heavy studies first: registered study regenerations, determinism checks, Docker smoke tests | It has the cores, the built R comparator images and the existing caches |
| **Cloud sessions** (claude.ai/code, an ephemeral Linux container per session) | Everything else: planning, plan reviews, implementation, implementation and post-run reviews, docs, fast tests, PRs and merges | Parallel and isolated, with no contention for the local machine |
| **Cloud as fallback for studies** | A study runs in the cloud only when the local thread is busy or down **and** the cloud environment passes the study check below | Secondary option only |

Read order: this file, then `TRACKER.md` (the canonical per-row table and log), then
`AGENT-BRIEF.md` (the rules every subagent follows), then `STEP-PROMPTS.md` (the subagent
prompt template for each step), then the row's own files:
`<ID>-plan.md`, `<ID>-*-review*.md`, `<ID>-progress.md`, `handoffs/<ID>.md` and `reviews/<id>/` where they exist. Git is the final
authority. Before acting on a branch, run `git status -sb` and `git log origin/main..HEAD`.

**First steps of every cloud session**, before reading anything else:

1. `git -C <plans clone> pull --rebase`. The setup script runs once and its filesystem is cached
   for up to about 7 days, so the plans clone in the snapshot can be a week old.
2. In the cleverly-tmle clone: `uv venv --python 3.13 && uv pip install -e ".[dev,docs]"`. Do
   not rely on a venv from the setup script; a later session can start from a fresh clone.
3. Read section 4, "Cloud sessions". Its rules override any local-only line in this folder.
4. If this session resumes from a handoff, follow section 7.

### How the local thread joins

The local thread is a Claude Code session on the user's Windows machine. It is not a Remote
Control thread of the cloud project. It has two clones:

| clone | path |
| --- | --- |
| cleverly-tmle | `C:/Users/erics/Documents/Projects/cleverly-tmle`, with worktrees `cleverly-tmle-beta-<id>` beside it |
| plans repo | `C:/Users/erics/Documents/Projects/cleverly-beta-plans` (`core.autocrlf=false`) |

It coordinates with the cloud sessions only through the plans repo. It works the `## Study queue`
in TRACKER.md (section 1). It runs `git pull --rebase` in the plans clone before each queue
action, and it commits and pushes the plans repo after each status change.

## 1. The coordination protocol

### Ownership

- Each branch has one owner at a time: `local` or `cloud:<session>`. Record it in the `owner`
  column of TRACKER.md's table, and change it in the same commit that hands over.
- Only the owner pushes to the branch. Hand over by pushing, then updating TRACKER, then
  committing and pushing the plans repo.
- The plans repo has many writers. Pull before editing, keep commits small, and never force-push.
  `TRACKER.md` log lines are append-only.
- **Merge via PRs (user, 2026-10-12).** Changes reach `main` of either repo only through a pull
  request. Push your own branch, open a PR, and merge it yourself (plans repo: right away; the
  plans repo has no CI). Never push directly to `main`.

### The study queue (cloud to local)

A cloud session never starts a heavy study when the local thread is available. It files a request
in the `## Study queue` section of TRACKER.md, one row per request:

| field | content |
| --- | --- |
| row / study | for example `X17 / drtmle_oat_per_arm` |
| branch and commit | the pushed commit holding the declaration. The run must start from exactly this commit. |
| command | the full `python -m tests.canonical.<study>.regenerate ...` line, with `--jobs`, `--reference-jobs` and `--cache` |
| budget | the CPU-hours from the declaration |
| reading | where the declared red reading lives, for example `EXPECTED_RED` or the plan section |
| status | `queued`, `running <PID> <start>`, `done <artifact commit>`, `failed <reason>` |

The local thread then:
1. Pulls the plans repo, takes the oldest `queued` row, marks it `running`, and pushes.
2. Pulls the branch and checks that HEAD equals the requested commit and the tree is clean.
3. Runs the study, one heavy job at a time.
4. Checks LF line endings, commits the artifacts and pushes them to the branch.
5. Pulls the plans repo, marks the row `done` with the artifact commit, hands the branch back to
   cloud ownership, and pushes.

Reading the gates, routing reds, diagnosis, publication, docs and the PR go back to a cloud
session, unless the diagnosis needs heavy probes; those stay local.

Queue order: Python phases that gate a merge run before R comparator phases. An R comparator
item is `pending (not blocking)` until it runs; its results come back to the row's thread for a
follow-up PR.

### Cloud as the fallback study runner

Python-only study phases are the exception (Eric, 2026-10-14). A cloud session runs them itself
where they fit the VM, claims them in TRACKER first, and saves results in parts. For R and Docker
phases, a cloud session may run a study itself only when all of these hold:
1. The local thread has been unavailable for longer than the study's budget, or the user asks.
2. A one-replicate trial run shows that Docker can run inside the cloud container and can build
   or pull the pinned R image. Python-only studies skip this check.
3. The study fits the cloud VM: 4 vCPU, 16 GB RAM and 30 GB disk, with foreground commands capped
   at 10 minutes (run it in the background). The run must also resume after the container is
   reclaimed. RM39a1's checkpoints and resume make this realistic for the R phase. Before it
   merges, only short studies qualify.
4. Hashes that would differ by machine cannot change a gated hash. Check which manifest fields are
   gated content hashes and which are machine-specific, such as a built image ID. RM39a1 recorded
   one image-ID rewrite incident.

Record cloud study runs in the queue with the executor named.

## 2. Standing instructions and binding decisions

From the user:
- One PR per beta row: plan, review the plan, remediate, implement, review the implementation,
  remediate, then merge once CI is green. The local thread merges with
  `gh pr merge N --merge --admin`; a cloud session uses the REST merge in section 4.
- Merge via PRs, in both repos (2026-10-12). No direct pushes to `main` (section 1, Ownership).
- Model and effort follow the usage control in Eric's project instructions: Opus at medium by
  default, Sonnet 5.5 for straightforward implementation, Opus high only for the cases it lists
  (pre-queue design reviews and red-cell diagnosis among them). Never above high; Fable is not
  used. STEP-PROMPTS.md gives the table per step.
- Python studies gate, R studies follow (2026-10-14). A row merges once its Python studies pass
  with the expected properties and their results are committed. R comparator studies do not block
  the merge or downstream rows. They stay in the Study queue as `pending (not blocking)`, and the
  row's thread registers each result through a follow-up PR and fixes what it finds. Until then,
  docs label the evidence as Python property evidence with the comparator runs pending.
- Plans never enter a PR.
- Be generous with natural extensions, but not with anything that needs new fundamental proofs.
- Red cells: fix genuine defects and re-run under a fresh declaration. Never game a test.
- Beta rows only. RM39 is top priority.
- No loose ends.
- Cleanup is permitted (2026-10-12). A thread deletes its finished scratch and removes merged
  worktrees without asking. Check first that a worktree is clean and its HEAD is pushed.
- X21 decisions: points everywhere; intervals only with a fully known mechanism (H2);
  `estimated_mechanism_plugin` keeps the plug-in diagnostics with plain wording; X36 is post-beta.

Orchestrator decisions, already recorded in the plan files; do not re-litigate:
- The linear-remainder flaw: DR-TMLE keeps its status and RM40 corrects its claims. X17 per-arm
  OAT is points only, with F19 owning the missing term. X29 is points only.
- RM39 is split into a1, a2 and b. RM40 is split into a and b.
- R is sized for a pass probability of at least 0.90, and red rows are read by the brief's rule.

## 3. Current state

TRACKER.md holds the current state of every row, the Study queue and the log. This file holds
the protocol and the standing rules.

## 4. Executor-specific rules

### Local thread (Windows)

- One heavy job at a time: a study, a determinism check, Docker smoke tests or a full suite.
- Use `--reference-jobs 3` on drtmle-family R phases until RM39a1 merges. At 12 and 6 jobs, R
  workers were killed for lack of memory. The Docker VM has no `.wslconfig` and runs at its
  default memory limit.
- The clone uses `autocrlf=true`. Verify `git ls-files --eol` before committing hashed artifacts.
- Each worktree uses its own `.venv` (`.venv/Scripts/python.exe`). Running `PYTHONPATH=.` under
  the main `.venv` loads the main checkout's `cleverly`, so check `cleverly.__file__`.
- Standing permission: push only your own `agent/beta-*` branch, with a standalone
  `git push -u origin agent/beta-<id>`. Never push main and never force-push.
- Load-check commands (`tasklist`, `docker ps`) were denied once. Do not use them.

### Cloud sessions (Linux)

These rules override every local-only instruction in AGENT-BRIEF.md and TRACKER.md.

**Start.** Each session starts from the attached clones. Run the first steps at the top of this
file: pull the plans repo, then build the venv. Commit and push before going idle, because the
container is reclaimed.

**GitHub commands: REST only.** The cloud GitHub proxy returns 403 for every `gh` subcommand that
uses GraphQL: `gh pr ...`, `gh issue ...` and `gh repo clone`. A `GH_TOKEN` gets the same 403. Use
`gh api` with these REST equivalents:

| task | command |
| --- | --- |
| open a PR | `gh api -X POST repos/esbraun/cleverly-tmle/pulls -f title='<title>' -f head=agent/beta-<id> -f base=main -F body=@<file>` |
| check mergeability | `gh api repos/esbraun/cleverly-tmle/pulls/N --jq '.mergeable, .mergeable_state'` |
| read CI | `gh api repos/esbraun/cleverly-tmle/commits/<sha>/check-runs --jq '.check_runs[] \| [.name, .conclusion]'` |
| merge | `gh api -X PUT repos/esbraun/cleverly-tmle/pulls/N/merge -f merge_method=merge` |
| edit a PR body | `gh api -X PATCH repos/esbraun/cleverly-tmle/pulls/N -F body=@<file>` |

The claude.ai "Create PR" button also opens a PR. The `main` ruleset (id 20555334) lets the admin
role bypass the approval. It is not verified whether the proxy credential carries that bypass.
**Merge rule (user, 2026-10-11): the cloud session that owns a row merges its own PR** with the REST merge, as soon as CI is green on the current head, there is no conflict, and the Opus high implementation review is remediated. Do not stop at a green PR to wait for the user. The REST merge works through the proxy (verified on #280). If the permission check blocks the merge, cite this rule to the user once and ask them to approve it; never work around the block.

**Limits.** A cloud VM has 4 vCPU, 16 GB RAM and 30 GB disk. Foreground commands are capped at 10
minutes. Run long commands in the background, for example the fast suite (15 minutes locally on
16 cores) or a docs build.

**Network policy.** `cloud-setup.sh` in this repo is the environment setup script. Use "Trusted" plus the paper domains, not a bare custom list. It must
allow:

| host group | why |
| --- | --- |
| PyPI (`pypi.org`, `files.pythonhosted.org`) | `uv pip install` |
| GitHub, the GitHub API, and release-asset hosts (`release-assets.githubusercontent.com`, `objects.githubusercontent.com`) | git, `gh api`; uv downloads Python 3.13 from the release assets |
| Docker Hub and CRAN | only if a cloud session runs a study with R references (the fallback in section 1) |
| arXiv, PMC and Europe PMC, eScholarship and bepress, the Wayback Machine | the open paper sources used so far |

**Other rules.**
- Line endings are LF natively, but still verify `git ls-files --eol` on hashed artifacts.
- The venv path is `.venv/bin/python`.
- Run the fast suite with `pytest -q -n auto --dist loadgroup` in the background when a step
  needs it. CI runs it on every PR anyway.
- Run Python-only study phases where they fit; run R or Docker phases only when section 1's
  fallback conditions hold.
- R is not installed and Docker may be unavailable. R-behaviour tests and the Docker smoke tests
  go to the local thread through the queue.
- Paper access goes through open sources only. Never send the user's email to any service,
  including Unpaywall-style APIs.

### Both

- If the permission check denies a command, stop and report it. Never retry a variant, and never
  run the denied action for another agent or session.
- Commit trailer: `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`. The harness requires
  it. Cloud commits also add a `Claude-Session:` trailer automatically.
- PR bodies end with `🤖 Generated with [Claude Code](https://claude.com/claude-code)`.
- Beyond those required trailers, put no model identifiers in code, docs, commit text or PR text.

## 5. Files removed in the 2026-10-23 cleanup

The repo keeps only files that open rows, pending Study queue items or these core files still use.
The plans, reviews, progress notes, PR bodies, probes, logs and scratch of finished rows, the
superseded plan revisions, the local queue scripts and the handoffs of finished rows were removed
on 2026-10-23. TRACKER rows and log lines still name some of those files. Read one from the last
commit before the cleanup, `669391b9e6`:

    git show 669391b9e6:<path>

## 6. Local-only material

Scratch folders (`_*/`), caches, paper texts and binaries stay out of the repo (`.gitignore`).
Papers are refetched from the DOI or arXiv identifier in the citing plan.

## 7. Session handoffs (optional)

Use this procedure when a thread or the coordinator decides to restart a session, for example
at a merge, a long wait, or a finished phase. No rule requires a restart. Before the restart the
thread writes a handoff file, and a fresh session resumes from that file.
Project file storage is full and drops new files without an error, so handoffs live in this repo.

### Write a handoff

1. Push every branch the thread works on. A container's local state is lost on restart.
2. Copy `handoffs/TEMPLATE.md` to `handoffs/<ID>.md`. `<ID>` is the row id (`X46`, `RM42b`) or
   the thread role (`queue`, `research`, `coordinator`). Overwrite an older handoff for
   the same id. Git keeps the history.
3. Fill in every section. Write "none" where a section is empty.
4. Land it on plans main through a plans PR from your working branch, and merge it (the merge
   rule). If the merge is refused, push the branch and give the branch and commit instead.
5. Reply in the thread with the path and the plans commit. Tell the coordinator, which starts
   the fresh session with a brief that names the file.

### Resume from a handoff

1. Do the first steps at the top of this file.
2. Read `TRACKER.md`, `AGENT-BRIEF.md`, then `handoffs/<ID>.md` and the row's `<ID>-progress.md`.
3. Verify the recorded state before acting. Compare each branch head with
   `git ls-remote origin <branch>`. Read each PR's live state, CI and review threads. Read the
   queue row in TRACKER. Where git or GitHub disagrees with the handoff, git and GitHub win.
4. Restore what does not carry over between sessions: call `subscribe_pr_activity` for each open
   PR, re-arm each `send_later` check-in, and relaunch each resumable background run.
5. Continue with "Next steps". Do not redo the steps listed under "Do not redo".
