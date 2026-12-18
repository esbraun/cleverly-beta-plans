# X141 part 2 plan review 2 (plan rev 2)

Review stage: plan review, under `external-review/scaling-assessment-2026-11-14/review-procedure.md`.
Plan: `rows/X141/p2/plan.md` rev 2 (plans `c24545b151e`, branch `claude/x141-p2-plan`). Round 1:
`plan-review-1.md`. Code: cleverly-tmle main `f1be1d38`. Every finding was checked in the code. Two
claims were also checked with small numpy experiments on this machine (OpenBLAS 0.3.34, one
thread): blocked matrix-vector products and block-partial sums, against the whole-array forms.

**Verdict: REVISE (rev 3, small).** The streaming design is sound and value-preserving up to
rounding:

- the per-inner-fold moment sums;
- the six-problem lockstep of the appendix tuning;
- the row-wise held-out loss pass;
- the shared `q` for arm members;
- the low-basis treatment;
- the streamed diagnostics.

No blocker remains. Rev 2 adds new problems, and several round-1 fixes are still only partly
done:

- The plan claims row-wise quantities are bitwise equal to the dense forms. BLAS does not give
  that, so two of the planned tests cannot pass as written (M1).
- The "derived" C1 tolerance is infinite on the default dictionary, which always has a
  duplicated column (M2).
- The guard's solver term undercounts, it misses the lockstep's live state, and it has no
  calibration (M3).
- The LTMLE guard runs in refits, which the plan says never happens (M4).
- One C2 cell is refused by R-D4 (M5).
- The C2 bars, the small-n control and the 12 h budget are not measurable or feasible as
  written (M6).
- The memory witness cannot pass at fast-suite sizes with a 64 MiB block (M7).

Step 2 of section 7 (moments, solver, fit, prediction, diagnostics) can start once M1's test
wording is fixed. Steps 3 and 4 (guard, C1, C2) need rev 3 first.

| component | verdict |
| --- | --- |
| Streamed theorem-tuning moments, scales, `N_T`, inner folds | READY |
| Row-wise held-out loss pass | READY in design; exactness claim and test wrong (M1) |
| Appendix lockstep and block cache | READY in design (value-preserving, see below); m1, m2, m6 |
| Shared dictionary evaluation (`b = q * cell`) | READY; m3 |
| Diagnostics streamed | READY; C1 coverage missing (m4) |
| Prediction streamed | READY |
| Guard terms / `max_memory_bytes` | REVISE (M3, M4, m5, m7, m8) |
| Tests | REVISE (M1, M7, m9) |
| C1 | REVISE (M2, m4, m10) |
| C2 bars and budget | REVISE (M5, M6, m11) |

## Round-1 findings: resolution check

| round 1 | status in rev 2 | where it is still open |
| --- | --- | --- |
| B1 diagnostics | Resolved in design: the cell baseline reads column 0 (`b_0 = cell`, checked in `dictionary.py:331-362`, `diagnostics.py:396-401`); balance takes two passes; `columns()` is replaced. | Balance and the held-out-loss flag are not in C1 (m4). |
| B2 column counts, 1M admitted | Resolved: 65 ... 1,729, 3,376 and 226 match `default_columns` (rechecked). 1M x 3 is the headline cell. | No evidence directory for the section 1 table (m11). The "5.0 GB" copy figure matches neither `n_train` (4.4 GB) nor `n` (5.5 GB) (nit). |
| M1 low basis | Resolved: its own moments and an `alpha` pass. | The fixture that tells it apart from a prefix (a categorical column and at least two continuous ones) is not named in section 4 (m9). |
| M2 appendix cost | Resolved in design (lockstep, cache, pass count). | Pass arithmetic wrong (m1). The uncached path is never measured (m2). |
| M3 loss from moments | Resolved: a row-wise pass. | Its exactness is overstated (M1). |
| M4 decisions, tolerance | Partly: the decision list is longer. | Tolerance unusable (M2). No estimand tolerance. Ranks and diagnostic flags missing (m4). |
| M5 live baseline | Partly: a dense copy runs in a hook. | The per-estimand comparison needs a full baseline run. The hook's copy is not shown to equal main (m10). |
| M6 guard, not R-D4 | Resolved: R-D4 stays column-only. | LTMLE refit semantics misstated (M4). How the guard gets `p` (m7). The refusal's alternatives (m8). |
| M7 predicted peak | Partly: terms listed. | No phases, solver undercount, lockstep state, no calibration (M3). |
| M8 contract list | Mostly. | Release notes missing. The analytic-route claim is unsupported (m5). The `methods.py` line is 4160, not 4171 (nit). |
| M9 C2 measurable | Partly: repeats, pilot, small-n, policy, appendix and LTMLE cells added. | Bars undefined, budget infeasible, a refused cell, no per-cell wall caps, threads and RSS polling unstated (M5, M6). |
| M10 memory witness | Restated. | Infeasible at the default block size (M7). |
| m1-m8 | m1, m3, m4, m5, m6, m7 resolved. m2 in the list. | m8 partly: no estimand tolerance (M2). |

## Review of the new design

### Lockstep appendix: value-preserving (checked against `min_distance.py:656-714, 786-830`)

- The six problems are independent: the outer `_path` runs over `searched = grid`, the full
  grid, and does not read the inner losses (`:796-830`). So it can run in lockstep with the
  inner five.
- Each problem keeps its own state:
  - `start`: the warm start carries over the last *bounded* `c1`, because the appendix path
    `continue`s past an unbounded one;
  - `rho` and `passes`;
  - its `Boundedness` object, which every `c1` of its path reuses;
  - `converged`.
- Break conditions:
  - unbounded at a pass, then skip this `c1`;
  - `moved <= PASS_TOL(1 + max|rho|)`, with `moved = inf` at pass 1, so at least two passes;
  - `max_iter`.

  All three are known right after the solve, before the next data pass. So which problems are
  live is decided before each pass, and a problem that stops never reads a later pass. This is
  value-preserving if each problem's state machine is the dense loop's.
- One data pass per loading iteration suffices: pass `t` computes `alpha_P = (b / s_P) rho_P`
  and accumulates `sum w (bt_P alpha_P - bst_P)^2` per live problem.
- Equal up to rounding only, not bitwise (M1).

### Row-wise loss pass: same quantity, not the same arithmetic (M1)

### Shared `q`: exact (checked)

- `_columns` (`direct.py:369-377`) computes `q(observed) * cell[:, None]` and
  `q(state) * cell_at`.
- For arms, `states[code]` is the covariate array for every code (`:174`), and `cell_at` is
  1.0 or 0.0 (`:96-98`). So `q * cell` from one shared `q` is bitwise what `_columns` returns.
- The plan is right that policies need each member's states. See m3 for a saving the plan
  misses.

### Guard placement

- The point guard runs before `_fit_nuisances`, through `take_outer_check`
  (`tmle.py:3663-3664`). Turning it on for `RieszTMLE` puts the check before any learner and
  outside refits, as the plan says, but see m7.
- The LTMLE guard does not work that way (M4).

## Major

### M1. The "bitwise" row-wise claims are false under BLAS, and two planned tests cannot pass

Section 2 says row-wise quantities "are computed per row exactly as now". Section 4 requires
that "held-out losses and loadings equal the dense row-wise forms bitwise for the same blocks'
rows". On this machine:

- `A[i:i+bs] @ x`, concatenated, differs from `(A @ x)` in the last bits at block sizes 1, 7,
  999 and 1,237. It is equal at 1,000 and 1,024. OpenBLAS gemv rounds by position mod its
  unroll, and blocks that lie in one inner fold start at arbitrary offsets.
- `(A @ R)[:, 0]` (gemm with a `p x |grid|` matrix, as the planned loss pass does) differs from
  `A @ R[:, 0]` (the gemv of `riesz_loss`, `min_distance.py:522-524`).
- `np.sum` over a fold is pairwise. A sum of block partials differs from it (seen at
  n = 3,001).
- The loadings' `w @ term**2` (`:652`) and `column_scales`' `w @ b**2` are gemv reductions over
  all rows. Blocking changes their order.
- A Gram from `dsyrk` on `sqrt(w) * b` also changes each product's rounding
  (`(sqrt(w) b_i)(sqrt(w) b_j)` is not `w b_i b_j`), not only the summation order.

All of these are rounding-level changes and harmless to the design. But the exactness paragraph
is wrong, and the two bitwise tests will fail, or will be weakened on the spot.

Fix:

- Restate exactness: the dictionary blocks are bitwise; every BLAS product and reduction changes
  at rounding level.
- Keep bitwise only where it holds: block against whole evaluation of `StageDictionary.evaluate`
  and `low_columns` (elementwise `cos`, `einsum("ip,iq->ipq")`, `searchsorted`, `_codes`), and
  `DirectRepresenter.evaluate` against the stored `alpha` (same function, same partition).
- Test losses and loadings against the dense forms with a stated bound. For example:
  - per row, `|d alpha| <= 2 p eps |b/s| |rho|`;
  - per loss, `<= 4 eps sum w (alpha^2 + 2|alpha*|)`.
- Say whether the Gram uses `dsyrk` on `sqrt(w) b` or `(b w)' b`.
- State that the loss totals add per-fold sums in fold order 0..K-1, as `totals[c1] +=` does.
- State that the row permutation is stable, so rows keep their order within a fold.

### M2. The C1 tolerance is infinite on the default dictionary, and the estimand tolerance is missing

The tolerance `|d alpha| <= 64 eps kappa(G) ||rho|| ||b/s||` fails for three reasons:

- **`G` is always singular.** The default dictionary repeats column 0 bitwise: the cell, and the
  tensor's constant times the cell (`_finish` docstring, `min_distance.py:473-476`). So
  `kappa(G)` is infinite, or about `1/eps` in floating point, and the bound passes anything.
- **It leaves out the solver's stopping rules.** A solve that ends by the sweep rule
  (`SOLVER_TOL = 1e-12`, `:91`) rather than by `_finish` can move by about
  `1e-12 (1 + max|rho|)` per sweep it gains or loses. That is about 70 times
  `64 eps (1.4e-14)`, so a well-conditioned fit would raise false alarms. The appendix's
  `PASS_TOL = 1e-6` matters the same way when the pass count is equal but the last `moved` is
  near the threshold.
- **No tolerance is stated for the estimand outputs.** Section 5 compares the estimate, SE,
  endpoints, flags and warnings, but gives a tolerance only for the secondary parquet readout.
  Round-1 M4 asked for one ("within a stated fraction of an SE").

Fix:

- Use the condition number on the range: the largest eigenvalue over the smallest one above
  `Boundedness`'s floor `max|lambda| p eps` (`:268-270`). Or use `G_AA` after merging
  bitwise-equal columns.
- Add a stopping term, for example `+ 16 SOLVER_TOL (1 + max|rho|) ||b/s||` when either solve
  ended by the sweep rule. Record which way each solve ended, by `_finish` or by the sweep rule.
- Or calibrate the tolerance empirically and fix the rule now: run the dense hook twice, the
  second time on a stable reversal of the row order (a change of summation order only). Require
  the streamed-against-dense gap to be at most `C` times the dense-against-dense gap, with `C`
  declared.
- State the estimand tolerance before running. For example, `|d estimate| <= 1e-6 SE` and
  `|d SE| <= 1e-6 SE`, with withheld flags and warnings identical. Exempt any replicate with an
  attributed near-tie flip, and record it.

### M3. The guard's Riesz term undercounts the solver, misses the lockstep's live state, and has no calibration

Round-1 M7 is only half done.

- **The solver term is "about `3 p^2` doubles" (`24 p^2` bytes).** In the code, one training set
  holds:

  | array | bytes |
  | --- | --- |
  | unpacked `G` | `8p^2` |
  | block Gram temporary | `8p^2` |
  | `eigh` vectors | `8p^2` |
  | `syevd` workspace | about `16p^2` |
  | `_basis` | `8 p rank` |
  | `linprog`'s `A_ub` from `np.block` (`:315`), `2p x (rank+1)`, and its hstack temporary | up to `32p^2` |
  | `_finish`'s `gram[np.ix_(A, A)]` | up to `8p^2` |
  | `lstsq` (gelsd) workspace | several `p^2` |

  That comes to about `90-110 p^2` bytes, 4-5 times the plan's figure: about 1.1 GB at
  `p = 3,376`. Also, `A_ub` is a numpy array, which `tracemalloc` does count. Only HiGHS's
  internal copies and its factorization are invisible to it.
- **The lockstep keeps six problems live at once.** Each holds its `G` (or unpacks it from a
  packed triangle on every solve) and its `Boundedness` basis (`p x rank`) across all passes.
  That is about `6 x 16 p^2` bytes, or 1.1 GB more at `p = 3,376`, and it is not in the term.
- **The prediction is not written as phases.** It has no maximum over outcome regression,
  accumulation, solve, and prediction with diagnostics. It does not say whether the `L` members'
  `K` triangles are live together (they are, if one pass serves all members).
- **It has no calibration.** "The margin covers them" assumes X136's `MARGIN = 1.35`
  (`_memory.py:117`), which was calibrated on point-TMLE phases, covers HiGHS and LAPACK. The C2
  bar "RSS within its prediction" then tests an uncalibrated formula on the acceptance cells. If
  it fails, the only remedies change the guard after seeing the results, which the procedure
  forbids.

Fix:

- Write the term as phases with the counts above.
- Count the six live problems on the appendix route.
- Calibrate a `p^2` factor on RSS over a declared grid. For example, `p` in {344, 730, 1,729} at
  fixed small `n`, with theorem and appendix tunings, in a calibration run separate from C2, as
  X136 and X106 did, with a generator and a pinned test.
- C2 then checks the calibrated prediction on held-out cells.

### M4. The LTMLE guard runs in refits; the plan says the Riesz term never does

- The point guard is outer-only (`_memory.py:58-60`, `take_outer_check`).
- The LTMLE guard is not. It runs in every `fit` with `_check_memory = True`
  (`longitudinal/estimator.py:8584`), and only bootstrap replicates turn it off (`:10269`).
  `refit` (`:10516-10552`) calls `estimator.fit(data)` on a copy, so the guard runs there.

So for `RieszLTMLE`, a Riesz term "checked once in the outer fit ... never in refits" either:

- runs in every refutation refit (today's LTMLE behaviour, with the M6 risk from round 1 of a
  refusal in the middle of a refit); or
- needs the outer-only gate added to the LTMLE guard, which changes every LTMLE-family class.

The section 4 test "never runs in a refit" will fail on `RieszLTMLE` as built.

Fix: choose one and say so.

- Preferred: keep LTMLE's semantics for the whole prediction, and state that a refit of the same
  `n` rechecks it.
- Or skip the Riesz term when `_frozen_folds` is set, and test that.

### M5. The C2 Shift cell at 100,000 x 3 is refused by R-D4

- A policy's history adds the dose as a declared continuous column (`direct.py:121-126`). With
  three continuous covariates, `d_c = 4`.
- At `n_train = 80,000`, `J = 9`, so `p = 1 + 9^4 = 6,562 > DICTIONARY_LIMIT = 4,096`.
  Rechecked with `default_columns(4, 1, terms_per_column(80000))`.
- So the baseline "yes" and the bar "no slower; RSS within prediction" cannot run.
- At 30,000 x 3 the policy has 2,402 columns, larger than the arm case at 100k.

The two-node `RieszLTMLE` cell has the same gap. Its per-node histories, and so `p` and whether
R-D4 admits it, are not stated.

Fix:

- Make the Shift cell 100,000 x 2 covariates (`d_c = 3`, 730 columns), or 30,000 x 3 (2,402
  columns).
- Record `n_columns` for every C2 cell, from `plan_dictionaries` on the fixture, in the evidence
  before any run. Do the same for each LTMLE node.

### M6. The C2 bars are not measurable, the small-n control is nearly vacuous, and the budget does not fit

- **"No slower than baseline"** names no statistic. Three alternating pairs give a median and a
  range, not a decision.
  - Declare a decision rule, for example: the median paired ratio is at most `1 + delta`, with
    `delta = max(0.05, 2 x` the pilot's coefficient of variation of paired ratios`)`.
  - Let the pilot set the repeat count, as the procedure says, not confirm a count of 3 fixed in
    advance.
  - A pilot of two runs cannot estimate dispersion. Use at least five pairs at 30k.
- **The small-n bar** "`1.25 x baseline + 2 s`" lets the 2,000-row cell (1.2 s) take 3.5 s, a
  2.9x regression.
  - At these sizes one 64 MiB block holds the whole training set, so the candidate does the
    dense work plus the lockstep and loss bookkeeping. A tight bar is achievable.
  - Use, for example, `<= 1.10 x baseline + 0.3 s`, as round 1 suggested, with an absolute floor
    taken from the pilot's spread.
- **The 1M bar** "completes ... or is refused by the guard" passes on a refusal.
  - With the term corrected (M3), the predicted peak at `p = 3,376` is a few GB, far below 15 GB.
    So a refusal would mean the guard is wrong, not that the cell cannot be held.
  - Require completion, with RSS at or below the calibrated prediction, under a declared per-cell
    wall cap. Past the cap the run is censored, per the procedure, and fails the capacity claim.
- **The 12 h budget does not fit "three repeats each".**
  - The baseline 100k cell alone is 3 x 372 s.
  - The 1M cell is predicted at "hours". At `p = 3,376` the Python coordinate descent is
    `3,376` iterations per sweep, and 60 eighs and up to 60 `linprog` calls run per fit (the
    `Boundedness` note gives about 8 s per call at `p = 2,048`).
  - Three 1M repeats can take the whole budget.
  - Fix:
    - Run 400k and 1M once each. They have no baseline to pair with and claim no ratio.
    - Give each a declared wall cap.
    - Set the total budget after the step-0 profile, by extrapolating from 30k and 100k.
- **Measurement fields** from the procedure are still missing:
  - thread settings (`OMP`, `OPENBLAS` and the HiGHS threads);
  - the RSS sampling method and interval, and process-tree coverage;
  - stage markers (import, data, fit, result) in bounded subprocesses;
  - what "process baseline" RSS means (measured after import and data creation?).
- **100k gets no memory bar**, although memory is the primary benefit. Set a declared RSS ceiling
  (for example, at most half of the baseline's 3.41 GB), or say why none is set.

### M7. The memory witness cannot pass at fast-suite sizes

- The block is about 64 MiB of rows, chosen from `p` alone. At `p` of about 100, that is about
  42,000 rows (arms share `q`, so 84,000).
- At any `n` the fast suite can afford (`LIMIT_MIB = 1536`), the whole training set is one
  block. The traced peak then grows about 4x from `n` to `4n`, and the "< 1.3x" test fails.
- It can pass only above about `n = 50k` at `4n = 200k`, which is a `HEAVY` test, and the dense
  reference at the base size makes it heavier still.

Fix:

- Give the block function a private override, a module constant read at call time, and run the
  witness at a block of a few hundred rows.
- Pin the default block function separately, as a pure function of `p`.
- Assert growth of at most one block plus the declared `O(n)` vectors.
- Leave the cache off in that test, or force it off; the appendix cache scales with `n` by
  design.

## Minor

- **m1. Pass count arithmetic.** `APPENDIX_GRID` has 4 values (`min_distance.py:84`), not 8.
  - In lockstep there are at most `4 x 10 = 40` loading passes per member-fold. Add one Gram
    pass with the low moments, the loss pass, and the diagnostics.
  - The first pass of every `c1` reads the same `alpha_low`, because `_path` recomputes
    `_low_start` per `c1` (`:691`). So the first-pass loadings can be computed once per problem
    and reused: at most `1 + 4 x 9 = 37` passes.
  - Fix the "80" and the "8 values".
- **m2. The uncached appendix path is never measured.** The 30k appendix cell will keep the
  cache, since the budget is large.
  - The expensive path, with up to 40 dictionary evaluations of the training rows, runs only
    when the cache does not fit. No C2 cell exercises it.
  - Add a forced-no-cache arm to the 30k appendix cell, or a 100k appendix cell, with a declared
    permitted regression.
  - Also state the cache rule exactly. "When the guard's budget holds" reads available memory
    when `max_memory_bytes` is `None`, so time and memory, though not values, depend on the
    machine. Say what a refit (no guard) does.
- **m3. Policies share the observed Gram exactly.** For policies,
  `cells = dict.fromkeys(levels, seen * ones)` and `history.observed` is shared (`direct.py:176-182`).
  - So `b`, the scales, `S_f` and `G` are identical for every policy member; only `b*` (and `M`)
    differ.
  - Accumulating one Gram for all policy members is an exact `L`-fold saving on the dominant
    cost. The inner folds are already shared, since the rng is `[seed, fold]`.
  - For arms, `b = q * 1(A=a) seen`, so each member's Gram can run over its own cell rows only.
    The other rows add exact zeros. That is also an `L`-fold saving with no change in value.
  - Either is optional, but say whether the members' Grams are computed over all rows or over
    each member's own rows.
- **m4. C1 does not cover every discrete decision or every diagnostic.** Add:
  - the `Boundedness` rank (eigenvalues above the floor, `:269-270`) and `_in_range`;
  - the `lstsq` ranks in `_finish` (`:482`) and in `_low_start` (`:725`, `rcond=None` on a
    possibly singular low Gram);
  - the sign pattern at `_finish`;
  - `held_out_balance` and its `sd > 0` mask (`diagnostics.py:310-312`);
  - the `HeldOutLoss` flag `fitted < min(0, baseline)` (`:285`).

  Round-1 B1 asked for the balance in C1.
- **m5. Analytic route under the point guard.** The plan says the analytic route's arrays "are
  the point TMLE's".
  - `RieszTMLE` keeps per-member `RieszStageFit` records per draw: copies of `alpha`,
    `alpha_star`, `omega_observed`, `omega_plugin` (`n x L`), and the initial and targeted
    vectors (`engine.py:158-181`). It also builds `column_stack`s of the members' `alpha` and
    `at` (`:339-342, 383-384`).
  - `vector_count` was calibrated on TMLE's kept vectors, not these.
  - Count them (an `L^2 n` term), or keep the analytic route refusing.
- **m6. The block cache and lockstep state in the guard.** Spell out how the guard decides
  between the cached and the uncached prediction, so the decision is not circular.
- **m7. Where the guard gets `p`.** `take_outer_check` runs before `_fit_nuisances`
  (`tmle.py:3663`), but `plan_dictionaries` runs inside it (`engine.py:322`).
  - The guard must compute `p` per draw itself: `default_columns(d_c, L, terms_per_column(n_max))`
    with `history_kinds`, or a call to `plan_dictionaries`, which may raise R-D4 first.
  - Say which, and keep the refusal order (R-D4 before the memory refusal) deterministic.
- **m8. The refusal text.** Round-1 M6 asked that the memory refusal name `max_memory_bytes=`
  together with R-D4's alternatives (a smaller dictionary, `AnalyticRepresenter`). The release
  notes are missing from section 3's list.
- **m9. Fixtures.** Name the appendix fixture with a categorical column and at least two
  continuous ones, where the low basis differs from every prefix (round-1 M1).
  - The mutation "loss from moments instead of rows on a near-collinear fixture" may not flip
    the argmin on any fixture you can build. Let it fail on the loss values against the M1 bound
    instead of on the decision.
- **m10. The C1 baseline's identity.**
  - The hook runs "the current code, moved into the hook". Show that this copy reproduces
    pinned main bitwise on at least one study shard (same seed, same output).
  - The per-estimand comparison needs both pipelines end to end, not one stage fit beside
    another. Say how:
    - preferred: paired processes, pinned main against the candidate, same seeds;
    - or: the hook's dense `alpha` fed downstream in a second run.
- **m11. Evidence for section 1.** Round-1 B2 asked for the section 1 table's command, raw
  records and environment in a dated evidence directory. Rev 2 names none. Put it with the step-0
  profile.

## Nits

- Section 1: one dense `n_train x p` copy at 400k is 4.4 GB (`320,000 x 1,729 x 8`), or 5.5 GB at
  `n`. 5.0 GB is neither.
- Section 3: `RieszTMLEMethod.__post_init__`'s refusal is at `methods.py:4160-4163` at
  `f1be1d38`.
- Section 2: "a row belongs to four inner training sets and the outer one" is right for 5 inner
  folds. Say "`K - 1`" so the statement also covers `inner_folds != 5`.

## What rev 3 must change

Before steps 3 and 4:

- M1: restate exactness, and change the two bitwise tests to bounded ones.
- M2: range-restricted conditioning, a stopping term (or the dense-against-dense calibration),
  and an estimand tolerance.
- M3: the solver and lockstep counts, phases, and a separate calibration.
- M4: the LTMLE refit rule.
- M5: a feasible Shift cell, and the `n_columns` of every cell.
- M6: a decision statistic, a tight small-n bar, the 1M bar without "or refused", per-cell wall
  caps, a feasible budget, and the measurement fields.
- M7: the block override in the witness.
- The minors as listed.

The section 2-3 streaming design needs no structural change.
