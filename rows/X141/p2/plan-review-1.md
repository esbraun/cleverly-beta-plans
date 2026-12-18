# X141 part 2 plan review 1 (plan rev 1)

Review stage: plan review, against the review procedure
(`external-review/scaling-assessment-2026-11-14/review-procedure.md`). Plan:
`rows/X141/p2/plan.md` at plans `5c4d5102908` (branch `claude/x141-p2-plan`). Code: cleverly-tmle
main `f1be1d38`. Every finding below was checked in the code. Line numbers refer to that
revision.

**Verdict: REVISE.** The core identity is right: G, M, the scales and the theorem tuning's
held-out losses are per-inner-fold weighted sums. But the plan leaves out a dense `n x p` reader
that runs on every fit (the diagnostics), so the 400k bar cannot be met as planned. It also gets
the column count of its own fixture wrong, and with it what R-D4 admits, so C2 leaves out the
admitted case the row was scoped on. The appendix start is not a prefix of the columns. The
byte term goes into the wrong mechanism. The C1 and C2 designs are not yet measurable as the
procedure requires.

| component | verdict |
| --- | --- |
| Streamed theorem-tuning moments (G, M, scales, boundedness, CD) | READY in principle; fix M3, M4 |
| Appendix tuning streamed | REVISE (M1, M2) |
| Prediction (`_evaluate`) streamed | READY; m4, m5 |
| Diagnostics | REVISE (B1): missing from the plan |
| Byte term / `max_memory_bytes` | REVISE (M6, M7, M8) |
| Tests | REVISE (M10, m2) |
| C1 | REVISE (M4, M5) |
| C2 and bars | REVISE (B2, M9) |

## Blockers

### B1. The direct diagnostics build dense `n x p` arrays on every fit, and the plan leaves them out

`riesz/diagnostics.py:360-421` `direct_diagnostics` calls `representer.columns(fold, level,
None)` and `representer.columns(fold, level, level)` (`direct.py:349-366` -> `_columns`, the
whole dictionary at every row). That is two full `n x p` arrays per outer fold per member. On top
come `observed[test] / fit.scales`, `star[test] / fit.scales`, and in `held_out_balance`
(`:288-315`) `term` and `(term - mean) ** 2`: about four more test-row-sized `p`-wide arrays. It
runs on every fit, not on request. The point route calls it in `stage_records` (`engine.py:156`,
called from `:591` once per draw and group). The longitudinal route calls it in `_record`
(`longitudinal.py:741`) once per node. Once the solver is streamed, this becomes the peak. At
400k rows with 1,729 columns (B2), the two whole-`n` arrays alone are 11 GB, so the bar "400k x
3 completes under 8 GB" fails, and the byte prediction leaves this phase out.

Fix: add the diagnostics to section 3 and to the memory model.

- The cell-only baseline reads only column 0, which is the cell itself (`b_0 = cell`; at the
  intervention state it is `cell_at`). It needs no dictionary evaluation.
- `held_out_balance` streams over the test rows of each fold. Take two passes, the weighted
  column means first and then the centred squares, so the change is summation order only. Do
  not use a one-pass `E[t^2] - mean^2`, which cancels, and do not merge blocks Welford-style
  unless you justify it.
- Replace `DirectRepresenter.columns()` (public on the stored representer, `n x p`) with a
  block iterator over a fold's test rows, or remove it.
- Add the balance to the C1 comparison and to the memory witness.

### B2. The column counts in section 1 are wrong, so R-D4 admits the scoped 1M case and C2 leaves it out

For an arm mean the stage history is the covariates alone, and the treatment lives in the cell
(`direct.py:118-121`, `point_history` `:159-171`). With three continuous covariates and no
categorical one, `L = 1` and `p = 1 + J^3`. I checked this with `fit_dictionary` on main:

| n_train | J | `n_columns` |
| --- | --- | --- |
| 1,600 | 4 | 65 |
| 6,400 | 5 | 126 |
| 24,000 | 7 | 344 |
| 80,000 | 9 | 730 |
| 320,000 | 12 | 1,729 |
| 800,000 | 15 | 3,376 |

The plan's "1 + 2 J^3" (129 ... 3,457) appears only when the history has a binary covariate,
and section 1 describes none ("two arms" are not joint levels). Consequences:

- One dense copy at 400k is about 5.5 GB, not 11 GB.
- "The scoped 1M-row figure (J = 15, 6,751 columns with two arms) is refused by R-D4" is false.
  1M x 3 continuous has 3,376 <= 4,096 columns and is **admitted**. It is the scope's own figure
  ("3,375 columns at d = 3"). The default stays admitted until `J = 16`, that is
  `n_train >= 16^5 = 1,048,576`, about 1.31M rows at 5 folds.
- The 1M x 2 continuous cell has `1 + 225 = 226` columns, not 451.

Fix:

- Restate section 1 from recorded `StageDictionary.n_columns`, and commit the evidence: command,
  raw records and environment. The table has no evidence directory today, and the procedure
  needs one.
- If the fixture did have a binary covariate, say so, and add the 3-continuous-only fixture.
- Add **1M x 3 continuous (3,376 columns)** to C2 as the headline cell, with a declared wall
  budget and the procedure's censoring rule. Remove the 2-continuous cell or keep it as a
  secondary one.
- Re-derive the byte figures from the true `p`.

## Major

### M1. `b^low` is not a prefix of the dictionary columns

Section 2 says "its start `b^low` is a fixed prefix of the columns (`low_size`), so its moments
are a sub-block of the same sums". In the code, `_low` (`direct.py:396-405`) evaluates
`StageDictionary.low_columns` (`dictionary.py:364-390`): the column 1, the **empirical-CDF main
term** `u` of each continuous column (not a cosine), and the categorical indicators after the
first level. That is a different basis, of at most `1 + d_c + sum(levels - 1)` columns, then
`[:, :keep]`. `_low_start` (`min_distance.py:717-727`) also returns a row-wise `alpha = b^low'
rho^low`, which the first loading pass reads per row. An implementation that follows the plan
would change the appendix start and move results; `riesz_direct`'s D-appendix arm would catch
it, but late.

Fix: accumulate the low columns' own per-inner-fold sums (`k x k` and `k`, small). Evaluate
`low_columns` per block in the first loading pass of each training set to form `alpha`. Add a
streamed-versus-dense appendix test whose fixture has a categorical column and two or more
continuous ones, so the low basis differs from every prefix.

### M2. The cost of the appendix tuning is not designed or bounded

Each loading pass needs `alpha = bt @ rho` from the previous pass (`min_distance.py:697-709`),
and the grid is warm-started in sequence (`start = rho`). Streamed, every pass is a full pass
over the training rows at both states, re-evaluating the dictionary. Count per member per outer
fold, with `|APPENDIX_GRID| = 4` and `max_iter = 10` by default (`direct.py:464`):

- one at a time: up to 5 inner sets x 4 x 10 passes plus the low pass, then 40 more for the
  outer set, about 240 passes;
- in lockstep across the 5 inner sets: about 80.

The dense code evaluates the dictionary once. The plan says "one more streamed pass" per
loading pass but designs no lockstep (`_path` is a per-training-set loop today). It states no
time regression, and C2 has no appendix cell.

Fix:

- Design the lockstep: pass `t` of all live inner fits in one data pass, with each row
  contributing to the `K - 1` inner training sets that contain it.
- When the predicted bytes allow, keep the evaluated blocks resident. They are the same columns
  bit for bit, so the path stays exact, and you only stream when they do not fit.
- State the expected number of passes.
- Add appendix cells (a small control and 100k) with a declared permitted regression.

### M3. The held-out loss computed from moments is not "summation order only"

`rho_s' S_H rho_s - 2 m_H' rho_s` has an absolute rounding error of order
`eps |rho_s|^2 ||S_H||`. The row form `sum w (alpha^2 - 2 alpha*)` (`min_distance.py:502-525`)
has an error of order `eps sum w alpha^2`. With near-collinear tensor columns, `|rho|` is much
larger than `|alpha|`. The duplicate cell column (B2's `L = 1` case, `min_distance.py:475-477`)
already makes `G` exactly singular. So the moment form is a different floating-point computation
whose error depends on the conditioning, and it feeds the argmin directly.

Fix, either of:

- (preferred) After all inner paths finish, take one streamed pass over the outer training rows
  that computes `block / s_f @ R_f`, with `R_f` the `p x |grid|` coefficients of inner set `f`,
  and accumulate the row-form losses on each held-out fold. That is exact up to summation order,
  and cheap next to the Gram pass.
- Derive the bound and test it on a near-collinear fixture.

Either way, record each fit's loss gap (best minus second best, relative) in C1.

### M4. The decision list is incomplete, and the C1 tolerances are not derived

"The penalty choice ... can flip on an exact tie" understates the problem: near ties within
rounding flip too. These other discrete decisions also read the moments:

- `Boundedness`: the eigenvalue floor `max|lambda| p eps` for the rank, `RANGE_TOL`, and the
  two certificates with `BOUND_TOL` (`min_distance.py:266-307`). Under the theorem tuning the
  path `break`s at the first unbounded value (`:684-685`), which sets every smaller value's loss
  to `inf`.
- The acceptance of `_finish`: exact sign-pattern equality, then `SOLVER_TOL` residual and KKT
  slack (`:457-499`).
- `MAX_SWEEPS`: `converged` decides `riesz_score_unsolved`, which withholds the interval
  (`direct.py:495-504`).
- The appendix pass count against `PASS_TOL`.

"Coefficients within 1e-10 relative" comes from no numerical contract. A change of `G` at
rounding level moves `rho` by about `cond(G_AA) eps`, and the duplicate column (the cell
column, and the tensor constant times the cell) makes the split between copies non-unique
(`DirectFit.active` docstring: "can differ by one between equal representers").

Fix: C1 records and compares, per stage fit:

- the chosen `c1` and the `inf` pattern of `losses`;
- `converged`, `selection_converged` and `passes`;
- `sweeps`, reported only;
- the representer (`alpha`, `at[...]`) within a tolerance tied to `cond(G_AA) eps` with a floor;
- coefficients only as `rho / s` summed over duplicate-column groups;
- the estimate and SE within a stated fraction of an SE.

Any flip is attributed by its recorded loss gap or certificate margin. State the tolerance
before running.

### M5. C1 compares against dense code that section 3 deletes, and against artifacts that carry drift

Section 3 removes the dense forms ("no backward compatibility"), yet the C1 hook compares each
stage fit "against the dense code". Comparing replicates with the committed parquet also mixes
this change with dependency and main drift since each study's run (the asymmetric screen
records R1 runs at `20e63ff9`, `1c9b0202`, `a6f56b3a` and `8a03c449`).

Fix: the C1 harness runs baseline (pinned main, dense) and candidate on the same machine, inputs
and seeds:

- capture each stage's `fit_direct` inputs, or run both revisions in paired processes;
- compare per fit as in M4;
- keep "within tolerance of the committed parquet" as a secondary readout, with drift attributed;
- keep any dense reference that tests need under `tests/`, not `src/`.

The four studies are the right set: they are the only manifests that hash
`riesz/min_distance.py` and `riesz/direct.py`. None of them has clusters, sampling weights or a
fixed penalty, so the unit equivalence tests must carry those (m2).

### M6. The byte term belongs in the memory guards, not in R-D4

R-D4 is a deterministic capability refusal: `CapabilityError`, roadmap R2
(`_refusals.py:277-320`), listed in `riesz-tmle.md:158-166` and in the refusal records. It runs
in `plan_dictionaries`, which every `_nuisances` and `_plan_extras` call reaches
(`engine.py:322`, `:440`), so it runs in refits too. A condition that reads free memory there
makes a capability answer depend on the machine and on the moment, and it can refuse in the
middle of a refutation or a repeat.

The library already has the pattern the plan needs:

- The point guard (`estimators/_memory.py`): `PointCounts`, `predict` as a maximum over phases,
  the calibrated `MARGIN`, `PointMemoryError`, the once-per-outer-fit `outer_check`, and
  `preview_note` in `planned_fits`. `RieszTMLE` switches it off (`engine.py:213-215`,
  `_point_memory_guard = False`).
- `RieszLTMLE` already runs LTMLE's guard. `_check_memory` stays `True` and is not overridden
  (`longitudinal/estimator.py:6513`, `:8584`), it reads free memory, and it counts no Riesz
  array.

Fix:

- Keep R-D4 column-only.
- Add a Riesz phase to the point guard's prediction for the direct route, turning
  `_point_memory_guard` on.
- Override `_memory_check` in `RieszLTMLE` to add the largest node's Riesz phase, the way
  `longitudinal/collaborative.py:2065` adds its selection model.
- Use the existing error classes, the outer-check-only rule and the preview note. "`planned_fits`
  refuses the same" conflicts with the point guard's preview, which adds a note and does not
  refuse; say which one applies.
- The refusal's alternatives name `max_memory_bytes=` as well as R-D4's alternatives.

### M7. The predicted peak counts the solver and misses most of the process (question 3)

At the Riesz phase the process also holds:

- the data and the outcome regression's cross-fit predictions, per draw;
- the `PointHistory`: for policies, an `hstack` copy `n x (d+1)` per policy (`direct.py:180`)
  and an `n` cell vector per member;
- the members' `alpha` and `at[state]`: `L (1 + L)` `n`-vectors per draw, kept for all `R`
  repeats;
- `DirectFit.inner_folds`: `n_train` int64 per member per fold, kept in the result;
- on the longitudinal route, every node's history (the `planned` dict holds all nodes,
  `longitudinal.py:455-466`), the per-node `DirectRepresenter`s, and LTMLE's own arrays.

The solver's working set is also larger than stated:

- `L` sets of `K` packed Grams if the members accumulate in one pass;
- the block Gram temporary (`8p^2`) and the unpacked `G` (`8p^2`);
- `eigh` vectors (`8p^2`) plus the LAPACK `syevd` workspace (about `16p^2`);
- `_basis` (`8 p rank`);
- `linprog`'s `A_ub` from `np.block` (`2p x (rank+1)`, with an hstack temporary: up to about
  `32p^2`) and HiGHS's internal copy and IPM factorization, which `tracemalloc` cannot see;
- the `_finish` block.

Block temporaries come to about 4-6 block sizes: Tensor `einsum` intermediates, the
`column_stack` copy, the cell multiply and the `/ scales` copy.

Fix: write the prediction as phases (outcome regression; Riesz accumulation; solve; prediction
and diagnostics) inside the guard's maximum. Calibrate a `p^2` factor on RSS, as X136 did for
the point guard. State it for `R` repeats, `L` members and `T` nodes.

### M8. The `max_memory_bytes` contract changes are not listed

To be changed with the guard:

- `RieszTMLEMethod.__post_init__`'s refusal (`methods.py:4171-4174`);
- the text of `memory_budget_refusal`, which names the guarded fits (`:1538-1562`);
- the `Runtime` docstring (`:1189-1198`);
- `RieszTMLE._point_memory_guard` and `_point_memory_scope` (`estimators/tmle.py:5414-5460`);
- `tests/unit/test_point_memory_guard.py:920` ("RieszTMLE runs no memory guard");
- `run-time-and-memory.md`: the "Six kinds of fit" paragraph, the list of refusing fits
  (`:256-262`) and the table;
- `settings.md:159`;
- `methods-learners.md:362`;
- the R-D4 section of `riesz-tmle.md`;
- the release notes.

Decide the analytic representer too. The method refuses the keyword for every representer
today, but the plan covers only the direct one. Say whether the analytic point route enters the
point guard (it fits the mechanism as TMLE does) or keeps refusing. If it keeps refusing, the
refusal becomes specific to the representer. On the longitudinal route, the method-level refusal
currently stops the keyword from reaching a guard that already runs.

### M9. C2 cannot yet be measured under the procedure, and the 100k time bar is unfounded

The procedure asks for each of the following, and C2 has none of them yet:

- **Repeats and noise**: paired, alternating, repeated runs with a declared count and
  uncertainty summary, and a noise pilot. The 372 s baseline is a single run on a shared cloud
  machine.
- **Small-data control**: no bar at n = 2,000 or 8,000. Add one, for example a ratio of at most
  1.1 or an absolute +0.3 s.
- **Wall budgets**: none declared for 400k or 1M, and no censoring rule.
- **Cells**: no longitudinal (`riesz_regimen`-style) cell, no policy (MTP) cell and no appendix
  cell (M2), although the plan changes all three routes.
- **Measurement**: thread settings, RSS polling and process-tree coverage are not stated.

"No admitted default fit runs out of memory" cannot be measured as a universal claim. Restate it
per cell: each cell either completes with RSS at or below its prediction, or is refused before
any learner.

The bar "100k x 3 time at most half of 372 s" has no 100k profile behind it. The only profile
is at 30k. At 100k (`p` = 730, or 1,459 under the plan's count), `eigh` (`p^3` per training set,
6 per member-fold), `linprog`, and the Python coordinate descent (a `p`-long Python loop per
sweep) do not change with streaming. Profile 100k on the baseline first, then set the time bar
from the share that streaming can remove. That fixes it before any candidate run, which the
procedure allows. Also state what remains expensive, as the procedure requires.

The order is inconsistent too: the per-cell memory bar needs the guard (section 7 step 3), but
C2 runs in step 2.

### M10. The memory witness is unsound and too heavy for the fast suite

- `tracemalloc` sees numpy's data allocations but not the LAPACK workspace (`umath_linalg`
  allocates it directly) or HiGHS. "Under a stated multiple of `p^2`" therefore under-reads the
  solver.
- At n = 60,000 with three continuous columns the training size is 48,000, so `J = 8` and
  `p = 513`, not "about 700". The dense reference holds several 0.2-0.3 GB copies, which exceeds
  `LIMIT_MIB = 1536` (`tests/memory_budget.py:65`): the test would need `HEAVY` and many seconds
  of the fast suite.

Fix:

- Fast-suite witness: the traced peak of one stage fit does not grow with `n`. Fit at `n` and
  `4n` with a fixed declared dictionary of about 100 columns, and require the difference to be
  at most one block plus the `O(n)` vectors. Run no dense reference at the large size.
- Check prediction against peak on RSS in the C2 harness, where native allocations count.

## Minor

- **m1. Quantities missing from section 2.** The row count `N_f` of each inner training set
  (`penalty_level` and `inflation` read `b.shape[0]`, all training moment rows, not
  `sum w`), and `inner_sizes`. Also state that `inner_assignment(units[rows], ...)` and its rng
  (`[seed, fold]`, or `[seed, fold, stage]` on the longitudinal route) are called exactly as now,
  so the inner folds are bitwise unchanged.
- **m2. Mutation controls.** As listed they have something to detect only if the fixtures make
  each term nonzero. Add these:
  - outer-fold scales used for an inner set;
  - the penalty's `n` read from `W_f`;
  - held-out rows scaled by their own scales;
  - the observed cell applied at the intervention state. For arms `cell_at(member, member) = 1`,
    so this is visible only on policies with a missing outcome, where the observed cell carries
    `seen`;
  - predictions at another arm's state not exactly 0 (`cell_at = 0`);
  - inner folds assigned by row rather than by unit, which needs clusters larger than one;
  - a dropped weight, which needs non-uniform weights;
  - a bitwise test that block evaluation of `StageDictionary.evaluate` and `low_columns` equals
    whole evaluation.
- **m3. User bases.** `DirectRiesz(dictionary=UserBasis(...))` calls the user's function once
  per block. A function that reads batch statistics would change results. The shipped bases are
  row-wise (Tensor `einsum("ip,iq->ipq")`, ECDF `searchsorted`, `_codes` mapping by level). State
  the row-wise contract in the `UserBasis`/`DirectRiesz` docs, or evaluate a user basis whole
  under the guard.
- **m4. Block size.** `DirectRepresenter.evaluate` promises the stored `alpha` "bit for bit".
  Fit and evaluate must share the function and the block partition. Make the block size a
  constant of `p` alone, never a function of available memory, so summation order and results do
  not depend on the machine.
- **m5. Layout.** Order the training rows by inner fold once, as an index permutation, so each
  block lies in one fold and gets one gemm. Say whether members accumulate in one pass (memory
  `L x`) or one pass each (dictionary evaluations `L x`). For arms, `q(W)` is shared by every
  member and state (`b = q * cell`, `b* = q`), so one evaluation per block serves all of them.
  That is an exact time win (`_evaluate` today evaluates `L (1 + L) K` whole dictionaries).
- **m6. Procedure fields.** Library alternatives (none: blocked BLAS through numpy, no new
  dependency), the rollback route and the owner are not stated.
- **m7. Provenance and docs map.** A new module (for example a moments module) must join the
  four studies' manifest module lists (`tests/unit/test_study_provenance.py`, declared in
  `provenance-revisions.md`) and an area of `tests/docs_map.py`.
- **m8. Section 5 wording.** "every replicate within 1e-10 standard errors": state it per
  estimand and decide whether interval endpoints, withheld-interval flags and warnings are
  compared. They should be.

## Nits

- Section 1, Gram arithmetic: the inner training sets have about 0.64n rows. The six Grams
  cover about 4.0n rows, about `4 n p^2` multiply-adds, and the inner folds' own Grams sum to
  `0.8 n p^2`, not `n p^2`.
- Section 6: `docs/technical-reference/riesz-*.md` is one page, `riesz-tmle.md`.
- Section 1: the "11 GB per copy" follows from the wrong `p` (B2).

## Answers to the five questions

1. **Theory.** Yes for the scales, `G`, `M`, the boundedness test, coordinate descent, the
   final outer fit and prediction, with the cells, weights, cluster-unit inner folds and the
   intervention-state columns as built: `b*` enters only linearly, through `M`, the held-out
   loss and the loadings. The plan misses four things:
   - the diagnostics, which read the dense columns after the fit (B1);
   - the low start, which is a different basis and needs row-wise `alpha` (M1);
   - the row counts `N_f` (m1);
   - the longitudinal route's node histories and guard (M6, M7).

   The held-out loss is a moment sum but not an exact rewrite (M3). `nested.py`, `assessment.py`
   and `persistence.py` never read the columns: persistence stores names only, and no fitted
   columns are kept.
2. **Exactness.** "Summation order only" holds for the sums. It does not hold for the
   quadratic-form loss (M3) or for scaling after accumulation, which changes rounding but is
   benign. The argmin can flip on near ties, and the boundedness, finish, `MAX_SWEEPS` and pass
   decisions can flip too (M4). C1 cannot see a wrong term unless it compares against a live
   dense baseline (M5) with derived tolerances. The four studies are the right set.
3. **Byte term.** Incomplete (M7) and in the wrong mechanism (M6). Turning on `max_memory_bytes`
   needs the changes listed in M8.
4. **Tests.** Several mutations have nothing to detect without the fixtures listed in m2. The
   memory witness is unsound and too heavy (M10).
5. **Bars and C2 cells.** They fit Eric's decision: exact only, with no change to the
   dictionary, grid or tuning. They are not yet measurable, and they leave out the admitted 1M x
   3 case, the small-n control, and the appendix, policy and longitudinal cells (B2, M9).
