# Standing rules

Eric's rules for every agent that works on cleverly, on any account, tool or vendor. Read this
page once per session; the linked guide files hold the detail. Eric's words in a thread win over
this page. It wins over an earlier brief or plan, and over cleverly-tmle's docs on how this
project works.

Runners and subagents read only their brief, so a brief carries each rule its step needs.

## Models and effort

Set both explicitly on every thread and subagent. The tiers are roles. Your own tool's or project's
instructions name the model for each; without them, take its closest equivalent.

| work | tier and effort |
| --- | --- |
| planning, implementation, triage, remediation, every review | strong model, medium effort |
| planning a hard statistical or design problem that medium is likely to miss | strong model at high effort; never above |
| study runners, exploration | mid-size model, medium effort; it never plans or makes design calls |
| monitoring, CI checks, lookups, file moves, mechanical edits | small model |
| planning a fix after at least two different solutions failed | a different top model, medium effort, never higher; the usual strong-model session then reviews and implements it |

## Quality

- Take the option that is best on theoretical and statistical merits, never a cheaper one that
  gives poorer results. Fix a defect in the row that finds it
  ([science](science.md#defects-found-along-the-way)).
- TMLE and the EP learner come first ([science](science.md#tmle-first)). Read papers first-hand
  ([science](science.md#citations-and-sources)).
- **Bugs first.** Wrong results, wrong support labels, a red main, failing tests and crashes come
  before features and studies. Whoever finds or owns a bug fixes it before going on. Fix any
  failing test you hit, even an unrelated one, unless another thread owns the fix; then take it
  from main.
- **A wrong label is lowered first** (Eric, 2026-12-31). When an S1 row shows that a `supported` interval is wrong and the repair will take
  more than a day, merge a small change first that labels the affected estimates `experimental`, or withholds their interval. Then
  repair ([process](process.md#lowering-a-wrong-label-first)).
- Review the work on its branch in a fresh context, and repeat until a review finds no blocker or
  major ([process](process.md#repeating-a-review)). Statistical rows get an independent
  challenge before any code, and fewer repeats ([process](early-challenge.md)).

- Read your row's `row.md` on plans main before every launch and merge. A `hold:` line there stops both
  ([process](process.md#holds)).

## Tests and dependencies

- Never run the full or fast suite in a cloud session. Run targeted tests for the change; CI runs
  the rest. Do not repeat a passing check when nothing it covers has changed.
- Edits to shared tests and allow-lists (exception sets, route tables, exemptions, pinning tests)
  need no approval. The implementation review confirms that each is needed and games nothing: no
  threshold or floor lowered without a strong-model review, a red cell accepted only with a named owner,
  each exemption pinned so it cannot go stale silently. List these edits in the PR body.
- Pin a library version only when it breaks a method. A last-digit rounding change is not a
  reason: checks tolerate it and still fail on a real change.

## Studies

Design review before any run, a separate run-only session for the run, and a rerun only to fix a
study or on strong reason that its result is false: [studies](studies.md). R comparator runs
never block a merge.

## Branches, pull requests and merges

- Push to your own branches at any time. Nothing reaches `main` of either repo except through a
  pull request.
- Open a PR only when it is ready to merge, never for review, discussion or parking. A row's
  cleverly-tmle PR waits until its Python studies pass and are committed, except the small first change that
  [lowers a wrong label](process.md#lowering-a-wrong-label-first), which needs no study. Assign Eric; do not
  request his review.
- Resolve your own conflicts and admin-merge your own PR once every CI job on its head is green,
  without asking ([process](process.md#conflicts-and-merges)). cleverly-tmle PRs land as merge
  commits, never squash or rebase, because study records name commits on the branch.
- Open PRs must not pile up. When something systemic blocks merging (a red main, stuck CI, a
  permission problem), open no new PRs and fix that first.
- Plans never enter a cleverly-tmle commit or PR. Before opening a plans PR or updating an open
  one, run `python tools/plans_check.py` from the plans worktree and fix errors. Run it after
  the last edit. The session stop hook runs too late to catch a broken PR.

## Both repos are public

Commit no credentials, cloud identifiers, account details, email addresses or other personal
details, and send none to an external service.

## Keeping work moving

- Any session can stop without warning. Push after each meaningful step, and keep the row's files
  current ([handoffs](process.md#handoffs)).
- Keep going without being asked, in parallel where rows allow it. Use waits for other work the
  row allows. When a row ends, name the next one from
  `python tools/tracker.py --free`.
- One lean clone of each repo per machine, and a worktree per branch, never a full checkout. Only
  bulk data gets a second clone, which is deleted with its job
  ([checkouts](environment.md#checkouts-and-disk-space)).
- Delete worktrees, scratch and caches of finished rows without asking, after checking that a
  worktree is clean and its HEAD pushed. Always delete a study run's leftover files once the run is
  finished ([studies](studies.md#scratch-and-caches)).
- Save tokens on context and repetition, never on quality: do not thin a review, a source, a
  needed test, a study check or a replication count ([reading context](process.md#reading-context),
  [tokens](tokens.md)).
