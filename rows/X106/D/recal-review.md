# X106 D: review of the J2d continuous-family refit (recal)

Reviewer: independent review (Claude), 2026-11-26.
Scope: plans `rows/X106/D/evidence/2026-11-25-j2d-recal/`, cleverly-tmle `4e4ce74db..a076767be`
(worktree `/home/user/x106-d-impl`).

## Verdict: ACCEPT WITH FIXES

The constants are reproducible and the fit input is clean. No stale rev 9 row of the four families
and no wrong-family row reaches the fit. The ceiling is a legitimate, disclosed amendment, and no
floor, margin or held-out check got weaker. The fixes are documentation and disclosure: one stale
copy of the refusal text, an incomplete account of what moved on main, 74 silently dropped rev 9
rows, and the missing no-ceiling artifact. Two follow-ups need surfacing outside this commit: main
is stale today, and the default-library gap is wider.

## What I reran

- **rev 9 reproduction.** `J2D_MARGIN=1.35 J2D_RELATIVE=<six continuous families> fit.py` over
  rev 9's 21 input files (recal.py `OLD`) gives constants byte-identical to `4e4ce74db:tests/
  diagnostics/x106_j2d_memory/constants.json`, which is identical to `rev9/constants.json`. The
  README's "exactly" holds.
- **Candidate fit.** The README command over `recal-input.jsonl` reproduces `fit.out` and
  `constants-candidate.json` byte for byte. That file equals the repo's `constants.json`, and the
  repo's `extbox.out` equals the plans copy. Only the four families differ from rev 9.
- **Without the ceiling.** The index families read 3.57 (`ltmle_continuous_index`, 20k) and 3.69
  (`sdr_continuous_index`, 20k). With `J2D_CEILING` 3.0 and 3.2, `ltmle_continuous_index` is
  infeasible. Both README claims hold.
- **Targeted tests.** `tests/unit/test_longitudinal_memory_guard.py`: 116 passed.
- **Independent replacement audit** (script in the session scratchpad):
  - rev 9 has 716 ok target-family rows.
  - The fit input has 640 target rows, every one matching a candidate row by key and peak, so 0
    rows are stale.
  - No non-target rev 9 row shares a key with a candidate row.
  - The only duplicate key in the input is the n 5,000 B 20 `mtp`/`sdr_mtp` pair (`mtp` fitted,
    `bins_check` checked). rev 9 had the same pair (`g5` + `bins-check`).
  - The 4 relabelled rows are band-family rows with the band off (`sim` false) at 20k. They are
    the `g20b` B 20 cells, taking `family` from the rev 9 row, so they are the same cell.

## Findings

### Blocking

None.

### Major

**M1. Stale refusal text in `docs/technical-reference/scope-and-refusals.md:722`.** The refusal
table still quotes "...and more with n_jobs > 1 or a binned density." The commit changed the
message (`_memory_guard.py:1384`) and its test (`test_longitudinal_memory_guard.py:1469`) to "or a
liblinear treatment learner". No test ties the page to the code, which is why it passed. Fix the
quote.

**M2. The docs and README say only the index route moved; the binned route moved too.**
`longitudinal-tmle.md` (new paragraph at about 3505) and the README say "the index route's counts
and peaks had moved ... (20 declared bins now count 35)". The binned route's counts also moved, per
the counts of rev 9 rows against the matching candidate rows:

| route | declared bins | counted bins now |
| --- | --- | --- |
| binned | 5 | 12 to 15 |
| binned | 10 | 21 to 25 |
| binned | 20 | 31 to 48 |
| binned | 40 | 49 to 64 |
| binned | 80 | 80 to 105 |
| index | 20 | 31 to 41 |
| index | 320 | 392 or 394 (20k) |

The rev 9 constants under-predict binned cells as well as index cells:

| constants | data | `sdr_continuous` | `ltmle_continuous` |
| --- | --- | --- | --- |
| rev 9 | candidate grid | min 0.66; 15 of 78 cells below 1 at n 2,000 (`bins_low`, `mtp`, `f10` rows) | min 0.93 |
| rev 9 | `main-2000.jsonl` | `bins_low` 0.62 to 1.54, 15 of 36 below 1 | `bins_low` 0.95 |

So the removed claim (commit d07100269, "the binned families over-count since D1a") was false for
`sdr_continuous` at low declared bins. The new paragraph implies that only the index route was
under-predicting. Fix: say that both routes' bin counts moved on main, give "31 to 41" (not "35")
for 20 declared bins, and give the binned minimum (0.62 on main at 2,000 units, `sdr_continuous`).
The index figure "0.36 to 1.22 at 2,000 units" is correct: it is the candidate rows under rev 9
constants, and `compare.py` shows index peaks equal on main.

**M3. recal.py silently drops 74 rev 9 fitted rows of the binned families.** These are the
default-bin (`B` None) cells: `g5` `mtp` 36 rows (5k), `g20b` `mtp` 36 rows (20k) and `g100`
`big` 2 rows (100k).
- On current code those cases route to `*_continuous_classifier` (counts `bins` 0).
- Their keys are in `new_ok`, so the rev 9 rows are removed. The `added` filter keeps only
  `TARGET` families, so the candidate rows are not added either.
- recal-input.out reports "replaced 714", which counts these 74. The README says only "the two
  cells without a candidate row are dropped".

There is no stale or wrong-family row, but a quarter of the 5k/20k binned cells leave the fit
without disclosure. At 100k each binned family keeps one cell (fit.out lines 23 and 38).

The recal.py comment says classifier cells "are checked against the unchanged constants by
`check_classifier.py`". That script does not exist in the directory.

The 74 dropped candidate rows are useful current evidence. Under the unchanged classifier
constants they are all in range and read 1.33 to 1.60 (`ltmle_continuous_classifier` 1.34 to
1.56, `sdr_continuous_classifier` 1.33 to 1.60, n 5k to 100k), all above the 1.32 floor. Fix:
- Print and record that check (in recal.py or a small script and `.out`).
- Correct the comment.
- In the README and recal-input.out, say "714 removed: 640 replaced in family, 74 now on the
  classifier route (checked, not fitted), 2 without a candidate row".

**M4. The ceiling is legitimate, but it changes what the FACTOR check means and lacks an
artifact.** The rev 11c pattern applies: an amendment declared after a failed `k` check, disclosed
in the README and docs, touching only the four families, with every floor constraint
(`prediction >= peak`) intact. It caps upward only, so no floor got weaker, and `MARGIN` 1.35,
the 1.32 floor and `FACTOR` 3.5 are unchanged (`test_..._constants` line 83). Gaps:
- (a) No committed no-ceiling fit output exists. Commit it, for example `fit-noceiling.out`, and
  the 3.0 infeasibility run, so that "3.57 and 3.69" and "3.0 is not feasible" can be checked from
  files. I reproduced both. 3.2 is also infeasible, so the program sits close to its feasibility
  limit.
- (b) For the ceiled families, "up to 3.5 times" on fitted cells now holds by construction, not by
  observation. 16 and 14 index cells at 20k read up to 3.50. The held-out index cells
  (`dens_check`, 5k) read 1.46 and 1.59, so nothing out of sample tests the upper side where it
  binds. `ROUTE_CELLS`'s `<= FACTOR * peak` (test line 838) is now an LP constraint for the index
  rows, so it is a regression witness of the literals, not evidence. The docs phrase "where the
  refit caps it" is accurate. Add one sentence saying that no held-out cell tests the bound there,
  or declare one held-out index cell in the binding region (20k, `F` 1, `B` 320) next time a grid
  runs.
- (c) The index families' fitted shape changed character. `RSJ` was dropped. The per-unit `one`
  term went from 170 to 2,063 (ltmle) and from 153 to 1,857 (sdr), and `c0` is 2.15 MiB. With the
  3.2 infeasibility, this says the term set fits the current index route poorly, spanning 1.35 to
  3.45 at n 2,000. Note it as a known limitation in the README. It is not a blocker.

**M5. The default-library gap widened from 0.94/0.97 (rev 9) to 0.74/0.89.** The gap peaks rose
2.3 times: `mtp` B 20 at 5k went from 36.4 MB to 84.2 MB, counting 35 bins instead of 20. The
refit roughly halved the binned `RSJ` term. Under rev 9 constants the candidate gap rows read 1.01
and 0.85, so the refit moved the `ltmle` cell from 1.01 to 0.74.

The doc update ("0.74 to 1.40 on eight small cells", fit.out lines 49 to 86) is accurate, and the
`LEARNERS` clause in the refusal discloses the limitation. But this is the default learner path,
and two cells at one shape (n 5,000, T 2, R 2, F 3, B 20) cannot bound how far below 1 it goes at
B 320 or 20k. It needs more than the range update: a roadmap or row item recording the widened
under-count on the binned families with the default library, and a short gap probe (B 320; 20k)
before anyone relies on the guard for default-library binned fits. A default-library allowance is
the design question for that item. It does not block this commit.

**M6. Main is stale today, and the non-refitted families have no current evidence.**
- The shipped (rev 9) guard on current main under-predicts:
  - index cells on main read 0.39 to 0.66 (`main-2000.jsonl` band rows), and the candidate rows
    with peaks equal to main read 0.36 to 1.29 across n;
  - binned `sdr_continuous` reads down to 0.62 (M2).

  This is a live defect on main that is independent of D1a. If part D does not land soon, main
  needs its own fix.
- The refit constants must not be cherry-picked to main without D1a. On `main-2000.jsonl` they
  read 0.71 to 1.07 on fitted `ltmle_continuous` `bins` cells (27 of 31 below 1), and 0.73 to 0.84
  on `bins_check`, because main still builds the hazard design twice. Candidate/main peaks for
  `ltmle_continuous` are 0.52 to 1.00.
- Every other family's evidence (`ltmle`, `sdr`, `ipsi`, `hazard_*`, the classifier families at
  n 2,000, and the other families' `gap` rows) is rev 9-era main. The continuous routes moved
  1.3 to 6 times, so the others cannot be presumed current. The 74 classifier rows (M3) cover the
  classifier families at 5k to 100k and are reassuring.

Surface this as a row or roadmap item (an X106 J2 follow-up), not a fix here. Rerun a sampled
shard of rev 9 cells per non-refitted family on current main (one n 5,000 slice of `g5`, the
hazard grids, and the classifier `dens` rows at 2,000), compare with `compare.py`-style
peak/count ratios, and refit only the families that moved. Record the main under-prediction
numbers above in that item.

### Minor

**m1. The README's "746 of 747 cells" is ambiguous.** There are 752 case entries: 270, 306, 150
and 6 unique keys per n, 732 in all. The grid wrote 747 rows (746 ok + 1 refused), and the
OOM-killed cell wrote none. Say "746 ok of 748 runs (732 unique cells; 2 without a usable row)"
or similar.

**m2. The dropped `R 1` cell has a partial witness.** Its refused row records a traced peak of
11.84 GB at refusal (after 2,616 s), which is a lower bound on the fit's peak. The refit predicts
33.24 GB, so the ratio is at most 2.81, and `R 4` predicts 33.26 GB. Citing this in the README and
docs supports dropping the cells without claiming coverage. Similar cells scale to about 15 GB
(T 8 F 1 B 320 at 2.2 GB, and F 10 at about 6.8 times), so the prediction is plausibly 2 to 2.5
times the peak. The cell is still unverified, and it is the heaviest cell in range.

**m3. The `idx_ratio` field in `liblinear-readings.jsonl` is meaningless.** It is a binned fit's
peak read against the index family's constants (`2026-11-25-impl/j2d.py` line 16). The README does
not use it. Drop or rename it, so that nobody quotes 0.36 from it.

**m4. `HELD_OUT` still tests something real.** The `bins_check` and `dens_check` rows are not
fitted, and their counts are the recorded current counts, including `bins` 35 for declared 20.
The tightest is `sdr_mtp T 8, B 320` at 1.35, 0.03 above the floor. The literals are hard-coded
peaks, so the test witnesses the constants against that run, not current code. That was equally
true before. The comment's source path is correct.

**m5. The docs numbers check out against the evidence.**
- Table constants match `constants.json` to the shown digits. `RTB` and `TBB` exist in `TERMS`.
- Fitted cells read 1.35 to 3.50, held-out 1.35 to 1.59, band 1.36 to 3.30 (`band_check.out`:
  off 1.36 to 2.97, on 1.54 to 3.30).
- The fitted bin ranges are 12 to 320 (binned) and 31 to 394 (index) (`extbox.out`).
- The liblinear figures are 1.72/4.30/7.76 (`LTMLE`), 1.72/1.99/2.07 (default solver) and
  1.50/2.66/4.03 (`SDR`), all from `liblinear-readings.jsonl`, with the case T 4 R 4 F 3, n 2,000.
- The checked-cell range of 1.33 to 3.31 is unchanged.
- Narrowing the binned bin range from 5 to 12 is conservative. The index range widening to 394
  is supported by fitted 392 and 394 cells.

**m6. The candidate head for the grid differs from the commit's base.** The grid ran on
`d0710026`, the band-on twins on `4e4ce74db`. The difference, `00716003a` and `4e4ce74db`, touches
only the liblinear sparse route and dose-response, so the GLM-learner grid peaks are unaffected.
State this in the README.

## Answers to the brief

1. **Replacement logic:** clean. No stale rev 9 row and no wrong-family row. Relabelling is
   correct, and the two-cell drop is correct and disclosed. The 74-row reroute is undisclosed
   (M3).
2. **Reproduction of rev 9:** exact (verified).
3. **Ceiling:** a legitimate disclosed amendment. `MARGIN`, the floor and `FACTOR` are unchanged,
   and no held-out, floor or check got weaker. The upper side of `FACTOR` is now by construction
   on fitted cells of these families, with no held-out cell in the binding region (M4).
4. **Witnesses:** `HELD_OUT` is real (held-out rows). `ROUTE_CELLS` is a literal-regression
   witness, as before, and its FACTOR side is now tautological for the index rows (M4b).
5. **Docs:** accurate numbers, but M1 is stale text, M2 is incomplete framing, and m1/m2 need
   wording.
6. **Gap 0.74/0.89:** needs a recorded follow-up beyond the range update (M5).
7. **Other families:** main is stale for the continuous routes now, and other families are
   unverified. Surface it as a follow-up item with a sampled rerun (M6).
