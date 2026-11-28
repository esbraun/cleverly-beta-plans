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

## New runs (declaration)

Harness: `evidence/2026-11-28-allowance/` (`cases_ext.py` adds the split option to the D recal
builder; `child.py` runs one cell in a fresh process, traced through the recal `grid.py` or
resident through `rss_gap.py`; `run.py SET SHARD SHARDS` drives and resumes). Code: cleverly-tmle
main (the guard does not refuse these sizes; the counts are recorded and the allowance is applied
in analysis). Smoke-tested on two 400-unit cells.

Fit set (`cells-fit.json`, 28 cells), all T 2, R 2, F 3 unless stated:

- repeated RSS samples of the binding SDR cells: n 1,250 and 5,000, B 20, two each;
- SDR n 2,000 and 10,000, LTMLE n 10,000, B 20 (traced and RSS): large n;
- width: LTMLE and SDR n 1,000, B 40, P 20 (traced and RSS);
- repeats 3 (B 40) and one-worker bootstrap 3 (B 20), LTMLE n 1,000 (traced and RSS);
- R 4, LTMLE n 1,000, B 40 (traced and RSS);
- split: LTMLE and SDR n 1,000, B 40, default treatment learner only (traced and RSS);
- default threads (RSS): LTMLE n 1,000 B 40; SDR n 5,000 B 20;
- workers (RSS): LTMLE n 2,000, F 5, B 40, four workers; bootstrap 4 at two workers, n 1,000, B 20.

Final held-out set (`cells-final.json`, 8 cells), read once after the constants are frozen and
never used to pick the form: LTMLE n 3,000 T 3 F 5 B 60 P 5; SDR n 3,000 T 3 F 5 B 40 P 5; SDR
n 8,000 B 20; LTMLE n 1,500 F 2 B 60 repeats 2 P 10 (traced and RSS each).

Each control and what it can show: the repeated samples bound RSS noise at the binding cells; the
large-n cells test linear extrapolation in n, where the need per row falls on LTMLE but SDR is
open; P 20 can fail a `bins^2`-only form (about 1.3x more design at 40 bins); repeats and bootstrap
can fail a once-per-process allowance if the learner's memory is retained across draws; R 4 can
fail if the allowance scales with regimens; the split cells can show the all-default cells do not
upper-bound treatment-only; the threads cells can show the pinned RSS is low; the worker cells
check the per-worker add. The final set can fail the frozen constants.

Expected run time: about 40 to 60 CPU-hours (traced cells run about twice the RSS time; the 10,000
unit SDR cells are the longest, around 3 to 6 hours each). Four to six shards on a cloud runner,
under 24 hours.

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
