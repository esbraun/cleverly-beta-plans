# X352: check of the closing read of plan rev 10

Checked: the [closing read](independent-plan-read-rev10.md) of plan rev 10 (`11b4980b8db1`), commit `abfcd1f0`. The session that wrote the plan made this check. New fits are in [tilt_withhold.txt](evidence/tilt_withhold.txt), on X334's build `61b1a14a`.

**Result: the two old blockers are closed. The new blocker, both majors and both minors are confirmed.**

| finding | verdict | answer in rev 11 |
| --- | --- | --- |
| Blocker: the slope understates the change of a tilted mean when a few responders all had the event | confirmed, and the mirror image too | section 2, "Where a tilted bound is withheld"; section 2a.1, "Few responders with one outcome value"; T15; the cell `tilt_few`; the row [X399](https://github.com/esbraun/cleverly-beta-plans/blob/933699c65a17cb9054ff94151423a9930bf87dce/rows/X399/scope.md) |
| Major: "one residual" as a paired control has a gap of 0 | confirmed from their counts: 2 misses of 500 with and without it | section 5, "Paired controls", names the full rev 9 record. T12 tests the residuals |
| Major: `paf_missing` does not carry the labels that the plan gives it | confirmed: on 2,000 new fits every tilted `par` reads `targeted_descriptive` | the table and "Labels" in section 2a.1; the cell `paf_missing_plain`, where the reads are supported |
| Minor: shared slope and chances are an approximation of the credit | confirmed by reading | section 2, "Tilted bounds" |
| Minor: 40 levels with trees cover .828 to .866 | not run again; the label is already descriptive | section 2a.1, last paragraph |

## The blocker

At their two laws the rule of rev 10 covers .906 and .896 of 2,000 new fits each, for the tilted `par` at gamma 2. Their figures are .894 and .885 among `targeted` bounds. At the mirror law, where events are the common value, it covers .904 at gamma -2 and .917 at gamma -1. The bounds at gamma -1 read `targeted`.

In a first draw of 1,000 fits a law, the samples where the slope misses and the exact change does not are those whose one or two responders agree. There .92 or more of the bounds miss.

## The condition

Two ways were open: the exact change in the interval, or withholding. The plan withholds, and the exact change becomes X399. The condition is that the exact change would raise the standard error by over 1.1. The limits 1.1, 1.2 and 1.3 held back almost the same fits in a first draw (seeds 3540 and 3541). 1.1 was then committed (`c523e904b`) before the draws of seed 3550 that the plan reports.

- Shown bounds of the tilted `par` cover .950 or more at all 15 laws, and .955 or more at the 11 with few responders.
- Four pairs of laws lie outside the condition by design, with 4 to 30 expected responders. The shown bounds cover .955 to .991 there.
- Withheld at the ordinary laws: 5 of 2,000 fits at one law and one gamma, and none elsewhere.
- The price is at 2 expected responders and gamma -1, where .628 of the bounds are withheld and all of them would have covered.

## An error of my own on the way

The first run formed the treatment chance as the stored product over the bounded chance to be observed. In a stratum without responders that gives .012 for .4, and the hidden mass is lost: .78 to .85 of the bounds covered at the two laws with gamma of 1 and -1. The plan already keeps the two chances apart, and T12 now names this trap.

## The comparison of rev 11

The [comparison](independent-plan-compare-rev11.md) finds all five amendments in the plan and no wrong result in the new table. All of its corrections are right, and plan rev 12 takes them.

- They are taken in its words, but for joining sentences and the points below.
- The .68 miss rate is left out, as it offers. Its counts were never saved.
- It asks for an outcome when `tilt_few` shows no bound and does not name one. Rev 12 says that the cell fails.
- The registered study that withholding reaches is named: `missingness_tilt_inference`.
- The label counts of the closing read stay beside its new sentence on labels.

No rule, limit, law or gate changes, and no new number is added.
