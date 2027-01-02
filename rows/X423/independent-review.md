# X423: independent review of the build

**Verdict: clear after one repair by the reviewer.** 0 blockers, 1 major, 0 minors. Read at cleverly-tmle `8df65f38`, which holds the build `4776791c`. The repair is one commit on top, `f77760e7`, and waits for its reading.

## Major, repaired

**A fold targeted on its own kept the fault, and for one rule it grew.** With `targeting_scheme="fold"` each fold solves its own fluctuation on slices of the sample's weights. Those weights have mean one over all $N$ rows. The build rescaled them by the fold's own share of positive rows, $k_v/n_v$. Dropping the rows of weight 0 rescales them by the sample's share $K/N$, and the fold's score by $(K/N)(n_v/k_v)$. The two agree only when every fold holds the same share.

240 rows against 240 + 60 of weight 0, of which 50 went to one fold and 10 to another; 8 samples, `targeting="one_step"`, largest move of the ATE in standard errors ([fold_share.py](independent-review/fold_share.py)):

| rule, weights | before X423 | build | repaired |
| --- | --- | --- | --- |
| `scaled_var`, equal | .042 | .032 | 2.3e-9 |
| `scaled_var`, varied | .019 | 1.4e-9 | 1.4e-9 |
| `sample_size`, equal | .075 | .10 | 2.4e-9 |
| `sample_size`, varied | .032 | .043 | 1.9e-9 |

- The stop context now keeps the full sample's share when it is restricted to a fold, and the thresholds and the joint ratio use it. On a pooled solve the factor is one.
- Two new tests: the ATE under both rules and both kinds of weights, and the joint rule of a working model on one fold. Four controls fail as they should: the build's own rescaling, and the factor left out of each of its three other places.

**What is left.** A working model targeted inside each fold with `one_step` still moves by up to .003 standard errors ([msm_fold.py](independent-review/msm_fold.py)). Its rule now reads the same ratio, but the walk's step is measured in the fold's own scale, so it stops one step earlier or later. That is the resolution of the walk, so I open no row for it.

## The penalty in the battery

The battery now uses .75 on both sides, where it used .75 times $\sqrt{368/320}$ for the larger sample. The reason given is right: the penalty rate used to count the 48 training rows of weight 0, and the factor undid that. Both sides now count 320.

## Checks with no finding

- DR-TMLE in sample and with five uneven folds, direct Riesz, and the ATE, RR and ATT targeted by fold: 6e-9 standard errors or less, also when the excluded rows lie far outside the sample ([far_rows.py](independent-review/far_rows.py)).
- Ordered C-TMLE first seemed to pick another candidate after the rows were added. The cause is its inner split, which is drawn again for another number of rows. With matched inner folds it picks the same candidate on 6 samples under each of three rules ([ctmle_folds.py](independent-review/ctmle_folds.py)). The plan excludes changed splits.
- The three longitudinal contexts always cover the whole panel, so their share needs no repair.
- 863 tests of the changed modules and the invariance battery pass, and 12,509 of the static tier. The one expected failure left is X410's.

## Second repair, read on 2027-01-02 at `ef9b5955`

**Verdict: clear.** 0 blockers, 0 majors, 0 minors. This closes the reading of the repair above, which found two older faults.

- **Step length of a joint rule.** The information matrix of a fold scales with the same factor as its score, so the unit direction scales with the inverse of its square root. The build divides by exactly that, for the one-step and the bounded walk. With it, the working model targeted inside each fold now moves by 1e-12 standard errors or less, and takes the same number of steps. "What is left" above was therefore wrong to call .003 the resolution of the walk.
- **The first metric of a hazard walk.** The second moments and the test for unit weights now read the positive rows with weights of mean one over them. Only the metric reads the shortened curves; the stored curves keep every row.
- **The looser tolerance of one test** (1e-4 relative, for the remaining ratio after 100 steps) is right. The ratio at the last step is what remains after many steps, and the same case holds the threshold to 1e-7 and the estimate to 1e-6 standard errors.
- Joined with X429 and X432, 1,249 tests of the changed modules pass, and 12,514 of the static tier. The one expected failure is X410's.
