# X106 part K8 design review

Stage: **plan review** (procedure "Review the plan before implementation"). Reviewed:
`rows/X106/K8/comparison-plan.md` rev 1. Binding context: `rows/X106/plan.md` rev 3 sections 2
and 3.11 (not reopened here) and `external-review/scaling-assessment-2026-11-14/review-procedure.md`.
Code: cleverly-tmle main `b2cc2573`. The branch `claude/x106-part-k8` (`af94f118`) was read only
to check whether the findings below hold for the code already written. Reviewer: Opus design
review, 2026-11-15.

A plan-review READY permits implementing the reviewed proposal. It accepts no optimization claim.

## Verdicts

| component | verdict | gating findings |
| --- | --- | --- |
| K8a log likelihood alone in the step-halving trials | REVISE | 2, 3, 4, 5 |
| K8b information in column blocks | REVISE | 1, 4, 5 |

The central claim holds: blocking is bitwise on every case checked (below), and so is K8a's
trial value. The REVISE verdicts concern what the witnesses can detect, one false clause in the
contract, and the per-component judgment, not the arithmetic.

Counts: **blocker 1, major 4, minor 7, nit 1.** One observation about a baseline defect outside
K8's scope comes after the findings and is not counted.

## How the checks were made

Small checks only. They ran on this container (4 vCPU, Python 3.13.14, NumPy 2.5.4, SciPy
1.18.1), not on the assessment's machine class, so the numbers are diagnostic and count toward
no pilot. Thread variables were set to 1. Scratch directory `/tmp/claude-0/k8-dr` was deleted
afterwards.

- **K8b bitwise, kernel.** A blocked `_loglik_parts` exactly as the plan writes it was compared
  with the baseline function by `tobytes()` on `(loglik, grad, info)`. The grid was q in {1, 2,
  3, 4, 5, 7, 10, 19, 20, 39}, n in {7, 60, 1,000, 20,000}, 3 seeds, and 3 data shapes
  (continuous times, times rounded to 0.1, two NaN event times). Block sizes were 1, 2, 3, q-1,
  q and q+5. That is 1,908 cases with 0 mismatches. Larger cases also matched: n = 200k with
  q = 2 (b = 1, M = 132,562) and q = 3 with ties (b = 1, 2), and n = 100k with q = 39 (b = 1, 2,
  7, M = 66,179). The axis-0 reduction is the same sequential row-by-row accumulation for
  `(M, b, q)` and `(M, q, q)`, with no pairwise summation on that axis. `cumsum` is sequential.
  Slicing `zs[:, jb, None]` changes no product.
- **Both triangles.** The baseline information is not bitwise symmetric on 15 of 15 fixtures
  (q in {5, 19, 39}). The plan is right to keep the full matrix and not mirror one triangle.
- **K8b and K8a, whole fit.** `CoxHazard("interaction").fit` at 100k, p = 20, the plan's fixture
  and seed (61% events). A candidate built by monkeypatching (blocked parts at the plan's 64 MiB
  rule, b = 2; trials computing the log likelihood alone) gave `coef_`, `intercept_shift_` and
  `baseline_jumps_` byte-identical to the baseline. Calls: 5 Newton, 4 trials, matching the
  plan's 9. Single unpaired runs: baseline 35.3 s, candidate 18.2 s (ratio 1.94). Fit
  `tracemalloc` peak: 3,594 MiB baseline, 346 MiB candidate.
- **Per-call cost against block size** (one `_loglik_parts` call, 100k, q = 39). Baseline 4.03 s
  and 3,534 MiB. Blocked b = 1 (30 MiB blocks): 3.16 s and 181 MiB. b = 2 (60 MiB, what 64 MiB
  gives): 4.07 s and 290 MiB. b = 7: 3.88 s.
- **Warnings.** On a separated fixture (failure order monotone in one covariate) the baseline
  emits `invalid value encountered in divide` at `cox.py:108` and `:112` and `divide by zero
  encountered in log` at `:109`, all from a halving trial.
- **Halving path.** Calls were instrumented by caller line. The branch's own `_separated()`
  fixture and three seeds of a similar one reject **no** trial. 24 normal-covariate fixtures with
  strong effects also reject none. A Cauchy covariate fixture rejected 1 to 2 trials on 2 of 6
  seeds and converged.
- **`lstsq`.** A spy on `np.linalg.lstsq` confirmed that a duplicated covariate column reaches
  the fallback, with 1 to 4 calls per fit over 8 fixtures (main and interaction).
- **Buffer reuse.** This is the check behind finding 1. The reference information was computed
  first and kept only as `tobytes()`, then a blocked variant one row short per block was run with
  `np.empty`. The mutation went undetected on 15 of 20 fixtures.
- Study registry, C1's `survival/_memory.py` model and its tests, and X6 PR A's diff
  (`origin/claude/x6-part-a` against `b2cc2573`) were read.

## Findings

### 1. Blocker (K8b). `np.empty` lets the block witness pass with a skipped row

The plan's block (`info[jb] = ...` for each `jb`) fills a `(q, q)` matrix that the branch
allocates with `np.empty`. NumPy's allocator often hands that call the buffer just freed by an
equal-sized array. In the witness, that is the reference function's information, freed once
the test has kept its `tobytes()`. A block loop that skips a row, which is the off-by-one the
plan's mutation control describes, then leaves the *correct* reference bytes in the unwritten
row. In the check above, this happened on 15 of 20 fixtures (q in {3, 5, 7, 12}, b = 3). The
bitwise block witness can therefore pass for the wrong reason, and the plan's mutation control
can fail at random, depending on test order.

Fix:
- Allocate the information as `np.full((q, q), np.nan)`. The cost is negligible, and an
  unwritten entry is then NaN and never bitwise equal.
- State in the plan that the mutation control runs the reference *first*, keeping only its
  bytes, so it fails under the poisoned allocation and would have passed under `np.empty`.
- Alternatively, or in addition, run the candidate before the reference in every block witness.

### 2. Major (K8a). "Warnings ... byte-identical" is false

The components section claims byte-identical warnings. A halving trial at a monotone-likelihood
boundary computes `s1/s0` and `s2/s0` with `s0 = 0` in the baseline and emits two `invalid value
encountered in divide` RuntimeWarnings (`cox.py:108, 112`). K8a's `_loglik` never forms them.
The `ConvergenceWarning` is unchanged. The project's pytest configuration has
`filterwarnings = ["error::RuntimeWarning"]` (`pyproject.toml:122-125`). Under it, both arms
raise on such a trial, but with different messages: baseline `invalid value encountered in
divide` from `:108`, candidate `divide by zero encountered in log`. As written, the plan's
boundary witness ("same warning text") cannot run under the project configuration. The branch
already filters RuntimeWarnings out of its comparison (`test_cox_blocks.py:139-145`), which
contradicts the plan.

Fix: restate the contract. cleverly's own warnings (category and text) are identical. NumPy
floating-point RuntimeWarnings from the discarded trial products are a subset of the baseline's
and can only be fewer. Under `-W error::RuntimeWarning` both arms raise at the same trial, with
a different message. Make the witness assert exactly that: equal non-RuntimeWarning lists, the
candidate's RuntimeWarnings a subset, and at least one RuntimeWarning dropped on the boundary
fixture, so the subset test is not vacuous. Plan 2.1 lists no RuntimeWarning among the bitwise
outputs, so this is a correction of the claim, not a mode change.

### 3. Major (K8a). No fixture reaches step halving on real arithmetic, and an existing test must change

The plan says the separated-covariate fixture gives "halving exhausted" and that it "reaches the
halving loop". On the baseline it does neither. Every Newton step makes at least one trial, so
"reaches the loop" is true of every fixture and tests nothing. On the separated fixtures checked,
including the branch's `_separated()`, no trial is ever rejected. The fit leaves the loop when
`_loglik_parts` returns `+inf`: `log(s0) = -inf` at an underflowed risk set makes the log
likelihood `+inf`, so `value >= target - 1e-12` accepts it. The next Newton call then breaks on
non-finite information (`cox.py:191-193`). The `ConvergenceWarning` text is the same on all three
exits (exhaustion, non-finite break, 100 steps), so asserting it does not show which exit ran.
The branch's `test_the_hard_cases_reach_the_paths_they_name` asserts only that warning and
`not converged_`. Neither `step = step / 2` (`:216`) nor the not-accepted break (`:217-220`) runs
on real arithmetic in any fixture the plan names.

The plan also omits that `test_a_newton_step_that_fails_every_halving_is_not_taken`
(`tests/unit/test_continuous_survival.py:416-436`) patches `cox._loglik_parts`. Under K8a the
trials no longer call that function, so the test fails. The branch rewrote it to patch `_loglik`
(`af94f118`). That rewrite is the only exhaustion test, and it replaces the trial arithmetic.

Fix:
- Add a fixture with at least one rejected trial on real arithmetic. A heavy-tailed covariate
  works: in the check above, a Cauchy covariate with a clipped linear predictor rejected 1 to 2
  trials and converged. Assert, with a spy on the trial function, that at least one trial was
  rejected (two consecutive trial calls), then compare bitwise with the frozen reference.
- Keep the boundary fixture, but name its real exit ("`+inf` trial accepted, then non-finite
  information") and assert that path with a spy.
- Record the edit to the existing exhaustion test in the plan, as a test change that the review
  checks.
- Add the direct witness that matters for K8a: `_loglik(beta) == _loglik_parts(beta)[0]`
  bitwise on a beta grid that includes the `+inf` boundary point and a NaN-time fixture. The fit
  only consumes the trial value through a `>=` test, so a last-bit drift would rarely show in the
  fit's output.

### 4. Major (K8a, K8b). The two components share one time verdict, and K8b's wall bound is not gated

The procedure records a verdict per component. Plan 2.2 requires a memory-focused component to
bound its added wall time (default at most 1.15 at 100k). The plan judges the two together on
one time cell and reports their shares "descriptively from one profiled run per arm". K8a's
gain (about 9/5) can then hide a K8b slowdown of up to about 20% while the combined lower bound
still clears 1.5, and K8b's wall bound is never tested. The stated reason, "K8a alone cannot be
timed without K8b's memory effect", does not hold. An intermediate commit carrying only K8a is a
valid third arm under the 2.2 isolation rule, and its sentinel is `fit.__code__.co_code` alone.
The check above also shows the bound is not academic. At 64 MiB (b = 2) a call costs about the
same as the baseline (4.07 s against 4.03 s), while b = 1 costs 3.16 s.

Fix: build the branch as two commits and use three arms. Run baseline against K8a-only for K8a's
acceptance (lower bound at least 1.5 at 100k, p = 20 interaction). Run K8a-only against K8a+K8b
for K8b's wall nonregression (upper bound at most 1.15, 0.05 s floor) beside K8b's memory cell.
Size each by its own pilot. Alternatively, keep two arms and gate K8b's wall time with a paired
`_loglik_parts` call timing at 100k, q = 39 (upper bound at most 1.15), declared as a kernel
check next to the public-call cell.

### 5. Major (K8a, K8b). The `ContinuousSurvivalTMLE` witness is frozen to hard-coded floats

The last witness compares estimates and SEs with "values frozen from the baseline at `b2cc2573`
(recorded in the test)" for identity. That fit also runs the propensity learners (logistic, lasso
grid) and BLAS products, whose last bits change with scikit-learn, SciPy and BLAS versions.
CLAUDE.md requires tests to tolerate library rounding changes, because versions float. The
witness would turn red on an unrelated upgrade, and the natural fix at that point would be to
re-freeze, which removes the check. The branch implements it this way (`FROZEN_SURVIVAL`,
`test_cox_blocks.py:283-318`).

Fix: compute the reference in the same process. Run the same small `ContinuousSurvivalTMLE` fit
twice, once with `cox._loglik_parts` and `cox._loglik` monkeypatched to the in-test frozen
baseline function (whose value at a trial is `[0]`), once as shipped. Assert bitwise equality of
estimates, SEs, `HazardSelection.losses` and the selected names. This is version-robust and
still bitwise. If a frozen record is wanted as well, compare it with a tolerance, as
testing-strategy.md "tolerances" sets.

### 6. Minor (K8a). `partial_log_likelihood` is not in the plan

`partial_log_likelihood` (`cox.py:275-297`) also reads only `[0]` of `_loglik_parts`, and
`select_hazard` calls it twice per fold per library member. The branch routes it to `_loglik`.
That is the same idea and bitwise, but the plan neither declares nor witnesses it. On the
`ContinuousSurvivalTMLE` path it is a material share of the `s2` work: with 5 folds, about 10 of
roughly 55 calls per member.

Fix: add it to K8a's change list, and cover it with the in-process `losses` comparison of
finding 5.

### 7. Minor (K8b). The expected numbers come from a different block size, and the 64 MiB choice is not justified

The expectation "under 300 MiB" and "time no worse (3.27 s against 3.88 s)" are prototype
figures at 32 MiB blocks (b = 1 at 100k). The plan picks 64 MiB (b = 2). At b = 2, the check
above measured a fit peak of 346 MiB and a per-call time equal to the baseline's. The plan also
says each block temporary is "at most about 64 MiB" but not how many coexist. The product, its
reversed `cumsum` and the concatenated copy are live together in `_tail`, followed by the gather
and about three `(M, b, q)` expression temporaries. The call's peak is therefore about 4.5 times
the block budget plus the `(n, q)` arrays: 290 MiB at b = 2 and 181 MiB at b = 1. The 1/5 memory
threshold still passes either way (346 against a limit of 719 MiB).

Fix: either choose 32 MiB, which is faster and smaller on this check, or justify 64 MiB. Restate
the expectation at the chosen budget. Write the peak model (about 4.5 blocks plus about 4 times
`8nq`), which also serves finding 9.

### 8. Minor (K8b). The memory metric departs from plan 2.2 without the procedure's companions

The primary memory metric is the `tracemalloc` peak. Plan 2.2 speaks of a peak-RSS reduction,
and the procedure requires whole-process high-water RSS and labelled stage RSS. `tracemalloc`
as primary is defensible, since it is deterministic, but the plan neither says so as a
deviation nor reports RSS beside it. It also does not state that the `tracemalloc` runs are
separate from the timed runs (part A design review, finding 1).

Fix: state the reason, report whole-process peak RSS and incremental `fit`-stage RSS from the
timed pairs beside it, and state that `tracemalloc` runs are never timed.

### 9. Minor (overlap, C1). The C1 reasoning is incomplete, and C1's model omits the Cox fit

"K8 can only lower a measured nuisance-phase peak, so `test_continuous_survival_memory.py` keeps
passing" ignores that file's tightness test (`predicted <= 1.10 * peak`), which a lower peak can
break. The test keeps passing for another reason. Its fixtures have one covariate (q <= 3 at
N = 1,500), so the Cox temporaries are a few hundred kB, far below the `(2, J, n, M)` arrays, and
b >= q means K8b runs the single-block path there. A further point concerns C1 itself. The
nuisance phase of `peak_bytes` (`_memory.py:152-198`) has no Cox fit term beyond `FIXED` (4 MiB,
"a learner's fit"). With coarse time grids (small M), a default-library fit at many covariates
therefore holds far more than predicted: the baseline's `n q^2` temporaries were 3.6 GiB at
100k, q = 39. After K8 this falls to about 4.5 blocks plus a few `8nq` arrays, but it is still
uncounted.

Fix: restate the reason for C1's tests. Send the C1 thread the post-K8 Cox peak model (finding
7) as a candidate nuisance-phase term, rather than only telling it when K8 merges.

### 10. Minor (K8b). No nonregression cell runs more than one block

At 100k with p = 4 main (q = 4) and at 10k with p = 4, the 64 MiB rule gives b >= q, so the
nonregression and small-data cells run the single-block path, which is the baseline's
arithmetic. Only the acceptance cell exercises the loop. Finding 4's K8b wall bound covers the
loop at 100k. No declared cell covers a small n with several blocks, for example 10k with p = 20
interaction (b = 21, 2 blocks).

Fix: add that cell as a small-data control for K8b under the 2.2 limits, or state why the loop's
overhead cannot matter there (2 iterations).

### 11. Minor (all). The public workflow and the post-merge check are not named

The profile and cells measure `CoxHazard.fit`, which is public. The plan's motivation is the
`ContinuousSurvivalTMLE` default library, "so the cost multiplies". At 100k with continuous
times, though, C1's guard refuses that fit on the `(2, J, n, M)` arrays long before Cox matters.
K8 changes the estimator's workflow only where M is small (coarse times, early targets) or n is
moderate. Plan 2.5 requires the part to rerun "its 100k public workflow once on main". The plan
does not say which workflow that is.

Fix: name `CoxHazard("interaction").fit` at 100k, p = 20 as the post-merge check. State the
`ContinuousSurvivalTMLE` regime where K8 matters, and optionally add one descriptive estimator
cell there (for example 100k with times rounded so that C1 admits the fit).

### 12. Minor (process). The implementation preceded the plan review

`af94f118` on `claude/x106-part-k8` already implements both components and the witnesses, before
any plan-review verdict. The procedure puts the design review before implementation. Nothing in
it is unsafe, but the plan must catch up with the code before any pilot: `partial_log_likelihood`
(finding 6), the rewritten existing test (finding 3) and the warning filter (finding 2).

Fix: revise the plan to describe what the branch does, and change the branch for findings 1, 3,
4 and 5. No pilot or acceptance run starts until a second review returns READY.

### 13. Nit. Source locators have drifted

At `b2cc2573`, `_loglik_parts` is `cox.py:96-114` (not 96-117), the halving trial is `:212` (not
`:213`) and the `lstsq` fallback is `:200` (not `:203`).

## Checks with no finding

- **K8b bitwise claim.** It holds on the full grid, on large n, with ties and NaN times, and at
  every block size including b = 1, non-divisors and b >= q. Product order, sequential `cumsum`
  and axis-0 sum order are as the plan states.
- **K8a bitwise claim** (values). `_loglik` and `_loglik_parts[0]` share every expression. The
  whole fit was byte-identical on the 100k cell.
- **Keeping both triangles.** This is necessary, as the asymmetry check shows. The `lstsq`
  fixture reaches the fallback. The block witness compares the full matrix, which would also
  catch mirroring, given the asymmetry (adding an assertion that the fixture's information is
  not bitwise symmetric costs nothing and keeps that true).
- **Thresholds and pair rules.** Time at least 1.5, against about 1.9 observed. Memory at most
  1/5, against about 1/10.4 observed. Nonregression and small-data limits follow plan 2.2. Pilot
  pairs set n and do not count, with REVISE above 30.
- **Budgets.** 300 s at 100k for p = 20 interaction against 35 s for the baseline. 600 s at 1m
  against about 200 s projected for the candidate (10 times the 18 s fit). The 12 GiB guard sits
  on a 16 GiB machine.
- **Capacity and censoring.** The baseline at 1m (about 36 GiB) is declared memory-guarded, a
  censored observation and not a ratio, as the procedure requires. The 300k baseline (about
  10.8 GiB traced) may also hit the guard, which is declared. The candidate at 1m is about
  2.5 GiB by the peak model.
- **Study impact.** The only registered studies that fit `CoxHazard` through
  `ContinuousSurvivalTMLE` are `continuous-survival` and `continuous-survival-functionals`
  (`tests/studies/evidence/registry.py:748-749`, both on `cox.default_library()`). Both run with
  warnings ignored (`continuous_survival.py:322-323`, `continuous_survival_functionals.py:243-244`),
  so finding 2 cannot move them. Under plan 2.4's first bullet, a bitwise fit moves no study.
  X6 PR A's diff touches `_targeting.py`, `engine.py` and `result.py`, not `cox.py`.
- **GEMM alternative.** The identity is correct (`c_i` cumulates `d_k / s0_k` over the event
  times with `t_k <= T_i`). Rejecting it is justified, since it reorders sums and would require
  the plan 2.4 replay for both studies, while the bitwise route meets the memory goal. Recording
  it as the next step, triggered if the 1m candidate time remains material, is enough. No new
  dependency is proposed.
- **Fixtures, seeds, isolation, sentinels, rollback, owners.** These are present and follow part
  A's harness.

## Observation outside K8's scope (not counted)

The baseline accepts a `+inf` trial log likelihood. The comment at `cox.py:213` ("False for a
non-finite value") is wrong for `+inf`, and the comment at `:218-219` ("stay at the last finite
fit") does not describe what happens on separated data. The coefficients move to a point where a
risk set's weights underflow (coefficients near 160 to 240 on the fixtures above), and the fit
then stops on non-finite information. The `ConvergenceWarning` still fires, and `select_hazard`
excludes non-finite losses. A one-member library or a direct `CoxHazard` fit, however, returns
those coefficients and the baseline built from them. K8 must preserve this, being bitwise. Fixing
it changes results, so it needs its own row or fix, routed by the X106 owner (it touches X6's
estimator). It is also why finding 3's fixtures never exhaust the halving loop.

## Review 2

Stage: **plan review, round 2**. Reviewed: `rows/X106/K8/comparison-plan.md` rev 2 and branch
`claude/x106-part-k8` at `2f919cff` (K8a) and `d05ae0a2` (K8b), worktree `/tmp/claude-0/wtk/k8`.
Reviewer: Opus design review, 2026-11-15.

### Verdicts, round 2

| component | verdict | gating findings |
| --- | --- | --- |
| K8a log likelihood alone in the step-halving trials | REVISE | R2-1 (one table row; no code change) |
| K8b information in column blocks | READY (fix R2-2 to R2-5 when cheap, before the pilot) | none |

Counts: **blocker 0, major 1, minor 4, nit 1.**

### How the checks were made, round 2

- The branch's `tests/unit/test_cox_blocks.py` and the touched tests in
  `test_continuous_survival.py` were run with `PYTHONPATH` set to the worktree's `src`
  (`cleverly.__file__` confirmed under the worktree): 22 passed.
- **Skipped-row mutation, rerun.** A copy of the branch's `_loglik_parts` was made with each block
  one row short. It ran against the in-test reference on 15 fixtures (q = 5, 7, 11; b = 3), in both
  orders:

  | allocation | reference first | candidate first |
  | --- | ---: | ---: |
  | `np.full((q, q), nan)` (branch) | caught 15/15 | caught 15/15 |
  | `np.empty((q, q))` (rev 1) | caught 0/15 | caught 15/15 |

  The branch's NaN allocation closes finding 1.
- **Call sequences** were recorded by spies on `_loglik_parts` (N) and `_loglik` (t). The Cauchy
  fixture `_heavy_tailed()` gives `NtttNtNtNtNtN`: two trials rejected on real arithmetic, then
  convergence, so the halving branch runs. The boundary fixture `_separated()` gives
  `NtNtNtNtNtNtNtNtNtN`. No trial is rejected there; the fit leaves on the accepted `+inf` trial and
  the non-finite information that follows.
- **Warnings on the boundary fixture:** 6 RuntimeWarnings from the reference run and 4 from the
  candidate. The package's own warnings were identical.

### Review 1 findings, status

| finding | status |
| --- | --- |
| 1 `np.empty` masks a skipped row | resolved (NaN allocation; rerun above). R2-4 is the remaining test gap |
| 2 warnings claim | resolved in the plan and the test. Non-vacuity is R2-3 |
| 3 halving and boundary paths, existing test | resolved for halving (Cauchy fixture and trials-over-steps assertion) and for the existing test. The boundary comments are R2-2 |
| 4 per-component time verdict | resolved for K8b (three arms, 1.15 bound and memory against the K8a arm). Still open for K8a (R2-1) |
| 5 frozen floats | resolved (in-process reference, which also patches `_loglik`, so the selection loss runs on the reference). Losses are R2-5 |
| 6 `partial_log_likelihood` | resolved |
| 7 block size and peak model | resolved (32 MiB; about 4.5 blocks plus about four `8nq`; about 240 MiB expected, consistent with review 1's 181 MiB per call at b = 1 plus the fit's arrays) |
| 8 memory metric | resolved |
| 9 C1 | resolved |
| 10 several-block small-data cell | resolved (10k, p = 20 interaction: b = 10, 4 blocks, checked) |
| 11 public workflow, post-merge check | resolved |
| 12 process | resolved (plan describes the branch; no pilot before READY) |
| 13 locators | mostly resolved; see R2-6 |

### R2-1. Major (K8a). K8a's time cell is descriptive, so K8a still has no acceptance of its own

Rev 2 has three arms but uses them only for K8b. The baseline-against-K8a cell is "descriptive
(K8a's share)". The single acceptance (at least 1.5) compares the baseline with the candidate,
which includes K8b. At 32 MiB, K8b's per-call time is itself faster (3.16 s against 4.03 s at
100k, q = 39, about 1.27). The combined cell could therefore clear 1.5 with K8a contributing only
about 1.2. The procedure records a verdict per component, and K8a's only claim is time.

Fix: make the baseline-against-K8a cell an acceptance cell under plan 2.2. Use the lower 95% bound
of baseline over K8a, with a threshold fixed now: 1.5 fits the expected 9/5 call ratio, or state a
lower minimum useful size with its reason. Size it by its own pilot. Keep the combined cell as the
part's headline acceptance or make it descriptive, and say which.

### R2-2. Minor (K8a). The boundary fixture's comments still claim halving exhaustion

`_separated()` says "step halving cannot keep the likelihood finite". The path test says "The
boundary fixture must exhaust the halving loop". Neither is true, as the call sequence above
shows. The path test asserts only `not converged_` and the warning, which three different exits
share. The plan's rev 2 wording is accurate ("drives the fit to the monotone-likelihood
boundary"). The tests are not.

Fix: correct both comments to the real exit. Either assert it (the spy sequence ends with a trial
followed by one Newton call and no rejected trial, and the last trial value is `+inf`) or drop the
claim.

### R2-3. Minor (K8a). The warnings-subset assertion can pass vacuously

`set(fitted_warnings) <= set(reference_warnings)` holds even if neither run emits a RuntimeWarning.
Review 1's fix also asked for "at least one RuntimeWarning dropped on the boundary fixture". It
does drop: 6 against 4.

Fix: on the boundary case, assert that the candidate's RuntimeWarning count is lower than the
reference's. Compare lists rather than sets if counts matter.

### R2-4. Minor (K8b). Only test order catches a skipped row if the NaN allocation regresses

The in-suite mutation control uses a test-local construction with `np.zeros`. It shows that the
byte comparison sees an unset row. It does not exercise the production allocation, and reverting
`np.full` to `np.empty` fails no test. Such a revert combined with a skipped row would still be
caught, but only because `test_no_block_size_changes_a_byte` computes the candidate before the
reference (table above: 15/15 candidate first, 0/15 reference first). That ordering is load-bearing
and unstated.

Fix: comment the ordering in `test_no_block_size_changes_a_byte`. Alternatively, make the
mutation control run a skipped-row copy of the production function (`inspect.getsource`, one
`slice` edit) with the reference computed first. It must fail, which pins the NaN allocation.

### R2-5. Minor (K8a). The selection losses are not compared

The `ContinuousSurvivalTMLE` witness compares `psi` and SE bytes. A last-bit drift in
`partial_log_likelihood` that flips no selection would not show in them. Review 1's fix named
`HazardSelection.losses` and the selected names. Rev 2's witness bullet dropped them.

Fix: add one direct check, `select_hazard(default_library(), X, time, event, folds).losses` bytes
and `chosen`, under the reference patch against the shipped code, on the module's `_sample()`.

### R2-6. Nit. Arm count and two locators

"Arms (4)" lists three. The profile calls the halving trials `:213` in one sentence and `:212` in
the next. The trial is `:212`, and the "False for a non-finite value" comment that "Found outside
K8" cites is `:213`.

### Checks with no finding, round 2

The branch's code matches the plan's K8a and K8b descriptions. The 32 MiB block count at 10k,
p = 20 interaction is b = 10 (4 blocks). The sentinels distinguish all three arms pairwise as
stated. The plan's thresholds, budgets and capacity handling are unchanged from round 1 and still
hold. K8b's memory cell against the K8a arm measures K8b alone, since the trials never set the
peak. The study-impact and overlap sections are correct.

### Response to review 2 (implementer)

All six findings adopted in plan rev 3 and branch commit `ea6aaa2e` (tests only, no source change):
R2-1 makes baseline vs K8a an acceptance cell (lower bound at least 1.5, own pilot); R2-2 corrects the
boundary comments; R2-3 asserts the boundary RuntimeWarning count drops; R2-4 adds a mutated copy of
the production function that must leave NaN rows; R2-5 adds a direct `select_hazard` losses and
choice check; R2-6 fixes the arm count and the line reference. 64 Cox and continuous-survival tests
pass from the K8 worktree.

## Review 3

Stage: **plan review, round 3** (confirmation). Reviewed: `comparison-plan.md` rev 3, the
"Response to review 2" section, and branch commit `ea6aaa2e`, whose diff from `d05ae0a2` touches
`tests/unit/test_cox_blocks.py` only. All 21 tests in `test_cox_blocks.py` pass with `PYTHONPATH`
set to the K8 worktree's `src`.

| finding | status |
| --- | --- |
| R2-1 K8a acceptance | closed. Baseline against K8a is an acceptance cell (lower bound at least 1.5, own pilot). The combined cell stays an acceptance cell too |
| R2-2 boundary comments | closed. Both comments now describe the real exit (`+inf` step accepted, then non-finite Newton step), and the path test claims only what it asserts |
| R2-3 vacuous subset | closed. The boundary case asserts the warning count drops |
| R2-4 NaN allocation unpinned | closed. `test_an_unset_information_row_is_nan` runs a mutated copy of the production function after the reference and asserts NaN rows, so a return to `np.empty` fails it. The candidate-first ordering is commented |
| R2-5 selection losses | closed. `test_the_hazard_selection_is_unchanged` compares loss bytes, index and name against the reference |
| R2-6 arm count, locators | closed, except one leftover: "Found outside K8" still cites the "False for a non-finite value" comment at `cox.py:212`, but it is `:213`. Nit; fix in passing |

### Verdicts, round 3

| component | verdict |
| --- | --- |
| K8a log likelihood alone in the step-halving trials | READY |
| K8b information in column blocks | READY |

A plan-review READY permits the pilot and acceptance runs under rev 3's cells. It accepts no
optimization claim.
