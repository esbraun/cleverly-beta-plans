# Key 10961 isolation (R6 follow-up)

`functionals_cf_1k` key 10961, the one R6 key above R-2.2c's `1e-8` (3.0e-8, margin below
`1e-9`). Replayed with `../replay.py` at the candidate 0a312ae, OMP=1:

- `k10961-oneblock.jsonl` (`--one-block`): hash equal to the baseline record in
  `../r6/restricted-base-all.jsonl`; largest relative difference 0.
- `k10961-cand.jsonl` (default blocks): hash equal to the runner's candidate record in
  `../r6/restricted-cand-340.jsonl`; largest relative difference to the baseline 2.95e-8.
