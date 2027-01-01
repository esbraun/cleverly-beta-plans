# X399: report the tilted bounds that X352 withholds

Opened on 2026-12-30 from the [closing read](https://github.com/esbraun/cleverly-beta-plans/blob/b380f195d0917cd15f389b2b14646808d84a9a40/rows/X352/independent-plan-read-rev10.md) of X352's plan rev 10 and its [check](https://github.com/esbraun/cleverly-beta-plans/blob/b380f195d0917cd15f389b2b14646808d84a9a40/rows/X352/independent-plan-read-rev10-check.md).

**What is missing.** `missingness_tilt` tilts the outcome of the rows without one. X352 adds a variance for hidden outcomes to the tilted `par` and `paf`, by the slope of the tilted mean. With very few responders in a stratum, all with one outcome value, the slope is too small, and X352 withholds the bound. The exact change of the tilted mean would let the library report it.

**Evidence** ([tilt_withhold.txt](https://github.com/esbraun/cleverly-beta-plans/blob/b380f195d0917cd15f389b2b14646808d84a9a40/rows/X352/evidence/tilt_withhold.txt), 2,000 fits at each of 15 laws, in sample, one yes/no covariate, at gamma of -2 to 2). The column "exact" is the interval with the larger of the slope and the exact change, on all fits.

- Where the slope alone covers .896 to .917 the exact form covers .980 to .994, for the tilted `par`.
- At the four ordinary laws and the ones with 16 or 30 expected responders its mean length is 1.00 to 1.01 times that of the slope, and the tilted `par` covers .950 to .993.
- The tilted `paf` covers .939 to .995 with it. The low end is a law with 2 expected responders at gamma 1.
- X352 is merged (cleverly-tmle #1397). The worked reference is `tilt_check` in [ratio_hidden.py](https://github.com/esbraun/cleverly-beta-plans/blob/b380f195d0917cd15f389b2b14646808d84a9a40/rows/X352/evidence/ratio_hidden.py), and the solves are those that X352 passes on.

**Priority: S3.** After X352 no wrong interval is shown. This row gives back bounds that are withheld, and it is small once X352 is merged.

**Questions for the plan.**

1. The change starts at an outcome chance of exactly 0 or 1. Is the fitted regression the better start when it is far from both?
2. More covariate levels, several strata with few responders at once, cross-fitting, and flexible models were not tried.
3. In samples with a few responders of whom not all agree the bound can still miss. The exact change does not reach them.
4. If it holds, the condition of X352 is removed and not kept beside it.
