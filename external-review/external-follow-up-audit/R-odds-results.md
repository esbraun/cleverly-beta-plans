# X157 · Single interventions, frame order and tilt support

The three fixed public failures did not recur on these inputs. See
the [brief](briefs/R-odds.md), [driver](probes/R/odds.py),
[worker](runs/wave-odds-a.txt) and [46-line record](runs/R-odds/requests.jsonl)
at e20f13474f1. The [dispatcher](probes/R/odds.sh) checks all four
historical blobs at 91ae30153a9cf41ca9b97fb9d60c9f5478e7baa7.
On library e42b72ba6b8aea7dde178f4c02ab8eb85654a62e the odds
process exited zero with empty stderr in 7.20 of 480 s, peak
307,468 KiB. The assigned command included the recovered cases.

```bash
bash briefs/short.sh odds-a 8b1c4b0689abb9cf54583c1a2bf90366612942a1 odds-plus
```

**X157-F1.** At seed 0, n = 2,000, a single doubling in IncrementalEffect
raised CapabilityError at construction, with and without a horizon.
The message names the two working alternatives. The corresponding
single IncrementalMean returned 0.518057 (SE 0.011654). Comparing
doubling with the natural course returned 0.027018 (SE 0.003334).
Both planned 20 fits. Both results were experimental due to splitting.
This probe did not count learner calls.

**X157-F2.** At seed 3, n = 3,000, the positional density and a
reversed-column frame with correct integer labels matched to printed
precision. Reversing the unlabelled probabilities changed both
results. Invalid labels raised DataError in both cases.

| Arms | Probabilities | Positional and labeled psi / SE | Reversed positional psi / SE | Label |
| --- | --- | --- | --- | --- |
| 2 | .3, .7 | .564681 / .010453 | .502168 / .010839 | T20 supported |
| 3 | .2, .1, .7 | .654397 / .010707 | .515924 / .012618 | experimental |

**X157-F3.** At n = 2,000, seed 10000, both overlap settings (1 and 3)
gave the same labels. Natural course with tilts 0.5 and 2 produced
three T23-supported means per setting. Adding 20 and 1,000 made all
five means experimental. Each individual 1,000, 1e−8, 0.499 and
2.001 beside natural course made both means experimental. The
reported factors were 1,000, 1e8, 2.00401 and 2.001 respectively.
The maximum is over ratios within each tilt
(`src/cleverly/_support.py:2322–2325`). All 26 out-of-range
mean labels are experimental. This reads repetition zero for the
historical input and its variants, without a coverage rerun or a
claim about contrasts.
