# X138 A2 report, revision 2

**Ready for independent review. Google calibration pending.** Only a new run can qualify prices.

## Rule in three sentences

Give mid columns their own forest rate proportional to rows times log depth, and let dense width affect the classification price at rare prevalences.
Scale the linear lasso's near-boundary term by one plus the binary share as a proxy for one-hot collinearity, retaining κ≥1.25.
Freeze before disclosure and require every fresh in-range prediction within 1.5× of both raw and adjusted medians, leaving the other three pairs frozen.

## What changes for users

Keep the omission at major severity. Three of 58 single-thread development entries missed, one per pair.
All nine engine entries passed individually, yet all lost their price. All eight engine designs use a forest.
On the binary ATE example it consumed 26.9 of 35.6 seconds, about 76%. This sample cannot estimate population frequency.

BASE b5160acf already prices both boosting tasks and logistic lasso. A passing pair could add planning seconds and trigger CostWarning above one hour
of best-case wall time. Existing subtotal wording stays. Serial and search warnings remain independent.
No estimate, interval, inference label or caution changes.

## Evidence and hardest inputs

The extract reproduces factors 2.060, 1.517 and 1.644. Exploratory repairs reduce them to 1.179,
1.098 and 1.045 against the harder median. A predictor knowing both medians needs at most 1.004×
over all spent entries. None of these cases counts toward acceptance.

- Mid-only forests at 60 columns took 1.89 to 14.42 seconds and 9.99 to 89.31 as rows grew from
  2,500 to 18,000 despite fewer levels. Node thresholds saturate, row scans continue.
- Rare dense classification at 10,000×355 took 71.54 seconds. The mid change alone predicts 39.47,
  the width interaction 73.58. Leaving out wide rare anchors exposes a 1.705× miss.
- At 501×320 the proposed lasso spans 0.269 to 0.476 seconds by binary share. This prediction is unmeasured.

## Studies and decision

Zero statistical reruns or CPU-hours across 253 declarations and 4,260 summary rows.
The Google run needs about 18 windows, 409 grid cells, 12 triples, 61 primary tests and six thread checks.
Projected 9.54 VM-hours and USD 3.83. Budget 10 VM-hours, 40 core-hours, about USD 4. Each pair stands alone. A thread miss removes that threaded price.
New tests cover one-hot blocks at 557, 643 and 169 rows, long mid forests at 60,001 and rare mid classification at 11,003.
All 31 proposed test row counts are disjoint from both allowed datasets. At observed repeat noise the gate
usually accepts even 30% overprediction. A 30% underestimate passes about 54% of the time for lasso
under the stated stable independent noise assumptions. The promise is “within a factor of 1.5 on the tested designs”.

## Open questions and limits

Keep the range and test binary share directly. Retain the rarity test even if it rejects classification.
Keep the frozen prices and separate session provenance. Cross-session accuracy remains unknown.
I checked the locked tree source and BASE pricing routes. I did not run timings, generate engine captures,
read protected results, verify designs against outside work or inspect omitted study draws.
The sparse checkout lacks the external engine route sources. Confirm capture sizes and dependencies on Google
before timing. No library code or calibration harness was built.
