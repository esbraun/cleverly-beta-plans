# X150 probes

Run from this folder with the cleverly-tmle venv (`/path/to/cleverly-tmle/.venv/bin/python pNN_*.py`)
against cleverly-tmle `main` 7fec4e78. `_law.py` holds the synthetic binary, continuous and
three-arm laws and the oracle learners (they read the design layout: `[A, W...]` on two arms,
`[1(A=1), 1(A=2), W...]` on three; a continuous oracle with `bounds=` predicts on the
`q_bounds` scale the library trains on).

| probe | checks |
| --- | --- |
| p00, p01, p03, p12, p16 | learner inputs and result attributes (exploration) |
| p02, p04 | oracle exact identities, two arms, every target |
| p05 | CV-TMLE schemes and fold plan with oracle nuisances |
| p06 | repeats under the default band (X150-F3) |
| p07, p08, p09 | C3 edge cases, constant arm cell, positivity |
| p10 | path agreement and option identities |
| p11 | three arms, every target, in sample and stacked |
| p13 | repeats: median rule and split-adjusted variance |
| p14 | ratio intervals on the log scale |
| p15 | g_bounds, q_bounds, weights, strata, exact |
| p17 | options and refusals; fits before a refusal; `planned_fits` (X150-F1) |
| p18, p19 (+ `_read`) | Monte Carlo smokes: `python p18_smoke.py 2000 200 cf out.jsonl`, `python p19_smoke2.py {cb,cont,arm3} 2000 200 out.jsonl` |
| p20 | labels and global state |
| p21 | one-step identity on ATT/ATC/RR, fold-evaluated ATT, in-sample T52 label |
| p22 | table backends, clusters, weights (X150-F2) |
| p23 | dominant-cluster smoke (X150-F5) |
