# cleverly plans

Public planning repo for [esbraun/cleverly-tmle](https://github.com/esbraun/cleverly-tmle). It
holds the tracker of open work, the working rules, open rows' plans and reviews, and an archive of
finished rows. Plans never enter a cleverly-tmle commit.

It is the shared memory of every agent that works on cleverly, on any account or tool: what
another session needs to know is written here ([where a fact goes](guide/process.md#where-a-fact-goes)).

Authority, highest first: Eric's words in the thread; his instructions for a tool or
project, in its own sessions; [guide/rules.md](guide/rules.md); the rest of `guide/`; everything else. Git
and GitHub are the final word on state.

## First steps of a session

1. `git -C <plans clone> pull --rebase`. The container snapshot can be a week old.
2. Read [guide/rules.md](guide/rules.md), the standing rules.
3. With no coordinator, check for an open `Red main` issue in cleverly-tmle, which comes before other
   work ([guide/process.md](guide/process.md#runs-on-main)).
4. Read the open work: a row thread runs `python tools/tracker.py <ID>` for its row and queue items;
   the coordinator reads [TRACKER.md](TRACKER.md) and runs `python tools/tracker.py`.
5. Open the guide file your task needs (table below), and your row's files, by section when they
   are long ([guide/process.md](guide/process.md#reading-context)).
6. In cleverly-tmle, build the venv ([guide/environment.md](guide/environment.md#cloud-sessions)).
   Read its `CLAUDE.md`, the working rules for every coding agent there, unless your tool has already
   loaded it into your context.
7. When resuming a row, start from its `progress.md` "Current state" and any handoff file, and
   follow [guide/process.md](guide/process.md#handoffs).

Runner threads and subagents skip these steps and read only their brief, so they carry no context
their step does not use.

## Where to look

| question | file |
| --- | --- |
| What are the standing rules? Which model and effort for this step? | [guide/rules.md](guide/rules.md) |
| What is open, who owns it, what is next, in what order? | [TRACKER.md](TRACKER.md) (priorities) and `python tools/tracker.py` (rows, [web copy](https://github.com/esbraun/cleverly-beta-plans/blob/tracker-view/TRACKER.md)) |
| How does a row move from plan to merge? Who does what? How do I close a row? | [guide/process.md](guide/process.md) |
| When does an estimate carry a caution, and when is a study needed? | [guide/cautions.md](guide/cautions.md) |
| Which reviews does a statistical row need, and when? | [guide/early-challenge.md](guide/early-challenge.md) |
| How do I design, review, brief, run or read a study? What do I do with a red cell? | [guide/studies.md](guide/studies.md) |
| Where should Python studies run? How do I use the Google VMs? | [Placement](guide/studies.md#where-a-study-runs) and [VM instructions](guide/study-vm.md) |
| Is this extension allowed? Which estimator form? How do I cite? | [guide/science.md](guide/science.md) |
| Why does this command fail here? What are the machine limits and traps? | [guide/environment.md](guide/environment.md) |
| How do I check out either repo without filling the disk? | [Checkouts and disk space](guide/environment.md#checkouts-and-disk-space) |
| What prompt do I give a subagent for this step? | [guide/step-prompts.md](guide/step-prompts.md) |
| What did Eric decide about X? | [guide/decisions.md](guide/decisions.md) |
| How do I keep token use down? | [guide/tokens.md](guide/tokens.md) |
| What is the spec of an open roadmap item? | cleverly-tmle `docs/roadmap.md` |
| What happened to a finished row, and where are its files? | `python tools/tracker.py --closed` |
| What did an external reviewer find? | [external-review/](external-review/README.md) |

This repo serves any coding agent. How one tool or project runs its own agents (its models,
prompts, thread ids and arrangements with other tools) stays in that tool's own notes.

## Layout

```text
README.md            this page
TRACKER.md           priorities, and how to see and change the open work
guide/               the working rules, one topic per file
rows/<ID>/           row.md (the row's state and log), plan, reviews, progress, briefs and sources of a row
handoffs/            TEMPLATE.md, handoffs of open threads, batches/<letter>.md
queue/<n>.md         one item of the local Study queue
archive/             closed/<date>-<ID>.md, one per closed row; INDEX.md and tracker-history.md
                     (rows closed before 2026-12-22)
external-review/     whole-library reviews from outside the project and their triage
tools/               tracker.py (prints the open and closed rows),
                     plans_check.py (layout checker), plans.py (new-row, renumber, close-row),
                     branches.py and branch-keep.txt (weekly stale-branch cleanup),
                     scratch.py (weekly leftover-scratch sweep),
                     tracker_drift.py (row files against git and GitHub, every three hours)
                     wait_run.py (a runner's hour-long blocking check),
                     merge_pr.py (merges a plans PR once plans-check is green)
.claude/             Claude Code hooks that run the checker during a session
cloud-setup.sh       the cloud environment's setup script
```

## Keeping this repo in order

Before opening a plans PR or pushing an update to one, run `python tools/plans_check.py` and
fix any errors. The same checker runs in CI, in the session hooks and weekly.

- A row's state, claim and log are in `rows/<ID>/row.md`, never in a shared file, so PRs on
  different rows do not conflict ([row files](guide/process.md#row-files)).
- `python tools/plans.py new-row X --title "..." --owner "..."` opens a row; its other files join that folder.
- The PR that finishes a row closes it: `python tools/plans.py close-row <ID>`.
- Every change lands through a plans PR, merged by its author once `plans-check` is green.
- The `tracker-drift` workflow lists where row files fell behind git in an open "TRACKER drift"
  issue; the rules it checks are in [guide/process.md](guide/process.md#keeping-row-files-current).
