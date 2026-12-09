# X137 part 2b: X168-F5 residuals (a) and (c)

Rev 2, 2026-12-09 (review 1 remediated: `implementation-review-2b-1.md`). Owner: X137. Finding: X168-F5 (TRACKER fix table 9d), residuals (a), (b), (c)
in its disposition and `evidence.md`. Code: cleverly-tmle `claude/x137-part2b`, built on part 2a
(`claude/project-thread-4ejr6p`).

## 0. Eric's decision (2026-12-09, decision card)

The node-wise survival cells are judged against **8 designs plus the result's own retained
per-node records** (the n x T arrays a fitted result returns and the validation and
learner-assessment tools read). The R0 and 1M x 100 lines are otherwise unchanged: the 1M x 100
extrapolation of the peak stays judged against 8 GB. Reason: at p = 20 one design is 21
n-vectors, so 8 designs is 168, while the per-node records alone (stitched initial and
regression targets, pseudo-outcomes, bounded initial predictions: R x sum of horizons each, 100
apiece on X168's route) are about 400. It mirrors the pooled 8 GB + M_train amendment
(`plan-survival-memory.md` section 5, review 2). Audit README section 4 is amended in this
row's plans PR, with the reason and the decision.

## 1. Measured attribution (main + part 2a)

`part2b/peak_probe.py` snapshots the live set at the traced peak (X168's route, L0, 20
intervals, horizons 5, 10, 15, 20, two regimens); `part2b/snap_group.py` groups it by the
innermost cleverly frames. At 30k x 100, in n-vectors (one design = 101):

| iterated mean (1,018) | | hazard one step (about 1,180) | |
| --- | --- | --- | --- |
| multiplier bootstrap blocks (fixed size) | 250 | walk states and their temporaries (`hazard.py` 1052-1137, 2936) | 640 |
| stitched initial, regression targets (records) | 200 | out-of-fold censoring predictions | 95 |
| bounded initial predictions (records) | 100 | cumulative raw and bounded weights | 80 |
| targeted pseudo-outcomes (records) | 100 | held-node factors of one, one per plan and node | 76 |
| cumulative raw and bounded weights | 80 | plan arms: resolved and frozen copies | 120 |
| out-of-fold censoring predictions | 57 | per-node hazard inputs | 160 |
| plan arms: resolved and frozen copy | 80 | | |
| held-node factors of one | 38 | | |
| clever covariates, node scores | 75 | | |

`part2b/retained.py` measures the result's retained records beside the traced peak: numpy
buffers reachable from the result, each counted once by its owning base, and only those allocated
during the traced fit (review R8: about 2 designs reachable from the result predate the fit, the
study's input and panel, and were never in the peak). It prints the records by allocation site.
Part 2b head, 3k x 100, cross-fitted, traced, in designs:

| model | peak | records | excess |
| --- | --- | --- | --- |
| iterated mean | 11.98 | 6.82 | 5.16 |
| hazard | 10.39 | 3.21 | 7.18 |

The audit judges whole-process RSS (audit README, Measurement), which ran about 4 designs above
the traced peak at R0 in part 2a; the hazard cells are therefore the tight ones, and the ladder
records both.

## 2. Changes (analysis-preserving: every estimate, influence curve and diagnostic bit for bit)

- **E1 (residual c). Pooled stacks predicted in row blocks.** `StackedRows.predict_block`
  (65,536 rows) makes `cross_fit_companion` predict a stack block by block: `block(start, stop)` builds the whole
  stack's rows in its memory order (F when the node design is F-ordered), and a cross-fitted
  fold's test rows are gathered block by block in C order as before. A single-fold pooled fit
  then never builds the whole `(n T, w + 1)` prediction stack; its training rows (the at-risk
  rows, about three quarters of the stack on X168's route) are still built, so E1 shows at sizes
  where prediction, not training, sets the peak. Blocks are preallocated into one output (review
  R3). Bit identity rests on learners predicting row by row with one BLAS thread: with several,
  OpenBLAS splits a product by row count, so a block's value can move in its last digit, the
  class of change `cleverly/learners/_threads.py` already documents for thread counts; the code
  and the technical reference state this contract (review R1, documented rather than waived by
  re-measurement). A structural witness shows a one-fold fit never asks for a whole stack
  (review R2); a 16-row-block witness against the materialised-stack fit covers one and two causes,
  iterated mean and hazard, one and three folds; the A/B of section 3 covers the shipped
  learners (L0 and the default library) at sizes past one block.
- **E2. The hazard walk holds two states.** A rejected candidate is released before the next is
  built (it stayed bound until the next assignment finished, so three states were live), and
  the step is scaled in place.
- **E3. In-place logit clip.** `clip_logits` and `HazardState.moved` write into one new array,
  element for element the shipped `np.where`/`np.clip` values (shifted cells take
  `(eta - top) + high`, the rest keep `eta`, `-inf` restored after the clip); witness against
  a frozen copy of the shipped expressions with NaN, `-inf`, over-bound and bounded-node cells.
- **E4. One read-only factor of one.** Held and density-ratio nodes' treatment factors and every
  node's censoring factor without censoring share one read-only n-vector per fit rather than
  one per plan and node.
- **E5. Plan arms held once.** A resolved static plan's arms are read-only from resolution, and
  `_frozen_plans` keeps a read-only array that owns its data instead of copying it; other arms
  (writeable, views, unpickled) are still copied.
- Not changed, and why: the per-node records (kept, judged by section 0); the multiplier
  blocks (fixed size, 0.4 design at 100k and falling); out-of-fold censoring predictions (one
  per plan and node, read by the weights).

## 3. Measurement

On the branch head against part 2a's head, alternated, X145 harness, X168's route and seeds,
L0, warm repeats 3, one idle 4-core session (a runner thread, brief written after review):
node-wise R0, n 300k and p 20 on both models; pooled cross-fitted 30k and 100k and single-fold
(`cross_fit=False`) 10k, 30k, 100k on both models. Each cell also gets `retained.py`'s records
at its size. Every cell reports raw peak (RSS, judged; traced beside it), records and excess, for
before and after, and attributes each change to the column it moves (review R9: E4 and E5 lower
peak and records together where the result keeps the array, so the excess alone would hide them). Judgement per cell: node-wise peak above data less the retained records against 8
designs; the node-wise 1M x 100 extrapolation (100k, 300k) against 8 GB; pooled R0 against
3 GB; pooled 1M extrapolations against 8 GB + M_train (cross-fitted, residual b, and now single
fold, residual c, since E1 removes the whole stack). Estimates byte-equal on every cell. The pooled A/B already run (`part2b/ab/`) is byte-equal on
six cells: L0 cross-fitted and single fold on both models, and the default library single fold
only on both models.

## 4. Guard

Lower peaks only widen the guard's over-prediction; the node-wise and pooled predictions are
rechecked on the measured cells against `FACTOR` (3.5), refitting only a family that crosses it.

## 5. Acceptance

F5 closes when: every node-wise cell meets section 0's line; the node-wise 1M extrapolation is
under 8 GB; the pooled 1M extrapolations (cross-fitted and single fold) are under 8 GB +
M_train; estimates byte-equal; the fast suite (`pytest -q -n auto --dist loadgroup`) and
`nox -s docs` pass in CI; `python -m tests.docs_impact` is clean or waived with a true reason
(review R10). Otherwise the residual stays open with its numbers.
