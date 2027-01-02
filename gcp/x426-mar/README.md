# X426 `mar_hidden`: run notes, first attempt

Library revision `b97d6ed5250d32c4945825b53043a96fdd3046fd`. Two Spot `c3d-standard-8` machines ran four
shards each, where the brief had one machine.

- Smoke exit 0 (15.7 s). Design test exit 0, 2 passed.
- All eight shards started at 2027-01-02T02:38:53Z and ended with exit code 1, the last at 03:40:34Z:
  `AssertionError` at `assert mock.called`, `tests/studies/mar_hidden.py` line 175, in cell 11.
- Shard CPU time 8.1 CPU-hours.
- 1,764 of 2,560 blocks are complete: cells 0 to 10, and blocks 6, 7, 14 and 22 of cell 11. They are on
  cleverly-tmle `codex/x426-mar-ckpt`, commit `944a45b2eaa2e4f71b97462002aad2377a092dff`.
- No merge ran.

## Registered samples refitted for diagnosis

After the stop, the operator refitted 800 registered samples of cell 11 once with `diag.py`, at the same
revision: samples 0 to 599, 1500 to 1599 and 3000 to 3099 (blocks 0 to 5, 15 and 30). The brief did not ask for this.
The refits wrote no result file and changed no code. The script printed only the samples that failed the
assertion and their group counts (rows, responders, events). No estimate, interval or coverage was printed.

Ten samples failed: 73, 108, 120, 253, 298, 328, 410, 513, 1530 and 3043. In each, the group with
treatment 1 and W = 1 had 2 to 4 responders and exactly one event among them.
