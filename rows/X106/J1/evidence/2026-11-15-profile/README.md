# J1 diagnostic profile (2026-11-15)

Diagnostic runs that located the retained memory; not acceptance evidence. Cloud machine, 4
cores, 16 GiB, thread variables at 1 except where noted. Baseline `b2cc2573` (worktree via
`PYTHONPATH`), prototype `c8bdbce6`.

| run | baseline | prototype |
| --- | --- | --- |
| `probe.py --n 10000` | 9.5 s, 478 MiB, digests estimates 7fe89f8c16f0c957 / selection 6f98e97a517ffa13 / fits 486bb0ff013f4129 | 9.2 s, 362 MiB, same digests |
| `probe.py --n 100000` | 81.6 s, 2,215 MiB, digests a2266f867e807799 / 25cd9e96073a5eda / 52b57004576facf0 | 82.1 s, 809 MiB, same digests |
| `sizes.py 100000` (threads NOT pinned) | 397 solves; `_g1` 16 entries 24 MiB, `_g2` 32 entries 98 MiB, `_pairs` 102 entries 623 MiB; 79 s, 2,211 MiB | n/a |
| `live.py 5000` (peak live `_Position`) | 50 | 11 |
| `peak.py 20000` (tracemalloc, prototype) | | peak 152.5 MiB |

The unpinned `sizes.py` 100k run gave different digests (28151dd5a847642e / 97255132973f8b42 /
d6c57a6c75044c84) from the pinned baseline run: BLAS threading changes bits at 100k, so every
comparison pins the thread variables.

cProfile at 10k (baseline): `solve_per_horizon` 8.6 s of a 9.6 s fit (421 solves).
