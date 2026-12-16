# X162 scale cells (C6)

Harness of X145 (`external-review/library-audit-2026-12-06/harness`), route
`external-review/library-audit-2026-12-06/evidence/X136/X162-scale/mediation_route.py:build`, cleverly-tmle `7f92b9e2`, cloud session (4 cores,
15 GB). The harness's mediation law: binary treatment, no intermediate confounder, continuous
outcome (`q_bounds` = observed range), five continuous mediators (`multi`) or one binary
mediator. Default cross-fitting (10 folds). L0 and L1 as in plan section 4. Scratch:
`/tmp/audit-X162` (records; deleted at the end of the audit).

Command (from the audit folder; a rerun resumes finished cells):

```bash
PY=/home/user/cleverly-tmle/.venv/bin/python
$PY -m harness ladder --route ../evidence/X136/X162-scale/mediation_route.py:build \
  --data '{"family": "mediation", "mediator": "multi"}' --groups R0,R1,n,p,threads \
  --options '{"functional": "natural"}' --out $SCRATCH/ladder-nat-multi
```

Other R0 cells: `--groups R0` with `mediator` `binary` (natural) and with `multi` for
`functional` `interventional` and `incremental`.

## Cells

Warm medians of 3 repeats after a cold fit; design = 8 x n x 356 bytes (0.285 GB at 100k).

| cell | n | p | learner | wall s | learner s | overhead s | peak GB | above data GB (designs) | fits / planned | saved MB |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| R0 natural, 5 mediators | 100k | 100 | L0 | 16.8 | 1.6 | 15.2 | 1.55 | 1.03 (3.63) | 60 / 60 | 184 |
| R0 natural, binary mediator | 100k | 100 | L0 | 15.9 | 1.6 | 14.3 | 1.54 | 1.03 (3.62) | 60 / 60 | 184 |
| R0 interventional, 5 mediators | 100k | 100 | L0 | 15.8 | 1.6 | 14.3 | 1.54 | 1.02 (3.60) | 60 / 60 | 184 |
| R0 incremental (odds x2), 5 mediators | 100k | 100 | L0 | 17.1 | 1.4 | 15.7 | 1.52 | 1.01 (3.56) | 50 / 50 | 184 |
| n ladder | 10k | 100 | L0 | 1.0 | 0.2 | 0.8 | 0.53 | 0.13 (4.57) | 60 / 60 | 18 |
| n ladder | 30k | 100 | L0 | 4.3 | 0.5 | 3.8 | 0.64 | 0.33 (3.89) | 60 / 60 | 55 |
| n ladder | 300k | 100 | L0 | 51.0 | 4.9 | 46.1 | 4.16 | 3.09 (3.62) | 60 / 60 | 551 |
| p ladder | 100k | 20 | L0 | 5.1 | 1.6 | 3.5 | 0.65 | 0.36 (6.21) | 60 / 60 | 93 |
| p ladder | 100k | 300 | L0 | 44.3 | 1.7 | 42.6 | 3.73 | 2.69 (3.19) | 60 / 60 | |
| R1 natural, 5 mediators | 100k | 100 | L1 | 470.6 (cold 396.4) | 448.1 | 22.6 | 2.53 | 2.02 (7.1) | 60 / 60 | 203 |

The R1 record is flagged `loaded` (other work used about 0.9 core on average; one warm fit took
768 s). Its memory and its usability class do not depend on the load; its overhead figure is
read from R0.

## Verdicts against plan section 4

| measure | value | threshold | verdict |
| --- | --- | --- | --- |
| library overhead of one fit (R0) | 14.3 to 15.7 s | major above max(2 min, 0.5 x R1 learner 448 s) | pass |
| n exponent of library code (largest rung) | 1.02 (100k to 300k); 1.42, 1.15 at lower rungs | major above 1.3 | pass (read at the largest rung, as HOWTO says) |
| p exponent | 0.99 (100 to 300) | major above 1.5 | pass |
| peak above input, R0 | 1.03 GB, 3.6 designs | 3 GB / 8 designs | pass |
| peak above input, R1 | 2.02 GB, 7.1 designs | 3 GB / 8 designs | pass (close to the 8-design line; CatBoost pools add 3.5 designs over L0) |
| 1M x 100 extrapolation | 10.2 GB (linear, 10.2 kB per row) | major above 8 GB | **X162-F2** |
| `planned_fits` against counted fits | equal in every cell | 2x | pass |
| R1 default usability class | 7.8 min warm, 6.6 min cold | usable under 1 h | usable |
| memory guard | none (documented) | | N/A |
| saved size | 184 MB at R0 (0.65 designs), 203 MB at R1 | | recorded for X136 |
| default library | 505.7 s at n = 1,500 (1,800 candidate fits, p06) | recorded only | X138 |

Thread cells (`threads` group), natural functional, five mediators, n = 100,000, p = 100, L1:

| cell | result | verdict |
| --- | --- | --- |
| `R1-tl4` (CatBoost under `thread_limit(4)`) | completed, LOADED (the targeted test run and the tutorial shared the 4 cores during fits 1 and 2). Unloaded warm fit 3: wall 432 s, learner 410 s, overhead 22.5 s; peak 2.02 GB above data (7.1 designs) in every fit, as at R1 | pass: same memory class as R1, overhead within threshold, usable; the thread limit is honoured (CPU 1,534 s over 432 s wall, about 3.6 cores). Record: `external-review/library-audit-2026-12-06/evidence/X136/X162-scale/R1-tl4-record.json` |
| `R1-jobs4` (`n_jobs=4`, CatBoost on one thread) | stopped after 25 min in its cold fit | N/A: a mediation fit refuses `n_jobs` by name (p04, coverage C3), so the route cannot pass it, and the cell only timed a single-thread CatBoost fit, which measures nothing the plan asks for |
