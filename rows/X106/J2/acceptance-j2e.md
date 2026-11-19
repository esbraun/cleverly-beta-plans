# X106 J2e acceptance packet: one clever-weight base per regimen

Plan: [comparison-plan.md](comparison-plan.md), rev 5 and its two notes. Design review:
[design-review-j2e.md](design-review-j2e.md). Implementation review:
[implementation-review-j2e.md](implementation-review-j2e.md). Baseline main `51e1f9a`;
candidate `claude/x106-part-j2e` head `61211aa`. Evidence: `evidence/2026-11-19-j2e/`.
Machine: the cloud class of J2 (4 cores, 15 GiB, thread variables at 1).

## Declarations (written before the acceptance pairs)

Pilots (`pilot.jsonl`, all pairs bitwise on the normalised digest, isolation ok):

| cell | pilot (5 pairs) | count rule | pairs, seed |
| --- | --- | --- | --- |
| J2e-P2 `hazard_t8` 100k incremental RSS, c/b | 0.999 [0.995, 1.004] | 7 against 1.05 | 7, seed 109 (shared with P3) |
| J2e-P3 `hazard_t8` 100k wall, c/b | 0.979 [0.935, 1.026] | 7 against 1.15 | 7, seed 109 |
| J2e-N1 `hazard` 10k RSS, c/b | 0.985 [0.970, 1.000] | 7 against 1.05 | 8, seed 111 (shared with wall) |
| J2e-N1 `hazard` 10k wall, median of 5 fits, c/b | 0.993 [0.860, 1.146] | 51 on the ratio against 1.10; 8 on differences against the 0.05 s floor (mean −0.001 s, upper 80% SD 0.030 s, halved gap 0.026 s) | 8, seed 111, judged on the floor |

Acceptance pairs and descriptive cells run from `runs2.sh`, committed with this section. The
descriptive cells: retained traced bytes at 20k for `hazard_separable`, `hazard_backward`,
`survival_drtmle` and `survival_ctmle`, and at 100k for `hazard_competing` (two causes), one
run per arm (`bitcells.py --retained`); `hazard_t8` at 1m, one pair, seed 115.
