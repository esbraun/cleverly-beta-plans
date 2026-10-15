# Handoff: <ID> (<one-line row title>)

- Written: <YYYY-MM-DD HH:MM UTC> by session <session id>
- Thread: <thread title> (<cmsg id of the thread root>)
- rtk active in the writing session: <yes: hook | yes: explicit | no>
- Reason for the restart: <merge | long wait | finished phase | other>

## State

<Two to five sentences: the phase (plan, plan review, implementation, study, review, PR, merged),
what is done, and what the row waits on.>

## Branches and commits

| repo | branch | head commit | pushed | notes |
| --- | --- | --- | --- | --- |
| cleverly-tmle | <branch> | <sha> | yes | <for example: synced with main at <sha>> |
| cleverly-beta-plans | <branch> | <sha> | yes | <plans PR #, merged or open> |

## Pull requests

| repo | PR | state | CI on head | open review threads | mergeable |
| --- | --- | --- | --- | --- | --- |
| <repo> | #<n> | <draft/open/merged> | <green/red/pending> | <count, or links> | <yes/no/conflict> |

## Runs in progress or pending

| where | what | command or queue row | branch@commit | output goes to | who relays the result |
| --- | --- | --- | --- | --- | --- |
| cloud | <study part> | `<command>` (resumable: yes/no) | <branch@sha> | <path or branch> | this thread |
| local queue | <TRACKER queue row> | <row number> | <branch@sha> | <plans path> | queue thread via coordinator |

## Waiting on the user

<Open decision cards and questions (message ids), and what each option does. "none" if none.>

## Expected relays

<Answers expected from the coordinator, the queue or the research session. "none" if none.>

## Timers and subscriptions to restore

- PR subscriptions: <PR numbers>
- send_later check-ins: <purpose and interval>

## Decisions taken since the plan

<Each decision and its reason in one line, or a pointer to the section of `<ID>-progress.md`.>

## Next steps

1. <First concrete action>
2. <...>

## Do not redo

<Work that is finished and must not be repeated, with its evidence (commit, file, log).>

## Lost or uncommitted state

<Anything that was not pushed and is gone. "none" if none.>
