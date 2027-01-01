# X425: tilted attributable intervals that reach past the possible change

Opened on 2027-01-01 from the [independent plan review of X399](../X399/independent-plan-review.md).

**What is wrong.** The tilted `par` and `paf` allow for hidden outcomes by the slope of the tilted mean. When few responders all show 0 and the tilt is positive, the slope is up to exp(tilt) times too large. The interval then reaches past any change that is possible. It covers, but it says nothing.

**Size** ([cover.py](../X399/independent-plan-review/cover.py) with `RULE=exact`, 500 to 600 fits per law). `RULE=exact` uses the exact change alone.

| law | PAR median length, slope kept | exact change alone | PAR covers, slope kept | exact change alone |
| --- | ---: | ---: | ---: | ---: |
| `few`, tilt 2 | .75 | .19 | .974 | .977 |
| `two_p2`, tilt 2 | 1.54 | .30 | .993 | .993 |
| `ref_p2`, tilt 2 | 1.01 | .24 | .999 | .998 |
| `multi`, tree outcome model | 1.29 | .27 | .876 | .844 |

**To settle**

1. The loss in `multi`. Most misses there come from responders who do not all agree, where the slope helps by accident.
2. The change shortens intervals that are shown today, so probe the tilted rows of the registered study `policy_ratio_interval` first. On its `paf_missing` law at tilt 2 a probe of 500 fits gave .988 at .86 times the length.
