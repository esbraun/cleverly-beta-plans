# X410 progress

## Current state

- State: stopped at step 3 before a plan.
- Branches: none.
- Open PRs: none.
- Running jobs: none.
- Open decisions: whether to investigate cuts defined by the cell before weight arithmetic.
- Next step: owner decision on the variance floor and true ties.

## Log

One dated entry per step, newest last.

- 2026-12-31: row opened.
- 2027-01-01 18:25:57 UTC. Step 1. probes/repro.py at ab7b9df6 reproduces both drops to SE .031427. Next measure frequency.
- 2027-01-01 18:27:18 UTC. Step 2. In 77 seconds, probes/sample.py found 0/80 changes above 1e-6 and probes/ordinary.py found 12/80 in a separate panel selected for half steps. Keep S3. Next compare cuts.
- 2027-01-01 18:27:59 UTC. Step 3. Stop under the two-failure rule. In probes/cuts.py use the first cohort, iterated mean. Relative gaps above 1e-12 lose the original SE .13809241 to .02878831. Even all distinct cuts at scale 3 give .13809241 before shuffle 1041003 and .02878831 after it. Joining can only remove prefixes. Next seek the owner's decision before any plan.
