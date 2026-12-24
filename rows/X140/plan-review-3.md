**Verdict: amend then implement.**

# X140 plan review 3

Plan: `rows/X140/plan.md` rev 3 (working tree, compared with plans commit `3ddc1848cb4e58cbf2579923f68253fe37feba8f`). Code: cleverly-tmle `eccc61e2`. Scope: the answers to review 2, the changed part B, and the section 2 numbers. Part A was cleared before and rev 3 did not touch its design, so it was not reviewed again and may go on. B3 may be built as written. B1, B2 and the decision rule wait for finding 1.

**Counts:** blocker 1, major 0, minor 4, nit 2.

I wrote part B as a full prototype (a pass-at-a-time `path`, the shared no-op score, the self-check, one-sweep Newton). I ran it against the shipped search and the shipped tests. All runs used one BLAS thread. "Gap" is the absolute difference between a trial's reduced and shipped risk.

## Findings of review 2

| finding | state |
| --- | --- |
| 1, a warm fit gives a wrong risk | closed: warm starts are gone. The same guarantee now fails for another reason (finding 1) |
| 2, the relative band | closed for speed: the contender shares hold. The claimed size of the gap is false (finding 1) |
| 3, no-op from the empty treatment model | closed. The rule that the other columns keep their status was dropped (finding 2) |
| 4, `exact` cannot show a second build | closed |
| 5, direction of the shift | closed, with one gap in the test (finding 4) |
| 6, three open details | closed |
| 7, probe and fixture | closed |
| 8, what the smallest is taken over | closed |

## Checks

| check | result |
| --- | --- |
| Decision rule on heavy-tailed covariates with near copies, default settings | **fails** (finding 1) |
| `rule3.py`, coefficients times 6 (seeds 0 to 3), rerun | no difference in 4 fits; largest gap 4.9e-7 |
| Near copies at 1e-8 and 1e-10, normal covariates | no difference in 5 and 5 fits; largest gap 2.5e-9 |
| A copy that differs in 3 rows, `max_iter=1`, weights | no difference in 14 fits |
| No-op moves with a shared score | no shared score differed from the shipped one in the 27 audited fits; one hole in the argument (finding 2) |
| Weights with a large total | no finding: the data class scales weights to mean one |
| B3 against `_newton_passes`: 4,500 blocked fits with collinear and singular designs, zero weights, all weights zero, a forced non-finite deviance, the least-squares fallback, iteration limits 100, 2 and 1, warnings raised as errors | same bits and same `converged` in every fit |
| B3, by reading | no finding: the separation check must read the last accepted sweep, not a rejected halving; the probe does so |
| `test_survival_ctmle.py`, `test_survival_ctmle_blocked.py` and `test_survival_ctmle_memory_guard.py` on the prototype, unedited | pass |
| `test_survival_ctmle_retention.py` and `test_survival_ctmle_planned_work.py` on the prototype, unedited | 8 tests fail: 7 are edits the plan names, one is not (finding 3) |
| `cellcost.py` for B-overlap, B-uncensored and B-large, rerun | ratios 0.40, 0.35 and 0.50; the plan says 0.40, 0.36 and 0.50 |
| Core-hours at n 100,000, w 100 | supported: 12,309 today; 2,839 to 3,349 by the stated ratios |

## Findings

### 1. Blocker: the reduced solve can end at another solution, and reported numbers change

**Where.** Section 3, B1 and B2, step 2, and "The largest gap measured is 1.0e-6, 100 times smaller".

**Evidence.** The targeting solve is sensitive to its input on some data. A trial can take 10 to 20 iterations, and a small change of the input then gives another end point. The reduced and shipped risks differ by up to 44, not 1e-6. This can happen on a trial that is not a contender, so step 4 does not see it.

It needs no unusual setting. The data are unweighted, with n 200, 4 covariates, 4 nodes, default `g_bounds`, `max_iter` and `tol`. `W0` has a heavy tail (t with 1.2 degrees of freedom) and two other covariates are copies of it plus noise of 1e-4. The treatment coefficients are strong. One pass of such a fit (seed 13008, arm 1, fold 2):

| trial | shipped risk | reduced risk |
| --- | ---: | ---: |
| `g2:W2` (shipped choice) | 39.466, 20 iterations, not converged | 45.308, reported as converged |
| `g1:W3` (rule's choice) | 44.611 | 44.611 |

The fold path changes, and the reported `cv_risk` of arm 1 changes by up to 18.7. The plan's own `rule3.py` rule gives the same 18.7 on these data. The shipped fit run twice is identical. A search over such data gave seven datasets in which a wrong choice decides an accepted move. The full prototype changed `cv_risk` in six of them, by 0.3 to 18.7. The selected position and the estimates did not change in these six. But `cv_risk` selects the position, and it is a reported number that the pinned test compares.

Near copies are not needed for a large gap:

| data | largest gap on a trial that is not a contender |
| --- | ---: |
| heavy-tailed `W0`, no copies, default settings, n 200 | 13 |
| normal covariates, coefficients times 6, lognormal weights (sigma 2.5), `g_bounds` 0.01, n 300 | 6.1e-4 |
| normal covariates, coefficients times 6, no weights, `g_bounds` 1e-6, n 300 | 0.081 |

A wider band does not close this. An iteration limit on contenders does not either: "more than 6 iterations, or the fallback" caught 2 of 8 bad trials in one weighted design.

**Cause.** There are two, and both must go.

- B1 drops the rows with `A != a`. The finite-difference step reads the largest covariate over all rows, so the step changes.
- B2 adds the terms of the censoring predictor in another order than `_predict`, so the last digits of the inverse change.

**Fix.** Cut levels and nodes, but not rows. Keep every row, set `at_risk` to false where `A != a`, and take level `a` of the inverse through the shipped `_predict` and `_g2_design` calls, for nodes up to t. I ran this on the four designs above and near them, 8,316 trials:

| version | trials with a gap above 1e-5 | largest gap |
| --- | ---: | ---: |
| plan's B1 and B2 | 80 | 44 |
| all rows, shipped predictions | 0 | 8.8e-12 |

With this version the whole search gave the baseline's `cv_risk`, moves and estimates in all six of the datasets that finished within my time limit, five of which the plan's rule had changed.

It costs speed. At n 4,000, w 10, T 20, horizon 10 the plan's reduced trial took 0.22 of the shipped time and this one 0.54. That 0.54 still includes a whole shipped build, so it is an upper bound. Measure it again with a build of one level and nodes up to t. Then restate the section 2 cost table, the price ratios, the core-hours and the part B limits, before any candidate run. A limit of 0.50 for B-main may not hold. A speedup of the predictor is still possible where it keeps the order of the sum.

Also:

- Add this heavy-tailed design, with and without the copies, to the rule table, to the pinned tests and to the reduced-against-shipped test. Assert that a trial reaches the iteration limit.
- Add two mutations that must fail there: cut the rows, and reorder the sum.
- Correct the sentences on the largest gap.

### 2. Minor: an aliased move can change the status of another censoring column

**Where.** Section 3, step 3, last bullet: "aliasing it leaves the other columns' status as it was".

**Evidence.** This is true for the dense treatment fit. The censoring fit takes its decisions from a blocked QR factor (`glm.py`, `_active_columns_blocked`), and one more column changes that factor's last digits. I put an accepted column at the 1e-11 threshold by bisection. The aliased extra column changed that column's status in 705 of 6,000 blocked cases and in none of the dense ones. Without the bisection the chance is very small, so this is minor. But the text promises the same bits.

**Fix.** Add the condition of review 2: in every split the other columns' active flags equal the accepted fit's flags. Both fits are in the cache, so it is one comparison.

### 3. Minor: two test edits are missing from the table

- `test_survival_ctmle_retention.py`, `test_the_record_counts_the_solves_and_candidates_of_each_path` asserts that `run.solves` equals the calls of `position()`, and that `run.candidates` equals their distinct term sets. Both fail by design, because these counts now mean the trials scored. The prototype fails this test. Compare them with the calls of the reduced score, and `exact` with the calls of `position()`.
- `test_survival_ctmle_planned_work.py`, `test_r0_price_states_its_extrapolation` asserts that the low price is above 1,000 core-hours. With the plan's price terms I get 645 to 862. The bound and its docstring ("thousands of core-hours") must follow the new calibration.

**Fix.** Name both edits.

### 4. Minor: two rule details that tests depend on

- Step 4 scores "the whole pass by `position()`". The new retention test forbids a second call with the same key in a pass. State that the contenders already scored keep their score, and that only the other trials are scored.
- The test with a risk 1e-3 too high "loses that trial without a rescore" only if the next trial is less than 9e-4 above the winner. Otherwise the winner stays a contender and step 4 runs. State that the shift is larger than the winner's lead plus the band.

### 5. Minor: "plus about a fifth" does not describe the limits

The part B limits are 27 to 39% above the estimates of section 2, for example 0.36 to 0.50 for B-uncensored and 0.39 to 0.50 for B-main. They are fixed before the runs, which is right. **Fix.** State the real margin when the limits are set again under finding 1.

### 6. Nit: B3's cost on halved steps

A rejected halving now also computes a score and information that nobody reads. The result is the same. Say so in the comment, so that nobody reads those sums.

### 7. Nit: where B3 suppresses warnings

The shipped deviance ignores every floating-point warning, and the shipped score and information only overflow and invalid ones. Keep the two scopes inside the one sweep. The `onesweep.py` probe puts everything under the wider scope, which would hide an underflow error from a user who asked NumPy to raise it.

## Not checked

- No acceptance cell was run end to end, and B-main's and B-redundant's costs were not measured again.
- The fix of finding 1 was run at n 200 and 300, and for its gap and time at n 4,000. It was not run at n 30,000, with an outer split, or with a build cut to one level.
- I found no changed estimate, only changed fold paths and `cv_risk`. I did not search for one at length.
- Part A was not read again.

## Appendix: the failing data

`g_bounds`, `max_iter` and `tol` are the defaults. The fit uses `horizons=[4]`, `selection_folds=2`, `random_state=0`, scikit-learn `LogisticRegression()` for the outcome, and arms 1 and 0 with reference `a0`. Seeds with a changed `cv_risk`: 13008, 13024, 24003 and 24009 (w 4), 34001 and 34002 (w 5).

```python
def data_of(seed, n=200, w=4, T=4):
    r = np.random.default_rng(5000 + seed)
    W = r.normal(size=(n, w))
    W[:, w // 2 :] = W[:, w // 2 :] > 0
    W[:, 0] = r.standard_t(1.2, size=n)
    W[:, 2] = W[:, 0] + 1e-4 * r.normal(size=n)
    W[:, 3] = W[:, 0] + 1e-4 * r.normal(size=n)
    lin = np.clip(5.0 * (np.clip(W[:, 0], -5, 5) * 0.5 - 0.4 * W[:, 1]), -9, 9)
    A = r.binomial(1, expit(lin))
    hz = expit(-3 + 0.5 * lin / 5.0 - 0.4 * A)
    c = expit(-3 + 0.4 * lin + 0.2 * A)
    ev = np.full(n, T)
    d = np.zeros(n, int)
    al = np.ones(n, bool)
    for k in range(1, T + 1):
        X = al & (r.random(n) < c) & (k > 1)
        ev[X] = k - 1
        al &= ~X
        E = al & (r.random(n) < hz)
        ev[E] = k
        d[E] = 1
        al &= ~E
    names = [f"W{i}" for i in range(w)]
    df = pd.DataFrame(W, columns=names)
    df["time"], df["event"], df["A"] = ev.astype(float), d, A
    return LongitudinalData.from_time_to_event(
        df, time="time", event="event", treatment="A", baseline=names
    )
```

## Remediation (plan rev 4)

| finding | answer |
| --- | --- |
| 1 | Accepted, and taken further than the fix. With every row kept and the shipped predictions, two sums still grouped their terms differently (the scale row and the loss). With both padded to the shipped shape, a trial's risk, iteration count and `converged` equal today's in every one of 21,135 trials, 5,786 of them on the failing designs (`probes/exact_check.py`, `exact_more.py`). The approximate score, the contender band and the no-op rule are gone. A trial costs 0.11 to 0.18 of the shipped one at n 50,000, so the speed is kept; section 2 has the new costs and section 5 the new limits. The heavy-tailed designs join the tests, with the two mutations |
| 2 | Moot: there is no shared no-op score any more |
| 3 | Accepted: both edits are named |
| 4 | Moot for the band; the rescoring never repeats a trial already built, and a test asserts it |
| 5 | Accepted: the margin is stated as 28 to 39% |
| 6, 7 | Accepted: both are in the text of B3 |
