# X106 part K2d acceptance packet (the rewritten built-in L1 solver)

Plan: [K2d-plan.md](K2d-plan.md) rev 3.1 with its stage-1 amendments. Reviews: design reviews
[1](K2d-design-review.md), [2](K2d-design-review-2.md) and [3](K2d-design-review-3.md) (READY at
rev 3.1); [implementation review](K2d-implementation-review.md) (REVISE on the replay judge, 11
findings, all remediated; confirmation READY); acceptance review: [K2d-acceptance-review.md](K2d-acceptance-review.md) (ACCEPT AFTER FIXES, 7 findings, remediation below).
Evidence: `evidence/k2d-stage0/` (prototype), `evidence/k2d-stage1/` (`RESULTS.md`: shares, r,
gate projections, controls, pinned-test audit; `p3_calls.log`), `evidence/k2d-accept/` (timing:
`results.jsonl`, `pilot.log`, `accept.log`, `environment.json`, harness `child.py`, `drive.py`,
`stats.py`, scripts `pilot.sh`, `accept.sh`) and `evidence/k2d-replay/` (decision equivalence:
`replay.py`, `select.py`, `judge.py`, `selftest.py`, `glmstar_keys.py`, `project/`, `pilot/`,
the runner's `run/`, and `glmstar-run/`).

## Procedure block

```text
Component / public entry point / owner: the built-in L1-penalized logistic and multinomial path
  (cleverly.learners._l1_logistic.penalty_path) behind CTMLE(strategy="lasso"),
  CTMLE(strategy="derivative") without treatment_candidates= (its cv_penalty fold paths and pair
  solves), L1Logistic(penalty > 0), CollaborativeTMLEMethod, and the glmstar polish and fallback.
  Owner the cloud thread "Speed up C-TMLE candidate search".
Baseline revision / candidate revision / evidence directory: main 4fca3008 (coordinate descent) /
  cleverly-tmle branch claude/project-thread-dowgzn, solver blob c55ab2f2 from 11d1de649 on;
  timed and replayed at 2455a6ab6; final head 14043037e (since 2455a6ab6: docs, one blank line in
  the frozen test copy, and the glmstar witness's start chain; no solver change) /
  rows/X106/K2/evidence/k2d-accept/ and k2d-replay/.
Claim: optimization acceptance of a default-path rewrite.
Mode: E (default path, not bitwise), under M1 (b) decision equivalence with declared tolerances.
Scope: lasso default grid at 10k and 100k (p = 4, 20, 50), three-arm lasso at 100k, the derivative
  fit with lambdas=None at 100k, lasso at 300k and 1m. GLM(binomial) outcome, LogisticRegression
  treatment, data seed 20261114. Replay over every validation-grid study whose C-TMLE fits read
  the L1 path (canonical-ctmle-sequences, option-patience, ctmle-derivative), every caller of the
  path measured (C-TMLE lasso paths, cv_penalty folds, pair solves, L1Logistic in the learner
  cells). Exclusions: SurvivalCTMLE reads no L1 path; ctmle_derivative_dr_pilot is a design pilot.
Plan/design review: Opus medium subagents, three rounds (READY at rev 3.1); implementation review
  REVISE (judge), remediated and confirmed READY.
Measurement: stage fit = CTMLE.fit; fresh subprocess per arm, PYTHONPATH=<worktree>/src,
  imported-path and sentinel isolation (sentinel: the new solver's _newton); threads 1; paired,
  arm order from the stated seed; plan 2.2 pair rule from a 5-pair pilot; 95% t bounds on the
  paired log ratio; incremental fit-stage RSS sampled every 20 ms. Nothing else ran on the
  4-core container during the pilots and the pairs.
Acceptance limits: P1 lower bound at least 1.20; P2 lower bound at least 1.40; P3 lower bound at
  least 3.60 (fixed in stage 1 before the pilot); N1 upper bound of K2d / baseline at most 1.10
  and incremental RSS at most 1.05 (20 MiB floor) at 10k and 100k; N2 incremental RSS at most
  1.05 at p = 50; replay with no REVISE.
Results: P1 1.32 [1.30, 1.33] pass; P2 1.64 [1.60, 1.69] pass; P3 REVISE under plan 2.2 (pilot
  2.85, below its declared 3.60; the declared pairs gave 2.73 [2.65, 2.80]; cause below; not
  re-thresholded, and no P3 claim is made); N1 K2d faster (1.21 [1.18, 1.23]
  baseline / K2d), RSS ratio at most 1.002; N2 RSS ratio at most 1.026 at p = 50 (and 1.035 at
  p = 4, 100k), wall 2.00 [1.93, 2.08] faster; G3 glmstar no longer faster (built-in / glmstar
  1.00 [0.98, 1.03]); replay 22,022 keys: 22,021 agree, 1 explained, 0 decision flips, 0
  membership flips over 524,442 path calls, regenerate none.
Semantics: decision equivalence by replay (selection, final step, patience stop, path, derivative
  penalties, every active set in every path call, refusals, every row column), against
  tolerances derived from a 110-key stratified pilot on the reviewed head and capped by K2c's.
Library/native decision: NumPy/SciPy only (scipy.linalg.blas.dsyrk for the binary Gram); no new
  dependency. One deliberate refusal change: a negative row weight now raises ValueError in the
  solver's weight normalization, so at every penalty, 0 included, and in L1Logistic(0.0) too (main
  accepted it silently; NaN and inf were already refused through the total weight). Public
  estimators never reach it: the data layer refuses negative weights first.
Verdict per component: K2d READY, scoped to P1, P2, N1, N2 and the replay. P3 is REVISE and
  carries no claim; the derivative fit's measured 2.7x is descriptive only. The X106 lead is told.
Rollback / follow-up owner, trigger and next checkpoint: revert the K2d merge commit (the old
  solver is self-contained; tests/unit/_l1_reference.py holds a frozen copy). Owner of the
  post-merge P1 rerun: the implementing thread; trigger: the merge; checkpoint: "After merge"
  below. Follow-up for Eric (decision card after merge, plan G3): keep or drop
  l1_solver="glmstar", now that it is no faster.
```

## Stage-1 gate (before any pilot)

From `evidence/k2d-stage1/RESULTS.md`: path shares at 100k on the baseline (three runs) 0.361
(p = 4), 0.545 (p = 20) and 0.986 (derivative, `lambdas=None`); path ratio r of the port as it
ships 4.16 (p = 4) and 4.13 (p = 20) on the default lasso grid (with a `_kkt` recomputation it
would be 3.00 and 3.33). Projections 1.38 (P1, clears 1.32), 1.70 (P2, clears 1.54) and 3.99 (P3,
threshold `floor_0.05(3.99 / 1.10)` = 3.60). Every positive control fired on the port; 4,650
tests in the files that touch the L1 path passed unchanged, and the audit found no assertion
pinning old-solver output beyond a stated tolerance.

## Timing: P1 and P2 pass, P3 REVISE

Pilots (`pilot.log`, seeds 601 to 609) set 7 pairs for P1, P2 and N1; the declared pairs
(`accept.sh`, seeds 611 to 627) follow. Ratio is baseline / K2d, 95% t bounds.

| cell | case | pairs | ratio | bounds | limit | result |
| --- | --- | --- | --- | --- | --- | --- |
| P1 | `lasso_default` 100k | 7 | 1.316 | 1.304 to 1.329 | lower ≥ 1.20 | pass |
| P2 | `lasso_default:p=20` 100k | 7 | 1.640 | 1.595 to 1.686 | lower ≥ 1.40 | pass |
| P3 | `derivative_cv` 100k | 7 | 2.725 | 2.649 to 2.803 | lower ≥ 3.60 | **REVISE** (pilot 2.85) |
| N1 | `lasso_default` 10k | 7 | 1.205 | 1.183 to 1.226 | K2d / base upper ≤ 1.10 | pass (0.85) |
| N2 | `lasso_default:p=50` 100k | 7 | 2.003 | 1.929 to 2.080 | RSS only | descriptive wall |

**P3 is REVISE.** Its pilot (2.85, lower bound 2.61) was below the declared 3.60, which makes the
claim REVISE under X106 plan 2.2; the partial-gate rule covers stage-1 projections only. The 7
pairs declared in `accept.sh` ran anyway and are reported as measurements. The threshold is not
moved and no P3 claim is made; K2d's acceptance is scoped to P1, P2, N1, N2 and the replay.
**Cause.** The stage-1 projection used r from the default lasso grid. The derivative fit's
`cv_penalty` paths use a different grid, 101 penalties ending at 0 on about 53,000 training rows,
and its pair solves have two penalties. Timing each of its 18 path calls with both solvers in one
process (`p3_calls.py`, `p3_calls.log`) gives r = 3.10 overall (2.31 to 3.39 per call), and the
projection with that r is 3.01, close to the measured 2.73. Stage 1's `RESULTS.md` carries an
erratum, and the plan an amendment.

**Memory.** Incremental fit-stage RSS, K2d over baseline, per pair: at most 1.0023 at 10k (every
difference under 1 MiB), at most 1.035 at 100k (p = 4) and at most 1.026 at p = 50 (N2). At 100k
both arms show the same two modes about 75 MiB apart (2,803 and 2,881 MiB on the baseline), so the
signed differences are symmetric (−108 to +95 MiB at p = 4, −168 to +75 MiB at p = 50). All
within 1.05.

**G3** (`--arms cand,cand2 --case-b lasso_default:glmstar --same-head`, seed 621, five pairs):
built-in / glmstar 1.004 [0.982, 1.026], per pair 0.996, 0.987, 1.000, 1.003, 1.033. The median is
below 1.05, so the user guide no longer calls glmstar a faster path and states the measured ratio,
naming the one case timed (`docs/user-guide/methods-learners.md`, "The optional glmstar solver";
README). Whether to keep the
option goes to Eric after merge.

**Descriptive.** Three-arm lasso at 100k: 422.1 s against 147.6 s (2.9x). Lasso at 300k: 324.1 s
against 239.3 s (1.35x). Lasso at 1m: both arms stopped at the harness's 12 GiB memory guard
before the fit finished, so there is no ratio at 1m.

## Decision equivalence (replay): 22,021 agree, 1 explained

**Pilot** (110 keys, 11 strata, seed 20261120, on 11d1de649): 110 agree. Measured largest changes:
gradient 1.0e-14, probability 4.8e-14, CV risk 4.5e-13, estimate 3.2e-13, SE 4.6e-14. Declared
(10 times, floor 1e-12): delta_active 1e-12, delta_probability 1e-12, delta_risk 4.5e-12,
estimate 3.16e-12, SE 1e-12, every other column 1e-12; all under K2c's caps
(`pilot/tolerances.json`). Plan item 4 also names the stage-0 fixtures as a source; they were not
included (`"fixtures": false`), which can only make the tolerances tighter, so no outcome depends
on it.

**Replay set** (seed 20261121, `pilot/replay-sources.json`): 22,022 keys, the union of K2c's
near ties within the K2d delta (5,411), 50 random path keys per study (150), the first key of
each of the 29 path-reading cells, every K2c replay key (14,861), every learner-cell key (2,400)
and K2c's 30 pilot keys.

**Run** (runner thread, plans branch `claude/x106-k2d-replay-run` e32904fe, re-judged here):
baseline 4fca3008 and candidate 2455a6ab6 (solver blob c55ab2f2, the tolerances' blob), 4 cores
each, harness sha256 2db4b2df on both. 0 error lines on either arm, 0 solves outside the
wrapper. Over 524,442 measured path calls: 0 membership flips, 0 refusal mismatches, largest
probability change 8.1e-14, largest gradient change 1.8e-14, smallest baseline active-set margin
2.6e-10. CPU 27.5 h baseline, 37.6 h candidate (the in-call reference solve included).

| outcome | keys |
| --- | --- |
| agree | 22,021 |
| explained (tier two) | 1 |
| near tie, REVISE, refusal | 0 |

**The explained key.** `ctmle-derivative`, `double_robustness/both_wrong`, replicate 709: no
decision changed and no membership flipped; its estimate moved by 3.31e-12 against the
tolerance 3.16e-12 (the SE by 1.2e-13). Tier two (at most 1e-6 of the row's SE) holds about
7,800 times over, and the change is below K2c's estimate cap (1.1e-9). No recorded output
moved beyond rounding, so nothing is regenerated.

**For the X106 lead** (plan item 6): tier two is the replay's working estimate tolerance, and
the fold-flip reading of plan 2.4 is unused here because no key flipped a fold decision.

## glmstar mode on the new solver (plan item 7)

`l1_solver="glmstar"` re-solves with the built-in `_solve` and falls back to the built-in path,
both rewritten. K2c's glmstar mode reran on the K2d head (2455a6ab6) over 1,600 K2c replay keys:
the 1,550 whose glmstar arm polished or fell back, and 50 random (seed 20261122)
(`glmstar-run/`). Under K2c's rules and tolerances: no decision flip, no membership flip in
41,038 glmstar path calls, 0 fallbacks; 678 derivative keys REVISE on estimate or SE changes of
at most 7.6e-8 (2.6e-6 SE units) and 5.4e-9, the same pattern and size K2c explained (all 678 are
among its 1,451 such keys, with the same maxima, 7.6e-8 and 5.4e-9). These exceed K2d's own tier
two; they are accepted under K2c's acceptance of the glmstar option, not under K2d's rule. The technical reference restates its figures against the new
solver. `tests/unit/test_l1_glmstar.py` (polish counts and residual bounds) passes on the new
solver.

## Witnesses (fast suite)

`tests/unit/test_l1_solver.py`, 38 tests in about 15 s: the contract against a frozen copy of the
old solver on 11 fixtures (residual at most 1e-12, stored residual within 1e-13 of the
independent one, probabilities within 1e-10, membership, coefficients within 1e-8 on the
well-conditioned binary fixtures, refusal status); determinism; grid and `_mle` invariants; the
strong-rule fixture and its violator-step mutation; the quadratic stop rule with mutation
controls for the sign, zero-coordinate and free-coordinate checks; the line search, with the
rounding allowance pinned; the work guard (782 full-data passes against a bound of 978; the old
solver 19,004); a weights mutation, a residual-only mutation, and the negative-weight refusal.

## Implementation review remediation

| finding | fix |
| --- | --- |
| 1 (major) tier two passed a one-sided NaN, None or missing value | rewritten; four selftest cases |
| 2 same_refusal ignored a one-sided refusal or unmeasured call | required clean; two cases |
| 3 interval margin read columns no row has | `ci_lower`/`ci_upper` and their tolerances; two cases |
| 4 deltas from every key; uncapped columns; `_agree` ignored labels | agreeing keys only; every column capped; labels, column sets and exact columns compared; tolerance controls |
| 5 call-count check could not see a bypass | `_Problem` built outside the wrapper counted; one case |
| 6 no zero-coordinate witness | constructed system witness |
| 7 negative weight raised `LinAlgError` | `ValueError` for negative or non-finite weights |
| 8 warm rule after a shortcut | docstring states it |
| 9 rounding allowance unpinned | pinned with its reason |
| 10 no residual-only mutation | added |
| 11 docs said the objective never rises | states the 64-ulp allowance |

Confirmation nits (column only on the candidate; `inference_estimate` tier two only on the identity
scale; a long docs line) were fixed too; the judge self-test has 33 cases. The first `project` run
also found a harness bug (every call flagged as a refusal mismatch), fixed before the pilot.

## Handoff checks

- Every fast test file touching the L1 path, plus the summary tests: 4,650 passed at ea297069f
  (`evidence/k2d-stage1/audit.log`) and 4,656 passed on the final head 14043037e (the six new
  witnesses; `evidence/k2d-accept/final-tests.log`).
- Survival C-TMLE (asked by the X106 lead): J2's `survival_ctmle` cell (J2g `bitcells.py`,
  n = 10,000) on 4fca3008 and on 14043037e (`survival_check.py`, `survival_check.log`): all 12
  estimates bitwise equal in psi, and their influence curves bitwise equal (SurvivalCTMLE reports
  no SE, so the curve's scale stands in). Its greedy selection reads no L1 path.
- Documentation tests (`pytest tests/unit/test_documentation*.py -k "not slow"`): 5,664 passed at
  5cc39cc3 (no log kept). `python -m tests.prose`: 0 undecided on the final head. `nox -s docs` at
  5cc39cc3: success (`evidence/k2d-accept/docs-build.log`).
- `ruff check .`, `ruff format --check .` clean on the final head; mypy clean on the solver module.
- CI on PR #737: the glmstar job first failed on `test_exact_starts_are_kept_and_moved_starts_are_polished`
  (two coefficients 1 ulp apart). Its injected starts were cold per-penalty solves, while the path
  solves warm from the previous penalty (the strong rule reads it); on CI's BLAS the two chains
  round differently. The adapter now passes the previous penalty, and a check showed every
  `_newton` call of the adapter receives the same penalty, previous penalty and start bits as the
  path's (0e760d05e). Not reproducible on the 4-core container before or after.

## Acceptance review remediation

| finding | fix |
| --- | --- |
| 1 (major) P3 handled under the partial-gate rule | P3 REVISE under plan 2.2, scope and verdict narrowed, plan amendment, stage-1 erratum, lead told |
| 2 four figures beyond the evidence | corrected (7,800x; 2.31 to 3.39; RSS ranges per cell; 1m sentence) |
| 3 glmstar "no faster" stated generally | README and user guide name the one case timed |
| 4 negative-weight refusal scope | stated in the procedure block |
| 5 fixtures left out of the tolerances | stated |
| 6 handoff counts without logs | commands, heads and logs named; path tests rerun on the final head |
| 7 glmstar-run REVISE keys under K2d's tier two | stated as accepted under K2c's acceptance |

## After merge

cleverly-tmle #737 merged on green CI (29 of 29 checks) at d72c5d46, 2026-11-20 18:41Z. Post-merge
P1 on main d72c5d46 against 4fca3008 (`evidence/k2d-accept/postmerge.log`, seed 631, 7 pairs):
1.319 [1.274, 1.366], isolation held, lower bound above 1.20. The survival C-TMLE check asked by
the X106 lead is above (bitwise equal). Open for Eric: keep or drop `l1_solver="glmstar"` (G3).
