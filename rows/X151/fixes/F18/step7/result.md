# F18 step 7: the result, and the diagnosis of its one failure

**Verdict as declared: FAIL.** The `implementation` gate fails on its safety check (488 mismatches
in 710,000 fits). Every other gate passes: calibration, coverage, bands, rule 3′, the ATT pool, ATT
rule 1′ and the mutations. The run is complete: 194,000 replicates in 1,290 units, no errors, at
`0d99f0708cb29cd344fc5cd0d58c24dec888008a`. Nothing was rerun, and no gate, check, threshold or
library line was changed for this reading. This verdict stands in the record whatever follows.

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
   record.concentrated` branch, holds the factor at 3 and the df at 1.

Rule 2 is design, not an accident: F5 0.2.12 plan section 4.3 adopts it (plan review 3, S3-1), the
selection code applies it "whatever the floor" (`d2_select.py`), a unit test pins it, and the step 6
declaration lists "C2 and the count floor" among what the run validates (section 1). The safety
check was carried over from the study's previous version, written before rule 2 existed. I wrote the
declaration, and neither design review nor the implementation review caught the omission.

Evidence:

- **Saved data.** In `ct_equal100` the label and `c_fac < 2` agree in all 16,000 fits. The largest
  `c_fac` of a labelled fit is 1.995 and the smallest of an unlabelled one is 2.004
  (`probes/count_scan.py`).
- **Refits.** 14 replicates chosen at the extremes and middle of the mismatches and just across the
  boundary were refitted at the run commit (56 fits). Each reproduces the saved limits and label,
  and the label equals "under the floor, or `leverage.concentrated`" in 56 of 56. The label's own
  reason names the concentrated leverage (`probes/refit_labels.txt`).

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

The ATE and the ATT would be under 0.99. Correcting the safety check alone, without saying this,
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

**Weighted fits.** On a weighted fit `c_fac < 2` and `concentrated` are not the same condition, and
the units do not save `concentrated`. The weighted cells have no mismatch under the declared check,
so none was labelled at or above its floor; the saved data cannot show whether one should have been.

**A wrong number in the label's text.** The reason prints `1 / (1 - 2A + B)`, minimized over arms.
At unit weights the count is `1 / (2A - B)`, so it can print "effective count 12.53, floor 2" for a
fit whose count is 1.09. Text only: no interval, label or count reads it. It is fixed on the PR
branch.
