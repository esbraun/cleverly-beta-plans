# E width and site pilot review

The [excluded pilot](briefs/E-stress-plus-pilot.md) meets the preregistered feasibility and boundary checks. The [attempts](runs/E-plus-pilot/pilot.jsonl) and [environment](runs/wave-e-plus-pilot.txt) at deposit `a0c4be4215c` record library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e` and plans `fecf373d55ba5f71f7bef21ad6962b082fc4e462`. The record has the expected 75 lines. All 71 stage-zero attempts remain excluded. There is no coverage or bias readout.

The first 64 attempts have index 0 through 7 within each cell, with the same indexed seeds in paired cells. Every cell gave 8 supported influence-curve returns, exceeding the 7 required. Each of the 71 records shows a finite issued interval, converged targeting, nonzero initial score and successful score, plug-in, sign, influence and arm checks. There were no recorded warnings or failures. The site labels explicitly disclose sizes of 2 to 18 in the evidence and a pending rerun after leverage changes. These checks cannot certify coverage on the larger sites in this law.

| Cell | Support row | Mean seconds | Maximum seconds |
| --- | --- | ---: | ---: |
| w25 | T01.continuous | .0293 | .1393 |
| w125 | T01.continuous | .0234 | .0239 |
| w250 | T01.continuous | .0401 | .0412 |
| strong | T01.continuous | .0412 | .0417 |
| larger | T01.continuous | .0512 | .0522 |
| sites13 | T11.in_sample | .0167 | .0178 |
| flat | T11.in_sample | .0168 | .0180 |
| sites26 | T11.in_sample | .0187 | .0211 |

All seven constructed controls matched. At 159 effective arm rows the status was experimental sparse_arm_plugin. At 160 the fit was supported. The inside, absent and largeonly fixtures were supported at K=8.57493 and imbalance 3.33333. The ratio fixture reached 3.35714 with K=8.54005. It retained influence_curve and lost support on cluster size. The below fixture held imbalance at 3.33333 and gave experimental few_cluster_plugin at K=8.49382. The [declaration](E-stress-plus.md) uses the family-specific ATE floor of nine rounded effective sites, separately from the raw site floor of ten.

The two deterministic design checks returned exact one-stage power .98733 and .99786 for coverage .93 at 4,000 and 5,000 supported intervals. The cutoff counts were 3,755 and 4,700. These are design calculations. The eight draws per cell do not establish that the main issue rate will reach either denominator.

[GNU time](runs/E-plus-pilot/pilot.time) recorded 7.32 s elapsed including 4.89 s startup, peak 282,060 KiB, exit 0, [status](runs/E-plus-pilot/pilot.status) zero and empty [stderr](runs/E-plus-pilot/pilot.stderr). Debian 12 x86-64, 8 vCPUs, 31 GiB displayed, six native thread controls at one. Python 3.13.18, cleverly 0.2.11, NumPy 2.5.4, SciPy 1.18.1, pandas 3.1.1 and scikit-learn 1.9.1. This review covers the deposited files. The coordinator separately confirmed both private backups and removal of the pilot VM and disk. No study ran in this review.

The [main assignment](briefs/E-stress-plus-main.md) projects about 1,187 serial seconds from these cell means, or 170 seconds ideal across seven workers before setup, startup, contention, checks or transport. Independent review and coordinator release remain required.
