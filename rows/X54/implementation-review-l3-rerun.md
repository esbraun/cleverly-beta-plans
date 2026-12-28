# X54 part S-l3: implementation review of the rerun's registration

Reviewed change: cleverly-tmle `7780ae27...3bfad3c2` (branch `claude/x54-l3-rerun-register`). A reviewer
in a fresh context read the change, the record and the page, and refitted cells. **The merged record is
right, but three floors that were not rerun are too low on the changed code.** The change does not merge
before the second rerun ([brief](rerun2-l3-brief.md)) is in it.

| # | finding | severity | fix |
| --- | --- | --- | --- |
| 1 | the cross-fitted floors of 20 of `k2_l3_none_survival`, all three links, fail the second control clause at 20 clusters on the changed code | blocker | a second rerun of every count that a floor rests on and that has not run on the changed code |
| 2 | the page and the recorded-before ledger say that every untouched cell stands | major | reword from the second rerun |
| 3 | the replay check covers 320 of the 322 keys with audit rows | minor | replay the last two |
| 4 | "second run" names two runs on the page, and one line quotes an old floor of 10 as current | minor | text |
| 5 | the record check cannot see a wrong name in the rerun's list of configurations | minor | pin a digest of the list |

## Evidence for 1

All 8,000 draws of `k2_l3_none_survival`, `unequal40`, 20 clusters, cross-fitted, estimated mechanism,
refitted at `3bfad3c2` and read by the study's rule. 75 fits are lost, as in the record.

| link | coefficient | upper bound of clause 2, first run | the same, changed code | largest SE over the mean |
| --- | --- | --- | --- | --- |
| identity | `t` | 1.027 | 1.262 | 31.5 |
| identity | `1` | 1.020 | 1.204 | 17.1 |
| logit | `t` | 1.026 | 1.265 | 31.2 |
| logit | `1` | 1.020 | 1.204 | 17.1 |
| log | `t` | 1.024 | 1.219 | 26.1 |

The limit is 1.20. The clause gives each lost fit the largest SE of the fits that ran, so one very large
SE fails a count that loses fits. It needs no newly hidden interval, which was the probe's trigger, and a
probe of 100 draws rarely shows it. Seven other cells, refitted the same way, pass with bounds up to 1.141.

**Why the second rerun reads every count, and not only those that lose fits.** 458 configurations with a
lost fit and a floor below 40 had not run on the changed code. The other 2,438 lose no fit, and their
verdicts look safe: the largest SE ratio among them is 1.08, and the first rerun moved such a ratio by at
most 0.09. But the first choice by a probe was wrong. Reading all 2,896 costs about 220 CPU-h in place of
about 100, and then no floor rests on a cell of the old code.
