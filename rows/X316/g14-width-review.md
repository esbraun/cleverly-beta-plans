# X316 independent G14.three_arm width review

**Block on deployed retention.** Both GCP passes exited 2. The
[recorded report](https://github.com/esbraun/cleverly-beta-plans/blob/dd68127d496a365fa6e056478ef0df770f916b84/rows/X316/width-census/meta/report.json)
names only `deployed`. I read its stored results and ledger against the
[design](width-design.md) and [plan §4](width-plan.md). V `8f693ae556ce`
calls the unchanged P `4332c5dfc772` recount and view comparison. This review
uses those recorded decisions without rerunning the audit. It makes no
interval calibration claim.

## What failed

The sole scored Wald difference (arm 2 minus 0 at visit 3, n=2,000)
needs 1,592 of IDs 0–1599. Both terminal regressions ran on every ID.
Zero losses, constant paths, empty regressions, inside draws or event-floor
failures. Answered and kept counts coincide.

| Reading | Kept | Failed | Shortfall |
| --- | ---: | --- | ---: |
| Historical, three decimals | 1,592 | tail | 0 |
| Former raw | 1,592 | tail | 0 |
| Corrected empirical | 1,592 | tail | 0 |
| Corrected deployed | 0 | 0–1599 | 1,592 |
| Restricted diagnostic | 1,592 | tail | 0 |

Each passing reading keeps exactly 99.5%. Neither rounding nor deriving
corrected pairs moved membership against history. Only the 1,592 outside
the construction tail lose membership under frozen caps and regain it
under either corrected alternative. All eight tail IDs were scored.
Their unresolved arm 2 reads under the diagnostic follow.

| ID | Visit 2 | Visit 3 |
| --- | --- | --- |
| 84 | 446 rows | |
| 97 | 427.41551613090496 event units | |
| 124 | | 156 event units |
| 305 | | 341 rows |
| 986 | 445 rows | 344 rows |
| 1364 | | 156 event units |
| 1417 | 419.0385374271666 event units | |
| 1585 | 445 rows | |

All four historical outcome caps have empirical witnesses at horizon 3.
Visit 2 retains 15 columns at 432.61 event units and 448 plan rows
respectively. Visit 3 goes from 23 to 31 at unchanged minima of 164
event units and 348 rows. Same role, unit and timing, weakly larger
ceiling and equal minima preserve every old match under the same
tolerance and actual-width event floor (164 ≥ 4 × 31). The converse
fails. Each terminal arm needs 1,550 rows inside the ordinary rule,
yet arm 0 had 443–569 and arm 2 had 341–454. Both terminal units
remain open under deployment on every ID because neither cap answers
31. The five visit-2 misses above persist too. This is a structural
scope failure.

## Exact view differences

Each of report and repeat has identical results. Per phase there are
43,200 actual checks plus 1,600 reverse projections, with 16,000 changed
records. See `ledger[i].views.changes` in the linked report for every
ordered open list and complete reason. Projections add no draws.

* Per direction, base → corrected head → diagnostic gives 1,592
  supported → experimental → supported and eight experimental throughout.
  All 1,600 open lists and reasons change at each step. Forward head opens
  are [30,31,6,7], inserting 32 after 31 on 84, 986, 1585 or 33 there
  on 97, 1417. Reverse puts [6,7] first. Tied head warnings select
  arm 2 forward and arm 0 reversed on 389 and 713 (85 and 71 effective
  events respectively). The diagnostic restores every base label and
  open list. Only 124, 305, 986 and 1364 retain different base-to-diagnostic
  reasons because the terminal warning now describes 31 columns.
* The three visit-3 risks, arm 1 minus 0 and both components of each
  visit-3 difference stay experimental. Base to head changes 12,800
  reasons and 12,798 open lists. At ID 1112 arm 1 risk and component 0
  of arm 1 minus 0 retain [18,19,20,21]. The diagnostic changes no
  neighbor state against head. All 27,200 earlier checks are unchanged.

## Decision

Stop registration and adaptive implementation. X316 should seek explicit
scope revision and independent review for a separate historical correction
only for G14.three_arm Wald/Wald, cause 0, visit-3 difference 2 vs 0 and
reverse, unshared outcome at visit and horizon 3. The diagnostic adds
only the two terminal 31-column pairs above (164 units = 41 minority
events). It would newly answer widths 24–31 where other conditions pass,
including 24 on 500 rows with 100 minority events. Restoring historical
labels here cannot rule out that expansion elsewhere. No deployment,
CSV change, rebaseline or rerun is authorized by this result.
