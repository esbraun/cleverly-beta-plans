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
`<ID>-plan.md`, `<ID>-*-review*.md`, `<ID>-progress.md` and `<ID>-pr-body.md`. Git is the final
authority. Before acting on a branch, run `git status -sb` and `git log origin/main..HEAD`.

**First steps of every cloud session**, before reading anything else:

1. `git -C <plans clone> pull --rebase`. The setup script runs once and its filesystem is cached
   for up to about 7 days, so the plans clone in the snapshot can be a week old.
2. In the cleverly-tmle clone: `uv venv --python 3.13 && uv pip install -e ".[dev,docs]"`. Do
   not rely on a venv from the setup script; a later session can start from a fresh clone.
3. Read section 4, "Cloud sessions". Its rules override any local-only line in this folder.
4. Get rtk working (section 7). If this session resumes from a handoff, follow section 8.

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

## 0. Transition prerequisites (do these once, before any cloud session starts)

**Status as of 2026-10-11:**

| step | state |
| --- | --- |
| P1 | Done. A private repo, https://github.com/esbraun/cleverly-beta-plans, is pushed from this folder. It has `.gitignore` (scratch `_*/` folders, caches, binaries, paper texts and logs over 1 MB stay local; cited code, probes and small logs are re-included) and `.gitattributes` (LF). Its local clone sets `core.autocrlf=false`. |
| P2 | **Pending, user action (it cannot be automated from here: on 2026-10-11 the permission check blocked script-driven browser control as an auto-mode bypass):** install the Claude GitHub App on both repos and add both to the Claude Code project (see P2 below). |
| P3 | Script written: `cloud-setup.sh` in this repo. **Pending, user action, for the same reason:** paste it into the cloud environment's setup script and set the network policy. |
| P4 | Done. AGENT-BRIEF.md has a section "Durable rules carried over from local memory". |
| P5 | Done for RM40a (`agent/beta-rm40a`, 0c95386c). **X17 is held**: its red set differs from the declaration, as explained in section 3. |
| P6 | Done 2026-10-11 on #280: the REST merge works. The user's rule: cloud sessions merge their own green PRs (section 4). |

Cloud sessions clone only the repositories attached to the project. They cannot see local caches,
local worktrees or `~/.claude` memory. So the shared state lives in the plans repo.

| # | step | who | notes |
| --- | --- | --- | --- |
| P1 | Put this plans folder under git in a **private** repository, `esbraun/cleverly-beta-plans`, and push it. | Done | Plans must never enter the cleverly-tmle PRs. A separate private repo keeps them out of the public repo. |
| P2 | Install the Claude GitHub App on **both** `esbraun/cleverly-tmle` and `esbraun/cleverly-beta-plans`. In the Claude Code project, add `esbraun/cleverly-beta-plans` as a second repository next to `cleverly-tmle` (Project settings > Environment). | The user | The cloud GitHub proxy serves only the repositories attached to the session; any other repo gets 403 "is not enabled for this session". A `git clone` or `gh repo clone` of the plans repo from the setup script therefore fails. "Read and write access" alone is not enough. With two repos, no repo's `.claude/settings.json` rules or hooks load, so put standing rules in the project instructions (16,000-character limit). |
| P3 | Paste `cloud-setup.sh` into the cloud environment's setup script, and set the network policy (section 4, "Cloud sessions"). | The user | Docs: https://code.claude.com/docs/en/claude-code-on-the-web and https://code.claude.com/docs/en/cloud-environments |
| P4 | Copy the durable rules out of local memory into `AGENT-BRIEF.md`, since cloud sessions do not load `~/.claude` memory. | Done | |
| P5 | Push all local-only state (section 3, first table). | The local thread | Until this is done, the cloud cannot take over those rows. |
| P6 | Open a trivial PR from a cloud session with the REST commands of section 4, then merge it with the REST merge. | The first cloud session | This checks whether the proxy credential carries the admin bypass of the `main` ruleset. If the merge fails, cloud sessions stop at a green PR and the local thread or the user merges. Record the result in TRACKER.md's log. |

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

## 3. Current state and assignment

### Local-only state to push first (P5)

| row | local state | local thread action |
| --- | --- | --- |
| RM40a | Pushed: `agent/beta-rm40a` at 0c95386c. It is 5 commits behind main, so merge origin/main first. | Done. Hand the branch to the cloud. The targeted evidence and documentation tests did not finish; the cloud session re-runs them. |
| X17 | Resolved 2026-10-11. `EXPECTED_RED` was a transcription error: the two oracle-design rows are red only by the joint clause, and `REVERT_CELLS` listed them before the first run. Corrected declaration acfaceb2. The re-run's artifacts are committed at 2b5627f9 and pushed. Its red set equals `EXPECTED_RED` (30 truth plus 13 property rows; `_x17_rerun2_check.log`). The property tables match the gated run byte for byte. Other tables differ by at most 1.7e-14 absolute, with every verdict equal. | Done. Hand the branch to the cloud. Delete `_x17_cache`, `_x17_run_artifacts/` and `_x17_rerun1_artifacts/` after the merge. |

### Assignment going forward

| row | branch | next work | executor |
| --- | --- | --- | --- |
| RM39a1 | `agent/beta-rm39a1`, PR #277 (open at cdafe2e9; CI green, 9 of 9 checks) | Re-run the Opus high implementation review (the earlier review died on the rate limit), remediate, merge. | Cloud. A remediation that touches R behaviour needs its Docker smoke tests re-run locally, through the queue. |
| RM39a2 | merged #281 (227cf50b, 2026-10-12) | Done. | - |
| RM39b | new, from main (a2 merged) | Implement from plan section 5, the Python phase. | Cloud. Local only if a check needs the machine. |
| RM40a | `agent/beta-rm40a` at 0c95386c (pushed; no PR yet) | Merge origin/main, finish the targeted tests, open the PR from `RM40a-pr-body.md`, run the Opus implementation review, remediate, merge. | Cloud |
| RM40b | new, after RM40a merges. Plan final. | Run the pre-declaration arm-0 bias check (a light probe), write the declaration, then the witness study (about 2.95 CPU-hours) and the drift probe. Then the tutorial redesign and re-execution. | Cloud for code, declaration and tutorial. Local for the study, through the queue. |
| X17 | `agent/beta-x17` at 2b5627f9 (merge origin/main first) | Publish under `reporting`: F19 claims for the 13 property red rows in red_cells.py, the grid row and the evidence page. Run the checks, open the PR from `X17-pr-body.md`, run the post-run review, merge. | Cloud |
| X29 | branch: none yet | Re-run the points-only replan (rev 3, with a keep-or-defer recommendation); the earlier run was killed and `X29-plan.md` is still rev 2. Then a plan review. | Cloud |
| Plan screen | — | Re-run the linear-remainder screen of X16, X30, X4, X14, X19, X22/X33, X26 and X29, writing `PLAN-SCREEN-LINEAR-REMAINDER.md`. The earlier run was killed. | Cloud, before any of those rows is implemented |
| X21 | branch: none yet | Plan final at rev 3.6. Implement when it reaches the front of the queue. | Cloud for code; local for its study |
| X16, X30, X4, X14, X19, X22, X33, X26 | branch: none yet. Branch each from main when it starts. | Implement in queue order after the screen. | Cloud for code; local for studies |
| X32, X31 | branch: none yet | Plan, then a plan review. | Cloud |

The queue order and dependencies are in TRACKER.md. Two candidate follow-ups need triage at the
end: X29 Q10 and X21 Q14.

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

**Network policy** (P3). Use "Trusted" plus the paper domains, not a bare custom list. It must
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

## 5. Merged this session

#269 (X12), #270 (X13), #271 (root pin), #272 (RM39 row), #274 (X13 follow-up), #275 (X12-s2) and
#276 (X15). Main is at 9e8bfefa: #273 (release 0.1.2, docs only) merged on 2026-10-10 and is
tagged `v0.1.2`; main CI on it is green. This is why RM40a, RM39a1 and X17 are 5 commits behind
main.

## 6. Cleanup and local-only material

Done on 2026-10-11, with the user's approval:
- Removed 24 local worktrees: the merged rows f1, f20, f4, rm36, rm37, x8, x12, x13, x15, x18, x20,
  x23, x24, x25 and x27, and the stale unstarted x4, x14, x16, x19, x21, x22, x26, x29 and x30.
  Each was first checked clean, with nothing unpushed and its HEAD contained in origin/main.
- Local branches: the merged `agent/beta-x12`, `agent/beta-x13`, `agent/beta-x13-rootpin` and
  `agent/beta-rrunner` were safe-deleted (`git branch -d`) after a check that each is in
  origin/main. The remaining local beta branches are `agent/beta-rm39a1`, `agent/beta-rm40a` and
  `agent/beta-x17`, one per remaining worktree.
- Remote branches were not touched. The nine unstarted rows never had remote branches, and
  `agent/beta-x13` was deleted on GitHub when its PR merged.
- Deleted `_drdr/wp356.html`, `_drdr/wp356.pdf`, `_drdr/eq/` and then the empty `_drdr/`.
- Untracked (kept on disk, now ignored): 13 extracted full texts of copyrighted papers, two .xml
  HTTP 500 bodies, and the binaries `_x12_lmtp_src.tgz`, `_x12_lmtp_ife.tgz`, `_x13_survtmle.tgz`,
  `_x8_prof`, `_x23_tmp.joblib`, `_x13_postrun_probe3.npy` and `_drdr_limits.npz`.

**Git history (done 2026-10-11, user-approved).** The 13 copyrighted paper extracts and the two HTTP-500 `.xml` bodies were purged from every commit with `git filter-branch` and force-pushed (main 7e878d2). Old objects were pruned locally. The final tree is unchanged. The small binaries (`.tgz` and the profiler and array files) remain in early history; they carry no copyright concern. Any other clone made before 7e878d2 must be re-cloned.

Done on 2026-10-12: `_x17_cache`, `_x17_run_artifacts/`, `_x17_rerun1_artifacts/` and the
`cleverly-tmle-beta-x17` worktree are deleted.

Still to do:
- RM39a1 scratch after RM39a1 merges: `%LOCALAPPDATA%/Temp/rm39a1det`, `rm39a1smoke`, and the
  empty `/cache/harness-fixture-smoke` directory in the `cleverly-cache` volume.
- The remaining local worktrees after their rows merge: `cleverly-tmle-beta-rrunner` (RM39a1),
  `-rm40a` and `-x17`.
- Beta-era scratch outside this folder, all under `C:/Users/erics/Documents/Projects/`:
  `x24_scratch_A/`, `x24_scratch_B/`, `x23-run/`, `x23-docs.log`, `x23-fast.log`, `x23-post.log`
  and `x23-run.log`. Also `cleverly-regen/` and `cleverly-smoke/`, dated 2026-10-01, the day
  before the tracker started; confirm nothing cites them before you delete them.

### Local-only sources that the plans cite

The plans repo tracks the cited code and probes (R sources, `.py`, `.sh` and small logs). The
other cited files stay local because they are papers, PDFs, page images, binaries or raw rows. A
cloud session refetches them from the pinned source below. Rows marked "tracked" give the pin of
tracked code.

Re-included by `.gitignore` on 2026-10-11: `_x16_ctmle_src/` (all), `_x19_kim_src/` (all),
`_x19_review/fallback.py`, `_x21_src/drtmle-538a.../` (`R/`, `tests/`, the vignette `.Rmd`,
`DESCRIPTION`, `NAMESPACE`, `LICENSE`, `NEWS.md`), `_x14_src/moss/` (`R/`, `DESCRIPTION`,
`NAMESPACE`, `LICENSE`, `README.md`), `_x17_rprobe/*.R`, the text files of `_x17_rfail/`,
`_drdr_runs/**/*.log` and `*.sh`, and `_lra_runs/*.log`.

| local path | why it is not tracked | source |
| --- | --- | --- |
| `_x21_src/wp302.txt`, `wp302_wb.pdf` | paper text | van der Laan (2012), UC Berkeley Division of Biostatistics Working Paper 302, bepress, or its Wayback Machine copy |
| `_x21_src/drtmle.tgz` | binary; its sources are tracked | `gh api repos/benkeser/drtmle/tarball/538a3a264c1ca984b6d88978ca7f96165f43152c > drtmle.tgz` |
| `_x16_ctmle_src/` | tracked | ctmle 0.1.2 at `18de559`: `gh api repos/jucheng1992/ctmle/contents/R/<file>?ref=18de559 --jq .content \| base64 -d` |
| `_x19_kim_src/` | tracked | `kwangho-joshua-kim/Incremental-dropout` at `6dc23fb4` (GitHub) |
| `_x14_src/*.pdf`, `*.txt`, `*.html`, `*.xml`, `moss.tgz` | papers and a binary; the `moss` R sources are tracked | the identifiers in `X14-plan.md` section 0: Moore and van der Laan (2009), PMC2895464; Cai and van der Laan, arXiv:1802.09479v3; Rytgaard and van der Laan, arXiv:2107.01537v2; Westling et al. from arXiv |
| `_x13_survtmle/`, `_x13_survtmle.tgz` (cited by `X14-plan.md`) | a binary and an extracted package | R `survtmle` 1.1.1 from the CRAN archive, sha256 recorded in `X14-plan.md` section 0 |
| `_x30_pages/*.png` | rendered paper pages | render `classo_p<k>` from arXiv:1706.10029 and `jcv_p<k>` from arXiv:1804.00102. `X30-plan.md` lines 20-21 list the pages read |
| `_x21_verify_src/` (including `bk_eq/` equation images) | paper texts, PDFs and images | Benkeser et al. (2017), PMC5793673, from Europe PMC; arXiv:1901.05056 and arXiv:2005.11303; Williamson et al. (2014) from Europe PMC |
| `_drdr_runs/*.csv` | raw rows, about 10 MB | re-run `_drdr_runs/run_all.sh` and `run_round2.sh`; the committed probes are `reviews/rm40/drdr_*.py` on `agent/beta-rm40a` |
| `_lra_runs/*.csv` | raw rows | `reviews/rm40/lra_mar_sim.py` on `agent/beta-rm40a` (commit 4da8ce36) gives the commands and seeds; `lra_summary.log` there is the committed copy of `_lra_runs/summary.log` |
| `_x17_rprobe/*.csv`, `_x17_rfail/*.csv.gz` | raw rows and binaries | re-run `_x17_rprobe/probe.R` and `probe2.R`; see `X17-progress.md` |
| the 13 copyrighted paper texts | copyright | the DOI or arXiv identifier in the citing plan |

## 7. rtk

Every thread uses [rtk](https://github.com/rtk-ai/rtk) (user rule, 2026-10-15). rtk shortens the
output of shell commands before Claude reads it. It works through a Claude Code `PreToolUse`
hook on the Bash tool: `git status` runs as `rtk git status`. The hook does not touch the Read,
Grep or Glob tools. Pin: **rtk v1.0.1** (tag commit `4ef8730c`). Tested in a cloud container on
2026-10-15.

### What was tested (cloud, v1.0.1)

| check | result |
| --- | --- |
| `git status`, `git log`, `git push`, `git fetch` | rewritten; compact output; exit codes kept |
| `gh api ... --jq ...` | rewritten; output identical to plain `gh api` |
| `pytest -q ...`, `python -m pytest -q ...` | rewritten; prints `Pytest: N passed, M failed` and the failures only; exit code kept (1 on a failure) |
| `.venv/bin/pytest ...`, `.venv/bin/python -m ...`, `nox ...`, `python -m tests.prose` | **not** rewritten; full output |
| any command with `> file` or `\| tee file` | **not** rewritten; the file gets the full output |
| `run_in_background: true` | the hook keeps the flag |
| `cat f`, `head -n N f` | rewritten to `rtk read`; full file content (identical bytes on a 74 KB source file) |
| `git diff` | rewritten; long diffs are cut, with the line `[full diff: rtk git diff --no-compact]` |
| `git show <rev>:<path>` | rewritten; long files are cut after about 150 lines, with a recovery command |

Rules for threads that follow from the table:

- For a review diff, or for file content from another revision, use `rtk bypass git diff ...`,
  `rtk bypass git show ...`, or redirect to a file and read the file.
- Logs that a later step parses (fast suite, studies) go to a file, as before. rtk does not
  change them.
- If any output looks empty or contradicts its exit code, re-run it as `rtk bypass <cmd>`.

### Cloud install

The hook goes in `~/.claude/settings.json`. **A thread cannot write that file itself.** The
auto-mode permission check refuses `rtk init -g` as "Self-Modification" (tested 2026-10-15). Do
not retry it or work around it (section 4, "Both"). So the reliable install is the cloud
environment's setup script, which runs before Claude Code starts:

1. The user adds a cloud environment for this project once: Project settings > Environment >
   Cloud environment > Add cloud environment. Paste `cloud-setup.sh` from this repo as the setup
   script. Today the project runs on the built-in environment, which has no setup script, so
   `cloud-setup.sh` has never run.
2. Step 3 of `cloud-setup.sh` installs rtk v1.0.1 and runs `rtk init -g --auto-patch`. It tries
   the release binary first and builds from source with `cargo` when the release host is blocked.
   The source build takes about 6 minutes on 4 cores. The setup filesystem is cached for about
   7 days, so most sessions pay nothing.
3. Each session checks `rtk init --show`. It must print `[ok] Hook: rtk hook claude`. If it does
   not, use the interim mode below and tell the coordinator once.

Not yet verified: that the environment keeps the setup script's `~/.claude/settings.json` when
the session starts. The first session on the new environment checks this with step 3.

**Interim mode** (no environment yet, or the check in step 3 fails):

**Status 2026-10-15 16:10: interim mode is refused in most threads.** The auto-mode permission
check refused `cargo install` in most threads, and refused running `rtk ...` in X58 as
"Auto-Mode Bypass". It allowed both in the rtk pilot thread. Do not retry a refused step, and do
not try another route (section 4, "Both"). A command that the hook rewrites is most likely
screened the same way, so the setup-script route is not verified either. Until the user decides,
a thread whose rtk step is refused continues without rtk.

1. At session start, build rtk as a tracked background Bash task (`run_in_background: true`),
   before any CPU-heavy work:
   `cargo install --locked --git https://github.com/rtk-ai/rtk --tag v1.0.1 rtk > ~/rtk-build.log 2>&1`.
   The release download (`install.sh`, github.com release assets) returns 403 in the built-in
   environment. `git` over github.com and `index.crates.io` work.
2. When it finishes, check `rtk --version` (1.0.1) and `rtk gain` (a dashboard, not an error).
   `cargo install rtk` without `--git` installs an unrelated crate.
3. Call rtk explicitly: `rtk git status`, `rtk git log -5`, `rtk pytest -q ...`, `rtk rg ...`,
   `rtk ls`, `rtk find ...`. `rtk rewrite "<cmd>"` prints the rewrite the hook would make.
4. Without the hook, rtk prints one warning per day on stderr: `No hook installed`. Ignore it.

### Windows install (local queue and research sessions on eudaimonia)

The install persists on Windows, so it is a one-time step. The user runs it in PowerShell,
because `rtk init -g` edits `%USERPROFILE%\.claude\settings.json`, and a Claude session's
permission check can refuse that edit.

```powershell
winget install rtk-ai.rtk
winget install BurntSushi.ripgrep.MSVC   # some rtk filters call rg
# open a new PowerShell window so PATH updates
rtk --version          # 1.0.1 or later
rtk gain               # must show the savings dashboard
rtk init -g --auto-patch
rtk init --show        # must print: [ok] Hook: rtk hook claude (native binary command)
```

Then restart each local Claude Code session (the Study queue and the research session). Claude
Code reads hooks when a session starts. The hook is a native binary, so Git Bash, PowerShell and
cmd all work. Commands that start with `.venv/Scripts/python.exe` are not rewritten, so queue
logs are unchanged. If `winget` is not available, download `rtk-x86_64-pc-windows-msvc.zip` from
the rtk v1.0.1 release, put `rtk.exe` on PATH, and continue from `rtk --version`.

## 8. Session handoffs

A thread restarts at a natural break: a merge, a long wait, or a finished phase. Before the
restart it writes a handoff file. A fresh session (with rtk active) resumes from that file.
Project file storage is full and drops new files without an error, so handoffs live in this repo.

### Write a handoff

1. Push every branch the thread works on. A container's local state is lost on restart.
2. Copy `handoffs/TEMPLATE.md` to `handoffs/<ID>.md`. `<ID>` is the row id (`X46`, `RM42b`) or
   the thread role (`queue`, `research`, `coordinator`, `rtk`). Overwrite an older handoff for
   the same id. Git keeps the history.
3. Fill in every section. Write "none" where a section is empty.
4. Land it on plans main through a plans PR from your working branch, and merge it (the merge
   rule). If the merge is refused, push the branch and give the branch and commit instead.
5. Reply in the thread with the path and the plans commit. Tell the coordinator, which starts
   the fresh session with a brief that names the file.

### Resume from a handoff

1. Do the first steps at the top of this file, and section 7 (rtk).
2. Read `TRACKER.md`, `AGENT-BRIEF.md`, then `handoffs/<ID>.md` and the row's `<ID>-progress.md`.
3. Verify the recorded state before acting. Compare each branch head with
   `git ls-remote origin <branch>`. Read each PR's live state, CI and review threads. Read the
   queue row in TRACKER. Where git or GitHub disagrees with the handoff, git and GitHub win.
4. Restore what does not carry over between sessions: call `subscribe_pr_activity` for each open
   PR, re-arm each `send_later` check-in, and relaunch each resumable background run.
5. Continue with "Next steps". Do not redo the steps listed under "Do not redo".
