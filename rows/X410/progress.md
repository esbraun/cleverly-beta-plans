# X410 progress

## Current state

- State: stopped after the third attempt. Recommend closing as documented.
- Branches: none.
- Open PRs: none.
- Running jobs: none.
- Open decisions: none for this attempt.
- Next step: document the limitation and close.

## Log

One dated entry per step, newest last.

- 2026-12-31: row opened.
- 2027-01-01 18:55:49 UTC. Resumed step 1. Equal-weight paired fits in probes/ties.py changed 473 of 864 comparable intervals. Another 144 had no interval. Maximum SE ratio 20.5217. Next test local cuts.
- 2027-01-01 18:56:32 UTC. Step 2. probes/conflict.py gives the same exact order 1301/512 for both strata. With uniform weights 1 and 0.1 main reports SE 0.020153586 and 0.008797999. Keeping both values contradicts scale invariance. The floor forces the larger one or more. Stop before steps 3 and 4.
- 2027-01-01 19:05:56 UTC. Third attempt, step 1. probes/enclosure.py links a safe tie at 2.5 to a split by 20 million adjacent pairs with identical rescaled inputs. Keeping SE 0.021017114 violates the floor 0.2394112419 under universal scale invariance. Stop for good. Recommend closing as documented.
