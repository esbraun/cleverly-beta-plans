# X141 plan rev 5, review 5

Verdict: **amend then implement**

- Plans commit read: `74a345c` (plan rev 5). Diff read:
  `git diff 7ab8136 74a345c -- rows/X141/plan.md`, against `rows/X141/plan-review-4.md` and its
  remediation table. Only the changed text and what it touches were checked. Code read at
  cleverly-tmle `bcf54f01` (`git show bcf54f01:<path>`). The WIP branch was not read.
- Counts: blocker 0, major 1, minor 2, nit 3.
- Scratch: `/tmp/claude-0/-home-user/f935d3b4-3588-519d-b6a5-621bd462ab68/scratchpad/review5/`
  (`S` below). The scripts load the `bcf54f01` modules through `../review1/loadbase.py`.
  numpy 2.5.3, scikit-learn 1.9.1, float64.

## Review 4 findings

| finding | closed? | note |
| --- | --- | --- |
| major 1 (tightness fixture) | **partly** | The new fixture has the right shape: the selection has 1,600 rows, and the screen keeps all 1,232 bias columns, so the kept width equals `q_b` (check 2). The lower bound can now be met. The upper bound cannot, because the LARS count is not an upper bound (new major 1) |
| major 2 (second-check fixture) | closed | With `B = C = 1 MiB` the prediction is 2.34 MB. At n = 20,000 the units are at least 3.20 MB, even at the smallest selection (`sel_e = sel_b = 1`), so a budget fits between them (check 4) |
| major 3 (gate turns LARS off at 10k x 100) | closed in form | The rule now admits LARS at the kept 8,000 (`W` = 8,674). But the rule assumes LARS holds `8 q^2` with `G`, and that is false at this shape (new major 1). With a correct count, `W` drops below 8,000 again |
| major 4 (guard and solver gate differently) | closed | `_select` gets `W` from the guard's function. The guard counts LARS at `min(min(q_b, rows), W)`, and LARS runs only when the kept width `<= W`. The kept width is at most `min(q_b, rows)`, so one rule covers both. Only the count per column is wrong (new major 1) |
| major 5 (`independent_columns` at 4x) | closed | Measured 3.5x on the effect screen's stacked `2 q_e x q_e` input (7 `q_e^2`, counted at 8). Measured 4.0x on a square input (check 3). The effect screen totals at most 11 `q_e^2`, counted at 12. The release order needs a wording fix (minor 1) |
| minor 1 (test 4 mutation) | closed | The first minimum, at the largest tied penalty, stays put. Every other tied penalty drops by one ulp, so the index moves to the next one |
| minor 2 (`K + 2` builds) | closed | |
| minor 3 ("rarely refuses") | closed | Dropped. R0 records a second-check refusal as its outcome |
| minor 4 (feature-sign buffers) | closed | `3 q^2` named |
| nits 1, 3, 4 | closed | |
| nit 2 (`q_b` 10,896) | **retracted** | Review 4 was wrong here. The cited probe counts `phi` without its constant (`J = basis.transform(x).shape[1]`, `Jpsi = 2 J + 2`). So with the constant, `q_e` is 5,449 and `q_b = 2 q_e = 10,898`, as rev 4 had it (nit 1) |

## Checks

1. **LARS buffers at near-square shapes.** The kept width can equal the rows: the full problem
   at 10k x 100, and test 10's fold problems. The grid then reaches `1e-4 alpha_max`. Review 4
   measured only at `q` far from the rows. `S/lars_worst.py` and `S/lars_big.py` give the
   tracemalloc peak of `lars_path_gram(method="lasso", max_iter=2q+100)` in units of `q^2`,
   without `G`:

   ```
   $ cd S && python lars_worst.py
   q=600 rows=600 ratio=0.0001: peak=9.50 q^2 (+G=1), knots=1053 (1.75 q), 17.4s
   q=600 rows=480 ratio=0.01: peak=4.26 q^2 (+G=1), knots=261 (0.43 q), 1.2s
   q=600 rows=480 ratio=0.0001: peak=8.15 q^2 (+G=1), knots=942 (1.57 q), 10.5s
   q=800 rows=640 ratio=0.01: peak=4.19 q^2 (+G=1), knots=194 (0.24 q), 0.4s
   q=800 rows=800 ratio=0.0001: peak=9.59 q^2 (+G=1), knots=1415 (1.77 q), 34.4s
   $ python lars_big.py
   q=1000 rows=1000 ratio=0.0001: peak=10.17 q^2 (+G=1), knots=1840 (1.84 q), 52.4s
   q=1000 rows=1250 ratio=0.0001: peak=6.01 q^2 (+G=1), knots=1314 (1.31 q), 30.3s
   ```

   Where this comes from (`sklearn/linear_model/_least_angle.py`): the Gram copy (`copy_Gram`),
   `Gram_copy`, and `L` hold `3 q^2`. The path starts at `(q + 1) x q`. Each time the knots pass
   its length, it grows by `np.resize` (lines 836-841). `np.resize` concatenates
   `ceil(new / old)` copies of the old array and slices them, while the old array is still
   alive. The grow step is `2 max(1, q - n_active)` rows, and `n_iter` runs up to `2q + 100`.
   So the path alone can hold about `8 q^2 + 300 q` at a resize. `L_` (`L` copied when it is
   ill-conditioned) can add `q^2` more. The returned path is a view, and it keeps the whole
   concatenated buffer alive (`S/path_base.py`):

   ```
   $ python path_base.py
   q=600: knots 1053; returned path 1.75 q^2; buffer kept alive 3.34 q^2
   q=800: knots 1668; returned path 2.08 q^2; buffer kept alive 4.15 q^2
   ```

   With `max_iter = q` the path is never resized (`S/lars_cap.py`):

   ```
   $ python lars_cap.py
   q=600 rows=600 max_iter=q: peak=4.70 q^2 (+G=1), knots=601, last knot/alpha_max=1.40e-03, 4.4s
   q=800 rows=640 max_iter=q: peak=4.52 q^2 (+G=1), knots=801, last knot/alpha_max=1.24e-03, 9.3s
   ```

2. **Test 10 tightness fixture.** `S/t10_tight.py` fits `bcf54f01`'s `WorkingDictionary` on one
   `cv` selection of p = 30, n = 2,000 (1,600 rows; inner K = 5, so fold training rows number
   about 1,280). It then evaluates the rev 5 model with `B = C = 1 MiB`, and runs forced LARS
   on the bias problem (columns scaled by a multiplier, centred and standardized, grid down to
   `1e-4 alpha_max`):

   ```
   $ cd S && python t10_tight.py
   pre-screen q_e=616 q_b=1232; kept phi=616 psi=1232; selection rows 1600, fold rows 1280
   rev5 model: D=62.8 MB, lasso=99.2 MB, prediction=99.2 MB, pred/1.5=66.2 MB
   dictionary-phase measured-shape 5 q_b^2 = 60.7 MB; ratio to prediction 0.61
   full: q=1230 rows=1600 knots=2118 LARS peak=9.40 q^2 -> with G 125.9 MB vs prediction 99.2 MB (84s)
   fold: q=1230 rows=1273 knots=2476 LARS peak=10.66 q^2 -> with G 141.1 MB vs prediction 99.2 MB (112s)
   ```

   The pseudo-response here is synthetic. The knot count depends on the data, but the fixture's
   fold problems are near-square, as in check 1.
3. **`independent_columns` on the effect screen's input.** `S/ic_tall.py` measures
   `bcf54f01`'s function on a stacked `2q x q` input and on a square one:

   ```
   $ cd S && python ic_tall.py
   q=600 input 1200x600 n_fixed=1: peak above input=7.00 q^2 = 3.50 x input; kept=600
   q=600 input 600x600 n_fixed=1: peak above input=4.00 q^2 = 4.00 x input; kept=588
   q=1232 input 2464x1232 n_fixed=1: peak above input=7.00 q^2 = 3.50 x input; kept=1232
   q=1232 input 1232x1232 n_fixed=1: peak above input=4.00 q^2 = 4.00 x input; kept=1206
   q=1232 input 2464x1232 n_fixed=2: peak above input=7.00 q^2 = 3.50 x input; kept=1232
   q=1232 input 1232x1232 n_fixed=2: peak above input=4.00 q^2 = 4.00 x input; kept=1206
   ```

4. **C2 numbers and the second-check fixture.** `S/c2_numbers.py` evaluates the rev 5 model:

   ```
   $ cd S && python c2_numbers.py
   C2 10k x 100: D=4.816 GB W=8674 lasso=4.197 GB prediction=4.816 GB
     W if LARS counted at 11 q^2: 7397; LARS at q=8000 = 5.63 GB
     W if LARS counted at 12 q^2: 7082; LARS at q=8000 = 6.14 GB
     W if LARS counted at 13 q^2: 6804; LARS at q=8000 = 6.66 GB
     8 x 5800^2 x 8 = 2.153 GB
   p=4 B=C=1MiB: D=2.25 MB lasso=2.34 MB prediction=2.34 MB
     n=20000 sel_e=1 sel_b=1: units=3.20 MB
     n=20000 sel_e=5 sel_b=5: units=16.00 MB
   ```

   "About 4.8 GB" and "at most 2.2 GB" are right for the model. `W` is 8,674 (nit 2).
5. **Source of the C2 widths.** `git show 805e254:rows/X141/audit-evidence-X154.md` gives
   `| 100 | 5,448 | 10,898 |`. Its probe, `rows/X141/X154-probes/p02_dictionary_width.py`, takes
   `J = phi.shape[1]` from `basis.transform`, without the constant, and sets `Jpsi = 2 * J + 2`.

## New findings

### Major 1: LARS can hold well over `7 q^2` with its path. At near-square shapes it reaches 10.7 `q^2`, 11.7 with `G`. So the guard is not an upper bound, and test 10 and the C2 10k x 100 cell fail

Section 2.2 says "LARS with its path holds at most about `6 q^2` ... counted as `7 q^2`; with the
problem's Gram that is `8 q^2`". Section 3 builds the lasso phase and `W` on that count. Review 4's
figures (4.2 to 6.0) all came from shapes where `q` is far from the rows. When the kept width is
near the rows and the grid reaches `1e-4 alpha_max`, LARS takes 1.75 to 1.85 `q` knots. Its peak
is then 9.4 to 10.7 `q^2` without `G` (checks 1 and 2). This is the regime where rev 5 says LARS
is needed. The cause is in scikit-learn: the path grows by `np.resize`, which allocates
`ceil(new / old)` copies of the old path while the old one is alive. The structural bound is about
`3 q^2 + 8 q^2 + 300 q`, plus `q^2` for `L_`, plus `G`.

The returned path is also a view of the last concatenated buffer, measured up to 4.15 `q^2`. So
the plan's "afterwards the path, at most `q (2 q + 100)`, and feature-sign's buffers are below
that" fails as well. In that state `G`, the kept buffer, the Schur temporary and feature-sign's
`3 q^2` reach about `9 q^2`.

Consequences:

- **Test 10's tightness fixture fails its upper bound with no defect present.** The prediction is
  99.2 MB. Forced LARS measured 125.9 MB on the full bias problem and 141.1 MB on a fold problem
  (check 2).
- **The C2 10k x 100 cell fails "stage increment at most the prediction".** LARS at the kept 8,000
  columns, on 8,000 rows, is about 11.7 x 8,000^2 x 8 bytes = 6.0 GB, against a 4.82 GB
  prediction.
- **Section 2.2's claim fails.** The claim is "above 5,800 columns LARS never raises the peak
  above the dictionary phase". At 5,800 columns the count is also too low: about 3.1 GB, not
  2.2 GB.

Remediation (pick one, then restate `W`, the C2 row and the test 10 figures):

- **(a) Cap the path at `max_iter = q`.** Then `n_iter <= q < coefs.shape[0]`, and the path is
  never resized. The measured peak is at most 4.7 `q^2` (check 1). Count it structurally as
  `3 q^2` (copies and `L`) + `(q + 1) q` (path) + `q^2` (`L_`) = `5 q^2 + q`, plus `G`. Grid
  points below the early-stopped path's last knot already fall back to warm starts (section 2.2).
  In check 1 the cap stopped near `1.3e-3 alpha_max`, so about 30 of the 100 grid points take
  that fallback. State this, and check that test 5's LARS witness still reaches its points. This
  keeps `W` at least as large as rev 5's.
- **(b) Keep `max_iter = 2q + 100` and count the structure.** That is about `12 q^2 + 300 q`, or
  `13 q^2` with `G`, plus copying the returned path into a fresh `(knots, q)` array so the
  concatenated buffer is released. Set `W = max(5,800, floor(sqrt(D / 13)))`. At 10k x 100 this
  gives `W = 6,804 < 8,000`, so review 4's major 3 returns. The C2 row must then give that cell's
  expected outcome: a fold KKT refusal recorded as a miss, or completion by coordinate descent.

Either way, test 10's tightness fixture should be rechecked against the new count. Under (b) the
prediction is about 158 MB against the 141 MB measured (0.89), which is inside the 1/1.5 band.

### Minor findings

1. **The release order of the arm factors contradicts itself when the external rows hold both
   arms.** Section 3 releases "the per-arm factors of the selection rows ... once the effect
   screen has run". It then fills the bias factor "from the bias rows' arm factors". But in
   `bcf54f01` `_select` (`atmle.py:2451`), `bias_rows = np.arange(rows.size)` unless
   `controls_only`. So the bias rows' arm factors are the selection rows' factors, and they must
   live until the bias factor is filled. Memory is not affected: `2 q_e^2 + q_b^2` is below
   `5 q_b^2`. Section 2's "its R factor is the R factor of `[[R0, 0], [R1, R1]]` (a `2q x 2q`
   QR)" also suggests a QR that the dictionary phase does not count. Say that the stacked
   `[[R0, 0], [R1, R1]]` at the supported columns is itself the `independent_columns` input,
   since any factor with the same Gram gives the same pivots. Or count that QR's buffers.
2. **LARS time at the 10k x 100 cell is unstated.** At near-square shapes, the measured LARS wall
   time grows about as `q^2.2`: 17 s at q = 600, 52 s at 1,000, 84 to 112 s at 1,230 (checks 1
   and 2). Above `q` knots the path is copied every two iterations, which pushes the growth
   toward `q^3`. Extrapolated to q = 8,000 that is roughly 1.5 to 6 hours per path, and up to
   `K + 2` paths per bias model and selection. The row gives that cell no wall-time
   expectation. After major 1, state one from the pilot, or state the outcome if the cell is
   stopped. Under remediation (a) the capped path is also about 4 times faster (check 1).

### Nits

1. C2 row: cite the source's figures as they stand. `q_e` is 5,449 with the constant (the
   source's 5,448 is `phi` without it), and `q_b = 10,898`. Review 4's nit 2 was wrong (check 5).
   The 4.8 GB does not change.
2. C2 row and section 2.2: `W` is 8,674 at these widths (check 4), so write "about 8,700".
3. Section 3 calls `D` a count "in float64 elements" but adds `2 B` in bytes. Write `2 B / 8`
   for `W`, or define `D` in bytes and `W = floor(sqrt(D / 64))`.

## Remediation (plan rev 6)

| finding | adopted / rejected | section changed | note |
| --- | --- | --- | --- |
| major 1 | adopted, option (a) | 2.2, 3 | `max_iter = q`, so the path is never grown; code at cleverly-tmle `claude/project-thread-dy0om6`. Measured on the branch: LARS peak 4.3-5.0 `q^2` (q 600-1,500, rows below and above q), counted `6 q^2`, `7 q^2` with `G`; `W = max(5,800, floor(sqrt(D / 7)))`, about 9,200 at 10k x 100. The "never raises the peak above the dictionary phase" claim now rests on the measured count |
| minor 1 | adopted | 3 | Release order restated: the bias factor is filled from the arm factors at the kept columns (the selection rows' when every row is a bias row), then every arm factor is released before the bias screen; the fill stage's `1.5 q_b^2` is named. `independent_columns` on the stacked effect factors is named as the QR it runs |
| minor 2 | adopted | 5 (C2) | 10k x 100: wall recorded, no bar; order of an hour per q = 8,000 LARS path from the branch's q = 1,232 timing; over 24 h is a miss reported to Eric with its profile |
| nits 1-3 | adopted | 2.2, 3, 5 | `q_e` 5,449 and `q_b` 10,898 cited as the source gives them; `W` about 9,200 under the new count; `D` is in elements and the `2 B` stays in bytes outside it |
