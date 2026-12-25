# Design review 3 of ovb-limit-plain (X326, Part B)

Code: cleverly-tmle 3bf6daa3. Brief: the uncommitted `rows/X326/runner-brief.md`. Scope: the fix of design review 2's blocker, and what the declared run does that the pilot did not.

**Verdict: queue as is.** The blocker is fixed. There is no blocker and no should-fix. Two nits are optional.

## Findings

1. **Nit: a stop inside the checkpoint script can make the count in "Finish" too high.** If the script is killed between the `mv` and the line that adds the names to `x326-pushed`, the next archive packs the same files again. No file is lost, and the restore is right. But `tar -tf` over the archives then lists more files than `find`, and a runner would report a mismatch. Smallest fix: tell step 1 to count `tar -tf ... | sort -u`. It changes the brief only. This comes from reading the script; I did not provoke it.
2. **Nit: the stand-in is documented only where it is set.** The docstring of `End.center` still says "the end of the point bound", and the published row file will hold the estimate itself in `estimate` on these rows. The `refusal` text `negative_nu2` and `withheld` = 1 mark them. One sentence in that docstring would tell a later reader. It edits the study module, so make it before the declaration or leave it.

## What was checked and holds

1. **The refused draw is kept and counted.**
   - The three pilot draws with a negative nu^2 (AC10 2892, AB10 602 and 635) went through `fit_property_rows` with checkpoints and the recorder open. All 20 rows of each are kept, and no failure is recorded. A second call that read the checkpoints returned the same frame.
   - The withheld rows are the four `att` rows of each draw, and the four `ey0` rows of draw 602, where two estimands refuse. So the gate counts a draw once in each affected cell.
   - `real.py` holds this check.
2. **The merge's property phase gives the right counts.**
   - A smoke merge skips this phase, so I called the driver's own `_property_artifacts` on 4,000 synthetic checkpoints, 400 a cell. They held two refused draws in each adaptive cell and one lost draw in AC10. The phase covers the stamp, `reconcile`, `summarize_properties`, the accounting, the witness values and the row file.
   - Each affected cell reads 2 refusals, out of 400 draws in AB10 and 399 in AC10. Every other cell reads 0. The lost draw alone enters the failure files.
   - Against the same rows without refusals, no column of an unaffected cell moves. In an affected cell only the columns that read its reported draws, and the refusal rate, move.
   - `driver.py` holds this check.
3. **The stand-in enters no published statistic.** The same run with a stand-in of 0.123 and of 1,000,000,000 gives byte-identical `properties.csv`, accounting and witness files. Only the row file holds the value. `reported_rows` drops the rows by the `refusal` text before any summary or accounting rule reads them. The pilot's summary drops refused rows too, so the committed pilot does not move.
4. **The nuisance columns now include these draws.** `_nuisance_errors` reads all kept rows, so a refused draw counts in the mean errors, as it does in the pilot's summary. These columns have no gate.
5. **`diagnose()` does not stop on such a draw.** With no recorder open, two of the refused draws ran through the same loop without an error. With the correct nuisances none of the three refuses. I called the loop with the diagnosis fit and the pilot's seeds, not `diagnose()` itself, which takes the declared seeds.
6. **The primary phase still loses the draw once.** Each of the three draws gives one `fitting_failure` record, `LimitRefused`, that names the refused estimands, and no row. The error comes before any row is built, so the stand-in cannot reach a primary row.
7. **No other path loses or stops on a draw the pilot accepted.**
   - All 40,000 pilot draws have the full set of rows. Every reported row has a finite estimate and a finite positive standard error, so none would break the shared row check.
   - The three refused draws are the only refusals. The pilot's logs hold two tracebacks, both from the negative nu^2, before the code counted it.
   - The old rule's end lies at or below 0 in 316 (B5) and 338 (B10) pilot draws. Its limit is finite in all of them.
   - The rebuilt limits agree with the package's to 2e-16 on nine draws, among them the six reported draws with the largest representer error. The tolerance is 1e-12.
   - The run turns no warning into an error: that filter belongs to pytest alone. The refused draws also ran with `RuntimeWarning` as an error in the parent process.
   - The witness statistic works on a draw of the study.
8. **The brief's changed blocks work.**
   - I took the blocks from the page and ran them against a local remote, with only `/home/user` rewritten: two pushes, loss of the machine, setup, restore, an idle push and a last push.
   - The restore gave back every file and a list of 160 pushed files for 160 files. The idle push packed nothing again. The final counts agree.
   - An empty `RUN` stops the restore block before it writes.
   - In a lean checkout of the plans repo the checkpoint worktree holds the archives, so the restore works there too.
9. **Tests.** The tests of the design file on refusals, gates, rows and the pilot pass.

## Not checked

- A merge at the full 260,000 property draws: its memory and time. It fits nothing and can be repeated from the shards.
- A kill in the middle of a shard, and the declared guards on a clean pushed tree.
- The blanks of the brief (`@PIN@`, `@KEYS@` and the others), which are still to be filled.

The scripts `real.py`, `driver.py`, `gap.py`, `pilotcheck.py`, `old.py`, `brief.sh` and `lean.sh` lie beside this file.
