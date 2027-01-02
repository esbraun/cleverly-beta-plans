# X413: second reading of the switch to named cautions
**The rule and the numbers are right. One fault and ten outdated tests are left.** 2027-01-02. Read `5e56e586` (codex/x413-switch) against [the first review](switch-review.md). Small corrections by the reviewer: `f020db89` and `323dfcde` on claude/project-thread-eyeqgy. The builder must read them.

## Checked

- All 813 numbers, intervals, p-values, statuses, labels and influence curves of 232 fits equal `b37aa71d`, and so `4c56fd8f`. All 21 refusals are the same.
- All 253 kinds were printed again and every distinct caution block was read. The longest is 23 lines (142 before), the middle one 4. No inner name is left. No caution stands on a withheld estimate.
- The four blockers are repaired: groups carry their labels, equal row names in a forest plot keep both findings, non-events stay non-events in the truncation plot, the refusal of marginal bounds gives its reason, and `few_events` of `ContinuousLongitudinalTMLE` counts events below 10.

## Corrected by the reviewer

- "The effect of the limits could not be checked" was printed wherever overlap was not checked, also where the limits had been checked. Each is now said on its own, and the early returns name both.
- "people so unlikely to get arm 0, for the people of arm 1 that" became "people of arm 1 so unlikely to get arm 0 that".
- "never: plan never" and "follow never" became "plan never" and "follow plan never". In a figure of several methods the row name stays, because the plan's name dropped the method.
- The stratum's phrase, a coefficient that named itself twice, and plural consequences.
- Text that nothing prints any more: `dose_few_rows` and the two sentences on whether a study measured a curve's band.
- Nine tests that held the old texts. The repair report named none of them.

## Left for the builder

1. When `same_rows` is the only caution, the interval keeps its † and no note explains it, because the warning about too many columns takes its place. Print one line that points to that warning.
2. Ten tests hold a text that is meant to be gone: a band or bootstrap now says "The cautions above apply to the band too." Each was judged one by one; none hides a lost finding.

## For later

- X414: `lines()` reads the old support reason to know whether that warning is printed. Step 7 removes the reason, so it needs another source first.
- The notebooks need a full rerun on the final commit. 27 of 28 ran without an error on `b37aa71d`; `twins-causal-inference` needs about 2.5 hours.
- Before the merge: join with main, where three pull requests that touch these files are about to land.
