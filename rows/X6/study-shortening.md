# Shortening the long registered studies (thread "Shorten long study runs", 2026-11-21)

Eric asked for the long studies to be reviewed and shortened, the survival bootstrap first.
CPU-h figures use the pilot's cloud seconds, as `runner-brief-bootstrap-full.md` does
(in sample: 262 s per fit at B = 200, so 1.30 s per refit; cross-fitted: 696 s, 3.46 s per refit).

## Summary

Opus-medium review: `review-study-shortening.md` (code: merge after fixes, applied; design:
approve with changes: the futility look is dropped, below).

| study | declared CPU-h | after the code change (bitwise) | with B = 200 (option, not recommended) |
| --- | ---: | ---: | ---: |
| `continuous-survival-bootstrap` (gated, R = 3,200, B = 500) | 580 | 468 | 188 |
| `continuous-survival-bootstrap-cross-fitted` (reported, R = 1,000, B = 500) | 482 | 446 | 179 |
| total | 1,062 | 914 | 367 |
| Fix-9 Q4 `mtp-boundaries` regeneration (mid-run) | as briefed | leave as is | |
| X54 part E `few-cluster-adaptive-learners` | 279 | leave as is | |

"X6 PR D bootstrap (~3,000 CPU-h)" in the coordinator's list is the same pair of records: the
2,300 to 3,500 CPU-h figure was the plan-time estimate before the pilot sized them at 1,062.

## Where the compute goes

cProfile of one n = 1,000 fit of the declared configuration (cloud, threads = 1):

- In sample, about 1.3 to 1.5 s per fit: the targeting walk about 80% (step trials, then the
  final pass), initial fits about 20%. The final pass's switched-variance reader (`_Predictable`:
  `_martingale_block`, `_multinomial_moment`) is about a quarter of the fit.
- Cross-fitted, about 3 to 4 s per fit: the initial fits about 70% (480 Cox fits per fit across
  10 folds and the learner folds, plus the propensity lasso path), the walk about 30%.

## Lever 1, adopted: replicates skip the switched variance when no band reads it

Only the studentized band (`simultaneous=True`) reads a replicate's standard errors. The
switched variance is a reader of the walk's final pass and never feeds the walk. So
`_replica` now sets `variance="influence_curve"` when the fit has no band. Every replicate
estimate, percentile and BCa limit is bit for bit unchanged (checked on 2 x 20 in-sample and
2 x 12 cross-fitted bootstrap draws against main a8e83edd; unit test
`test_a_replicate_is_the_fit_of_its_resampled_frame` now asserts it on every draw). Speed:
1.24x in sample, 1.08x cross-fitted. Neither record reads `bootstrap.std_errors`, so no
declared reading moves and the declaration needs no change; the pilot's seconds are now an
over-estimate. cleverly-tmle branch `claude/project-thread-1phcf3` (551582c4, review fixes 8af39646: a band-less replicate is sized at the influence-curve peak in the memory model).

## Lever 2, dropped after review: a declared futility look

A futility stop at 1,600 fits (any gated row's conditional probability of reaching 2,924
covered below 0.01) keeps the gate valid, since it can only end a run red, and costs at most
1 point of power. The review rejected declaring it as written: a stop narrates under-coverage
on 1,600 draws where `guide/studies.md` (Sizing, coverage readings) asks for 3,000; the
declared paired-Wald diagnosis of a red row loses power (0.85 against 0.99 on the weakest row);
the calibration table loses the resolution R = 3,200 was kept for; and the expected saving is
about 3% at the pilot's plug-in coverages, large only where the run is red anyway. It would
also need a driver interim mode, a registry field for a stopped record and a re-declaration.
Not adopted.

### The futility simulation, for the record

The gate (lower 99% Clopper-Pearson limit of coverage at least 0.90 on 12 rows, SE-ratio
interval inside (0.80, 1.20), bias within 0.2 SD) needs at least 2,924 of 3,200 covered per row.
The pilot (400 draws, B = 200) reads the weakest rows at 0.9175 and 0.92, so the run's family
pass probability is about 0.71 at the pilot's plug-in coverages and about 0.15 under the
Jeffreys predictive. Fewer replicates would only lower it (plug-in family pass 0.31 at
R = 2,000, 0.01 at R = 1,000), so R is not a lever.

A futility look at 1,600 fits: stop, red, when any gated row's conditional probability of
reaching 2,924 covered by 3,200 (binomial at its interim coverage) is below 0.01. A futility
stop can only end the run red, so it cannot inflate the gate's error rate for a pass. Simulated
over the 12 rows (20,000 runs):

| truth | P(stop at 1,600) | family pass without the look | with the look | expected fits |
| --- | ---: | ---: | ---: | ---: |
| every row at 0.95 | 0.000 | 1.000 | 1.000 | 3,200 |
| every row at 0.925 | 0.023 | 0.908 | 0.896 | 3,163 |
| pilot plug-in | 0.061 | 0.713 | 0.703 | 3,103 |
| pilot Jeffreys predictive | 0.575 | 0.152 | 0.148 | 2,280 |

At threshold 0.05 the saving is larger (expected 2,133 fits under the predictive) but the look
costs up to 4 points of power, so 0.01 is the declared choice. A stopped record registers its
1,600 fits with every reported table (calibration, paired-Wald, early-time) at that size; the
red-cell reading is unchanged (read the red rows against `paired-wald.csv`).
Implementation: the driver runs replicates 0 to 1,599, reads the look by code, and either
stops and copies the artifacts or continues on the same seeds (replicate streams are keyed by
index, so the continued run equals the unstaged one).

## Lever 3, offered, not recommended (Eric's card): B = 200 refits per fit

The gated quantities barely depend on B: the mean bootstrap SE's B-noise averages out over
3,200 fits (well under 0.1% against the 1.25% noise of the empirical SD), and the percentile
interval's coverage falls with endpoint noise by about 0.004 at B = 200 and 0.0017 at B = 500
against B = infinity (endpoint SD 0.19 and 0.12 bootstrap SDs; second-order expansion of the
normal tail). So B = 200 reads coverage about 0.0024 lower than B = 500: conservative evidence
for a B = 500 user, and 2.5x cheaper. Against it, by the project's rule (best on merit, never a
cheaper design that gives poorer evidence): the gate already sits near its floor, so the lower
coverage costs power (plug-in family pass falls by roughly 0.05 to 0.1); the BCa reading's
bias correction from 200 draws has SE about 0.09 on z0, so the reported BCa rows get noisier;
and the record would then validate B = 200 while the docs recommend 500. Eric's call.

## Considered and dropped

- Fewer replicates: lowers the gate's power (above).
- Cheaper learners: the record tests the default libraries' bootstrap, and learners are only
  20% of the in-sample cost.
- Warm starts of the refits' Cox and lasso fits from the original fit: not bitwise (moves each
  replicate at solver tolerance), about 10 to 15% on the cross-fitted record only; not worth a
  change to the shipped numerics now.
- The warp-speed design (one refit per draw, Giacomini, Politis and White 2013): estimates the
  B = infinity coverage under smoothness conditions and never exercises the shipped interval
  on a fit's own draws, so it cannot replace the gate.
- Nested B = 200 on all fits plus B = 500 on a subset with a control-variate correction: the
  combined coverage estimate loses the exact Clopper-Pearson reading and saves about 1.4x.
- Skip a replicate's whole final pass (review finding 13): the off-grid reader and a
  whole-state rebuild that runs when every block is kept and is then discarded. Bitwise, about
  5 to 8% in sample, less cross-fitted; the same discarded rebuild runs on ordinary fits. A
  follow-up for X106-style work; not needed before these runs.
- Further walk speedups (step trials' `cumsum`, Cox Hessian second moments): exact rewrites
  belong to X106-style acceptance work, not this run.

## The other runs

- Fix-9 Q4 `mtp-boundaries`: 26,400 replications on each of six pooled calibration cells
  (158,400 of its 165,400 keys), set by the pooled rule from pilot SE ratios down to 0.9707
  (p4). The size is what the strict calibration rule needs for a cell near 0.97, it is mid-run,
  and a change restarts it and re-declares a registered study. Leave it.
- X54 part E: 279 CPU-h, about 17.5 h on the 16 local cores; nothing to gain worth a
  re-declaration. Leave it.
