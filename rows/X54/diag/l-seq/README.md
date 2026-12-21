# Rev 7 research: sequential looks and fit cost (2026-12-21)

Scratch evidence for plan 5.8. Run from a cleverly-tmle checkout at `fbfcb1369` with its venv.

- `replay_sl1.py` / `.txt`: replays S-l1's committed `properties.csv` (gated cells only) under
  sequential looks, simulating each component's path from the cell's final moments; prints the
  CPU fraction for several look schedules (interim pass and fail at z 3.29, fails only from
  3,000 draws). Declared schedule 1,000/2,000/3,000/5,000/8,000 (rev 7.1, interim z 3.89): 0.587; at 3.29: 0.563; fails from 1,000: 0.533.
- `boundaries.py` / `.txt`: total pass error at the threshold with interim z 3.29 or 3.89, and the
  final z that keeps it at 0.005 (rev 7.2 declares interim 3.89, final 2.584; 3.29 needs 2.678;
  4e6 paths; plan reviews 7 and 7b confirm 2.584 by grid integration).
- `time_fits.py` / `.txt`: per-fit CPU of the `few_cluster_floor_ltmle` subject at 10 and 39
  clusters, one BLAS thread (`base`), and with a memoized `classify_key` (`cache`, under 10%).
  The committed `.txt` ran beside the replay, so it reads high; a quiet run gave cross-fitted
  0.054 / 0.063 s and in-sample 0.027 / 0.035 s at 10 / 39 clusters.
- `time_fits_cache.py` / `time_fits_cache.txt`: three alternating runs at `fbfcb1369` and at
  cleverly-tmle #1236 (`679efc10`, stored support classifications). This machine is shared and
  noisy; medians read about 10% to 25% faster with #1236. Plan review 7 (B1) holds the quiet
  same-machine comparison of `69f2ff1e7` against `fbfcb1369` (1.29 to 1.79 times slower).
