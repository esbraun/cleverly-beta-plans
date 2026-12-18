# X141 part 2 plan: the direct Riesz representer at large n

Rev 4.1, 2026-12-18 (rev 1 reviewed in `plan-review-1.md`: 2 blockers, 10 majors; rev 2 in
`plan-review-2.md`: 0 blockers, 7 majors; rev 3 in `plan-review-3.md`: 0 blockers, 3 majors,
step 2 cleared to start; rev 4 in `plan-review-4.md`: IMPLEMENT, its minors folded in as
rev 4.1; all taken up below). Code cited at cleverly-tmle main `f1be1d38`. Scope chokepoint 2 of `../scope.md` (the
Riesz direct representer's tensor-cosine dictionary) and `../audit-evidence-X155.md`. A
comparison plan under `external-review/scaling-assessment-2026-11-14/review-procedure.md`.
Owner: X141. Eric 2026-12-17: exact speedups only; the default dictionary, the penalty grid, the
tunings and `DICTIONARY_LIMIT` stay; the docs state the remaining times.

## 1. The problem, measured on main

Point design, binary treatment and outcome, `d` continuous covariates, default
`RieszTMLEMethod` (direct representer; per stage `p = 1 + L J^d` columns with `L = 1` for an
arm history, which holds only the covariates, and `J = floor(n_train^{1/5})`), logistic outcome
learner, 4-core cloud machine, 15 GB (probe `evidence/probe.py`, `python probe.py <n> <d> fit`;
environment record and the step-0 profiles in `evidence/`):

| n | d | columns (`fit_dictionary`) | wall | max RSS |
| --- | --- | --- | --- | --- |
| 2,000 | 3 | 65 | 1.2 s | 0.25 GB |
| 8,000 | 3 | 126 | 4.6 s | 0.31 GB |
| 30,000 | 3 | 344 | 50 s | 0.73 GB |
| 100,000 | 3 | 730 | 372 s | 3.41 GB |
| 400,000 | 3 | 1,729 | killed (out of memory) | > 14 GB |

R-D4 (4,096 columns, no `n` term) admits the default with three continuous columns up to
`n_train = 16^5 = 1,048,576`, about 1.165M rows with the default 10 folds (3,376 columns at 1M). So between about 300k and 1.165M rows the default is admitted and
cannot be held: at 400k one dense `n_train x p` copy is 5.0 GB (`n_train` = 360,000 with the
default 10 folds, 1,729 columns), and the fit holds about eight.
The scoped 1M x 3 cell (`../scope.md`) is admitted, not refused.

Where the copies are, per member and outer fold:

- the fit (`riesz/direct.py:fit_point`, `riesz/longitudinal.py:317`): `_columns(...)` on all `n`
  rows then `[rows]` at both states (4 copies); `fit_direct` indexes each inner training set
  (2), `_path` scales them (2) and `moments` forms `b * w[:, None]` (1);
- prediction (`_evaluate`): the dictionary on all `n` rows per fold, `m (1 + m) K` whole
  evaluations for `m` members;
- the diagnostics (`riesz/diagnostics.py:direct_diagnostics`, run on every fit,
  `engine.py:156`, `longitudinal.py:741`): `DirectRepresenter.columns` at both states on all
  rows per fold, and `held_out_balance` on the scaled test rows (about 4 more).

Time at 30,000 rows (cProfile, 50 s): `fit_direct` own time 13.9 s (row-index copies and the
held-out losses), `moments` 7.0 s, dictionary evaluation 12.5 s, `einsum` 5.4 s. Step 0 (section
7) profiles 100,000 rows before any time bar is set: at larger `p` the eigendecomposition in
`Boundedness`, `linprog` and the Python coordinate descent grow with `p` and streaming does not
touch them.

Step 0 done (2026-12-18, main `f1be1d38`, 100,000 x 3, 730 columns, cProfile, 373 s): own time
in `fit_direct` 109 s (inner-set row copies), `moments` 77 s, `einsum` (the dictionary's
tensor product) 37 s, `column_stack` 31 s, `_path` 34 s (scaling copies), `_columns` 24 s,
`column_scales` 18 s, diagnostics 33 s cumulative; `eigh` 6 s, coordinate descent 7 s, `lstsq`
3 s, `linprog` under 1 s. So about 330 s of 373 s is dense evaluation, copying and the repeated
Grams that streaming and the shared evaluation remove; the `p`-bound solver parts are about 17 s
here.

## 2. Theory

On a training set `T` (an inner training set, or the outer fold's training rows) with mean-one
weights `w`, row count `N_T`, columns `b` (observed state, cell included) and `b*` (intervention
state):

- scales `s_k = sqrt(sum_T w b_k^2 / sum_T w)`, 1 where zero (`column_scales`);
- `G = D^{-1} (sum_T w b b' / sum_T w) D^{-1}`, `M = D^{-1} (sum_T w b* / sum_T w)`,
  `D = diag(s)` (`moments` of the scaled columns);
- `penalty_level(N_T, p, ...)` and `inflation(N_T)` read the row count `N_T`, not `sum w`;
- `Boundedness`, `coordinate_descent` and `_finish` read `G`, `M` and the penalties only.

With inner folds `f`, per-fold sums `S_f = sum_f w b b'` (packed upper triangle), `m_f = sum_f w
b*`, `W_f = sum_f w` and `N_f`, every inner training set's and the outer fold's `G`, `M`, `s`
and `N_T` are sums over folds (the stage B identity of X141 F2 without centring: Riesz columns
are never centred, D18). The inner assignment `inner_assignment(units[rows], inner_folds,
rng)` and its generator (`[seed, fold]`, `[seed, fold, stage]` on the longitudinal route) are
called exactly as now, so the inner folds are bitwise unchanged.

Not moment sums, and so streamed row-wise instead:

- **Held-out loss** (`riesz_loss`). The quadratic form `rho_s' S_H rho_s - 2 m_H' rho_s` is
  algebraically equal but its rounding grows with `|rho| ||S_H||` on near-collinear columns. It
  stays row-wise: after the five inner paths are solved, one streamed pass over the training
  rows computes `alpha = (b / s_f) rho_f(c1)` for every grid value at once (a `p x |grid|`
  matrix per inner fold) on the rows that fold holds out, and sums `w (alpha^2 - 2 alpha*)` per
  block in row order.
- **Appendix tuning** (`tuning="appendix"`). The loadings `D_k = sqrt(sum w (b_k alpha -
  b*_k)^2 / sum w)` read each row's `alpha`. The start `alpha = b^low' rho^low` uses a different
  basis (`StageDictionary.low_columns`: ECDF main terms and categorical indicators, then the
  `low_size` prefix of that basis), whose moments are streamed the same way and whose row
  values `alpha` come from a pass over the low basis. Each loading pass of each of the six
  problems (five inner, one outer) is one pass over its rows. The streamed solver runs the six
  problems in lockstep per grid value (each keeps its own warm start, `Boundedness` and pass
  state; an unbounded value is skipped and the start carries over, as now), so one pass over the
  outer training rows serves every problem still iterating: at most `max_iter` (10) passes per
  value over the 4 values of `APPENDIX_GRID`, 40 passes per member and fold. When the guard's budget (section 3) holds the
  training rows' evaluated blocks of `b` and `b*`, the fit keeps them between passes and
  evaluates once; the cache changes no value (same blocks, same order).
- **Diagnostics**. The cell baseline uses column 0 only (the cell indicator), which needs no
  dictionary; `held_out_balance` is two streamed passes over each fold's test rows (means, then
  centred squares), at the fold's scales.
- **Prediction** (`DirectFit.predict`, `_evaluate`): row-wise by nature, a block at a time.

Exactness: the streamed forms compute the same quantities with different floating-point
arithmetic, not bit for bit (plan review 2, M1): block partial sums instead of `np.sum`'s
pairwise sum, `dsyrk` on `sqrt(w) b` instead of `(b w)' b`, a gemm of the held-out block
against the `p x |grid|` coefficient matrix instead of one gemv per grid value, and a gemv
result that depends on the block length. Each differs from the dense form by a few ulps per
accumulated term; the tests state relative bounds (section 4) and per-fold losses are added in
fold order over a stable row permutation. Row-wise values (`alpha` at a row, a loading's per-row
term) are the same formula and equal to rounding (a length-`p` dot product rounds differently in
gemm and gemv); only dictionary evaluation and `evaluate` against a stored `alpha` are bitwise. Rounding can still
flip a discrete decision on a near tie: the penalty argmin, the boundedness threshold and the
theorem path's early stop, `_finish`'s acceptance, the `MAX_SWEEPS` flag (which withholds the
interval) and the appendix pass count; and a duplicated column makes the split of a coefficient
between the pair non-unique while the representer is unique. The C1 check (section 5) compares
every one of these.

Determinism: the block size is a constant number of rows chosen from `p` alone (rows such that
one block of both states is about 64 MiB), never from available memory, and the fit and
`DirectRepresenter.evaluate` share the block function and partition, so `alpha` stays bit for
bit what `evaluate` returns. Shipped bases are row-wise (Tensor's `einsum("ip,iq->ipq")`, ECDF
`searchsorted`, level codes), so block evaluation equals whole evaluation bitwise; a test pins
it. `DirectRiesz(dictionary=UserBasis(...))` gains a documented row-wise contract (a function
that reads batch statistics would change results across blocks).

## 3. Code

- **Moments module** (`riesz/_moments.py`, new; joins `tests/docs_map.py` and the four studies'
  manifest module lists, declared in `tests/canonical/provenance-revisions.md`):
  - the training rows ordered once by inner fold (an index permutation), so each block lies in
    one fold and gets one `dsyrk`;
  - for an arm history `q(W)` is shared by every member and state (`b = q * cell_member`, `b* =
    q`), so one dictionary evaluation per block serves all `m` members (memory `m` packed
    triangles per fold; dictionary evaluations cut from `m (1 + m) K` to `K` per pass); policies
    evaluate each member's states;
  - per fold `S_f`, `m_f`, `W_f`, `N_f`, combined per training set;
  - members that share observed columns share one `S_f`: policy members have the same observed
    columns, and arm members' observed columns are `q` restricted to their cell's rows, so their
    Grams are disjoint row subsets of one accumulation (an exact cut of the Gram cost by `m`).
    Every member's scales and Gram divide by the training set's `W_f` and count `N_f`, never by
    its cell's weight (`column_scales`, `moments` use the whole training set's `sum w`);
- **Solver** (`riesz/min_distance.py`): `fit_direct` takes the moment record and a block source;
  `_path` and the lockstep appendix loop as in section 2. The library keeps only the streamed
  forms. The dense forms move to one test module (`tests/unit/_riesz_dense.py`), imported by
  both the section 4 tests and the C1 hook. Before the solver changes, golden records from main
  `f1be1d38` (`DirectFit` fields and `alpha`, `alpha*` on the section 4 fixtures, both tunings)
  are committed beside it. The dense module is checked against them bit for bit once, when they
  are written; the committed test checks discrete fields exactly and continuous ones to 1e-10
  relative, since CI resolves other BLAS and library versions. The dense module also keeps
  main's `direct_diagnostics` (cell baseline, `held_out_balance` and its `sd > 0` mask), and a
  section 4 test compares the streamed diagnostics with it.
- **Block cache** (appendix tuning). Kept when its bytes are at most a threshold of
  `min(budget / 4, 2 GiB)` (2 GiB is the hard cap the continuous-time guard uses for its
  reusable blocks); with `max_memory_bytes=None` the budget is the available memory read once
  by the guard, and where the platform reports none the threshold is 2 GiB. The threshold, not
  the yes-or-no decision, is stored on the estimator and applied per fit, so a refit with a
  different `p` (a refutation that adds a column) decides afresh. The LTMLE route applies the
  same rule with its own guard's budget. The guard predicts the peak of the arm the rule
  picks; the rule reads the guard's budget, not its prediction, so there is no circularity.
  Values never depend on it (section 2).
- **Fit, prediction, diagnostics** (`riesz/direct.py`, `riesz/longitudinal.py`,
  `riesz/diagnostics.py`): block sources instead of `_columns(...)[rows]`; `_evaluate` and
  `direct_diagnostics` per block; `DirectRepresenter.columns` replaced by a block iterator over a
  fold's rows.
- **Memory guard, after R-D4.** R-D4 stays a column count (a capability refusal that does not
  depend on the machine). The memory check is the existing guards: the point guard
  (`estimators/_memory.py`), which `RieszTMLE` turns off today (`_point_memory_guard = False`,
  `engine.py:215`), and the LTMLE guard, which `RieszLTMLE` runs but which counts no Riesz array.
  Each gains a Riesz phase and follows its host's rule for when it runs: the point guard in the
  outer fit only; the LTMLE guard wherever LTMLE runs it today (its `refit` calls `fit` with the
  check on; bootstrap replicates turn it off). The guard reads each fold's `p` by calling `plan_dictionaries` (or
  `plan_regimen_dictionaries`), which reads only the history and the fold plan, before any
  learner. That call runs R-D4 first, so a fit
  over 4,096 columns gets the R-D4 capability refusal on both routes, never a memory refusal
  (today the point guard runs before `plan_dictionaries`, `tmle.py:4608`, `engine.py:322`, and
  the LTMLE guard inside `super()._preflight`, `longitudinal.py:982`, before R-D4 at `:996`).
  The phase is calibrated, not assumed, with its own `MARGIN` and `FACTOR` (the point guard's
  global constants, `_memory.py:117-123`, stay as X136 set them): step 2b fits its coefficients on RSS measurements of the
  parts below on a declared grid, and the margin covers the fit's error. Shape (plan review 3,
  M3):
  - persistent per live problem: its unpacked `G` and its `Boundedness` basis, about `16 p^2`
    bytes; plus `K + 1` packed triangles per member and fold (`4 p^2` bytes each);
  - one transient at a time, the largest of `eigh` with its `syevd` workspace, `linprog`'s
    `A_ub` with HiGHS, and `_finish`'s block with `lstsq`: about 60 to 90 `p^2` bytes, since the
    problems are solved one after another;
  - live problems: on the appendix route the six lockstep problems of every member that shares
    the block pass, `6 m`; on the theorem route one problem at a time per member, read from the
    summed triangles, so `1` (each member's triangles still count);
  - one block of both states and the low basis; on the appendix route the block cache when kept;
  - the stage history and its states (policies hstack one copy per policy), every member's
    `alpha` and `alpha*`, the inner-fold indices the result keeps, `RieszStageFit`'s per-member
    vectors, repeats, and on the longitudinal route every node's history;
  - the outcome regression's predictions, already counted by the point guard.
  The refusal names `max_memory_bytes=` and the R-D4 alternatives. On the direct route
  `RieszTMLE` fits no treatment mechanism (`fit_treatment=False`, `engine.py:323-331`), so the
  point model drops the mechanism's terms there; the analytic route keeps them.
- **`max_memory_bytes` for `RieszTMLEMethod`**: today refused. Changes:
  `RieszTMLEMethod.__post_init__` (`methods.py:4114`, refusal at `:4159-4162`), the `memory_budget_refusal` text, the
  `Runtime` docstring, `_point_memory_guard` and `_point_memory_scope`,
  `tests/unit/test_point_memory_guard.py:920`, `run-time-and-memory.md`, `settings.md:159`,
  `methods-learners.md:362`, the R-D4 section of `docs/technical-reference/riesz-tmle.md`, the
  release notes. The analytic route runs the point
  guard plus `RieszStageFit`'s per-member vectors (no dictionary term).
- No change to the default dictionary, the grid, the tunings or `DICTIONARY_LIMIT`.

## 4. Tests

Fixtures make every term nonzero: non-uniform weights, clusters larger than one, empty cells,
policies with a missing outcome (so the observed cell carries `seen`), and a duplicated column.
The appendix fixture has one categorical column (three levels) and two continuous columns, so
`low_columns` (ECDF main terms and indicators) differs from every prefix of the main basis. Unit
fixtures have `n` at most 4,000.

- Block evaluation of `StageDictionary.evaluate` and `low_columns` equals whole evaluation
  bitwise, at block sizes 1, 7 and the default (row-wise maps, no reduction).
- Moments: per inner training set and the outer fold, `|dG_ij| <= c n eps s_i s_j` and the
  same form for `M` and `s` (Cauchy-Schwarz on `sum w |b_i b_j|`, `c = 4`), `N_T` exactly; per
  row `|d alpha| <= 2 p eps sum_k |b_k / s_k| |rho_k|`; per held-out loss and loading the sum of
  `w (2 |alpha| |d alpha| + 2 |d alpha*|)` plus `n eps sum w (alpha^2 + 2 |alpha*|)`; at block
  sizes 1, 7, 999 and the default.
- `fit_direct` streamed against the dense baseline (`tests/unit/_riesz_dense.py`, checked
  bitwise against main's golden records) on the theorem and appendix tunings, `"cv"` and fixed penalties, on fixtures away from
  ties: same penalty, flags, ranks and pass counts, representer within the C1 tolerance.
- Mutation controls, each with a fixture where it changes the answer: drop a fold's `S_f` from a
  union; skip a block; outer-fold scales used for an inner set; the penalty's `n` read from
  `W_f`; held-out rows scaled by their own scales; the observed cell applied at the intervention
  state; another arm's state not exactly 0 (`cell_at = 0`); inner folds by row rather than unit;
  a dropped weight; an arm's Gram or scales divided by its cell's weight instead of `W_T` (two
  arms); the loss from moments instead of rows on a near-collinear fixture, failing on the loss
  values against the bound above (not on a changed penalty).
- Memory witness: `fit_direct` on one outer fold, `p = 126`, block override 300 rows, `n` =
  2,000 and 8,000. The traced increment `peak(4n) - peak(n)` is at most `3 n 8 c` bytes plus one
  block, with `c` the declared count of per-row vectors (assignment, fold permutation, masks,
  `alpha`, `alpha*`); the dense module's increment on the same fixture is at least `3 n p 8`.
  Under the 1,536 MiB per-test limit.
- Guard: refuses before any learner below the prediction, admits above, `planned_fits` reports
  the same figure; runs where its host guard runs (point: outer fit only; LTMLE: as LTMLE). On
  both routes, a dictionary over 4,096 columns with a tiny `max_memory_bytes` gets the R-D4
  refusal, and `planned_fits` agrees. A refit reuses the outer fit's cache decision.

## 5. C1: equivalence against a live dense baseline

The four canonical Riesz studies (`riesz_direct`, `riesz_point`, `riesz_regimen`,
`riesz_weak_overlap`) at one pin with a hook (as X141 F2's C1). Per replicate, three end-to-end
pipelines with the same seeds and outer folds, each feeding its own representer to targeting
(plan review 3, M2; the studies run at `n <= 4,000`, so three times the cost is affordable):

- **streamed**: the candidate;
- **dense**: `tests/unit/_riesz_dense.py` on the same rows;
- **permuted dense**: the dense module on the rows in a fixed random permutation, with `units`,
  weights and both states permuted together (so `inner_assignment`, which deals folds over the
  sorted unit labels, gives the same folds); the hook asserts that the permuted run's inner
  assignment, mapped back, equals the original. Where a solve ends by the sweep rule or with a
  final `moved` within 10 times `PASS_TOL`, a fourth end-to-end run on a second permutation (the
  reversal) sets the reference gap as the larger of the two.

The seam is the per-fold solve that returns `{member: DirectFit}`; the hook swaps it and
permutes there, so nothing needs un-permuting. Below the seam every pipeline uses the streamed
diagnostics, so their equivalence rests on the section 4 test against the dense module's.

The streamed fit runs in two arms per shard, both judged by the same rule: the default block
size, and a private override of 97 rows per block with the appendix block cache forced off (so
C1 exercises several `dsyrk` partials per fold, block boundaries in the loss, loading and balance
passes, and the uncached appendix path; at `n <= 4,000` a default block holds a whole training
set). The override and the cache switch change no value, so the small-block arm must pass the
same rule.

Compared, per member and fold:

- discrete: the chosen penalty, the boundedness of each grid value, `_finish` acceptance,
  `_in_range`, the `MAX_SWEEPS` and selection-convergence flags, the appendix pass counts, the
  `Boundedness` and `lstsq` ranks, `held_out_balance`'s `sd > 0` mask and the `HeldOutLoss` flag;
- continuous, stage level: `alpha` and `alpha*` (gap `max_i |d| / max_i |value|`),
  `held_out_balance` and the losses (gap `|d| / (1 + |value|)`);
- per estimand: estimate, standard error and interval endpoints (gap `|d| / (1 + |value|)`), and
  withheld-interval flags and warnings (identical).

Rule: each streamed-versus-dense gap is at most 4 times the larger of the dense-versus-permuted
gap and `1e-12`. The tolerance is calibrated, not derived: the default dictionary repeats column
0, so `G` is singular and a condition-number bound is infinite, and the stopping rules
(`SOLVER_TOL = 1e-12`, `PASS_TOL`) dominate rounding. In the review's experiment the reference
gap was 1e-15 to 9e-15 (`plan-review-3.md`), so the `1e-12` floor sets the rule in practice. A
coefficient split on a duplicated column is compared through the representer only.

A discrete decision that differs is a defect suspect unless a permuted dense run also flips it
or the deciding gap is within the calibrated tolerance (a near tie); the run records it.
Secondary readout: each replicate against the committed `replicates.parquet` (1e-10 standard
errors), with keys over it attributed to main drift or this change as in F2. The first shard
also checks the dense pipeline against pinned main bitwise. Shards, sizes and the runner brief
follow a C1 design review.

## 6. C2: times and peaks (paired, review procedure)

Baseline (main at the pin) and candidate at the same pin, the same machine and BLAS, one thread
(`threads_per_fit = 1`, and `OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS`, `MKL_NUM_THREADS` and
HiGHS's thread count recorded), no other heavy job running during any cell. RSS polled every
0.2 s by the X145 harness with its stage markers (guard, nuisances, representer, targeting,
diagnostics) for stage attribution only; peaks are judged on the process high-water mark
(`VmHWM`). "Data RSS" is RSS after import and data creation, read at the guard marker; "RSS above
data" is `VmHWM` minus it (main's figure is measured in the baseline runs, not assumed). Times
are taken between the fit markers, not over the subprocess. Every cell records `n_columns` per
stage (each LTMLE node too). Noise pilot: 5 paired runs at 30,000 x 3; its spread is the larger
of the IQR of the five paired ratios and 0.05. Cells up to 100,000 rows run 5 paired repeats,
alternating, judged on the median paired ratio candidate / baseline.

| cell | route | columns | baseline | bar |
| --- | --- | --- | --- | --- |
| 2,000 x 3, 8,000 x 3 | point arm | 65, 126 | yes | median ratio at most 1.10 (small-n control) |
| 30,000 x 3 | point arm | 344 | yes | median ratio at most 1.0 plus the pilot's spread |
| 100,000 x 3 | point arm | 730 | yes | median ratio at most 0.5; total `VmHWM` at most 1.5 GB (main 3.4 at 4 BLAS threads; remeasured at one) |
| 400,000 x 3 | point arm | 1,729 | out of memory | completes once, `VmHWM` under 8 GB and within the prediction; cap 3 h |
| 1,000,000 x 3 | point arm | 3,376 | not run | completes once, `VmHWM` within the prediction; cap 8 h, run last and alone |
| 1,000,000 x 2 | point arm | 226 | not run | completes once; cap 2 h |
| 100,000 x 2 | a `Shift` policy, both covariates continuous | 730 | yes | median ratio at most 1.0; within the prediction |
| 30,000 x 3 | `tuning="appendix"`, cache kept and forced off | 344 | yes | cached: median ratio at most 1.0; uncached: median ratio at most 3 against the cached arm |
| 30,000 x 3, two nodes | `RieszLTMLE`, three continuous baseline covariates, one binary time-varying covariate | per node, recorded before the run | yes | median ratio at most 1.0; within the prediction |

The LTMLE fixture is fixed now: a node's history is `[W, L_1, ..., L_t]` with no treatment
(`longitudinal.py:230-252`), so a continuous time-varying covariate would give node 2 `d_c = 5`
and 16,808 columns, refused by R-D4. Each node's `n_columns` from `plan_regimen_dictionaries`
is recorded in `evidence/` before any run.

"Within the prediction": `VmHWM` minus data RSS at most the guard's prediction, and the
prediction at most `FACTOR` times that measured peak. Before any C2 run, the guard's prediction
for every C2 cell is recorded in `evidence/c2-predictions.json`. The guard is calibrated first
(step 2b) on separate fixtures, not on these cells. Wall budget: about 16 h on one 4-core
machine, run by a runner thread on a brief.

## 7. Order

0. Profile 100,000 x 3 on main (time by function) to set expectations; record (done).
1. Plan reviews (Opus medium): rev 3 cleared step 2; rev 4 for steps 2b to 4.
2. Golden records from main and `tests/unit/_riesz_dense.py`; moments module, solver, fit,
   prediction, diagnostics; tests of section 4.
2b. Guard calibration on a declared grid, in X136's form (a generator, `records.json`, a pinned
   test calibrating `MARGIN` and checking `FACTOR`, `_memory.py:117-123`). Grid: point arm
   `d_c = 3` at `n` = 8,000, 30,000, 100,000 (`p` = 126, 344, 730); `d_c = 4` at `n_train` =
   16,807 (`p` = 2,402) and a declared `UserBasis` of 1,729 and 3,376 columns at `n` = 20,000;
   each under both tunings and with one and two members; a rank-deficient `UserBasis` cell
   that reaches `linprog` (so HiGHS's transient is measured); `RieszLTMLE` with two and three
   nodes. Wall budget about 6 h.
   Record measurements and fitted coefficients in `evidence/`.
3. Guard terms (R-D4 first), block cache rule and `max_memory_bytes`; docs.
4. Implementation reviews; record C2 predictions; C2 (section 6); C1 design review, brief and
   runs; PR.

Library alternatives: none needed (blocked BLAS through numpy, `dsyrk` and packed storage as in
X141 F2; no new dependency). Rollback: revert the PR; no artifact or study changes until C1
passes.
