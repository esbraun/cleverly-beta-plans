# Fix-20 implementation review 1 (Opus medium, 2026-11-25), on cleverly-tmle 7c6b6025

No blockers. Remediated in f8b9d022.

| finding | disposition |
| --- | --- |
| S1 unpivoted QR projects arbitrary directions for a rank-deficient basis (zero-inflated dose: repeated quantile knots; collinear components) | SVD projection at a relative tolerance; knots at distinct quantiles; tests for both |
| S2 ScreenedLearner forwarded bin_design but not policy_steps | `__getattr__` forwards public attributes; test |
| S3 tests did not pin mask position or training rows on the density, classifier and atom routes | spy test per route: non-covariate columns kept, covariate block equals a training-set support, support rows inside one training set |
| S4 "costs nothing when Q is consistent" overstated | docs and docstring: consistent, but the IC interval needs o_P(n^-1/2) Q error when g drops a confounder (DRTMLE), biased when Q inconsistent; "reduces the risk" |
| nit CTMLE docstring stale | reworded |
| nit constant outcome / one cluster | tolerance; strength computed before the fold check |
| nit cluster fold key was the rank in the training set | hash of the cluster code |
| nit "natural cubic spline" | "cubic B-spline" |
| nit circular fill test | added a known-order case (coefficients 3, 2, 1, 0) |
| nit categorical witness had no control | marginal control added, 3 seeds |
| nit vector min_retain=1 only checked finiteness | asserts W kept |
| nit 200-seed claim not recorded | `seed-sweep.py` and `seed-sweep.txt`: every witness 200/200, every control 0/200 |
| nit uncommitted doc edits | committed |

Atom route note: the continuous part of a mixed density trains on the non-atom rows of a training
set, so its support reads those rows (still inside the training set); the atom classifier reads the
whole training set.
