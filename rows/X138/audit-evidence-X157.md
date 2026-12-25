# Audit evidence from X157 (incremental interventions) for X138

One cell, recorded and not judged, as the audit plan (section 4) asks for the default learner
library: its cost belongs to X138.

| cell | route | data | status | peak GB |
| --- | --- | --- | --- | --- |
| IPSI, every learner left at its default (default `SuperLearner` library) | `external-review/library-audit-2026-12-06/evidence/X137/x157-evidence/ipsi_route.py:build`, three tilts, `n_jobs=1`, BLAS at one thread | longitudinal, n = 100,000, p = 100 | `timed_out` at the 18,000 s cell budget during the cold fit | 1.43 |

Record and spec: `rows/X138/x157-evidence/build-default/` (plans #1470), X145 harness, 4 cloud
cores. With CatBoost the same route fits in 3,340 s at R1 (runner A, plans #1448), so the default
library is more than 5.4 times slower here.

This is a second route showing [X163-F10](../../external-review/library-audit-2026-12-06/findings/X163-F10.md):
a longitudinal fit with the default library does not finish in 5 h at 100k x 100, and nothing states
the cost before the fit runs. The IPSI route plans 350 nuisance fits (against LTMLE's 200), so a
cost warning or refusal from `planned_fits` should cover it too. No separate finding was filed.
