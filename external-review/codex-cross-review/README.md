# Codex cross-review trial

Eric approved this trial on 2026-12-23: Codex (Astra 6.3, medium effort) reviews Claude's next three
statistical changes before their PRs open. The trial asks whether Codex finds real problems that
Claude's own reviewer missed. It adds a review. It replaces no gate of
[process.md](../../guide/process.md), and no row waits for it.

| # | row | what is reviewed (cleverly-tmle) | status |
| --- | --- | --- | --- |
| 1 | X321 | `git diff e4fbbc29...c2a1d7be`, branch `claude/project-thread-h6frex` | brief ready |
| 2 | X313 | `git diff b6a1b230...837c7446`, branch `claude/project-thread-751ciw` | brief ready |
| 3 | X319 | pinned when its implementation is ready for review | waits for the row |

## How a review runs

1. A Claude session on Eric's machine makes a detached worktree of cleverly-tmle at the head commit and
   one of this repo at `main`. It runs no study or test suite there, because the machine runs the
   study queue.
2. It fills [brief.md](brief.md) and gives it to `codex exec` with a read-only sandbox, model
   `gpt-6.3-astra` and `model_reasoning_effort="medium"`. Standard input carries the brief, and the
   last message goes to a file.
3. The session lands the answer unedited as `<row>-codex.md` here, through a plans PR.
4. A Claude session that did not write the change reproduces each finding against the code. It adds a
   verdict to `<row>-verdict.md`: confirmed, partly confirmed or not a defect, the severity, and whether
   a Claude review of the same code had it. A blocker or major gets a probe or a mutation before it is
   called "not a defect".
5. Confirmed findings go to the row's owner, who fixes them in the row.

## What is counted

For each review: findings by severity, how many are confirmed, how many of those no Claude review had,
false alarms, and the minutes Codex took. After the third review, Eric decides whether to keep it.
