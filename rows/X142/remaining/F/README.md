# X142 part F measurements (plan rev 3.1, Part F)

Idle 4-core cloud machine (15 GB), 2026-12-18, `OMP_NUM_THREADS=1`, nothing else running.
Base = cleverly-tmle main f1be1d38; head = branch `claude/x142-f` ebebeaf6d5.

Kernel (`kernel.py`, `run.sh`; `DoseSecondOrder` fit, one dose; peak = tracemalloc peak over the
input design; 5 paired alternating runs, ratio = head / base):

```
(10000, 20) peak 9.16 -> 6.34 ratios [0.75, 0.95, 0.98, 0.88, 0.86] median 0.88 min 0.75 max 0.98 base med s 0.039 same True
(20000, 100) peak 9.03 -> 6.36 ratios [0.86, 0.88, 0.95, 0.63, 0.79] median 0.86 min 0.63 max 0.95 base med s 0.264 same True
(100000, 100) peak 9.01 -> 6.36 ratios [0.86, 0.84, 0.86, 0.82, 0.83] median 0.84 min 0.82 max 0.86 base med s 1.322 same True
(300000, 100) peak 9.01 -> 6.35 ratios [0.88, 0.86, 0.88, 0.85, 0.87] median 0.87 min 0.85 max 0.88 base med s 4.04 same True
```

Gates: peak at most 6.5 designs (from 9.0): pass in every cell. Time no worse than 1.1x: pass
(median 0.84 to 0.88). Small-data control 10k x 20: pass. `same` = the coefficient sums are equal
on every run, base and head; the unit tests check every coefficient and probability bit for bit.

Route replay (`route.py`): `classifier_ratio` with the package default Super Learner, its base
cut to a main-terms logistic regression, so the library is that base plus the two
`DoseSecondOrder` candidates. The ratios are byte-identical (sha); the peak is over the history
design:

```
{"n": 20000, "p": 50, "wall": 6.63, "peak_designs": 10.68, "sha": "f2555a445f8129aa"}
{"n": 20000, "p": 50, "wall": 6.47, "peak_designs": 7.91, "sha": "f2555a445f8129aa"}
{"n": 50000, "p": 100, "wall": 19.61, "peak_designs": 10.32, "sha": "a22911c1edde9b04"}
{"n": 50000, "p": 100, "wall": 19.2, "peak_designs": 7.63, "sha": "a22911c1edde9b04"}
```

Deviation from the plan: the public-route cell was to be the 9y point MTP fit `M-100`. That fit
uses L0 treatment learners, which never reach `DoseSecondOrder`. The package default library
(random forests, boosting) did not finish a 5k fit in 15 minutes here. The route replay above
runs the candidates through the ratio route instead, at 20k x 50 and 50k x 100.

Public-route witness (`public.py`, from implementation review 1): a point MTP
`TMLE(ratio="classifier", policies=[Shift(0.3)])` at 5k x 20, with the treatment Super Learner's
base cut to a logistic regression, so 12 `DoseSecondOrder` fits run. Base and head (72f45a55)
print the same psi 0.5647872723108676, variance 5.222038318090423e-05, and the same coefficient
sums for every candidate fit. The route replay above calls `classifier_ratio` directly.

Implementation review 1 (Opus medium): READY WITH MINORS. Taken: a check that every feature
column is written, more layout cases (three doses, a strided view, n = 0, a mixed-dtype frame),
this witness, and the two docs waivers.
