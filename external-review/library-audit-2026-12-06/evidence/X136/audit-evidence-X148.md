# X136 audit evidence from X148 (result surfaces and saved artifacts)

Chokepoint: "`result.save()` writes X twice (`result.data` and the study's `_source` frame)", from
X136's scope. Measured on cleverly-tmle main 7fec4e78 with the X145 harness (plans 1daec295),
route `external-review/library-audit-2026-12-06/evidence/X136/save_route_X148.py` (the harness's point TMLE route, ATE, binary outcome,
default cross-fitting; its report stage saves the result and loads it in a fresh subprocess that
samples its own RSS every 0.02 s). Point family at n = 100,000, p = 100 (encoded design 356
columns, `design_bytes` 285 MB; the frame is 59 MB with categorical columns). Cloud, 4 cores.

| cell | learner | file | file / frame | save | load | load peak above import | fit peak (tree) | report-stage peak (tree) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| R0 | L0 | 122.6 MB | 2.07 | 4.9 s | 1.4 s | 366 MB (1.3 designs) | 1.25 GB | 1.29 GB |
| R0, `keep_learners=True` | L0 | 122.6 MB | 2.07 | 5.0 s | 1.4 s | 366 MB | 1.25 GB | 1.29 GB |
| R1, `keep_learners=True` | L1 | 129.3 MB | 2.18 | 5.2 s | 1.6 s | 436 MB (1.5 designs) | 1.72 GB | 2.01 GB (with the loader child) |

R1 fit: 194 s warm (one warm repeat; learner 187 s, overhead 6.7 s), so the default point route with CatBoost is usable. The kept CatBoost fold learners add 6.7 MB to the file.

Reading: **reproduced at this size.** The artifact holds the input frame about twice (the file is
2.07 frames; the exploratory pre-harness run with an all-float 82 MB frame gave 163.5 MB, 2.00
frames). Saving streams (the report stage adds 39 MB over the fit's peak, including the loader
child), and loading peaks at about 1.3 designs above the import. No section 4 threshold is
breached at 100k x 100: the load peak is far under 3 GB and under 8 copies, and save and load
take seconds. At 1M x 500 the file extrapolates linearly to about 2 frames, matching the scope's
8.2 GB; the confirmation at that size stays X136's step 1.

Corroboration from X146 (12-06, cell X146-R1-keep, plans branch `claude/x146-r1-runner`,
`rows/X138/X146-scale/R1-table.md`): a point TMLE with CatBoost and kept learners at n = 100,000 and
p = 100 with categorical columns (355 encoded columns) pickles to 369 MB, about 1.3 times the
encoded float design (284 MB). Kept learners are a small share (2.5 MB for 20 CatBoost models at
n = 5,000). This agrees with the reading above: the saved size scales with the stored design and
frame, not with the learners.
