# Review of the revision for ratios and event curves

Independent review, 2027-01-01, of [the plan's January revision](../../plan.md#revision-of-2027-01-01-ratios-and-event-curves) at `87b64d12`. Library: `ed1d27b3`. Sections 1 and 2 and the lines of section 3 were committed before any draw of section 3 was fitted.

**Verdict: two majors. The revision withholds more than its reason allows.** The reason of this row is a variance that an interval leaves out without a word. Where the interval holds that variance, the reason is gone, and a study that the interval passed still counts. The revision asks such an interval to prove itself again. That turns the order around: main shows it today, with a registered study behind it.

## 1. Major: a small unpaid amount should be paid, not withheld

With two or more decisions X352 adds its bound only when it raises the standard error by more than 30%. The revision withholds a ratio with a constant level whose bound stays below that line. This hides 1,523 of 4,000 intervals of `empty_shared` and turns a registered floor red (.616 against .92).

The line of 1.3 is there because several decisions give many chances to find a small group with one outcome, and adding the bound each time widened intervals at ordinary risks. In a pair with a constant level the choice is not between narrow and wide but between wide and nothing. So **add the whole bound when a level is constant, whatever its size**. The interval is at most 30% wider than main's.

[unpaid.py](unpaid.py) does that for every such registered draw:

| cell | draws | main today covers | with the whole bound |
| --- | --- | --- | --- |
| `empty_shared` | 1,523 | 1,439 (.945) | 1,462 (.960) |
| `early_event` | 40 | 40 | 40 |
| `shared_event`, first 2,696 | 12 | 12 | 12 |

`empty_shared` then covers 3,924 of 4,000 (.981), and no gate of the complete cells turns. The difference should follow the same rule, since it is the same code and the same argument. One registered draw (`policy_pair` 1955) gets its interval back.

## 2. Major: an event curve needs the narrow rule, and the narrow rule is simple

The revision keeps every mean withheld, because flagged draws covered badly at two visits. But draws **without** a constant level cover as badly there. The constant level is not the cause. And the eight gated cells lose 20% to 99% of the intervals that X353 corrected, with coverage of .948 to 1.000.

The narrow rule: a constant level is paid when its value is 0 and **every scored row of it with a nonzero coefficient lies in a zero-event cell of X353 at that horizon**, with order and mass. The interval stays when all constant levels of the mean are paid. [evpaid.py](evpaid.py) reads it on the first 100 registered draws of each cell (at all three visits) and on the 100 fresh draws of the plan's pilot ([output](pilot.out)). At the gated visit:

| cell, visit | all levels paid | some level not paid | no constant level |
| --- | --- | --- | --- |
| `light`, 3 | 37 of 38 | 3 of 5 | 53 of 56 |
| `rare`, 3 | 23 of 23 | 10 of 12 | 55 of 57 |
| `rare_mid`, 3 | 36 of 36 | 3 of 6 | 46 of 49 |
| `rare_high`, 3 | 27 of 27 | 17 of 18 | 51 of 51 |
| `rare_low`, 3 | 77 of 77 | 1 of 1 | 15 of 16 |
| `rare_zero`, 3 | 100 of 100 | none | none |
| `unequal`, 1 | 22 of 22 | none | 64 of 78 |
| `swapped`, 1 | 19 of 19 | none | 69 of 81 |

Over all cells and visits before the two weak ones, the levels that are not paid cover badly (`rare_high` visit 2: 17 of 22, `rare_mid` visit 2: 1 of 7). The rule separates the two groups, which is what this row is for.

At the weak visits all constant levels are paid and the groups agree: `swapped` visit 2 covers 34 of 41 and 28 of 39 with one, 49 of 59 and 47 of 61 without. `unequal` visit 3 covers 42 of 58 and 56 of 63 with one, 32 of 42 and 31 of 37 without. That weakness is X353's, on visits its study only reports. It is a finding for the evidence page and for X387, not a reason to hide.

A level whose rows all had the event stays withheld, and so does everything else that the revision lists as closed.

## 3. Screens, with lines fixed before the draws

**Ratios.** The plan's streams, sizes and lines stand, with section 1's rule ([script](screen_ratio.py)). Each of the six routes, for RR and OR apart:

1. Ordinary law: coverage at least .925 with losses as misses, and mean SE over SD in [.93, 1.07].
2. Thin law: at least .90 among draws without a caution.
3. New: at least .90 among the intervals given back, both laws together, if there are 30 or more. With fewer, they are reported.
4. New: a reading within one Monte Carlo standard error of its line, or fewer than 100 clean draws, gets **one** more block (1,000 to 1,999). The pooled reading then decides, and below the line the route stays closed. The plan left the number of blocks open.

**Event curves.** Fresh draws 100 to 999 of `swapped` and `unequal`, read with the 100 of the pilot, which I have seen. At `swapped` visit 2 and `unequal` visit 3, the intervals with all levels paid must cover no more than .05 less than those without a constant level. At visit 1 of both they must cover at least .925. Otherwise event curves stay withheld.

Before release, the eight gated cells are read again with the rule on all registered draws, as the plan's job does with the wide mask.
