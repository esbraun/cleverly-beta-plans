# X106 G1 runner brief: wall-time cell T2 (blocked, amendment 2.2)

Mechanical brief for the run-only thread that ran the memory cells and the T1 pilot. Owner: thread
"Bound refuter memory and add refit preview". Plan: `rows/X106/G1/comparison-plan.md` amendment
2.2 (wall time: candidate over baseline upper 95% bound at most 1.05, blocked pairs). If anything
fails or differs from this brief, stop and report.

**Do not run T1.** The owner runs T1's counted blocks. Run only T2.

## Setup

Reuse the memory cells' setup (base `1e784e971`, candidate `40d276caa`). Then update the harness:
`git fetch origin claude/x106-g1-wall` in cleverly-beta-plans and copy
`rows/X106/G1/evidence/2026-11-20/harness/{drive_block.py,analyze.py,measure.py}` from that branch
over your harness directory `H` (`measure.py` is unchanged; `analyze.py` now reduces a block's
arm to its median and gives the same output on one-process files).

**Run nothing else on the machine while T2 runs**: no other driver, no test run, no build.

## Runs

1. Pilot, 5 blocks (each block is 6 processes of about 190 s, so about 95 minutes):
   `python H/drive_block.py T2 5 T2-block-pilot.jsonl 300 0 3`
   then `python H/analyze.py T2-block-pilot.jsonl wall 1.05`. It prints `count rule n`.
2. If it prints REVISE, or n is above 18 (about 6 hours), stop and report. Otherwise:
   `python H/drive_block.py T2 <n> T2-block-main.jsonl 300 100 3`
   then `python H/analyze.py T2-block-main.jsonl wall 1.05`, and record its output verbatim.

Every block must print `values bitwise on every pair: True`; if not, stop and report (a G1
failure). A censored or errored process is recorded as is and not re-run; more than one censored
process in the cell: stop and report.

## Deliverables

Commit the `*.jsonl`, the analyze outputs (`*-analyze.txt`) and the drive logs to
cleverly-beta-plans branch `claude/x106-g1-runs` under `rows/X106/G1/evidence/2026-11-20/runner/`.
Open no PR. Report the commit and each analyze output to the owner thread through the coordinator.
