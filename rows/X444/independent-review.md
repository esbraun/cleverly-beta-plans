# X444: independent review of plan rev 2 and the build, 9ce2f123

Clear: 0 blockers, 0 majors, 0 minors.

Fresh draws on the built code, 1,000 samples per plan, 24 clusters of 30 ([build.py](review/build.py), [output](review/build.txt)). Earlier numbers are from [parity.txt](review/parity.txt).

| plan | covered before | covered now | with the cluster jackknife | SD | SE | jackknife SE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| fixed (1, 1) | 93.5% | 93.9% | 95.9% | 0.067 | 0.061 | 0.068 |
| mixed (1, half) | 89.7% | 94.8% | 96.6% | 0.060 | 0.057 | 0.063 |
| (gap, half) | 88.0% | 92.7% | 96.8% | 0.060 | 0.053 | 0.068 |
| (gap, 1) | 86.9% | 92.4% | 97.0% | 0.070 | 0.060 | 0.079 |

## The builder's three questions

1. **Sampled clusters stay separate: right everywhere.** That count answers which clusters showed an outcome under the plan, and a plan with a policy over arms still reads none. Giving it the new masks would print a count for a mean that weights several arms.
2. **The short standard error needs no row.** It is the known limit of the influence-curve variance with few clusters: a fixed plan has it too. `cluster_variance="jackknife"` removes it, as the table shows, and `docs/user-guide/longitudinal.md` shows that option beside the caution.
3. **No cell at 40 or more clusters moves: confirmed.** In the full rows (looks, moments, properties and the cells not decided) the largest count of any cell is 39 ([cells.py](review/cells.py)). Other clustered studies with a policy or a tilt use unrestricted tilts or have no mixed plan.

## Also checked

Contrasts of a fixed plan with a tilt, and of two plans with a shift, count 8 clusters. The g-formula with a fixed or shifted dose at the second visit does too ([routes.py](review/routes.py)). A policy that gives a zero to four people, or to one stratum, keeps 24, since the clusters do not differ. Treatment drawn per person in 60 clusters keeps 60 and its normal reference. The branch joins X440's 96e473c8 and the X401 branch without conflict.

## Before the pull request

Join codex/x440 at 96e473c8. Add the release paragraphs of X440 and X444 once cleverly-tmle PRs 1422 and 1426 are in main.
