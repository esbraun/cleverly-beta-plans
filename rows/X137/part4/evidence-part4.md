# X137 part 4: IPSI and SDR memory (X157-F6, X164-F6)

Taken into X137 on 12-11 (coordinator: no other thread owned either finding). Code on
cleverly-tmle `claude/x137-part4` (95d1732e, aa292af7), based on main 4329f7c3.

## Change

A categorical policy node of a full-history design held `1 + K` whole designs: the history
design and one `outcome_design(..., arm=code)` per arm, which differ only in the trailing block
(the current node's indicators). `sequential._arm_designs` now gives each arm a `PlanRows` over the
shared design that builds only the rows a prediction asks for, so the node holds one design.
`FrequencyReplicate` (the bootstrap replicate) shares the helper. Mixed and continuous nodes and
Markov window designs build each arm whole, as before.

Estimates are bit for bit those of the whole-design path: arm rows are a row-wise copy with the
trailing block set, and predictions are row-wise.
`tests/unit/test_longitudinal_design_rows.py` checks the arm rows equal the whole arm design, an IPSI
fit equals the fit with whole arm designs (bitwise), a bootstrap replicate's nodes match, and a node
holds one design. A deliberate-mutation control (arm design set to the wrong arm) moves the fit.
Opus medium implementation review: READY. No study regenerates.

## Ladder (X145 harness, `ladder/`; peak RSS above the data, in designs of 8 n (width + 1))

| cell | main 4329f7c3 | part 4 |
| --- | --- | --- |
| IPSI n 30,000 p 100 | 8.82 | not rerun |
| IPSI n 100,000 p 100 | 8.96 (1.06 GB) | 7.17 (0.84 GB) |
| IPSI n 300,000 p 100 | 8.87 (3.27 GB) | 6.95 (2.59 GB) |
| IPSI n 100,000 p 20 | 13.99 | 12.32 |
| SDR n 30,000 p 100 | 3.87 | unchanged route |
| SDR n 100,000 p 100 | 3.42 (1.14 GB) | unchanged route |
| SDR n 300,000 p 100 | 3.35 (3.38 GB) | unchanged route |
| SDR n 100,000 p 20 | 8.54 | unchanged route |

SDR's deterministic-regimen route never builds per-arm designs, so part 4 does not touch it; at
p 100 it was already under 8 designs on main.

Two-point extrapolation to 1,000,000 rows by 100 covariates (above the data): IPSI 8.7 GB on
part 4 (11.0 on main), about 7.4 designs; SDR 11.2 GB, about 3.4 designs.

## What remains, and the line

Tracemalloc probes (`probe-ipsi-100k-p20.txt`, `probe-sdr-30k.txt`) put the rest in the fold
mechanism records (`estimators/_nuisance.py`, `longitudinal/sequential.py` fold predictions),
which truncation replay and weight diagnostics read. They scale with folds and nodes, not width, so
narrow p (p 20) reads above 8 designs while p 100 reads under. Decision card to Eric (12-11 07:45Z):
judge at 8 designs plus fold-mechanism records, the line shape of the survival, hazard and blip
decisions (recommended). Implemented on that reading while the card waits. On it, every cell
passes. The 1M 8 GB clause of X164-F6 is then answered by the design count: SDR at 1M is 3.4
designs whose width (about 410 history columns at the last node) makes one design 3.3 GB.

## Memory guard recheck

Part 4 lowers IPSI peaks while the guard's prediction stays the same, so its over-prediction rises.
The 17 IPSI cells of the node-wise recheck, retraced on part 4 (`guard-ipsi.jsonl`), read
predicted / traced peak 1.52 to 2.08 (peak new / old 0.76 to 0.94, prediction unchanged). That is
inside the 1.37 to 3.38 the reference states and under the 3.5 factor, so no guard constant and no
reference sentence changes.
