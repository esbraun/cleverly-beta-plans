# X414: second reading, rev 2
**Cleared for building after X413, with one small change made here.** 2027-01-02. Plan rev 2 at `4b760c18`. Its last pull request waits for X418.

| finding of the first reading | now |
| --- | --- |
| 1, blocker: the registry rebuilt as predicates | repaired. One test, an interval without a caution, and a small width record |
| 2: the replay could not see a licence | repaired. `grid.py` ran again here on `4faa773c` with the same result |
| 3: the table of 628 | deleted, one line from X418 |
| 4: the marginal bounds as a missed reader | repaired, with a search for others that found none |
| 5: copied evidence | repaired. Only the registry's own texts move |
| 6 to 9 | taken in |

**The 23 readings that differ with and without the caution are right.** Every one carries `poor_overlap`, 5 of them `limits_bind` too: 18 tilts and 5 plain bound limits. A fit that warns of poor overlap should not have a limit between the studied values read as covered. By kind of change, 229 tilts gain a licence and 5 bound limits lose one.

**Changed here.** The marginal bounds can also bound a target that the fit did not report. It has no cautions to copy, and the refusal that goes covered it. Without more, a fit with 10 clusters would give such bounds in silence. They now read `few_clusters` from the target's own rows and say that the other counts were not checked. One test is added.

**Not checked:** the full replay, which needs the built candidate, and the placing of the 425 texts, which the evidence pull request shows.
