# X352 plan review, rev 4: the fixes

**Verdict: implement.** One minor finding is left, and it is a text edit. No repeat review is needed.

Read: `git diff 52ab9fbd ed3bb843 -- rows/X352/`, plan rev 4 at plans commit `ed3bb843`, X334 plan rev 8, code at cleverly-tmle `581e1a3a`.
Counts: 0 blockers, 0 majors, 1 minor, 0 nits. I ran no new fits.

## The nine findings of the [second review](plan-review-2.md)

| finding | state | reason |
| --- | --- | --- |
| 1 "share a row" | closed | Sections 1 and 2a.2, and assumption 4, use X334's meaning, a positive weight in both means at some node. T3 has (1, 1) against (1, 0). The registered ratios get a check for regimens that part later |
| 2 bands | closed | Section 6 has the half-width, the critical value and the diagonal as in X334. T13 holds a band of `ey0`, `ey_obs`, `par` and `paf`. The tilt row now agrees with section 2a.2 |
| 3 incremental effects | closed | In scope with the same record. The script applies the rule of item 5 to the last pass of the loop. The cell `incremental_rare` has a control. What is left is text, below |
| 4 shared group | closed | The cell `shared_event` has the rule without the group as a control: .895 against .982. The plan says that `part_first` and `early_event` test the early groups only |
| 5 length gate | closed | It claims a third, and says that a fifth lands on the limits |
| 6 the 12 laws | closed | Seven laws with two deciding strata, and five with few rows in one |
| 7 scale names | closed | T3 names one per route |
| 8 two times | closed | Section 1 and T3 |
| 9 X334 rev 8 | closed | Cited. No number depends on the change |

## Changed numbers

| number | verdict |
| --- | --- |
| `shared_event`: .850, .895, .982, misses .018 and .000, length 3.20 | match `nodes.txt` |
| `incremental_rare`: .903, .915, 1.000, length 2.40; the six laws .903 to .970 today and .939 to 1.000 with the rule | match `mediation_incremental.txt`. One of 6,000 fits stopped with an error, at another law |
| Sizes: every cell .999 or more, every floor control above .999, all together .99 | match `size.txt`, which gives .994. The two new cells use the pilots' rates |

## Finding

### 1. Minor: five places do not mention what sections 1 and 3 now say

- Section 2a.2, the mediation row, lists the indirect effect and `ratio()` only. T3 reads "one fit per covered route of section 2a.2", so the incremental effects get no route test. Add them to the row.
- Section 2a.4 gives no reading for a red `incremental_rare`, though it is a primary cell. Put it beside `mediation_rare`.
- Section 6, `covariance()`, names `par` and `paf`. `MediationResult.covariance` uses the same function, so the diagonal for the indirect difference and the incremental effects needs the part too, and T13 a case.
- T11 exempts static arms only. Section 2a.2 also exempts static regimens that part at the first node.
- Section 7 names the mediation page for the interval of `ratio()` only. Add the indirect difference and the incremental effects.

## Remediation (plan rev 5)

The one finding is adopted at its five places: sections 2a.2, 2a.4, 4 (T11, T13), 6 and 7.
