# X421: independent review of plan rev 2

**Verdict: clear. Build it.** 0 blockers, 0 majors, 2 minors. Read at plans `da05e7f1`. This reading covers the amendment only.

All six findings on rev 1 are answered: rows stay and are masked, the range message names the rows with positive weight, the limits of replicate weights are stated, and the two-phase mask is kept.

## Section 2a, run again

`probes/rev2.py` ran on main and on a copy with `mask.patch` and the change at `msm.py:1175`.

| check | result |
| --- | --- |
| all-positive fits | every signature of the six routes equals main, curves included |
| policy, MSM, longitudinal TMLE and SDR, 500 + 60 rows | points within 4.1e-10 SE of deletion; standard errors within 1.1e-4, which is the factor for n |
| dose-response, with and without strata, mapped to n | points, SE and limits within 3.2e-6 SE; window rows and warnings equal |
| weight 0 on the smallest dose | the same refusal as deletion |
| clusters that hold only rows of weight 0 | move a repeated cross-fitted fit by .055 SE through other splits; with the original clusters the gap is 8e-11 SE |

The second change is right. The working model places its quadrature breaks at the density's bin edges, so it must read the same rows as the density. The split effect is not this fault, and the plan is right to leave it.

Not run: mixed and joint policies, two-phase data and the memory guards. Section 4 makes them gates of the build.

## Minors, for the builder

1. The refusal for too few distinct doses (`dose_response.py:1138`) will count rows with positive weight. Its text needs the same "among rows with positive weight" as the range refusal.
2. X415's battery is in cleverly-tmle PR 1405. Rebase on it once it merges, and delete the `dose_response` mark with the repair.
