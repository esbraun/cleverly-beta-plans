# Process

How work moves from a roadmap item to a merged PR, who does what, and how this repo is kept in
order. [rules.md](rules.md) holds the standing rules; this page gives the detail.

## Who does what

| role | does |
| --- | --- |
| coordinator | talks with Eric, starts threads on free rows, relays between threads and the local machine, checks hourly for stalled threads, open PRs and the "TRACKER drift" issue ([below](#keeping-row-files-current)) |
| row thread | owns one row from plan to merge: plan, reviews, implementation, study declaration and runner briefs, reading results, the PRs, `row.md` |
| runner thread | runs one study brief and reports back to the row thread ([studies](studies.md)) |
| local thread | on Eric's 16-core machine: runs the local Study queue, reads papers the cloud cannot reach (into `<row>-sources.md`, through a plans PR), publishes releases, and runs git steps the cloud is refused |

These are roles, not tools. Where no coordinator exists, as for an agent that works alone,
the session does the coordinator's part for its own row, and asks Eric for what only his machine can
do (a blocked paper, an R run, a release tag).

## A row's path

1. **Claim.** Take the first free row (`python tools/tracker.py --free`), and set `owner:` and
   `status:` in its `row.md` in a plans PR. S3 and S4 audit rows are claimed [by batch](#batches-of-small-audit-rows).
2. **Plan.** `rows/<ID>/plan.md`, from the template in [step-prompts.md](step-prompts.md)
   section 1. Sources read first-hand, code cited as `file:line` at a commit. Every new
   estimator, engine, target or option answers for each plot and each refutation, validation
   and sensitivity operation (section 6 of that template); `test_sweep_coverage.py` and the plot
   result matrix in cleverly-tmle enforce the coverage half.
   A docs-only row (its status says `docs`) whose `rows/<ID>/scope.md` lists its findings skips the
   plan and the plan review: the scope is the plan. A docs row that adds code or a study takes the
   full path.
3. **Plan review and remediation**, [repeated](#repeating-a-review) until clean. A row in
   the early challenge trial also passes the [early challenge](#early-challenge) before any library code is written.
4. **Implementation** on the row's cleverly-tmle branch, then **implementation review and
   remediation**, repeated the same way. Reviews happen on the branch, not on a PR.
5. **Studies**: declaration, design review, runs and registration ([studies](studies.md)).
6. **Docs review**, before every cleverly-tmle PR, docs-only rows included. After the studies and
   any sync with main, run `python -m tests.docs_impact --worktree --body-file <draft body>` in
   cleverly-tmle and follow "Bring the docs up to date" in its
   `docs/development/pull-requests.md`: read each page it lists against the diff, fix what the
   change made stale, and put a `Docs-waiver:` line with a true reason in the PR body for each
   finding that needs nothing. Check every page the diff touches that describes learners against
   point 4 of [the nuisance standard](science.md#the-nuisance-standard). A new module joins an
   area of `tests/docs_map.py`. Run it again after any later push.
7. **PR.** Follow [step-prompts.md](step-prompts.md) section 11 and cleverly-tmle's
   `docs/development/pull-requests.md`, then [merge it](#conflicts-and-merges).
8. **After the merge.** Tell the coordinator, cancel CI runs left on merged or closed PRs, check
   main CI on the merge commit and fix any red, fix once on main any shared file the merge left
   stale (such as the prose ledger), and [close the row](#closing-a-row). An audit row closes only
   when all its `<ID>-F<n>` entries and its minors PR are done (audit plan section 5). R
   comparator runs follow in later PRs.

### Repeating a review

Every review (plan, implementation, study design, statistical claims) is repeated after its
remediation until one finds nothing significant: no blocker or major, and no blocker or should-fix
in a study design review. A review with only minor findings or nits ends the loop once they are
fixed. A repeat reads only the previous review, its remediation table and the diff since, checks
each fix and what the fixes touched, and does not re-review unchanged work. A fix that changed the
theory, the scope, a study or a statistical claim gets that repeat whatever the severity of its
finding. It runs in a fresh context, never the one that did the remediation.

A row in the [early challenge](#early-challenge) trial follows the review counts there for its plan and
implementation reviews only. Study design and statistical-claims reviews keep the rule above.

### Early challenge

Trial for five statistical rows (Eric, 2026-12-24). In the first five rows with an independent review of
the finished change, all nine majors that its check confirmed were found after the code was written.

**Which rows.** A row is statistical when it adds or changes an estimator, variance, interval,
critical value, support rule or decision rule, or needs a new study. The trial takes the first five
whose first plan review starts after this rule merged. Each logs "early challenge trial, row n of 5"
in its `row.md` when it joins. `grep -rl "early challenge trial, row" rows archive/closed` gives the count.
A statistical row outside the trial still gets one independent review of its finished change.

**The plan** answers four questions in section 2a ([template](step-prompts.md#1-planning)):

1. **Can it work at all?** The cheapest check that could show that it cannot, with its result. For a
   repair, compare the gain the target needs with the gain of a version that knows the truth and
   keeps the same safeguards. Run this before the rest of the plan.
2. **Which routes reach the code?** Folds, repeats, clusters, weights, refits, stored copies,
   contrasts, empty cells and unconverged fits, each marked covered (with its test), refused or
   untouched.
3. **Which input would break the rule?** The hardest inputs tried, with their numbers.
4. **What ends the row?** The result that stops it with no change.

| step | when | reviews |
| --- | --- | --- |
| plan | before any library code | one by a fresh session of the row, then one independent challenge |
| finished change | after the code is done, before its study launches | one by a fresh session of the row, then one independent review |

- **Reviewer.** From outside the row, on a different model family when one is available. It forms its
  findings before it opens the row's reviews, and tries small numerical examples of its own.
- **Asking.** Set the status to "waiting for independent review" with the commit. The coordinator
  starts it from [step-prompts.md](step-prompts.md) section 2 or 5; with no coordinator, the row's session does.
  The report goes in `independent-plan-review.md` or `independent-review.md`.
- **Checking.** A session that did not write the change checks each finding before anyone acts on it,
  because the reviewer's own severities run high. Whoever started the review starts the check. Its verdicts go in a `-check.md` file beside the
  report. The checked severity counts: a confirmed blocker sets a [hold](#holds), and the checking
  session deletes a hold whose finding it did not rate a blocker.
- **Repeats.** Repeat the review that raised a finding when its fix changes the theory, the scope or a study, or changes any
  estimate, standard error, interval, p-value, label or refusal, and to clear a hold. The repeat
  reads only the fix. Any other major is closed by a test that fails without the fix, or by the
  corrected text. A later code change, after the study launched, is a fix in this sense.
- **Measuring.** The row's log names each major that a check confirmed from the independent review of
  the finished change. After five rows, the coordinator compares their number with nine and asks Eric
  whether to keep the challenge.

### Phase threads

A row runs as a sequence of phase threads, because every tool call re-reads the whole
conversation ([tokens](tokens.md#where-the-tokens-go)).

| phase | from | to |
| --- | --- | --- |
| plan | claim | a clean plan review, the plan revision on plans main |
| implementation | the reviewed plan | a clean implementation review, the branch pushed |
| studies | the declaration | results registered and committed to the branch |
| PR | the docs review | the merge, the post-merge checks and the row's close |

A docs-only row starts at implementation. At the end of a phase the thread lands progress.md
"Current state" ([Handoffs](#handoffs)) through a plans PR, sends the coordinator one message
naming the row and the next phase, and ends. The coordinator starts the next thread from
[step-prompts.md](step-prompts.md) section 12. That thread starts from the handoff, not from the
earlier thread's history.

Two phases share a thread only when its context is under about 120K tokens or the next phase is a
few steps (a one-cell study, a PR for an already-reviewed diff). A phase that waits hours on
runners or CI keeps its thread, because a new thread costs more than an idle one. Remediation
stays in the phase whose review it answers.

### Revising a plan

A plan, a study design or a brief holds only its current revision. Git keeps the earlier ones, so
the file carries no "Rev N changes" sections, struck-out text or superseded paragraphs.

- **Header.** The first line after the title says `Rev N, YYYY-MM-DD`, and nothing else about
  history. Decisions a later reader must not reopen are stated as current facts in the plan's own
  sections, with their reason.
- **One revision, one commit on main.** Each revision lands on plans `main` before its review
  starts, with a commit title `<ID> plan rev N: <what changed>`. The review pins that commit, and
  `git log -p -- rows/<ID>/plan.md` is the revision history.
- **What changed and why.** The remediation appends a table to the review file it answers:
  finding id, adopted or rejected, the section changed, and the reason for each rejection. A
  repeat review reads that table and `git diff <pinned commit> -- <plan>`.
- **Older plans.** A "Rev N changes" table from before this rule can still override text in the
  body. The row's own thread folds it at the next revision: it updates each section the table
  touches, deletes the superseded text, then deletes the table. Deleting a table without that
  fold leaves stale text that reads as current.

### Batches of small audit rows

S3 and S4 rows of the external follow-up audit run in batches of up to 8 rows from one area (Eric,
2026-12-22). A batch shares one thread, cleverly-tmle branch, review and PR. [handoffs/batches.md](../handoffs/batches.md)
says which batches share files. Claim one in its own file, `handoffs/batches/<letter>.md`, not row by
row.

- Confirm each finding against current main first. Docs rows skip the plan as
  usual. The batch's fix rows share one short plan, a section per row, with one plan review.
- Every row keeps its ID, its own commit and its own acceptance checks. The review reads each row
  against its scope, and the PR body lists every row with its evidence.
- S1 and S2 rows never join a batch. A row that turns out to need a study, a changed statistical
  rule, a rerun or a changed fitted result leaves the batch, gets its own thread, and does not
  hold up the rest.
- Close all rows of the batch in one plans PR, right after the merge, and delete the batch's file in it.

## Roadmap items and IDs

- An open item has a section in cleverly-tmle `docs/roadmap.md`; its ID and anchor never change.
  New items and edits go through a normal cleverly-tmle PR.
- `python tools/plans.py new-row X --title "..." --owner "..."` (or `F`, or `Fix`) opens a row under the next free
  number. X is a roadmap item, F a future investigation, Fix-N a fix row.
- Land that PR at once, before the plan. The number is yours when it merges; until then, use it
  nowhere outside `rows/<ID>/`. If another PR took the number first, yours conflicts on `row.md`: on
  your branch, outside a merge, run `python tools/plans.py renumber <ID>`, commit, then merge main.
- `<ID>-F<n>` is a confirmed finding of an audit row, fixed inside that row (`rows/<ID>/fixes/F<n>/`,
  which also holds its progress and handoff).
- A delivered item leaves `docs/roadmap.md` in the PR that delivers it and joins the
  delivered-items page there.

## Working in this repo

- Every change goes through a plans PR from your branch, merged by you when `plans-check` is green.
- Pull before editing. Keep commits small.

### Row files

Each fact about a row has one file, so PRs on different rows never edit the same lines.
`python tools/tracker.py` builds every shared list from them. Nothing generated is committed to
`main`.

| file | holds |
| --- | --- |
| `rows/<ID>/row.md` | `title`, `status`, `owner` (`none` when free), `next`, `hold` when the row is [on hold](#holds), and a `## Log` |
| `handoffs/batches/<letter>.md` | a batch's rows, shared files, owner and status |
| `queue/<n>.md` | a local Study queue item; a new one takes the number `tracker.py` prints |
| `archive/closed/<date>-<ID>.md` | a closed row, written by `close-row` |

- Each header value stays on one line, and its links are relative to the file.
- `status` and `next` show the current state. History goes in the log: one dated line for a claim, a
  decision, a merge or a close, newest last. Smaller steps go in `progress.md`.
- `priority: S1` to `S4` ranks an audit row (`S3.1` goes before a plain `S3`). A `fix:`, `scaling:` or `feature:` line is the row's
  entry in that ranked table, its cells separated by ` | `; copy the shape from another row.
- `order` is the number older notes use for a row. New rows have none.
- An event that belongs to no row goes where [the next table](#where-a-fact-goes) says, not in a log.
- Do not list row states in a shared page. When one page must hold entries from many rows, give each
  entry its own file and generate the page.

### Where a fact goes

This repo is the shared memory of every agent. A fact another session needs is written here, once:

| fact | home |
| --- | --- |
| state, decisions and next step of a row | its files under `rows/<ID>/`, `row.md` first |
| a decision of Eric's that binds more than one row | [decisions.md](decisions.md), or the rule it changes |
| a rule or a lesson about how to work | the guide file for that subject; edit the rule and delete the old text in the same PR |
| a limit or trap of a machine or tool | [environment.md](environment.md) |
| how the library behaves or is tested | cleverly-tmle's docs |

An agent's private memory (a project's memory, a tool's notes) holds only what concerns
running that tool and means nothing to another agent, such as thread ids. It never holds a rule,
a decision, a finding or a row's state. Do not record what git history, a closed row's archive or
a linked file already says.

## Keeping row files current

The row files are the only state another session sees, so they must be current at
every pause, not only at the end of a row.

- **Same step.** The step that changes a row's state also lands its `row.md`, in a plans PR
  the session merges before it goes idle: a claim, a PR opened or merged, a part or study
  finished, a run launched, stopped or relaunched, a queue status checked, a handoff written. A
  commit that only exists on a branch has not updated the row.
- **No plans work parked on a branch.** A plans branch with commits not in `main` has an open
  plans PR, merged once `plans-check` is green, without waiting for the row to finish.
- **Name what you push.** Every cleverly-tmle branch that holds work (code, results, a part
  branch, a runner's branch) is named in the row's files, and every open cleverly-tmle PR in the
  row's status. The PR's title, body or branch names the row ID, and the row's status
  names the PR number once it merges.
- **Pin the commit.** Write a branch as `` `branch` @ <sha> `` (or `` `branch` (<sha> ``) when
  its state matters; when the branch moves, the row's status and the pin move with it.
- **Date queue statuses.** Each Study queue status carries the date it was last checked
  (`checked 2026-11-28`): at least every two days for running items, every four for the others.
- **Resuming after a pause.** First read the open "TRACKER drift" issue and fix what it lists for
  your row.

The `tracker-drift` workflow runs `tools/tracker_drift.py` every three hours, checks each rule
above against git and GitHub in both repos, ignores anything younger than six hours, and keeps one
open issue titled "TRACKER drift" with a line per finding; the issue closes itself on a clean run.
An open issue dated more than a day ago means the workflow itself is broken: fix that first.
The coordinator sends each finding to the thread that owns the row, or fixes it in a plans PR when
none does. A finding that is not drift is fixed in the script, with a test, not waived in the row.
The plans session hooks also stop a turn that ends with plans changes uncommitted or unpushed,
but only in sessions opened in the plans repo.

## Holds

Agents see each other only through this repo, so a stop travels in the row's file, never in a message that Eric has to
carry.

- **Set.** A review with a blocker, or Eric, adds `hold: <what must wait, and the file that says why>` to the row's `row.md`,
  with a log line, in the plans PR that lands the review. This applies to a row that someone else owns too.
- **Obey.** Fetch and read `row.md` on `main` at the start of each step, and right before every launch, results PR and merge.
  While `hold:` is there, launch no run and merge no cleverly-tmle PR of the row. A run already going may finish.
  `tools/study_vm.py` and `close-row` refuse a held row, and the `row-hold` check in cleverly-tmle
  fails its pull request. That check needs the row ID in the title, the branch or a `Row:` line of the body. Label a VM run with its row ID first (`x315-...`), or the launcher
  cannot check it.
- **Answer.** The owner fixes the findings, records the answers in the row's folder, and sets the status to "waiting for independent review"
  with the commit. The hold stays.
- **Clear.** The reviewer, a fresh session that repeats the review, or the session that [checks its findings](#early-challenge)
  deletes the `hold:` line when no blocker is left.

A review with no blocker sets no hold. It adds a log line that says which findings must be fixed before which step.

## Working habits

- If a permission check denies a command, stop and report it. Never retry a variant, and never
  run the denied action for another agent or session.
- No loose ends: finish, hand off in writing, or open a row for what remains.
- Put no model identifiers in cleverly-tmle code, docs, commit text or PR text beyond the trailers
  the harness requires.
- After a push, check that `git ls-remote origin <branch>` shows your commit. On a detached HEAD
  `git push origin <branch>` pushes nothing new and still reports success.

## Reading context

Every byte a session reads stays in its context until the context is summarized, and a summary
loses detail a later step may need. Read what the step uses, and leave the rest on disk.

- **Long files by section.** Plans, progress files, reviews, cleverly-tmle `docs/roadmap.md`,
  `docs/architecture-invariants.md`, `docs/development/method-benchmarking.md`,
  `tests/canonical/provenance-revisions.md` and `archive/tracker-history.md` run from 20 KB to
  350 KB. List the headings (`grep -n '^#' <file>`), then read the sections the step needs with
  a line range. A review still reads every section it judges.
- **Current state, not history.** Start a `progress.md` at its "Current state" section and read a
  dated entry only when that section points to it.
- **Data files.** Never print an evidence or canonical data file (`.jsonl`, `.csv`, `.parquet`,
  `.gz`, a large `.json`): several are 30 MB to 90 MB with one record per line. Read them with a
  script that prints the counts or rows the step needs. Search with `grep -l` or a path filter
  before printing matching lines.
- **Command output.** Redirect a long command to a file, check `$?`, then read only the failing
  part (`grep -n -m 40 -E 'FAILED|ERROR|Traceback' <log>` and the lines around it). For targeted
  pytest runs add `--tb=short -rfE`: the repo's `-ra` default also lists every skipped test.
- **CI logs.** Read a failed job with `gh api repos/<owner>/<repo>/actions/jobs/<id>/logs`
  piped through `grep -E 'FAILED|ERROR|Error'` or `tail -150`, not the whole log.
- **Waiting.** Wait on an event or one long blocking check, not frequent polls. A check prints one
  short status line: whether the process is alive, replicates or checkpoints done out of the
  total, and the last line of the log.
- **Batching.** Send independent tool calls together. Do not re-read a file or re-derive a
  decision already in context.
- **Subagents.** Use one for each review, and otherwise only to keep bulky reading out of the
  thread or to run independent work in parallel. Give it paths, commits and settled decisions. It
  writes its detail to a file and returns the verdict, the findings and the path.
- **Messages.** Message another thread only when it must act, once per outcome: each message makes
  it re-read its whole context.

## Closing a row

The PR that finishes a row (or the first plans PR after its cleverly-tmle merge) runs
`python tools/plans.py close-row <ID>`, which:

1. writes `archive/closed/<date>-<ID>.md`: completion date, title, cleverly-tmle PRs, the plans commit
   that last held the row's files, and the row's state, queue items and log;
2. deletes the row's files (`rows/<ID>/`, its queue items and its handoff). It stops first if a live
   file still names one of them. An audit row first moves the evidence its findings cite to
   `external-review/library-audit-2026-12-06/evidence/<ID>/`;
3. prints every `Scratch:` line in those files. The closing thread deletes each folder that still
   exists, and the row's worktrees, or asks the local thread to for the local machine
   ([scratch and caches](studies.md#scratch-and-caches)).

It closes the whole ID. When one part of an ID stays open (as X11's row 63b does), edit
`row.md` down to the open part and keep the files. On a row with thousands of files it takes a minute
or two. Read an archived file with `git show <commit>:<path>`, using the
commit `python tools/tracker.py --closed` lists.

## Branches

The `branch-hygiene` workflow runs `tools/branches.py` every Monday at 06:30 UTC on both repos. It
deletes a branch when no open pull request uses it, no live plans file or keep list names it, and
either its work is done (its tip is in `main`, ended a closed pull request, or every file it
changed reads the same on `main`; after 3 days without a push) or it has had no commit or push for
14 days. It writes each deleted tip to `refs/archive/branches/<branch>/<date>` first. Both repos
delete a pull request's branch when it merges. cleverly-tmle's `docs/development/pull-requests.md`
("Branches") states the same rules for contributors outside this project.

- While a branch is still needed and may sit idle (a runner's results branch, a part branch, a
  local Study queue branch, a branch a handoff resumes from), name it in the row's files: the
  brief, `progress.md`, `row.md` or the handoff. The name protects it until `close-row`
  deletes those files. A brief that lets the runner pick the name gives a template with a fixed
  prefix (`band-wave2/$SHARE`, `x6/<shard>`, or `claude/x94-sd-run-<k>` when the last segment
  names the row), which protects every branch under that prefix; a numbered run can be written
  `claude/x6-a2-shard-1..4`. A runner's results branch in this repo, named the same way, may hold
  row data under `rows/` unmerged; notes (Markdown), code and anything outside `rows/` on it still
  go through a plans PR.
- A branch no open row owns but that must stay goes in `tools/branch-keep.txt`, with a reason.
  Contributors without access to this repo use `.github/branch-keep.txt` in cleverly-tmle;
  the job reads both.
- To bring a deleted branch back, run the workflow by hand with `restore_repo` and
  `restore_branch`, or `python tools/branches.py restore --repo <owner/name> --branch <name>`
  with a token. Then name it in your row's files or push to it.
- A run fails, and deletes nothing, when more than 40 branches are stale; check its list, then
  dispatch it with a larger `max_delete`. GitHub emails the repo owner when a scheduled run fails.
- Pruning cleverly-tmle needs the `TMLE_BRANCH_TOKEN` secret in this repo (a fine-grained token
  for esbraun/cleverly-tmle with Contents read and write and Pull requests read), which only Eric
  can create and renew. Without it the cleverly-tmle job only lists, and the scheduled run fails
  so the gap is seen.

## Conflicts and merges

The thread that owns a PR drives it to merged, in dependency order.

- **Conflicts.** Merge main into your branch when GitHub shows a conflict or a failing check needs
  it, never just to refresh: that restarts CI. A conflict on `TRACKER.md`,
  `handoffs/batches.md` or the frozen archive files means an old habit: take main's version and put
  your change in the [row files](#row-files). Keep both sides' intent: combine the two changes rather than picking one, read the test
  that each side added, and keep a test only the other side removed out on purpose. Run the
  targeted tests for the files that conflicted, then push. Anyone may resolve an idle owner's
  conflict the same way and tell that owner.
- **Merge only on a finished green run.** Every CI job on the current head finished green (running,
  queued or cancelled is not green), and the PR shows no conflict. On 2026-12-07 about fifteen PRs
  merged before their runs finished, and main went red. Eric sometimes merges a PR himself before CI
  finishes; its thread then checks main CI and fixes what is red.
- **Merge commits.** Merge cleverly-tmle PRs with `merge_method=merge`. If a squash slips through,
  fetch `refs/pull/<n>/head` and land a no-diff `git merge -s ours` of it, as its own merge
  commit, so the commits that study records name are back in main's history.
- **Red main comes first.** A failed run on main opens a `Red main: ...` issue in cleverly-tmle.
  [Runs on main](#runs-on-main) says who picks it up. The thread that takes it opens one small fix
  PR (taking an owner's fix commit when one exists) and tells the coordinator; other threads hold
  their merges until it lands, then merge main into their branch.
- **CI capacity.** Both repositories share one account's pool of about twenty Actions jobs, so
  `plans-check` waits behind cleverly-tmle CI. Push to an open PR in batches. "CI profiles and the
  runner budget" in cleverly-tmle's `docs/development/testing-strategy.md` is the policy: what a
  PR runs and when to label it `full-ci`. A main run shown as cancelled was replaced by a newer
  merge; it is not stuck.
- **Refused merges.** If a permission check refuses a merge, do not retry a variant. Say so once
  and ask the coordinator, which has the local thread run the exact `gh api` command; an agent
  without a coordinator asks Eric.

## Runs on main

A PR verifies the library and the studies it changes. The rest runs on main (cleverly-tmle #1244):

| run | when | issue it opens when it fails or times out |
| --- | --- | --- |
| `ci push` | each merge | `Red main: ci push run` |
| `ci full`: every interpreter, the newest releases, the whole property differential | daily | `Red main: ci full run` |
| `verification`: every cell of the largest studies | weekly, Sunday, when something it reads changed | `Red main: verification run` |

- **Who looks.** The coordinator lists these issues in its hourly check. An agent with no
  coordinator lists them when a session starts, and before it merges:
  `gh api "repos/esbraun/cleverly-tmle/issues?state=open&per_page=100" --jq '.[] | select(.title | startswith("Red main")) | [.number, .title, .updated_at] | @tsv'`.
- **Who fixes.** The thread whose merge caused it. When that is unclear or the thread is gone, the
  coordinator starts one; with no coordinator, the agent that saw the issue takes it. Comment on
  the issue to claim it, so that two agents do not fix one failure.
- **How.** Open the run the issue links and read the failed job. Find the cause among the merges
  since the last green run of that kind, and fix it in one small PR. Rerun the failed kind on main
  after the merge (`gh workflow run ci.yml --ref main -f profile=full`, or `gh workflow run
  verification.yml --ref main`). The green run closes the issue; do not close it by hand. A study
  whose verdict moved follows [studies](studies.md): never change a threshold to get green.
- **A run that never ran.** A dropped schedule reports nothing. So a merge starts a `full` run when
  main has had none for 26 hours, and each `ci` run on main opens the `verification` issue when none
  has passed in 8 days. With no merges, neither check runs: an agent that resumes work after a
  quiet week starts both runs by hand.
- **Releases.** The tagged commit needs a green `full` run and a green `verification` run.

## Handoffs

Every row is handoff-ready at all times: a fresh agent must be able to resume from the pushed
branch and the plans files alone. Commit and push after each meaningful step (a passing test, a
finished stage or fix, a review remediated, a checkpoint written), and never hold uncommitted or
unpushed work across a wait.

The "Current state" section at the top of `rows/<ID>/progress.md` is the standing handoff note.
The row's thread rewrites it and lands it through a plans PR in the same step that changes any of
its lines. It holds:

- **State:** the phase and what the row waits on, in two to four sentences;
- **Branches:** each branch with commits, as `` `branch` @ <sha> ``, all pushed;
- **Open PRs:** each one with its CI state;
- **Running jobs:** where each one runs, its command or queue row, where its output and
  checkpoints are pushed, and a `Scratch:` line naming its folders outside the repo;
- **Open decisions:** questions waiting on Eric, and the default being worked on;
- **Next step:** the first concrete action a fresh agent takes.

When a session is restarted on purpose (at a merge, a long wait or a finished phase), the thread
first pushes every branch, copies `handoffs/TEMPLATE.md` to `handoffs/<ID>.md`, fills every section
("none" where empty), and lands it through a plans PR. The fresh session verifies the recorded
state against git and GitHub (they win), restores PR subscriptions and timers, relaunches
resumable runs, and continues with "Next steps". A handoff is deleted when its row closes.

A fix thread of an audit row (`<ID>-F<n>`) writes its handoff to
`rows/<ID>/fixes/F<n>/progress.md` instead (audit plan section 5).

## Releases

A cloud thread prepares and merges the release PR (`docs/development/releases.md` in
cleverly-tmle). The local thread then pushes the annotated tag `v0.2.N`, approves the `pypi`
environment and creates the GitHub release, whose body is the notes file without its H1: the cloud
is refused all three. Eric's standing permission covers the whole release, with no per-step
approval. Release notes skip the examples. Docs deploy on a release or a manual Pages run, not on
a merge. A stalled Pages deploy blocks retries of the same SHA; dispatch it from a newer main
commit.

## External reviews

`external-review/` holds whole-library reviews by reviewers outside the project and their
triage; its `README.md` says how a review runs and is followed up. A finding becomes a fix row
when the triage confirms it. Two run as TRACKER rows instead: the 2026-12-06 adversarial library
audit (X145 to X183, by its own plan in `external-review/library-audit-2026-12-06/README.md`) and
the 2026-12-19 follow-up audit (X186 onward).
