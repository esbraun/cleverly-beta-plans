# X139 plan review (rev 1)

Reviewer: independent plan review (Opus, medium effort), 2026-12-03. Stage: **plan review**
under the [scaling review procedure](../../external-review/scaling-assessment-2026-11-14/review-procedure.md).
Base read: cleverly-tmle `628f4134` (read with `git show`, because the working tree is already
being edited; see finding 14).

**Verdict: IMPLEMENT AFTER FIXES.** The A1 algebra is right. It is exactly the Breslow
information with ties and delayed entry, and the `H` prefix sums are correct at tied times and
when an entry equals an event time. Seven majors must be fixed in the plan text before
implementation. Four of them are about the evidence: the equivalence claim, the study claim, the
existing byte-pinned tests and the 4.5 reference. Three are about the specifications of A3 and A4.

Per component: A1 READY after findings 1, 4 and 10. A2 READY after findings 3 and 10. A3 REVISE
(finding 6). A4 REVISE (finding 5). A5 READY. A6 READY. A7 REVISE (finding 8). PR B and C-1:
deferral accepted (finding 11).

## Numerical checks run for this review

The base `cox.py` was extracted from `628f4134` into a scratch module. The prototype's
`parts_gemm` (`/tmp/claude-0/x139/proto.py`) was compared with it, and so were full `CoxHazard`
fits with the base and the A1 `_loglik_parts`. All runs were single-threaded.

| case (n, design) | info rel. diff at beta=0 | at beta-hat | gradient | coef rel. diff | baseline jumps rel. diff |
| --- | --- | --- | --- | --- | --- |
| 4,000; tied times; entries drawn from event times (entry == t_e) | 3.2e-15 | 4.1e-15 | 0 | 6e-16 | 2e-16 |
| 4,000; covariate = log(time) + noise | 3.0e-15 | 3.2e-15 | 0 | 1.6e-15 | 9e-14 |
| same, with entry | 2.1e-14 | 2.3e-15 | 0 | 1.7e-15 | 1.1e-13 |
| 4,000; calendar-time entry (entry U(0,100), window Exp(1)) | 4.0e-13 | 5.9e-14 | 0 | 6.2e-12 | 3.1e-12 |
| 40,000; calendar-time entry (U(0,1000)) | **4.0e-11** | 5.6e-13 | 0 | 2.0e-10 | 5.3e-11 |
| 4,000; collinear pair, noise 1e-4 | 3.3e-15 | 4.3e-15 | 0 | 1.2e-11 | 6e-14 |
| 4,000; collinear pair, noise 1e-6 | 5.1e-15 | 2.7e-15 | 0 | **2.8e-6** | **6.0e-10** |
| 20,000; collinear pair, noise 1e-5 | 9.5e-15 | 1.4e-14 | 0 | **3.8e-9** | 2.0e-11 |

Every fit converged under both versions. These numbers support findings 1 and 4.

## Findings

### 1. major: converged coefficients do not move "at the score tolerance's scale"; 4.2's 1e-10 coefficient tolerance will fail

Plan §2 "Cancellation" and §5 argue that the fixed point is set by the score, which is bitwise
unchanged, so the coefficients move at about `_SCORE_TOL`. Newton does not stop at the fixed
point. It stops where `max|grad| < 1e-10` or the step falls below `_STEP_TOL` (`cox.py:55-62`,
loop at `cox.py:327-397` on base). On an ill-conditioned information, a different path stops at a
different point of a flat valley. Measured above: coefficient relative difference 2.8e-6 at a
collinear pair with noise 1e-6, and 3.8e-9 at n 20,000. The same holds near the
monotone-likelihood boundary. Wide real designs, and the interaction member, are where
near-collinearity occurs. So the 4.2 criterion "converged coefficients relative <= 1e-10"
fails on its own planned witness, and the §5 argument does not hold as written.

Fix:
- State the equivalence on quantities the stopping rule controls. Use the score at each
  version's final coefficients (both below the tolerance), the log partial likelihood (relative
  1e-12), and the fitted cumulative hazards and baseline jumps on the fitting rows. Set those
  tolerances from a pilot on the 4.2 witnesses, declared before the acceptance runs. Keep a
  coefficient check only on well-conditioned fixtures.
- Rewrite the §5 reasoning in terms of hazards, not coefficients.

### 2. major: "No study regenerates" is asserted, not shown

A rounding change in the hazards feeds several discrete decisions:
- the selection's `argmin` over cross-validated losses (`cox.py:810-822`);
- the propensity selection (`engine.py:382-415`);
- the walk's step and halving counts, frozen share, bounded share and off-grid share.

A knife-edge flip moves a replicate by much more than rounding. The plan also leaves out
existing committed-number tests that read these values:
- `tests/unit/test_continuous_survival_blocks.py:316-321` and `:531-533` compare against
  `tests/unit/_continuous_dense_golden.py` at `rtol=1e-10`, and require **exact equality** of
  `steps`, `halvings`, `frozen_share` and `off_grid_share`.
- `ContinuousLongitudinalTMLE` fits `CoxHazard` too (`longitudinal.py:62`, `default_library`).
  So `continuous_time_longitudinal` and `continuous_time_longitudinal_law` are affected, and
  §5 does not list them.

The rule that a moved refit test is "a test-design issue noted in the PR" is not acceptable for
a golden that witnesses an earlier exact rewrite.

Fix: list every registered study that fits `CoxHazard`:
- `continuous_survival`, `_causes`, `_variance`, `_functionals`, `_concrete`;
- `continuous_survival_bootstrap`, `_cross_fitted`, `_screen`;
- `refuter_calibration_continuous_survival`;
- `continuous_time_longitudinal`, `continuous_time_longitudinal_law`.

For each, rerun a bounded, predeclared slice of replicates at base and at candidate (for example
the first 20 replicates per cell, single-threaded). Report the largest difference in psi and SE,
and every flip of a selection, step count or refusal. The study decision then rests on that
evidence. No flip and differences below the study's reported precision: no regeneration. A flip:
read it, and regenerate only that study, per CLAUDE.md.

### 3. major: existing byte-pinned tests are not named; 4.4's "pass unchanged" is wrong

- `tests/unit/test_cox_blocks.py:143-265` (base) asserts that the fit and `_loglik_parts` are
  **byte-identical** to the one-array construction, including `test_no_block_size_changes_a_byte`
  and the NaN-row mutation test. A1 breaks all of them by design. The plan must say they are
  replaced: what replaces each witness, and under which tolerances (finding 1).
- `tests/unit/test_cox_entry.py:91-99`: `select_hazard`'s refit equals a direct
  `CoxHazard.fit` **bitwise**. A2's position-based path must build the same sorted standardised
  design as `fit` does, byte for byte, or this test fails.
- `tests/unit/test_cox_entry.py:101-111`: `entry=None` and `entry=0` must give the same fit
  bitwise. Under A1 that requires the entry subtraction of `H` and of `S1` to be exactly `x - 0`
  (`entry_start == n` for every positive event time). It holds today; add it to 4.3 as a pinned
  property.
- `tests/unit/test_continuous_survival_memory.py:342-353`: the wide-Cox nuisance test keeps
  `peak <= predicted <= 1.25 * peak`, with a mutation control on `COX_FIT`. A3 must rewrite it,
  not add a second, looser test (finding 6).

Fix: add a "tests that change" list to §4 with the replacement for each.

### 4. major: the cancellation analysis points at the wrong term; the witness and fallback miss the real one

`A - B` is not a new risk. Base subtracts `S2_e/S0_e - zbar zbar^T` per event and sums, so its
rounding error is already about `eps * sum_e d_e S2_e/S0_e`, which is `eps * A`. Summing first
has the same order. The new source is `H` under delayed entry. `H = prefix(time) - prefix(entry)`
is a difference of two positive running sums of `d_e/S0_e`. For a row with a short window late
in calendar time, both are large and the difference is small. Measured: 4.0e-11 information
difference at n 40,000 with calendar-time entry, against 1e-14 for early entry.

The prototype's entry fixtures cover only entries below the 30% time quantile (`proto.py`), so
they cannot show this. 4.1's "information relative <= 1e-12" fails on such a fixture, and the
error grows with n and with the calendar span. The proposed fallback, centring by event-time
blocks, does nothing for `H`.

Fix:
- Add a calendar-time delayed-entry witness, with long span and short windows, at two n, to 4.2.
- Accumulate the two prefix sums of `d/S0` with compensated (Kahan or pairwise) summation. They
  are length-`n` vectors, so this costs nothing next to the gemm.
- Set the entry tolerance of 4.1 from a pilot, not at 1e-12.
- Keep the `log(time)` witness. It passes at about 3e-15.

### 5. major: A4's threading spec is unsafe as written (backend, BLAS oversubscription, payload copies)

- `map_parallel` (`utils/parallel.py:130-165`) uses joblib's default backend when
  `prefer`/`require` are unset. That is loky **processes**, and a caller's
  `joblib.parallel_config` can override it. The memory model and the "no copy of `X` per worker"
  claim then fail.
  - Use `require="sharedmem"`, and run each job in a copied context under its own warning
    recorder, exactly as `run_walk` does (`_chunked.py:107-139`).
  - Raise errors in job order.
- Each threaded Cox fit's gemm uses the process BLAS pool, which is all cores by default, so
  `n_jobs` threads times the BLAS threads oversubscribe. The package policy is "single-threaded
  fits, parallel across fits" (`learners/_threads.py:1-20`).
  - Wrap each job in `thread_limit(1)` when `n_jobs > 1` (it is designed for overlapping
    threads), or state and justify another policy.
  - K5's 2.5x threshold is ill-posed until the BLAS thread setting is fixed for both arms.
- If the job list is built eagerly with `X[train]` in each payload, all F folds' copies exist at
  once: 10 copies of `n x p`. Payloads must carry the fold mask or indices and materialise inside
  the job. The guard's concurrency term must be
  `min(n_jobs, jobs) x (X[train] + select_hazard working set)`, not the Cox term alone.
- The bootstrap gets nothing from A4: replicas run with `n_jobs = 1` (`engine.py:1043`). Say so,
  and keep it, because `bootstrap_phase` assumes one thread per replicate.

### 6. major: A3's linear model omits real allocations, and its fixture can fail for the wrong reason

- `select_hazard` evaluates `partial_log_likelihood(model, X, ...)` on **every** row of the
  outer training set. It does so twice per member and fold (`cox.py:787-810`), and each call
  builds the design and the standardised copy (`cox.py:535`). That is two `n_train x q` arrays
  (three for interaction: the hstack, `Z - c` and `/ s`) at the outer-train size, not the
  inner-train size. Include this in `COX_WORK`, or make the likelihood blocked and in place.
- `S1`, `Zbar` and the `Zbar * d` temporary for `B` are `(M, q)`. With continuous times and many
  events, `M` approaches `n_train`, so each is up to another `n x q`. Compute `Zbar` in place
  and `B` in event blocks, and count what remains.
- `COX_BLOCK` as a fixed 32 MiB dominates the prediction at the plan's own cells. At
  (2,000, 51), `8nq` is 0.8 MB, so "measured above half the prediction" fails although the
  model is right. Use `min(_BLOCK_BYTES, F8 * n_train * q)`-style terms.
- Measure the whole `select_hazard` call and the nuisance phase, not a lone `CoxHazard.fit`.
- Keep the existing tightness (`<= 1.25 x` measured) and add a mutation control that drops one
  term and must miss the peak, alongside the quadratic-term control.
- (i) should call `peak_bytes`, not fit at n 20,000, to stay inside `tests/ci-budget.json`.

### 7. major: 4.5's reference cannot be read by the test suite

4.5 compares against "a pinned reference run saved at the base commit in the evidence
directory, not committed as a test artifact". That directory is in the plans repository, which
the cleverly-tmle fast suite cannot read.

Fix: either commit a golden module generated at `628f4134`, on the
`_continuous_dense_golden.py` / `golden_records()` pattern, with the commit named, or make 4.5
a one-off evidence script under `rows/X139/evidence/` and say that it is not a test. Tolerances
follow finding 1. Assert selection decisions as identical only on fixtures that are checked to
be away from ties.

### 8. minor: A7 and K6 depend on the box's memory, not on the guard

The `ArrayMemoryError` at n 4,000 was measured under a 3.5 GB cap. On the 16 GB acceptance box,
the base will not raise it, so K6's "baseline `ArrayMemoryError`" is not reproducible there. It
is also not shown that today's prediction at n 4,000, p 2 is below 1 GiB; if it is above, the
new fixture passes on base and cannot fail.

Fix: pin the guard as an upper bound of a measured `tracemalloc` peak of the node phase at small
n, for p 2 and p 50 (the `(cU, d)` repeat makes p matter), with a mutation control that removes
the new term. Check that the fixture fails on base before adopting it.

### 9. minor: the performance table does not yet meet the review procedure

- No declared wall-time and memory budgets per cell, and no timeout or censoring rule.
- No pilot to set the repetition count.
- No uncertainty summary of the paired ratios: median and range of 5 runs, without a declared
  rule.
- No owner and no rollback statement.
- The base K1 cell (300,000, 501) costs about 19 min per Hessian iteration (1.5e-8 x n x q^2),
  so several hours over 3 repetitions. Declare that budget.
- The procedure asks for 1m where safe. Add a candidate-only 1e6 cell, for example `"main"` at
  q 101 or 201, that keeps the base's source bound, or justify leaving it out.
- K3's "nuisance phase" is not a public call. Define the stage markers (end of the fold loop) in
  a fresh subprocess.
- The propensity selection (21 fits per fold, saga, `engine.py:382-415`) is unchanged, so K3's
  5x may be capped by Amdahl's law. Profile the base share in the pilot before fixing 5x.
- Name the maintained alternatives considered (lifelines, scikit-survival, statsmodels
  `PHReg`) and why they are not used: different tie, entry and convergence contracts. The
  procedure requires this.

### 10. minor: the bitwise-gradient claim versus blocked scans, and input handling in A2

- A blocked reverse scan that adds the carry after a block's cumsum computes
  `carry + (a1 + ... + ak)`, not the sequential `((carry + a1) + ...)`. It is not bitwise for
  `n` above one block. The working-tree draft does exactly this (`running += carry`). Either fold
  the carry into the block's first row before the cumsum (bitwise), or relax 4.1's gradient to a
  tolerance. Test with `_BLOCK_BYTES` forced small, as the current tests do; otherwise every
  fixture is a single block and the claim is never exercised.
- With entry, `S1` also needs an entry-ordered scan, a blocked gather of the sorted rows. State
  it.
- `_design(X[order])`: `CoxHazard.fit` takes array-likes, and `X[order]` on a DataFrame selects
  columns. Convert with `np.asarray(X, float)` before indexing.
- `center_` and `scale_` move in the last bits (pairwise sums in another order). No caller has a
  bitwise contract on them. `hazard_factors`' per-call scale rule (`cox.py:484-511`) and
  `HazardSource.add` (`_chunked.py:1305-1316`) are untouched because `linear_predictor` is
  unchanged. Keep `_design`'s signature: `tests/studies/continuous_survival_concrete.py:296`
  imports it.

### 11. minor: scope coverage

- m-2's second loop (`longitudinal.py:1123`, the per-visit prefix loop) is neither fixed nor
  deferred.
- m-3 is claimed but not addressed. Bootstrap replicas stay serial, `baseline[index]` per worker
  is unchanged, and truncation curves still refit everything. Say "assessed: unchanged" with the
  reason.
- C-1's deferral is sound: it needs a derivation. But §1 should state the projected 1e6 cost
  after PR A: Cox about 320 fits x about 6 iterations x 50-100 s, against a walk of 300-700
  CPU-h. That makes plain that the walk is then the only dominant cost, and supports Q1's
  priority.

### 12. minor: the n_jobs independence claim needs its caveat

The result is independent of `n_jobs` for `CoxHazard`, for seeded or clonable scikit-learn
learners (`_clone` and `seed_unset` never mutate, and `clone` deep-copies a `RandomState`), and
for the propensity candidates. It is not independent for a user learner that draws from NumPy's
global generator without a `random_state`, or one that is not thread-safe (rpy2 bridges). State
this in the `n_jobs` docs; the default `n_jobs=1` keeps today's behaviour.

### 13. nit: smaller corrections

- `TREATMENT_FIT` (`_memory.py:71`) is linear in p, so it cannot "refuse equally early". The
  p-200 check is still worth running, with that rationale.
- `A` as `(sqrt(w) Z)^T (sqrt(w) Z)` (syrk) halves the flops and is exactly symmetric. Clamp a
  rounding-negative `H` to 0 first.
- Plan line references: `column_stack` is `engine.py:1415` on base (not 1394), and the nuisance
  loop is `engine.py:1508-1545`.

### 14. nit (process): implementation has started before the review

The cleverly-tmle working tree (branch `claude/project-thread-fq426a`) already has uncommitted
edits to `src/cleverly/survival/cox.py` (A1) and `tests/unit/test_cox_blocks.py`. The review
procedure lets implementation start only after a plan-review verdict. Bring the draft in line
with findings 1, 3, 4 and 10 before committing it. The draft's `_tail_rows` is the case in
finding 10.
