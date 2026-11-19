# Design review: J2d rev 11c (density bins above the fitted range)

Reviewer: Opus, read-only, 2026-11-19. Scope: "## Rev 11c" and its two amendments, the rev 11c
evidence in `evidence/2026-11-19-j2d/rev9/`, the acceptance probe in
`evidence/2026-11-20-j2d-accept/`, and the guard in the J2d worktree (uncommitted regeneration seen,
not touched).

**Verdict: READY WITH CHANGES.** 1 major, 4 should, 4 minor. Finding 1 must be resolved, and its
cells declared and run, before the constants are frozen. Findings 2 to 5 enter the plan or the
technical reference with the implementation.

## Provenance

- The base runs were declared in `e5376ff5` (18:51) before they ran: `grid.py` family `bins`,
  `cases.py` P 1, `coldworkers.py` CASES_C, `rss.py` rev11c. Records are dated `bins.jsonl` 19:53,
  `rss11c.jsonl` 20:53, `coldworkers-c.jsonl` 21:08 and `bins-5k.jsonl` 21:37.
- First amendment `8781f568` (20:53) came after the first 151 rows and before the refit. That is
  sound.
- Second amendment `6ab3870d` (21:38:54) committed the `fit.py` change, `fit11c-sum.out` and the
  plan text together. `fit.out` and `constants.json` followed in `bfc93a64` 48 s later. The plan's
  own table ("a probe of both objectives on the same cells") shows that the relative fit had already
  run and passed k when the objective was declared. So the objective was chosen after seeing its
  result (finding 2).
- The other seven families are unchanged byte for byte (`diff constants-rev11b.json
  constants.json`). Every rev 11b extension box is unchanged (the `extbox.out` diff touches only the
  two fitted lines).

## Probes run for this review (scratch only, not committed)

These probes use the same LP as `fit.py`, the guard's `TERMS` and the fitted rows of all 13 grids:

- **Group hold-out** (refit without the group, predict it). n 2,000: min 1.35. B 320: 1.38.
  B ≥ 160: 1.38. `bins-5k`: 1.34. F 5 with B ≥ 40: 1.61 (`ltmle_continuous`) and 1.27
  (`sdr_continuous`, the F 5 B 40 shape again). None reads below 1. The bins axis generalises.
- **Leave-shape-out** (drop both n of a shape), every family. Interior worst cases:
  - `hazard_backward` J 2, T 8: 1.19;
  - `hazard_separable` rev10 R 2, F 1: 1.22;
  - `sdr_continuous` F 5, B 40: 1.23;
  - `ltmle` T 8, R 4, w 17: 1.29.

  Edge shapes (the widest `wide` cells) go lower, down to 0.93 for paths, but that is
  extrapolation and does not bear on the in-box question. No interior shape reads below 1.
- **Scaling.** At high B the peak is about 8 · n_train · B² bytes, one transient:
  - n 5k over n 2k is 2.50 exactly at B 320 (4000.8 / 1600.4 MiB);
  - T 4 over T 2 is +2%;
  - F 5 over F 1 is 0.81, the training fraction.

  The fitted `BB` ≈ 1.02 to 1.03 is that array.

## Findings

1. **major: the n lower bound 2,000 is not supported at low B. A held-out in-range cell reads
   1.26.** The refit moves the continuous n bound from 5,000 to 2,000 for every shape. But all 80
   n 2,000 cells have B ≥ 40, T ≤ 4 and F ∈ {1, 5}. The acceptance probe's `bins.out` has the one
   n 2,000 low-B cell (`mtp`, T 2, R 4, F 1, B 20, w 5, 11.8 MiB traced). It read 1.27 under
   rev 11b and reads **1.26 under the rev 11c constants**, and the cell is now inside the fitted
   box. The amendment's own reason for refitting was that an in-range cell above 1 but below 1.32
   means "the fitted range is not honoured" (`sdr_mtp` F 5 B 40). The same test fails here.
   The cause is the relative objective, which cut `c0` from 346 KB to 49 KB (`ltmle_continuous`)
   and from 551 KB to 147 KB (`sdr_continuous`). The bytes involved are trivial, about 1 MiB, but
   the claim the technical reference will carry is false. Fix (cheap, seconds per cell): declare
   and run n 2,000 cells at B 5 and 20, for T 2, 4 and 8, R 1 and 4, F 1, 3 and 10, and fit them.
   Alternatively keep n ≥ 5,000 in the fitted bounds and admit n 2,000 through an extension box
   with B ≥ 40, F ≤ 5 and T ≤ 4. That needs the lower-bound box form that the first amendment
   dropped. Either way, the bins.out B 20 cells become rows that the floor check reads
   (finding 3).

2. **should: declare the objective choice as made after data, and record its cost.** The constraint
   is unchanged, so on fitted cells the safety claim (prediction ≥ peak, then × 1.35) holds under
   any objective. The forking path changes only two things: the over-prediction (k, which this
   choice was picked to pass) and the behaviour off the fitted cells. The second is not neutral.
   The same held-out B 20 cell reads 1.39 under the sum objective and 1.26 under the relative one
   (`sdr_mtp`: 2.37 and 1.61). Add the sentence rev 11 used for `w` and `m`: "chosen after
   seeing both fits." Report both objectives' readings on every checked continuous cell. Keep the
   per-family objective; do not switch the other seven families now. A uniform relative objective
   would re-open their evidence with no failing check to motivate it. Record it as a
   recalibration follow-up, and state the per-family rule in `fit.py`'s docstring, which still
   says "minimising the sum of predictions", and in the technical reference.

3. **should: make the in-range floor a mechanical check.** After the refit no non-default checked
   cell of the continuous families remains in `fit.out` (only the two `gap` rows, 0.94, which use
   the default library). So the k and floor figures for these families are in-sample by
   construction. The hold-out probes above are the only out-of-sample evidence, and they are
   reassuring. `extbox.py`, or a fast test over its output, should fail when any non-default
   checked cell inside a family's fitted bounds or inside one of its boxes reads below 1.32. Feed
   it the acceptance probe's traced cells too (`bins.out`). This replaces the dropped rev 11c rule
   ("a box stands only if no excluded cell lies inside it") with one that also covers the fitted
   box, and it would have caught finding 1.

4. **should: record unfitted interior interactions as a limitation. They do not block.** The
   `sdr_mtp` F 5 B 40 reading is not unique to the continuous families. Leave-shape-out puts
   interior shapes of `hazard_backward`, `hazard_separable` and `ltmle` at 1.19 to 1.29, never
   below 1. The fitted grids pair only some fields jointly (rev 11b "Joint pairs fitted"). F
   takes the values 1, 3 and 10 outside the continuous families. Width is varied only at F 3. So a
   field value between grid points can sit about 10 to 15% under the 1.35 target. The safety claim
   (≥ traced) has held at every interior point probed. But the sentence "the margin of 1.35 covers
   the largest RSS over the traced peak, 1.32" is a claim about fitted cells only. Fix: one
   sentence in the technical reference's Accuracy section stating the leave-shape-out minimum
   (about 1.19) and that the RSS cover is not guaranteed between grid points. No new runs are
   needed for J2d.

5. **should: update the technical reference and witnesses to the refit.** The Accuracy text says
   "over every fitted cell ... 1.35 to 3.30". The 3.30 was `sdr_continuous` under rev 11b; the
   fitted maximum is now 2.50 (`hazard_separable` 5k). The checked maximum, 3.31 for the learned
   regimen, still sets k 3.5. Also update:
   - "5,000, 20,000 and 100,000 units" to add 2,000;
   - the objective sentence (finding 2);
   - the constants table (`sdr_continuous` loses `T` 68.8 and gains `FT` and `FTB`;
     `ltmle_continuous` loses `Tp`);
   - the range table (n 2,000, width 4, B 320, or the box of finding 1).

   The exact-value witnesses and the rev-11b-constants mutation on F 5 B 40 are as declared.

6. **minor: one confirming cell at T 8 × B 320 (n 2,000, about 1.6 GiB).** The box admits T 8 and
   F 10 with B up to 320, and neither pairing was run (B > 93 has T ≤ 4 and F ∈ {1, 5}). The
   scaling above makes under-prediction unlikely: B² does not grow with T, and folds shrink it.
   n 20k at B 160 is not needed, because n·B² is exact across 2k and 5k. Upper corners such as
   n 100k at B 320 (about 80 GiB) predict far above any budget and refuse, which is safe. Run the
   T 8 cell with finding 1's batch if cheap; otherwise record the scaling argument.

7. **minor: cold workers and RSS are adequate.**
   - The RSS rise over the traced peak at B 320 is 1.00 for both families, well under 1.32.
   - The cold rows at F 5, B 160 and 320, j 2 and 4 read 1.48 to 1.94 against rev 11b's flat
     (w, m). Note that `coldterm.py` divides by the one-worker traced peak, not by the guard's
     draw, so it tests only w and m.
   - The parent's traced peak drops to 21 to 92 MB at j > 1, because the B² transient moves into
     the workers. `m` = 1.00 for `ltmle_continuous` is consistent with that.

   No F 10 row at high B: acceptable, since `sdr_continuous` (w, m) was measured at F 10.

8. **minor: record the deviations from the declarations.**
   - `runs.sh` declares n 5,000 into `bins.jsonl`; the file is `bins-5k.jsonl`.
   - The plan cites `fit11c.out`; the file is `fit11c-sum.out`.
   - The merge of `/tmp/c11c.json` into `constants.json` ("only those two families' entries are
     replaced") is not a recorded command. Commit the merge as a script line or a short `.py`.

9. **minor: the default-library gap for the continuous families is unchanged at 0.94.** Report it in
   the packet, as the first amendment's check list requires. Out of J2d scope: the 8 · n · B²
   transient (1.6 GiB at n 2,000) explains why the two studies exceed the local share. A compact
   representation of the pooled-hazard design is a candidate later J2 part. It bears on Eric's
   `--jobs` question, not on the guard.

## Answers to the brief

1. Sound in substance and disclosed in effect, but not declared before the data. The forking path
   does not touch the fitted-cell safety guarantee, which comes from the constraint and MARGIN. It
   does move held-out cells, as finding 1 shows. Keep it per family and record it (finding 2).
2. Mostly yes. Group hold-outs give ≥ 1.27 and never < 1. The gap is the low-B, n 2,000 corner of
   the widened box (finding 1) and, weakly, T 8 and F 10 × high B (finding 6).
3. Yes, similar interactions exist in other families (1.19 to 1.29 interior). Record them as a
   limitation; they do not block (finding 4).
4. Adequate (finding 7).
5. Nothing else blocks.
