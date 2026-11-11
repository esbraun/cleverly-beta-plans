# Design and implementation review: X4-finite-sample re-declaration

Reviewer: Opus (medium), 2026-11-11. Code at cleverly-tmle `58bba782` on branch
`claude/project-thread-8qp0iz` (`git diff 81351d91..58bba782`). Inputs: plan rev 2, the plan
review, the runner brief draft, CLAUDE.md, the testing strategy, method benchmarking and the
AGENT-BRIEF. Reviewer scripts are in `/tmp/claude-0/x4design/` (`seeds.py`, `noise.py`,
`rsize.py`, `combo.py`). No code was changed and nothing was committed.

Verdict: **run after fixes.** The design is sound and the implementation matches plan rev 2. No
committed cell is dropped, relabelled or re-ruled, no threshold moves, the committed seeds
reproduce their rows bit for bit, the guard is non-vacuous, and the ledger change hides nothing.
Two things should be fixed before the run because they cannot be fixed after it: the
replication counts are not set by the project's own sizing rule and the design test does not
compute them (MAJOR 1), and the runner brief installs a floating stack instead of the locked one
the committed rows were made on (MAJOR 2). Neither needs a replan.

## What was checked and holds

**Data-generating laws.** Unchanged. The SDR family law, the selected law and its weights are
the committed ones; no learner, fold count, `G_BOUNDS` or truth changes. The three new fit sets
read the same law objects as their 2,000 twins (`SEPARATE_SIZES["selection_weighted_n2400"]`
names the law `weighted`; the SDR cells draw `sdr_law.sample`).

**Never-game list (check 1).**

- No cell leaves. `PROPERTY_CELLS`, `FIT_SETS` and `declared_cells()` keep every committed label,
  size and replication count (`FIT_SET_SIZES` pins all of them and passes).
- No verdict rule changes. `sequential_double_robustness_verdicts` and `_sdr_rule` read the same
  three clauses for `both_correct` and `P_C` at every size (the loop now also covers 4,800), and
  the two-size rule of `P_A`, `P_B`, `P_D` reads `SDR_TWO_SIZES` = (2,000, 8,000), the old
  `SDR_SIZES`. `separate_calibration_verdicts` is untouched; `PROPERTY_GROUPS` keeps every
  committed group.
- No margin, floor, band, `CONTROL_FLOOR`, `SHRUNKEN_SE_FACTOR` or `NOISE_SD` value moves.
- "Reporting" is a declared classification only (`BELOW_TAIL_SIZE`); the verdict still reads the
  coverage clause, so `both_correct__n_2000` stays red. This is the X39 treatment the plan
  review asked for.
- Classifying the green `P_C__n_2000` and weighted 2,000 cells as reporting after their verdicts
  softens only their declared red-cell route (a Wald-only red would read reporting rather than
  defect suspect). It is acceptable because the classification is derived outcome-blind from the
  exact law and the guard enforces it, but the plan should say so in one sentence (MINOR 4).

**Seeds (check 3).** `_seed` hashes `(family, label, replicate)` and not n or R, so the new labels
read fresh streams and the committed labels redraw theirs. Across all 71,700 fit-set draws of the
new declaration there are no seed collisions (`seeds.py`). Refitting replicates 0 to 2 of
`both_correct__n_2000`, `P_C__n_2000` and `selection_weighted__correctly_specified` on this venv
reproduces the committed estimates and standard errors exactly. The weighted and clustered
derived controls rebuilt from the committed positive rows equal the committed control rows
exactly (`noise.py`): the 2,000 noise arm keeps its label-seeded stream and its scale 3.0457 /
sqrt(2,000). The noise stream of the 2,400 label (`efficiency_noise`, label) and its bootstrap
seeds (`stream_seed(STUDY, family, cell)`) are fresh. `test_no_two_families_share_a_declared_stream`
passes; note it keys on (law, family), so it cannot see an overlap between two labels of one
family (MINOR 3).

**`_derived_arms` (check 2).** The noise scale is `NOISE_SD[label] / sqrt(SEPARATE_SIZES[label][1])`,
so the 2,400 arm scales by 2,400 and the 2,000 arm is unchanged. Correct.

**Controls of the weighted 2,400 cell (check 2).** Each must put its SE-ratio interval wholly
below 0.93. On the 8,000-draw probe (SE ratio 0.985, root-n spread 3.179) the shrunken arm sits
near 0.985 x 0.70 = 0.69 and the noise arm near 0.985 / sqrt(1 + (3.0457 / 3.179)^2) = 0.71, both
more than ten bootstrap half-widths below 0.93 at R = 6,000; the planner's simulation passes them
in 200 of 200 studies. They can show their target failure. Like their committed siblings they are
mechanical, so they test the SE-ratio rule's ability to see a too-small SE, not the estimator.

**Sample-size ladder and cell sizes.** The tail sizes recompute in the guard (kappa 146.36 /
`n_kappa` 2,326 contrast; 99.25 / 1,572 `P_C` own; 73.39 / 1,159 weighted) and every other
computable Wald cell already sits at or above twice its tail size. 4,800 and 2,400 are the least
multiples of 400 at or above 4,652 and 2,318. I confirmed the exact-law frame is equally
weighted (`kappa(ones, own_curve(both_correct))` = 146.36, equal to the EIF's), so the own-curve
tail sizes are right.

**Pass probabilities (check 4).** `rsize.py` recomputes them from the pilot CSVs: `both_correct`
4,800 at R = 1,500 0.9953, `P_C` 0.9995, weighted 2,400 coverage clause at R = 6,000 0.9716, and
the product 0.967. The SE clause and both controls pass with probability near 1 at R = 6,000 (a
normal approximation of the ratio's sampling error from 8,000 draws agrees with the simulation).
At a true coverage of 0.95 every new gated cell passes with probability above 0.999.

**Guard and witnesses (check 5).** `_wald_cells()` is built from `declared_cells()`, so a new
positive cell cannot skip it; it lists 25 Wald cells (6 SDR, 3 rate, 8 interval, 2 clustered,
2 weighted, null, power, overfitting, band) and the partition holds. Each witness calls the
checker on a mutated input and fails under its mutation: gating `both_correct__n_2000` again,
dropping or shrinking the weighted twin, an own-curve-only tail size (3,200 for `P_C`), an
undeclared Wald cell, and pinned kappa values at rtol 1e-9. Check 3 ties the ledger to
`BELOW_TAIL_SIZE` and to "fails on coverage alone" with a passing-cell mutation.

**Ledger (check 5).** `REPORTING_ROWS` changes only the "fails by" text of a red row; no reader
filters or skips a row by it (`git grep` finds only the two `red_rows` branches and the two
tests). The property branch applies only when no failure override exists. The long-horizon test
now filters truth keys and asserts there is at least one, so it is not vacuous. No other red row
is hidden: the red-cell page still lists both `longitudinal-sdr` reds.

**Tests (check 7).** `test_longitudinal_sdr_design.py`, `test_sdr_below_tail_size_reading.py`,
`test_red_cell_ledger.py`, `test_study_provenance.py` and `test_support_dispositions.py`: 282
passed. `test_long_horizon_design.py -k reporting` and `test_method_evidence.py -k sdr`: see the
result line at the end of this file.

**Runner brief (check 6), what holds.** The commit is the full `58bba782` SHA. `--skip-reference`,
`--jobs`, `--cache`, `--keep-cache` (hidden) and `--fresh` exist in `tests/canonical/regenerate.py`,
and `--replicates`/`--n` would indeed change the declared run. Resume works as described: the
scratch is keyed by a resume key holding the declaration hash, the git state and the Python
versions; property replicates are checkpointed under `<cache>/checkpoints` through the ambient
`replication.checkpoints` context; a scratch written under another key is refused rather than
mixed. The report script runs on the committed files (56 cells, 54 passed). The compute estimate
(about 5.9 CPU-h, `mtp_up` 3.5 of it) is plausible from `timing_all.log`; 2 to 3 h wall on 4
cores is plausible if the memory cap leaves 4 workers for `mtp_up`.

## Findings

### MAJOR 1. The replication counts do not follow the project's sizing rule, and the design test does not compute them

The sibling design tests size calibration and coverage cells as "the smallest multiple of 400
whose family-wise pass probability reaches 0.95", and assert both that R reaches it and that
R - 400 does not (for example `test_categorical_incremental_design.py:464`,
`test_longitudinal_repeated_crossfit_design.py:692`, `test_learned_rule_*_design.py`). The
AGENT-BRIEF says to "compute that in the design test before declaration". Here:

- R = 1,500 for the SDR cells is not a multiple of 400 (it was fixed in rev 1 from a probe).
- R = 6,000 for the weighted cell was picked from the grid (4,000, 6,000, 8,000). On the same
  probe and with the SDR cells at 1,500, the smallest multiple of 400 meeting 0.95 is **5,600**
  (family-wise 0.959; 5,200 gives 0.946).
- The design test pins `GATED_PASS` as hard-coded numbers and checks only that their product
  equals the hard-coded `FAMILY_WISE_PASS`. That test cannot fail for a wrong pass probability.

Joint options on the 400 grid (`combo.py`, Jeffreys over the pilots): SDR 1,200 with weighted
6,000 gives 0.956 and the fewest fits (8,400 new draws); SDR 1,600 with weighted 5,600 gives
0.961 (8,800); the declared 1,500 with 6,000 gives 0.967 (9,000). The declared design is about 7%
larger than either rule-conforming design. This is not gaming in effect (a larger R cannot buy a
pass for a cell whose true coverage is below its floor, and the counts were fixed before the
run), but it departs from the project's rule without saying so, and an R chosen off-rule is
exactly what a later reader will question if a cell lands near its edge.

Fix (before the run): either (a) declare SDR R = 1,200 and weighted R = 6,000 (or 1,600 and
5,600), with the rule stated, or (b) keep 1,500 and 6,000 and state in the plan and the
properties docstring why they depart from the 400-grid rule. In both cases replace the
`GATED_PASS` record with a computed check: put the pilot counts in `DESIGN_PROBE` form (1,884 of
2,000; 1,895 of 2,000; 7,496 of 8,000), compute the Jeffreys-averaged clause pass with
Clopper-Pearson at the study's confidence level in the test, assert family-wise >= 0.95 at the
declared counts and (under option a) < 0.95 at one grid step less, and assert the weighted
SE-ratio clause passes with probability >= 0.90 under perfect calibration at the declared R (the
AGENT-BRIEF calibration rule). Re-run the failure probe only if a count grows beyond 2,000
streams (it does not under either option).

### MAJOR 2. The runner brief installs a floating stack, which breaks reproduction of the committed cells and can break resume

The brief sets up with `uv pip install -e ".[dev,docs]"`, which ignores `uv.lock` and resolves
the newest releases. The committed rows were made on numpy 2.5.4, scipy 1.18.1, pandas 3.1.1,
scikit-learn 1.9.1 and joblib 1.6.0 with `dependency_lock_sha256` equal to the current
`uv.lock` (97129a1a...). On that stack the committed n = 2,000 cells reproduce bit for bit, which
is what the re-declaration's "no committed cell moves" claim rests on. A newer stack can move
`P_C__n_2000` (lower end 0.910 against 0.90) or the weighted 2,000 cell (0.927 against 0.92),
creating new reds for reasons unrelated to the design (plan risk 3). It also matters for resume:
the resume key holds the Python versions, so a venv rebuilt after a restart with
`uv pip install` can resolve different versions, and the run then refuses its own scratch and
loses the finished checkpoints.

Fix: in Setup and in restart step 1 use `uv sync --frozen --python 3.13 --extra dev --extra docs`
(the docs extra is not needed for the run and can be dropped), then print the five versions and
require them to equal the committed manifest's `generated_with.subject` before starting; if they
differ, stop and report. This is the lock CI uses, so it is not a pin in the sense of the
contributing guide.

### MINOR 1. Several `X4-finite-sample` sites are stale at the declaration commit

The red-cell ledger moved `both_correct__n_2000` to `X39-below-tail-size` and deleted the
`X4-finite-sample` owner from `CLAIMS`, and `red-cells.md` was regenerated, but
`tests/studies/evidence/support_dispositions.py` (line 61, `LIMIT_OWNERS`, and line 713),
`src/cleverly/_support_rows.py` line 2505, `docs/roadmap.md` lines 519 and 556 (the X39 row at 557
still names only the long-horizon row), `docs/technical-reference/evidence.md` line 509 and the
SDR page lines 221 and 313 still name `X4-finite-sample` with the old reading. The tests pass, so
nothing ties these together yet. These are the deferred post-run edits, which is fine, but the
row thread's post-run list should name every site above, and the plan's section 7 should add
`LIMIT_OWNERS` explicitly. Also note that the declared route reuses `X4-finite-sample` for a red
new cell, so if that happens the owner must be re-added to `CLAIMS`, `LIMIT_OWNERS` and the
roadmap rather than kept from the old text.

### MINOR 2. The failure probe of the new fit sets leaves no trace

The declaration commit message and `FAILURE_PROBE` say the 2026-11 probe found zero failures on
streams 0 to 1,999 of the three new fit sets, but no log or output of that probe exists in the
plans repo or `/tmp/claude-0/x4probe/`. Fix: record the command, wall time and printed counts in
the plan (section 6.3) or a probe log beside the planner's scripts, as was done for the pilots.

### MINOR 3. The stream-overlap test is blind within a family

`test_no_two_families_share_a_declared_stream` keys on `(dgp.name, cell.seed)` and checks only
that one family owns each key; both weighted labels are one family, so an accidental shared
stream between `selection_weighted` and `selection_weighted_n2400` would pass. The actual draws
are distinct (0 collisions over all 71,700 fit-set seeds). Fix (optional, cheap): add a test that
the `_seed(family, label, r)` values over every fit set and replicate are pairwise distinct.

### MINOR 4. Say why the green 2,000 cells may be classified reporting after their verdicts

`P_C__n_2000` and the weighted 2,000 positive passed in the first run; the re-declaration now
routes a future Wald-only red on them to the X39 owner rather than to "defect suspect". This is
outcome-blind (the exact law decides it, and the guard fails on any disagreement) and it changes
no verdict, but the study docstring's re-declaration paragraph should say in one sentence that
the classification follows from the exact law alone and would be the same had they been red.

### MINOR 5. Runner brief: polling, lock and stall rules

- The polling loop uses foreground `sleep`, which some harnesses block (this one does). Lead with
  the background `until ! kill -0 <pid>; do sleep 30; done` form and keep the foreground loop as
  the fallback, not the other way round.
- After a cloud restart the host name can change, and `host_lock` then reports the lock as held
  by another host and refuses. The brief says to report rather than delete, which is safe but
  will stall the run. Let the runner remove `<cache>/_lock` when `pgrep -f regenerate.py` finds
  no process, and say that this is the only file in the scratch it may touch.
- Add a stall rule: if the log has not grown for 30 minutes while the process runs, report the
  last 60 lines and `ps` output rather than waiting out the 3 h allowance.
- The time estimate should say that `interval_calibration/mtp` alone is about 3.5 CPU-h, so a
  phase that sits on `mtp` for an hour is expected.

### MINOR 6. Pass-probability simulation for the weighted SE clause resamples a finite pool

`passprob2.py` draws R = 6,000 rows with replacement from 8,000 probe rows, so it treats the
pool's SE ratio (0.985) as the truth and understates its uncertainty. A normal approximation
with the pool's own sampling error (about 0.009) still leaves the 99% lower end above 0.93 with
high probability, so the conclusion holds; record the approximation in the design test (MAJOR 1
fix) instead of the 200-study simulation.

## Required before the run

1. MAJOR 1: settle R by a stated rule and compute the pass probabilities in the design test.
2. MAJOR 2: `uv sync --frozen` in the brief, with a version check against the manifest.
3. Make a new declaration commit and update the brief's SHA (every occurrence).

## Test results

- Design, below-tail-size reading, red-cell ledger, study provenance, support dispositions: 282
  passed. `test_long_horizon_design.py -k reporting`: 1 passed.
- `test_method_evidence.py -k sdr`: 7 failed, 196 passed, 10 skipped. All seven are
  `longitudinal-sdr` and all come from the cells the run has not yet written: five raise
  `IndexError` when they look up a 4,800 or 2,400 row in the committed summary (for example
  `sequential_double_robustness_verdicts` indexing `summary.index[...][0]`), one is the
  declared-versus-published cell set (it names exactly the two SDR 4,800 cells and the three
  weighted 2,400 cells), and one is the rendered properties table, which differs only because the
  required text of the 2,000 exact-ratio cells now says the coverage clause reports. The
  regeneration plus `python -m tests.studies.evidence.document --slug longitudinal-sdr` clears
  all seven; the row thread must run the document step after the run (the runner may not).
