# X106 G1 runner brief: wall-time cells T1, T2

Mechanical brief for a run-only thread (study-runner rules, plan 2.2), after the memory cells of
`runner-brief.md`. Owner: thread "Bound refuter memory and add refit preview". Plan:
`rows/X106/G1/comparison-plan.md` rev 2.1 (wall time: candidate over baseline upper 95% bound at
most 1.05). If anything fails or differs from this brief, stop and report.

Why a runner: the owner's pilots (`evidence/2026-11-20/owner/pilot-T1.jsonl`,
`pilot-T2.jsonl`, 5 pairs each on a 4-core container, clean candidate worktree) give ratios
1.027 and 0.965 with run-to-run spread near 10%, so the count rule asks for more pairs than the
owner thread can run while it keeps working: T1 about 330 pairs (about 10 s each), T2 about 50
pairs (about 190 s each). The owner's N1 pilot passed (wall 1.010, RSS 0.709).

## Setup

As `runner-brief.md` steps 1 to 6 (same base `1e784e971`, same candidate `40d276caa`, same
harness from cleverly-beta-plans main). If the memory cells' setup is still in place, reuse it.

**Run nothing else on the machine while a T cell runs**: no other driver, no test run, no build.
One driver at a time. Wall time is the measured quantity.

## Runs

| cell | pilot | budget per process (s) |
| --- | --- | ---: |
| T1 structural subset 100k R=20 | `python H/drive.py T1 5 T1-pilot.jsonl 120 0` | 120 |
| T2 banded placebo 100k R=20 | `python H/drive.py T2 5 T2-pilot.jsonl 300 0` | 300 |

After each pilot: `python H/analyze.py <cell>-pilot.jsonl wall 1.05`. It prints `count rule n`.
If it prints REVISE, or n times the pilot's mean pair time exceeds 4 hours, stop and report.
Otherwise run `python H/drive.py <cell> <n> <cell>-main.jsonl <budget> 100`, then
`python H/analyze.py <cell>-main.jsonl wall 1.05` and record its output verbatim.

Every pair must print `values bitwise on every pair: True`; if not, stop and report (a G1
failure). A censored or errored process is recorded as is and not re-run; more than one censored
process in a cell: stop and report.

## Deliverables

Commit the `*.jsonl`, the analyze outputs and `environment.txt` to cleverly-beta-plans branch
`claude/x106-g1-runs` (the memory cells' branch) under
`rows/X106/G1/evidence/2026-11-20/runner/`. Open no PR. Report the commit and each analyze output
to the owner thread through the coordinator.
