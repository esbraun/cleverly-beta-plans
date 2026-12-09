# Token budget

How this project keeps model usage down, what it is based on, and what is still on trial. Eric
adopted these on 2026-12-09 ("lets try 1-4 first"). The rules themselves live in the files named
below; this page explains them and tracks the trials. Keep it current: a thread that measures a
change, ends a trial or finds a new cost updates this page in its plans PR.

## Where the tokens go

Every model request re-sends the whole conversation. Most of it is read from the prompt cache, which
is cheap per token but paid on every tool call. A cache entry expires when unused: after 1 hour
for a thread's own conversation, after 5 minutes for a subagent. The next request then re-writes
the whole context at 1.25 to 2 times the input price
([prompt caching](https://code.claude.com/docs/en/prompt-caching)).

Measured 2026-12-09, from each session's own usage records, at list price:

| thread | model | cost | context at end | largest share |
| --- | --- | ---: | ---: | --- |
| X130 row | Opus 5.5 | $622 | 361K | cache reads 46%, subagent writes 31% |
| X132 row | Opus 5.5 | $425 | 234K | cache reads 48%, subagent writes 20% |
| X131 row | Opus 5.5 | $314 | 299K | cache reads 42%, subagent writes 31% |
| X54 (l) row | Opus 5.5 | $129 | 177K | cache reads 44%, 1-hour rewrites 40% |
| X94 joint-learner row | Opus 5.5 | $110 | ~220K | cache reads 41%, 1-hour rewrites 36% |
| X94 S-d shard runner, 21.7 h | Sonnet 5.5 | $7.20 | 265K | cache reads 82% |
| X130 D shard runner, 2.3 h | Sonnet 5.5 | $0.58 | 107K | cache reads 41% |

Row threads dominate. A fresh session already starts at about 90K tokens, which is the projects
harness, the project instructions and MEMORY.md. Per million tokens, Opus 5.5 costs $0.20 to read
from cache, $5 or $8 to write (5-minute or 1-hour cache) and $20 for output. Sonnet 5.5 costs half
of each; Haiku 5.5 costs $0.01 to read for prompts up to 100K tokens
([pricing](https://platform.claude.com/docs/en/about-claude/pricing)).

## Rules in force

| rule | home |
| --- | --- |
| A row runs as phase threads (plan, implementation, studies, PR) with a handoff between | [process.md](process.md#phase-threads) |
| Runners check once an hour with `tools/wait_run.py`, which pushes checkpoints itself | [studies.md](studies.md#runner-briefs) |
| Runners message the row thread once, when the run finishes or fails | [studies.md](studies.md#the-path-of-a-study) |
| Subagents wait on background runs in foreground steps of at most 4 minutes | [step-prompts.md](step-prompts.md#0-shared-preamble) |
| Read long files by section; one status line per check; subagents return a verdict and a path | [process.md](process.md#reading-context) |
| A repeat review is narrow: the previous review, its remediation table and the diff since | [process.md](process.md#repeating-a-review) |

Environment: `BASH_MAX_TIMEOUT_MS=3600000` is set on the Default cloud environment, so one
foreground command can run up to 60 minutes. It reaches a session only when the session starts
or resumes.

## Trials

- **Hour-long runner checks.** The first runner that uses `tools/wait_run.py` with a 55-minute
  timeout reports whether its VM kept running through the long check. If it did not, studies.md's
  fallback (9-minute checks) becomes the rule, and this line says so.
- **Haiku 5.5 runners.** The model policy (Sonnet medium for runners) is in Eric's project
  instructions. The coordinator pilots Haiku on two shards of the next multi-shard study, with
  Sonnet kept for any relaunch trouble. If both shards finish cleanly, Eric decides whether to
  update the instructions.
- **Compaction window and subagent cache.** Eric set `CLAUDE_CODE_AUTO_COMPACT_WINDOW=200000`
  (compact at 200K tokens instead of 400K) and `CLAUDE_CODE_SUBAGENT_PROMPT_CACHE_TTL=1h` (1-hour
  cache for subagents) on the Default environment on 2026-12-09. They are reserved names that a
  session cannot set; change them under Project settings, environment, then the gear beside
  Default. They reach a session when it starts or resumes. Compare the next row's subagent cache
  writes (about 25% of row spend before) with X130 and X131 above. A 1-hour write costs 1.6 times
  a 5-minute one, so keep the subagent setting only if the total falls.

## Measuring

Read a session's spend with `list_events` (`kinds: ["result"]`, a small `limit`) on its session
id. The last result's `modelUsage` holds the cumulative `costUSD` at list price, plus cache reads,
cache writes (5-minute and 1-hour) and output tokens. Compare like with like: one row phase
against the same phase of an earlier row.
