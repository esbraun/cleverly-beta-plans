# X137 audit evidence from X157 (incremental interventions)

X157 measured incremental fits through the study API with the X145 harness on cleverly-tmle
`4e57880a`, 4 cloud cores, 16 GB, no other load. Two routes:

- point: `IncrementalEffect` with tilts 1, 2 and 0.5 on a point design (binary treatment,
  cross-fitted, 10 folds), route [`external-review/library-audit-2026-12-06/evidence/X137/x157-evidence/incremental_route.py`](x157-evidence/incremental_route.py);
- IPSI: the same tilts by `method="ipsi"` on the harness `longitudinal` family (5 nodes, 100
  baseline and 10 time-varying covariates per node, censoring, 10 folds), route
  [`external-review/library-audit-2026-12-06/evidence/X137/x157-evidence/ipsi_route.py`](x157-evidence/ipsi_route.py). A design is
  8 x n x (widest history + 1) bytes.

L0 is the cheap learner, one worker. Tables:
[`external-review/library-audit-2026-12-06/evidence/X137/x157-evidence/point-L0-table.md`](x157-evidence/point-L0-table.md) and
[`external-review/library-audit-2026-12-06/evidence/X137/x157-evidence/ipsi-L0-table.md`](x157-evidence/ipsi-L0-table.md). CatBoost cells (R1, R2,
threads, default) are on runner branches `claude/x157-scale-A` (plans #1448) and
`claude/x157-scale-B`.

## Chokepoints in scope

| X137 chokepoint | at 100k x 100 (L0) | ladder | verdict |
| --- | --- | --- | --- |
| longitudinal routes, IPSI included, hold 7-8 copies of the widest history design at R = 2, about 1.1 more per extra regimen | IPSI with three tilts: 10.4 designs above the data (1.72 GB peak) | n 10k to 300k: 11.8, 11.5, 10.4, 10.5 designs; p 20 to 300: 15.0, 10.4, 8.2 | reproduced and over the 8-design line: 3.86 GB above the data at 300k, about 12.9 GB at 1M x 100. Filed as major [X157-F6](../../external-review/library-audit-2026-12-06/findings/X157-F6.md) with X137 as owner. The point route holds 1.1 to 2.9 designs (no breach). |
| memory guard at several workers | IPSI `n_jobs=4`: predicted 16.5 GiB, refused at the default budget and at `max_memory_bytes=15e9`; at `30e9` it completes with a 6.47 GB peak (5.93 GB above the data) in 108 s | R0 only | guard over-predicts the parallel peak 2.7 times. Major [X157-F7](../../external-review/library-audit-2026-12-06/findings/X157-F7.md) (fix in `_memory_guard.py`, hot file owned by X163). The serial prediction, 2.1 GiB against 1.75 GB observed, is sound. |

## Other measurements (not X137 chokepoints)

- Library overhead (wall minus learner time) at R0: point 10.4 s (20 fits), IPSI 232 s (350
  fits). Exponent of overhead in n: point 1.06 at the top rung, IPSI 1.12 (local 1.04, 1.19,
  1.09); in p: point 0.94, IPSI 0.76 (local 0.61, 1.02). At R1 (runner A) the IPSI learner time
  is 3,090 s of a 3,340 s cold fit, so the overhead is well under the threshold of half the R1
  learner time.
- `planned_fits` equals the counted fits on every cell (20 point, 350 IPSI).
- IPSI R1 with `thread_limit(4)`: 3,235 s, peak 2.18 GB (runner A).
- Point R1 (CatBoost, one worker): 150 s wall, 139.8 s learner, 10.4 s overhead, peak 1.48 GB
  (2.2 designs); [`external-review/library-audit-2026-12-06/evidence/X137/x157-evidence/point-R1-table.md`](x157-evidence/point-R1-table.md).
- IPSI R2 (CatBoost, 100k x 300, runner B, plans #1470): 6,928 s cold, peak 3.87 GB, 3.25 GB
  above the data, 11.4 designs: R2 also breaches the 8-design line (X157-F6). Fits 350 =
  planned.

The X157 route and tables moved here when X157 closed (2026-12-12). Recorded `spec.json` and `record.json` files under `part4/ladder/` still name the old `rows/X157/probes/ipsi_route.py` path; rerun them with `external-review/library-audit-2026-12-06/evidence/X137/x157-evidence/ipsi_route.py`.
