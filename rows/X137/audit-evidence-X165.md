# X137 audit evidence from X165 (learned regimens, separable effects, blip projections, SNMM)

X165 measured four routes with the X145 harness on cleverly-tmle `7f92b9e2`, 4 cloud cores, 16 GB,
L0, one worker. Routes: `external-review/library-audit-2026-12-06/evidence/X165/probes/x165_routes.py`; tables: `external-review/library-audit-2026-12-06/evidence/X165/scale/*-L0-table.md`.

| route | R0 peak (above data, designs) | n ladder | 1M x 100 | verdict |
| --- | --- | --- | --- | --- |
| BlipProjection (`longitudinal` family, no censoring) | 4.19 GB (7.2 to 9.8) | 10k 15.2, 30k 8.6, 100k 9.8 designs; 300k stopped by the harness at 9.6 GB | about 38 GB | over the 3 GB, 8-design and 1M lines: [X165-F11](../../external-review/library-audit-2026-12-06/findings/X165-F11.md), owner X137 |
| StructuralNestedMean | 1.75 GB (2.9) | 5.5, 3.3, 3.0, 2.9 designs to 300k (4.72 GB) | about 15 GB | over the 1M line only |
| LTMLE with `LearnedRegimen()` (2 nodes) | 1.92 GB (3.0) | R0 only | about 19 GB if proportional | over the 1M line by a proportional estimate |
| hazard-separable survival (20 intervals) | 2.83 GB (42.9 wide-data designs) | R0 only | about 28 GB if proportional | for X137 to judge under the pooled-stack amendment; M_train not measured |

Library overhead passes on every route (R0 overhead under 0.5 x the estimated R1 learner time),
and the n and p exponents are under the lines (see `external-review/library-audit-2026-12-06/evidence/X165/coverage.md` C6).
