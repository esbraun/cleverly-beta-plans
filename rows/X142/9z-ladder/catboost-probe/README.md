# CatBoost's own copy of a training table (9z R1 reading)

`probe.py R` fits L1's classifier (CatBoost, 500 iterations, depth 6, 4 threads) on an R x 357
table (the curve's density design width) and reads process RSS. 2026-12-17, R = 400,000:

| input | table | fit peak above base | after fit, trimmed, model kept | after `del` + gc + trim | model pickle |
| --- | --- | --- | --- | --- | --- |
| float64 | 1.14 GB | 0.91 GB | 0.90 GB | 0.90 GB | 0.6 MB |
| float32 | 0.57 GB | 0.90 GB | 0.90 GB | 0.90 GB | 0.6 MB |

CatBoost builds its own copy of the training data (about 0.8 x the float64 table, the same for a
float32 input) and its allocator keeps that memory after the model is deleted; `malloc_trim`
does not return it. The fitted model itself is under 1 MB. Later CatBoost fits in the process
reuse the retained memory.
