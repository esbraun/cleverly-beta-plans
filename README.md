# cleverly plans

Public planning repo for [esbraun/cleverly-tmle](https://github.com/esbraun/cleverly-tmle). It
holds the tracker of open work, the working rules, open rows' plans and reviews, and an archive of
finished rows. Plans never enter a cleverly-tmle commit.

It is the shared memory of every agent that works on cleverly, on any account or tool: what
another session needs to know is written here ([where a fact goes](guide/process.md#where-a-fact-goes)).

Authority, highest first: Eric's words in the thread; his Claude project instructions, in that
project's sessions; [guide/rules.md](guide/rules.md); the rest of `guide/`; everything else. Git
and GitHub are the final word on state.

## First steps of a session

1. `git -C <plans clone> pull --rebase`. The container snapshot can be a week old.
2. Read [guide/rules.md](guide/rules.md), the standing rules.
3. With no coordinator, check for an open `Red main` issue in cleverly-tmle, which comes before other
   work ([guide/process.md](guide/process.md#runs-on-main)).
4. Read the parts of `TRACKER.md` your task needs: a row thread reads its row's line, its Study
   queue items and the IDs line; the coordinator reads everything but the log.
5. Open the guide file your task needs (table below), and your row's files, by section when they
   are long ([guide/process.md](guide/process.md#reading-context)).
6. In cleverly-tmle, build the venv ([guide/environment.md](guide/environment.md#cloud-sessions)).
   Claude Code loads its `CLAUDE.md` into a cloud session on its own. Read the file only when it is
   not already in your context, as in a local session started in the plans clone.
7. When resuming a row, start from its `progress.md` "Current state" and any handoff file, and
   follow [guide/process.md](guide/process.md#handoffs).

Runner threads and subagents skip these steps and read only their brief, so they carry no context
their step does not use.

## Where to look

| question | file |
| --- | --- |
| What are the standing rules? Which model and effort for this step? | [guide/rules.md](guide/rules.md) |
| What is open, who owns it, what is next, in what order? | [TRACKER.md](TRACKER.md) |
| How does a row move from plan to merge? Who does what? How do I close a row? | [guide/process.md](guide/process.md) |
| How do I design, review, brief, run or read a study? What do I do with a red cell? | [guide/studies.md](guide/studies.md) |
| Where should Python studies run? How do I use the Google VM fallback? | [Placement](guide/studies.md#where-a-study-runs) and [VM instructions](guide/study-vm.md) |
| Is this extension allowed? Which estimator form? How do I cite? | [guide/science.md](guide/science.md) |
| Why does this command fail here? What are the machine limits and traps? | [guide/environment.md](guide/environment.md) |
| How do I check out either repo without filling the disk? | [Checkouts and disk space](guide/environment.md#checkouts-and-disk-space) |
| What prompt do I give a subagent for this step? | [guide/step-prompts.md](guide/step-prompts.md) |
| What did Eric decide about X? | [guide/decisions.md](guide/decisions.md) |
| How do I keep token use down? What is on trial? | [guide/tokens.md](guide/tokens.md) |
| What is the spec of an open roadmap item? | cleverly-tmle `docs/roadmap.md` |
| What happened to a finished row, and where are its files? | [archive/INDEX.md](archive/INDEX.md) |
| What did an external reviewer find? | [external-review/](external-review/README.md) |

## Layout

```text
README.md            this page
TRACKER.md           open work only
guide/               the working rules, one topic per file
rows/<ID>/           plan, reviews, progress, briefs and sources of a row
handoffs/            TEMPLATE.md and handoffs of open threads
archive/             INDEX.md (finished rows, newest first) and tracker-history.md
external-review/     whole-library reviews from outside the project and their triage
tools/               plans_check.py (layout checker), plans.py (new-row, close-row),
                     branches.py and branch-keep.txt (weekly stale-branch cleanup),
                     scratch.py (weekly leftover-scratch sweep),
                     tracker_drift.py (TRACKER against git and GitHub, every three hours)
                     wait_run.py (a runner's hour-long blocking check)
.claude/             Claude Code hooks that run the checker during a session
cloud-setup.sh       the cloud environment's setup script
```

Rows open before 2026-11-11 keep their files at the root until they close: the `X91-*` files,
`x91-d-stall/`, a `separable-fallback/` folder if the separable thread adds one. `tools/plans_check.py`
lists them and accepts no new ones.

## Keeping this repo in order

These rules are enforced: `tools/plans_check.py` runs in the `plans-check` CI job on every PR, in
the session hooks, and in a weekly hygiene check.

- New row files go in `rows/<ID>/` (`python tools/plans.py new-row <ID>`), never at the root.
- The PR that finishes a row closes it: `python tools/plans.py close-row <ID>` moves its TRACKER
  row and log lines to the archive, adds its `archive/INDEX.md` line and deletes its files.
- `TRACKER.md` holds open work only. A row's status and next step show the current state; history
  goes in the log.
- Every change lands through a plans PR, merged by its author once `plans-check` is green.
- The `tracker-drift` workflow lists where TRACKER fell behind git in an open "TRACKER drift"
  issue; the rules it checks are in [guide/process.md](guide/process.md#keeping-tracker-current).
