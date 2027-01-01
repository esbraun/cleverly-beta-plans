# X410 progress

## Current state

- State: stopped at resumed step 2.
- Branches: none.
- Open PRs: none.
- Running jobs: none.
- Open decisions: allow widening of genuine ties at ambiguous rounding edges.
- Next step: owner decision before planning.

## Log

One dated entry per step, newest last.

- 2026-12-31: row opened.
- 2027-01-01 18:55:49 UTC. Resumed step 1. Equal-weight paired fits in probes/ties.py changed 473 of 864 comparable intervals. Another 144 had no interval. Maximum SE ratio 20.5217. Next test local cuts.
- 2027-01-01 18:56:32 UTC. Step 2. probes/conflict.py gives the same exact order 1301/512 for both strata. With uniform weights 1 and 0.1 main reports SE 0.020153586 and 0.008797999. Keeping both values contradicts scale invariance. The floor forces the larger one or more. Stop before steps 3 and 4.
