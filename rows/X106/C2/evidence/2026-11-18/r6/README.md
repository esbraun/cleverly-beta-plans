# X106 C2 R6 runner results (2026-11-18)

Candidate 0a312ae, baseline 5d34744, 4 cores, OMP=1. Harness `../replay.py` unchanged.

- Risks, 50 keys of `both_cf_1k`: all 50 hashes equal across arms (bit for bit).
- Restricted means, `functionals_cf_1k`: baseline `--instrument` over all 14,780 keys (14,760
  completed, 20 DataError refusals); candidate on 340 keys (0-199 plus 140 keys with smallest
  margin < 1e-9). Status equal on all 340. Steps, halvings, convergence, frozen and bounded shares
  equal on all 340. No discrete outcome moved.
- Estimates at 1e-12 relative (1e-14 times scale floor): 332 keys within, 8 beyond.
  - Margin >= 1e-9, a miss by the plan's rule: key 5 (max rel 4.3e-12), 156 (7.9e-12),
    176 (1.6e-9), 190 (7.3e-12).
  - Margin < 1e-9, counted under plan M1 (b): key 5521 (2.7e-11), 5970 (6.7e-12),
    9797 (5.5e-12), 10961 (3.0e-8).
Files: `restricted-base-all.jsonl`, `restricted-cand-340.jsonl`, `risk-{base,cand}.jsonl`,
`chosen.json`. Nothing was rerun or altered.
