# X353: check of the third independent review

The [third review](independent-review-3.md) read the repaired tool for the six floors: 0 blockers, 3 majors, 4 minors. No finding touches a draw or the registered rule. All seven hold, and all are repaired at `5555df3d`.

| finding | check | repair, and its trial |
| --- | --- | --- |
| Major: count, sum and squared sum do not prove which draws a look holds | holds. The three sums are equal with draws 100, 104 and 105 replaced by copies of 101, 102 and 106 | the run reads the replicates of every row as it is drawn. Each estimate must hold each draw of the range once, kept or lost. The seal carries the checked ranges, and the reading needs them from 0 up to the count of each fit. The replaced draws are refused, and so are a missing, a doubled and an empty range |
| Major: a checkpoint can hold rows of another stream | holds | no checkpoint is read any more. An open key starts over. A left checkpoint is dropped before the first draw |
| Major: `read --frozen` gives a verdict without the fresh pilot | holds | refused |
| Minor: the writer seals before the full check | holds | the checks of the reading run before the seal, on pilots and keys |
| Minor: a key that lost every draw stops the reading with a `KeyError` | holds | such a key reads `fail` in every cell |
| Minor: a stop while the seal is written leaves half a file | holds | the seal and `run.json` are written by rename. A key with a half seal is drawn again |
| Minor: the fault script counts neither a wrong comparison nor a fault that it could not make | holds | both count now. Its output gives the numbers of keys, looks and pilot cells |

**Trials.** [`check_measure.py`](probes/floors/check_measure.py) gives 0 faults that went through ([output](probes/floors/check_measure.out)): 39 keys, 314 looks and 3,096 pilot cells equal the committed record. The run behind this record is older than the repair, so its seals were given the ranges of the study's own slices for this trial. The repaired tool itself drew one pilot key and two property keys on the committed library (`3d1c9e1f`). The pilot moments are identical, and the 12 looks equal the committed ones. On the library that ships, four keys of both designs drew 40 draws each with the new check.

One change of the comparison came out of the trial. A fail bound that no look of the drawn keys has is now read as empty. It must be empty in the record too.
