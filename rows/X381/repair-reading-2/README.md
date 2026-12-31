# X381: scripts and output of a reading that broke off

**This is not a verdict.** The reading of `f00c0d6c` (the second repair, on top of `bd5f8c44`) broke off after seven minutes for a technical reason, before it wrote a report. Nobody has judged the numbers below. They are what the scripts printed, and somebody else has to finish the reading.

`tmle` is `f00c0d6c`, `before` is `bd5f8c44`, `parent` is `0d8a2302` and `base` is main at `3896fb6b`. `run.ps1` holds the calls. [replay.txt](replay.txt) is the output of the first reading's scripts, [results.txt](results.txt) that of the new ones, with the repeated weighting warnings left out. `bias.py` and `million.py` are adapted to the new code; the other scripts of the first reading are unchanged.

## What ran to its end on `f00c0d6c`

| script | what it printed |
| --- | --- |
| `supported.py` | the pair with a false `supported` is refused again, error ratio 33.883 |
| `bias.py` | the changed pairs are refused on both scales, ratios 5.089 and 3.480; with the outcome unchanged, both scales refuse too |
| `pad.py`, `smaller.py` | refused, with and without rows of weight 0; ratio 25.94 in `smaller.py` |
| `million.py` | all ten ratios are back, 3.323 and 2.503 |
| `order.py` | all eight row orders are refused. `0d8a2302` and `bd5f8c44` refuse four and keep four |
| `clusters.py` | 24 of 24 `experimental`, as on main |
| `heavy.py` | all eight kept as `experimental`, as on main |
| `checks.py`, `cases.py` | all cases pass, among them the new tests |
| `vary.py` | 96 of 96 refused: two other seeds and cluster counts, three weights, both scales, with and without rows of weight 0 |

## Seen in the new scripts, and not judged

- **The switch at 16 roundings** (`edge.py`, `binary.py`). Both sides behave as the code says: kept at 14.08, refused at 16.09. In `binary.py`, with a paired standard error of 0, a pair reads `supported` with 5.0e-8 and a standard error of 1.8e-23. The fit with the omitted direction gives the same 5.0e-8 with 1.7e-25.
- **Row order** (`ties.py`). One data set in six row orders: four are kept, two are refused.
- **The count of directions** (`count.py`). With scores of three values, `-S` and `S + 0.25` are kept on the difference scale and refused on the log-ratio scale. With two values both scales keep them.

## Not done

- `identical.py` (40, 80 and 400 identical clusters, unequal weights, one cluster changed) has no recorded output.
- The new tests were not run without the repair.
- The statements in `conditional-effects.md` were not checked.
- Whether the choice of rule is sound and within the plan was not answered.
