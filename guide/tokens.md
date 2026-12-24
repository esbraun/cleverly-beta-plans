# Token budget

Why the token rules exist and where each one lives. Measurements and settings of one tool stay in
that tool's own notes.

## Where the tokens go

Every model request re-sends the whole conversation, so each tool call costs more as the context
grows. Prompt caches make the re-reading cheaper, and expire when unused. Row threads dominate the cost.
A new session starts with its tool's prompt, its instructions and its memory, and pays for them on
every call. That is why private memory stays small ([where a fact goes](process.md#where-a-fact-goes)).

## Rules in force

| rule | home |
| --- | --- |
| A row runs as phase threads (plan, implementation, studies, PR) with a handoff between | [process.md](process.md#phase-threads) |
| Runners check once an hour with `tools/wait_run.py`, which pushes checkpoints itself | [studies.md](studies.md#runner-briefs) |
| Runners message the row thread once, when the run finishes or fails | [studies.md](studies.md#the-path-of-a-study) |
| A runner stays on the runner model of [rules.md](rules.md#models-and-effort); a smaller model is not on trial | Eric, 2026-12-21 |
| Subagents wait on background runs in foreground steps of at most 4 minutes | [step-prompts.md](step-prompts.md#0-shared-preamble) |
| Read long files by section; one status line per check; subagents return a verdict and a path | [process.md](process.md#reading-context) |
| A repeat review is narrow: the previous review, its remediation table and the diff since | [process.md](process.md#repeating-a-review) |
