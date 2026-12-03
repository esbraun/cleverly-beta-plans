# X139 plan review 2 (rev 2, narrow repeat)

Reviewer: narrow repeat plan review (Opus, medium effort), 2026-12-03. Scope: the rev 1 findings
(`plan-review.md`) and whatever rev 2's fixes touched. Base read: cleverly-tmle `628f4134` via
`git show`. Parts of the plan that did not change were not re-reviewed.

**Verdict: IMPLEMENT AFTER FIXES.** All 14 rev 1 findings are addressed. The three numerical
claims I was asked to check hold:

- Folding the carry into a block's first scanned row makes `S1` bitwise equal to base.
- Compensated prefix sums for `H` give an error at or below the base's own error.
- The 5.2 table is well posed except for two points (findings N5 and N7).

The fixes introduced two majors: A4 and A5 now contradict each other on the training copies, and
5.1's decision rule has a gap. Neither needs a redesign. Both are fixes to the plan text.

## Numerical checks run for this review

Scripts are in the session scratchpad. All runs were single-threaded with the `.venv`
interpreter. Base `cox.py` was extracted from `628f4134` with absolute imports.

**1. `S1` blocked reverse scan** (n 5,003, q 7, columns scaled from 1e-3 to 1e2, risks
`exp(3 N(0,1))`, 400 random starts). The plan's form copies the block, reverses it, adds the carry
to its first scanned row (the block's last row in time order) and then runs `cumsum`. That form is
`array_equal` to base `_tail` at block sizes 1, 3, 64, 1,000 and n. The draft's form adds the carry
after the `cumsum`. It is equal only at sizes 1 and n, and differs at 3, 64 and 1,000. So 4.1's
"one row, three rows, everything" grid catches the wrong form only through the three-row case.
Keep that case.

**2. `H` under calendar-time entry.** Entry is U(0, span), the window is Exp(1), q is 3 and 60% of
rows have an event. Every method was compared with a reference computed in `np.longdouble` with
the A1 formula. The table shows the relative max error of the information against that reference.

| n, span | base (float64) | A1, plain `cumsum` | A1, Neumaier rounded to double | A1, hi/lo kept through the difference |
| --- | --- | --- | --- | --- |
| 4,000, 100 | 2.0e-14 | 5.7e-14 | 7.7e-15 | 8.0e-15 |
| 40,000, 1,000 (seed 1) | 1.7e-13 | 1.1e-12 | 1.2e-13 | 1.2e-13 |
| 40,000, 1,000 (seed 2) | 1.7e-13 | 3.0e-13 | 8.7e-14 | 8.6e-14 |
| 40,000, 10,000 | 1.6e-12 | 2.2e-11 | 3.2e-13 | 3.1e-13 |
| 40,000, 100,000 | 1.9e-11 | 1.6e-10 | 1.9e-11 | 1.9e-11 |
| 100,000, 3,000 | 8.1e-13 | 5.7e-12 | 3.9e-13 | 4.0e-13 |
| 200,000, 10,000 | 1.2e-12 | 1.2e-11 | 3.3e-13 | 3.3e-13 |

Readings:

- Compensated sums are adequate. In every case the error is at or below the base's.
- The claim "below the base's own error" holds empirically, with equality at the most extreme
  span. The `2 eps C(time_i)` bound is right as a bound on `H`. What actually limits the
  information is the shared `S0` cancellation inside `d/S0`, which base has too. So keeping hi/lo
  through the difference gains nothing, and rounding to double is fine.
- The candidate-versus-base difference reaches about 3e-11 at span/window 1e5. That matters for
  4.0's cap (finding N3).

**3. Cost of the compensation.** On 100,001 terms, a Python Neumaier loop takes 39 ms. A
vectorised version takes 3.4 ms:

```python
s = cumsum(x); a = [0, s[:-1]]; b = s - a
err = (a - (s - b)) + (x - b)
C = s + cumsum(err)
```

It is TwoSum on each step of the sequential `cumsum`. On a 20,001-term prefix checked against
exact `Fraction` sums, both versions have zero error at double precision, and plain `cumsum` has
3.9e-15. This matters for K2 (finding N4).

## Status of the rev 1 findings

| # | status | note |
| --- | --- | --- |
| 1 coefficients in flat valleys | resolved | Equivalence is now on score, likelihood and hazards. Coefficients are compared only on well-conditioned fixtures (2, 4.2, 4.4). |
| 2 study claim unshown | partly | The study list is complete: I checked every `tests/studies` module that fits `CoxHazard`, and `_ties` is a probe, not a study. The decision rule has a gap (N2). |
| 3 byte-pinned tests | resolved | 4.4 table. Small gap: N9. |
| 4 entry cancellation in `H` | resolved | Adequacy confirmed numerically (check 2). Follow-ups: N3 (cap) and N4 (vectorise, use one summation in both branches). |
| 5 threading spec | partly | The sharedmem, context, recorder, `thread_limit(1)`, index payload and bootstrap points are all addressed. A5 now contradicts the payload rule (N1). |
| 6 guard omissions | resolved | Term list, blocked likelihood, in-place `Zbar`, `min(block)` terms, 1.25x with two mutations. A side effect of the blocked likelihood is N5. |
| 7 unreadable reference | resolved | 4.5 is now an evidence script. |
| 8 A7 depends on box memory | resolved | |
| 9 performance table | resolved | Budgets, pilot, worst-ratio rule, owner, rollback, 1e6 cell, alternatives. K2 and K5 need N4 and N7. |
| 10 carry and input handling | resolved | Bitwise `S1` verified (check 1). Dropping the re-sort removes the DataFrame indexing path. N6 is a new edge in the in-place standardisation. |
| 11 scope | resolved | |
| 12 `n_jobs` caveat | resolved | One addition: N7. |
| 13 nits | resolved | |
| 14 early implementation | resolved | Process: the draft is to be brought in line with rev 2. Its carry-after form fails check 1 at block size 3. |

## New findings

### N1. major: A4's per-job training rows contradict A5's one copy per fold, and the guard depends on which one ships

- 3 A4 (2) says each job, one per fold and per {cause j, censoring, propensity}, "materialises its
  own training rows".
- 3 A5 says "the training subset is materialised once per fold and shared by the J + 1
  selections".
- 3 A3 counts "per concurrent job: the fold's training copy".

Both A4 and A5 cannot hold under threads. If the jobs share one copy per fold, either the copies
are built eagerly (all folds' copies exist at once, which is rev 1 finding 5 again), or a shared
copy needs lifetime management across jobs. If each job makes its own copy, J + 2 copies of a fold
coexist, and A5's saving is gone. The 1.25x tightness test in A3 and the measured K4 cell pass for
only one of the two designs.

Fix: choose one design and state it in A3, A4 and A5.

- Recommended: one job per fold. It builds `X[train]` once and runs the J + 1 hazard selections
  and the propensity selection in sequence. Jobs run across folds. This keeps A5 and makes the
  guard term `min(n_jobs, F) x (X[train] + one select_hazard working set)`.
- When `cross_fit` is off there is one fold, so that design gets no parallelism. Either accept
  that (say so in the `n_jobs` docs), or fall back to per-call jobs with per-job copies in that
  case only, and count those copies in the guard.

### N2. major: 5.1's decision rule has no branch for "no flip, difference above 1e-8", and "relative" is ill-posed for psi near zero

The rule covers two outcomes:

- no flip and every difference below 1e-8 relative: no regeneration;
- a flip: regenerate.

A third outcome is plausible and undecided: no flip, but a psi or SE difference above 1e-8. Check
2 shows information differences up to 3e-11. Rev 1 measured coefficient differences of 2.8e-6 on a
near-collinear pair, and the interaction member in a wide design is that case.

Relative difference is also undefined where psi is near zero, for example a risk difference
under the null.

The text "any flip is read" adds nothing, because every flip already leads to regeneration.

Fix:

- Make the rule binary. Any flip, or any `|delta psi|` or `|delta SE|` above
  `1e-8 x max(|psi|, SE)`, regenerates that study. Otherwise no study regenerates.
- Use the same SE-scaled form for the influence curves and the recorded diagnostics. Step and
  halving counts, selections, refusals and lost replicates must be exactly equal.
- State that the slice is a sample. A clean slice does not rule out a knife-edge flip in an
  unrun replicate, and the plan accepts that residual risk because a flip there is a rounding-level
  event.

### N3. minor: 4.0's "capped at the values below" conflicts with the entry tolerances, and the claim it rests on is not tested

4.0 sets each tolerance at 100x the largest pilot difference, "capped at the values below". 4.1
gives 1e-13 for the information. On calendar-entry fixtures the candidate-versus-base difference
is a few 1e-13 at span 1,000 and about 3e-11 at span 1e5 (check 2). If the cap applies, the entry
test fails by construction. If it does not, 4.1's entry tolerance has no bound at all.

The real claim in section 2 is "at or below the base's own error". A base-versus-candidate
difference cannot test it, because base is not the truth.

Fix:

- Say the cap does not apply to entry fixtures.
- On those fixtures, add a `np.longdouble` reference computed with the A1 formula, as in check 2.
  It is cheap at small q. Assert `err(candidate) <= 2 x err(base) + 1e-15`.
- Add a mutation that replaces the compensated prefix with a plain `cumsum`. It must fail at span
  10,000, where the plain error is 14 times the base's.
- Note that `np.longdouble` is 80-bit on x86-64, and is double on some platforms, where the test
  must skip. Alternatively, build the reference from `fractions.Fraction` prefix sums of `d/S0`.

### N4. minor: specify the compensated prefix as vectorised, and use the same `C(time)` summation with and without entry

- A Python Neumaier loop costs about 40 ms per 1e5 terms, against 3.4 ms vectorised (check 3).
  It runs twice per Newton iteration, and it would sink K2 at (100,000, 1), whose limit is 1.2x
  base. Specify the vectorised TwoSum-on-`cumsum` form in 3 A1.
- Do not drop compensation in the no-entry branch to save time. With `entry=0`, `entry_start == n`
  for every positive event time, so `C(entry) == 0`. `test_cox_entry.py:101-111` stays bitwise only
  if `C(time)` is computed by the same procedure in both branches. State this next to the 4.3 bullet
  that keeps the test.

### N5. minor: blocking `linear_predictor` reopens what rev 1 finding 10 relied on

Rev 2 (3 A1, third bullet) now builds `linear_predictor` and `partial_log_likelihood` a block of
rows at a time. Rev 1 finding 10 cleared `hazard_factors` and `HazardSource.add` because
`linear_predictor` was unchanged. The base docstring of `hazard_factors` (`cox.py:487-492`) says
that a row's scale depends in its last bits on the rows it is computed with. So the blocked
version moves the predicted hazards by about an ulp, against both base and the fit's own `risk`.

4.4 says the golden at `test_continuous_survival_blocks.py:316-321, 531-533`, which requires
exact step counts, "passes on the draft". The draft predates this change, so that statement
does not cover it.

Fix (either):

- Keep `linear_predictor` as one matrix-vector product on the standardised design, built once per
  call. It is an `n x q` transient at prediction, which the guard already counts at the predict
  size. Block only `partial_log_likelihood`.
- Or keep the blocking, rerun the golden on the rev 2 candidate, and update the `hazard_factors`
  docstring so it says the scales depend on the block layout and the fixed `_BLOCK_BYTES`.

In both cases, convert `X` with `np.asarray(X, float)` before taking any row slice, so a DataFrame
is never sliced by position.

### N6. minor: in-place standardisation must not depend on `_design` returning a "fresh" array

3 A1 standardises in place "when `_design` returns a fresh array (interaction)". The other two
terms are not fresh:

- `"treatment"` returns the view `X[:, :1]`;
- `"main"` returns `np.asarray(X, float)`, which is the caller's own array when `X` is already a
  float `ndarray`.

Writing in place in either case would corrupt the caller's `X`, including the engine's shared
`X` that the other jobs read under A4's threads.

Fix: decide in-place use by `terms == "interaction"` only, as an explicit branch, not by an
identity or `base is None` check. Add a test that fits `"treatment"` and `"main"` and asserts that
`X` is unchanged bitwise.

### N7. nit: BLAS threads in K5 and the `n_jobs` claim

- K5 compares `n_jobs` 1 with 4 at "BLAS 1 per job". By 3 A4, `n_jobs=1` does not apply
  `thread_limit`, so a user's real baseline uses multithreaded BLAS. Either time the `n_jobs=1` arm
  at the default BLAS setting too, and report both, or label the 2.5x as gain at equal BLAS.
- Results are bitwise independent of `n_jobs` only at equal BLAS threads (4.6 pins them). At the
  default setting, `n_jobs=1` with multithreaded `syrk` and gemm against `n_jobs>1` under
  `thread_limit(1)` can differ at rounding. The `n_jobs` docs should say "identical up to rounding
  from BLAS threading".

### N8. nit: keep the gradient on the full `Zbar` and its layout

The bitwise score needs `grad` computed as base computes it:
`(deaths[:, None] * zbar).sum(axis=0)` over the whole C-contiguous `(M, q)` `Zbar`.

- `B` is now event-blocked. The gradient must not be accumulated over those blocks.
- A Fortran-ordered `Zbar` changes NumPy's reduction order along axis 0.

The entry subtraction of `S1` should be done in place, block by block, into the gathered `S1`.
It is the same element operation as `total - tail`, so it stays bitwise. If it is done
out of place, the guard must count a second `(M, q)` array.

### N9. nit: 4.4 table omissions

- `test_the_hard_cases_reach_the_paths_they_name` (`test_cox_blocks.py:168`) pins that some
  fixtures reach the singular, halving and boundary paths. It can drift under the new rounding.
  List it as "kept, rechecked; if a fixture stops reaching its path, a new fixture is chosen by
  search and checked to reach it".
- For `test_a_large_fit_at_its_maximum_is_converged`, say the replacement fixture (n 12,000,
  seed 1) is to be confirmed by search, because it cannot have been checked against code that does
  not exist yet.
- K1's hard-coded "hazards `1e-10`" should follow 4.0's pilot rule as the unit tests do.
