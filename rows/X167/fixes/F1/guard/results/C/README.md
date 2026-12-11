# X167-F1 job C: R1 time cell

- Machine: cloud container, nproc --all = 4 (no taskset needed), Intel Xeon @ 2.30GHz, 15 GB RAM
- torch 2.15.0+cpu, Python 3.13; torch_threads recorded in sidecar counts
- cleverly-tmle claude/x167-f1 b9e2509ff2b5858562f3bcb1376b4afae0fc50ff; scripts cleverly-beta-plans 79a3ef6de
- Start 2026-12-10 20:53Z, end about 22:20Z
- Smoke passed (hwm_reset true, hwm_baseline < hwm_before_reset)

| cell | status | peak_rss | cold wall |
| --- | --- | --- | --- |
| time-r1 | completed | 1,792,913,408 B | 5060.3 s = 84.3 min |

84.3 min is outside both repeat bands (51-69 min, 204-276 min), so no repeat run, per the brief.
