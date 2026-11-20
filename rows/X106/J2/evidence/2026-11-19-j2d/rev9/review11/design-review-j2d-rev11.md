# X106 J2d design review, fourth pass: the memory guard (plan rev 11)

Stage: plan review before implementation (independent reviewer, 2026-11-19). Reviewed: "Rev 11: J2d
after the third design review" (`comparison-plan.md:1761-1932`) on top of rev 10 (`:1489-1760`);
the third review (`design-review-j2d-rev10.md`, 10 findings); X106 `plan.md` 2.1 and 3.10; the
rev 11 evidence in `evidence/2026-11-19-j2d/rev9/` (`coldworkers.py`, `coldworkers.jsonl`,
`coldterm.py`, `coldterm.out`, `worker-share.json`, `rev11.jsonl`, `fit.out`, `packet10.out`,
`constants.json`, `witness11.jsonl`, `alloc.out`, `hwcheck.out`, `runs.sh`, `git log`); the
candidate `claude/x106-part-j2d` at `e09499d` (`/tmp/claude-0/wt_j2d`) and joblib 1.6.0's loky
executor in the review venv. A READY here permits implementation. It accepts no memory claim.

## Verdict: READY WITH CHANGES

Counts: **major 1, should 2, minor 3.**

Rev 11 resolves most of the third review. The `hazard_paths` R 4 × J 2 cells are fitted and the
family reads 1.35 or more. The footprint is now cold, the parent counts at least its traced peak,
and both helper processes are counted. The width is the widest node's. The predicate is written
on `FitCounts` fields, the guard owns its message, and the declarations precede the runs. One
defect remains in the new worker term, and it is an under-count inside the stated range. The term
counts `min(j, F)` worker baselines, but loky starts all `j` workers on the first submit, whatever
the number of tasks. At F 2 and `n_jobs=4` the prediction covers 0.80 to 0.82 of the cold
footprint in three families (finding 1). The fix is one conservative change to the formula. It
raises every prediction and leaves every existing row valid, so it needs no refit and no new
design pass. The conditions are: apply findings 1 to 3 to the plan before code, and declare and
run the confirming cold rows of finding 1 with the implementation. Findings 4 to 6 can be made
during implementation.

## How the checks were made

Probes used the evidence modules unchanged (`cases.build`, `constants.json` loaded into
`_memory_guard.CONSTANTS`, `MARGIN = 1.35`), on the candidate (`PYTHONPATH=/tmp/claude-0/wt_j2d/src`)
with threads at 1. Scripts and outputs are in `/tmp/claude-0/scratch/review11/`:

- `cold.py`, a copy of `coldworkers.py`'s child mode that also records the guard's `FitCounts` and
  model draw. One fresh process per case, n and `n_jobs`, with the executor cold (`run.sh`,
  `run2.sh`, `cold.jsonl`). `pred.py` evaluates rev 11's worker term with `worker-share.json`, its
  interpolation and extension rule, on both the model draw and the one-worker traced peak
  (`cold-pred.out`).
- `review10/probe.py` on joint corners at 5k (`corners5k.out`).
- `packet10.py` rerun on the rev 11 constants (`packet10-rerun.out`).

The probes took about 18 minutes of machine time. No grid was rerun.

| cold probe (rev 11 worker term) | in range? | workers started | adjusted footprint | predicted / footprint |
| --- | --- | ---: | ---: | ---: |
| SDR T 8, R 2, **F 7**, 20k, j 2 | yes (interpolated) | 2 | 952 MiB | 1.44 |
| same, j 4 | yes | 4 | 1,646 MiB | 1.44 |
| SDR T 8, R 2, **F 7**, **5k**, j 2 | yes | 2 | 692 MiB | **1.30** |
| same, j 4 | yes | 4 | 1,214 MiB | 1.35 |
| LTMLE survival T 8, R 2, **F 3, J 2**, 20k, j 2 (least squares) | yes | 2 | 659 MiB | 1.84 |
| same, j 4 (j > F) | yes | 4 | 1,089 MiB | 1.48 |
| hazard paths T 8, R 2, **F 2**, 5k, **j 4** | yes | **4** | 964 MiB | **0.82** |
| LTMLE end of study T 4, R 2, **F 2**, 5k, **j 4** | yes | **4** | 939 MiB | **0.80** |
| hazard one node T 4, R 2, **F 2**, 5k, **j 4** | yes | **4** | 934 MiB | **0.81** |

The GLM refused the LTMLE survival J 2 cell as singular at 20k in every process, so it was rerun
with the least-squares outcome, as `refit.py` does.

| joint corner at one worker (5k) | in range? | traced peak | predicted / peak |
| --- | --- | ---: | ---: |
| hazard one node T 8, R 2, J 2, F 10, width 127 | yes | 41.5 MiB | 2.42 |
| hazard paths T 8, R 4, J 2, F 10, width 108 | yes | 88.6 MiB | 1.84 |
| IPSI survival T 8, R 4, J 2, F 10 | yes | 239.5 MiB | 1.39 |
| LTMLE survival T 8, R 4, J 2, F 3, width 135 (least squares) | yes | 78.9 MiB | 1.84 |

A hazard backward T 8, J 2, F 10 corner did not finish in 12 minutes and was stopped.

## Findings

1. **major: the term counts `min(j, F)` worker baselines, but loky starts `j` workers. When
   `j > F` the prediction falls below the cold footprint inside the stated range.**
   Evidence: rev 11's term is `min(j, F) · (w(F) · draw + WORKER) + HELPER` (`:1797`). The
   third review proposed the `min(j, F) · baseline` form itself, so this finding corrects that
   review as well. `map_parallel` (`utils/parallel.py:160`) builds `Parallel(n_jobs=jobs)` whenever
   there are two or more tasks. On the first submit, loky's `_adjust_process_count`
   (`joblib/externals/loky/process_executor.py:1228`) starts processes until there are
   `max_workers` of them, whatever the number of tasks. The evidence shows this already: every
   F 3, j 4 row in `coldworkers.jsonl` leaves four idle workers, not three (SDR 20k: 218, 219,
   229, 275 MiB). My F 2, j 4 probes at 5k leave four idle workers of 215 to 219 MiB each. In
   those probes the term counts two, and the prediction covers 0.82 (hazard paths), 0.80 (LTMLE
   end of study) and 0.81 (hazard one node) of the adjusted footprint. All three shapes are inside
   the predicate (`folds ≤ 10`, with no bound on j). The missing amount is `(j − F) × ~220 MiB`.
   It does not depend on n and grows with j. With `n_jobs=-1` on a 32-core machine at F 10, the
   term counts 10 baselines while 32 workers start, about 4.7 GiB uncounted. The F 3 points of
   `w` for SDR and IPSI (1.15 and 1.31) absorb one extra worker's baseline. That explains why
   they exceed the F 5 points (0.85 and 0.85), and why `w` is not monotone in F
   (`worker-share.json`). The same holds for the parallel bootstrap: `min(j, B) · (… + WORKER)`
   counts B baselines when `j > B`, and no cold row has `j > B`. The refusal example in rev 11
   (3 folds, `n_jobs 4`) is itself a `j > F` shape.
   Required: count `j` baselines whenever the parallel path runs. Write
   `workers = (m(F) − 1) · draw + min(j, F) · w(F) · draw + j · WORKER + HELPER` (j > 1, F > 1).
   Write `bootstrap = min(j, B) · (draw + panel) + j · WORKER + HELPER` (j > 1, B > 1). This
   raises every prediction, so every existing row stays covered. Keep the current `w` values
   rather than refitting them; refitting would lower `w` at F 3. Say in the worker section why the
   count is `j`. Declare cold rows with `j > F` and `j > B` (F 2 and F 3 at j 4, 5k, one light
   and one heavy family; B 2 at j 4) and run them with the implementation. Make the `j > F`
   witness assert `j` baselines, and add a mutation (baselines counted as `min(j, F)`) that it
   must catch.

2. **should: the cold evidence covers n 20k and 100k and j ≤ 4, but the predicate claims n from
   5k and puts no bound on j.**
   Evidence: (a) `coldworkers.py` runs n 20,000 and 100,000 only. The plan's statement "the
   lowest is 1.35 … 1.35 is the margin over RSS" (`:1823-1826`) holds there. At 5k the fixed
   per-worker memory is a larger share of a draw, and my interpolated SDR F 7, j 2 probe reads
   1.30 (worker idle RSS 270 MiB against `WORKER = 240`). That is still above 1, so it is not an
   under-count. But the plan's margin claim does not hold at the bottom of the stated n range.
   (b) The plan says the term was "not measured above j 4" (`:1828-1832`), but the predicate
   has no `jobs` field (`:1835-1851`). A fit at `n_jobs=16` gets no extrapolation clause, even
   though finding 1 shows the largest error grows with j.
   Required: add 5k cold rows (SDR and IPSI at F 3 and 10, and one light family at F 10). Either
   restate the lowest ratio over 5k to 100k, or bound the margin claim to 20k and up. Add
   `jobs ≤ 4` to every family's row of the predicate, so that larger j gets the clause, and add a
   `jobs` case to the predicate witness.

3. **should: the in-range predicate is not yet a function of `FitCounts` alone, and it still
   treats each row as a product of axes that were fitted one at a time.**
   Evidence: (a) Fields with no bound: `repeats` and `bootstrap` (checked only at 2 and 3 in the
   `extra` rows at T 4, R 2, F 3, and at B 4 cold), `msm` (fitted only at F ≤ 3, width 2 to 10 in
   the `msm` family), and `jobs` (finding 2). (b) The extension rows give a base for some fields
   only. For example, "ipsi | T ≤ 12 | plans ≤ 4" (`:1863`) leaves causes, folds and width at the
   family bounds. That puts IPSI at T 12, J 2, F 10 and width 143 in range, although IPSI T 12 was
   checked only at J 1 and P 2. A missing cause count at T 12 is the corner the third review
   found failing for `hazard_paths`. The sentence "Each is in range only with the base on the
   other fields" (`:1853-1854`) does not say what the base is for fields the row leaves out. (c)
   "Every family except ltmle and sdr requires `levels = 2`" (`:1850`) reads as if ltmle and sdr
   allowed any level count in their base row, which contradicts the `levels ≤ 6 | T ≤ 4,
   plans ≤ 2` extension. (d) "end of study only" (`:1859`) is not a field. It is `horizons ==
   (n_times,)`. (e) The third review's finding 1 also required, for each row, a statement of which
   pairs of axes were fitted jointly. Rev 11 does not give it. The box still includes pairs
   fitted only at the base of the other axis: F 10 only at R 2, J 1, P 2 (`f10`); widths above 17
   only at F 3, J 1 (`wide`); J 2 only at R ≤ 2, F 3, P 2 (`extra`); policy paths only at R 2,
   T ≤ 8. My four such corners held (1.39 to 2.42, table above), and so did the third review's
   six. So I found no failure, only a claim stated more broadly than it was measured. IPSI
   R 4 × J 2 × F 10 at 1.39 and SDR and IPSI R 4 × J 2 at 1.35 (third review) are the closest.
   Required: give the extension base as "every unlisted field at the base row's value" (T 8,
   plans 2, causes 1, folds 3, P 2, `levels 2`, uncensored), or list it field by field. Write the
   base row's `levels = 2` for every family, with ltmle and sdr allowed more only by the extension.
   Write "end of study" as `horizons == (n_times,)`. Add `repeats ≤ 2`, `bootstrap ≤ 4`, `msm`
   with `folds ≤ 3`, and `jobs ≤ 4`. Add one sentence per row naming the axes fitted jointly, and
   say that the other pairs rest on the probed corners (both reviews' tables). Alternatively,
   make those corners points of the extension table.

4. **minor: the witness list does not yet exercise the predicate's edges or every worker
   constant.**
   The predicate witness checks one fit per out-of-range kind and one in-range fit (`:1884-1886`).
   It has no in-range extension point, so a predicate that ignored the extension table would
   still pass. It also has no edge of an extension's base. Add one: ltmle T 12 at plans 2,
   folds 3, causes 1 in range, and the same at plans 3 out. Add `jobs > 4` once finding 2 adds it.
   On the worker term, add a `HELPER` drop beside the `WORKER` drop, and the finding 1 mutation.
   The arithmetic witnesses compare against "the formula written out in the test" (`:1881`). That
   is right for this term, which has no traced witness, but the test's formula must be the
   corrected one.

5. **minor: numbers the evidence carries differently.**
   - "1.51 to 2.13 at 100k for SDR and IPSI" (`:1822`): the 100k rows in `coldterm.out` read
     1.64 to 2.13.
   - "For the other families at F 10 it is 1.40 to 1.64" (`:1822-1823`): they read 1.45 to 1.77
     (`sdr_mtp` 20k j 4 is 1.77; `mtp` 100k j 2 is 1.75; `hz_separable` 20k j 2 is 1.45).
   - "Twelve fitted cells were added (one refused …)" (`:1784`): twelve were declared and eleven
     fitted (`rev11.jsonl`). The `hazard_paths` counts in `fit.out` rise by 5 at 5k and 6 at 20k.
   - `coldterm.py` uses the one-worker traced peak as `draw`, not the guard's model draw. On
     fitted shapes the model draw is the larger, so the ratios are conservative there. The plan
     should still say what was divided by what. My `pred.py` gives both, and they differ by at
     most 0.07.
   - `packet10.py`'s `FILES` omits `rev11.jsonl`, so its range tables do not see the rev 11 cells.
     They do not change: I reran it on the rev 11 constants, and `packet10.out` is byte-identical.
   Required: correct the three lines, add the sentence on `draw`, and add `rev11` to `FILES`.

6. **minor: the warm over-count needs a size.**
   "Where workers are already warm … the constants over-count. That is the conservative
   direction" (`:1803-1805`). That is right for safety. But under Mode G ("refuse only what could
   not fit"), a second parallel call in the same session is now over-counted by about
   `1.35 · (j · 240 + 64)` MiB, n-free: 1.4 GiB at j 4 and 10 GiB at j 32 with finding 1's fix.
   The refusal's "by more with n_jobs > 1" covers this, but the technical reference should give
   the size. Required: one sentence in the reference and the docstring saying the worker
   constants assume cold workers, and that on a repeated call they can over-count by about
   `j × 324 MiB`.

## The third review's findings

| # | status |
| --- | --- |
| 1 paths R 4 × J 2 | **mostly resolved.** Eleven cells fitted (`rev11.jsonl`). The `hazard_paths` minimum is 1.35 at 5k and 20k (`fit.out`), the T 12 × J 2 × F 10 corner reads 1.37, and footnote (f) is gone. R 8 (1.22) stays out. The requirement to state which pairs of axes were fitted jointly is not done (finding 3e). |
| 2 cold workers | **resolved in method, wrong in one count.** Fresh process per row, cold executor, the parent at least its traced peak, a baseline and a helper constant, and a 20k re-evaluation. The `min(j, F)` count of baselines is finding 1. 5k is not covered (finding 2). |
| 3 Markov width | **resolved.** `fit_counts` takes the widest node (`f4d3a8b`), n-free. `alloc.out` gives 1.1 KiB and 0.20 to 0.36 ms at 100k. The witness is specified with the 26 against 6 panel. |
| 4 in-range predicate | **partly.** `censored`, `markov` and `levels` are in `FitCounts` (`e09499d`), and the predicate is on named fields with an extension table and a witness. Missing bounds, an ambiguous base and the `levels` sentence are finding 3. |
| 5 worker witness | **resolved in form.** Fixed-count witnesses over F 3 to 30, j 1, F 1, j > F, bootstrap order and the remedy gate, plus mutations. The `j > F` witness must assert `j` baselines (findings 1 and 4). |
| 6 one n, flat above F 10 | **mostly resolved.** `m` and `w` are the larger of the 20k cold and 100k warm figures. SDR and IPSI are measured at F 20 with a slope extension. The other families are measured at F 10, and the F 3-only families are gone. Above F 10 the clause fires. 5k is finding 2. |
| 7 refusal mechanism | **resolved.** A guard-local message using only `available_memory` and `check_max_memory_bytes`. `check_memory_budget` and the B2, C1 and D3 tests are untouched. The example is consistent: T 12 with R 4 is outside the ltmle T 12 extension (plans ≤ 2). |
| 8 numbers | **resolved, with new residues.** The bootstrap range is 1.64 to 1.97, the controls read 0.70 and 0.31 (`witness11.jsonl`), and the dropped `sdr_width` (0.81) and `sep2_RSJ` (0.72) are reported. The separable cells are 1.46 and 1.74, `hwcheck.out` gives 2,964 calls (1766 + 33 + 628 + 154 + 208 + 165 + 10) and 254 passed, and the dropped separable records are stated. New residues are finding 5. |
| 9 separable space | **resolved.** "For a binary treatment" is stated, and `plans` 2 to 4 and `levels = 2` are in the predicate. |
| 10 wording | **resolved.** The shared-pages sentence now has the right direction, and the term's form is declared as chosen after the data. |

## Checked, not findings

- **Declarations.** The rev 11 runs (`rev11` grid at 5k and 20k, `coldworkers.py`, the refit and
  packet commands) were declared in `c5a016c3` (16:33), with `coldworkers.py` committed there.
  The results, `coldterm.py` and the plan followed in `65950452` (17:04). File times
  (`rev11.jsonl` 16:46, `coldworkers.jsonl` 16:59) fall between them. `coldterm.py`, the rule
  that chooses `w`, `m`, `WORKER` and `HELPER`, was written after the data, and rev 11 says so
  (`:1772-1775`).
- **The refit moved only `hazard_paths`.** I compared `constants-rev10.json` with
  `constants.json`. Only `hazard_paths` changed (`RT` 20.6 to 13.6, `RTJ` 18.5 to 25.3, `TJ` to
  0, `c0` 201 to 216 kB). Every other `fit.out` family table matches rev 10, and the `hazard_paths`
  R 8 check is unchanged at 1.22. `witness11.jsonl` on the new constants gives the same control
  ratios as `witness10.jsonl`, including `paths_RT` at 1.35 and 0.15.
- **`worker-share.json` against `coldterm.py`.** The table in the plan matches the file. The
  interpolation and extension in `coldterm.py`'s `wm` match the plan's rule: linear between
  points, the last segment's slope above F 20, never below the largest measured value. For IPSI
  the slope from F 10 to 20 is negative, so above F 20 `w` stays at 1.39. Interpolation between
  F 10 and 20 does fall, but that is above F 10, where the clause fires. My F 7 probes sit
  between measured points and read 1.44 at 20k.
- **`WORKER` and `HELPER`.** The idle helpers read 14 to 15 and 39 MiB in every row. The idle
  workers after light fits read 213 to 238 MiB, as stated. After heavier fits they read up to
  962 MiB (SDR 100k F 10), which `w` absorbs. At the peak, light fits at j 4 hold
  (929 − 53) / 4 ≈ 219 MiB per worker, which is essentially the baseline.
- **Finding 1's fix against the evidence.** With `j · WORKER`, the F 2, j 4 probes read 1.49 to
  1.50, and no `coldterm.out` row decreases. The fix needs no refit to be safe.
- **Sampling.** The footprint is polled every 20 ms, which can miss a short child spike, for
  example while a result is pickled. That does not change any conclusion here: the light rows sit
  at the baseline, and the heavy rows have seconds-long fold tasks.
- **Placement and n-free counting.** `fit_counts` calls `history_width` once per node and reads
  no array. `panel_bytes` sums `nbytes`. The guard still runs after the follower preflights,
  which earlier reviews accepted.
- **`plans` on path fits.** Policy path fits record `plans` 3 (R 2 plus the coin) and `paths` 4
  to 18 (`g5`/`g20`), within `plans ≤ 4` and `paths ≤ 18`. Old separable records labeled
  `hazard_one_node` are remapped by `fit.py`, so the one-node bound `plans ≤ 2` is consistent with
  the fitted one-node cells (R 1 and 2 only).
- **The `levels` field.** It is 2 on continuous and mixed panels and the largest node level count
  otherwise (`e09499d`). That is consistent with the predicate's use, apart from finding 3c.
