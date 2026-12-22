# F18 step 7: the result, and the diagnosis of its one failure

**Verdict as declared: FAIL.** The `implementation` gate fails on its safety check (488 mismatches
in 710,000 fits). Every other gate passes: calibration, coverage, bands, rule 3′, the ATT pool, ATT
rule 1′ and the mutations. The run is complete: 194,000 replicates in 1,290 units, no errors, at
`0d99f0708cb29cd344fc5cd0d58c24dec888008a`. Nothing was rerun, and no gate, check, threshold or
library line was changed for this reading. This verdict stands in the record whatever follows.

An independent review (`result-review-1.md`) reached the same cause from the code and data before
reading this page. Its corrections are in.

Output: `summary.json`, `report.txt`, `SHA256SUMS.txt`; the units are on
`claude/x151-f18-step7-out-1` to `-4`.

## What failed

The declared check says that a fit is labelled exactly when `c_lab` is under its floor (20; 24 for
an ATT). In `ct_equal100` the library labelled 488 fits at or above it: ATE 121, EY1 56, EY0 72,
ATT 239, of 4,000 each, in 291 replicates. No fit under its floor went unlabelled.

## Cause

The library has two label rules and the check states one.

1. `c_lab` under the floor.
2. The count floor: `1 - 2A + B < 1/2`, which on an unweighted fit is a Satterthwaite count under
   2. More than half an arm's leverage then sits in one row or one cluster, and its variance has
   under one degree of freedom. `with_arm_leverage` labels the fit in its `elif
   record.concentrated` branch, holds that arm's factor at 3 and the estimate's df at 1.

Rule 2 is design, not an accident: F5 0.2.12 plan section 4.3 adopts it (plan review 3, S3-1), the
selection code applies it "whatever the floor" (`d2_select.py`), a unit test pins it, and the step 6
declaration lists "C2 and the count floor" among what the run validates (section 1). But the
declaration never states it as a label rule, and its safety text contradicts it: the rule was in
scope and misstated in the check. The safety check was carried over from the study's previous version, written before rule 2 existed. I wrote the
declaration, and neither design review nor the implementation review caught the omission.

Evidence:

- **Saved data.** In `ct_equal100` the label and `c_fac < 2` agree in all 16,000 fits. The largest
  `c_fac` of a labelled fit is 1.995 and the smallest of an unlabelled one is 2.004
  (`probes/count_scan.py`).
- **All cells.** "`c_lab` under its floor or `c_fac` under 2" matches the label in all 710,000
  fits (review).
- **Refits.** 13 replicates chosen at the extremes and middle of the mismatches and just across the
  boundary were refitted at the run commit (52 fits). Each reproduces the saved limits and label,
  and the label equals "under the floor, or `leverage.concentrated`" in 52 of 52. The label's own
  reason names the concentrated leverage (`probes/refit_labels.txt`). The review also refitted 599 replicates of the weighted cells, with
  the same agreement.

Why this cell alone: treatment is assigned by cluster there, so one 20-row cluster can carry an
arm's variance while its rows still count as 20 or more.

So the library labels as designed, and the check compares against an incomplete rule.

## What the correction does not settle

**The label's cost on a well-supported law (rule 3′ (a)).** The gate asks that a law average of the
three control cells stays at 0.99 or more. It is declared on `c_lab` at the floor, which also omits
rule 2, so it passes as declared but overstates the supported share. Read on the shipped label
(`probes/label_shares.py`; not a declared reading):

| estimand | `ct_equal100` supported | law share, declared reading | law share on the label |
| --- | --- | --- | --- |
| ATE | 0.970 | 0.998 | **0.983** |
| EY1 | 0.986 | 0.999 | 0.992 |
| EY0 | 0.982 | 0.999 | 0.990 |
| ATT | 0.939 | 0.995 | **0.965** |

The ATE and the ATT are under 0.99, by about 5 and 13 standard errors, so fresh draws would not
change that. **Corrected consistently, the study passes safety and fails rule 3′ (a). It is not a
corrected pass.** The rule was titled "Label share" (F5 plan, rule 3′) and written when `c_lab` was
the only label rule. The F_att selection read the same incomplete share. Correcting the safety check alone, without saying this,
would hide it.

**Whether those labels are deserved.** Post hoc, on the 488 fits:

| estimand | n | uncorrected coverage (99% CI) | row-count factor, no count floor | shipped | median width, shipped / uncorrected |
| --- | --- | --- | --- | --- | --- |
| ATE | 121 | 0.934 (0.853-0.978) | 0.942 | 1.000 | 1.38 / 0.15 |
| EY1 | 56 | 0.804 (0.635-0.919) | 0.821 | 1.000 | 1.18 / 0.11 |
| EY0 | 72 | 0.861 (0.726-0.946) | 0.931 | 1.000 | 1.15 / 0.10 |
| ATT | 239 | 0.891 (0.829-0.937) | 0.912 | 1.000 | 1.58 / 0.16 |

The uncorrected interval runs short on the arm means and the ATT, so a warning is warranted. The
shipped interval is safe but so wide (7 to 11 times) that it says almost nothing. The supported fits of
the cell cover 0.952 to 0.955.

**The hold is a cliff.** On an unweighted clustered fit the factor is continuous at a count of 2 and
the degrees of freedom are not: they drop from about 38 to 1. The median EY1 width over the
uncorrected one is 1.76 for `c_fac` in [2, 2.1) and 11.23 in [1.9, 2) (`probes/hold_cliff.py`).
Unlabelled ATE fits in [2, 2.5) cover 0.961. The label is warranted; df 1 looks excessive there. A
softer hold needs its own design and fresh draws, since these draws suggested it.

**Weighted fits.** `1 - 2A + B` is at least `1 - 1/c_S` at any weights, so concentration implies a
Satterthwaite count under 2. Every weighted fit at or above its floor has `c_fac` of 20 or more, so
none was missed. The unit test and the comment in `ArmLeverage.factor` that describe a concentrated
arm with a count above 2 describe an impossible case, and are corrected on the PR branch.

**A wrong number in the label's text.** The reason prints `1 / (1 - 2A + B)`, minimized over arms.
At unit weights the count is `1 / (2A - B)`, so it can print "effective count 12.53, floor 2" for a
fit whose count is 1.09. Text only: no interval, label or count reads it. It is fixed on the PR
branch.

## Other gates

Only rule 3′ (a) shares the omission. `ct_equal100` enters no band, coverage, calibration, ATT pool
or mutation reading, and no other cell has a concentrated fit at or above its floor. No mutation
tests the concentration rule, and the units should save `concentrated`.

## Ways forward

| option | what it means | rerun | 0.2.12 |
| --- | --- | --- | --- |
| **A. Ship with a stated exception** (recommended here and by the review) | The declared FAIL stays. Beside it, marked post hoc: safety 0 mismatches, and rule 3′ (a) read on the label, which misses on the ATE and ATT. Eric accepts that miss as an exception. The docs state the labelled shares (3.0, 1.4, 1.8, 6.2%), the widths and the cliff. The df hold gets its own follow-up | none | proceeds |
| B. Soften the df hold first | Design a continuous df at the count floor and measure it on fresh draws of clustered-assignment laws. The label shares do not change, so the rule 3′ (a) exception is still needed | a small new study | waits for a design, a review and the study |
| C. Hold until the label share passes | Treat 0.99 as a hard bar: find a construction that is honest with fewer than two effective clusters, so those fits need no label | probably the whole study | waits, with no known construction |

Not offered: dropping the label (uncorrected coverage on these fits is 0.80 to 0.93), and
rerunning the study unchanged (it would miss rule 3′ (a) again).

A is recommended because the miss is over-labelling of intervals that are too wide, not too narrow;
supported fits in the same cell cover 0.952 to 0.955; and 0.2.11 ships the short standard errors
this release fixes.

**Eric chose A** (2026-12-22, decision card, "Ship with a stated exception"). The follow-up on the df
hold is [X313](../../../../X313/scope.md), which owns the exception. The record is registered with
verdict FAIL and the post hoc readings beside it.
