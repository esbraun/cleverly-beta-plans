# X343 independent plan review, the separated top group: check

Checked 2026-12-28 against plan rev 7 (1f632eaa) and cleverly-tmle 018cb821. The [report](independent-plan-review-3.md) read the new clause only. Both findings are right. **After the check: 0 blockers, 1 major, 1 minor, no hold.** Two small changes close them. Both were run here, so no further plan review is due if the plan takes them as written.

| # | finding | reported | checked | closed by |
| --- | --- | --- | --- | --- |
| 1 | the decision turns on row order or units when a limit is hit exactly | major | minor | a relative tolerance on both comparisons |
| 2 | one or two larger rows hide a silent top group | major | major | the first gap whose group qualifies, in place of the first gap |

`evidence-review/any_gap.patch` holds both changes to `probes/sim.py`. `RULE=1` in the environment turns the second one on.

## 1. Exact limits

**Reproduced** (`evidence-review/tie.py`): with score levels in the ratio 10 to 5 to -1, or with a top group that holds exactly half of a side, 200 row orders in four units give two answers. The group is found in 112 and 103 of them. With the tolerance it is found in all 200, for both.

**Severity.** Minor. It needs a limit that is hit to the last digit, which a score with few rounded levels can do and a continuous one cannot. But the same data must not give two answers.

**Change.** `q[1:] <= .5 * q[:-1] * (1 + 1e-12)` and `cs >= .5 * cs[-1] * (1 - 1e-12)`, as the .9 rule has it. Tests: the two laws of `tie.py` under several row orders and units (mutation: the tolerance removed). The planned tests at .45 and .55 stay.

## 2. Larger rows above the group

**Reproduced, and common enough to matter.** `evidence-review/outlying_dose.py` is `wide.py` with two of the 48 high doses moved from about 1 to 2 or 2.5, 250 draws a law. Each cell gives the number of intervals and their coverage:

| two doses at | law | shown today | silent and shown, first gap | kept, first gap | silent and shown, first qualifying gap | kept, first qualifying gap |
| --- | --- | --- | --- | --- | --- | --- |
| 2 | risk .03 + .06v | 250: .828 | 29 of 40 | 239: .862 | 0 of 40 | 210: .967 |
| 2 | risk .05 | 250: .856 | 56 of 89 | 217: .871 | 0 of 89 | 161: .981 |
| 2.5 | risk .03 + .06v | 248: .823 | 17 of 40 | 225: .902 | 0 of 40 | 208: .957 |
| 2.5 | risk .05 | 249: .859 | 32 of 89 | 192: .927 | 0 of 89 | 160: .988 |
| 2 and 2.5 | risk .3 | 500: .928 | none silent | 500: .928 | none silent | 500: .928 |

**Severity.** Major. Two outlying doses above a group of high ones are ordinary data, and they switch the clause off for about half of the silent fits. No interval gets worse than on main.

**What the change costs.** Almost nothing on the laws tried. No fit with a varying top group is withheld (0 of 1,239 above). On 3,927 coefficients with a lognormal modifier (`heavyn`, `heavyb`, `heavyr`, `heavyb2`, `heavyr2`) it withholds one more. On 900 `IPSI` coefficients, 600 fits of `wide.py` (one law with weights, one with two horizons) and 200 score fits, no decision moves.

**Change.** Section 2.2: "Order the side's entries by |l|. The gaps are the places at which the next |l| is at most .5 of the last one. Take the first gap whose entries above it are at least three and hold at least half of the side's sum of squares." The rest of the clause stays. Tests: the report's four-level score, and one silent draw of `outlying_dose.py` with two doses at 2 (mutation: the first gap alone).

Not measured: the change with clusters.

## Remediation in plan rev 8

Both changes are taken as written, in section 2.2 and in `probes/sim.py`, with their tests in section 4. All probes were run again with them. The change also holds with clusters, which the check had not measured: with two of 48 high doses at 2 it withholds 195 of 195 silent fits and 0 of 605 varying ones (results, section 5).
