# X86 (d) R=400 review probes

Run 2026-10-22 on cleverly-tmle main after #436 (head c5a5a8b5), interventions notebook fits,
`base_q.py` (the notebook's fits) and `p400.py <screen|nudge|raise>` (n_replicates=400).

| check | rung | verdict | bias (SD of draws) |
| --- | --- | --- | --- |
| screen, simulated_outcome (BoundedAdjustmentOutcome effect 0.5) | L2 | failed | 0.495 [0.397, 0.593] |
| screen, dummy_outcome | L2 | passed | -0.019 |
| nudge, plasmode | L2 | failed | 0.2136 [0.1156, 0.3116] |
| raise, simulated_outcome (GaussianAdjustmentOutcome effect 0.5) | L2 | passed | 0.0938 |

Outputs: `p400_screen.out`, `p400_nudge.out`, `p400_raise.out`.
