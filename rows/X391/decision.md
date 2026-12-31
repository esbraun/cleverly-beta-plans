# X391 stopped at feasibility, 2026-12-30

Both variance repairs failed. No implementation proposal. The owner must decide whether to narrow the claim and remove intervals or support from ordinary fits. See [progress](progress.md), [first trial](trial.md) and [first check and second trial](gate.md). Library paths below start at src/cleverly on e49b9c952b3026de6be2016a69c40fd1f954fa05. The calculations below are direct. No outside theorem is assumed.

## Reproduction and reach

Run the scripts in probes with the checkout's src and root on the import path, one numerical thread. single.py reproduces the review. labels.py restores warnings. With five positive rows of 300 and five folds, 54/1000 random partitions work and every one of those gives the singleton problem. In touch.py, for 10, 15, 20, 30, 50 and 300 positive rows, occupied partitions with any singleton / occupied were 526/538, 512/842, 264/951, 40/997, 0/1000 and 0/1000. These are split rates, not usage estimates. Default pooled stacked fits have no fold interval.

Independent rows use uncentred second moments (inference/cluster.py:500-533,596-600). A part contributes its normalized weight times outcome minus local mean for complete ey_obs (targets/base.py:629-658). For equal m and iid outcomes with variance s², the expected sum of squares in a fold is (m−1)s² by subtracting m times the variance of the mean from m s². Dividing by V²m² then summing gives (1−1/m) of the true variance. The RMS ratios at 1,2,3,5,10 are 0,.707,.816,.894,.949 before other corrections. At 8 the ratio first exceeds .93. No universal floor follows. An arm or regime mean can retain its residual. ATT and ATC centre the contrast on the conditioning arm under the ordinary form (inference/influence.py:7663-7687). One such row suffices to erase that component whatever the total.

Ordinary leave-one-out reaches targets/base.py:837 and inference/influence.py:5419,5513 then inference/cluster.py:481 while making a temporary part. At n=10,20,50 ey_obs fails with ValueError "need at least 2 observations to estimate a variance". Stacked pooled works. At n=5 input validation already fails. Padded folds bypass the raw-size guard. X366's empty weight and arm checks stay at estimators/tmle.py:8923-8990,13491-13505. The two-cluster floor is separate at 9160-9198. Both headline and side use 10671-10758,13551-13652. The observed-only branch at 10329-10362 needs explicit CV. Strata embed each cell at 12710-12747. The tilt also calls the helper at sensitivity/_tilt_targeting.py:893. An unsafe interval beside a stacked estimate needs the same treatment. The stacked headline is a separate calculation.

## Paired evidence

Values are coverage percent, fold / stacked from the same update, nominal 95. Ten folds, fixed assignments, m positive rows each, at m=1 a second row of weight 0. These are simulations of the exact algebra with full-fit checks, not repeated training on every draw. Rounding is to one decimal. The intervals include the corrections of their own report, so their difference need not be centring alone.

| law and target | 1 | 2 | 3 | 5 | 10 |
|---|---|---|---|---|---|
| iid observed | 0/98.2 | 83.0/96.9 | 89.7/96.0 | 92.6/95.6 | 93.7/95.1 |
| weighted observed | 0/95.3 | 37.5/95.7 | 64.9/95.9 | 88.3/95.7 | 95.4/95.3 |
| signal arm 0, arm 1, ATE each | 0/95.2 | 89.6/95.5 | 93.3/95.9 | 93.9/95.4 | 94.6/95.1 |
| signal ATT | refused | 0/94.4 | 59.6/95.4 | 87.5/95.9 | 92.4/94.7 |
| signal ATC | refused | 0/94.9 | 61.3/95.9 | 87.1/95.5 | 93.2/95.5 |
| signal PAR | 0/98.7 | 98.9/99.7 | 99.5/99.8 | 99.8/99.9 | 99.7/99.7 |
| noise pooled ATE | 98.0/93.0 | 97.5/94.8 | 97.4/95.7 | 96.4/95.1 | 95.2/94.6 |
| noise fold-targeted ATE | 0/95.2 | 0/81.7 | 75.7/88.3 | 88.9/91.6 | 92.6/93.2 |

- law.py and grid.py, 3200 draws per m including 4. X uniform on [−1,1], Y=5+X+A(1+X), correct predictions, alternating assignment within and across folds. Fixed balance removes treatment-count noise from PAR and the observed mean, making them conservative. grid.txt gives coverage, RMS SE/SD, bias, mean width. gridN.txt are checkpoints of 100 draws. The script replaces the point, curve and variance on actual report objects and checks both reports against two fits per m. The arm factor is fixed by design here (inference/influence.py:2296-2314,4621-4632). See support.py for unweighted subset requests, including agreement of both intervals with the joint fit at seed 391. T03 covers P3 at ten folds (_support_families/_tmle.py:103-112, _support.py:2591-2592, _support_folds.py:45-46). At m=3, 578/10000 iid fair allocations have both arms throughout, all 578 have a treated singleton somewhere. The simulation conditions on a balanced allocation.
- noise.py, 4000 draws per m, Y=5+A+uniform [−1,1], true initial means and uniform propensity. Linear fluctuation adds the residual average by arm, zero on an absent arm (fluctuation/iterative.py:1777-1819). noise.txt gives coverage and RMS SE/SD for fold, stacked, first trial and oracle. The vectorized skew t reads inference/influence.py:1772-1821,2809-2853,2879-2891 and inference/delta.py:516-523. It checks both curves, points and limits on the first fit at each setting.
- units.py, 8000 draws per setting, same checks. units.txt gives fold, stacked, second trial coverage, its RMS SE/true SD, oracle coverage, bias and true SD. Conditional on fixed allocation the fold residual scores vanish. At m=2 with one of each arm the second trial succeeds on noise (.94862, ratio .99971). But with five all-treated and five all-control folds and training arm means it gives .68688, ratio .47093, oracle .97612. Each missing arm uses the full opposite-arm mean. The average is exactly the full difference. Deviations of fold points from it are within-arm deviations of five fold means each, leaving 8 df. Thus expected sample variance divided by ten is 8/90 times a single fold mean variance, versus 2/5 times that variance for the difference. RMS ratio sqrt(2/9). Training overlap defeats independent-fold inference.
- For the observed mean, X fair binary, Y=5+X+uniform [−.1,.1], weights 1 or 1+3X. Target 5.5 or 5.8 by docs/technical-reference/point-treatment-tmle.md:609. Given k ones the fold mean has expectation 5+4k/(m+3k) in the weighted case. At m=1 expectation is 5.5, at 2 it is 5.65. units.py integrates the conditional mean and noise variance over the binomial count. Even with exact SD and the same t(9), coverage is .62487 and .83638. An SE repair alone cannot undo this bias.

## Decision

Prefer preserving points and withholding unsafe fold intervals across both surfaces, with owner agreement on the loss. Adding an experimental label alone still prints the singleton interval on a configuration already experimental. A two-row refusal misses supported cases at three and five. The alternative is a narrower fixed-target repair with separate evidence and explicit exclusions. Do not substitute a stacked point for the equal-fold value.

Stop precedes the full route attack, registered-row count and study design. No study launched. Timed numerical loops total about .046 CPU-hours excluding imports and setup. No study budget inferred. No general result for learned rules, nonlinear functions, missingness, strata, clusters, repeated fits, saved results, refits or assessment. No published sources used.
