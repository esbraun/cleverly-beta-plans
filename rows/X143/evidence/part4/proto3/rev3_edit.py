"""Turn plan rev 2 into rev 3 (text edits; numbers left as @@NAME@@ until q3 finishes)."""
import sys

P = "/tmp/claude-0/-home-user/5b2ac308-9873-57f8-a3ad-b2d9ab73ba19/scratchpad/p4/plan-part4.md"
s = open(P).read()


def rep(a, b, count=1):
    global s
    n = s.count(a)
    if n != count:
        sys.exit(f"expected {count} of: {a[:90]!r}, found {n}")
    s = s.replace(a, b)


def between(start, end, new):
    """Replace from the line starting with ``start`` up to (not including) ``end``."""
    global s
    i = s.index(start)
    j = s.index(end, i)
    s = s[:i] + new + s[j:]


# ------------------------------------------------------------------ title and summary
rep("streamed in closed-form blocks (rev 2)", "streamed in closed-form blocks (rev 3)")
between("**Rev 2** answers plan review 1", "**Scope chokepoint**", """**Rev 3** answers plan review 2 (`plan-part4-review-2.md`, REVISE: 3 major, 3 minor, 1 nit). Its
remediation table is appended to that file, one row per finding. What changed:

* **Main's seams are kept (R2-M1, R2-m2; section 2.12).**
  * `LogisticStack.information` is the only code that forms J_k.
  * `_stacks` keeps main's signature and returns main's fold list.
  * The engine is a `PluginStack`, built by `_engine` after `_stacks` returns. Its `bias()` is
    the method that `_corrected` calls.
  * `truncation_refusal` is the function that `plugin_mechanism_term` calls.
  * Every refusal text is main's, verbatim.

  The rev 3 prototype (`proto3/stream3.py`) installs these seams. The whole plug-in suite
  passes with it installed: four modules, 504 tests, 0 failures (`suite3.out`). Every mutation
  floor reads the same on main and on the head (`floors3.out`). The cost is two more design
  passes per fold: about 14% at 30k x 100. Every gate cell was re-measured (`callq3.out`,
  `memq3.out`).
* **Condition first (R2-M2, R2-n1).** `eigvalsh` gives κ first. Above 1e8, or at deficient
  rank, the fold takes main's own `_pseudo_inverse`. So every decision near `CONDITION_LIMIT`
  and `_RANK_CUTOFF` is main's to the bit, and `test_singular`'s fit refuses `singular` with
  main's text. That fit is gate cell C7.
* **Contract domain κ <= 1e4 (R2-M3; section 3).** Review 2 measured 1.3e-10 at κ = 9.1e4. The
  rounding contract now holds at κ <= 1e4, where the worst reading is 5.9e-12. Above 1e4 the
  deviation is main's rounding error, c x eps x κ with c measured at most 9.8. The replay
  witness and the method-evidence page use the same edge.
* **D3 re-argued and D4 extended (R2-m3, R2-m1; section 8).**

Rev 2 answered plan review 1. That review's remediation table is in `plan-part4-review-1.md`.

""")

# ------------------------------------------------------------------ closes when
rep("""  criterion. At one thread, on the numpy-only prototype, A4 reads 86.5 s against the current
  72.2 s line, a factor of 1.20 (0.60 x the fit).""",
    """  criterion. At one thread, on the rev 3 prototype, A4 reads @@A4_T@@ s against the current
  72.2 s line, a factor of @@A4_OVER@@ (@@A4_RATIO@@ x the fit).""")

# ------------------------------------------------------------------ prototypes list
rep("""* `proto2/` is rev 2, which this plan specifies:
  * `blockstack3.py`: the engine, with the joint factor (2.9);
  * `stream2.py`: the whole streamed path;
  * `blockstack2.py`: the intermediate step without the factor, kept for the record.""",
    """* `proto2/` is rev 2:
  * `blockstack3.py`: the engine, with the joint factor (2.9). Rev 3 keeps it.
  * `stream2.py`: rev 2's fused path, which bypassed main's seams (review 2, R2-M1).
  * `blockstack2.py`: the intermediate step without the factor, kept for the record.
* `proto3/` is rev 3, which this plan specifies:
  * `stream3.py`: the path with main's seams (2.12);
  * `headplug3.py`: a pytest plugin that installs it for the plug-in suite;
  * `measure3.py`: the gate probe.

  The rev 3 checks, each with its `.out`, are:
  * `floors3.py`: every mutation floor on main and the head;
  * `compare3.py`, with the queue `cmpq3.sh`: agreement and refusal texts;
  * `scaled3.py`: the κ ladder of R2-M3;
  * `sing3.py`: the `test_singular` fit.

  The rev 3 readings are in `suite3.out`, `floors3.out`, `compare3.out`, `scaled3.out`,
  `callq3.out` and `memq3.out`.""")

# ------------------------------------------------------------------ 2.6 FoldDesign
rep("""* `LogisticStack.design` becomes a `FoldDesign(fit, covariates)` with `shape` and
  `rows(index)`, which returns `_design(fit, covariates[index])`.""",
    """* `LogisticStack.design` becomes a `FoldDesign(fit, covariates)` with `shape`.
  `design[rows]` returns `_design(fit, covariates[rows])`.
* `np.asarray(design)`, and any tuple index such as `design[:, [j]]`, materializes the whole
  `(n, d)` design through `__array__`. Production never does this. The limits suite's
  finite-difference helpers do it on 200-row fits.""")

# ------------------------------------------------------------------ 2.8 rewritten
between("### 2.8 `_stacks`: one pass per fold that also carries pass 1", "### 2.9 The joint factor",
        """### 2.8 `_stacks`, the term and the engine, in main's order

Main computes, per fold:

* `matrix_rank` of a weighted `(n_train, d)` copy, **even under an L2 penalty, where it is never
  read**;
* the information over `(n_train, d)` copies;
* `_pseudo_inverse` (one eigh), then a second eigh of the same matrix for the null vectors.

The head keeps main's three stages and their boundaries, because main's mutation tests patch
those boundaries (2.12):

1. **`_stacks(fits, nuisance, data)`** runs per fold, in fold order, with main's checks and
   texts:
   * one pass over every row gives the probabilities (`(n, K)`, main's
     `LogisticStack.probabilities`) and the training-row score sum;
   * `stack.information(train, weights)` gives J_k (2.12);
   * the rank, the condition, the score check, `singular` and `mismatch` come next.

   It returns main's `_FoldStack` list. Each fold also records the information, the factor, and
   the `train` and `penalty` objects that J_k was formed with.
2. **The term** (`plugin_mechanism_term`): one pass over each fold's test rows gives the
   gradient, as an axis-0 sum carried across blocks. That is bit for bit main's order
   (`term_bits.py`). Then `direction = fold.inverse @ gradient`. The training-row part rides on
   the engine's pass 2, through a `TermRider`. When the call refuses before pass 2, or a patched
   `bias` skips it, the rider runs its own term pass.
3. **The engine** (`_engine`, after `_stacks` returns): pass 1 (S_kk, S_kp, rho_k, own g),
   dense, test rows, pass 2 (2.10).

Details:

* **Rank (D2):** skipped under L2, which gives the same decision bit for bit. Unpenalized, it
  uses the rank of sqrt(W) X_train from a row-blocked Householder QR, with main's tolerance
  s_max max(n_train, d) eps. `rank.py`: 14 of 14 designs agree; the Gram rank agrees on 9.
* **Condition first (R2-M2, R2-n1).** `eigvalsh` of the symmetrized J_k gives κ.
  * When the expected rank is full and κ <= `ROUTE_LIMIT` = 1e8, the inverse comes from one
    Cholesky J_k = C C' and C^{-1}, shared with the engine's factor (2.9). Main's pseudo-inverse
    equals it there. The condition and the count above `_RANK_CUTOFF` come from those
    eigenvalues. `diag(M_k)` for the score check is the column sum of (C^{-1})^2.
  * Otherwise (κ > 1e8, deficient rank, or a failed Cholesky), the fold calls main's own
    `_pseudo_inverse` and main's eigh for the null vectors. Then the score check, `singular`
    and their texts are main's, value for value.
  * So a decision can differ only if `eigvalsh` and `eigh` disagree about whether κ is above
    1e8 when the true value is near 1e10 or 1e12. Both are backward stable, and their relative
    error in κ is about eps x κ, about 1e-8 there. So they cannot disagree by a factor of 100.
  * Review 2's separated fit (κ = 2.3e133) now refuses `singular` with main's text
    (`sing3.py`, gate cell C7). In `scaled3.out`, every s >= 1e4 (κ >= 1e8) takes main's route,
    and there `psi_nu2` equals main's within 4e-15.
* **Shared J (D3).** The engine takes J_k and its factor from the fold only when the fold is
  the one `_stacks` built: the same `train` object and the same `penalty` object. A fold edited
  after `_stacks` returns (M3, M10) gets its J_k again from `fold.stack.information`, as main's
  engine forms its own A from the folds it receives.
* **One penalty matrix.** Main builds a dense (r, r) `_penalty_matrix` for every fold. The head
  builds one for each distinct (penalty, C, intercept, d), through `_penalty_matrix` (the M5
  seam), and the folds share it read-only. At p = 300 the F copies were 89 MB. Sharing took
  the 100k x 300 refusal cell from 0.26 copy to 0.13 in rev 2 (`memq_first.out` against
  `memq.out`).
* **Refusal order is main's:**
  1. `_stacks`' checks, in fold order;
  2. clipped rows and the margin, inside `truncation_refusal`;
  3. the correction.

  The engine is lazy. `truncation_refusal` returns on clipped rows before touching it. The
  margin check runs the engine's pass 1, dense work and test rows. Only `bias()` runs pass 2.
  A refusal at fold k of `_stacks` costs that fold's probability pass and information pass.
* **Numpy's BLAS only.** `scipy.linalg.blas` and `scipy.linalg.solve_triangular` link a second
  OpenBLAS (`scipy.libs/libscipy_openblas`, besides `numpy.libs/libscipy_openblas64_`).
  Alternating calls between the two at default threads made the calls twice slower than at one
  thread (`callq_scipyblas.out`: R0 two-arm 21.3 s against 14.7 s; three-arm 87.7 s against
  44.8 s). The head uses `a.T @ a` (numpy's syrk) and `np.linalg.solve` on C. A comment in the
  code says why.

""")

# ------------------------------------------------------------------ 2.10 passes
rep("""1. **Pass A** (in `_stacks`, all rows): J_k and S_kk by syrk on the training rows; the score,
   rho_k, S_kp and the gradient by GEMV.
2. **Dense:** Cholesky, C^{-1}, G, eigh(G), W_k; V_kp, Q_{nu theta_k} and the direction.""",
    """1. **`_stacks`** (2.8):
   * the probability and score pass over all rows (GEMV);
   * `LogisticStack.information` over the training rows (syrk);
   * eigvalsh, then Cholesky and C^{-1}.
2. **The term's gradient** over the test rows (GEMV), and the direction.
3. **Engine pass 1** over all rows: S_kk by syrk on the training rows; S_kp, rho_k and the
   own-fold g by GEMV.
4. **Dense:** G, eigh(G), W_k; V_kp and Q_{nu theta_k}.""")
rep("""3. **Test-row pass:** Y on the fold's test rows gives Omega and omega for the truncation check
   (SE^2 = c' Omega c) and for the nu row's curvature.
4. **Pass 2:**""", """5. **Test-row pass:** Y on the fold's test rows gives Omega and omega for the truncation check
   (SE^2 = c' Omega c) and for the nu row's curvature.
6. **Pass 2:**""")
rep("""The mechanism term's training-row part rides on pass 2. When the engine refuses or does not run,
a separate term-only pass forms it.""",
    """The mechanism term's training-row part rides on pass 2. When the engine refuses or does not run,
a separate term-only pass forms it.

The flops are rev 2's. What rev 3 adds is design building: five passes per fold build design
blocks (probabilities, information, the gradient's test rows, engine pass 1, pass 2) where rev 2
had three. The extra two cost about 14% at 30k x 100: 5.59 s against rev 2's 4.91 s, on the same
machine with nothing else running. That is the price of keeping the seams (2.12).""")

# scale table and notes
between("| cell | n x p, d | K | call, warm median s |", "Fits for the lines are in 1.3.", "@@SCALE_TABLE@@\n\n")
between("Growth and extrapolation:", "**Where A4's time goes**", "@@SCALE_NOTES@@\n\n")
between("**Where A4's time goes**", "### 2.11 Verified agreement", "@@A4_WHERE@@\n\n")

# ------------------------------------------------------------------ 2.11 agreement: rev 3 rows
rep("""* **Whole path, main against the head** (`compare_stream2.py`, `compare_keys.py`; `agq.out`,
  `agq_redo.out`, single-threaded):""",
    """* **Whole path, main against the head.** The table is rev 2's head against main
  (`compare_stream2.py`, `compare_keys.py`; `agq.out`, `agq_redo.out`, single-threaded). Rev 3
  is checked in `compare3.out`:
  * directly against main on the small cells, the clustered cell and C7;
  * against rev 2 on the pickled cells. There every key and every refusal text is equal, with
    corrections within 6.3e-16 and `psi_nu2` within 5.7e-15. By the triangle inequality, rev 3
    is within 1.5e-14 of main on the corrections and 4.0e-14 on `psi_nu2`.""")
rep("""All of them have equal keys, corrections within 9.4e-14 and `psi_nu2` within 6.9e-14.""",
    """All of them have equal keys, corrections within 9.4e-14 and `psi_nu2` within 6.9e-14, on rev 2
and on rev 3 (`compare3.out`, directly against main).

Rev 3 adds three cells against main (`compare3.out`). Each has the same key and the same whole
refusal text on both commits:

* **C7 (R2-M2):** `test_singular`'s separated fit, `LogisticRegression(C=1e12, tol=1e-14)`.
  Both commits refuse `singular`, at condition number 2.3e+133.
* **The clustered cell:** 4k x 20, 5 folds, 400 clusters. Both refuse `correction_unstable`,
  and `psi_nu2` is within 6.7e-14.
* **Refusal texts:** they are compared whole on every cell, not only the keys (R2-m2).""")
rep("""8.8e3 (C5) and 6.4e3 (C6), so every cell is inside the κ <= 1e5 domain (`kappa.py`).""",
    """8.8e3 (C5) and 6.4e3 (C6), so every cell is inside the κ <= 1e4 domain (`kappa.py`). C5 is
the closest, at 0.88 of the edge.""")

# ------------------------------------------------------------------ 2.12 seams (new section)
rep("## 3. Results contract", """### 2.12 Main's seams, kept (R2-M1, R2-m2)

Rev 2 fused `_stacks` with the engine's pass 1 and formed J_k outside
`LogisticStack.information`. Review 2 ran the four plug-in modules with rev 2 installed and found
six mutation controls blind, plus two text and seam failures. Rev 3 keeps every seam that an
existing test patches. The shipped code keeps these names and signatures in
`_mechanism_stack.py` and `_second_order.py`. The prototype reaches the same seams by installing
them (`stream3.install`).

| seam (main's name and signature) | what the head routes through it | mutations and tests that patch it |
| --- | --- | --- |
| `LogisticStack.information(self, rows, weights)` | J_k for `_stacks` (the score check and the inverse) and, shared, for the engine. It is streamed in row blocks and is the only code that forms J_k | M2, M7, M9; W6 calls it directly |
| `_stacks(fits, nuisance, data)`, returning `_FoldStack`s | the term and `_engine` read the returned folds. An edited fold makes the engine form J_k again through `information` | M3 (`train=test`), M10 (zero penalty) |
| `_engine(result, parameter, arms, folds, *, known=None)`, returning a `PluginStack` | the term and `truncation_refusal` get the engine from it | `elements_and_engine`'s spy (the curve and point tests) |
| `PluginStack.bias(self)`, returning `SecondOrderBias(point, curve, root)` | `_corrected` takes `engine.bias().point`. The engine class stays `PluginStack`, rewritten in place | `test_a_correction_beyond_the_moment_is_nonpositive` |
| `truncation_refusal(clipped, columns, bounds, engine)` | called by `plugin_mechanism_term` through the module; the SE comes from the engine's test-row forms | M20 |
| `_penalty_matrix`, `_reference_form`, `_softmax_reference`, `_design`, `representer_g_derivative`, `ROOT_TOLERANCE`, `Propensity.truncate`, `_conditioning_share_influence` | all looked up through their modules at call time | M4, M5 (both), M6, M8, M11 |
| `_second_order._training_mask` | the engine's training mask | M18 |
| refusal texts | main's, verbatim, every clause | `test_treatment_design` and every text assertion |

**Floors** (`floors3.py`, `floors3.out`). Each mutation is the test's own patch, run on main and
with the head installed, in one process. Each cell gives the smallest deviation over the
mutation's failing witness set, against its floor, then the largest deviation over its passing
set, against its tolerance.

@@FLOORS_TABLE@@

The failing minima are equal on main and the head to four digits. Each mutation acts on the
mechanism term, which both commits form from the same mutated quantity. Under M2, M7 and M9 the
head's correction moves too, because the engine shares J_k (D3). No witness reads the
correction, so no floor changes.

**The whole suite** (`suite3.out`):

* run with `headplug3.py` installed: `test_omitted_variable_plugin_limits.py`,
  `_second_order.py`, `_refusals.py` and `_design.py`, **504 passed, 0 failed**, in 12 s on 4
  workers;
* rev 2 under review 2's `headplug.py`: 17 failed. The four limits mutations; M20; the eight
  curve and point tests, which need `_engine` to return the engine; `test_singular`;
  `test_treatment_design`; the `PluginStack.bias` patch test.

The PR runs the same four modules against the shipped code, with no plugin.

## 3. Results contract""")

# ------------------------------------------------------------------ 3 contract
rep("""1. **κ <= 1e5: rounding.** Every reported float agrees with main within relative 1e-10 of its""",
    """1. **κ <= 1e4: rounding.** Every reported float agrees with main within relative 1e-10 of its""")
rep("""   * Measured: worst 9.4e-14 on the corrections and 7.1e-14 on `psi_nu2` on the agreement cells (2.11), whose κ is at most
     8.8e3. In `scaled2`, main's deviation from the head moves with κ: 5.9e-12 at κ ≈ 1e4 (s = 1e2) and
     6.1e-10 at κ ≈ 1e6 (s = 1e3). So the 1e-10 line falls between them, and κ <= 1e5 leaves
     about a decade of margin.""",
    """   * Measured: worst 9.4e-14 on the corrections and 7.1e-14 on `psi_nu2` on the agreement
     cells (2.11), whose κ is at most 8.8e3.
   * **Why 1e4 (R2-M3).** Main's deviation from the head is c x eps x κ. `scaled3.out` repeats
     review 2's ladder on rev 3:

     | s | 1e2 | 2e2 | 3e2 | 4e2 | 1e3 |
     | --- | ---: | ---: | ---: | ---: | ---: |
     | κ, in sample | 1.01e4 | 4.06e4 | 9.13e4 | 1.62e5 | 1.01e6 |
     | correction, in sample ATT | 5.9e-12 | 4.8e-11 | **1.3e-10** | 3.5e-10 | 6.1e-10 |
     | correction, in sample ATE | 1.3e-12 | 5.9e-12 | 7.1e-12 | 1.0e-10 | 2.8e-10 |
     | correction, 5 folds, worst | 3.7e-13 | 3.0e-12 | 2.8e-12 | 7.3e-12 | 1.2e-11 |
     | `psi_nu2`, worst | 1.8e-12 | 1.2e-11 | 2.0e-11 | 3.4e-11 | 2.8e-10 |
     | c = deviation / (eps κ), worst | 2.6 | 5.4 | 6.5 | 9.8 | 2.7 |

     At κ = 9.1e4 the 1e-10 line fails, as review 2 found. At κ <= 1e4 the worst reading is
     5.9e-12, a margin of 17. With the worst c measured anywhere on the ladder, 9.8, the bound
     at κ = 1e4 is 2.2e-11. c depends on the design, and this is a two-covariate fit. So the
     edge is a measured one, not a proof, and the replay witness asserts it on the study's own
     fits.""")
rep("""   * Discrete decisions are threshold comparisons of these values: `correction_unstable`,
     `corrected_nonpositive`, the margin, `ROOT_TOLERANCE`, `CONDITION_LIMIT`,
     `MISMATCH_TOLERANCE` and the rank. A flip needs the statistic within about 1e-10 relative
     of its threshold. The contract says so, and the replay witness checks the study's fits.""",
    """   * Discrete decisions are threshold comparisons of these values: `correction_unstable`,
     `corrected_nonpositive`, the margin, `ROOT_TOLERANCE`, `CONDITION_LIMIT`,
     `MISMATCH_TOLERANCE` and the rank. A flip needs the statistic within about 1e-10 relative
     of its threshold. The contract says so, and the replay witness checks the study's fits.
   * **Eigenvalues from a different LAPACK driver (R2-n1).** The head's κ and count come from
     `eigvalsh`, and main's from `eigh`. Their last digits can differ. Below 1e8 that cannot
     move `CONDITION_LIMIT` (1e10) or the rank count (`_RANK_CUTOFF` = 1e-12). Above 1e8 the
     head uses main's `_pseudo_inverse` itself (2.8). So this source is named, and it is
     closed by construction.""")
rep("""2. **1e5 < κ <= 1e10: main's rounding error.** The values differ by main's own error, which
   grows as about eps x κ (measured at most 9.5e-7; bounded by about 2e-6 at the limit).
   The head is the accurate side. **Witness:** the production-path invariance test of section 4.
   This is decision D1, restated at its reachable size.""",
    """2. **1e4 < κ <= 1e10: main's rounding error.** The correction differs by main's own error,
   c x eps x κ: c measured at most 9.8, and the reading at most 9.5e-7 at κ = 3.7e9. With
   c = 10, the bound at the limit is about 2e-5. The head is the accurate side.
   * `psi_nu2` behaves the same up to κ = 1e8.
   * Above 1e8 the head forms the term from main's own pseudo-inverse (2.8). So `psi_nu2`
     equals main's within 4e-15 there (`scaled3.out`), and only the correction moves.
   * **Witness:** the production-path invariance test of section 4. This is decision D1,
     restated at its reachable size.""")
rep("""| the whole path | rounding only: its fits have κ far inside 1e5 (the replay witness records κ per fit and asserts it) |""",
    """| the whole path | rounding only: its fits have κ inside 1e4. The replay witness records κ per fit and asserts it; a fit above 1e4 fails the witness rather than widening the tolerance |""")
rep("""     * each fit's κ at most 1e5.""", """     * each fit's κ at most 1e4.""")

# ------------------------------------------------------------------ 4 tests
rep("""- **Hooks.** `_assemble` and `_sandwich` take the block operator, built from the factor.
  `_parts` and M13-M17 are rewritten against it; M18 and M19 are unchanged. Their floors are
  re-measured and must stay above `LIMIT_RTOL`.""",
    """- **Engine hooks.** `_assemble` and `_sandwich` take the block operator, built from the factor.
  `_parts` and M13-M17 are rewritten against it; M18 and M19 are unchanged. Their floors are
  re-measured and must stay above `LIMIT_RTOL`.
- **Path seams (R2-M1).** The seams of 2.12 keep their names and signatures, so M2, M3, M7, M9,
  M10, M20 and the `PluginStack.bias` patch run unchanged. No mutation test is edited. Their
  floors are re-measured (`floors3.out`) and asserted unchanged.""")
rep("""    * The test asserts κ for each s, so the cell stays inside 1e5 < κ <= 1e10.""",
    """    * The test asserts κ for each s, so the cell stays inside 1e4 < κ <= 1e10.
    * At s = 3e4 (κ ≈ 9e8) the fold takes main's route (2.8), so the test also asserts that
      `psi_nu2` equals the oracle's within 1e-12.""")
rep("""  * full rank uses `eigvalsh` + Cholesky, and its condition and count equal main's within
    rounding;
  * rank-deficient uses one eigh, with main's null vectors;
  * `FoldDesign.rows` bit for bit;""",
    """  * full rank with κ <= 1e8 uses `eigvalsh` + Cholesky, and its condition and count equal
    main's within rounding;
  * κ > 1e8, deficient rank or a failed Cholesky calls main's `_pseudo_inverse` (a spy), with
    main's null vectors;
  * `test_singular`'s fit refuses `singular` with main's text, through the whole path (C7);
  * `FoldDesign[rows]` bit for bit, and `np.asarray(FoldDesign)` equal to `_design`;""")
rep("""- **Existing internal tests.**
  * `test_omitted_variable_plugin_limits.py` W6 calls `fold.stack.design.rows(slice(None))`.
  * M2, M7, M9 (`LogisticStack.information`): the shared J now carries a mutated information
    into the engine too. Each mutation's witness (W6 and the limits) still sees it; the test
    re-measures each floor.
  * M3, M10, M5 and M11 keep their hooks.
  * `test_omitted_variable_plugin_refusals.py` patches `PluginStack.bias`: unchanged.""",
    """- **Existing internal tests.** None is edited. The four plug-in modules pass against the
  prototype (`suite3.out`, 504 of 504). They must pass against the shipped code the same way.
  The finite-difference helpers that read `fold.stack.design[:, [j]]` get the materialized
  design through `__array__` (2.6).""")
rep("""  * an **unpenalized rank-deficient fit** (a covariate equal to the sum of two others, so the QR
    branch runs; m2);""", """  * an **unpenalized rank-deficient fit** (a covariate equal to the sum of two others, so the QR
    branch runs; m2);
  * `test_singular`'s separated fit: the key and the whole text equal (C7);""")

# ------------------------------------------------------------------ 5 gate
rep("""| C agreement | see below | main and head, interleaved | refusal keys equal; every value within relative 1e-10 (κ <= 1e5 on every cell, asserted); head time <= main's, or both under 0.5 s (n2) |
| C-scaled | wiring, W1 x s, s in {3e4, 6e4} | head and main | head correction within 1e-10 of its s = 1 value; κ recorded (1e5 < κ <= 1e10) |""",
    """| C agreement | see below | main and head, interleaved | refusal keys and whole refusal texts equal; every value within relative 1e-10 (κ <= 1e4 on every cell, asserted); head time <= main's, or both under 0.5 s (n2) |
| C-scaled | wiring, W1 x s, s in {3e4, 6e4} | head and main | head correction within 1e-10 of its s = 1 value; κ recorded (1e4 < κ <= 1e10) |
| S suite | the four plug-in test modules | head | every test passes, with none edited |""")
rep("""* C6 (m2): 8k x 20, 10 folds, `C=np.inf`, with a covariate equal to x001 + x002 (QR rank 72 of
  d = 73), ATE, ATT and ATC.""", """* C6 (m2): 8k x 20, 10 folds, `C=np.inf`, with a covariate equal to x001 + x002 (QR rank 72 of
  d = 73), ATE, ATT and ATC.
* C7 (R2-M2): `test_singular`'s separated fit (200 rows, `LogisticRegression(C=1e12,
  tol=1e-14)`, κ = 2.3e133). The key `singular` and its text equal on both commits.""")
between("* A1: 13.9 s against 60 s;", "A miss is reported and fixed before the PR", "@@EXPECTED@@\n\n")

# ------------------------------------------------------------------ 6 studies
rep("""`omitted-variable-bound-plugin-se` reads the path. Its fits are well inside the κ domain, so the
movement is rounding only: **study moved: none**. The evidence is the contract tests and the
declared replay witness of section 3: frozen `plugin_mechanism_term` and `_stacks`, one thread,
50 replicates per scenario, κ asserted.""",
    """`omitted-variable-bound-plugin-se` reads the path. Its fits are expected to be inside κ <= 1e4.
It has N(0, 1) covariates, d <= 4 and n = 1,000, so the movement is rounding only: **study
moved: none**. The evidence is the contract tests and the declared replay witness of section 3:
frozen `plugin_mechanism_term` and `_stacks`, one thread, 50 replicates per scenario, each fit's
κ <= 1e4 asserted. A fit above 1e4 fails the witness; it does not widen the tolerance.""")

# ------------------------------------------------------------------ 7 risks
rep("""- **Badly conditioned fits read a different correction (D1).** Between κ = 1e5 and the
  1e10 limit, a saved result reads a correction that differs by main's rounding error, at most
  about 1e-6 relative (measured 9.5e-7 at κ ≈ 3.7e9). The head is invariant. The
  method-evidence page states the domain. No production fit reaches rev 1's 19% regime.""",
    """- **Badly conditioned fits read a different correction (D1).** Between κ = 1e4 and the 1e10
  limit, a saved result reads a correction that differs by main's rounding error, c x eps x κ:
  measured 9.5e-7 at κ ≈ 3.7e9, and about 2e-5 at the limit with c = 10. The head is
  invariant. The method-evidence page states the domain. No production fit reaches rev 1's 19%
  regime.
- **A seam broken in the shipped code.** The suite run (S) is the check. Each seam of 2.12 has
  a mutation test that patches it, and every one of those tests must fail its witness under
  its mutation.""")
between("- **The p = 300 time line (D4).**", "- **Two BLAS libraries.**", "@@RISK_TIMES@@\n")

# ------------------------------------------------------------------ 8 decisions
rep("""  * Inside κ <= 1e5 the change is rounding only.
  * Between 1e5 and the existing 1e10 refusal limit, the correction and `psi_nu2` change by
    main's own rounding error. That error grows as about eps x κ: measured at most 9.5e-7
    on the production path, and bounded by about 2e-6.""",
    """  * Inside κ <= 1e4 the change is rounding only.
  * Between 1e4 and the existing 1e10 refusal limit, the correction changes by main's own
    rounding error, c x eps x κ. `psi_nu2` does the same up to 1e8 and equals main's above it
    (2.8). Measured: at most 9.5e-7 on the production path, with c <= 9.8. The bound is about
    2e-5 at the limit.""")
between("- **D3. Share J_k between `_stacks` and the engine.**", "- **D4. An amendment", """- **D3. Share J_k between `_stacks` and the engine.** **Recommended: share, through the
  information seam (re-argued for R2-m3).**
  * Rev 3 routes production through `LogisticStack.information`: the only code that forms J_k
    (2.12). W6, which tests that method against finite differences, therefore tests the J_k
    that production uses. M2, M7 and M9 reach both the term and the engine. Their witnesses
    fail with main's floors (`floors3.out`).
  * The engine reuses J_k only for the unedited fold that `_stacks` built. An edited fold (M3,
    M10) gets J_k again through the same method.
  * What sharing gives up is an independent second computation of J_k inside the engine. The
    frozen oracle supplies that: W10b compares the engine with the oracle, which forms A by
    `jvp`.
  * The gain is one syrk per fold: 0.9 of 3.8 n d^2 at K = 2, and 3.6 of 15.2 at K = 3. A2 needs
    it: at @@A2_T@@ s against 65.0 s, it has @@A2_MARGIN@@ s of margin.
""")
rep("""  > treatment fit per fold. The cells at p = 100 pass: two arms 13.9 s and three arms
  > 43.3 s, against 60 s and 65 s. The fitted p exponent is 1.31, under the 1.5 line.""",
    """  > treatment fit per fold. The cells at p = 100 pass: two arms @@A1_T@@ s and three arms
  > @@A2_T@@ s, against 60 s and 65 s. Over p = 20, 100 and 300 the fitted exponent is
  > @@P_EXP@@, under the 1.5 line. Locally it is @@P_LOC1@@ from 20 to 100 and @@P_LOC2@@ from
  > 100 to 300. The asymptotic law is r^2, an exponent of 2, and the fit's own exponent from
  > 100 to 300 is 1.49.""")
rep("""  > streamed implementation takes 86.5 s against a 144.5 s fit, so 0.60 x the fit,""",
    """  > streamed implementation takes @@A4_T@@ s against a 144.5 s fit, so @@A4_RATIO@@ x the fit,""")
between("  **Recommended: yes.** The call's cost is a fixed number of Gram-sized products per fold. That",
        "- **D5. Where the frozen code lives.**", "@@D4_REC@@\n")

open(P, "w").write(s)
print("ok; placeholders:", sorted(set(__import__("re").findall(r"@@[A-Z0-9_]+@@", s))))
