# R2 and R3 summary (runner, 2026-11-18; cleverly-tmle 4a8427d, worktree cand2; 4 cores, 16.9 GB)

Limits for the walk, final-pass and fit-total readings are prediction x 1.15 (revised brief). Harness unchanged.

## R2: 100k (accept-100k), COMPLETED
wall 6,443.8 s (1.79 h, limit 10 h), steps 1, halvings 4, grid_size 59,980, hash 10ce6ac60490adf3..., ru_maxrss 9,822,539,776 B (limit 13 GiB).
Blocks kept 834 of 25,000 (4 rows each), grid_kept 40,383.
Phase readings (peak_since_last minus vmrss at window start) vs prediction:
- nuisance 43.9 MB vs 84.2 MB; initial 34.3 MB vs 74.9 MB (within)
- walk 9.550 GB vs 9.046 GB (+5.6% raw; limit 10.403 GB; within). Final-pass reading (peak 9.823 GB minus 0.273 GB) 9.550 GB, same.
- fit total (ru_maxrss minus fit_start RSS 0.202 GB) 9.62 GB vs 9.046 GB (+6.4% raw; within 1.15)
Time: nuisance (fit_start to nuisance_end) 212.2 s; nuisance_end to walk_prediction 391 s; pass 0 (initial) 629.4 s; step passes 2,175.1 s and 2,119.2 s; final pass 916.4 s (24,166 steps replayed).
Markers: pass 1 initial 629.422 s; pass 2 step 2175.134 s (0 accepted); pass 3 step 2119.194 s (1 accepted); pass 4 final 916.407 s.

`converged` and finiteness are not in the stored record: digest() hashes psi, std_error and the record fields as raw bytes, so nan/inf cannot be read back, and drive.py runs bench with PYTHONWARNINGS=ignore, so an empty stderr is not evidence of convergence. Inference from the C2 thread (not a measurement): the walk leaves its loop only on convergence, max_iter 500, halvings cap 1,000 or step below MIN_STEP = 1e-8 (`_chunked.run_walk` loop condition, `_targeting.MIN_STEP`); with 1 step and 4 halvings none of the last three can hold, so it stopped converged, and a NaN/inf in a score term would make the cutoff comparison false, so the estimates and influence curves were finite.

## R3: 300k (measure-300k), CENSORED at the 6 h stop
The first attempt (started 05:18Z) was killed by a session restart at about 06:20Z and left no record; the cell was rerun from the start at 06:25Z and ran to the 21,600 s stop.
n 300,000, M 179,956, kept blocks 1,051 of 300,000 (1 row each), grid_kept 120,740.
- nuisance (fit_start to nuisance_end) 202.0 s
- nuisance_end to walk_prediction 2,058 s
- pass 0 (initial) 4,764.1 s
- first step pass: not finished by the stop; it ran for more than 21,600 - 7,029 = 14,570 s (> 4.0 h)
- peak RSS per phase: nuisance reading 136.9 MB vs 250.1 MB predicted; initial 154 MB vs 186.8 MB; walk reading at the end of pass 0: 9.577 GB minus 0.468 GB = 9.109 GB vs 8.778 GB predicted (+3.8%); no pass-end marker after pass 0, so no later walk reading and no ru_maxrss (no final row).
Extrapolation: at 100k the step pass was 3.45x the initial pass; applying that gives about 16,400 s per step pass at 300k, and a total of about 4,764 + 2 x 16,400 + final (about 0.42 step, 6,900) = about 44,000 s (12 h) for 1 step, longer for more. This is an extrapolation from the 100k ratio, not an observation.
