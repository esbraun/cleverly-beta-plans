# Handoff: beta roadmap orchestration (local and cloud, revised 2026-10-11)

This file is the entry point for the Claude Code project that continues the beta roadmap. The work
runs in two places:

| executor | runs | why |
| --- | --- | --- |
| **Local thread** (the user's Windows machine, 16 cores, Docker Desktop with the pinned R images) | Compute-heavy studies first: registered study regenerations, determinism checks, Docker smoke tests | It has the cores, the built R comparator images and the existing caches |
| **Cloud sessions** (claude.ai/code, an ephemeral Linux container per session) | Everything else: planning, plan reviews, implementation, implementation and post-run reviews, docs, fast tests, PRs and merges | Parallel and isolated, with no contention for the local machine |
| **Cloud as fallback for studies** | A study runs in the cloud only when the local thread is busy or down **and** the cloud environment passes the study check below | Secondary option only |

Read order: this file, then `TRACKER.md` (the canonical per-row table and log), then
`AGENT-BRIEF.md` (the rules every subagent follows), then the row's own files:
`<ID>-plan.md`, `<ID>-*-review*.md`, `<ID>-progress.md` and `<ID>-pr-body.md`. Git is the final
authority. Before acting on a branch, run `git status -sb` and `git log origin/main..HEAD`.

## 0. Transition prerequisites (do these once, before any cloud session starts)

**Status as of 2026-10-11:**

| step | state |
| --- | --- |
| P1 | Done. A private repo, https://github.com/esbraun/cleverly-beta-plans, is pushed from this folder. It has `.gitignore` (scratch `_*/` folders, caches, binaries and logs over 1 MB stay local) and `.gitattributes` (LF). Its local clone sets `core.autocrlf=false`. |
| P2 | **Pending, user action (it cannot be automated from here: on 2026-10-11 the permission check blocked script-driven browser control as an auto-mode bypass):** give the cloud environment GitHub access to both repos, including admin-merge rights. |
| P3 | Script written: `cloud-setup.sh` in this repo. **Pending, user action, for the same reason:** paste it into the cloud environment's setup script and set the network policy. |
| P4 | Done. AGENT-BRIEF.md has a section "Durable rules carried over from local memory". |
| P5 | RM40a is pushed (`agent/beta-rm40a`, 0c95386c). **X17 is held**: its red set differs from the declaration, as explained in section 3. |

Cloud sessions clone only the GitHub repo. They cannot see the local plans folder, local caches,
local worktrees or `~/.claude` memory. So the shared state has to live somewhere both executors
can reach.

| # | step | who | notes |
| --- | --- | --- | --- |
| P1 | Put this plans folder under git in a **private** repository, for example `esbraun/cleverly-beta-plans`, and push it. | The user approves; then the local thread creates and pushes it | Plans must never enter the cleverly-tmle PRs. A separate private repo keeps them out of the public repo, unlike an orphan branch there. Exclude large scratch with `.gitignore`: `_*_cache/`, `_x17_run_artifacts/`, `_drdr/`, `*.csv.gz` probe rows and `_lra_runs/`. Keep the plans, reviews, progress files, PR bodies, probe scripts and summary logs. |
| P2 | Give cloud sessions read and write access to that repo and to `esbraun/cleverly-tmle`. That includes `gh` auth that can merge with `--admin`. | The user, in the cloud environment settings | Without admin merge rights, the cloud session stops at a green PR and the local thread or the user merges it. |
| P3 | Cloud environment setup script: install `uv`, then in the clone run `uv venv --python 3.13 && uv pip install -e ".[dev,docs]"`. Network policy: allow PyPI, GitHub, the GitHub API, and the open-access paper sources used so far (arXiv, PMC, eScholarship and bepress, CRAN). | The user | Docs: https://code.claude.com/docs/en/claude-code-on-the-web |
| P4 | Copy the durable rules out of local memory into `AGENT-BRIEF.md`, since cloud sessions do not load `~/.claude` memory. | The local thread | Cover: the linear-remainder check; R sizing for pass probability; the red-row reading; "examples show working workflows"; "fix study-moving defects, don't defer"; "regenerate once, last"; the pandas float round-trip; the preprint-versus-published locators; the version-split stdlib errors; and serializing agents that share a fact. |
| P5 | Push all local-only state (section 3, first table). | The local thread | Until this is done, the cloud cannot take over those rows. |

## 1. The coordination protocol

### Ownership

- Each branch has one owner at a time: `local` or `cloud:<session>`. Record it in a new `owner`
  column of TRACKER.md's table, and change it in the same commit that hands over.
- Only the owner pushes to the branch. Hand over by pushing, then updating TRACKER, then
  committing and pushing the plans repo.
- The plans repo has many writers. Pull before editing, keep commits small, and never force-push.
  `TRACKER.md` log lines are append-only.

### The study queue (cloud to local)

A cloud session never starts a heavy study when the local thread is available. It files a request
in a `## Study queue` section of TRACKER.md, one row per request:

| field | content |
| --- | --- |
| row / study | for example `X17 / drtmle_oat_per_arm` |
| branch and commit | the pushed commit holding the declaration. The run must start from exactly this commit. |
| command | the full `python -m tests.canonical.<study>.regenerate ...` line, with `--jobs`, `--reference-jobs` and `--cache` |
| budget | the CPU-hours from the declaration |
| reading | where the declared red reading lives, for example `EXPECTED_RED` or the plan section |
| status | `queued`, `running <PID> <start>`, `done <artifact commit>`, `failed <reason>` |

The local thread then:
1. Takes the oldest `queued` row and marks it `running`.
2. Pulls the branch and checks that HEAD equals the requested commit and the tree is clean.
3. Runs the study, one heavy job at a time.
4. Checks LF line endings, commits the artifacts and pushes them to the branch.
5. Marks the row `done` with the artifact commit and hands the branch back to cloud ownership.

Reading the gates, routing reds, diagnosis, publication, docs and the PR go back to a cloud
session, unless the diagnosis needs heavy probes; those stay local.

### Cloud as the fallback study runner

A cloud session may run a study itself only when all of these hold:
1. The local thread has been unavailable for longer than the study's budget, or the user asks.
2. A one-replicate trial run shows that Docker can run inside the cloud container and can build
   or pull the pinned R image. Python-only studies skip this check.
3. The study fits in the session's disk allowance, and the run can resume after the container is
   reclaimed. RM39a1's checkpoints and resume make this realistic for the R phase. Before it
   merges, only short studies qualify.
4. Hashes that would differ by machine cannot change a gated hash. Check which manifest fields are
   gated content hashes and which are machine-specific, such as a built image ID. RM39a1 recorded
   one image-ID rewrite incident.

Record cloud study runs in the queue with the executor named.

## 2. Standing instructions and binding decisions

From the user:
- One PR per beta row: plan, review the plan, remediate, implement, review the implementation,
  remediate, then merge with `gh pr merge N --merge --admin` once CI is green.
- Planning and implementation use Opus at medium effort, and reviews use Opus at high effort.
  Fable is not used.
- Plans never enter a PR.
- Be generous with natural extensions, but not with anything that needs new fundamental proofs.
- Red cells: fix genuine defects and re-run under a fresh declaration. Never game a test.
- Beta rows only. RM39 is top priority.
- No loose ends.
- X21 decisions: points everywhere; intervals only with a fully known mechanism (H2);
  `estimated_mechanism_plugin` keeps the plug-in diagnostics with plain wording; X36 is post-beta.

Orchestrator decisions, already recorded in the plan files; do not re-litigate:
- The linear-remainder flaw: DR-TMLE keeps its status and RM40 corrects its claims. X17 per-arm
  OAT is points only, with F19 owning the missing term. X29 is points only.
- RM39 is split into a1, a2 and b. RM40 is split into a and b.
- R is sized for a pass probability of at least 0.90, and red rows are read by the brief's rule.

## 3. Current state and assignment

### Local-only state to push first (P5)

| row | local state | local thread action |
| --- | --- | --- |
| RM40a | Pushed: `agent/beta-rm40a` at 0c95386c. It is 5 commits behind main, so merge origin/main first. | Done. Hand the branch to the cloud. The targeted evidence and documentation tests did not finish; the cloud session re-runs them. |
| X17 | `cleverly-tmle-beta-x17`, branch `agent/beta-x17` at 5f5e5337 (pushed). The reporting re-run's 8 artifacts and manifest are **untracked** in that worktree. A check on 2026-10-11 found 43 published red rows against 41 in `EXPECTED_RED`. The extra two are `generated_design/{binary,three_arm}_active__oracle_design`: each passes its own rule but is red by the family's joint clause. The re-run matches the gated run exactly, verdicts included (`_x17_publish_check.py`), so no result moved. The declaration counted own-rule failures only, while `red_rows` also counts joint-clause failures. | **First study-queue item (local).** (1) Write a fresh declaration commit: `EXPECTED_RED_PROPERTIES` gains the two joint-clause rows, with their reason; the design test's oracle-exclusion assertion becomes an own-rule check; correct the '11' in the text. This is a correction of the reading, not of any result. (2) Re-run from `_x17_cache` (property phase, about 2.2 CPU-hours). Expect identical tables. (3) Compare the red set again. If it matches, commit the artifacts as LF and push. Then hand to the cloud for publication, with F19 claims for 13 property rows. |

### Assignment going forward

| row | branch | next work | executor |
| --- | --- | --- | --- |
| RM39a1 | `agent/beta-rm39a1`, PR #277 (pushed at cdafe2e9; full suite passed) | Re-run the Opus high implementation review (the earlier review died on the rate limit), remediate, merge. | Cloud. A remediation that touches R behaviour needs its Docker smoke tests re-run locally, through the queue. |
| RM39a2 | new, from main after a1 merges | Implement from plan section 4: stage classification, failure accounting, and the shared adapters plus every comparator runner (Q-f, Q-i). | Cloud for code. Local for its Docker smoke and determinism checks. |
| RM39b | new, after a2 | Implement from plan section 5, the Python phase. | Cloud. Local only if a check needs the machine. |
| RM40a | `agent/beta-rm40a` after P5 | Finish the targeted tests, open the PR from `RM40a-pr-body.md`, run the Opus implementation review, remediate, merge. | Cloud |
| RM40b | new, after RM40a merges | Run the pre-declaration arm-0 bias check (a light probe), write the declaration, then the witness study (about 2.95 CPU-hours) and the drift probe. Then the tutorial redesign and re-execution. | Cloud for code, declaration and tutorial. Local for the study, through the queue. |
| X17 | `agent/beta-x17` after P5 | Publish under `reporting`: F19 claims in red_cells.py, the grid row and the evidence page. Run the checks, open the PR from `X17-pr-body.md`, run the post-run review, merge. | Cloud |
| X29 | new or rebased | Re-run the points-only replan (rev 3, with a keep-or-defer recommendation), then a plan review. | Cloud |
| Plan screen | — | Re-run the linear-remainder screen of X16, X30, X4, X14, X19, X22/X33, X26 and X29, writing `PLAN-SCREEN-LINEAR-REMAINDER.md`. | Cloud, before any of those rows is implemented |
| X21 | new from main | Plan final at rev 3.6. Implement when it reaches the front of the queue. | Cloud for code; local for its study |
| X16, X30, X4, X14, X19, X22, X33, X26 | new from main. The old local worktrees sit at the stale base d7727727; ignore them. | Implement in queue order after the screen. | Cloud for code; local for studies |
| X32, X31 | — | Plan, then a plan review. | Cloud |

The queue order and dependencies are in TRACKER.md. Two candidate follow-ups need triage at the
end: X29 Q10 and X21 Q14.

## 4. Executor-specific rules

### Local thread (Windows)

- One heavy job at a time: a study, a determinism check, Docker smoke tests or a full suite.
- Use `--reference-jobs 3` on drtmle-family R phases until RM39a1 merges. At 12 and 6 jobs, R
  workers were killed for lack of memory. The Docker VM has no `.wslconfig` and runs at its
  default memory limit.
- The clone uses `autocrlf=true`. Verify `git ls-files --eol` before committing hashed artifacts.
- Each worktree uses its own `.venv`. Running `PYTHONPATH=.` under the main `.venv` loads the main
  checkout's `cleverly`, so check `cleverly.__file__`.
- Standing permission: push only your own `agent/beta-*` branch, with a standalone
  `git push -u origin agent/beta-<id>`. Never push main and never force-push.
- Load-check commands (`tasklist`, `docker ps`) were denied once. Do not use them.

### Cloud sessions (Linux)

- Each session starts from a fresh clone. Build the venv first (P3). Commit and push before going
  idle, because the container is reclaimed.
- Line endings are LF natively, but still verify `git ls-files --eol` on hashed artifacts.
- Run the fast suite with `pytest -q -n auto --dist loadgroup` when a step needs it. CI runs it on
  every PR anyway.
- Do not run a registered study unless section 1's fallback conditions hold.
- R is not installed and Docker may be unavailable. R-behaviour tests and the Docker smoke tests
  go to the local thread through the queue.
- Paper access goes through open sources only. Never send the user's email to any service,
  including Unpaywall-style APIs.

### Both

- If the permission check denies a command, stop and report it. Never retry a variant, and never
  run the denied action for another agent or session.
- Commit trailer: `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
- PR bodies end with `🤖 Generated with [Claude Code](https://claude.com/claude-code)`.
- No model identifiers in commits, PRs or code.

## 5. Merged this session

#269 (X12), #270 (X13), #271 (root pin), #272 (RM39 row), #274 (X13 follow-up), #275 (X12-s2) and
#276 (X15). Main is at 60048e47 and its CI is green. PR #273 (`agent/release-0.1.2`) is not part
of this workstream; leave it alone.

## 6. Cleanup

Done on 2026-10-11, with the user's approval:
- Removed 24 local worktrees and their local branches: the merged rows f1, f20, f4, rm36, rm37, x8,
  x12, x13, x15, x18, x20, x23, x24, x25 and x27, and the stale unstarted x4, x14, x16, x19, x21,
  x22, x26, x29 and x30. Each was first checked clean, with nothing unpushed and its HEAD contained
  in origin/main. Their remote branches are untouched.
- Deleted `_drdr/wp356.html`, `_drdr/wp356.pdf` and `_drdr/eq/`.

Still to do:
- `_x17_cache` and `_x17_run_artifacts/` after X17 merges.
- RM39a1 scratch after RM39a1 merges: `%LOCALAPPDATA%/Temp/rm39a1det`, `rm39a1smoke`, and the
  empty `/cache/harness-fixture-smoke` directory in the `cleverly-cache` volume.
- The remaining local worktrees: `cleverly-tmle-beta-rrunner` (RM39a1), `-rm40a` and `-x17`.
