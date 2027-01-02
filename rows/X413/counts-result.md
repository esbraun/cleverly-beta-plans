# X413: result of the study `caution_counts`
**`poor_overlap` passes for all three kinds of fits, so it ships as a caution.** The sentence of [plan](plan.md) 2a, point 4 is not needed. 2027-01-02. Run at `d78172a3`, 198,696 samples of 37 laws, 5.4 CPU-hours ([record](evidence/counts/README.md)).

Recounted here from the samples by a second script: shown, silent and covering intervals of all 111 estimates are equal to the report ([table](evidence/counts/recount.txt)). Only the count of firings differs in 7 estimates, because the study also counts hidden intervals. Every gate of the plan was applied again, and none fails. The controls behave: with the count switched off each named law fails, and with it always on the sound laws fail.

| gate | result |
| --- | --- |
| protection, 79 estimates with 2,000 silent intervals | all pass. The lowest covers 0.938, and 0.883 was needed |
| protection, estimates with fewer silent intervals | misses without the caution are at most 0.6% of the samples, and 4% was allowed |
| quiet, 15 sound laws | the caution fires in at most 1.0% of samples, and 10% was allowed |
| unread counts | none |

**What a user sees.** In the 21 laws built on thin data, the means that those data decide cover 0.37 to 0.91, and the caution marks 14 to 100% of their shown intervals. What it leaves unmarked covers 0.95 or more, with one exception: law G1, where 562 of 10,000 samples stay silent and cover 0.888 for the mean and 0.895 for the difference. 558 of them carry `limits_bind` and the other 4 `few_rows`, so no one reads that interval without a warning. Over all laws but F16, 224,759 intervals have no caution of any kind, and they cover 0.952. The lowest estimate among them is 0.939.

**The known limit stays.** F16, a group that no model knows about, covers 0.01 without any caution. The documentation of the switch says so in one sentence: cautions read the data and the models, and a group that both miss is invisible to them.

**The code has moved since.** The join rewrote the reader. The first 15 samples of every law were fitted again at `38d874ad`: 1,665 readings, with the same coverage, firing and codes in all ([replay.py](evidence/counts/replay.py)). Repeat it at the final commit with 100 samples per law.

## The reading that X396 and X384 left open

Their screen of differences between policies at four thin laws had no reading without cautions. The declared gate is 0.90 on at least 200 such fits. The same 4,000 samples were fitted again at `38d874ad`, and coverage over all fits is as it was. All six contrasts pass: 903 to 1,000 fits without a caution each, covering 0.966 to 0.977 ([table](evidence/counts/policy_screen.txt)). `few_events` marks up to 10%.

## Next

The study is registered with X413's pull request: samples, ledger and report are in the run's folder, and the evidence page follows the plan, section 5. Nothing reruns.
