# X141 part 2 plan: the direct Riesz representer at large n

Rev 3, 2026-12-18 (rev 1 reviewed in `plan-review-1.md`: 2 blockers, 10 majors; rev 2 in
`plan-review-2.md`: 0 blockers, 7 majors; all taken up below). Code cited at cleverly-tmle main `f1be1d38`. Scope chokepoint 2 of `../scope.md` (the
Riesz direct representer's tensor-cosine dictionary) and `../audit-evidence-X155.md`. A
comparison plan under `external-review/scaling-assessment-2026-11-14/review-procedure.md`.
Owner: X141. Eric 2026-12-17: exact speedups only; the default dictionary, the penalty grid, the
tunings and `DICTIONARY_LIMIT` stay; the docs state the remaining times.

## 1. The problem, measured on main

Point design, binary treatment and outcome, `d` continuous covariates, default
`RieszTMLEMethod` (direct representer; per stage `p = 1 + L J^d` columns with `L = 1` for an
arm history, which holds only the covariates, and `J = floor(n_train^{1/5})`), logistic outcome
learner, 4-core cloud machine, 15 GB (probe `evidence/probe.py`, `python probe.py <n> <d> fit`):

| n | d | columns (`fit_dictionary`) | wall | max RSS |
| --- | --- | --- | --- | --- |
| 2,000 | 3 | 65 | 1.2 s | 0.25 GB |
| 8,000 | 3 | 126 | 4.6 s | 0.31 GB |
| 30,000 | 3 | 344 | 50 s | 0.73 GB |
| 100,000 | 3 | 730 | 372 s | 3.41 GB |
| 400,000 | 3 | 1,729 | killed (out of memory) | > 14 GB |

R-D4 (4,096 columns, no `n` term) admits the default with three continuous columns up to about
1.31M rows (3,376 columns at 1M). So between about 300k and 1.31M rows the default is admitted and
cannot be held: at 400k one dense `n_train x p` copy is 5.0 GB (`n_train` = 360,000 with the
default 10 folds, 1,729 columns), and the fit holds about eight.
The scoped 1M x 3 cell (`../scope.md`) is admitted, not refused.

Where the copies are, per member and outer fold:

- the fit (`riesz/direct.py:fit_point`, `riesz/longitudinal.py:317`): `_columns(...)` on all `n`
  rows then `[rows]` at both states (4 copies); `fit_direct` indexes each inner training set
  (2), `_path` scales them (2) and `moments` forms `b * w[:, None]` (1);
- prediction (`_evaluate`): the dictionary on all `n` rows per fold, `L (1 + L) K` whole
  evaluations;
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
fold order over a stable row permutation. Row-wise values that need no reduction (`alpha` at a
row, a loading's per-row term) are the same expression. Rounding can still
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
    q`), so one dictionary evaluation per block serves all `L` members (memory `L` packed
    triangles per fold; dictionary evaluations cut from `L (1 + L) K` to `K` per pass); policies
    evaluate each member's states;
  - per fold `S_f`, `m_f`, `W_f`, `N_f`, combined per training set;
  - members that share observed columns share one `S_f`: policy members have the same observed
    columns, and arm members' observed columns are `q` restricted to their cell's rows, so their
    Grams are disjoint row subsets of one accumulation (an exact cut of the Gram cost by `L`).
- **Solver** (`riesz/min_distance.py`): `fit_direct` takes the moment record and a block source;
  `_path` and the lockstep appendix loop as in section 2. The dense forms move to the C1 hook
  (section 5) as the baseline; the library keeps only the streamed forms.
- **Fit, prediction, diagnostics** (`riesz/direct.py`, `riesz/longitudinal.py`,
  `riesz/diagnostics.py`): block sources instead of `_columns(...)[rows]`; `_evaluate` and
  `direct_diagnostics` per block; `DirectRepresenter.columns` replaced by a block iterator over a
  fold's rows.
- **Memory guard, not R-D4.** R-D4 stays a column count (a capability refusal that does not
  depend on the machine). The memory check is the existing guards: the point guard
  (`estimators/_memory.py`), which `RieszTMLE` turns off today (`_point_memory_guard = False`,
  `engine.py:215`), and the LTMLE guard, which `RieszLTMLE` runs but which counts no Riesz array.
  Each gains a Riesz phase and follows its host's rule for when it runs: the point guard in the
  outer fit only; the LTMLE guard wherever LTMLE runs it today (its `refit` calls `fit` with the
  check on; bootstrap replicates turn it off). The guard reads `p` from `default_columns` (or the
  declared basis's width), the count R-D4 reads, before `plan_dictionaries` and any learner.
  The phase is calibrated, not assumed (plan review 2, M3): step 2b fits its coefficients on
  RSS measurements (section 6) of the parts below, and the margin covers the fit's error.
  - per member and fold, while the six lockstep problems are live: `K + 1` packed triangles
    (`4 p^2` bytes each), and per live problem its `G`, `M`, scales and `Boundedness`
    eigendecomposition (`eigh` and its `syevd` workspace), `linprog`'s `A_ub` and HiGHS's own
    memory, `_finish`'s block and `lstsq`: about 90 to 110 `p^2` bytes per problem by the
    reviewer's count, to be measured;
  - one block of both states and the low basis; on the appendix route the block cache when kept;
  - the stage history and its states (policies hstack one copy per policy), every member's
    `alpha` and `alpha*`, the inner-fold indices the result keeps, `RieszStageFit`'s per-member
    vectors, repeats, and on the longitudinal route every node's history;
  - the outcome regression's predictions, already counted by the point guard.
  The refusal names `max_memory_bytes=` and the R-D4 alternatives.
- **`max_memory_bytes` for `RieszTMLEMethod`**: today refused. Changes:
  `RieszTMLEMethod.__post_init__` (`methods.py:4171`), the `memory_budget_refusal` text, the
  `Runtime` docstring, `_point_memory_guard` and `_point_memory_scope`,
  `tests/unit/test_point_memory_guard.py:920`, `run-time-and-memory.md`, `settings.md:159`,
  `methods-learners.md:362`, the R-D4 section of `docs/technical-reference/riesz-tmle.md`, the
  release notes. The method's refusal is at `methods.py:4160`. The analytic route runs the point
  guard plus `RieszStageFit`'s per-member vectors (no dictionary term).
- No change to the default dictionary, the grid, the tunings or `DICTIONARY_LIMIT`.

## 4. Tests

Fixtures make every term nonzero: non-uniform weights, clusters larger than one, empty cells,
policies with a missing outcome (so the observed cell carries `seen`), and a duplicated column.

- Block evaluation of `StageDictionary.evaluate` and `low_columns` equals whole evaluation
  bitwise, at block sizes 1, 7 and the default (row-wise maps, no reduction).
- Moments: per inner training set and the outer fold, the streamed `G`, `M`, `s` equal the
  dense forms within `1e-12 (1 + |entry|)` scaled by the column norms, `N_T` exactly; held-out
  losses and loadings within `1e-12` of the summed magnitude of their terms; at block sizes 1,
  7, 999 and the default.
- `fit_direct` streamed against the dense baseline (test copy, itself shown to reproduce main
  bitwise) on the theorem and appendix tunings, `"cv"` and fixed penalties, on fixtures away from
  ties: same penalty, flags, ranks and pass counts, representer within the C1 tolerance.
- Mutation controls, each with a fixture where it changes the answer: drop a fold's `S_f` from a
  union; skip a block; outer-fold scales used for an inner set; the penalty's `n` read from
  `W_f`; held-out rows scaled by their own scales; the observed cell applied at the intervention
  state; another arm's state not exactly 0 (`cell_at = 0`); inner folds by row rather than unit;
  a dropped weight; the loss from moments instead of rows on a near-collinear fixture.
- Memory witness: with a private block-size override (rows per block fixed small), at fixed
  `p` the traced peak of one stage fit grows by less than 1.3 times from `n` to `4n`; the dense
  baseline grows about 4 times on the same fixture (under the 1,536 MiB per-test limit).
- Guard: refuses before any learner below the prediction, admits above, `planned_fits` reports
  the same figure; runs where its host guard runs (point: outer fit only; LTMLE: as LTMLE).

## 5. C1: equivalence against a live dense baseline

The four canonical Riesz studies (`riesz_direct`, `riesz_point`, `riesz_regimen`,
`riesz_weak_overlap`) at one pin with a hook (as X141 F2's C1) that runs the dense baseline (the
current code, moved into the hook) beside the streamed fit on every stage fit and compares:

- per member and fold: the chosen penalty, the boundedness of each grid value, `_finish`
  acceptance, the `MAX_SWEEPS` and selection-convergence flags, the appendix pass counts;
- the `Boundedness` and `lstsq` ranks, `held_out_balance` and the `HeldOutLoss` flag;
- the representer `alpha` and `alpha*` at every row, and per estimand the estimate, standard
  error, interval endpoints, withheld-interval flags and warnings. The tolerance is calibrated,
  not derived (the default dictionary repeats column 0, so `G` is singular and a condition-number
  bound is infinite; the stopping rules `SOLVER_TOL = 1e-12` and `PASS_TOL` dominate rounding):
  the hook also runs the dense baseline on the same rows in a fixed random permutation, and the
  streamed-versus-dense gap of each quantity must be at most 4 times the larger of that
  dense-versus-permuted gap and `1e-12` relative, per replicate. A coefficient split on a
  duplicated column is compared through the representer only.

A discrete decision that differs is a defect suspect unless the permuted dense run also
flips it or the deciding gap is within the calibrated tolerance (a near tie); the run records it. Secondary readout: each
replicate against the committed `replicates.parquet` (1e-10 standard errors), with keys over it
attributed to main drift or this change as in F2. Shards, sizes and the runner brief follow a C1
design review.

## 6. C2: times and peaks (paired, review procedure)

Baseline (main at the pin) and candidate at the same pin, the same machine, BLAS and
`threads_per_fit` at one thread, RSS polled every 0.2 s by the X145 harness with its stage
markers (guard, nuisances, representer, targeting, diagnostics). Every cell records
`n_columns` per stage (each LTMLE node too). Noise pilot: 5 paired runs at 30,000 x 3, giving
the paired ratio's spread; cells up to 100,000 rows run 5 paired repeats, alternating, and are
judged on the median paired ratio candidate / baseline.

| cell | route | columns | baseline | bar |
| --- | --- | --- | --- | --- |
| 2,000 x 3, 8,000 x 3 | point arm | 65, 126 | yes | median ratio at most 1.10 (small-n control) |
| 30,000 x 3 | point arm | 344 | yes | median ratio at most 1.0 plus the pilot's spread |
| 100,000 x 3 | point arm | 730 | yes | median ratio at most 0.5; RSS above data at most 1.5 GB (main 3.4) |
| 400,000 x 3 | point arm | 1,729 | out of memory | completes once, RSS under 8 GB and within the prediction; cap 3 h |
| 1,000,000 x 3 | point arm | 3,376 | not run | completes once, RSS within the prediction; cap 8 h, run last and alone |
| 1,000,000 x 2 | point arm | 226 | not run | completes once; cap 2 h |
| 100,000 x 2 | a `Shift` policy | about 730 | yes | median ratio at most 1.0; RSS within the prediction |
| 30,000 x 3 | `tuning="appendix"`, cache kept and forced off | 344 | yes | median ratio at most 1.0 with the cache; time recorded without |
| 30,000 x 3, two nodes | `RieszLTMLE` | per node | yes | median ratio at most 1.0; RSS within the prediction |

"Within the prediction": measured RSS above the process baseline at most the guard's
prediction. The guard is calibrated first (step 2b) on separate fixtures, not on these cells.
Wall budget: about 16 h on one 4-core machine, run by a runner thread on a brief.

## 7. Order

0. Profile 100,000 x 3 on main (time by function) to set expectations; record (done).
1. Plan review rev 3 (Opus medium).
2. Moments module, solver, fit, prediction, diagnostics; tests of section 4.
2b. Guard calibration: RSS of each phase on fixtures across `n`, `p`, members and nodes; fit the
   phase coefficients; record in `evidence/`.
3. Guard terms and `max_memory_bytes`; docs.
4. Implementation reviews; C2 (section 6); C1 design review, brief and runs; PR.

Library alternatives: none needed (blocked BLAS through numpy, `dsyrk` and packed storage as in
X141 F2; no new dependency). Rollback: revert the PR; no artifact or study changes until C1
passes.
