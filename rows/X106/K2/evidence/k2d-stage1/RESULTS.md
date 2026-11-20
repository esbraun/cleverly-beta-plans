# K2d stage 1 results

Stage 1 of the K2d plan (rev 3.1, "Gates"): the port's path ratio, the 100k path shares at the
baseline, the gate projections, the positive controls on the port and the audit of pinned fast
tests. All runs used one thread (`OMP_NUM_THREADS=1` and the other BLAS variables) on the
4-core cloud container, with no other work running during timing.

- Baseline: main `4fca3008` (worktree), for the shares.
- Port: cleverly-tmle `claude/project-thread-dowgzn` at `ea297069f` (solver commit `5c1c79e3d`).

## Path shares at 100k (baseline, three runs each)

`share.py` times the public fit and the time inside `penalty_path` (all callers). `share.log`.

| case | runs | median share s |
| --- | --- | --- |
| `lasso_default` (p = 4) | 0.361, 0.369, 0.348 | 0.361 |
| `lasso_default:p=20` | 0.548, 0.545, 0.544 | 0.545 |
| derivative, `lambdas=None` (`derivative_cv`) | 0.986, 0.986, 0.986 | 0.986 |

K2c's one-run shares were 0.358 and 0.526; the three-run medians are close to them.

## Path ratio r (five alternating runs, n = 66,667, default grid)

`ratio.py`; the baseline is the frozen copy of main's solver in the same process. `ratio.log`.

| p | baseline median (s) | port as it ships (s) | r | r with a `_kkt` recomputation |
| --- | --- | --- | --- | --- |
| 4 | 3.010 | 0.723 | **4.16** | 3.00 |
| 20 | 6.434 | 1.560 | **4.13** | 3.33 |

Storing the solver's own residual (the plan's amendment) is worth about 1.3x on the path against
recomputing it.

## Gate projections

Projection `1 / (1 − s (1 − 1/r))` with the shipped r.

| cell | s | r | projection | rule | result |
| --- | --- | --- | --- | --- | --- |
| P1 `lasso_default` 100k | 0.361 | 4.16 | **1.38** | clears 1.20 × 1.10 = 1.32 | clears |
| P2 `lasso_default:p=20` 100k | 0.545 | 4.13 | **1.70** | clears 1.40 × 1.10 = 1.54 | clears |
| P3 derivative `lambdas=None` 100k | 0.986 | 4.16 | **3.99** | threshold `floor_0.05(3.99 / 1.10)` | **threshold 3.60** (primary) |

**Erratum (2026-11-20, acceptance):** the P3 projection applied the default lasso grid's r to the
derivative fit, whose `cv_penalty` paths use 101 penalties ending at 0. Timed per call
(`p3_calls.py`, `p3_calls.log`), r is 3.10 there and the projection 3.01; the measured ratio was
2.73 and P3 is REVISE (`../../K2d-acceptance.md`).

Both primary claims clear their margins, so the partial-gate rule is not used. **P3's declared
threshold is a lower bound of at least 3.60**, fixed here before the pilot. The r at p = 4 is
used for P3 because the derivative fixture has p = 4.

## Positive controls on the port (`controls.py`, `controls.log`)

| control | result |
| --- | --- |
| line search: planted overshoot of 8 × (solution − start) | the step halves to 0.25; the unit step would raise the objective by 0.90, beyond the 1.4e-14 allowance |
| strong rule: seed-191 Toeplitz fixture, grid [top, 0.2533 top, 0.1357 top] | the rule leaves out coordinate 6, active at the solution; with `_grow` disabled the residual is 1.1e-3 and the path refuses |
| quadratic stop rule | every exit at or below `max(1e-3 · r, 1e-16)` for K = 2, 3, 4; without any sign-fixed check, 2 exits on K = 4 end above it (worst ratio 2.1e4) |
| free-coordinate check | the shipped check rejects the constructed singular system (H = [[1, 1], [1, 1]], g = [−3, −2], start = [1, 1], λ = 0.5); the mutant's model residual is 0.5 |
| work guard (p = 20, n = 2,000, default grid) | port 782 full-data passes, bound 978 (1.25 × 782); old solver 19,004 passes, 19.4 times the bound |

**Two plan amendments these results carry.** (1) The work guard counts full-data passes (one
evaluation over every row), not n-length column operations: in column operations the two solvers
differ only 1.7x (48,470 against 82,288), so the 10x condition could not hold in that unit, while
passes separate them by 24x. (2) The free-coordinate mutation does not fire on any random K = 2
to 4 fixture (the "without free check" column equals the shipped one), so its control is the
constructed singular system above, committed as a unit test.

Every control is a test in `tests/unit/test_l1_solver.py` (32 tests).

## Pinned fast tests (audit)

Every fast test file that builds a positive-penalty lasso or derivative fit, or calls the L1 path,
was read for assertions that pin solver output, and the files were run on the port
(`audit.log`: 4,650 passed, 4 skipped, none of the skips new). The assertions fall into four groups:

- **Self-consistency within one run** (the same fit twice, a saved and loaded fit, a lazy and a
  whole path, fold assignments): `test_ctmle_derivative_strategy.py`, `test_fold_policy_rules.py`,
  `test_ctmle_search_counts.py`, `test_patience.py:365-397`, `test_survival_ctmle.py`. The new
  solver is deterministic (three runs bitwise equal, witnessed), so these stay valid.
- **Scripted risk tables, no solver**: `test_ctmle_candidate_sequences.py:118-166`,
  `test_patience.py:275`.
- **Committed artifacts, no refit**: `test_ctmle_sequences_design.py:630-661`.
- **Comparisons with another solver at a stated tolerance**: the R glmnet witnesses in
  `test_ctmle_sequence_witness.py` (estimates within 1e-6, the accepted penalties exact) and the
  glmstar comparisons in `test_l1_glmstar.py` (psi within 1e-8). The port's probability change
  against the old solver is at most 1e-10 on the contract fixtures, four orders below the glmnet
  tolerance; both files pass unchanged.

No assertion was loosened. The discrete-strategy selections pinned in `test_patience.py:430-443`
do not use the L1 path.

## Replay harness on the port (`k2d-replay/`)

- **`project` on both arms** (`k2d-replay/project/`): replicate 0 of each of the 38 cells; 29
  cells read the path, with 522 wrapped calls on each arm (cv_penalty 300, C-TMLE lasso paths
  118, `L1Logistic.fit` 72, pair solves 32). Every key agrees under the judge's `_agree`: no
  decision change, no in-call membership flip, no refusal mismatch, no unmeasured call. The
  largest in-call changes are 4.2e-14 in probability and 1.0e-14 in gradient; the smallest
  baseline active-set margin is 8.3e-8. Candidate CPU 88 s against 60 s for the baseline, the
  in-call reference solve included.
- **A harness bug the first run found.** The refusal-mismatch flag compared the candidate's
  exception with the reference's result list, so every call read as a mismatch. Fixed, and the
  harness self-test now checks that a call both solvers complete records no mismatch. The
  candidate `project` above is the rerun after the fix.
- **Self-test** (`selftest.py`): the judge classes all 21 constructed controls (a) to (e) as
  declared, and the blob guard fires. On the real wrapper, a planted refusal on either solver
  alone is recorded and the caller sees only the candidate's outcome (e); the mutated `_newton`
  shows membership flips on every call of all four kinds, `L1Logistic.fit` 24 of 24,
  `cv_penalty` 10 of 10, C-TMLE lasso paths 14 of 14 and pair solves 2 of 2 (f;
  `project/selftest-harness.log`). The mutation also reports its residual as met, since without
  that the path refuses (KKT check) and the flip shows only as a refusal mismatch.
