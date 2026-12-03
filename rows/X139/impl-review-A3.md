# X139 PR A: implementation review A3 (b093ba00 + b2072995, 713f99fa)

Verdict: FIXES NEEDED (1 major, 4 minor, 3 nits)

Scope: `CoxHazard.fit`'s whole-step rule now applies with and without entry (b093ba00, ruff
b2072995), and the nuisance phase dispatches as one batch through `for_blocks(..., batch=)`
(713f99fa). Each commit was read against its parent. Read-only. Targeted tests run:
`test_cox_blocks.py` and `test_cox_entry.py` in full (115 passed); in
`test_continuous_survival_blocks.py`, `-k "job_order or for_blocks or block_order or
error_under_threads or user_learner_is_never or thread_limit"` (8 passed);
`test_continuous_survival_memory.py` in full (40 passed). I also ran `mypy src/cleverly/survival/_chunked.py`, and
experiments in a scratchpad (described under each finding).

## Soundness of the whole-step rule without entry (no finding)

What I checked, so the next reader does not have to repeat it:

- **It cannot accept a step that loses more than rounding.** The log partial likelihood is
  concave, and so is the penalized one, so `info + penalty I` is positive semidefinite. The
  Cholesky or least-squares step therefore gives `gain = 0.5 grad' info^+ grad >= 0`. For a step
  of at most `1e-6 (1 + max|beta|)` on the standardized scale, the true change is `gain` plus a
  cubic term. That term is smaller than the quadratic one by a factor of about `|s| max|Zs|`,
  which is at most about `1e-3` even for a rare binary column at `n = 1e6`. So an accepted step
  raises the likelihood or leaves it unchanged, to within rounding. Concavity also means that a
  Newton step with a tiny gain only happens near the maximum.
- **It cannot hide a separating direction.** Along a separating direction the score and the
  information both decay like `exp(-gap beta)`, so the gain goes to zero. The Newton step,
  however, stays at about `1/gap`. To pass `small`, the gap would have to be at least
  `1e6 / (1 + max|beta|)`. Under `_SPREAD_MAX` that needs a standardized covariate range near
  `1e6`, which takes about `n = 1e12` rows. Even an accepted step there would point in the
  ascent direction that halving accepts anyway. The coxph test on the final step decides
  `boundary`, and the rule leaves it alone. Experiment: a covariate that orders 3,000 event
  times gives the same 20 iterations, the same coefficients and the same monotone-likelihood
  warning with the rule on and off.
- **Penalty and resolved range.** `gain` and `target` both use the penalized quantities. The
  finiteness probe reads the unpenalized `_loglik`, which is fine because the penalty is
  finite. The trial is checked against `_SPREAD_MAX` before it is evaluated. Experiment: at
  `n = 20,000` with 3 covariates and penalties 0, 1 and 100, the rule on and off give the same
  iterations and coefficients.
- **Accuracy (the claim in the commit).** On the new test's data (1,004 events), the rule
  converges in 4 iterations. An extended-precision reference (`np.longdouble` Newton on the exact
  score) puts that coefficient within 2.2e-15 relative of the maximum. With the rule off, the
  fit runs to the cap and stops 1.5e-8 relative short. With the rule off and the per-event
  backstop on, it still warns. So the stall is real at the shipped defaults, not only with
  the backstop switched off.
- **The edited `test_a_large_fit_at_its_maximum_is_converged`.** At the defaults the same data
  (6,337 events) converge in 5 iterations, to within 2.4e-11 relative of the rule-off fit. The
  docstring's "the rule now ends such fits first" is therefore true. Switching the rule off
  keeps a genuine witness for the per-event backstop. This is not gaming.

## Findings

1. **major: `src/cleverly/survival/_chunked.py:85,133-148`: mypy fails, and the CI `lint` job
   will be red.**
   - **Cause.** The new keyword-only parameter `batch: int | None` has the same name as the loop
     variable `batch = map_parallel(...)` at line 135. Running
     `mypy src/cleverly/survival/_chunked.py` reports 9 errors: `Incompatible types in
     assignment (expression has type "list[tuple[bool, Any, tuple[Any, ...]]]", variable has
     type "int | None")` at 135, then `"Never" object is not iterable` and `Cannot determine
     type of "value"/"records"/"ok"` at 143-148. `noxfile.py:56` and
     `.github/workflows/ci.yml:48` both run `mypy`.
   - **Runtime.** Behaviour is correct, because `depth` is computed before the name is reused.
     But the shadowing also makes `del batch` delete the parameter.
   - **Fix.** Rename the loop variable, for example `outcomes = map_parallel(...)`,
     `for k, (ok, value, records) in enumerate(outcomes, start)` and
     `del outcomes, value, records`. Then run `mypy` (and `nox -s lint`) before handoff.

2. **minor: `tests/unit/test_cox_entry.py:196` (new test) and `:165` (the entry test): the final
   assertion cannot see the coefficient error that motivates the change.**
   - **Problem.** `assert_allclose(stalled.coef_, fit.coef_, atol=1e-8)` passes when the two
     fits differ by 5.5e-9, and that is the stall itself (1.5e-8 relative, measured above). So
     the test pins only the convergence flag. If the rule were broken so that it ended a fit at
     the step tolerance a few 1e-9 away from the maximum (for example, if `small` read `step`
     after halving), the test would still pass. The entry test's comment "Both stop at the
     maximum to rounding" was already loose there. It is not true here: the stalled fit is
     about 1e7 times further from the maximum than the converged one.
   - **Fix.** Pin `fit` against an independent maximum. The cheapest option for one binary
     covariate without ties is a `np.longdouble` Newton iteration on the score, about 10
     lines, which gives -0.36744622718742146 on seed 47. Assert
     `abs(fit.coef_ - ref) < 1e-12 * abs(ref)`. As the mutation, assert that the stalled fit
     is further away: `abs(stalled.coef_ - ref) > 1e-10 * abs(ref)`. Alternatively, drop the
     closeness assertion and say why. Do not assert closeness at a tolerance that is looser
     than the defect.

3. **minor: `src/cleverly/survival/_chunked.py:139-148` and `engine.py:1602`: with one batch,
   every failed nuisance job keeps its traceback, and with it its working arrays, until all
   jobs finish.**
   - **Problem.** `run` returns the caught `error`, and its `__traceback__` keeps the frames of
     `limited -> fit_job -> select_hazard -> CoxHazard.fit` alive. Those frames hold
     `Xt = X[train]`, `Zs`, the risk sets, and the `(n_train, d)` blocks of `_loglik_parts`.
   - **Before.** At most `2 n_jobs` failed jobs could be held at once.
   - **Now.** All `folds x (J + 2)` jobs can be held, for example 40 at the default 10 folds
     with two causes. `_memory.nuisance_bytes` counts `jobs = min(n_jobs, folds (J + 2))`
     working sets. The memory guard is therefore no longer an upper bound when several jobs
     raise. For example, a user hazard learner that raises a `ValueError` on every fold, or a
     `MemoryError` in one job while the others keep allocating.
   - **Wasted work.** Every later job still runs to completion before the first error is
     raised. Before, at most one more batch ran.
   - **Results.** Successful results are not affected, because `fitted` keeps every model to
     the end anyway, and `fitted_hazards_bytes` counts them. On jobs that succeed, the
     batch does not let more results or more working arrays exist than the guard counts. Joblib's
     threading backend has a batch size of 1 and runs at most `n_jobs` tasks.
   - **Fix (any one).**
     - In `run`, call `traceback.clear_frames(error.__traceback__)` before returning the error.
       The formatted traceback survives, the locals are dropped, and this helps the walk too.
     - Or skip work once an earlier job has failed: set a shared flag in `run`, and have later
       `run` calls return a sentinel without calling `work`. The earliest error in job order is
       still raised, so the result stays deterministic.
     - Or state the failure-path exception in the `_memory` module docstring. The first option
       is preferred.

4. **minor: `src/cleverly/survival/_chunked.py:89-93,108-111`: the docstring gives the wrong
   reason why one batch is safe.**
   - **Problem.** It says work "whose results are small (the nuisance fits)" may take one batch.
     A fitted hazard model is not small: its Breslow baseline holds up to `n_train` event times,
     and the walk's source adds the baseline on the grid, which is why A2-1 had to count
     `fitted_hazards_bytes`. One batch is safe here because the caller keeps every result to
     the end anyway, so waiting results add nothing. The parenthetical "so no more finished
     blocks wait than that" is attached to the default only. It does not say that `batch`
     removes the bound.
   - **Fix.** Reword along these lines: "``batch`` bounds the finished results waiting to be
     committed, and the failed blocks' tracebacks (``2 * n_jobs`` by default). A caller that
     keeps every result until the end anyway (the nuisance fits) passes ``count``, so no thread
     waits at a batch boundary." Change the comment at `engine.py:1600-1601` to match.

5. **minor: `tests/unit/test_continuous_survival_blocks.py:888-930`: nothing tests the new
   keyword itself.**
   - **Problem.** `test_for_blocks_commits_in_block_order_with_a_bounded_lead` and the
     warning-order test call `for_blocks` with the default `batch` only. The nuisance job-order
     test (`:734`, 12 jobs at `n_jobs=3`) goes through `batch=len(jobs)`, so commit and warning
     order under one batch are covered there indirectly. But `batch=1`, `batch=count`, and the
     error path under a non-default batch are not covered.
   - **Fix.** Parametrize the two `for_blocks` tests over `batch in (None, 1, 5, count)`. Assert
     commit order, warning order, and a lead below `batch`, or below `2 n_jobs` when it is
     `None`. Add one error case with `batch=count`, where the earliest failing block in block
     order is raised although a later block failed first.

6. **minor: `rows/X139/evidence/perf/results.md` (K5): the GIL explanation is inferred, not
   measured, and "identical results" is not checked at the K5 size.**
   - **Judgement.** The explanation is plausible. The bound is 32.9 s / 4 = 8.2 s ideal against
     12.6-13.7 s measured, and the longest job is about 1.5 s, so load imbalance explains at
     most about 1.5 s of the gap. A GIL-free control reaches 3.1x on the same machine, and the
     treatment-first ordering made things worse. Recording the shortfall rather than fixing it
     is reasonable: the only remedy named, process workers, conflicts with plan A4's memory
     model, and K3 already gives 25x single-threaded.
   - **Missing evidence.** Two cheap pieces would make the decision rest on evidence:
     - Time K5 with the treatment jobs removed, for example `treatment_learner` set to a
       constant stub. That shows whether the Cox jobs alone reach close to 3x.
     - Compare the `n_jobs=1` and `n_jobs=4` K5 records bitwise in `summarize.py`. Only timings
       are compared now. "Identical results" leans on unit tests at 37 rows.
   - **Acceptance.** Plan section 5.2 states K5's acceptance as "at least 2.5x". Record the
     outcome in the plan as an explicit amendment or accepted exception (who accepts it, and
     why), so it does not pass silently in `progress.md`.

7. **nit: `src/cleverly/survival/cox.py:482-490`: the whole-step path leaves `unresolved_step`
   at its previous value.**
   - **Problem.** That value comes from the last halving loop. The whole step is always
     resolved, so if a fit reaches the cap after some earlier full step left the range, the
     `boundary = unresolved_step and reach > 0.5 * _SPREAD_MAX` branch (`:534`) reads a stale
     `True`. The trigger needs a regular maximum with a spread above about 284 (hazard ratios
     near `exp(284)`) together with the cap, so it is practically unreachable. The scenario was
     present for entry fits before this commit and now applies to all fits.
   - **Fix.** Set `unresolved_step = False` before `continue`.

8. **nit: `docs/technical-reference/continuous-time-survival.md:68` and `cox.py:59-63`: the
   doc calls the threshold "the likelihood's rounding level", while the code comment puts that
   level near `1e-14 |l|`, ten times lower.**
   - **Fix.** Change the doc wording to "below $10^{-13} |\ell|$, about ten times the
     likelihood's rounding". Optionally add "and smaller than $10^{-6}(1 + \max|\beta|)$" so
     that "small" has a meaning. Separately, the edited test's docstring still says "about
     10,000 events", where its data have 6,337. That text predates this commit, but it could be
     fixed in the same edit.

## Determinism (713f99fa): no finding

Results and warnings arrive in job order at any `n_jobs`:
- `map_parallel` returns outcomes in payload order.
- `for_blocks` merges each job's records and commits in `k` order on the calling thread.
- The serial path (`n_jobs <= 1`) commits as it runs.
- `keep` raises nothing.
- Joblib's `ThreadingBackend` (1.6.0, without `AutoBatchingMixin`) dispatches one task at a
  time, so the batch size has no effect on which thread runs what in a way that could matter.
- No generator is read inside the jobs; plan A4 draws the inner labels first.

The existing job-order test at `n_jobs=3` and `test_threads_change_no_bit` pass.
