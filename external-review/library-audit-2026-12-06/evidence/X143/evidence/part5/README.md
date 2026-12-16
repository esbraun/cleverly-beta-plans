# X143 part 5 evidence: cells C11 and C12

The cells are fixed in `plan-part3.md` section 7, "Part 5 cells (C11, C12), fixed now". The run
uses cleverly-tmle `origin/main` 3ca2c22a in a clean detached worktree, the harness `point` law
and L0 learners, with default threads (4 cores). The probe is `p5_gate.py` and `p5_law.py`.

## Part 5 note (written before the run)

The plan's calls need these declarations on current main. Each is a user choice or a required
argument, and none changes what a cell measures.

- **The calls.** `refute` is reached through `result.diagnostics.refute(...)`, the public
  facade. A policy fit's refute call names its estimand, the fit's one `ate_policy` key,
  `ate_policy[one vs half]`. This is the contrast of the two shifts and the key the plan names.
- **C11.** The fit's outcome learner (L0) is a classifier, so a continuous control needs
  `negative_control_learner=`, which is `l0("regression")`. W is `0.5 x001 - 0.3 x003 + N(0, 1)`
  (seed 7).
- **C12 fit.** The C12 fit is a continuous dose with `ModifiedTreatmentPolicyEffect` of
  `Shift(0.5)` and `Shift(1.0)`, both `cap=None`, with L0 classifiers on the classifier ratio
  route. The design declares the band `Support(m(x) - 6, m(x) + 6)` around the law's dose mean
  (`p5_law.py`), so the placebo takes the band-rank draw the plan names.
- **C12a.** The outcome is binary, so both generated outcomes declare a Bernoulli process. The
  dummy declares `BernoulliAdjustmentOutcome(effect=0, adjustment_scale=0)`, and the simulated
  outcome declares the default `BernoulliAdjustmentOutcome()`. The default budget is 400 draws per
  generated-outcome test, which makes 800 refits, an opt-in cost of about 800 fits per call. The
  cell runs `n_replicates=20`, as the placebo's default does. The per-refit line and the memory
  lines do not depend on the count, and the plan's sites run per draw.
- **C12c.** `simulated_confounding` has no default grid on main, so the cell declares the user
  guide's shift-surface grid, `treatment=(-0.25, 0, 0.25)` and `outcome=(0, 0.25, 0.5)`, which
  gives 8 refits.
- **The counting probe** (2,000-row fits, `count.out`) reaches every named site except the two
  vector builders of the placebo band, `PointBands._prepare_vector` and `_draw_vector`
  (`_band_placebo.py:438`, `535`; 455 and 540 at 5535a74b). A scalar dose never reaches them.
  They get their own call, **C12d**: `refute(tests=("placebo",))` on a point vector treatment, a
  binary flag `F` (the law's binary treatment) and a dose `D = m(x) + 0.5 F + e`, with `e`
  standard normal clipped at +-4. Its policies are `JointPolicy` shifts of `D` by 0.5 and 1.0,
  and `D` declares the same band. (Amended before the timed run: the probe's unclipped `e` put
  one row of the 30k fit past the band under the 1.0 shift, which the library refuses as
  unidentified. The clip keeps `D + 1` inside the band; `count.out` repeats C12d on the
  clipped law.) The per-refit line and the memory lines judge it, as they judge C12b.
- **The judged quantities.** Refits are counted and timed inside `TMLE.refit`. The per-refit cost
  is the call's wall time over its refits, which counts the per-draw work outside the refit, C12's
  concern. C11 judges its one control refit by the per-refit line. The rest of the call (its wall
  time less the refit) is the checks, judged by the diagnostic line.
- **Measurement.** Timing processes make one cold call and 3 warm calls, and the verdict reads
  the warm median. Each memory process makes a warm-up call on the 2,000-row fit of its kind and
  then one measured call. The memory readings are the psutil peak above the pre-call RSS, the
  input, and `VmHWM`. A design is the harness's `design_bytes` (n x (encoded width + 1) x 8).
  The fit's time is the warm median of one cold fit and 3 warm fits.

## Amendment to the C12 memory rule (2026-12-16, after C12c missed)

This is an amendment to the rule. It is not a re-reading of the plan, and it was made after
C12c's total ladder missed (14.21 GB at 1M against 8 GB). That cell charged the analysis for the
fit's own working set: a plain fit of the same law, with no X143 call, reaches the same 14.2 GB
ladder (`diag_fitmem.out`). The ruling is `external-review/library-audit-2026-12-06/evidence/X143/plan-part5-memory-ruling.md`. The amendment
is written and committed before C12a, C12b and C12d are judged.

- **The increment.** The memory line of a refitting C12 cell is judged on the increment: the
  call's peak above the pre-call RSS, less one refit's peak. The refit's peak is a plain fit of
  the same law above its frame at the same size, in its own process (`diag_fitmem.py`).
- **Its lines.** The increment must stay within 8 designs and 3 GB at R0, and its 30k-100k
  ladder must stay within 8 GB at 1M.
- **The total.** The total peak is still reported and still held to 8 designs and 3 GB at R0.
  The total ladder is reported and not judged for X143. The fit's ladder stays open under X142
  (TRACKER fix table), as C13 stays open under X179-F1, so X143 does not report C12 as passing the
  original criterion outright.
- **No accumulation.** An increment measured against one refit hides a leak only if each
  refit's memory is freed. Each C12 cell therefore also records RSS sampled against a refit
  counter. A cell fails if the peak grows with the refit count by more than 0.5 design (the
  peak over the last third of the refits against the first third). C12a, with its 20 Bernoulli
  replicates and both tests (40 refits), is the main case.

## Run notes

- **Fits** (`fits.out`, `fits_vec.out`; `gate5.sh fits`). Fit warm medians at 100k: ate 7.16 s,
  mtp 25.77 s, vec 25.36 s; at 30k: 1.67, 5.45, 5.44 s. A design is 284.8 MB at 100k and
  85.4 MB at 30k. The first vec fits in `fits.out` were refused (the band, see the C12d note) and
  were redrawn on the clipped law in `fits_vec.out`.
- **Fresh fit per call.** The first C11 run (`c11_cached.out`) reused one result object for the
  repeats, and the result's assessment cache answered the warm calls without the control refit
  (0 refits, 2 s). It is superseded. Every call now runs on a fresh load of the pickle.
- **Judging** (`judge5.py <cell>.out`). Memory is the larger of the psutil peak and `VmHWM` above
  the pre-call RSS, the maximum over a size's timing and memory processes. `VmHWM` is the larger
  in every run so far: the 0.05 s sampler misses a short spike. The ladder is the straight line
  through the 30k and 100k maxima, extrapolated to 1M rows.

## Cells

Verdicts at R0 (100k x 100); the ladder uses 30k x 100. Times are warm medians of three calls.

| cell | call | fit | refits | judged time | line | memory at 100k | ladder at 1M | verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| C11 | negative_control_outcome, pre-treatment (ate) | 7.16 s | 1 | refit 6.76 s (0.95x); checks 3.98 s | refit <= 9.30 s; checks <= 60 s | 738 MB, 2.59 designs | 7.36 GB | PASS |
| C12c (first run, `c12c_first.out`) | simulated_confounding on `ate_policy[one vs half]` (mtp) | 25.77 s | 8 | 25.26 s per refit (0.98x) | <= 33.50 s | total 1452 MB, 5.10 designs | total **14.21 GB** | **MISS** under the original rule (total ladder) |

The first run stopped at C12c's miss. C12c is recorded as measured, a total-ladder miss under
the original rule. Under the amendment, its increment is 46 MB at 100k (0.16 design) and 47 MB at
30k, against a plain fit's 1406 and 413 MB (`diag_fitmem3.out`, three processes each, all within
5 MB). The increment ladder is 0.03 GB at 1M: PASS under the amendment, with no-accumulation
not recorded in that run. C12c is rerun with the refit record (`c12c.out`).

**C12c diagnosis** (`diag_fitmem.out`, `diag_fitmem.py`). Time and the R0 memory lines pass. The
ladder misses: 460 MB at 30k and 1452 MB at 100k, 14.2 MB per 1,000 rows, so 14.2 GB at 1M
against 8 GB. The memory is the MTP fit's own working set, not the call's. A plain fit of the
same law peaks at 1406 MB above its frame at 100k (4.94 designs) and 413 MB at 30k (4.84). Its
own ladder reaches 14.2 GB at 1M too. The call adds 46 MB at 100k (3%) over one refit, and the
refits do not accumulate: the peak is one refit's, at 5.1 designs at both sizes. So the miss sits in
the point MTP fit (the classifier ratio route at n x 100), not in `_validated_parameter` or
`_validate_continuous_policy_state`, and every C12 cell refits that fit. C12a, C12b and C12d would
read the same ladder unless their own work adds more.

## C12 cells under the amendment

`judge5.py <cell>.out diag_fitmem3.out`. R0 is 100k x 100; the ladders run through 30k and 100k.
The refit peak is the median plain fit of the same law and size (`diag_fitmem3.out`): mtp 1406 MB
at 100k and 413 MB at 30k, vec 1228 and 362 MB. Growth is the no-accumulation check (each refit's
own VmHWM, the last third of the refits against the first), the largest over every call of the
cell; the line is 0.5 design (142 MB at 100k, 43 MB at 30k). The time line is 1.3x the fit per
refit. The total ladder is reported, not judged.

| cell | fit | refits | per refit (x fit) | total at R0 | total ladder | increment 100k / 30k | increment ladder | growth | original rule | amended rule |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| C12b placebo (mtp) | 25.77 s | 20 | 25.62 s (0.99x) | 1435 MB, 5.04 designs | 14.16 GB | 29 / 32 MB | about 0 (-0.01 GB) | 0 MB | MISS (total ladder) | **PASS** |
| C12d placebo (vec) | 25.36 s | 20 | 25.62 s (1.01x) | 1255 MB, 4.41 designs | 12.38 GB | 27 / 28 MB | 0.01 GB | 3 MB | MISS (total ladder) | **PASS** |
| C12a dummy + simulated outcome, 20 replicates each (mtp) | 25.77 s | 40 | 25.97 s (1.01x) | 1445 MB, 5.07 designs | 14.25 GB | 39 / 36 MB | 0.08 GB | 0 MB (40 refits flat, e.g. 1442 then 1444 MB x 39) | MISS (total ladder) | **PASS** |
| C12c simulated_confounding (mtp), rerun with the refit record | 25.77 s | 8 | 27.22 s (1.06x) | 1452 MB, 5.10 designs | 14.22 GB | 46 / 46 MB | 0.05 GB | 15 MB at 30k, 1 MB at 100k | MISS (total ladder) | **PASS** |
| C11 (not a refitting C12 cell; original rule) | 7.16 s | 1 | refit 6.76 s (0.95x), checks 3.98 s | 738 MB, 2.59 designs | 7.36 GB | - | - | - | **PASS** | - |

Every C12 cell passes under the amended rule. Under the original rule each misses the total
ladder (12.4 to 14.25 GB at 1M) by the fit's own working set, which stays open under X142
(TRACKER fix table 9y). X143 does not report C12 as passing the original criterion outright.
The C12c rerun reads 1.06x per refit against the first run's 0.98x; the per-refit VmHWM reset
(two `clear_refs` per refit on a 1.4 GB process) may account for part of it; it was not measured apart.
