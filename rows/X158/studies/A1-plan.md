# X158 alarm A1: dose-curve pairs near the support edge under-cover above the Kish floor

Rev 1, 2026-12-07. Status: draft for the study design review (guide/studies.md step 2). Pinned
cleverly-tmle `4e57880a`. No verdict moves until this study runs and is read.

## The alarm

`p05_smoke.py sieve` (oracle outcome regression, so the remainder is zero whatever the density;
the registered study's pooled-hazard density `hazard_learner(2)`, default bins; `common.py:law`,
n = 2,000, 200 replicates; seeds 1000-1199):

- interior pairs (doses 1.0 and 2.5): coverage and SE ratio pass;
- pairs at dose 4.0 (bandwidths 0.8 and 1.2, support `[0.5, 4.5]`, so the window is cut by the
  support's upper end): mean Kish about 76, `supported` in 154 of 200 fits, coverage 0.82 to 0.84,
  SE ratio 0.75;
- the band's joint coverage: 0.81.

Coverage below 0.90 at nominal 0.95 meets the alarm rule. The registered `dose-response` study
does not contradict it: its `tail` scenario reads 0.92 at Kish 64, and its docstring says that
scenario "does not validate the floor, because the pilot's coverage did not track the fitted
Kish size". Its pairs near the edge are at n = 4,000 and 8,000 with Kish 120 or more. So no
registered cell measures a `supported` pair at Kish 50 to 100 cut by the support edge at
n = 2,000, the regime of the alarm.

Checked before declaring: the oracle reads its columns in the order the fit hands them
(`A, W1, W2`; `probes/p13_oracle_columns.py`), so the outcome regression is exact; the oracle's `1/g` path is
the fit's own.

## Question

Does a pair that reads `supported` (Kish at or above the floor of 50) have a calibrated Wald
interval when its kernel window is cut by the support edge, at the sizes users fit? If not, is
the failure a finite-sample tail of the `1/g` weights (it shrinks with n at fixed Kish) or a
defect (it does not)?

## Design (for review)

- **Law.** `tests/studies/dose_response_law` (the registered law, so the truths are exact), with
  the declared support moved so that a pair's window is cut by the support's end at a Kish
  between 50 and 150. The design test computes the expected Kish under the true density and
  picks the doses: one cut-window pair at expected Kish about 60, one at about 100, and one
  interior pair as the positive control.
- **Learners.** Outcome: the registered `DoseSieve` (correct up to the spline) and, as a second
  arm, an exact oracle regression (the law's `Q0`), which removes the outcome remainder. Density:
  the registered `hazard_learner`, default bins.
- **Ladder.** n = 1,000, 2,000, 4,000, with the declared doses moved per n so the expected Kish
  of each cut pair stays fixed (about 60 and 100) across the ladder. If coverage stays low at fixed
  Kish as n grows, the floor is not the right quantity; if it rises, the failure is a finite-sample
  one and the floor should depend on n or on the weight tail.
- **Cells.** Per (n, pair, outcome arm): coverage and SE ratio of `supported` fits, and the
  same over all fits; the band's joint coverage per n. Reported by Kish band (50-75, 75-100,
  100-150) as `pair-support.csv` does.
- **Controls.** Positive: the interior pair must calibrate (coverage 0.93 to 0.97, SE ratio in
  [0.93, 1.07]) in every n. Negative: a shrunken-SE control (SE x 0.8) on the interior pair must
  fail the SE-ratio rule, so the rule can see a 0.75 ratio.
- **Size.** R per cell from guide/studies.md "Sizing": the SE-ratio rule passes with probability
  0.95 at R = 2,400 under perfect calibration; R = 2,400 per n and arm (one fit gives every pair).
  Coverage MCSE at R = 2,400 is about 0.0045, so 0.84 and 0.95 are told apart by over 20 MCSE.
- **Reading (declared now).** A cut pair at Kish 50-100 with coverage below 0.92 or SE ratio
  below 0.90 at n = 2,000 under the oracle arm is a finding against the Kish-floor label
  (`low_dose_support_plugin`), routed to this row for a label fix (the floor reads a cut window,
  or the weight tail). If the reading holds only under `DoseSieve`, it is a remainder issue, not a
  label issue, and is reported. Reporting study: it gates no registered row.
- **Runtime.** Budget from the p05 smoke: about 2.5 s per fit at n = 2,000 with the sieve hazard
  on one core; 3 n x 2 arms x 2,400 is about 14,400 fits, about 10 core-hours, so a cloud runner
  with checkpoints. To be refined after the smoke step.

## Open questions for the design review

1. Should the cut pairs come from moving the support or from moving the doses toward a fixed
   support end? Moving doses keeps the registered declaration intact.
2. Is a second law needed (the alarm's own law, `common.py`, with `sin(a)` and a binary
   covariate), since the registered law may be benign at the edge?
3. Is R = 2,400 per cell right when the per-Kish-band sub-cells are read only as reports?
