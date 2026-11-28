# X106 D follow-up: default-library allowance, revision 3

Branch `claude/x106-part-d` (cleverly-tmle 559826f) adds `LEARNER_ALLOWANCE = 3.8` bytes per
unit, node and squared bin to the guard's draw when a binned density's treatment learner is the
default library. It was fitted on the eight `gap` cells (`part_d/gap.jsonl`: n 1,000 to 5,000,
T 2, R 2, F 3, 28 to 80 bins) so the binding cell reads exactly MARGIN (1.35) on the traced peak.

## What the 11-27 runs showed

The held-out traced cells and the resident-memory (RSS) runs of review M1 finished on 11-27
(`evidence/2026-11-26-guard-main/heldout-case-*.jsonl`, `rss-*.jsonl`, commits b969d0d, 3fd343f)
after the branch was written. Read against the branch:

| cell | traced, branch | RSS, branch |
| --- | --- | --- |
| held F 1, 80 bins | 1.02 | 0.64 |
| held F 10, 40 bins | 1.05 | 0.48 |
| held T 4, 40 bins | 1.92 | 0.95 |
| held SDR, 80 bins | 1.47 | 0.98 |
| held 160 bins, n 500 / 1,000 | 1.60 / 1.60 | 1.13 / 1.22 |
| fitted cells | 1.35 to 1.51 | 0.54 to 1.04 |

The branch fails its own held-out cells (F 1 and F 10 below MARGIN) and under-predicts resident
memory on nearly every cell. MARGIN rests on resident/traced of at most 1.32 over the calibration
runs; with the default library it is 1.31 to 2.48 here (forest and boosting buffers allocated in
C, which tracemalloc does not see, plus one-time native state).

## Revision 2 and its review

Rev 2 proposed `K + a n_train bins^2` (training rows `n (F-1)/F`, no node factor), fitted by LP on
the eight fitted cells to traced >= MARGIN and RSS >= 1.0. The review (Opus medium, 11-28)
found: (1) held-out F 10 reads RSS 0.997 and the rounding went down; (2) the two constants are set
by two single-sample SDR RSS points (leave-one-out drops a cell to 0.907 and 0.954), and the form
was chosen after reading the held-out cells, so only the constants were held out; (3) an RSS floor
of 1.0 on one sample, with BLAS pinned to one thread, has no headroom; (4) the design width is
dropped (the pooled design is `n_train bins (bins + width + 1)`, all cells width 5 or 9);
(5) the allowance would multiply with repeats and the one-worker bootstrap draw although the
learner's memory is transient; (6) two mutation controls cannot fail a floor-only test; (7) the
cells run the default library for every learner, while the switch reads the treatment learner;
(8) SDR at large n rests on one point. All adopted below.

## Revision 3

Form, added once per process rather than inside the draw:

    allowance = LEARNER_FIXED + LEARNER_ALLOWANCE * n_train * bins * (bins + width + 1)

`n_train = n (F-1)/F` at F >= 2 and `n` at F 1; no node factor (the learner holds one node's
design at a time). In `predict`: `MARGIN * allowance` once for the parent, plus once per started
worker that fits folds (`min(j, F)`) or replicates (`min(j, B)`); not times `repeats`, not per
one-worker bootstrap replicate. Constants per estimator (LTMLE and SDR) only if the new cells show
they differ by more than the noise of the repeated samples; otherwise one pair.

Acceptance, per cell: traced >= MARGIN and RSS >= 1.10 (headroom for sampling noise and threads);
over-prediction at most FACTOR (3.5) traced on every in-range cell. Constants by LP (minimize the
summed ratios subject to the floors) on the fit set, rounded up in stated units; the test
recomputes the LP and asserts the shipped constants are at or just above its solution.

Scope of the switch: the cells run the default library for every learner (the common no-argument
call). Split cells (default treatment learner, calibration GLM outcome) check that this upper-bounds
the treatment-only case; the docs say the allowance was measured with the default library
everywhere. Other learners stay uncounted, as now.

Range rule: a default-library binned fit outside the measured box (n, T, F, bins, width, R,
repeats, bootstrap, jobs) gets the existing extrapolation clause.

## New runs (declaration, rev 3.1 after the design review)

The design review (Opus medium, 11-28) found: (1) control cells inside the LP cannot fail, since
a wrong form only raises a constant; (2) `threads: "default"` left the learners' own thread limit
(`cleverly.learners._threads`) at 1; plus no cell varying T, F 1/F 10 or LTMLE noise in the fit,
too few repeated RSS samples, rows without id/threads/commit, a resume that kept failed rows, and
a run time near 24 h on striped shards. All adopted:

- Three sets. **base** (15 cells) is the only input to the LP: n, bins and estimator at T 2, R 2,
  F 3, P 2, with three RSS samples of each binding SDR cell, two of SDR n 10,000 and two more of
  LTMLE n 1,000 B 40 (with the 11-26 sample, three). The 8 gap cells and the two T 2 F 3 11-27
  cells of the same shape (160 and SDR 80 bins) join it. **check** (28 cells) is read once
  against the frozen constants: F 1 and F 10 (n 2,000), T 4 (n 2,000, B 40), P 20 at B 20 (LTMLE,
  SDR) and P 40 at B 40 (about 1.7x and 2.1x more design than P 2), R 4, repeats 5, one-worker
  bootstrap 3, split learners (LTMLE, SDR, with an all-default SDR twin), unpinned threads (RSS),
  four workers and a two-worker bootstrap (RSS; these check the floor only, since a worker's
  ~300 MB baseline swamps where the allowance sits). The 11-27 F 1, F 10 and T 4 cells are read
  with them. **final** (10 cells, sealed): LTMLE n 3,000 T 3 F 5 B 60 P 5; SDR n 3,000 T 3 F 5
  B 40 P 5; SDR n 8,000 B 20; LTMLE n 1,500 F 2 B 60 repeats 2 P 10; SDR n 2,000 F 10 B 30 P 30.
  It starts at once on its own runner; its numbers are not read until the constants are
  committed.
- Floors apply to the largest rise over a cell's samples. A second pass of two more RSS samples
  goes to whichever base cells bind the first LP (declared now; it does not change the floors).
- A form term passes only if leaving it out fails a check or final cell, or the reason it stays is
  physical and stated; a check cell that fails sends the form back to review, not to a refit that
  absorbs it.
- Harness (`evidence/2026-11-28-allowance/`): `cases_ext.py` (split option; every case passes
  `max_memory_bytes=2**60`); `child.py` (one cell per fresh process; `ALLOWANCE_UNPIN=1` also calls
  `set_thread_limit(None)`); `run.py SET...` (one driver per core over a shared longest-first
  queue with exclusive claims; keeps a row only on exit 0 and a parsed `ok` last line, else moves
  it to `out/failed/`; adds id, set, mode, threads, commit, library versions and `nproc` to
  `out/<id>.json`; `--reset` clears stale claims after a restart). Smoke-tested 11-28 on three
  300-unit cells, two drivers.
- Code: cleverly-tmle main at a fixed commit through `PYTHONPATH=<main>/src` (the provenance
  records the path and commit actually imported).
- Time: about 25 CPU-h base and check, 30 to 38 CPU-h final (h1 traced alone 10 to 15 h). Two
  cloud runners, one on base and check, one on final, each four drivers.

## Rev 3.2 (11-28, before any final cell is read)

The base LP (per estimator: LTMLE K 1.40e7, a 15.2; SDR K 1.18e7, a 19.4) read against the check
cells failed the RSS floor 1.10 on three LTMLE cells: n 2,000 F 1 (0.999), n 2,000 F 10 (0.984)
and the 11-26 n 1,000 F 10 (1.042). Every traced check cell passed (2.09 to 3.49). The form review
(Opus medium, 11-28) found:

- The row variable is right: at n 2,000 and 31 bins the resident residual per training row and bin
  is 1,065, 1,057 and 1,122 bytes at F 1, 3 and 10; nothing in the code grows with the fold count.
  The defect is the split between K and a: the residual is sublinear in n and the bins^2 term
  rises faster than resident memory, so the base LP takes a large K and a small a, and the F 1 and
  F 10 cells (more training rows at the same n) fall about 10% short, beyond the 4% repeat noise.
  Every alternative form fitted on base alone fails a check cell (0.75 to 0.94).
- So, as rev 3.1 says, the form came back to review. Decision: keep the form
  `K + a * n_train * bins * (bins + width + 1)`, once per fitting process (K is mostly one-time
  native state). The check set is spent: refit on base + check + pass 2, taking each cell's
  largest sample. No folds term (no mechanism; it gains nothing).
- Per-estimator constants stay, because at matched cells SDR's residual exceeds LTMLE's by 9% at
  n 2,000 and 17 to 20% at 5,000 and 10,000, beyond the noise; at n 1,000 they match. The docs say
  the constants absorb estimator-specific resident error, not that the learner differs.
- FACTOR: on repeats 5 the bare model reads 2.19 and the allowance adds about 1.3, so a default-
  library fit can exceed 3.5. A separate `LEARNER_FACTOR` is set from the measured maximum over
  every in-range default-library cell after rounding the constants, rounded up to 0.25, and the
  refusal names it for default-library binned fits. The constants are not chosen to fit under 3.5.
- The split cells: LTMLE all-default bounds the split (35.2 vs 32.4 MB); for SDR they match
  (35.7 vs 35.8). The docs say "matches or bounds".
- c13 and c14 (unpinned threads) and pass 2 finish before the constants are frozen.

The sealed final set is then the one held-out test. Pre-declared outcome: if every final cell
reads at least MARGIN traced and 1.10 resident, the constants ship. If any reads below, stop and
take it to Eric with the readings; no third refit. The final set has no F 1, T 4, repeats 5,
bootstrap, split or worker cell, so the docs call those readings in-sample.

## Code, tests, docs (after the runs)

- `_memory_guard.py`: `LEARNER_FIXED`, `LEARNER_ALLOWANCE`, `learner_bytes(counts)`, the
  `predict` placement, the range rule; `LEARNERS` sentence.
- Records copied byte for byte into `tests/diagnostics/x106_j2d_memory/part_d/` (the 11-27
  records and the new ones; none carries `adaptive_density`, which tests set explicitly).
- Tests: every fit and final cell reads >= MARGIN traced and >= 1.10 RSS; LP pin; mutation
  controls written as refits (units in place of training rows; `bins^2` without width; allowance
  inside the draw, read on the repeats cell against FACTOR) each failing a named cell; an upper
  bound on the T 4 cell for the no-node-factor claim.
- Docs: the Memory section of `longitudinal-tmle.md` and the refusal row in
  `scope-and-refusals.md`, quoted from `generate.py`.

## Results (11-28)

- Base 15, check 28 and pass 2 10 cells ran on cleverly-tmle 454e38a1 with no real failure (empty
  partials from machine restarts in `out/failed/`). Unpinned threads read about 8 to 10% above the
  pinned twins; they enter the fit as check cells.
- Frozen (plans 28d50ad2, `analysis/frozen.json`, before any final cell was read): LTMLE
  K 4,170,000, a 23.85; SDR K 7,160,000, a 23.20; LEARNER_FACTOR 3.75 (largest one-worker traced
  reading 3.52, repeats 5). Fitted cells read 2.17 to 3.52 traced and 1.10 to 2.13 resident.
- Final set (`analysis/final.py`): 2.16 to 3.14 traced and 1.27 to 1.92 resident; every cell
  passes the pre-declared rule, so the constants ship (cleverly-tmle #887).
- Implementation review (Opus medium): no blockers; wording fixes applied.
