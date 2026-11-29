# Fix-7 D: refuter-calibration-point, sanity-only rerun pilot (2026-11-29)

Asked: can the point study refit only its sanity phase and hold the property phase to the
committed (0.1.5) rows? Answer: no. Under 0.2.9 the placebo and subset rows replay bit-identically,
but the negative-control rows move (up to 0.26 absolute, 4% relative, D1 confounded worst; no
rejection flipped in 47 refit rows), C1's method label becomes `CTMLE[greedy]` in `cells.csv`, and
the primary intervals move (skew-t scale; up to 6.2e-4) while estimates and SEs replay. So the full
declared rerun stands.

Timing (CPU s per trial, power / size-only): C1 614 / 323, T3 434 / ~230, D1 57 / 37, D2 48 / 19,
T1 and T2 about 2.5 / 2. Full property phase about 41 CPU-h. Remaining at 10:55Z (520 trials of
C1, D1, D2) about 18 CPU-h uncontended.

Registration note: `tests/unit/test_refuter_calibration_point_registry.py:68-73` (`_method`)
compares `CTMLE` with `CTMLE[greedy]` and will fail after the rerun; fix it in the registration PR.
