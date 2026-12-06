# X136 audit evidence from X148 (result surfaces and saved artifacts)

Chokepoint: "`result.save()` writes X twice (`result.data` and the study's `_source` frame)", from
X136's scope. Measured on cleverly-tmle main 7fec4e78 with the X145 harness (plans 1daec295),
route `rows/X148/probes/save_route.py` (the harness's point TMLE route, ATE, binary outcome,
default cross-fitting; its report stage saves the result and loads it in a fresh subprocess that
samples its own RSS every 0.02 s). Point family at n = 100,000, p = 100 (encoded design 356
columns, `design_bytes` 285 MB; the frame is 59 MB with categorical columns). Cloud, 4 cores.

| cell | learner | file | file / frame | save | load | load peak above import | fit peak (tree) | report-stage peak (tree) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| R0 | L0 | 122.6 MB | 2.07 | 4.9 s | 1.4 s | 366 MB (1.3 designs) | 1.25 GB | 1.29 GB |
| R0, `keep_learners=True` | L0 | 122.6 MB | 2.07 | 5.0 s | 1.4 s | 366 MB | 1.25 GB | 1.29 GB |
| R1, `keep_learners=True` | L1 | see below | | | | | | |

Reading: **reproduced at this size.** The artifact holds the input frame about twice (the file is
2.07 frames; the exploratory pre-harness run with an all-float 82 MB frame gave 163.5 MB, 2.00
frames). Saving streams (the report stage adds 39 MB over the fit's peak, including the loader
child), and loading peaks at about 1.3 designs above the import. No section 4 threshold is
breached at 100k x 100: the load peak is far under 3 GB and under 8 copies, and save and load
take seconds. At 1M x 500 the file extrapolates linearly to about 2 frames, matching the scope's
8.2 GB; the confirmation at that size stays X136's step 1.
