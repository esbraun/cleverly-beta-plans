# X142 9z plan: the dose-response curve and the continuous-dose MSM at 100k rows (X158-F9)

Rev 1, 2026-12-16. Fix-table entry 9z, finding
[X158-F9](../../external-review/library-audit-2026-12-06/findings/X158-F9.md), evidence
`audit-evidence-X158.md`, re-baseline `9z-pilot/README.md` (cleverly-tmle main 7deec9b9, after
part 2's table fill and part 3's guard).

## 1. What is wrong, on today's main

The finding closes when "the curve and the MSM fit at R0 at the default settings, or the default
refuses only what truly would not fit; overhead and peak are under the section 4 lines at 17
bins; R1 is confirmed". The section 4 lines are: overhead at most max(2 min, 0.5 x learner time),
peak at most 3 GB and 8 designs above the data, growth exponent at most 1.3.

The re-baseline (`9z-pilot/`) names three causes, all outside the learners:

1. **Node predictions re-gather the covariates once per node.** The curve and the MSM predict
   the outcome regression at every quadrature node. `cross_fit_companion.predict_all`
   (`_nuisance.py:1523`) asks each node's `RowDesign` for the fold's held-out rows, and each
   call gathers the same covariates again (`RowDesign._gather`, `causal_data.py:377`): 37,460
   gathers for the curve at 10k (83 of 132 s), 10,090 for the MSM (16.6 of 34 s). The curve then
   `np.vstack`s the gathered blocks (27 s). The MSM predicts each node in its own learner call
   (5.7 s of per-call cost), because only the curve's nodes take the stacked path.
2. **The stacked chunk is fixed in rows and held twice.** `_STACKED_ROWS = 200,000` rows per
   stacked call is 570 MB at 356 columns, and `np.vstack` holds it beside its list of blocks:
   the curve's peak at 5k is 1.2 GB, about 87 designs, for this alone. It does not grow with
   `n`, but it is a fixed 1.1 GB that every fit pays, and `node_memory` counts it.
3. **The MSM holds every node's design and weights as full arrays.** `MSMSet.evaluate`
   (`msm.py:1317-1337`) stacks `K` per-node `(n, p)` designs into `(n, K, p)` (holding the list
   and the stack at once), and holds the `(n, K)` clever weights, their massed copy and the fine
   weights. At 20k x 20 the MSM peaks at 2.9 GB, about 250 designs. `continuous_msm_memory`
   counts `13 + 4p` doubles per cell, which refuses R0 at default bins (1,944 nodes, about
   30 GiB). For `MSM.linear` and any working model whose design and weight read only the dose,
   every row of a node's arrays is the same value.

Two refusals are separate from those causes:

4. **The curve's default node budget is a fixed 4 GiB.** With `max_memory_bytes=None`,
   `DoseResponseTMLE._preflight_memory` (`dose_response.py:1775`) refuses a request whose
   prediction passes `NODE_MEMORY_BUDGET`, whatever the machine has. Every other guard reads the
   available memory.
5. **The study route refuses `runtime.max_memory_bytes`.** `DOSE_RESPONSE_GAP_FIELDS`
   (`methods.py:3025`) lists it under X95 part (e). X95 is an on-demand row with no thread. The
   curve's estimator already takes the keyword, so this slice is one routing line, and the row
   rule ("fix within the row") puts it here. X95 keeps the rest of part (e).

The binned density at default bins is not a cause here. At 100k x 100 its 167-bin table needs
32.6 GiB (10 folds), and the density's own check refuses it with a bin count that fits. That
refusal is true, so the finding's "refuses only what truly would not fit" holds for it.

## 2. The change

### Part A: one gather per fold, filled in place (both routes)

- **`predict_all`, stacked path.** Group the node designs of a fold by their covariate source
  (a `RowDesign` with the same `covariates` and `level` objects; any other design keeps the
  current path). For each group:
  - gather the fold's held-out covariates once, `base = covariates[rows]` (row-chunked as
    `_gather` does, C order);
  - allocate each stacked chunk once, `(m x size, width)`, and fill it in place: per design, the
    treatment columns from its own treatment block, the covariate columns copied from `base`
    (a contiguous copy, no fancy indexing), and the level column;
  - predict the chunk, scatter the predictions as today.
  The values in every row are the bytes `RowDesign.rows(rows)` gives. A new
  `RowDesign.fill_rows(out, base, rows)` writes them, and `rows()` uses the same code, so the two
  cannot drift.
- **Chunk size in bytes.** `_STACKED_ROWS` becomes `_STACKED_BYTES = 64 MiB` (designs per chunk =
  `max(1, (64 MiB // (8 width)) // size)` for a fold of `size` held-out rows). This keeps a learner call over thousands of rows, which is
  where per-call cost stops mattering (measured in the pilot below), and takes the chunk from
  570 MB to 64 MB at 356 columns.
- **The MSM's nodes take the stacked path.** `fit_nuisances` turns on `stack_predictions` for
  the continuous MSM's node designs, as it does for the curve's (they are all one shape). Today
  it predicts them one call per design.
- **`node_memory`** replaces the 200,000-row chunk term by the byte cap and drops the list
  copy, and the MSM's guard term gains the gathered base `8 r_test p` (one per fold job).

Predictions are unchanged. Each row's design bytes are the same, and the learner sees the same
rows. Only the grouping of rows into calls changes, as it already does with `n`. At one BLAS
thread each row's prediction is the same bytes. The existing contract
(`cleverly.learners._threads`) already says a multi-threaded library can differ in the last digit.
A test checks exact equality at one thread for L0, a `LogisticRegression` and a `SuperLearner`.

### Part B: the MSM's arrays held once, and as broadcasts when the rows agree

- **No list-then-stack.** `MSMSet.evaluate` writes each node's design into a preallocated
  `(n, K, p)` array and each node's weights into a preallocated `(n, K)` array, instead of
  holding a list and its stack.
- **Row-constant nodes are stored once.** After a node's design and weight are computed, the fit
  checks whether every row equals the first. This is exact equality, and it holds for every
  working model that reads only the dose, `MSM.linear` included. When it holds for every node,
  the arrays are stored as `np.broadcast_to` views of one `(K, p)` block and one `(K,)` row, with
  zero bytes per row. Downstream code then reads them as read-only arrays.
  - An audit of every reader (`msm.py`, `submodel.msm_submodel`, the weighted fluctuation, the
    working-model means, `_strata`) confirms that none writes into them. A broadcast array
    raises on any write, so a missed writer fails loudly in the tests rather than corrupting a
    result.
  - Where a reader multiplies the design by per-row arrays, numpy broadcasting gives the same
    values. Where a reader would materialize `(n, K, p)` anyway (an `einsum` or a reshape to 2-D),
    the plan names the call and changes it to read the `(K, p)` block. The implementation lists
    each such site, and the tests pin it.
- **`continuous_msm_memory`** learns which case holds. With broadcast design and weights, the
  per-cell count drops the `p` design columns and the two weight arrays, leaving the
  predictions, their targeted copies and the fluctuation's per-cell vectors. The guard's
  `msm_term` reads the same flag, so the point guard's prediction follows. A working model that
  reads `V` keeps today's count.

The arithmetic is unchanged. Each value read is the same double, so the results are byte
identical. A test checks that against the current main on the MSM unit fixtures and the
committed MSM study artifacts (the projection fixtures reproduce exactly).

### Part C: the curve's default budget, and the study route's `max_memory_bytes`

- With `max_memory_bytes=None`, `_preflight_memory` compares the tiled prediction (`new`)
  against `available_memory()`, as the point and longitudinal guards do. Where the platform
  reports none, nothing is checked. The fixed `NODE_MEMORY_BUDGET` and the untiled `old` count
  are removed: they existed only to keep the 4 GiB rule from refusing what the untiled pass
  accepted.
- `("runtime", "max_memory_bytes")` leaves `DOSE_RESPONSE_GAP_FIELDS`, and the study route passes
  `runtime.max_memory_bytes` to `DoseResponseTMLE(max_memory_bytes=...)`. The X95 roadmap entry
  loses that field from part (e) and keeps the rest.
- The refusal message keeps its ways out and names "the memory available now" when it read it.

## 3. Measurements and acceptance

The cells run on the cloud machine through the X145 harness and the X158 routes, with L0 learners
and `n_jobs=1`, in this thread's foreground. A pilot of Part A at 10k (both routes) runs before
the full ladder.

| cell | route | n x p | bins | what it checks |
| --- | --- | --- | --- | --- |
| Z-c10, Z-c30, Z-c100 | curve, study route | 10k, 30k, 100k x 100 | default | overhead, peak, exponent; R0 fits or the density refuses truthfully |
| Z-c100-b17 | curve, study route, `max_memory_bytes=13e9` | 100k x 100 | 17 | the section 4 lines at 17 bins (X158: 1,641 s, 22 designs) |
| Z-m10, Z-m30, Z-m100 | MSM | 10k, 30k, 100k x 100 | default | as above; R0 fits or is refused truthfully |
| Z-m100-b17 | MSM | 100k x 100 | 17 | the section 4 lines at 17 bins (X158: 525 s, 29 designs) |
| Z-c100-b17-R1, Z-m100-b17-R1 | both, L1 (CatBoost) | 100k x 100 | 17 | R1 confirmation (overhead line 0.5 x learner) |
| Z-chunk | curve, 10k x 100, chunk caps 16, 64, 256 MiB | | default | per-call cost vs chunk size |

Acceptance:

- **Curve and MSM at 17 bins, R0:**
  - overhead under max(2 min, 0.5 x learner);
  - peak under 3 GB and 8 designs;
  - growth exponent from 10k to 30k, and 30k to 100k, at most 1.3;
  - R1 confirmed on the same lines.
- **Defaults at R0:** each route either fits, or is refused by a guard whose prediction exceeds
  the machine's available memory and names a way out (the density's 167-bin table is the
  expected one for the curve).
- **Predictions and estimates:** byte-identical to main on the fixed fixtures at one BLAS thread
  (Parts A and B), and the committed curve and MSM study artifacts reproduce exactly.
- **Guards:** `node_memory` and `continuous_msm_memory` stay upper bounds. Each recalibration
  cell reads under its prediction, with the same reading ratios as the X106 D3 and X158-F2
  probes (0.6 to 0.94). A cell that reads above 1.0 sends the plan back for review.

If Part B's broadcast does not bring the MSM at 17 bins under 8 designs, the remaining terms (the
`(n, K)` predictions and their targeted copies) are measured and reported. A row-blocked
fluctuation (accumulating the Newton sums over row blocks so that no `(n, K)` per-cell vector is
held) then becomes a part D with its own plan and review, because it reorders sums and can move
last digits.

## 4. Alternatives considered

- **Raise `_STACKED_ROWS` or lower it as a row count.** The chunk's bytes depend on width, so a
  row cap is wrong at either end. The byte cap is the measured fix.
- **Stack the gathered blocks lazily (a view per design).** numpy has no zero-copy stacked view,
  and the learner needs one contiguous matrix per call.
- **Reduce the MSM's quadrature nodes.** That changes the estimand's numerical integral and moves
  studies. It is not a scale fix.
- **Leave X95's slice to X95.** X95 has no thread, and the finding depends on it. The slice is one
  line plus a test, and it changes nothing else in part (e).

## 5. Tests

- **`tests/unit/test_dose_response*.py`, `tests/unit/test_continuous_msm*.py`:**
  - Exact equality of node predictions and estimates against a frozen copy of the old
    `predict_all` path, for L0, `LogisticRegression` and a small `SuperLearner`. The designs are
    a curve with two pairs and strata, an MSM with a level column (an intermediate), and a
    cross-fitted and an in-sample fit.
  - `RowDesign.fill_rows` equals `rows()` byte for byte, in C order, including a broadcast
    treatment block and a level array.
  - Gather counts: a spy on `RowDesign._gather` sees one gather per fold and covariate source,
    not one per node. This is the witness that Part A is in force.
  - The chunk cap: a spy on the learner's `predict` sees no call above `_STACKED_BYTES`.
  - MSM broadcast:
    - `MSM.linear` stores broadcast arrays, with `strides[0] == 0`;
    - a working model whose design reads `V` stores full arrays;
    - the estimates are identical either way;
    - a write into the broadcast design raises.
  - `continuous_msm_memory` and `node_memory`:
    - golden values for both cases;
    - a traced bound cell for each, `peak <= predicted`;
    - mutants (the base gather dropped, the chunk counted at 200,000 rows, the broadcast case
      counted as full), each of which breaks a golden or a bound.
  - Part C:
    - the curve with `max_memory_bytes=None` reads `available_memory` (monkeypatched to 1 byte,
      it refuses; to `None`, nothing is checked);
    - the study route passes `runtime.max_memory_bytes` through, and the old gap refusal is
      gone;
    - the `test_method_engine_options` row for the field moves from refused to routed.
- **Shared tests:** the `DOSE_RESPONSE_GAP_FIELDS` pinning test changes by one entry. The PR notes
  the change.

## 6. Studies and docs

**Study moved: none.**
- Parts A and B change no value read.
- Part C changes which fits are admitted, not what an admitted fit returns.
- The committed curve and MSM artifacts are re-verified by the fast suite.

**Docs:**
- `dose-response.md` (memory and the default budget);
- `msm-projections.md` (the memory term);
- `run-time-and-memory.md` (the curve's row of the memory table);
- `settings.md` (`max_memory_bytes` on the curve);
- the X95 roadmap line.

## 7. Order

1. Part A, with its 10k pilot, then its PR.
2. Part B, then its PR.
3. Part C, which is small and can join Part B's PR.
4. The full ladder on the merged code, R1 last.

Each PR is measured before it opens. The results PR closes 9z, or opens part D under section 3's
rule.
