# Reading the second run

Independent review, 2027-01-01. Driver `d04f6e10`, library `edd7cb45`, 11,000 draws in 25 shards, 80.34 CPU-hours. 32 draws have a constant level. All 32 finished with the rule off on the same sample seeds. `reduce` left two gates open. The other 23 gates with a verdict are closed.

## A. One more sample for `learned-rule-ep`: rule fixed before its result

Gate `interval_calibration`, `misspecified_limit__declared` (7,200 draws of 16,000 rows). The screen found 0 constant levels in 400 draws, so up to 83 of the 7,200 may be lost. With the worst 83 left out, the clause on SE over SD fails. It still holds with the worst 75 left out ([kmax.py](kmax.py)). To fit the other 6,800 draws costs 107 CPU-hours, which the run does not have.

The [sampled-gate rule](../sampled-gates/README.md) leaves such a gate unresolved with its price. This adds one step for this gate alone, before any further draw is fitted:

- Fit the next 200 registered draws, 400 to 599, with the rule off, and record the flags as `extend` does. Cost: about 3.2 CPU-hours.
- The screen is then read twice, so each reading gets half the error: the one-sided limit is 99.5% and not 99%.
- With no flag in 600 the limit gives 64 lost draws at most. Read the gate again with the worst 64, as misses and left out. It closes only if both hold. With one flag or more it stays unresolved, with its price. No third sample.

**Result.** No flag and no failure in the 200 draws ([script](more.py), [rows](more.jsonl)), so 0 of 600. With the worst 64 draws left out, both clauses hold. With 64 hits counted as misses, coverage is 6,804 of 7,200 (.945) and holds. The gate is closed.

## B. The gate that could turn: `few-cluster-floor-cross-fitted-ltmle`

Cell `floor_equal40_j10` (10 clusters of 40), the mean of `treat then continue if l2 positive`. 11 of its 1,000 draws have a constant level.

Step 5 of the plan asks for a full run of such a gate. It is cheap, so all 1,000 draws were fitted on BASE and on the merged build `ed1d27b3`, each with the study's own code ([script](floor_full.py), [reading](floor_read.py), [output](floor_read.out)).

| reading | covered | lower 99% limit (floor .90) | gate |
| --- | --- | --- | --- |
| BASE | 933 of 1,000 | .9100 | holds |
| the rule, hidden intervals count as misses, as the study's reader does | 923 of 1,000 | .8987 | **turns red** |
| the rule, intervals that remain | 923 of 989 (.933) | .9102 | holds |

Same draws are hidden in the build and in the replay. Estimates and standard errors are equal on both sides, so bias and SE over SD do not move. All other gates of the cell hold in both readings.

**Ruling.** The gate turns in one reading, by about two draws, and the stop was right. It does not count against the rule:

- The intervals that remain cover as before. Nothing says that the rule keeps the wrong ones.
- At 10 clusters this mean shows no interval on main today. Its status is `unmeasured_estimand_plugin`, and the study reads the diagnostic limits. No user loses an interval here.
- No floor rests on this cell. The floor of the study is for "always" against "never", whose rows do not move.

The committed run stays. Its line in `tests/canonical/recorded-before.md` must say that a run with this rule would read 923 of 1,000 for this mean, below the floor, with 11 intervals hidden, and .933 among those shown. It must not say that the verdict stands. The page of the study gets the same note.

## C. The rest

- `few-cluster-cross-fitted-ltmle` (1 hidden of 1,000) and `few-cluster-arm-means-cross-fitted-ltmle` (16 of 1,000): all four gates hold in both readings, with the exact draws.
- `learned-rule-ep-declared`: no flag in any cell. All 11 gates closed by the worst case.
- `learned-rule-ep`: 4 flags of 400, all in `exceptional`, which has no gate. 11 gates closed by the worst case, one is part A.
