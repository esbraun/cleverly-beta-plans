# Process

How work moves from a roadmap item to a merged PR, who does what, and how this repo is kept in
order. Eric's project instructions win over this file; they hold the model and effort per step,
the study-run, merge, PR and testing rules, and are not repeated here.

## Who does what

| role | does |
| --- | --- |
| coordinator | talks with Eric in the project chat, starts threads on free rows, relays between threads and the local machine, keeps project memory, checks hourly for stalled threads and for the "TRACKER drift" issue ([below](#keeping-tracker-current)) |
| row thread | owns one row from plan to merge: plan, reviews, implementation, study declaration and runner briefs, reading results, the PRs, the TRACKER row |
| runner thread | runs one study brief on the runner model of the project instructions and reports back to the row thread ([studies](studies.md)) |
| local Study queue thread | runs local queue items on the 16-core machine through Remote Control |
| local research thread | reads papers first-hand where the cloud is blocked and writes `<row>-sources.md` through a plans PR |
| local release thread | tags and publishes releases (below) |

## A row's path

1. **Claim.** The coordinator assigns a free row from `TRACKER.md`, by priority. The thread sets
   the row's owner and status in a plans PR. It works on its harness branch in both repos.
2. **Plan.** `rows/<ID>/plan.md`, using the template in [step-prompts.md](step-prompts.md)
   section 1. Sources read first-hand, code cited as `file:line` at a commit. Every new
   estimator, engine, target or option answers for each plot and each refutation, validation
   and sensitivity operation (section 6 of the planning prompt, step-prompts.md section 1). `test_sweep_coverage.py` and the plot
   result matrix in cleverly-tmle enforce the coverage half of that answer.
   A docs-only row (TRACKER kind `docs`) whose `rows/<ID>/scope.md` lists its findings skips the
   plan and the plan review: the scope is the plan, and the implementation review still vets the
   work. A docs row that adds code or a study takes the full path.
3. **Plan review and remediation**, repeated until a review says implement and is clean of
   significant issues ([below](#repeating-a-review)).
4. **Implementation** on the row's cleverly-tmle branch, then **implementation review and
   remediation**, repeated the same way. Reviews happen on the branch, not on a PR.
5. **Studies**: declaration, design review, runs and registration ([studies](studies.md)).
6. **Docs review**, a required step before every cleverly-tmle PR, docs-only rows included. After
   the studies and any sync with main, run `python -m tests.docs_impact --worktree --body-file
   <draft body>` in cleverly-tmle and follow "Bring the docs up to date" in its
   `docs/development/pull-requests.md`: read each page it lists against the diff, fix what the
   change made stale, and put a `Docs-waiver:` line with a true reason in the PR body for each
   finding that needs nothing. Check every page the diff touches that describes learners against
   point 4 of [the nuisance standard](science.md#the-nuisance-standard). A new module joins an area of `tests/docs_map.py`. Run it again
   after any later push. The `docs-impact` CI check must be green like every other job.
7. **PR.** Open it when the work is ready to merge and its Python studies' results are committed.
   Follow `docs/development/pull-requests.md` in cleverly-tmle. Admin-merge it yourself once every
   CI job on its head finished green (a running or cancelled job is not green).
8. **After the merge.** Tell the coordinator, cancel CI runs left on merged or closed PRs, check
   main CI on the merge commit and fix any red, and close the row (below; an audit row closes
   only when all its `<ID>-F<n>` entries and its minors PR are done, audit plan section 5). R
   comparator runs follow in later PRs.

### Repeating a review

Every review (plan, implementation, study design, statistical claims) is repeated after its
remediation until one comes back clean of significant issues (Eric's rule). Significant means a
blocker or a major finding, or a blocker or should-fix in a study design review. A review whose
findings are only minor or nits ends the loop once they are fixed, with no further review. A repeat
review stays narrow so that it carries no unrelated context: it reads the previous review, its
remediation table and the diff since, checks each fix and whatever the fixes touched, and does not
re-review unchanged work. It runs as a fresh subagent, never the one that did the remediation.

### Phase threads

A row runs as a sequence of phase threads, so no one conversation carries a whole row. Every tool
call re-reads the whole conversation: on 2026-12-09, single-thread rows had reached 150K to 360K
tokens and cost $110 to $622 each, about half of it spent re-reading context.

| phase | from | to |
| --- | --- | --- |
| plan | claim | a clean plan review, the plan revision on plans main |
| implementation | the reviewed plan | a clean implementation review, the branch pushed |
| studies | the declaration | results registered and committed to the branch |
| PR | the docs review | the merge, the post-merge checks and the row's close |

A docs-only row starts at implementation. At the end of a phase the thread brings progress.md
"Current state" up to date ([Handoffs](#handoffs)) and lands it through a plans PR. It then sends
the coordinator one message naming the row and the next phase, and resolves. The coordinator
starts the next phase thread from [step-prompts.md](step-prompts.md) section 12, with `{PHASE}`
filled in. That thread starts from the handoff, not from the earlier thread's history.

Two phases may share a thread only when the context is still small at the boundary: under about
120K tokens, or when the next phase is a few steps (a one-cell study, a PR for an already-reviewed
diff). A phase that waits hours on runners or CI with little to do keeps its thread, because a new
thread costs more than an idle one. Remediation stays in the phase whose review it answers.

### Revising a plan

A plan, a study design or a brief holds only its current revision. Git keeps the earlier ones, so
the file carries no "Rev N changes" sections, struck-out text or superseded paragraphs.

- **Header.** The file's first line after the title says `Rev N, YYYY-MM-DD`, and nothing else
  about history. Decisions a later reader must not reopen are stated as current facts in the
  plan's own sections, with their reason.
- **One revision, one commit on main.** Each revision lands on plans `main` (its own plans PR)
  before its review starts, with a commit title `<ID> plan rev N: <what changed>`. The review
  pins that main commit, so the commit survives a squash merge and a branch deletion, and
  `git log -p -- rows/<ID>/plan.md` is the revision history.
- **What changed and why.** The remediation appends a table to the review file it answers:
  finding id, adopted or rejected, the section changed, and the reason for each rejection. A
  repeat review reads that table and `git diff <pinned commit> -- <plan>`.
- **Archived rows.** `close-row` records the last plans commit in `archive/INDEX.md`; read an old
  revision with `git show <commit>:<path>`.
- **Plans written before this rule.** Their "Rev N changes" tables can still override text
  in the body that was never edited (the X6 plan's body still names "rev 3's ship rule", which its
  rev 4 table withdrew). Only the row's own thread folds them: at its next revision it brings each
  section the tables touch up to date, deletes the superseded text, then deletes the tables.
  Deleting a table without that fold leaves stale text that reads as current.

Eric sometimes merges a PR himself before CI finishes. The thread then checks main CI and fixes
what is red there.

## Roadmap items and IDs

- An open item has a section in cleverly-tmle `docs/roadmap.md`; its ID and anchor never change.
  New items and edits go through a normal cleverly-tmle PR.
- Reserve a new ID by taking the next free number in `TRACKER.md` ("IDs") and bumping it in the
  same plans PR. X is a roadmap item, F a future investigation, Fix-N a fix row. `<ID>-F<n>` is
  a confirmed finding of an audit row, fixed inside that row (`rows/<ID>/fixes/F<n>/`, which
  also holds its progress and handoff); the audit row stays open until all its entries are done.
- A delivered item leaves `docs/roadmap.md` in the PR that delivers it and joins the
  delivered-items page there.

## Working in this repo

- Every change goes through a plans PR from your branch, merged by you when the `plans-check` CI
  job is green. Never push to `main`.
- Pull before editing. Keep commits small. Edit only your own row's lines, and add to your own
  section rather than a shared spot, so parallel PRs do not conflict.
- New row files go in `rows/<ID>/` (`python tools/plans.py new-row <ID>` makes it). Open rows
  that started before 2026-11-11 keep their root files until they end.
- A TRACKER row's status and next step show the current state. History goes in the log, one dated
  line per event.
- A rule has one home. To change a rule, edit it there and delete the old line in the same PR.
  `tools/plans_check.py` rejects known superseded phrasing.

## Keeping TRACKER current

`TRACKER.md` and the row files are the only state another session sees. Work on more than one
account means any session can stop without warning, so the plans files must be current at every
pause, not only at the end of a row.

- **Same step.** The step that changes a row's state also lands its TRACKER line, in a plans PR
  the session merges before it goes idle: a claim, a PR opened or merged, a part or study
  finished, a run launched, stopped or relaunched, a queue status checked, a handoff written. A
  commit that only exists on a branch has not updated TRACKER.
- **No plans work parked on a branch.** A plans branch with commits not in `main` has an open
  plans PR, and the session merges it once `plans-check` is green. A progress update is meant to
  merge, so it gets its PR at once; do not wait for the row to finish.
- **Name what you push.** Every cleverly-tmle branch that holds work (code, results, a part
  branch, a runner's branch) is named in the row's files, and every open cleverly-tmle PR is named
  in the row's TRACKER status. The PR's title, body or branch names the row ID, and the row's
  status names the PR number once it merges.
- **Pin the commit.** Write a branch as `` `branch` @ <sha> `` (or `` `branch` (<sha> ``) when
  its state matters; when the branch moves, the row's status and the pin move with it.
- **Date queue statuses.** Each Study queue status carries the date it was last checked
  (`checked 2026-11-28`). The local Study queue thread checks running items at least every two
  days and the others every four.
- **Resuming after a pause.** A session that picks up a row, or any session on the other account,
  first reads the open "TRACKER drift" issue and fixes what it lists for its row.

The `tracker-drift` workflow runs `tools/tracker_drift.py` every three hours (or by hand from the
Actions tab). It checks each rule above against git and GitHub in both repos, ignoring anything younger
than six hours, and keeps one open issue titled "TRACKER drift" with a line per finding; the
issue closes itself on the first clean run. The coordinator reads that issue in its hourly check
and sends each finding to the thread that owns the row, or fixes it in a plans PR when no thread
does. A finding that is not drift is fixed in the script, with a test, not waived in TRACKER.
The plans session hooks also stop a turn that ends with plans changes uncommitted or unpushed,
but they run only in sessions opened in the plans repo; for cleverly-tmle sessions the workflow is
the only guard.

## Working habits

- If the permission check denies a command, stop and report it. Never retry a variant, and never
  run the denied action for another agent or session.
- **Always handoff-ready.** Any session can stop without warning: usage runs out, a container is
  reclaimed, an account pauses. Commit and push to your branch after each meaningful step (a
  passing test, a finished stage or fix, a review remediated, a part or checkpoint written), not
  only before going idle, and never hold uncommitted or unpushed work across a wait. A fresh agent
  must be able to resume from the pushed branch and the plans files alone
  ([Handoffs](#handoffs)). Plans commits also need their PR
  ([Keeping TRACKER current](#keeping-tracker-current)).
- No loose ends: finish, hand off in writing, or file a TRACKER item for what remains.
- Put no model identifiers in code, docs, commit text or PR text beyond the trailers the harness
  requires.

## Reading context

Every byte a session reads stays in its context until the context is summarized, and a summary
loses detail a later step may need. Read what the step uses, and leave the rest on disk.

- **Long files by section.** Plans, progress files, reviews, cleverly-tmle `docs/roadmap.md`,
  `docs/architecture-invariants.md`, `docs/development/method-benchmarking.md`,
  `tests/canonical/provenance-revisions.md` and `archive/tracker-history.md` run from 20 KB to
  350 KB. List the headings (`grep -n '^#' <file>`), then read the sections the step needs with
  a line range. A review still reads every section it judges.
- **Current state, not history.** A plan holds its current revision
  ([Revising a plan](#revising-a-plan)). A `progress.md` opens with the row's "Current state"
  section ([Handoffs](#handoffs)); dated entries follow it, and a resuming session reads them
  only when the current state points to one.
- **Data files.** Never print an evidence or canonical data file (`.jsonl`, `.csv`, `.parquet`,
  `.gz`, a large `.json`): several are 30 MB to 90 MB with one record per line. Read them with a
  script that prints the counts or rows the step needs. Search with `grep -l` or a path filter
  before printing matching lines, so a hit inside a data file does not flood the context.
- **Command output.** Redirect a long command to a file, check `$?`, then read only the failing
  part (`grep -n -m 40 -E 'FAILED|ERROR|Traceback' <log>` and the lines around it). For targeted
  pytest runs add `--tb=short -rfE`: the repo's `-ra` default also lists every skipped test.
- **CI logs.** Read a failed job with `gh api repos/<owner>/<repo>/actions/jobs/<id>/logs`
  piped through `grep -E 'FAILED|ERROR|Error'` or `tail -150`, not the whole log.
- **Polling.** A runner's check prints one short status line: whether the process is alive,
  replicates or checkpoints done out of the total, and the last line of the log. A full log tail
  every few minutes over a long run fills the context with repeats.
- **Subagent reports.** A subagent writes its detail to its file and returns the verdict, the
  findings and the file's path, so the parent reads the file only where it acts.

## Closing a row

The PR that finishes a row (or the first plans PR after its cleverly-tmle merge) does all of this,
and `python tools/plans.py close-row <ID>` does the mechanical part:

1. moves the TRACKER row, its open queue items and its log lines to `archive/tracker-history.md`;
2. adds a line to `archive/INDEX.md`: completion date, ID, title, cleverly-tmle PRs, and the plans
   commit that last held the row's files;
3. deletes the row's files (`rows/<ID>/`, or its legacy root files, and its handoff). It stops first if a live file still names one of them.
4. prints every `Scratch:` line in those files. The closing thread deletes each folder that still
   exists, and the row's worktrees, or asks the local queue thread to for the local machine
   ([scratch and caches](studies.md#scratch-and-caches)).

Read an archived file with `git show <commit>:<path>`, using the commit in `archive/INDEX.md`.

## Branches

Push a new branch whenever the work needs one; stale ones are cleaned up on a schedule, not by
hand. The `branch-hygiene` workflow runs `tools/branches.py` every Monday at 06:30 UTC on both
repos. It deletes a branch when no open pull request uses it, no live plans file or keep list
names it, and either its work is done (its tip is in `main`, ended a closed pull request, or every
file it changed reads the same on `main`; after 3 days without a push) or it has had no commit or
push for 14 days. It writes each deleted tip to `refs/archive/branches/<branch>/<date>` first.
Both repos delete a pull request's branch when it merges. cleverly-tmle's
`docs/development/pull-requests.md` ("Branches") states the same rules for contributors outside
this project.

- While a branch is still needed and may sit idle (a runner's results branch, a part branch, a
  local Study queue branch, a branch a handoff resumes from), name it in the row's files: the
  brief, `progress.md`, the TRACKER row or the handoff. The name protects it until `close-row`
  deletes those files, so closing a row releases its branches with no separate step. A brief that
  lets the runner pick the name gives a template with a fixed prefix (`band-wave2/$SHARE`,
  `x6/<shard>`, or `claude/x94-sd-run-<k>` when the last segment names the row), which protects
  every branch under that prefix; a numbered run can be written `claude/x6-a2-shard-1..4`.
  A runner's results branch in this repo, named the same way, may hold row data under `rows/`
  unmerged; notes (Markdown), code and anything outside `rows/` on it still go through a plans PR.
- A branch no open row owns but that must stay goes in `tools/branch-keep.txt`, with a reason.
  Contributors without access to this repo use `.github/branch-keep.txt` in cleverly-tmle;
  the job reads both.
- To bring a deleted branch back, run the workflow by hand with `restore_repo` and
  `restore_branch`, or `python tools/branches.py restore --repo <owner/name> --branch <name>`
  with a token. Then name it in your row's files or push to it.
- GitHub emails the repo owner when a scheduled `branch-hygiene` run fails. A run fails, and
  deletes nothing, when more than 40 branches are stale; check its list, then dispatch it with a
  larger `max_delete`.
- Pruning cleverly-tmle needs the `TMLE_BRANCH_TOKEN` secret in this repo (a fine-grained token
  for esbraun/cleverly-tmle with Contents read and write and Pull requests read). Without it the
  cleverly-tmle job only lists, and the scheduled run fails so the gap is seen. When the token
  expires, Eric renews it under the same name.

## Conflicts and merges

Eric gave every thread full authority to merge its own pull requests and to resolve their
conflicts (2026-12-07): no thread asks him first, and a thread that owns a PR drives it to merged.

- **Conflicts.** Merge main into your branch when GitHub shows a conflict or a failing check needs
  it, never just to refresh. Keep both sides' intent: in TRACKER and fix tables keep both rows; in
  code and docs combine the two changes rather than picking one, read the test that each side
  added, and keep a test only the other side removed out on purpose. Run the targeted tests for
  the files that conflicted, then push. A thread with an idle owner's conflict may resolve it the
  same way and tell that thread.
- **Merge only on a finished green run.** Every CI job on the current head finished green
  (running, queued or cancelled is not green), and the PR shows no conflict. Never merge a PR whose
  CI has not run: on 2026-12-07 about fifteen PRs merged in twenty minutes before their runs
  finished, and main went red on a duplicate key and two unreviewed refusals.
- **Red main comes first.** A red `push` or `full` run on main opens a `Red main: ci <profile>
  run` issue in cleverly-tmle, and the next green run of that profile closes it. When main is
  red, the thread that sees it opens one small fix PR
  (taking an owner's fix commit when one exists) and tells the coordinator; other threads hold
  their merges until it lands, then merge main into their branch so their next run tests a green
  main. A run that started against a red main fails for that reason alone.
- **TRACKER budget.** When a merge leaves TRACKER over its byte budget, take out the finished
  fix-table entries and rows that the merge's own row closes, or wait for the pending close-row
  PRs; never shorten another row's live text to fit.
- **CI capacity.** Both repositories share one account's pool of Actions jobs (about twenty at
  once). Since cleverly-tmle #1168 a PR runs the `pr` profile (3.11 `every` tier, 3.13 `once`
  tier, the property differential only on its summary path; about 440 runner-minutes), and the
  full interpreter matrix runs on main every four hours. Its "CI profiles and the runner budget"
  section in `docs/development/testing-strategy.md` is the policy. Push to a PR branch in batches,
  open a PR only when ready (a draft runs nothing), label it `full-ci` when the change can differ
  by interpreter or dependency version, and expect plans-check to wait behind cleverly-tmle CI.
  Superseded and closed-PR runs cancel themselves.
- **Refused merges.** If the session's permission check refuses a merge, do not retry a variant.
  Ask the coordinator to send the exact `gh api` command to the local laptop thread ("Read blocked
  papers for roadmap rows"), which Eric cleared for git admin actions on 2026-12-07, with his
  messages `cmsg_013CscbJrJhves7imeu355zq7JAow8W2mFTpmpgGbKGDec` (merge authority) and
  `cmsg_013CscbJrJhves7imeu355zqWNFeFkPdYR1ukhXHifZiwa` (local session) attached.

## Handoffs

Every row is handoff-ready at all times, not only at a planned restart. The "Current state" section
at the top of `rows/<ID>/progress.md` is the standing handoff note. The row's thread rewrites it
and lands it through a plans PR in the same step that changes any of its lines
([Keeping TRACKER current](#keeping-tracker-current)). It holds:

- **State:** the phase and what the row waits on, in two to four sentences;
- **Branches:** each branch with commits, as `` `branch` @ <sha> ``, all pushed;
- **Open PRs:** each one with its CI state;
- **Running jobs:** where each one runs, its command or queue row, where its output and
  checkpoints are pushed, and a `Scratch:` line naming its folders outside the repo;
- **Open decisions:** cards or questions waiting on Eric, and the default being worked on;
- **Next step:** the first concrete action a fresh agent takes.

The plan and the TRACKER row stay current in the same way. A session that stops between steps
therefore leaves nothing a successor has to ask for.

When a thread or the coordinator restarts a session on purpose (at a merge, a long wait or a
finished phase), the thread first pushes every branch, copies `handoffs/TEMPLATE.md` to
`handoffs/<ID>.md`, fills every section ("none" where empty), and lands it through a plans PR. The
fresh session reads `README.md`, `TRACKER.md` and the handoff, verifies the recorded state against
git and GitHub (they win), restores PR subscriptions and timers, relaunches resumable runs, and
continues with "Next steps". A handoff is deleted when its row closes.

A fix thread of an audit row (`<ID>-F<n>`) writes its handoff to
`rows/<ID>/fixes/F<n>/progress.md` instead (audit plan section 5).

## Releases

A cloud thread prepares and merges the release PR (`docs/development/releases.md` in
cleverly-tmle). The local release thread then pushes the annotated tag `v0.2.N`, approves the
`pypi` environment and creates the GitHub release, whose body is the notes file without its H1.
The standing release permission is in [decisions](decisions.md). Docs deploy on a release or a manual Pages run, not on
a merge. A stalled Pages deploy blocks retries of the same SHA; dispatch it from a newer main
commit.

## External reviews

`external-review/` holds whole-library reviews by reviewers outside the project and their
triage; its `README.md` says how a review runs and is followed up. It is outside the row
pipeline: a finding becomes a fix row when the triage confirms it. The exception is the
2026-12-06 adversarial library audit, which runs as TRACKER rows X145 to X183 and files findings
by its own plan (`external-review/library-audit-2026-12-06/README.md`).
