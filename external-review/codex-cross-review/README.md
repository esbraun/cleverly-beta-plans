# Codex cross-review trial

Eric approved this trial on 2026-12-23: Codex (Astra 6.3, medium effort) reviews Claude's next three
statistical changes before their PRs open. The trial asks whether Codex finds real problems that
Claude's own reviewer missed. It adds a review. It replaces no gate of
[process.md](../../guide/process.md), and no row waits for it.

| # | row | what is reviewed (cleverly-tmle) | status |
| --- | --- | --- | --- |
| 1 | X321 | `git diff e4fbbc29...c2a1d7be`, branch `claude/project-thread-h6frex` | [review](X321-codex.md), [verified](X321-verdict.md) |
| 2 | X313 | `git diff b6a1b230...837c7446`, branch `claude/project-thread-751ciw` | [review](X313-codex.md), [verified](X313-verdict.md) |
| 3 | X319 | `git diff ecf4ec94...f419db36`, branch `claude/project-thread-95tudv` | [review](X319-codex.md), [verified](X319-verdict.md) |

## How a review runs

1. A Claude session on Eric's machine makes a detached worktree of cleverly-tmle at the head commit and
   one of this repo at `main`. It runs no study or test suite there, because the machine runs the
   study queue.
2. It fills [brief.md](brief.md) and gives it to `codex exec` with a read-only sandbox, model
   `gpt-6.3-astra` and medium effort. Standard input carries the brief, and the last message goes to a
   file. These flags keep Codex on the local files (without them it reads GitHub instead, and Windows
   refuses its commands): `--ignore-user-config --ephemeral --disable apps --disable plugins
   -c 'approval_policy="never"' -c 'windows.sandbox="elevated"' --sandbox read-only
   -m gpt-6.3-astra --effort medium`. Before the review, a one-minute run checks that Codex reads the diff,
   loads no tool server and cannot create a file.
3. The session lands the answer unedited as `<row>-codex.md` here, through a plans PR.
4. A Claude session that did not write the change reproduces each finding against the code. It adds a
   verdict to `<row>-verdict.md`: confirmed, partly confirmed or not a defect, the severity, and whether
   a Claude review of the same code had it. A blocker or major gets a probe or a mutation before it is
   called "not a defect".
5. Confirmed findings go to the row's owner, who fixes them in the row.

## What is counted

For each review: findings by severity, how many are confirmed, how many of those no Claude review had,
false alarms, and the minutes Codex took. After the third review, Eric decides whether to keep it.

## Results so far

Severities are the verifier's. "New" means that no Claude review or row note had it.

| row | findings | Codex called blocker or major | confirmed as blocker or major | of those, new | not a defect | Codex minutes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| X321 | 8 | 7 | 1, wording of a claim | 1 | 1 | 4.2 |
| X313 | 10 | 9 | 2 | 2 | 0 | 3.8 |
| X319 | 7 | 6 | 3 | 3, see below | 0 | 6.0 |
| all | 25 | 22 | 6 | 6 | 1 | 14.0 |

- **Most findings are true and most are overrated.** Of 22 that Codex rated blocker or major, 6 are. Every
  finding points at something real in the code or text except X321's 7th, which is planned work. X313's 4th is
  also planned work, stated as a defect.
- **X313 is not a clean comparison.** Codex read it before its Claude implementation review, so "new" there means new
  against the plan and design reviews. X321 had two Claude implementation reviews.
- **X319** is new against its six plan reviews and notes. Its Claude implementation review of the same commit was not
  on main when this was written; the row thread is asked which of findings 1, 2 and 5 that review had.

## After the trial

Eric's decision, 2026-12-23: X319 runs on the local machine like the first two. If the reviews stay after the
trial, they move to Codex Cloud. What was checked for that on 2026-12-24:

- `codex exec --cloud` starts the job with the saved ChatGPT sign-in (CLI 0.175.0 or later, per OpenAI's
  [changelog](https://learn.chatgpt.com/docs/changelog)). In 0.180.0 the option that names an environment is `--env`, not
  `--cloud-env`. It is optional. A one-word
  test with `-m gpt-6.3-astra --effort medium --json` and no repository answered in 34 seconds. Its output did not name the
  model or effort that ran.
- An [environment](https://learn.chatgpt.com/docs/environments/cloud-environments) is made and published in the ChatGPT
  app. Put only cleverly-tmle in it. Its settings limit internet access and Git access. `codex exec --cloud` has no `--sandbox`, so the local read-only
  protection does not carry over.
- Before the first real review, a short test must show the commit, the model and effort that ran, that no
  connector loaded, and that nothing can be pushed. The scope and plan go into the brief, so that Codex needs no access to
  this repo.
