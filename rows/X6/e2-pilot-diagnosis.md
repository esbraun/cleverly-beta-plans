# E2 pilot diagnosis: `continuous-time-longitudinal` (2026-11-25)

Tree: `/home/user/x6-e2`, branch `claude/x6-part-e2`, head `a6b630d2`. The full reading is the
section "Pilot reading and family failure (2026-11-25)" of
`tests/canonical/continuous_time_longitudinal/pilot-diagnosis.md`, which is uncommitted.

## Finding

The declaration refuses because the 60 gated rows carry a family pass of only 0.109, 0.479 and
0.808 at the three rung pairs. Coverage does not bind: the lowest is 0.928, so the plan's
coverage remedy moves nothing. The SE-ratio gate binds on static regimes and the bias gate on
rule rows.

**The conservative SE is real, and it is a defect.** Pooled SE ratios are 1.076 on `cont_cf`,
1.085 on `mechanism_correct` and 1.06 to 1.07 on `day_cf` static rows, with 99% intervals that
exclude 1. The estimator itself is efficient: an exact efficient influence curve on 10^6 units
puts the Monte Carlo SD within 1.01 to 1.02 of the bound. The estimated influence curve is too
wide (1.07 to 1.08 times the exact one) because the default treatment model is one main-terms
logistic fit pooled over baseline and every visit, while the law's baseline mechanism differs
from its visit mechanism. A stratified learner (baseline rows apart from visit rows) brings the
ratio to 0.99 to 1.00 on the same draws and on `cont_cf`, and at n = 10,000 the default's excess
does not shrink (1.085 against 0.988). Projection on the mechanism scores (adjusted R^2 at most
0.003), cross-fitting (1.01) and the residual score (0.015 SE) are each too small. So plan 5.7's
premise that the defaults hold the treatment model is false, and `mechanism_correct` does not test
double robustness as declared.

**The rule bias is not a demonstrated defect.** Rule levels read 0.05 to 0.13 SD high and pool
to 0.093 (99% interval 0.028 to 0.159). It is already in the initial estimate, is unchanged by the
cap, residual score or treatment fix, and sits on a common `day_cf` level bias of 0.054 SD that
`cont_cf` does not share. That points at the CT-day tie or day-grid approximation, not the engine.
At 0.093 each rule row passes the bias gate with probability at least 0.99. The rule's estimated
SE runs 4% low at n = 1,000 under the fixed learner (0.99 to 1.00 at n = 10,000), a finite-sample
deficit.

## Options

| option | family pass 2,400/1,600 | family pass 3,200/2,400 | cost |
| --- | --- | --- | --- |
| A. Fix the treatment learner, re-pilot, declare under the plan's rule | 0.867 predicted | 0.987 predicted | engine change plus 20.1 CPU-h re-pilot; declared run 168.9 CPU-h (121 at smoke seconds) |
| B. Declare the current engine on anchored readings | 0.938 | 0.997 | declared run 168.9 CPU-h; no re-pilot |
| C. Exempt the upper SE side by theory, current engine | 0.400 raw | 0.761 raw | needs 4,800/3,200 (0.954), 248 CPU-h, above the 200 hold |

Option A's prediction gates every row except rule cause 1 at day 30 and rule minus never cause 1
at day 30, whose predicted coverage (about 0.918, SE ratio 0.89) falls below 0.925, so the plan's
own remedy moves them to reported. With every row gated it is 0.518 and 0.774. Option B certifies
an influence curve built on a misfit mechanism and keeps a `mechanism_correct` cell whose mechanism
is wrong. Option C has no honest basis: the projection theory accounts for at most 0.2% of the SE.

## Recommendation

Take option A. In E1's engine, fit the default treatment model separately at baseline and at the
decision visits (or interact a baseline indicator with every column) in both library members. Add
a witness comparing the influence curve with an exact one on a law whose baseline mechanism
differs, with the pooled fit as its mutation control. Amend plan 5.7's sentence on the treatment
model. Re-pilot `day_cf`, `cont_cf` and `mechanism_correct`, 400 draws each, at 20.1 CPU-h
(`outcome_correct` adds about 1.5 if its wrong learner becomes the stratified one without L). Read
the new pilot under the declared rule; the prediction favours 3,200 and 2,400 at 0.987 and 168.9
CPU-h. Keep the rule bias as a reported reading.
