# X290 study design review 2: dose-response-near-floor

Reviewed: cleverly-tmle `446b049c`, against `design-review-1.md`. `study`, `props` and `regen` are the files that review names.

**Verdict: queue as is.** 0 blockers, 0 should-fix, 6 nits. All nine findings of review 1 are answered. The driver finished a full-size
dry run on built rows, with recorded failures, a dead worker, a killed driver and a resume. No nit changes a gate, a pair, a seed or a size.

## Verified

- **S1, lost fits and red controls.** I dropped 0, 1, 200, 320 and 321 of 32,000 binary fits, with the hits at the last failing and the first passing
  count each time. `interval_table`'s `gate` equalled the `passed` that `property_accounting` and `correct_properties` give at all eight gated pairs, in every case.
  A Wald control one hit past its limit turns `property_passed` false and reads `not licensed`; one hit fewer does neither. The same holds with 100 fits lost.
- **S2, one family per arm.** The rule and the study's verdict agree for both families, and each clause decides a verdict both ways (`decides_both_ways`).
  A red Gaussian arm left the binary rows' `property_passed` true, in built rows and through the driver. No old family name remains in the repository.
  Red-cell rendering lacks the new names (nit 1).
- **S3, the nuisance errors.** For nine fits over all five arms I recomputed both errors from my own copy of each law, the density the engine itself read, and my own
  window. They equal the stored values to the digits printed (six), the Gaussian scale and the `V = 1` window included. Oracle outcome errors are 0 or 1e-15.
- **The capture.** The same nine keys through `fit_properties` with three joblib workers gave rows exactly equal to the serial ones. Each worker is a process that
  fits one key at a time, and the estimator's own `n_jobs` is 1. Two overlapping patched fits would break `(nuisance,) = seen` and stop the run in most
  interleavings, but the study never runs fits in threads.
- **The paired difference.** The sieve arm's first draws are the binary arm's (the same window counts at every pair). The difference joins on the replicate, so a fit lost
  in either arm leaves the pair out.
- **The recomputed limits** equal the library's exactly in all nine fits, two at the df floor of 5 included. The table's `ValueError` is therefore not a likely stop.
- **Nits of review 1.** `t_coverage`, the requested and lost counts, the Gaussian labels, the pilot numbers, the red route and the shared seed are all in.
- **The design test** passes (27 tests). The property smoke at a budget of 2 and `--replicates 2` ran on real fits; the latter wrote its manifest and then went red,
  as two replicates must.

## The dry run

Built rows replaced the fits. The keys, cells, checkpoints, stamping, accounting, table, Parquet file and manifest were the declared run's, at full size.

1. **Run and crash.** One primary and 202 property failures were injected, and one worker exited mid-fit. I then killed the driver at 14,143 property checkpoints.
2. **Resume.** It reused the primary phase and every property checkpoint, wrote 12 artifacts and the manifest, and passed.
3. **Red.** With 91 Gaussian fits lost (the bound is 80), `publish_run` copied 14 files, the failure files included, and then raised. Only the Gaussian family was red.

## Nits

1. **`document.measured` has no branch for the new families.** A red cell of this study makes `red_cells.red_rows` raise `cannot convert float NaN to integer`, because the
   default branch prints an SE-ratio interval that these cells do not have. Add a branch for `near_floor_*` that prints the coverage interval and the SE ratio, and put
   it on the after-run list in `progress.md`, which omits it. No declaration change.
2. **An arm past the failure bound reads as an interval failure.** With 91 of 8,000 Gaussian fits lost and 0.96 of the rest covered, all four pairs read `below the floor`; a
   binary pair would read `not repaired`. The gate is right and the words are wrong. Add a reading such as `too many lost fits`, or one sentence in `regen`.
   **Changes the declaration:** one reading, no gate.
3. **A red quarter-width control has two declared readings.** `regen` says the run is void. The table reads `not licensed` for that arm only and leaves the other arm's
   positives standing. State which governs. **Changes the declaration:** one sentence.
4. **A red primary row has no stated effect on the pair readings.** The table can say `repaired` beside a red binary primary. Say that the pair's reading stands, or that it
   waits for the diagnosis. **Changes the declaration:** one sentence.
5. **Nothing flags an interval that is too wide.** The gate has no upper side. In the binary arm the Wald controls and the primary SE screen (0.80 to 1.20) bound
   the SE. In the Gaussian arm only the quarter-width control does, and by a normal approximation it stays green up to about 3.9 times the right width. The design test
   checks one Gaussian SE to 35%, and `properties.csv` publishes `se_ratio` for every cell. Add `se_ratio` to the interval table, and say on the page that the gate
   is one-sided. Table column only; the stored rows already give it.
6. **`_licensed` passes a missing control.** It skips a control cell with no rows. The driver refuses a fit whose rows are not exactly its declared cells, so the declared
   run cannot reach this. Raise instead of skipping, outside a partial table. No declaration change.

## Facts for the run brief

- **Order and time**, from the seconds in `progress.md`: primary 1.1 core-hours, binary 8.9, Gaussian 2.2, sieve 5.2, strata 38.9, heavy 2.4. That is about 58.7 core-hours, or
  14.7 h on four free cores. Strata runs from about hour 4.4 to hour 14.1. The steps after the last fit took under two minutes in the dry run.
- **Size.** 60,000 fits, 420,000 property rows and 16,000 primary rows. `property-replicates.parquet` was 14 MB on built rows, in one part.
- **Memory.** The driver peaked at 0.9 GB. One process peaked at 0.31 GB (binary), 0.43 GB (sieve) and 0.66 GB (strata). Four workers and the driver need about 3.5 GB.
- **Do not share the machine's memory.** A fit that finds less than its own estimate free (0.18 GiB for strata, 0.03 GiB for the rest) raises `DataError`. The run records that as a lost
  fit, checkpoints it and never redraws it.
- **Checkpoints.** One file per fit in `~/.cache/cleverly/runs/dose-response-near-floor/<key>/checkpoints`: 60,000 files, 42 MB of data, 239 MB on disk. A crash at hour 14 on a
  surviving disk loses only the fits in flight, at most four. Rerun with a new empty `--output` and without `--fresh`.
- **A lost container loses everything.** The declared form has no shard and no `--cache` flag. Copy the `<key>` directory off the machine on a schedule, `_key.json` included and
  `_lock` left out.
- **The key holds the git HEAD, the state of the tree and the versions** of Python, numpy, scipy, pandas and scikit-learn. A commit in the run's checkout, a dirty file or another version
  gives a new key, and the checkpoints are not reused. Keep a separate checkout at the run commit and commit nothing there. A code fix after the start costs the whole run.
- **A dead worker halves the workers** for the rest of the phase (four to two). If the log or `ps` shows two, stop the driver and rerun to get four back. A replicate whose worker dies
  again when it runs alone stops the run.
- **Start conditions.** A clean tree, HEAD equal to its pushed upstream, `cleverly` imported from that tree's `src`, an empty `--output` outside the repository, and
  `OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS`, `MKL_NUM_THREADS`, `VECLIB_MAXIMUM_THREADS` and `NUMEXPR_NUM_THREADS` all 1.
- **The margin for lost fits is below the 1% bound.** At the pilot's 0.9468, the binary pair (1, 4.9) goes red after about 110 lost fits of 32,000. Review 1 saw no failure in about 300 fits.
- **A red gate exits nonzero after the copy.** Check for "copied N files" before a rerun. Below-floor warnings go to stderr for many fits, so send the output to a file.

## What I did not check

The dry run's rows are built, so they say nothing about coverage. I made 9 distinct real fits for the capture check, plus the smokes, the memory probe and the design test. I relied on review 1 for
the truths, the powers and the pass probabilities; the fixes do not touch them. The times are the implementer's; mine, on a shared machine, were up to 1.5 times longer.
