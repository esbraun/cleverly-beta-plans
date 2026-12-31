# X379 independent review check

**Verdict — build rev 2.** Checked at `810f4aebbc2b856677c9b838e4770b27380f66d1` with NumPy 2.5.5 and one thread per numerical library. H and S denote forced Haswell and Sandybridge. Both NumPy and SciPy reported the selected kernel.

- **M1 confirmed.** On H, 116/800, 75/400 and 88/400 five-fold fits failed the rev 1 conversion alone. Rev 2 returned 1,600/1,600 intervals.
- **m1 confirmed.** Rev 1 omitted coverage. On H, 270/279 additional intervals covered the truth, including 85/88 at −3/.05.
- **m2 confirmed in direction.** H refused 776/800 at −4/.1 with five folds. The smaller law gave 83/500 (16.6%), above the reported 12%. The default is ten folds. In 100 seeds per kernel it gave 96 and 100 failures at −4/.1, 20 and 32 at −2/0.
- **m3 confirmed.** All 21 primary rows have their planned counts and 146/146 property rows report zero failed replicates. No candidate or draw can hide a failure in these direct fits.

## Derivation and decision

For v = logit(q) after clipping, |δq| ≤ εq gives first-order |δv| ≤ ε/(1−q).
Adding ε|v| for rounding v gives ρ = ε max(|v|+1+exp(v)). With the fitted
coordinates frozen, η = P((v−m)/s), so the estimated worst logit change is
ρ max|P′|/s on positive training rows. This agrees with `repair.diff`. Use the
same inclusive 1e−8 log-odds tolerance as the full Newton correction. Such a
logit change moves a probability by at most 2.5e−9. Neither diagnostic bounds
the movement of an optimum after refitting perturbed data.

A zero slope defeats the diff by itself. At four centers and y=.5, two adjacent
float64 probabilities give sensitivity 0 despite s/ρ between .239 and .452.
Rev 2 also requires s > 16ρ on retry, reserving four bits of spread above that
budget. This margin is a conservative numerical choice. No raw gap threshold.
Retain finite expansions for inspection. See §3 of the plan for the reader audit.

## Paired results

The review specifies five folds in coverx.py. The smaller five-fold check uses
500 seeds because the review gave no denominator for 12%. In-sample laws use
1,000 seeds. Each run uses seed ids starting at 0, paired within kernel.
Main fails when a mechanism needs retry. A gap above 1e−8 in any retried
block identifies a rev 1 refusal. All rev 2 runs in the table returned an
estimate and interval. Each pair gives two counts, H then S. Divide covered counts by main refusals
for conditional coverage. The last two rows use the actual default. One fold
denotes in-sample estimation.

| law | n | covariates | folds | seeds | main H/S | rev 1 H/S | rev 2 H/S | covered H/S |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| binary −4/.1 | 4000 | 1 | 5 | 800 | 776/790 | 116/109 | 0/0 | 750/762 |
| binary −4/0 | 4000 | 1 | 5 | 400 | 389/397 | 75/65 | 0/0 | 372/380 |
| binary −3/.05 | 4000 | 1 | 5 | 400 | 389/397 | 88/82 | 0/0 | 365/372 |
| binary −2/0 | 1000 | 3 | 5 | 500 | 83/102 | 0/0 | 0/0 | 81/101 |
| scaled −7/.1 | 400 | 1 | 1 | 1000 | 1000/1000 | 0/0 | 0/0 | 967/967 |
| scaled −7/.1 | 400 | 1 | 5 | 400 | 400/400 | 0/0 | 0/0 | 392/392 |
| scaled −4/.1 | 400 | 1 | 1 | 1000 | 625/794 | 0/0 | 0/0 | 608/768 |
| binary −4/.1 | 4000 | 1 | 1 | 1000 | 725/794 | 34/31 | 0/0 | 702/772 |
| binary −4/0 | 4000 | 3 | 1 | 1000 | 236/366 | 0/0 | 0/0 | 225/345 |
| binary −2/0 | 1000 | 3 | 1 | 1000 | 55/81 | 0/0 | 0/0 | 54/79 |
| binary −4/.1 | 1000 | 2 | 1 | 1000 | 118/166 | 0/0 | 0/0 | 115/161 |
| binary −4/.1 | 4000 | 1 | 10 | 100 | 96/100 | 25/22 | 0/0 | 95/99 |
| binary −2/0 | 1000 | 3 | 10 | 100 | 20/32 | 0/0 | 0/0 | 20/32 |

The estimand is the quadrature average of expit(c+sX+.2)−expit(c+sX) for
standard normal X, using the same 60 nodes as the review. The scaled law clips
after adding noise, so the reference there ignores the small effect of clipping.
Conditional coverage is descriptive. The last binary law on H has mean
interval width / 3.92 divided by empirical SD of 2.92 among recoveries, with
maxima of .241 for that SE proxy and .226 among raw successes.

## Challenges

- `challenge.py` compares raw coefficient, class, probability, score and diagnostic bytes. On H and S respectively, 1,845 and 1,764 raw successes were unchanged. All 555 and 636 failed fits recovered. Maximum absolute probability error against a separate QR and Levenberg–Marquardt score solution was 1.67e−15 or less. In `hunt.py` on H, 5,855/5,855 raw successes passed admission out of 20,000 small samples.
- Both kernels refused all 12 retries per kernel with ±3 spacings of noise or adjacent values at centers −.85, 4, 9 and 13, including the four flat fits. The degree-one design at .5 and its successor already succeeds on main and stays byte-identical. The resolution test governs retries only.
- Both refused spread 1e−9 near −1, +13/.001 and +13.75 at .1 and .001. Both recovered +13/.1 and −13.75 at both spreads. The exp(v) term matters at the upper clip. One 1e−320 weight, five treated rows out of 400 and held-out logit spread doubled all gave errors below 7e−16. One treated row at a unique knot, a strict cut and a mixed central tie correctly separated.
- `optima.py` checked all 7,720 and 8,953 recovered blocks on training and held-out rows against the independent score optimum. Maximum probability errors were 2.11e−15 and 6.33e−15, targeting gaps zero. `folds.py` replayed all 46 and 16 raw parent successes bytewise for arm and ATE estimates, ATE limits, θ, targeted predictions and curves, with equal inference labels. Save/load of the worst gap per law and kernel also matched. H seed 117 at −4/.1 had scales from 2.61e−5 to .0638. Raw expansion lost .0157 log odds and .00366 probability, while exchanging scales moved a probability by .490.
- `binary.py` on H recovered 7/7 failures including seed 0. `curves.py` gave zero targeting gap and maximum curve difference 1.11e−8 or less on six H controls. Outcome and EP coefficients matched hex for hex.
- `readers.py` forced retries in both population quadratures and poisoned coef_ after fitting. Rebinding basis, derivative and packed b kept curve differences below 9.5e−12. Raw expansion remains visible in diagnostics, saved records and direct coefficient inspection. Ordinary result summaries give learner and degree.
- `registry_scan.py` found three affected studies among 251. With REPS=3, `pairs.py` under the amended prototype matched 501/501 output rows per kernel including controls, with no retry. Both replicate parquet files are absent in each of `ctmle-oat-per-arm-parametric`, its `-crossfit` and `-extensions` studies. Historical bytes and every original admission decision cannot be checked.

## Replay

Run from the workspace root with the library src and root first on PYTHONPATH,
bytecode disabled and one numerical thread. Use fresh interpreters per kernel.
In `probes/`, run `amend.py`, `defaults.py`, `optima.py`, `challenge.py`,
`folds.py`, `readers.py` and `counts.py`. The simulations resume by law and seed
from local CSV checkpoints generated on demand. Only summaries are retained. For earlier probes import amend first, then use
runpy.run_path on the original script in the same interpreter. No code installed
or changed in the library. The production implementation and its tests remain
for the build.
