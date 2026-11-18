# X106 part K5 acceptance packet

Procedure template (`external-review/scaling-assessment-2026-11-14/review-procedure.md`,
"Acceptance packet and reviewer verdict"). Comparison plan: [rev 2.3](comparison-plan.md); design
reviews [1](design-review.md) (K5a REVISE, K5b READY) and [2](design-review-2.md) (K5a, K5b
READY; plan and witness fixes, all adopted in rev 2.1); [implementation review](implementation-review.md)
(merge after fixes; all fixed in `1b8694a`, remediation table at its end). Acceptance review:
[acceptance-review.md](acceptance-review.md) (K5a and K5b REVISE on evidence and packet only:
1 major, 6 minors, 6 nits; every finding is addressed below, see "Acceptance review findings").

```text
Component / public entry point / owner:
  K5a one family design per multi-size row set, members read by column (SieveDesigns,
  nested_columns); K5b the debiasing inputs read once per nuisance fit (FitState,
  read_only_pieces). Both in the EP learner's size step (ConditionalContrast(..., model=None)
  .estimate("ep", ...), EPEstimator) and the EP rule learner's (LearnedRule(loss="ep"),
  ep_fold_curve). Owner: cloud thread "Reuse EP sieve predictions"; reviews: Opus medium
  subagents.
Baseline revision / candidate revision / evidence directory:
  70ccd44 / 1b8694a (every timed and bitwise cell; 113562a adds only a test) /
  rows/X106/K5/evidence/2026-11-18/
Claim: optimization acceptance for K5a with K5b (they share every timed cell; K5b alone is
  covered by the work counts and the bitwise cells).
Mode: equivalent implementation, bitwise.
Scope: timing accepted for the EP curve by CV on the default sieve (2 and 5 modifiers, 100k) and
  nonregression at 10k; peak memory accepted at 100k (default, B-spline, fixed size) and 1m.
  B-spline and fixed-size timing is descriptive only (accepted there: no more basis evaluations,
  fewer input reads, no more peak memory). Wide sieve, log ratio, 10 folds, wide Tensor at a fixed
  size, 300k and the EP rule learner are descriptive. Explicit
  LogisticRegression learners, five folds unless stated. No learner, fold, sieve, size rule or
  default changed.
Plan/design review: rev 2.1 READY in substance after design review 2; rev 2.2 (after the pilots,
  before any acceptance pair) redesigned N3 and N4; rev 2.3 (after the acceptance review) added
  the N3 and N4 peak-memory cells rev 2.2 left without pairs. Rev 2.2's first independent review
  is the acceptance review.
Measurement: fresh subprocess per arm, PYTHONPATH per worktree, imported path, HEAD and the
  SieveDesigns sentinel checked on every run (isolation_ok on every run; every run completed, no
  timeout, guard or failure in pilot, acceptance or descriptive cells). Arm order per pair drawn from the cell's seed (declared in plan rev 2.3).
  Threads OMP/OPENBLAS/MKL/VECLIB/NUMEXPR = 1.
  Paired log ratios, t intervals. Parent-side psutil RSS polling at 20 ms. Not CPU-pinned.
Acceptance limits: plan rev 2.1, fixed before the pilots; n from the 5-pair pilots (pilot pairs
  not counted). N3m and N4m: rev 2.3, the same limit as N2, 7 pairs on new seeds.
Results: below.
Semantics: every timed and untimed pair bitwise identical. Digest: beta, debiasing coefficients,
  score_before, score_after, targeted arms, cv_risks, chosen, inner seeds and warnings,
  predictions on 2,000 rows, clipped share, status and reason, fit warnings; rule learner: every
  estimate (repr, psi, variance, influence curve) and every fold's EP rule record. Bitwise cells
  (seed 531): default2, default5, wide, logratio, tensor, bspline, fixed, learner, weights,
  clusters, missing outcomes, size 0, schedule, Interactions, outside="clip", 3 and 10 folds,
  wide Tensor, rule, and one ep_cate key (fit_cv_replicate and fit_replicate) at 10k (ep_cate at
  1k); default2 and rule at 100k. Unit witnesses: tests/unit/test_ep_sieve_reuse.py (45 tests,
  with mutation controls, including the B-spline work guard added for review finding m1);
  `pytest -q -n 4 --dist loadgroup tests/unit/test_ep*.py tests/unit/test_learned_rule_ep*.py`
  on 113562a: 360 passed, 1 skipped (the undeclared learned-rule-ep pilot). `nox -s docs` passes.
  Study impact: none (bitwise). ep-cate, ep-crr, ep-assessment, learned-rule-ep and the unrun
  learned-rule-ep-declared evaluate this path; none regenerates.
Library/native decision: NumPy only, no dependency.
Verdict per component: K5a READY, K5b READY. The acceptance review gave REVISE on evidence only
  and named its condition for READY: 7 counted peak-RSS pairs each for `fixed` and `bspline` at
  100k and a packet edit (M1). N3m and N4m pass, and every other finding is fixed in this
  packet, rev 2.3 and 113562a, with no code change.
Rollback / follow-up owner: two private helpers and their call sites; revert the K5 commits.
  Post-merge check (done 2026-11-18 on main 017602dd, `postmerge.sh`, `postmerge.log`, threads 1,
  all isolation_ok and bitwise): `postmerge` 3 pairs, `ep_own` 1.104 (per pair 0.98, 1.13, 1.21),
  `fit` 1.025 (0.84, 1.10, 1.17). Pair 0's main run was the first run after the container resumed
  (fit 7.3 s against 5.6 to 5.7 s in its other runs), so 3 more pairs ran (`postmerge2`, seed
  552): `ep_own` 1.195 (1.26, 1.10, 1.23), `fit` 1.101 (1.17, 1.04, 1.10). Consistent with
  acceptance (1.211 and 1.110).
```

## Results

Ratios are baseline over candidate (above 1 means faster or smaller) unless marked c/b. Intervals
are 95% t intervals of the mean paired log ratio over acceptance pairs. The baseline and candidate
columns are per-arm medians over the cell's pairs, or ranges where marked.

| cell | pairs | baseline (median) | candidate (median) | ratio [95% CI] | limit | verdict |
| --- | ---: | ---: | ---: | --- | --- | --- |
| A1 `default2` 100k `ep_own` | 7 | 3.79 s | 3.13 s | 1.211 [1.164, 1.260] | lower at least 1.10 | PASS |
| A2 `default2` 100k `fit` | 7 | 6.45 s | 5.86 s | 1.110 [1.067, 1.155] | lower at least 1.05 | PASS |
| A3 `default5` 100k `ep_own` | 8 | 7.48 s | 6.11 s | 1.214 [1.171, 1.259] | lower at least 1.10 | PASS |
| N1 `default2` 10k `fit` | 24 | 0.762 s | 0.689 s | c/b 0.931, upper 0.971 | upper at most 1.10 | PASS |
| N1 10k incremental stage RSS | 24 | | | c/b 0.897, upper 0.978 | upper at most 1.05 | PASS |
| N2 `default2` 100k peak RSS (A2's pairs) | 7 | 331 to 333 MiB | 317 to 325 MiB | c/b 0.963, upper 0.972 (candidate lower in every pair, by 7 to 16 MiB) | upper at most 1.05 | PASS |
| N3 `bspline` 100k basis evaluations and input reads (rev 2.2, not timing) | 1 | evaluate 48, pieces reads 21 | evaluate 48, pieces reads 6 | no more work | no more evaluations | PASS |
| N3m `bspline` 100k peak RSS (rev 2.3) | 7 | 308 to 314 MiB | 259 to 302 MiB | c/b 0.947, upper 0.994 (without pair 2: 0.966, upper 0.972) | upper at most 1.05 | PASS |
| N4 `fixed` 100k basis evaluations and input reads (rev 2.2, not timing) | 1 | evaluate 5, pieces 1 | evaluate 5, pieces 1 | equal | no more evaluations | PASS |
| N4m `fixed` 100k peak RSS (rev 2.3) | 7 | 289 to 290 MiB | 289 to 290 MiB | c/b 0.999, upper 1.001 | upper at most 1.05 | PASS |
| N5 `default2` 1m peak RSS | 7 | 1,266 to 1,267 MiB | 1,160 to 1,215 MiB | c/b 0.923, upper 0.938 | upper at most 1.05 | PASS |

The harness counts every `evaluate` in the child, so it reads 3 more per arm than the plan's
`M + 2FM + 1` (45 for `bspline`) and 2 (`fixed`): the result's raw curve in `_result` and the
digest's two `predict` calls, the same in both arms. Inside the fit the counts match the plan,
which `test_a_bspline_sieve_does_no_more_work_than_the_per_size_path` now checks in the fast suite.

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
| `bspline` 100k timing (not accepted) | 1.011 [0.822, 1.244]; c/b upper 1.22 | | 260 to 313 / 301 to 302 |
| `fixed` 100k timing (not accepted) | 0.969 [0.851, 1.104]; c/b upper 1.18 | | 289 to 290 / 291 to 293 |

The wide `Tensor` fixed-size case, design review 1's regression (0.39 s to 1.26 s `ep_own`, 379 to
778 MiB at rev 1), is back to the baseline's time and memory. One `bspline` baseline run peaked at
260 MiB against about 310 in the others. It was under-sampled (memory polled at 6.6 Hz instead of
about 46), so its peak is too low; the descriptive pairs judge nothing, and N3m now judges memory.

## Deviations and retries

- Rev 2.2 (before any acceptance pair): N3 and N4 pilots needed 51 and 44 pairs (REVISE under
  plan 2.2); both claims were redesigned as deterministic work counts, with timing descriptive.
  Pilot numbers are in the plan.
- Two bitwise cells (`missing`, `rule`) failed in both arms on harness bugs (no missingness
  indicator declared; an attribute the rule estimate lacks); the harness was fixed and both rerun
  as `bitwise-r`, bitwise. No timed cell was rerun.
- The three `probe1m` pairs ran on candidate `d96349b` (before the read-only views and the
  `FitState` refactor) and count toward nothing. Pair 2's digests differ because `child.py`'s
  digest changed between that pair's two runs; the baseline's digest equals the later 1m digests.
- Two `smoke` pairs (2k, `default2` and `rule`) ran on the prototype `32eb2db` to test the harness
  and count toward nothing.
- `child.py` was last edited at 16:43, while the N5 pilot ran; rev 2.2 was saved at 16:42 during
  the same pilot. The N5 pilot sets only N5's n, and no acceptance pair ran before `accept.sh`
  (16:51), so every acceptance pair ran the final `child.py`.
- Memory polling fell to about 6.6 Hz (from about 46) on two baseline runs: N1 pair 0 (incremental
  RSS 5.4 MiB) and one descriptive `bspline` pair (260 MiB peak). Both bias against the candidate;
  N1's memory upper bound without pair 0 is 0.873. In rev 2.3, N3m pair 2's candidate run fell to
  6 Hz (259 MiB), which favours the candidate; without that pair N3m is c/b 0.966, upper 0.972.
- Pilot n not stated in rev 2.2: N4 needs 45 pairs (33 with the 0.05 s floor), not 44; the N5
  pilot (c/b 0.914, sd 0.006) and the N1 memory pilot (c/b 0.881, sd 0.031) both give n = 7
  (`evidence/2026-11-18/nsize.py`).
- Rev 2.3 (after the acceptance review): N3m and N4m, 7 pairs each, seeds 541 and 543
  (`accept23.sh`, label `accept23`), all bitwise and isolated.

## Expectations against outcome

Profile expected about 1.17 on `ep_own` and 1.10 to 1.13 on `fit` at 100k; measured 1.21 and 1.11.
With the default learner library (30 to 120 s per nuisance fit) the public gain is negligible; the
change matters for cheap or parametric learners and for wide sieves (`wide`: 1.17 on `fit`).

## Acceptance review findings

| finding | where it is fixed |
| --- | --- |
| M1 N3/N4 peak memory had no counted pairs | plan rev 2.3; N3m and N4m pass |
| m1 no fast-suite B-spline work guard | `test_a_bspline_sieve_does_no_more_work_than_the_per_size_path` (113562a), with a wasted-evaluation mutation control run by hand (fails) |
| m2 harness counts 5 and 48 | explained under Results |
| m3 probe1m pair 2, smoke pairs, `child.py` edit | Deviations |
| m4 under-sampled baseline runs | Deviations; descriptive `bspline` note corrected |
| m5 N3/N4 rows and scope read as timing | rows renamed, scope line rewritten, timing marked not accepted with c/b upper bounds |
| m6 environment fields | `environment.json` (CPU model, quota, MemAvailable, load, dependency source) |
| n1 arm columns unlabelled | labelled as medians |
| n2 N4 pilot n, N5 and N1 memory pilot n | Deviations |
| n3 plan header, rev 2.2 timing | plan header now rev 2.3; note at the end of rev 2.2 |
| n4 N2 upper bound | in the table |
| n5 test command | named in the packet; `nox -s docs` passes |
| n6 arm order, rev 2.2 review | declared in plan rev 2.3; noted in the packet |
