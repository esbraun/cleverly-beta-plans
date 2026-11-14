# X106 part F acceptance revision R1 (declared 2026-11-14 before batch 2 runs)

Batch 1 (batch.sh, candidate 35b5d196) returned three REVISE verdicts:

- `f1c-influence-1m`: timing passed (lower bound ratio 1.50 against 1.25), but the incremental
  construction RSS rose from 71.3 to 94.3 MiB, past the 1.05 ratio and the 20 MiB floor. Cause:
  `influence` held the unit values for its Kish count while it built the figure.
  Fix: cleverly-tmle 83c90d05 reads the count inside `_concentration` and releases the values.
- `f4e-balance-p200-small` and `f3-zipper-1k` (default-path small-data controls): the 5-pair
  pilots gave mean log ratios of 0.011 and -0.021, but cold-call jitter (s80 0.18 on calls of
  about 0.35 s) put the formula's n above 30.

Redesign, fixed before any batch 2 run:

1. Every F1c cell (100k, 300k, 1m, clustered 1m, 10k small, 10k with max_points) is rerun
   against candidate 83c90d05 (`CAND_WORKTREE=/home/user/wt-x106f-cand2`) with the unchanged
   rules. Labels carry the suffix `-r1`.
2. The two noise-bound small cells are rerun against 83c90d05 on a warm measurement:
   `PROBE_WARM_REPEATS=5` times five further calls in the same subprocess after the cold one, and
   `COMPARE_STAGE=construction_warm` judges the median of the five. The sizing formula, the 1.10
   limit, the 0.05 s floor and the REVISE-above-30 rule are unchanged. The RSS check reads the
   cold call's incremental peak, as before. Labels carry the suffix `-r1`.
3. Batch 1 verdicts stay in verdicts.jsonl. The packet reports both and takes the `-r1` verdict
   for these cells.

## Revision R2 (declared 2026-11-14 after batch 2, before batch 3 runs)

Batch 2 left `f1c-influence-1m-r1` at REVISE with the same RSS (71.3 against 94.3 MiB): the
extra peak was not the held unit values but `fraction[drawn]` and `share[drawn]` with an index
of every point on the default call. cleverly-tmle a6073fdea0f24e00e06d1f117ed573016904e779 draws the default line from the arrays
themselves. Batch 3 reruns, against a6073fdea0f24e00e06d1f117ed573016904e779 in `/home/user/wt-x106f-cand2`, every F1c cell and both
influence 10k controls with unchanged rules (labels `-r2`). Batch 2's other verdicts stand
(balance and zipper code is unchanged between 83c90d05 and a6073fdea0f24e00e06d1f117ed573016904e779).
