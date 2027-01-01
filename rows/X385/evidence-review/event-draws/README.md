# The event draws on the finished build

Independent reading, 2027-01-01, at `91b14ccb` (the event curves joined with main). The change to pairs cannot move a single risk, so this reading stands for the later commits.

**The rule works as written, and it hides more than my review said.** All 24,400 registered draws of the eight gated cells of `thin-node-supplement` were fitted again with [last.py](../../evidence/ratios-events-build/last.py). No estimate and no standard error moved in any arm, and the same fits fail as before. What changes is which intervals are shown.

## The public result against the rule

[evpub.py](evpub.py) refits the 2,000 fresh draws of my screen (`swapped` and `unequal`) through the public API. At all 6,000 risks the interval is there exactly when the ordinary one is there and my own count says that every constant level is paid. Its limits are the ordinary ones. The coverage counts repeat the earlier ones (346 of 412, 478 of 571).

## The registered draws

At the gated visit, for the shipped rule ([table](table.out), [all gates](gates.out)):

| cell, visit | samples fitted | newly hidden | of those, recorded as covering | flagged, coverage as misses | flagged, coverage of shown |
| --- | ---: | ---: | ---: | ---: | ---: |
| `light`, 3 | 2,400 | 167 | 136 | .872, red | .983 |
| `rare`, 3 | 3,989 | 707 | 609 | .745, red | .988 |
| `rare_mid`, 3 | 5,983 | 446 | 314 | .881, red | .980 |
| `rare_high`, 3 | 2,389 | 577 | 562 | .688, red | .995 |
| `rare_low`, 3 | 2,389 | 8 | 7 | .989 | .992 |
| `rare_zero`, 3 | 2,392 | 0 | 0 | 1.000 | 1.000 |
| `unequal`, 1 | 2,400 | 0 | 0 | 1.000 | 1.000 |
| `swapped`, 1 | 2,400 | 0 | 0 | 1.000 | 1.000 |

The study's recorded gates read the intervals that are shown, and name the share that is not. Read that way every coverage, width and gain gate holds. One control turns: in `rare_mid` the old variance now covers .905 of the samples left, above its line of .90, because the samples in which it failed most are hidden. With newly hidden intervals as misses, four coverage gates turn red. The page must give both readings.

## Why they are hidden

[evwhy.py](evwhy.py) looks at the first 150 newly hidden risks of each of the four cells. In all 600 a level consists of ones only: everyone at risk at that treatment level had the event at the last visit. X353 adds variance for paths without an event, never for paths where everyone had it. So the interval leaves that variance out without a word, which is the fault of this row. Of these 600 intervals 510 covered (.81, .89, .72 and .99 by cell).

At earlier visits the same kind of level covers badly (`rare_mid`: 14 of 57 at visit 1 and 72 of 218 at visit 2). So the loss is right as long as nothing pays for such levels.

**Finding for a later row:** a mirror of X353 for paths where everyone had the event would give most of these intervals back. Up to 24% of the samples lose one (`rare_high`).

## Correction to my review

[My review](../ratios-events/README.md) of the revision said that the sentence on the study's verdicts could go, because no gate would turn. For `policy-ratio-interval` that is still to be read. For this study it was wrong: the pilot already showed 3 to 17 of 100 such losses per cell, and I did not carry them to the gates.
