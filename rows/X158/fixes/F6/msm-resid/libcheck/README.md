# Library-path check of the continuous MSM residual (X158-F6 plan, step 4)

Run 12-10 at cleverly-tmle `claude/project-thread-gkxxdp` 558d8d89 (parent 356b4af4 holds the
MSM change; 558d8d89 changes docs only). Continuous MSM through the library's cross-fitted path,
misspecified `Q`, R = 1,000, seeds 700,000 + r, four chunks of 250 (`python check.py START 250 cN.jsonl`),
concatenated into `results.jsonl`. `python read.py` (run from this folder) writes `reading.txt`.

Verdict: the reimplementation's coefficients match the library (max |beta - ref| 3.7e-11, edges
identical) and the initial-residual coverage gain keeps its sign in all four (cell, coefficient)
pairs (+0.001 to +0.006, MCSE 0.0017-0.0024). The switch to the initial-`Q` residual stays.
