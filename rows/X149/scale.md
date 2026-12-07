# X149 scale cells (C6)

X145 harness (plans #1387), cleverly-tmle `7fec4e78`, cloud session (4 cores), L0 learner,
n = 100,000, p = 100, `n_jobs=1`, one cold and three warm fits per cell; figures are warm
medians, rerun unloaded. Route: [probes/scale/inference_route.py](probes/scale/inference_route.py)
(point TMLE through the study API, in sample, with the cell's inference settings); specs beside
it. Scratch: `/tmp/audit-X149` (deleted at the end of the row).

| cell | data | inference settings | wall (s) | overhead (s) | peak above data | in designs | fits (planned) |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- |
| band-off-R0 | 3 arms, binary | every arm's mean, `simultaneous=False` | 1.73 | 1.54 | 350 MB | 1.23 | 2 (2) |
| band-on-R0 | 3 arms, binary | every arm's mean, default band (10,000 Mammen draws) | 6.31 | 6.13 | 435 MB | 1.53 | 2 (2) |
| boot0-R0 | 2 arms, binary | ATE | 1.52 | 1.42 | 474 MB | 1.66 | 2 (2) |
| boot5-R0 | 2 arms, binary | ATE, `n_bootstrap=5` | 7.44 | 6.77 | 613 MB | 2.15 | 12 (12) |
| cluster-R0 | 3 arms, continuous, 2,000 clusters | every arm's mean, default band | 1.83 | 1.68 | 297 MB | 1.04 | 2 (2) |

Reading against plan section 4:

- The band costs about 4.6 s at n = 100k (no refit): under the 60 s line for an analysis
  without refits. With clusters the draws run over 2,000 cluster sums and cost nothing visible.
  The direct timing of `multiplier_critical_value` (probe p03) agrees: 2.2 s at 2 estimates,
  4.0 s at 50.
- The bootstrap's per-refit cost is (7.44 - 1.52) / 5 = 1.18 s against the fit's 1.52 s, a
  ratio of 0.78 (line: 1.3), and `planned_fits` counts the refits exactly (12 = 2 + 5 x 2).
- Memory: at most 2.2 copies of the design (line: 8), well under 3 GB.
- No R1 cell: the plumbing adds no learner calls of its own, and its cost does not grow with
  the learner; a bootstrap at R1 costs B times the route's R1 fit, which the point-TMLE row
  (X150) measures.

Verdict: pass on every C6 line that applies to the inference plumbing.
