# K2c stage 1: gates (2026-11-19, main 1231ef9, cloud 4-core container, threads 1)

Plan: [K2c-plan.md](../../K2c-plan.md) rev 3.1. Projection: fit ratio = 1 / (1 - s (1 - 1/r)).

## Path share s of the public lasso fit (`share.py`, `share.log`)

Harness probe law, default grid, 3 folds, 100k rows, one run each.

| p | fit | path (18 calls) | s |
| ---: | ---: | ---: | ---: |
| 4 | 95.0 s | 34.0 s | 0.358 |
| 20 | 148.7 s | 78.3 s | 0.526 |

## K2c-1 gate (`changes.py`, `changes.log`): withdrawn

Median of five alternating in-process runs, binary default-grid path at n = 66,667. Every variant
bitwise equal to main on every penalty (asserted in the script).

| p | main | cached design (`take`) | cached squares (`sq`) | both |
| ---: | ---: | ---: | ---: | ---: |
| 4 | 3.146 s | 0.956x | 1.096x | 1.020x |
| 20 | 7.680 s | 1.008x | 1.233x | 1.302x |

The best set projects to a public-fit ratio of 1.14 at p = 20 (both changes) and 1.03 at p = 4
(squares alone). The gate needs 1.21 at p = 20 (1.10 plus the 10% margin). **K2c-1 is withdrawn
under its gate**, as the plan expected. The measured bitwise gain is recorded here so a later part
can reopen it with its own declared plan (for example a claim at wide designs only).

## K2c-2 gate (`glmstar_gate.py`, `glmstar_gate.log`): passes

glmstar 0.7.1 (side install), survey adapter plus the built-in polish, median of five alternating
runs, binary default-grid path at n = 66,667, unit weights.

| p | built-in | glmstar + polish | path ratio r | projected fit ratio |
| ---: | ---: | ---: | ---: | ---: |
| 4 | 2.803 s | 0.888 s | 3.155 | 1.324 |
| 20 | 5.858 s | 1.675 s | 3.498 | 1.60 |

G1 (p = 4) needs 1.20 x 1.10 = 1.32; the projection 1.324 clears it, so G1 stays at 1.20. The
built-in arm is main (K2c-1 withdrawn).

Positive-bound inputs for the K2c-2 witnesses (binary, unit weights): pre-polish max KKT 5.3e-10
(p = 4) and 4.4e-10 (p = 20), median 8e-14 to 9e-14; the polish re-solved 11 and 12 of 99
penalties, worst after polish 2.2e-17. Five glmstar runs per p were bitwise identical. No warnings.

**Correction (implementation, 2026-11-19).** The numbers above are at the plan's `thresh=1e-14`.
The adapter ships `thresh=1e-18`, which removes almost all polish: measured in the witness tests
(`tests/unit/test_l1_glmstar.py`), binary max KKT 6.5e-11 with 0 of 99 penalties polished, and
three-class max 1.6e-10 with 28 of 99 polished. The witness bounds are `BINARY_KKT=1e-9`,
`MULTINOMIAL_KKT=2e-9` and a binary polish share of at most 0.05. The timing pilots and the
acceptance runs use `1e-18`.

## glmstar facts for the adapter (read from the 0.7.1 source in the side install)

- **Non-convergence signal:** glmstar reads the C++ error code `jerr` (`glmnet/paths/fastnet.py:324-331`).
  A non-fatal code emits `warnings.warn(msg)` and returns the solutions for the larger penalties
  only, so the path is shorter than the grid. **Correction (implementation review finding 8):** in
  0.7.1 a fatal code (`jerr > 0`) only logs and does not raise, so the adapter reads
  `estimator._fit["jerr"]` after the call (and inside the error handler) and treats `jerr > 0` as
  the declared `fatal` outcome. The adapter records warnings during
  the call and treats "a warning from glmstar plus a short path" as the declared non-convergence
  outcome.
- **pmax / df_max:** `pmax` defaults to the number of features when `df_max` is None
  (`fastnet.py:562-568`), so no early stop on variable count. **Correction:** the adapter pins `pmax=p+1`, the plan's
  "at least p + 1" and glmstar's own `df_max` default (`fastnet.py:264-265`), not `pmax=p`.
- **Threads:** no OpenMP or pthread symbols in any of glmstar's compiled modules; single-threaded.
- **Requirements:** floors only, no upper bounds (numpy, scipy>=1.8, pandas>=1.4, scikit-learn>=1.3,
  joblib, statsmodels>=0.13, coxdev>=0.5.0, scatter-smooth>=0.3.0, tqdm, matplotlib,
  narwhals>=1.30, modelmatrix>=0.3.1); transitive caps seen only in statsmodels (numpy<3). The
  stop rule's lock check runs when the extra is added.
