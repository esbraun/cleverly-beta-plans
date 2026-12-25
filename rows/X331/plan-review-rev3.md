**Verdict: amend then implement.** The method still holds, but stop rule (c) cannot fire on the laws it judges, and the "new limit" rerun cannot pass.

Plan rev 3 (`48e0f8ec8`) against rev 2 (`1a7f988b1`), changed text only. Code at cleverly-tmle `8edc2e2b`.

Counts: 0 blocker, 2 major, 3 minor, 1 nit. Old findings: 7 fixed, 4 partly.

## The 11 old findings

| # | state | note |
| --- | --- | --- |
| 1 small effects | **partly** | open about .858, but its rule cannot fire: finding 1 |
| 2 repeats, strata | fixed | the rules fit the code |
| 3 EP row | fixed | E1 matches `ep.csv` |
| 4 new limits | **partly** | the rerun cannot pass: finding 2 |
| 5 pass probability | fixed | the script gives the stated numbers |
| 6 p-value | **partly** | bounded values: finding 4 |
| 7 U undefined | fixed | |
| 8 numbers | fixed | |
| 9 two coverages | fixed | |
| 10 two lists | **partly** | finding 5 |
| 11 docs line | fixed | |

## New findings

### 1. Major. Stop rule (c) cannot fire on D1, D2, D5 or D6

Its limit is .08 of all fits labelled and missing. Few fits are labelled there:

| cell | labelled (value) | pilot coverage | fires only below |
| --- | ---: | ---: | ---: |
| D5 | .184 | .858 | .57 |
| D6 | .209 | .889 | .62 |
| D1 | .246 | .928 | .68 |
| D2 | .476 | .941 | .83 |

Yet 2a.4 says that the study "tests" it, and the red-cell table gives it an outcome.

The reason given is also too kind. The fall from .115 to .026 comes from removing 82% of the labels. Removing them at random from the extended intervals would give .017 (.184 x .090). The measure can reward harm too: on fresh draws of blip .05 W1, a limit on U of .30 moves the share from .025 to .018, while labelled coverage falls from .863 to .821.

The rest is honest: the plan sets .858 beside today's .885 and names the alternative.

**Remedy.** Call (c) a choice to accept these laws, not a test. Print .017 beside .026. For these cells, replace it with a check that can fail: a declared floor on labelled coverage at D5 and D6, for the value and each contrast, just under what the limits tell users. Ask the challenge to accept the .858 itself.

### 2. Major. The "new limit" rerun cannot pass

- **P3 gates on all draws.** A lower allowance limit changes labels, not intervals, so the rerun reads the same coverage.
- **C cells need 4,000 labelled draws of 8,000.** Shares with 20 covariates, on 3,084 fresh draws:

| limits | value | less no one | less everyone |
| --- | ---: | ---: | ---: |
| U .35, allowance .8 (the plan) | .775 | .775 | .764 |
| allowance .65 | .498 | .641 | **.410** |
| U .32 | .520 | .520 | .519 |
| U .30 | **.332** | **.332** | **.332** |

So P3's limit, or a U limit much below .32, makes C cells "undecided", and their rows read `experimental` whatever they cover. A lower U limit also hurts very small effects (finding 1), and D5 and D6 are not rerun.

**Remedy.** After a new limit, P3 gates on labelled draws, or its rows go straight to `experimental`. Size the rerun from the first run's shares at the new limit, and declare that size. Rerun D5 and D6 when U moves.

### 3. Minor. The numbers for users are not the lower end

The limits will say about .86, and .84 to .87 for contrasts. With blip .02 W1, which meets the same conditions, labelled fits cover .840 (2,106 fits), and the contrasts .839 and .815 (99% interval of the last: .790 to .838). With no effect, `labelled.csv` has .823, .780 and .808.

**Remedy.** Say that coverage can fall to about .82, and to about .78 for contrasts.

### 4. Minor. The p-value text does not fit a bounded value

"Still refused" is true for transforms and ratios. For a bounded value, `_map_null` (`influence:2869-2879`) gives p = 0 at or past a bound. Clipping the range then breaks the match with the interval: with estimate .95, `above` .3 and null 1.2, the range becomes .9 to 1 and p is 1, although the interval excludes 1.2.

**Remedy.** Keep p = 0 outside the bounds. Settle a null exactly on a bound, which the clipped interval can now reach. Correct the test row that expects a refusal.

### 5. Minor. The stop rules and the table still differ

- (b) is not in the table. If P4's labelled draws fail (b), the extension ends; the table only sets 10 folds.
- (c) covers "any such law". A fully labelled C cell that covers .91 ends the extension under (c), but only its own row under the table.

**Remedy.** Name the cells that (b) and (c) read, and which rule wins.

### 6. Nit

`influence:4750` is in `median_estimates`, which `median_derived` (`inference/results.py:1310`) calls.

## Checks that pass

Changed numbers match the three files. The 4,000 minimum is safe at the planned limits (lowest pilot share .68). The p-value range has the right direction, and `refute` can read a statistic of 0.

## Command

`regret_pilot.py OUT SECONDS 3 2000 P LAW main 10 6000000`, with `0.02 * w` added to `BLIPS` and labels as in `summarize.py`. Draws: blip .02 W1 11,820; blip .05 W1 9,948; 20 covariates 3,084.

## Remediation (rev 4)

| finding | answer |
| --- | --- |
| 1 | adopted: section 2a.4 calls it a choice, prints .017 beside .026, and part (c) is now a floor on labelled coverage at D5 and D6 that can fail. Failing it takes the label from every row. The challenge is asked to judge the choice |
| 2 | solved another way: the rerun is gone. No limit is chosen from the run. A red C cell or E1 makes its row `experimental`, a red P3 is read on its labelled draws, a red L cell returns the row to its plan |
| 3 | adopted: the limits say .82 and .78 |
| 4 | adopted, with the rule for a null on a bound and a test |
| 5 | adopted: (a) to (c) name their cells, and the section 5 outcome holds where both apply |
| 6 | adopted |

## Check of rev 4

**Verdict: ready after five small text fixes, no blocker.** Findings 1, 2, 3, 5 and 6 are fixed. Finding 4 is partly fixed. Nothing was run.

Finding 4: two statements are wrong.

- "As today", p = 0 outside the bounds holds only on the range-logit scale. Clustered fits use the identity scale and get an ordinary p-value (end of `_map_null`). Clipping the range there can give p = 1 for a null outside the interval. **Fix:** state p = 0 as a new rule for every bounded estimate with an allowance. Leave estimates without one at today's p-value, also on a bound.
- Section 4 asks for a finite statistic. On the range-logit scale its own example (null 1.2) has an infinite one, and so does a null on a bound with an empty range. **Fix:** ask for it only when the clipped range is not empty.

New contradictions:

- Section 5 says that 5 folds "stay as declared or the label goes", but a red P4 moves them to 10 and a red P5 adds a 2,000-row condition. **Fix:** name both as declared exceptions.
- Stop rule (c) and the P3 line make "every row" of section 1 `experimental`. That table also holds `ey_learned_rule` and `T57.in_sample`, which do not change. **Fix:** say "every row that gets the extension".
- Rule (c) does not say whether it reads observed coverage or a confidence limit. **Fix:** declare which.

All five corrected in the committed rev 4.
