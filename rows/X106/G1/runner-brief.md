# X106 G1 runner brief: memory cells M1, M2, M3

Mechanical brief for a run-only thread (study-runner rules, plan 2.2). Owner: thread "Bound
refuter memory and add refit preview". Plan: `rows/X106/G1/comparison-plan.md` rev 2.1. Nothing
here is a judgement call; if anything fails or differs from this brief, stop and report.

## Setup

1. `git clone https://github.com/esbraun/cleverly-tmle && cd cleverly-tmle`
2. Baseline worktree at the G1 branch point: `git worktree add ../g1-base 1e784e971`
3. Candidate: `git fetch origin claude/x106-part-g1 && git checkout 40d276caa`
   (record `git rev-parse HEAD`; if the branch has moved, use the commit named here).
4. `python -m venv .venv && .venv/bin/pip install -e ".[all]"` in the candidate checkout.
5. Copy `rows/X106/G1/evidence/2026-11-20/harness/` from cleverly-beta-plans main to a scratch
   directory `H`. Export:
   `G1_BASE_SRC=<abs>/g1-base/src`, `G1_CAND_SRC=<abs>/cleverly-tmle/src`,
   `G1_PY=<abs>/cleverly-tmle/.venv/bin/python`, `G1_TESTS_REPO=<abs>/cleverly-tmle`.
6. Check the import switch: `PYTHONPATH=$G1_BASE_SRC $G1_PY -c "import cleverly.utils.random as r; print(hasattr(r, 'replay'))"`
   must print `False`, and with `$G1_CAND_SRC` must print `True`.

Record `nproc --all`, free memory, Python, NumPy and scikit-learn versions. Threads are pinned to 1
inside `measure.py`. Run at most `min(3, nproc - 1)` drivers at once, and never two drivers of the
same cell at once.

## Runs

Each driver line runs base and candidate in a seeded random order per pair, one fresh process per
arm. Pilot first (5 pairs, ids 0 to 4), then the counted pairs (ids from 100).

| cell | pilot | budget per process (s) | floor (bytes) |
| --- | --- | ---: | ---: |
| M1 subset point iid 1m R=20 | `python H/drive.py M1 5 M1-pilot.jsonl 1200 0` | 1200 | 90000000 |
| M2 subset point iid 1m R=100 | `python H/drive.py M2 5 M2-pilot.jsonl 3600 0` | 3600 | 450000000 |
| M3 banded placebo scalar 300k R=100 | `python H/drive.py M3 5 M3-pilot.jsonl 3600 0` | 3600 | 192000000 |

After each pilot: `python H/analyze.py <cell>-pilot.jsonl mem <floor>`. It prints the count rule's
n. If it prints REVISE, or n > 30, stop and report. Otherwise run the counted pairs:
`python H/drive.py <cell> <n> <cell>-main.jsonl <budget> 100`, then
`python H/analyze.py <cell>-main.jsonl mem <floor>` and record its output verbatim.

Every pair must print `values bitwise on every pair: True`. If not, stop and report: that is a
G1 failure. A censored or errored process is recorded as is; do not re-run it. If more than one
process of a cell is censored, stop and report.

## Deliverables

Commit all `*.jsonl`, the analyze outputs, and an `environment.txt` (setup facts above) to
cleverly-beta-plans on a new branch `claude/x106-g1-runs` under
`rows/X106/G1/evidence/2026-11-20/runner/`, and open no PR. Report the branch, commit, and each
analyze output to the owner thread through the coordinator.
