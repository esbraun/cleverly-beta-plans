# X141 plan rev 4, review 4

Verdict: **amend then implement**

- Plans commit read: `7ab8136` ("X141 plan rev 4: remediate plan review 3"). Diff read:
  `git diff 6ec6482 7ab8136 -- rows/X141/plan.md`, against `rows/X141/plan-review-3.md` and its
  remediation table. Only the changed text and what it touches were checked. Code read at
  cleverly-tmle `bcf54f01` (`git show bcf54f01:<path>`). The WIP branch was not read.
- Counts: blocker 0, major 5, minor 4, nit 4.
- Scratch: `/tmp/claude-0/-home-user/f935d3b4-3588-519d-b6a5-621bd462ab68/scratchpad/review4/`
  (`S` below). The scripts load the `bcf54f01` modules through `../review1/loadbase.py`.
  numpy float64, scikit-learn 1.9.1.

## Review 3 findings

| finding | closed? | note |
| --- | --- | --- |
| major 1 (band cannot be met) | **not closed** | C2 now asks only `measured <= prediction`. But test 10's tightness fixture still cannot reach `prediction / 1.5` (new major 1). The new width gate adds two defects (new majors 3 and 4). The path array is still counted on top of a LARS figure that already holds it (check 1) |
| major 2 (units `2 x 5 n`) | closed in count | `V n` rows, with evaluation units summing to `n` and training units to `(V - 1) n`, matches `bcf54f01` `atmle.py:2330-2357`. "Rarely refuses" stays without support (minor 3) |
| minor 1 (fold KKT test) | closed | test 11. Folds run before the final path (`atmle.py:715-728`), so the fold refusal comes first |
| minor 2 (test 4 mutation) | partly | "every other tied penalty" does not say which one starts. The chosen index is the first minimum (`atmle.py:729`). Lowering positions 0, 2, 4 of the tie group leaves it in place (minor 1) |
| minor 3 (near duplicates) | closed | |
| minor 4 (stale text) | partly | digests removed. The 4.8 GB is the right arithmetic for the stated widths (check 4), but not an upper bound as the model's buffers stand (new major 5). `q_b` should be 10,896 (nit 2) |
| minor 5 (reference modules) | closed | small omission in the copied list (nit 4) |
| minor 6 (second check) | partly | `notes` and docstring adopted. The named second-check fixture cannot exercise the check (new major 2) |
| minor 7 (test 2(c) margin) | closed | offset 2026 and noise `1e-4` fixed, the setting at which review 2 measured `3.4e-5` without Schur |
| nits | closed | `atmle.py:271` is `ratio = 1e-4 if n >= p else 1e-2`. Section 2 paragraph fixed |

## Checks

1. **LARS buffers.** `S/lars_mem.py` gives the tracemalloc peak of `lars_path_gram(method="lasso",
   max_iter=2q+100)`, path included, in units of `q^2` float64:

   ```
   $ cd S && python lars_mem.py
   q=600 rows=2000: peak=4.93 q^2, path array 0.97 q^2, knots=584, 3.7s
   q=600 rows=300: peak=4.27 q^2, path array 0.81 q^2, knots=483, 2.7s
   q=1232 rows=240: peak=4.16 q^2, path array 0.33 q^2, knots=408, 3.9s
   q=1232 rows=1000: peak=6.01 q^2, path array 1.18 q^2, knots=1456, 42.7s
   ```

   So the plan's `6 q^2 + q (2q + 100)` (about `8 q^2`) counts the path twice. The gate's
   "under about 2.5 GiB" holds: at q = 5,800 the model's figure is 2.01 GiB, and 2.26 GiB with
   `G` (check 4). No finding on that number.
2. **Test 10 tightness fixture.** `S/t10_widths.py` fits `bcf54f01`'s `WorkingDictionary` on one
   `cv` selection of p = 30, n = 300 (240 rows) and evaluates the rev 4 model with `B = C = 1 MiB`:

   ```
   $ cd S && python t10_widths.py
   pre-screen q_e=616 q_b=1232; kept phi=240 psi=240
   model: dict=61.8 MB lasso=124.5 MB pred=124.5 MB floor(pred/1.5)=83.0 MB
   dict/pred=0.50; lasso model at kept q=240: 6.9 MB
   ```

3. **`independent_columns` buffers.** `S/ic_mem.py` gives the tracemalloc peak of `bcf54f01`'s
   `independent_columns` above a square R-factor input:

   ```
   $ cd S && python ic_mem.py
   q=600: peak above input=4.01 q^2 (plan: 3 q^2); kept=600
   q=1232: peak above input=4.00 q^2 (plan: 3 q^2); kept=1227
   q=2000: peak above input=4.00 q^2 (plan: 3 q^2); kept=1981
   ```

   The arrays are the scaled copy, the residual, `scipy.linalg.qr`'s working copy and its
   returned factor (`mode="economic"` also returns `Q`).
4. **Test 10 second-check fixture, the 4.8 GB, the gate.** `S/t10_second.py`:

   ```
   $ cd S && python t10_second.py
   n=2000 p=4: q_e=31 q_b=62; dict=33.7 MB lasso=101.0 MB prediction=101.0 MB; units at FULL widths=17.4 MB
     with B=C=1 MiB: prediction=2.45 MB
   C2 10k x 100 at plan widths: dict=4.784 GB (4.455 GiB) lasso=2.001 GB; q_b/q_e=2.0004 (2 q_e = 10896)
     dict with independent_columns at 4 q_b^2 (measured): 5.734 GB; with per-arm R released: 4.784 GB
   LARS at q=5800: 6q^2+q(2q+100) = 2.01 GiB; plus G: 2.26 GiB
   ```

5. **Gate width against model width.** `S/gate_mismatch.py`: p = 75 continuous, n = 7,250, so
   a `cv` selection has 5,800 rows. The kept bias width is at most
   `rank(phi | A=0) + rank(phi | A=1) <= rows`.

   ```
   $ cd S && python gate_mismatch.py
   q_e=3226 q_b=6452 kept bias <= 5800; prediction=1.699 GB; LARS stage at kept width: model terms 2.797 GB, G + measured LARS 1.987 GB
   ```

6. **One problem at a time.** `bcf54f01` `select_working_model` (`atmle.py:712-730`) builds
   the full problem for the grid, then each fold problem (each deleted before the next), then
   uses the full problem for the final path. Rev 4 releases the full problem and rebuilds it, so
   only one problem's buffers are held. The rebuild uses the same code and block order, so the
   grid and the final path see identical moments. No finding on the holding. The cost text is
   now stale (minor 2).

## New findings

### Major 1: test 10's tightness bound cannot be met. The lasso phase is predicted at the pre-screen width, but the problem is solved at the kept width, which the rows bound

At test 10's fixture the screen keeps 240 effect and 240 bias columns of the 616 and 1,232
pre-screen ones (check 2), because a `cv` selection has 240 rows. The lasso phase is
predicted at `q_b = 1232` with LARS counted: 124.5 MB. The real lasso stage runs at q = 240,
which is 6.9 MB even by the model's own terms. The dictionary phase, at its full modelled
61.8 MB, is 0.50 of the prediction, below the `1/1.5` floor (83.0 MB). Forcing LARS and patching
`B` and `C` do not change this. The test fails with no defect present, as review 3 major 1
warned.

Remediation: choose a fixture with more selection rows than pre-screen bias columns. For
example p = 30 with n >= 2,000 (1,600 selection rows > 1,232), with `B` and `C` patched as stated.
Check its kept widths before fixing it. Count the path array once (check 1: LARS with its path
is at most about 6 q^2), so the lasso phase is not loose by `2 q^2` on top.

### Major 2: test 10's second-check fixture holds fewer unit bytes than the pre-learner prediction, so no budget lies between them

At n = 2,000, p = 4, `form="cv"`, the pre-learner prediction is 101.0 MB. The unpatched 64 MiB
`C` and 32 MiB `B` make up almost all of it. The units at their full widths are 17.4 MB
(check 4), and less at the selected widths. A budget "between the two computed figures" is
below the prediction, so the first check refuses, and the second check is never reached.

Remediation: patch `B` and `C` to 1 MiB here too (the prediction becomes 2.45 MB). Then choose n
so that `V n (sel_e + 3 sel_b) 8` exceeds it at the fixture's selected widths, and assert that
ordering in the test before setting the budget.

### Major 3: the fixed gate turns LARS off in the C2 n = 10,000, p = 100 cell, which is the stall regime the plan says LARS fixes

In that cell a `cv` selection has 8,000 rows. The bias dictionary `[phi, A phi]` has rank at most
`rank(phi | A=0) + rank(phi | A=1)`, which is about 8,000 here. So the kept bias problem has about
8,000 penalized columns, above 5,800. The full problem has as many columns as rows, and each
inner fold has 6,400 training rows for those 8,000 columns. Section 2.2 names exactly this case,
more columns than rows, as where feature-sign stalls. The plan's own profile at n = 1,000,
p = 20 (q near the fold rows) needed 60 LARS paths. With LARS off, a stall falls to coordinate
descent capped at `10^8 / 8000 = 12,500` sweeps. On a fold path, a miss then raises the new KKT
refusal (section 2.2), not "completes". The plan gives no expected behaviour for this cell, and
"If a cell misses" covers only the p = 20 time cells and memory.

Remediation: either gate LARS on a machine-independent rule that adds nothing to the peak
already predicted, or keep the gate and state the cell's outcome. For the first, the dictionary
phase already holds about `5 q_b^2` (pre-screen). LARS with `G` holds about `7 q^2` at the kept
width (check 1), so a gate of `q_kept <= 0.84 q_b` costs no memory and admits q = 8,000 here.
For the second, run the cell in the pilot and accept a KKT refusal there as a recorded result.

### Major 4: the model gates LARS on the pre-screen `q_b`, but the solver gates on the problem's kept width, so the guard under-predicts when `q_b > 5,800 >= q_kept`

Section 3 counts LARS "only when `q <= 5,800`" with `q = q_b`, the pre-screen width. Section 2.2
runs LARS for "problems with at most 5,800 penalized columns", which is the kept width. Take
p = 75, n = 7,250: `q_b = 6,452` is not counted, but the kept bias width is at most 5,800, so LARS
runs. The prediction is 1.699 GB. The LARS stage is 1.987 GB by the measured LARS buffers and
2.797 GB by the model's own terms (check 5). The guard's contract (an upper bound) fails, and C2
would not catch it because no cell sits in that window.

Remediation: apply one width in both places. Either the guard counts LARS whenever the kept
width can be at most 5,800 (it can always be, since the kept width is not known before the
learners), or the solver gates on a quantity the guard knows. The gate proposed in major 3
satisfies the second.

### Major 5: `independent_columns` holds `4 q^2` above its input, and the model names 3, so the C2 10k x 100 bound rests on an unstated release

`bcf54f01`'s `independent_columns` peaks at 4.00 `q^2` above its input (check 3). The model's
"scaled copy, residual, QR factor: `3 q_b^2`" leaves out the QR's returned factor or its working
copy. In the dictionary phase, `4 q_e^2 + q_b^2 + 3 q_b^2` (4.784 GB at the C2 widths) is still
an upper bound only if the per-arm R factors (`4 q_e^2`, about `q_b^2`) are released before the
bias screen runs. The plan does not say they are. If they are held, the phase is 5.734 GB
(check 4), and C2's "stage increment at most the prediction (about 4.8 GB)" fails. If they are
released, the headroom is the 32 MiB `B` (0.7%).

Remediation: count `4 q_b^2` (and `4 q_e^2` for the effect screen) for `independent_columns`.
State which R factors are held while the bias screen runs, and restate the C2 figure.

### Minor findings

1. **Test 4's mutation start.** Name the lowered penalties as the tied ones other than the
   largest (the dense choice). As worded, "every other" can start at the chosen index and leave
   it unchanged.
2. **Cost text after the rebuild.** "Cost: `K + 1` problems per model" (section 2.1) is now
   `K + 2` builds, two of them the full problem. Restate it. The C2 overhead bars at n = 1M
   absorb one more `O(n q^2)` pass per model.
3. **"Selected widths are bounded by the rows, so this check rarely refuses"** stays (section 1
   item 5) without the support that review 3 major 2 asked for. The R0 cell's "completes on the
   15 GB machine" depends on it: at n = 100,000, `V n = 500,000` unit rows refuse once
   `sel_e + 3 sel_b` exceeds about 3,000 at a 12 GB budget. Drop the sentence, or say that R0
   records a second-check refusal as its outcome if one occurs.
4. **Feature-sign's active-set buffers are unnamed.** These are `G[:, A]` (`q |A|`), `G_AA` and
   the solve's copy (`2 |A|^2`). The model says it is written from the buffers the code holds.
   At q > 5,800 without LARS, the lasso phase is `2 q^2`, and these buffers can reach `3 q^2`.
   The bound holds today only because the dictionary phase is larger. Name them.

### Nits

1. "So a fit's solver path does not depend on the machine" claims more than holds. Moment
   builds run at the user's BLAS setting (C2 runs both), so rounding, and with it the
   8-iteration trigger, can differ. Say "does not depend on the memory available".
2. C2 writes `q_b` 10,898. With `q_e` 5,448 the bias width is `2 q_e = 10,896` (check 4), and
   the source of the 5,448 is not cited.
3. Section 2.2: "which at that width means more than 5,800 rows' worth of columns on fewer rows"
   does not parse. Major 3 changes the sentence anyway.
4. The basis reference copy lists `WorkingDictionary.fit`, `supported_columns`,
   `independent_columns` and `bias_columns`. `fit` also calls `minimum_support`,
   `_with_constant` and `_names`. Say whether those are copied or imported. They are unchanged
   by the row, so either is sound.

## Remediation (plan rev 5)

| finding | adopted / rejected | section changed | note |
| --- | --- | --- | --- |
| major 1 | adopted | 4 (test 10), 3 | Tightness fixture now p = 30, n = 2,000, `cv` (1,600 selection rows > 1,232 pre-screen bias columns); kept widths checked before fixing. Lasso phase predicted at `min(q_b, rows)`; LARS counted once at `7 q^2` (path included), `8 q^2` with `G` |
| major 2 | adopted | 4 (test 10) | `B`, `C` patched to 1 MiB (prediction about 2.5 MB); n about 20,000 so units exceed it at the selected widths; the test asserts the ordering first |
| major 3 | adopted (first option) | 2.2, 3, 5 (C2) | Gate `W = max(5,800, floor(sqrt(D / 8)))` with `D` the dictionary-phase elements, so above 5,800 LARS adds nothing to the counted peak. At 10k x 100 `W` is about 8,600 > 8,000 kept, so LARS stays on; a fold KKT refusal there is recorded and treated as a miss |
| major 4 | adopted | 2.2, 3 | `_select` computes `W` with the guard's function and passes it to `select_working_model`; the guard counts LARS at `min(q, W)`. One rule in both places |
| major 5 | adopted | 3, 5 (C2) | `independent_columns` counted at 4x its input: effect screen `12 q_e^2`, bias screen `5 q_b^2`. Code releases the selection-row arm factors after the effect screen and fills the bias factor in place at its supported columns, releasing the bias-row arm factors before the bias screen. C2 figure restated: `5 q_b^2` x 8 + `2 B`, about 4.8 GB |
| minors 1-4 | adopted | 4 (test 4), 2.1, 1, 5 (R0), 3 | (1) mutation lowers every tied penalty other than the largest. (2) `K + 2` builds. (3) "rarely refuses" dropped; R0 records a second-check refusal as its outcome. (4) feature-sign's buffers named (`3 q^2`) in the lasso phase |
| nits | adopted | 2.2, 5, 6 | (1) "does not depend on the memory available", BLAS rounding noted. (2) `q_b = 10,896`, source cited. (3) sentence replaced. (4) the whole module is copied, helpers included |
