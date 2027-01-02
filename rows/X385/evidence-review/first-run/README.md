# The first run: what it found

By the independent reviewer, 2027-01-02. Driver `1baf1cba`, BASE `edd7cb45`. The [return](../../evidence/first-run/return-summary.md) and the state of [every gate](../../evidence/first-run/extended.jsonl.gz) are kept. The raw shards (44 MB) are not.

**The three runs together read 56 studies once each.** They took 155.96, 80.34 and 42.3 CPU-hours.

## The first run

| state of a gate | gates |
| --- | ---: |
| holds in both readings | 664 |
| reads numbers that the rule does not touch | 434 |
| only reported | 201 |
| paired control | 12 |
| red | 14 |
| open at the sampled reading | 65 |

- **Red: none is new.** All 14 already failed on the committed rows.
- **Open: 37 close here**, the 28 of `learned-regimen-fold-covariance` are in a section below.
- **Stopped: 10 studies, all read.** Five in the [second run](../second-run/README.md), two in the [third](../third-run/README.md), `thin-node-supplement` with [every registered draw](../event-draws/README.md), and `learned-rule-in-sample` and `learned-rule-strata` below.

### Why the 37 open gates hold

The sampled reading assumed that 0 flags in 400 draws can hide 1.1% of lost draws, and the worst ones. The rule can be counted without a fit:

- **Yes/no and event outcomes, 23 gates.** A hit needs a level where no row differs from the rest. [margin.py](margin.py) measures the fewest differing rows over all levels that a coefficient reads. In 40 draws a cell the mean is 20 to 80 and the least is 10. With a mean of 20 the chance of 0 is about 2 in a billion, and the largest of these cells has 60,000 draws.
- **Continuous outcomes, 14 gates.** Two rows never agree, so a hit needs a level with one row. The committed rows of `projection-thin-cells` count the thin followers of each plan. The rows of `replicate-thin-projections` do not, so its 160,000 samples were drawn again. [few.py](few.py) fitted every draw with two or fewer: 17 of 60,000 in `rows_ltmle` lose the interval, 3 of 200,000 in `packed_ltmle`, and none in `ltmle_jkn`, where the fewest is 6. The dense cells have 34 or more. With the worst 17 and 3 as misses, and left out, every gate holds ([read_thin.py](read_thin.py)).

### The 28 open gates of `learned-regimen-fold-covariance`

[flags.py](flags.py) fits a recorded sample again and keeps the status of its interval, with the covariance between folds left out, which is four times faster. On 930 samples of the screens the status was the same as in the full fit. [read.py](read.py) reads the gates with the study's own `summarize` ([output](fold-cov.out)).

| setting | samples | lost | of them covered | missing share (limit 2%) | coverage shown | coverage, lost as misses | SE ratio shown |
| --- | ---: | ---: | ---: | ---: | --- | --- | --- |
| `U8` (500 rows) | 8,000 | 178 | 169 | **2.2%** | .9604 to .9711 | .9376 to .9509 | not gated |
| `U3` | 8,000 | 98 | 85 | 1.2% | .9403 to .9534 | .9281 to .9424 | .996 to 1.036 |
| `O2` | 12,000 | 147 | 124 | 1.2% | .9333 to .9447 | .9214 to .9336 | .973 to 1.006 |
| `N2`, a control | 2,000 | 20 | 17 | 1.0% | gate on the SE ratio | | 1.553 to 1.685 |
| `U1` | 8,000 | 76 | 67 | 1.0% | .9362 to .9497 | .9268 to .9412 | .986 to 1.027 |
| `O3` | 11,000 | 93 | 83 | 0.8% | .9373 to .9488 | .9290 to .9412 | .993 to 1.029 |
| `U2` | 8,000 | 54 | 42 | 0.7% | .9450 to .9575 | .9382 to .9515 | 1.007 to 1.051 |

- **One verdict turns: `U8`.** The study allows 2% of attempts without an interval and the check hides 2.2%. The committed run stays, with a line in the ledger and a note on its page that a new run would show it red. It is no reason to change the rule: the hidden intervals come from samples where everyone at a level has the same outcome, and the limit is a limit on how often a user gets no interval. That is the known price at 500 rows.
- All other gates of these seven settings hold in both readings.
- **`U6`** (three nodes, 3,200 rows; gates on missing intervals, coverage and SE ratio): all 20,000 samples are fitted. 223 lose the interval (1.1%), and 194 of them had covered. Coverage is .9469 to .9548 over the shown intervals and .9359 to .9446 with the lost ones as misses; the SE ratio is 1.0106 to 1.0377. All three gates hold both ways.
- **`O1`** (gate on the SE ratio): all 8,000 samples are fitted and none loses the interval, so its gate reads as recorded.
- **`U4`** (gate on the SE ratio): all 16,000 samples are fitted and 10 lose the interval. The SE ratio is 1.0031 to 1.0334.
- **`U5`** (gate on the SE ratio): all 16,000 samples are fitted and 97 lose the interval (0.6%). The SE ratio is 1.0061 to 1.0364. The gate holds.
- **Open, without a sign of a turn: the SE-ratio gates of `P1`, `P2`, `U7`, `U9` and `R1`, and the coverage gate of `R1`.** In the screens 0 or 1 of 400 samples lose the interval, and 8 in `R1`, whose verdict is red anyway. The settings read in full, with up to 2.2% lost, moved an end of the SE-ratio interval by at most .006 in the coverage settings. A screen with 0 of 400 allows 1.14% lost ([kmax.py](kmax.py)). Of `U7` 12,401 of 16,000 samples are fitted: 41 lose the interval (0.3%) and the SE ratio is 1.0139 to 1.0422.

### `learned-rule-in-sample` and `learned-rule-strata`

**Every gate that the extension streams decide holds.** [exact.py](exact.py) reads all 110 gates of 14 studies with the driver's `Study.read` and the flagged draws of every registered draw ([output](exact.out)). 106 hold in both readings. Four do not, and for all four the reason is that the driver counts a whole draw as lost when the rule hides any estimate in it. The built package shows which estimate it is.

| gate | driver | on the built package |
| --- | --- | --- |
| `learned-rule-in-sample`, `non_exceptional__declared` and its two controls | 7,162 of 7,200 draws flagged | the interval is shown in all 7,200 draws and covers 6,864 (.953). What the rule hides is the interpolating tree, a control that must fail. It covers 0 times in the 38 draws that still show it ([output](in_sample.out)) |
| `learned-rule-strata`, `binary_steep_weighted_s2__declared` | 272 of 14,800 draws flagged. As misses it turns | hidden in 11 draws. Both readings hold |

[strata_cells.py](strata_cells.py) refits the 828 flagged property draws of `learned-rule-strata` on the built package. [strata_read.py](strata_read.py) reads all its property gates with the hidden estimates: all hold in both readings.

The nine study readers named in an earlier version of this page are repaired in PR 1392.

### The clustered studies, with the exact samples

[lost17.py](lost17.py) fits the 17 marked samples of the second run again on the built package. In `few-cluster-arm-means-cross-fitted-ltmle` 16 of 1,000 samples lose two intervals: the mean under `treat then continue if l2 positive` (7 of the 16 had covered) and its difference from `never` (14 had covered). As misses 929 and 927 of 1,000 cover, with lower 99% limits .9055 and .9032 over the floor of .90. With the worst 16 as misses the mean would fail, so the exact samples were needed. In `few-cluster-cross-fitted-ltmle` one sample loses the same two intervals and all gates hold.

The counts behind every ledger row, with the marked samples, are in `tests/diagnostics/x385_constant_level/samples.csv` of cleverly-tmle. The raw shards are not kept.
