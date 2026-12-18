# X141 part 2 plan review 3 (plan rev 3)

Review stage: plan review, under `external-review/scaling-assessment-2026-11-14/review-procedure.md`.
Plan: `rows/X141/p2/plan.md` rev 3 (plans `cedd8deeff5`, branch `claude/x141-p2-plan`). Earlier rounds:
`plan-review-1.md`, `plan-review-2.md`. Code: cleverly-tmle main `f1be1d38`. Every finding was
checked in the code. One claim (the size of the permuted-dense reference gap) was checked with a
small one-thread experiment that called `fit_direct` directly on a hand-built tensor-cosine design
(`p = 17` and `126`, `n = 2,000` and `8,000`, theorem and appendix, 30 seeds). The script is
`perm.py` beside this review.

**Verdict: REVISE (rev 4, small). Step 2 may start now.** No blocker. Rev 3 resolves most of
round 2:

- M1: exactness is restated and the tests are bounded.
- M4: the LTMLE refit rule.
- M5: the Shift cell.
- Most of M6: a decision statistic, a tight small-n bar, the 1M bar without "or refused", wall
  caps and a 16 h budget.

The new material is sound in design:

- the shared observed Gram across members;
- the permuted-dense calibration of the C1 tolerance;
- the host-guard run rules.

Three majors remain:

- **M1 (new).** C1 runs the canonical studies at `n <= 4,000`. At those sizes a 64 MiB block
  holds a whole training set, so C1 never runs the multi-block accumulation or the uncached
  appendix path.
- **M2 (carried from round-2 m10).** The per-estimand comparison, which now reads the calibrated
  tolerance, has no defined dense or permuted-dense pipeline that would produce the numbers it
  compares.
- **M3 (round-2 M3, partly open).** The guard's Riesz phase has the wrong shape (transient
  workspace multiplied by the live problems, members' concurrency unstated, theorem against
  appendix). The calibration grid cannot reach the `p` of the cells it must predict. The
  refusal order against R-D4 is reversed on both routes.

The fixes are local to sections 3 to 5. The design in section 2 needs no change.

| component | verdict |
| --- | --- |
| Streamed moments, scales, `N_T`, inner folds | READY |
| Shared observed Gram (policies; arms by disjoint cell rows) | READY; m1 |
| Row-wise held-out loss, appendix lockstep and block cache | READY in design; m2 (cache rule), m3 (test bounds) |
| Diagnostics and prediction streamed | READY |
| Tests (section 4) | READY with m3, m4, m5 |
| Guard terms, calibration and `max_memory_bytes` | REVISE (M3, m6) |
| C1 | REVISE (M1, M2, m7, m8) |
| C2 | READY with m9, m10, m11 |

## Round-2 findings: resolution check

| round 2 | status in rev 3 | still open |
| --- | --- | --- |
| M1 bitwise claims | Resolved. Section 2 names each change of arithmetic: block partials, `dsyrk` on `sqrt(w) b`, gemm against the `p x |grid|` matrix, gemv by block length. It also states fold-order loss totals and a stable permutation. Bitwise equality is kept only for dictionary evaluation and `evaluate` against the stored `alpha`. Both are true: `_evaluate` serves both (`direct.py:323-345, 380-393`), and the bases are row-wise. | One stale phrase, and the test bounds are too tight on the near-collinear fixture (m3). |
| M2 C1 tolerance | Replaced by a calibration against a permuted dense run, with the estimand outputs under the same rule. The design is sound (see "Permuted-dense calibration" below). | The estimand numbers have no pipeline (M2). The normalization and tail behaviour are undefined (m7). |
| M3 guard term | Partly. Calibration step 2b was added, and so were the lockstep live state and the `eigh`/HiGHS/`lstsq` terms. | The shape, the grid and the pre-run predictions (M3). |
| M4 LTMLE refit | Resolved. The guard follows its host: the point guard is outer-only (`_memory.py:58-60`, `tmle.py:4608`); the LTMLE guard runs in `refit` (`estimator.py:8584`, `:10552`), and bootstrap replicates turn it off (`:10269`). Section 4 tests it. | None. |
| M5 refused C2 cell | Resolved for Shift: 100,000 x 2 has `d_c = 3` (dose added, `direct.py:121-126`), `J = floor(90,000^{1/5}) = 9`, so 730 columns. | The LTMLE cell's node widths are still not fixed before the run, and one plausible fixture is refused by R-D4 (m10). The Shift cell says "about 730"; it is exactly 730 when both covariates are continuous. |
| M6 C2 bars | Mostly. Median paired ratio, 5 pairs, a 1.10 small-n bar, 1M required to complete, per-cell caps, 16 h. My extrapolation of 1M x 3 (about `5e13` `dsyrk` flops at one thread, 120 `eigh` calls at `p = 3,376` of a few seconds each, coordinate descent scaling with `p^2`) fits the 8 h cap. | Measurement fields and bar definitions (m9). |
| M7 memory witness | Partly. A private block override was added. | The 1.3x ratio is feasible only on a fixture whose fixed part dominates the `O(n)` vectors. The scope, `n` and `p` are unstated (m4). |
| m1 pass count | Resolved: 4 values and 40 passes. | |
| m2 uncached path | Partly. The C2 appendix cell forces the cache off. | No bar for the uncached time. The cache rule is still machine-dependent, and refits are unstated (m2). |
| m3 shared Gram | Resolved (section 3). | m1. |
| m4 C1 coverage | Mostly. Both `lstsq` ranks, the `Boundedness` rank, `held_out_balance` and the `HeldOutLoss` flag were added. | `_in_range` and the `sd > 0` mask of `held_out_balance` (`diagnostics.py:312-314`) are not named (nit). |
| m5 analytic route | Resolved in wording: point guard plus `RieszStageFit`'s per-member vectors. | |
| m6 cache in the guard | Open (m2). | |
| m7 where the guard gets `p` | Partly. It reads `default_columns` or the declared width. | Refusal order against R-D4 (M3). |
| m8 refusal text, release notes | Resolved. | |
| m9 fixtures | Open. No appendix fixture with a categorical column and at least two continuous columns. The "loss from moments" mutation still asks for a changed answer (m5). | |
| m10 C1 baseline identity | Open (M2, m8). | |
| m11 section 1 evidence | Partly. `evidence/probe.py` is committed. | No raw outputs, environment record or step-0 profile file (m11). |

## Review of the new material

### Shared observed Gram: exact (checked against `direct.py:142-182, 369-377, 470-498`)

- **Policies.** `history.observed` is shared, and so is `cells = dict.fromkeys(levels, seen *
  ones)`. The weights are `data.weights` for every member, and so are the inner folds (the rng is
  `[seed, fold]`, independent of the member). So `b`, `s`, every `S_f` and `G` are identical
  across policy members, and only `b*` and `M` differ.
- **Arms.** `b_a = q(W) * 1(A = a) seen`. Each row adds to exactly one member's Gram, so one
  accumulation over the rows, split by cell, gives every arm's `S_f` with no change of value.
  The scale and the Gram divide by `W_T` over all training rows, not by the cell's weight
  (`column_scales` and `moments` use `sum(w)` of the training set). See m1.
- Two further exact savings, both optional:
  - the arms' unscaled moment `sum w q` is the same vector for every arm, because `cell_at(a,
    a) = 1`;
  - policy members could share one `Boundedness` eigendecomposition. Its basis reads `G` only,
    and only `_outside` reads `M` (`min_distance.py:266-275`).

### Permuted-dense calibration: sound, and the floor dominates in practice

- A row permutation leaves the inner folds unchanged, provided the hook permutes `units` with the
  rows. `inner_assignment` deals folds over the sorted unique labels (`np.unique`,
  `min_distance.py:553-561`), so the assignment is a function of the unit, not of the position.
  `fit_point` builds `units` before `[rows]` (`direct.py:470`), so permuting the inputs of
  `fit_direct` does this naturally. Regenerating `np.arange` after the permutation would change
  the inner folds, and with them every decision. See m7.
- The experiment: on 30 seeds the dense-against-permuted gap of `alpha` was 1e-15 to 9e-15
  relative to `max|alpha|`, under both tunings. No penalty, pass-count or sweep-count change
  occurred. Every solve ended through `_finish`.
- So in the common case the `1e-12` floor sets the tolerance (4e-12 relative). That is
  generous enough for streaming's rounding and tight enough to catch a structural defect. Every
  mutation in section 4 moves `alpha` by far more.
- The reference gap matters only when a solve ends by the sweep rule or near `PASS_TOL`. There it
  is a single random draw, and the ratio of two such draws exceeds 4 often (m7).

### Host-guard run rules: correct, but the R-D4 order is reversed

- The rules match the hosts (see the M4 row).
- On both routes the guard runs before R-D4 (M3, last bullet).

## Major

### M1. C1 never runs more than one block per fold, nor the uncached appendix path

- The canonical studies run at `n` = 500 to 4,000:
  - `riesz_point.py:90`: `LADDER = (500, 1_000, 2_000, 4_000)`;
  - `riesz_direct.py:84`;
  - `riesz_weak_overlap.py:72`: `N = 2_000`.
- At those sizes `p <= 126`, and a block of about 64 MiB holds about 33,000 rows of both states.
- Every inner fold is therefore one block, and so is every held-out set and every test fold. C1
  then exercises none of the following:
  - the accumulation of several `dsyrk` partials within a fold;
  - block boundaries in the loss, loading and balance passes;
  - the gemv-by-block-length effect that section 2 names.
- The appendix cache always fits at these sizes, so the uncached path (up to 40 dictionary passes
  over the training rows) never runs in C1 either.
- The only multi-block evidence would be the unit tests and the C2 cells. C2 compares no values.

Fix:

- Run C1 with the private block override at a small odd size, for example 97 rows, on every
  shard. Alternatively, run every shard twice, at the default block and at 97 rows. Do this for
  the streamed fit only; the dense and permuted-dense runs stay as they are.
- Force the cache off for the appendix shards in one of the two arms.
- State that the override and the cache switch are hook settings that change no value, so a
  small block must pass the same calibrated rule.

### M2. The per-estimand comparison has no pipeline to produce its numbers

- Section 5 compares the estimate, SE, interval endpoints, withheld flags and warnings under the
  calibrated rule, "4 times the dense-versus-permuted gap".
- The hook, however, runs "the dense baseline beside the streamed fit on every stage fit". One
  pipeline continues downstream, so there is no dense estimate and no permuted-dense estimate to
  compare. This is round-2 m10, still open, and the calibrated rule now depends on it.
- On the longitudinal route each node is fitted on its own history and at-risk rows
  (`longitudinal.py:290-340`). A per-stage comparison is well defined there. An estimand
  comparison needs the dense `alpha` carried through targeting.

Fix: choose one, and state it.

- **Preferred.** Three end-to-end runs per replicate, with the same seeds and outer folds: the
  streamed fit, the hook's dense fit, and the hook's dense fit on permuted rows. In each run the
  hook's representer feeds targeting. Per estimand, the streamed-against-dense gap must be at
  most 4 times the larger of the dense-against-permuted gap and `1e-12 (1 + |value|)`; the flags
  and warnings must be identical. Studies at `n <= 4,000` afford three times the cost.
- **Or** restrict the calibrated rule to stage-level quantities (decisions, ranks, `alpha`,
  `alpha*`, balance), and judge the estimands only by the secondary readout against
  `replicates.parquet` at 1e-10 SE, with drift attribution as in F2. State that this readout is
  then primary for the estimands.

### M3. The guard's Riesz phase: shape, calibration grid, pre-run predictions and refusal order

Rev 3 added calibration (step 2b), which was the main ask. Four parts are still wrong or
unspecified, and the 1M and 400k bars ("within the prediction") depend on them.

**1. The shape multiplies transients by the number of live problems.**

- The plan counts "per live problem ... `eigh` and its `syevd` workspace, `linprog`'s `A_ub` and
  HiGHS's own memory, `_finish`'s block and `lstsq`: about 90 to 110 `p^2` bytes per problem".
  Round 2's 90-110 `p^2` was the transient peak of one training set. The workspaces of `eigh`,
  `linprog` and `lstsq` live only during one call.
- The problems are solved one at a time. What each live problem holds across passes is its
  unpacked `G` (or its packed triangle) and its `Boundedness` basis, about `16 p^2` bytes.
- The phase is then `live x 16 p^2 + max transient (about 60-90 p^2)`, not `live x 100 p^2`.
  At `p = 3,376` and six live problems that is about 1.8 GB, against 6.8 GB as written.
- Fitting one coefficient on the wrong shape extrapolates badly in `p` and in the live count.

**2. Concurrency is unstated.**

- The shared-`q` pass ("one dictionary evaluation per block serves all `L` members") means the
  members' problems are live together: `6 L` problems on the appendix route, not 6.
- Under the theorem tuning the outer and inner problems need not be live together. They read only
  the summed triangles, one problem at a time.
- State both cases and count them separately.

**3. The calibration grid cannot reach the `p` it must predict.**

- With the default dictionary, `p` and `n` are tied: `p = 3,376` needs `n_train >= 15^5 =
  759,375`, and `1,729` needs `12^5 = 248,832`.
- Step 2b says "across `n`, `p`" but names no grid. Fitting at small `n` therefore stops near
  `p` = 344 to 730, and the 1M prediction is extrapolated about 4.6x in `p` (21x in `p^2`).
- Fix:
  - Declare the grid now.
  - Reach large `p` at moderate `n` with more continuous covariates (`d_c = 4`: 2,402 columns at
    `n_train = 16,807`) or a declared `UserBasis`.
  - Include at least `p` near 1,729 and 3,376, under both tunings, with one and two members.
  - Keep the X136 form: a generator, `records.json` and a pinned test. Calibrate `MARGIN`, and
    check an upper `FACTOR` (prediction at most `FACTOR` times the measured peak, `_memory.py:117-123`),
    so the phase is neither unsafe nor too conservative to admit the 1M cell on 15 GB.
- Before any C2 run, record the guard's prediction for every C2 cell in `evidence/`, so "within
  the prediction" is a predeclared number.

**4. R-D4 no longer refuses first.**

- Point route: the guard runs in `_fit_single` / `_prepare_shared` (`tmle.py:4608, 3663`),
  before `_nuisances` calls `plan_dictionaries` (`engine.py:322`).
- LTMLE route: the guard runs inside `LTMLE._preflight` (`estimator.py:8584`). `RieszLTMLE._preflight`
  calls `super()._preflight` (`longitudinal.py:982`) and only then R-D4 (`:996-1004`).
- So a fit whose dictionary exceeds 4,096 columns, with a Riesz term of `p^2` bytes, can now get a
  memory refusal in place of the R-D4 capability refusal, for example any `n` above about 1.17M
  at `d_c = 3`.
- Fix:
  - The guard runs the R-D4 check first. It either calls the same `dictionary_size_refusal` on
    its `p`, or omits the Riesz term when `p > DICTIONARY_LIMIT` and lets R-D4 refuse.
  - Test on both routes that the refusal is R-D4 at `p > 4,096` under a tiny `max_memory_bytes`.
  - Test that `planned_fits` agrees.

The cache decision (m2) belongs to the same model.

## Minor

- **m1. Shared Gram: one more mutation and the normalization.** Add a mutation that divides an
  arm's Gram or scales by its cell's weight sum rather than `W_T`. It changes `s` and `G` on any
  fixture with two arms. Say in section 3 that the arms' split Grams share the training set's
  `W_f` and `N_f`.
- **m2. The cache rule is still machine-dependent, and refits are unspecified** (round-2 m2 and
  m6).
  - Values are unaffected; time and peak are affected.
  - Fix, by declaring each of these:
    - The rule. Preferred: keep the cache when its bytes are at most a fixed fraction of the
      guard's budget. With `max_memory_bytes=None` that budget is the available memory, so add a
      hard cap, for example 2 GiB, as the continuous-time guard does for its reusable blocks
      (`settings.md:159`).
    - What a refit, which runs no point guard, does.
    - That the guard predicts the larger of the cached and the uncached peaks, or the one the
      rule picks, without circularity.
  - Give the uncached C2 arm a permitted regression, for example a median ratio of at most 3
    against the cached arm. As written, the uncached time is only recorded.
- **m3. Two test wordings will be flaky or vacuous.**
  - Section 2 still says "Row-wise values that need no reduction (`alpha` at a row ...) are the
    same expression". `alpha` at a row is a length-`p` dot product, and section 2's own next
    paragraph says gemm and gemv round it differently. Write "the same formula, rounding-level
    equal".
  - "Held-out losses and loadings within `1e-12` of the summed magnitude of their terms" can fail
    on the near-collinear fixture. There `|alpha|` is far below `sum_k |b_k/s_k| |rho_k|`, and
    the per-row difference scales with the latter. Use round 2's form:
    - per row, `|d alpha| <= 2 p eps sum_k |b_k/s_k||rho_k|`;
    - per loss, the sum of `w (2|alpha| |d alpha| + 2 |d alpha*|)` plus `n eps sum w (alpha^2 +
      2|alpha*|)`.
  - "Within `1e-12 (1 + |entry|)` scaled by the column norms" for `G` should read `c n eps s_i
    s_j`, by Cauchy-Schwarz on `sum w |b_i b_j|`. At block size 1 the sum is sequential, and on a
    fixture of `n` = 10,000 `1e-12` is below the worst case. Alternatively, state the fixture's
    `n`.
- **m4. Memory witness: scope and fixture.**
  - The "< 1.3x from `n` to `4n`" bar can be met only where the fixed part dominates: blocks,
    `K + 1` triangles, `G`, the `eigh` workspace. The `O(n)` vectors include the assignment, the
    fold permutation, the masks and, in `fit_point`, `L (1 + L)` output vectors per stage.
  - Example: at `p = 100`, a 300-row block and `n` = 20,000, the fixed part is about 1.2 MB and
    the `O(n)` part about 0.5 MB, so the ratio is about 1.9. At `n` = 2,000 it is about 1.1, and
    the test still discriminates, since one extra `n x p` copy breaks it.
  - Fix:
    - State the scope (`fit_direct`, or `fit_point` for one fold) and the `n`, `p` and block.
    - Better, assert the increment: `peak(4n) - peak(n) <= 3n (8 c) +` one block, with `c` the
      declared vector count, and the dense baseline's increment at least `3n p 8`.
- **m5. Fixtures and the moments-loss mutation** (round-2 m9, open).
  - Name the appendix fixture with a categorical column and at least two continuous ones, where
    `low_columns` differs from every prefix of the main basis.
  - The "loss from moments instead of rows" mutation should fail on the loss values against
    m3's bound, not on a changed penalty. A changed argmin may not be constructible.
- **m6. Analytic route and the point model's mechanism terms.**
  - On the direct route `RieszTMLE` fits no treatment mechanism (`fit_treatment=False`,
    `engine.py:323-331`). The point model counts the mechanism's gathers and fits anyway.
  - That is safe, but it inflates the prediction and may break the `FACTOR` upper check on Riesz
    cells.
  - Say whether the direct route drops those terms, and calibrate accordingly.
- **m7. Calibrated rule: normalization, tails and the permutation.**
  - Define each gap:
    - for `alpha` and `alpha*`, `max_i |d| / max_i |value|` per member and fold;
    - for scalars, `|d| / (1 + |value|)`.
    - Per-row relative gaps fail at rows where `alpha` is near zero.
  - Where a solve ended by the sweep rule or with a final `moved` within 10x of `PASS_TOL`, the
    reference gap is one random draw. Take the larger gap over two permutations (a reversal and
    one random), or record such fits as near-tie cases.
  - Require the hook to permute `units`, weights and both states together, and assert that the
    permuted run's inner assignment, mapped back, equals the original.
- **m8. The dense copy's identity** (round-2 m10, second half).
  - Section 3 moves the dense forms "to the C1 hook". Section 4 calls them a "test copy, itself
    shown to reproduce main bitwise". Make them one module, imported by both.
  - "Main" is no longer in the tree after the change, so say how the bitwise check is made. For
    example, commit golden `DirectFit` records and `alpha` from `f1be1d38` on the section 4
    fixtures, or have the first C1 shard compare the hook's dense pipeline against pinned main.
- **m9. C2 measurement and bar definitions** (round-2 M6, remainder).
  - Define "the pilot's spread" (for example, the larger of the IQR of the five paired ratios
    and 0.05).
  - Define "RSS above data" and "the process baseline": RSS after import and data creation, read
    at the guard marker. The 100k bar compares "above data" with main's 3.4 GB total max RSS.
    State main's above-data figure, or bar total max RSS.
  - Judge peaks on the process high-water mark (`VmHWM` or `ru_maxrss`, as section 1 does). The
    0.2 s poll can miss `eigh` and `linprog` transients, so use it only for stage attribution.
  - Record `OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS` and `MKL_NUM_THREADS`, and HiGHS's thread
    count, beside `threads_per_fit`.
  - State that no other heavy job runs during the paired cells. The plan says this only for 1M.
  - Time the small-n cells between the fit markers, not the whole subprocess, so import time does
    not dilute the 1.10 bar.
- **m10. LTMLE cell widths.**
  - A node's history is `[W, L_1, ..., L_t]`, with no treatment (`longitudinal.py:230-252`).
  - With three continuous baseline covariates and one continuous time-varying covariate, node 2
    has `d_c = 5`. With `J = 7` that is `1 + 7^5 = 16,808` columns, refused by R-D4. Node 1 has
    `d_c = 4`, or 2,402 columns.
  - Fix the fixture now (for example, a binary time-varying covariate, or none), and record each
    node's `n_columns` from `plan_regimen_dictionaries` in `evidence/` before any run, as round
    2 asked.
- **m11. Evidence for section 1 and step 0** (round-2 m11).
  - Commit the probe's raw outputs and an environment record (CPU, BLAS, versions, threads) for
    the section 1 table.
  - Commit the step-0 cProfile dump (or its sorted text) and its command under `evidence/`. The
    "done" item and its numbers exist only in the plan text.

## Nits

- Section 1: R-D4's crossover with the default 10 folds (`methods.py:730`) is `n_train = 16^5 =
  1,048,576`, so `n` of about 1.165M, not 1.31M (1.31M is the 5-fold figure). The 5.0 GB copy at
  `n_train` = 360,000 is now right.
- Section 3: `RieszTMLEMethod.__post_init__` starts at `methods.py:4114`. The budget refusal is
  at `:4159-4162`, and `:4171` is inside `with_overrides`.
- Notation: `L` is both the joint categorical levels in `p = 1 + L J^d` and the member count in
  "`L (1 + L) K`" and "`L` packed triangles". Use `m` (or `M`) for members.
- C1's decision list: add `_in_range` and `held_out_balance`'s `sd > 0` mask by name.

## What rev 4 must change

- M1: small-block and cache-off C1 arms.
- M2: the per-estimand pipelines, or demote the estimands to the parquet readout.
- M3: the phase shape (live persistent plus one transient), member concurrency, a declared
  calibration grid reaching `p` of about 1,729 and 3,376 with `MARGIN`/`FACTOR`, recorded
  predictions per C2 cell, and R-D4 before the memory refusal on both routes.
- The minors as listed.

Step 2 (moments module, solver, fit, prediction, diagnostics, section 4 tests with m3-m5 applied)
can proceed on rev 3. Steps 2b, 3 and 4 wait for rev 4.
