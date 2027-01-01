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

## 4. Result of the screens

The lines above are commit `fe9a421c`. The draws came after it. One change to the script followed: a thin draw can show one outcome value in every row, which no version of the package can fit. It is recorded as "no fit" (one draw of 12,000).

**Every ratio route passes, for RR and OR** ([output](ratios.out), [draws](draws/)).

| route | ordinary law, RR / OR | SE over SD | thin law, no caution, RR / OR | given back, RR / OR |
| --- | --- | --- | --- | --- |
| rule | .957 / .956 | 1.029 | .958 / .961 | 101 of 102 / 102 of 102 |
| known stochastic plan | .959 / .956 | 1.035 | .943 / .941 | 125 of 125 / 125 of 125 |
| three levels | .949 / .946 | .998 | .958 / .958 | 106 of 106 / 106 of 106 |
| one longitudinal decision, 2,000 draws | .944 / .942 | .969 | .959 / .959 | 245 of 245 / 245 of 245 |
| two decisions, last outcome | .956 / .955 | 1.012 | .952 / .954 | 129 of 129 / 129 of 129 |
| two decisions, event risk | .944 / .943 | 1.003 | .942 / .942 | 144 of 144 / 145 of 145 |

One longitudinal decision read .950 for SE over SD in its first block. That is within one Monte Carlo error of the line, so it got its second block.

**Event curves pass** ([output](events.out)), on 1,000 draws of each law.

| law, visit | all levels paid | no constant level |
| --- | --- | --- |
| `swapped`, 2 | 346 of 412 (.840) | 469 of 582 (.806) |
| `unequal`, 3 | 478 of 571 (.837) | 343 of 428 (.801) |
| `swapped`, 1 | 203 of 203 | 696 of 797 (.873) |
| `unequal`, 1 | 265 of 265 | 616 of 735 (.838) |

With a paid level the interval covers no worse, and mostly better, than without one.

## 5. What the plan must say now

1. **Ratios.** All six routes return, for RR and OR. In a pair with a constant level, pay every positive amount, with no line of 1.3. Do the same for the difference of the December revision, so that one rule holds for both. All other conditions, exclusions and tests of part A stand. Test A3's "actual unpaid `empty_shared`" becomes a draw that is paid in full, with the line of 1.3 as the mutation.
2. **Event curves.** Replace "keep withheld" by the narrow rule of section 2, for the single-event, unpooled hazard `LTMLE` within X353's reach. Match by rows, not by counts as my script does. Controls: a level of ones, a level with rows outside every cell, a cell without order or mass, a cell at an earlier visit only, and a fit with one paid and one unpaid level. Functions of such means follow the means.
3. **Studies.** With these two rules no gate of `policy-ratio-interval` should turn. The reading of the remaining registered draws (five cells of that study, and the eight gated cells of `thin-node-supplement` with the narrow rule) checks that on the finished build, before the merge. That is the only part of the Google job still needed: about 24,400 and 17,300 draws, 3 to 4 CPU-hours. The sentence that the verdicts of `thin-node-supplement` no longer hold goes. *(Corrected on 2027-01-01: four coverage gates of that study turn when newly hidden intervals count as misses. See [the full reading](../event-draws/README.md).)*
4. **Evidence page.** X353's intervals cover .80 to .84 at the two reported visits above, with or without a constant level. X387 gets this as a finding.
