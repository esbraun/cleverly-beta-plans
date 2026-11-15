# X106 part K8 comparison plan: Cox risk second moments

Rev 3, 2026-11-15. Rev 3 adopts every finding of design review 2 (R2-1 to R2-6): K8a gets an
acceptance cell of its own, and the test changes are on the branch as `ea6aaa2e`. Rev 2 adopted every finding of [design review 1](design-review.md) (1 blocker,
4 majors, 7 minors, 1 nit; numbers cited where each change lands). The branch was written before
review 1 (12); rev 2 describes what it now does, and no pilot runs before review 2 says READY. Owner (implementation and harness): cloud thread "Profile AdaptiveIPTW,
importance and Cox at scale". Implementation review: an Opus medium subagent of the same thread,
independent of the implementer's context. Plan: `rows/X106/plan.md` rev 3, section 3.11 (K8).
Procedure: `external-review/scaling-assessment-2026-11-14/review-procedure.md`.

Baseline: cleverly-tmle main `b2cc2573` (after part E, #691), re-pinned to the branch point when
the PR opens. Arms (3): baseline; K8a, the branch's first commit `2f919cff` (likelihood-only trials and
selection loss); candidate, the branch head `ea6aaa2e` (K8a, K8b `d05ae0a2`, and the review-2 tests, which change no source) on `claude/x106-part-k8`. Evidence: `rows/X106/K8/evidence/<date>/`.
Machine: the assessment's cloud class (4-core quota, 16 GiB, thread variables at 1), recorded in
`environment.json`. Harness: part A's `child.py`, `drive.py` and `stats.py`, copied into the
evidence directory and adapted (isolation by `PYTHONPATH=<arm worktree>/src`, `cleverly.__file__`
and HEAD per record, refusal outside the arm's worktree, one `co_code` sentinel per component that
must differ between arms; 20 ms process-tree RSS polling; 12 GiB parent guard; seeded arm order per
pair; every attempt kept).

## Profile (stage 0, done before this plan)

`CoxHazard.fit` (`survival/cox.py:158-237`) at 100k rows, four covariate settings, cProfile and
`ru_maxrss`, baseline `b2cc2573` (scratch harness, copied into the evidence directory with the
pilot):

| covariates p (design columns q) | terms | fit seconds | peak RSS MiB |
| --- | --- | ---: | ---: |
| 4 (4) | main | 0.42 | 318 |
| 10 (10) | main | 1.94 | 540 |
| 20 (20) | main | 8.47 | 1,250 |
| 4 (7) | interaction | 1.31 | 427 |
| 10 (19) | interaction | 7.99 | 1,165 |
| 20 (39) | interaction | 33.8 | 3,904 |

At p = 20 with interactions, `_loglik_parts` (`cox.py:96-114`) is 33.6 of 33.8 s over 9 calls:
the `cumsum` of the `(n, q, q)` product `rs * z * z'` (`:107`) is 12.7 s, `_tail`'s reversed copy,
`concatenate` and gather 6.5 s, the rest the products and the `(M, q, q)` information sum.
`tracemalloc` peak 3,594 MiB. The 9 calls are 4 Newton steps, 4 step-halving trials (`:212`) and
the final converged check; a trial (`:212`) reads only the log likelihood (`[0]`) but computes `s1`, `s2`
and the information. At 1m rows the same fit needs about 10 times that memory (36 GiB), above the
machine. `CoxHazard("interaction")` is in the default hazard library
(`default_library`, `:507-515`) that every `ContinuousSurvivalTMLE` fit selects over by
cross-validation, once per cause and censoring model per outer fold (part I's count,
`(J + 1) * (M * V + 1)`), so the cost multiplies. That matters where C1's guard admits the
estimator, that is with a coarse time grid (small M) or moderate n (11); at 100k with distinct
times the `(2, J, n, M)` arrays refuse first.

Diagnosis: material. The `n * q * q` temporaries set peak memory and most of the time, and the
halving trials spend almost half of all `s2` work on a value they discard.

## Components

Both are **E, bitwise**: every float the fit produces is computed by the same operations in the
same order, so `coef_`, `intercept_shift_`, `converged_`, `baseline_times_`, `baseline_jumps_`,
the package's own warnings (`ConvergenceWarning` text) and every downstream prediction are
byte-identical. NumPy floating-point `RuntimeWarning`s can only become fewer (2): at a
monotone-likelihood boundary a baseline halving trial divides zero by zero while forming means
and second moments it then discards, and K8a no longer forms them. The package records none of
these (`_warnings.warn` records only package warnings), and the witness asserts the candidate's
warnings are a subset of the baseline's with the package's own identical. A witness that shows any non-bitwise
output withdraws the component; it is not relabelled.

### K8a log likelihood alone in the step-halving trials

Change: a private `_loglik_terms(beta, Z, sets)` computes `eta`, `shift`, `risk`, `rs`, `s0` and the
log likelihood with the baseline's expressions; `_loglik` returns its likelihood and
`_loglik_parts` builds the gradient and information from its terms, so the two cannot drift. The
halving loop and `partial_log_likelihood` (`:291-298`, the cross-validated selection loss, which
read `_loglik_parts(...)[0]`) call `_loglik` (6). The existing test
`test_a_newton_step_that_fails_every_halving_is_not_taken`, which made trials non-finite by
patching `_loglik_parts`, now patches `_loglik` (3). What remains: the
Newton steps' `s1` and `s2`. Expected: 4 of 9 `s2` passes removed on the profiled fit, a time
ratio near 1.8 at p = 20 interaction.

### K8b information in column blocks

Change: `s2` and the information are built in blocks of rows `j` of the `(q, q)` matrix:
for block `jb`, `_tail(rs[:, None, None] * zs[:, jb, None] * zs[:, None, :], start)` and
`info[jb] = (deaths[:, None, None] * (s2 / s0[:, None, None] - zbar[:, jb, None] * zbar[:, None, :])).sum(axis=0)`.
Each element is the same product, in the same left-to-right order, the same sequential `cumsum`
along rows and the same axis-0 sum over event times as the full array, so blocking is exact; the
full `(q, q)` matrix is kept, not mirrored from one triangle, because `(rs*z_j)*z_l` and
`(rs*z_l)*z_j` can differ in the last bit and the `lstsq` fallback (`:200`) reads both triangles.
The information is allocated with `np.full((q, q), nan)`, not `np.empty`, so a row no block
writes cannot pass the byte witness by inheriting a freed buffer that held the right values (1).

Block size (7): `b = max(1, _BLOCK_BYTES // (8 * n * q))` with `_BLOCK_BYTES = 32 MiB`, chosen over
64 MiB because review 1's check and the prototype found it both faster (3.27 s against 3.88 s per
call at 100k, q = 39, where 64 MiB matched the baseline's time) and smaller. Peak model of one
call: about 4.5 block budgets (the product, its reversed running sum and the concatenated copy
live together in `_tail`, then the gather and about three `(M, b, q)` expression temporaries) plus
about four `8 n q` arrays (`zs`, `s1` and its products); with `b = 1` the floor is about
`4.5 * 8 n q` bytes (1.4 GB at 1m, q = 39). What remains: the same arithmetic (no flop saving).
Expected at 100k, p = 20 interaction: fit `tracemalloc` peak about 240 MiB against 3,594 MiB.

Library alternative considered: the exact identity `info = Z' diag(rs * c) Z - sum_k d_k zbar_k zbar_k'`,
with `c_i` the cumulated `d_k / s0_k` over the event times at which row `i` is at risk, is one BLAS
`GEMM` and removes the `n * q * q` work, but it reorders sums, so it is not bitwise: the Newton
path, the `1e-10` score test and the `1e-12` step test could flip near their thresholds and the
continuous-survival studies would need the plan 2.4 replay. The bitwise route reaches the memory
goal and most of the time goal, so the GEMM route is recorded and not taken. No new dependency;
`lifelines` or `scikit-survival` would change tie, penalty and convergence conventions.

## Fixtures

Seed 20261114. `X = [A, W_1..W_{p-1}]`, `A ~ Bernoulli(0.5)`, `W ~ N(0, 1)`; event time exponential
with rate `0.1 * exp(0.3 W_1 - 0.4 A)`, censoring exponential with rate 0.05 (about two thirds
events); `CoxHazard(terms)` defaults. Cells: (p, terms) in {(4, main), (20, main),
(20, interaction)}; stress variants below.

## Cells and thresholds (fixed now)

Plan 2.2 counts: a 5-pair pilot per acceptance and nonregression cell, pilot pairs set n and do not
count, n from the 2.2 formula (at least 7, REVISE above 30); acceptance on the lower 95% bound of
the mean paired log ratio (baseline over candidate), nonregression on the upper 95% bound
(candidate over baseline). Budgets per subprocess: 120 s at 10k and 100k (300 s for p = 20
interaction), 600 s at 300k and 1m.

| cell | arms | metric | rule |
| --- | --- | --- | --- |
| K8 time: 100k, p = 20, interaction | baseline vs candidate | `fit` wall | acceptance: lower 95% bound of baseline over candidate at least 1.5 |
| K8a time: 100k, p = 20, interaction | baseline vs K8a | `fit` wall | acceptance: lower 95% bound of baseline over K8a at least 1.5, sized by its own pilot (R2-1; 9 parts calls become 5, so about 1.8 is expected) |
| K8b time: 100k, p = 20, interaction | K8a vs candidate | `fit` wall | nonregression: upper 95% bound of candidate over K8a at most 1.15 (memory-focused component, plan 2.2) (4) |
| K8b memory: 100k, p = 20, interaction | K8a vs candidate | `fit` `tracemalloc` peak, 3 separate untimed runs per arm (deterministic) | candidate at most 1/5 of K8a; whole-process peak RSS and incremental `fit` RSS from the timed pairs reported beside it (8) |
| nonregression: 100k, p = 4, main | baseline vs candidate | `fit` wall | upper 95% bound of candidate over baseline at most 1.10 (0.05 s floor) |
| small-data control: 10k, p = 4, main | baseline vs candidate | `fit` wall and incremental RSS | plan 2.2 limits (1.10 time, 0.05 s floor; 1.05 RSS, 20 MiB floor) |
| small-data, several blocks: 10k, p = 20, interaction (b = 10, 4 blocks) | baseline vs candidate | `fit` wall | plan 2.2 time limit (10) |
| capacity: 1m, p = 20, interaction | baseline, candidate | completion, peak RSS | descriptive, 1 run per arm; the baseline is expected to hit the 12 GiB guard (a censored observation); the candidate's completion and peak are recorded |
| ladder: 300k, p = 20, interaction | baseline vs candidate | wall, peak | descriptive, 3 pairs (baseline may be guarded) |

`tracemalloc` is the primary memory metric because it is deterministic and isolates the fit from
imports; `tracemalloc` runs are never timed (8). Post-merge check (11): `CoxHazard("interaction").fit`
at 100k, p = 20 once on main.

The sentinels are `co_code` hashes of `_loglik_parts` (differs between K8a and candidate, and
between baseline and either) and of `CoxHazard.fit` (differs between baseline and K8a).

## Witnesses (fast suite, new `tests/unit/test_cox_blocks.py`)

- Bitwise `tobytes()` of `coef_`, `intercept_shift_`, `baseline_jumps_`, `baseline_times_`,
  `converged_` and `cumulative_hazard` on a grid, against a frozen in-test copy of the baseline
  `_loglik_parts` (the reference function lives in the test file), on: p = 4 main; p = 6
  interaction; ties (times rounded to 0.1); `penalty=1.0`; `terms="treatment"`; two NaN event times
  (A2 behavior); a separated covariate that drives the fit to the monotone-likelihood boundary
  (`ConvergenceWarning`, same text); a Cauchy covariate whose fit rejects at least one halving
  trial (3); a duplicated covariate column whose information is singular (the `lstsq` fallback).
  On the boundary fixture the candidate's RuntimeWarnings must be strictly fewer than the
  baseline's (R2-3), so the subset check has a witness. A path test asserts the boundary fit warns
  and does not converge (it accepts a `+inf` trial and stops at the next Newton step; no trial is
  rejected there, R2-2), the Cauchy fit makes more
  trials than accepted steps, and the singular fit calls `lstsq`.
- Block boundaries: with `_BLOCK_BYTES` monkeypatched so `b` is 1, 2, a value that does not divide
  q, and `b >= q`, `_loglik_parts` returns byte-identical `(loglik, grad, info)`.
- Mutation controls: a test-local blocked construction whose blocks each leave one row unset
  must fail the byte comparison; a copy of the production `_loglik_parts` whose block loop stops
  one block early must leave NaN rows, which pins the NaN allocation independent of test order
  (finding 1, R2-4); a `_loglik` one unit
  low must move the fit on the main fixture (it rejects steps the true likelihood accepts).
- Deterministic memory guard: at n = 5,000, q = 39, `_BLOCK_BYTES` set to 1 MiB, the `tracemalloc`
  peak of one `_loglik_parts` call is below a fixed bound that the baseline exceeds by at least 5x.
- One small `ContinuousSurvivalTMLE` fit with the default hazard library (which selects over the
  interaction model): estimates and SEs byte-identical to the same fit run in the same process
  with the reference construction patched in, not to frozen floats (5); and `select_hazard` over
  the treatment, main and interaction models directly, whose losses (bytes), choice and chosen
  name must match the same reference run (R2-5).

## Study impact

None. The fit is bitwise, so `continuous-survival` and `continuous-survival-functionals` (the
registered studies that fit `CoxHazard` through `ContinuousSurvivalTMLE`) do not move (plan 2.4,
first bullet). `CoxHazard` gains no option; no guard is added (G mode is not claimed), so no
registered cell can be refused.

## Overlaps

C1's memory model for continuous survival (`survival/_memory.py`, X106 C1, #687/#688) has no Cox
fit term beyond its 4 MiB `FIXED` allowance (9). `test_continuous_survival_memory.py` keeps passing
because its fixtures have one covariate (q at most 3 at N = 1,500), so the Cox temporaries are a few
hundred kB and K8b takes the single-block path there. The C1 thread gets the post-K8 Cox peak model
above as a candidate nuisance-phase term; the C1 thread is told when
K8 merges. X6 PR A does not edit `survival/cox.py`.

## Found outside K8

Review 1 observed that the baseline halving test `value >= target - 1e-12` accepts a `+inf` trial
likelihood (the comment at `cox.py:213` says it is false for a non-finite value), so a separated
fit ends with coefficients near 160 to 240 rather than at the last finite fit. K8 keeps that
behavior bitwise. It is a defect in X6's estimator, not a scaling item, and is passed to the X106
thread for routing to a fix row.

## Rollback

Each component is one function; a regression found after merge reverts that function.
