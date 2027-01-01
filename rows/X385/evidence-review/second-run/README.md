# Reading the second run

Independent review, 2027-01-01. Driver `d04f6e10`, library `edd7cb45`, 11,000 draws in 25 shards, 80.34 CPU-hours. 32 draws have a constant level. All 32 finished with the rule off on the same sample seeds. `reduce` left two gates open. The other 23 gates with a verdict are closed.

## A. One more sample for `learned-rule-ep`: rule fixed before its result

Gate `interval_calibration`, `misspecified_limit__declared` (7,200 draws of 16,000 rows). The screen found 0 constant levels in 400 draws, so up to 83 of the 7,200 may be lost. With the worst 83 left out, the clause on SE over SD fails. It still holds with the worst 75 left out ([kmax.py](kmax.py)). To fit the other 6,800 draws costs 107 CPU-hours, which the run does not have.

The [sampled-gate rule](../sampled-gates/README.md) leaves such a gate unresolved with its price. This adds one step for this gate alone, before any further draw is fitted:

- Fit the next 200 registered draws, 400 to 599, with the rule off, and record the flags as `extend` does. Cost: about 3.2 CPU-hours.
- The screen is then read twice, so each reading gets half the error: the one-sided limit is 99.5% and not 99%.
- With no flag in 600 the limit gives 64 lost draws at most. Read the gate again with the worst 64, as misses and left out. It closes only if both hold. With one flag or more it stays unresolved, with its price. No third sample.
