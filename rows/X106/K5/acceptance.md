# X106 part K5 acceptance packet

Procedure template (`external-review/scaling-assessment-2026-11-14/review-procedure.md`,
"Acceptance packet and reviewer verdict"). Comparison plan: [rev 2.2](comparison-plan.md); design
reviews [1](design-review.md) (K5a REVISE, K5b READY) and [2](design-review-2.md) (K5a, K5b
READY; plan and witness fixes, all adopted in rev 2.1); [implementation review](implementation-review.md)
(merge after fixes; all fixed in `1b8694a`, remediation table at its end). Acceptance review:
[acceptance-review.md](acceptance-review.md).

```text
Component / public entry point / owner:
  K5a one family design per multi-size row set, members read by column (SieveDesigns,
  nested_columns); K5b the debiasing inputs read once per nuisance fit (FitState,
  read_only_pieces). Both in the EP learner's size step (ConditionalContrast(..., model=None)
  .estimate("ep", ...), EPEstimator) and the EP rule learner's (LearnedRule(loss="ep"),
  ep_fold_curve). Owner: cloud thread "Reuse EP sieve predictions"; reviews: Opus medium
  subagents.
Baseline revision / candidate revision / evidence directory:
  70ccd44 / 1b8694a / rows/X106/K5/evidence/2026-11-18/
Claim: optimization acceptance for K5a with K5b (they share every timed cell; K5b alone is
  covered by the work counts and the bitwise cells).
Mode: equivalent implementation, bitwise.
Scope: EP curve by CV on the default sieve (2 and 5 modifiers), wide sieve, log ratio, 10 folds,
  B-spline, fixed size, wide Tensor at a fixed size; EP rule learner by CV; 10k to 1m. Explicit
  LogisticRegression learners, five folds unless stated. No learner, fold, sieve, size rule or
  default changed.
Plan/design review: rev 2.1 READY in substance after design review 2; rev 2.2 (after the pilots,
  before any acceptance pair) redesigned N3 and N4, see below.
Measurement: fresh subprocess per arm, PYTHONPATH per worktree, imported path, HEAD and the
  SieveDesigns sentinel checked on every run (isolation_ok on every run; every run completed, no
  timeout, guard or failure in pilot, acceptance or descriptive cells). Seeded per-pair arm order.
  Paired log ratios, t intervals. Parent-side psutil RSS polling at 20 ms. Not CPU-pinned.
Acceptance limits: plan rev 2.1, fixed before the pilots; n from the 5-pair pilots (pilot pairs
  not counted).
Results: below.
Semantics: every timed and untimed pair bitwise identical. Digest: beta, debiasing coefficients,
  score_before, score_after, targeted arms, cv_risks, chosen, inner seeds and warnings,
  predictions on 2,000 rows, clipped share, status and reason, fit warnings; rule learner: every
  estimate (repr, psi, variance, influence curve) and every fold's EP rule record. Bitwise cells
  (seed 531): default2, default5, wide, logratio, tensor, bspline, fixed, learner, weights,
  clusters, missing outcomes, size 0, schedule, Interactions, outside="clip", 3 and 10 folds,
  wide Tensor, rule, and one ep_cate key (fit_cv_replicate and fit_replicate) at 10k (ep_cate at
  1k); default2 and rule at 100k. Unit witnesses: tests/unit/test_ep_sieve_reuse.py (44 tests,
  with mutation controls); targeted suites 320 passed, 1 skipped.
  Study impact: none (bitwise). ep-cate, ep-crr, ep-assessment, learned-rule-ep and the unrun
  learned-rule-ep-declared evaluate this path; none regenerates.
Library/native decision: NumPy only, no dependency.
Verdict per component: K5a and K5b READY (see acceptance review).
Rollback / follow-up owner: two private helpers and their call sites; revert the K5 commits.
  Post-merge check: rerun A1/A2 (default2, 100k, 3 pairs) on main.
```

## Results

Ratios are baseline over candidate (above 1 means faster or smaller) unless marked c/b. Intervals
are 95% t intervals of the mean paired log ratio over acceptance pairs.

| cell | pairs | baseline | candidate | ratio [95% CI] | limit | verdict |
| --- | ---: | ---: | ---: | --- | --- | --- |
| A1 `default2` 100k `ep_own` | 7 | 3.79 s | 3.13 s | 1.211 [1.164, 1.260] | lower at least 1.10 | PASS |
| A2 `default2` 100k `fit` | 7 | 6.45 s | 5.86 s | 1.110 [1.067, 1.155] | lower at least 1.05 | PASS |
| A3 `default5` 100k `ep_own` | 8 | 7.48 s | 6.11 s | 1.214 [1.171, 1.259] | lower at least 1.10 | PASS |
| N1 `default2` 10k `fit` | 24 | 0.762 s | 0.689 s | c/b 0.931, upper 0.971 | upper at most 1.10 | PASS |
| N1 10k incremental stage RSS | 24 | | | c/b 0.897, upper 0.978 | upper at most 1.05 | PASS |
| N2 `default2` 100k peak RSS (A2's pairs) | 7 | 331 to 333 MiB | 317 to 325 MiB | candidate lower in every pair (by 7 to 16 MiB) | upper at most 1.05 | PASS |
| N3 `bspline` 100k work counts (rev 2.2) | 1 | evaluate 48, pieces reads 21 | evaluate 48, pieces reads 6 | no more work | no more evaluations | PASS |
| N4 `fixed` 100k work counts (rev 2.2) | 1 | evaluate 5, pieces 1 | evaluate 5, pieces 1 | equal | no more evaluations | PASS |
| N5 `default2` 1m peak RSS | 7 | 1,266 to 1,267 MiB | 1,160 to 1,215 MiB | c/b 0.923, upper 0.938 | upper at most 1.05 | PASS |

N5 beside it: incremental `fit` RSS 920 MiB against 812 to 867 MiB; `fit` 77.2 s against 70.4 s
(1.098 [1.075, 1.122]); `ep_own` 51.3 s against 44.4 s (1.162 [1.124, 1.201]).

Descriptive (3 pairs each, judge nothing):

| cell | `fit` ratio [95% CI] | `ep_own` ratio [95% CI] | peak RSS base / cand (MiB) |
| --- | --- | --- | --- |
| `default2` 300k | 1.091 [1.057, 1.126] | 1.142 [1.061, 1.229] | 547 to 549 / 513 to 514 |
| `wide` (max size 10) 100k | 1.165 [1.090, 1.244] | 1.226 [1.142, 1.317] | 362 / 352 to 353 |
| `logratio` 100k | 1.067 [1.025, 1.112] | 1.116 [1.031, 1.207] | |
| `default2`, 10 folds, 100k | 1.074 [1.046, 1.102] | 1.157 [1.129, 1.186] | |
| wide `Tensor(15 x 15)` size 2, 200k | 1.008 [0.889, 1.142] | 1.099 [0.927, 1.304] | 354 to 359 / 356 to 361 |
| `rule` 100k | 1.102 [1.062, 1.145] | | |
| `bspline` 100k (N3 timing) | 1.011 [0.822, 1.244] | | 260 to 313 / 301 to 302 |
| `fixed` 100k (N4 timing) | 0.969 [0.851, 1.104] | | 289 to 290 / 291 to 293 |

The wide `Tensor` fixed-size case, design review 1's regression (0.39 s to 1.26 s `ep_own`, 379 to
778 MiB at rev 1), is back to the baseline's time and memory. One `bspline` baseline pair peaked at
260 MiB against about 310 in the others; the candidate's three pairs sit at 301 to 302 MiB, within
the 20 MiB floor of the baseline's mean (294 MiB).

## Deviations and retries

- Rev 2.2 (before any acceptance pair): N3 and N4 pilots needed 51 and 44 pairs (REVISE under
  plan 2.2); both claims were redesigned as deterministic work counts, with timing descriptive.
  Pilot numbers are in the plan.
- Two bitwise cells (`missing`, `rule`) failed in both arms on harness bugs (no missingness
  indicator declared; an attribute the rule estimate lacks); the harness was fixed and both rerun
  as `bitwise-r`, bitwise. No timed cell was rerun.
- The three `probe1m` pairs ran on candidate `d96349b` (before the read-only views and the
  `FitState` refactor) and count toward nothing.

## Expectations against outcome

Profile expected about 1.17 on `ep_own` and 1.10 to 1.13 on `fit` at 100k; measured 1.21 and 1.11.
With the default learner library (30 to 120 s per nuisance fit) the public gain is negligible; the
change matters for cheap or parametric learners and for wide sieves (`wide`: 1.17 on `fit`).
