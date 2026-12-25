# X340 plan review 8

**Verdict: amend. The text of the stop rule needs one sentence of scope, and two small code fixes are due before the pilot. No cell, size, gate or law has to change, and no further review is needed.** The three blockers of the design review are closed. The new sizes are right, and the reading on C1 of `cumulative-bound-rate` is correct.

Plan read: rev 9 at plans commit `04bf90b11`. Code: branch `x340-r0`, `1fcea4ec` and its parent `78f1b166`. Date: 2026-12-25.

**Counts: 0 blockers, 1 major, 3 minor, 3 nits.**

Compute: about 10 minutes, one single-threaded process at a time, on streams whose names start with `review8`. Scripts were scratch under `/tmp/x340-review8`. The 39 tests of the design file pass, and ruff is clean.

## Are the old findings closed?

| plan review 7 | verdict |
| --- | --- |
| 1, major: the stop rule cannot be decided | **closed for C1, open for its scope**, see finding 1 |
| 2, minor: two studies missing from the list | closed. A third is missing now, see finding 2 |
| 3, minor: two builders without the helper | closed in the code: `scale_coverage_rows` and `t_band_rows` call `plugin_family` |
| 4, nit: the test does not compare the bands | closed: the test asserts equality with the shipped band (code read, not run) |
| 5, nit: no trace of a rebuilt band | closed by the docstring |
| 6, nit: cost | closed |

| design review | verdict |
| --- | --- |
| 1, blocker: C1, C2, C3, C6 too thin | **closed**, see "The new sizes" |
| 2, blocker: the pilot's floor decides on noise | **closed.** The joint probability of clearing .938 is .9125 from the design test's own coverages |
| 3, blocker: a second pilot reads old rows | **closed** for the cell, the stream, the draws, the library and the study modules. One module is left out, see finding 3 |
| 4, should-fix: E1 | closed: 30,000 draws |
| 5, should-fix: D1 | closed: the paired line is in the gate, and the test turns red when the unclipped fit covers .80 |
| 6, should-fix: a dead ratio in C4 | closed: `below_cut` is in every `withheld` and `derived` gate |
| 7, should-fix: a fit that raises | closed for a cell that keeps at least one draw, see finding 4 |
| 8, 9, 10, 12, nits | closed |
| 11, nit: cost | closed. My pairs took 2.0 (C1, C3), 4.3 (C2), 4.4 (C6), .13 (E1) and .17 (E2) seconds |

## The stop rule and its reading

The rule now names the sample, the draws that count, a limit and a coverage line. I read the two files again. They hold draws 0 to 999, each once for each estimate. No ratio is 0 and no newly withheld draw clips more than 5%.

| C1, `auto`, `LTMLE` in sample | newly withheld | 95% exact interval | they cover | the same fits unclipped | withheld by the older rules |
| --- | --- | --- | --- | --- | --- |
| `never`, t=5 | 40 of 1,000 | .029 to .054 | 38 of 40 | 38 of 40 | .200 |
| contrast, t=5 | 26 of 1,000 | .017 to .038 | 22 of 26 | 22 of 26 | .271 |

Every number in the plan agrees. The share is not above .05 by its lower limit for either estimate, so the rule does not end the row on this cell.

## The new sizes

- **C1 and C3.** I wrote the in-sample fit as a function of the cell counts and simulated 300,000 draws at p .2 and 96,000 rows. The estimates and both standard errors agree with three shipped fits to a relative 1e-5. The unclipped fit covers **.946** and the clipped one **.572**. No draw has a ratio of .95 or more.
- **C2.** I fitted the unclipped arm with five folds and in sample on the same 31 frames. The cross-fitted standard error is 2.7% larger, and the estimates differ by .11 standard errors with no shift. So C2 can be taken as C1.
- **C6.** Five fitted pairs: ratio .43 to .45, all withheld. I did not repeat the computed .946.
- **The old-line gate is safe.** The largest clipped share is .0094 in the 300,000 draws of C1, and .0059 to .0081 in 20 fits of C1, C2, C3 and C6. The line is .05.
- **The declared gate.** At 6,000 draws a true .938 passes with .913, .944 with .9996 and .946 with above .9999. E1 passes its absolute line with .997. These agree with section 5.
- **The joint probability.** The test multiplies cells that share no draws, and its coverages are the computed ones. The result, .997, is honest but for one input without a source (finding 5). It is .996 with .02 for that input and .963 with .028, twice the value.

## Findings

### 1. Major. The stop rule does not say which estimates of a gated cell it reads, and two listed cases are over its share

Section 2a reads "in a gated cell that reads no raw 0", and then says that "the cell nearest that line is C1 ... at the default bound". By the letter this is not so.

- **`survival-ctmle`.** Its scenarios are gated, and `results.md` shows no raw 0 in them. Section 5a lists .12 to .38 of 8 draws as newly withheld in five of them. That is over .05 as a point value, 1,000 draws have not been read, and the plan does not say that the rule leaves the study out. The table only says that its gates read "no interval".
- **The arm with the bound .01 at C1 of `cumulative-bound-rate`.** The plan calls it "reported", but the module declares it as a control (`CONTROLS`, "fails_se"). I refitted it on the first 246 declared draws. The ratio newly withholds 58 for each estimate (.236, 95% interval .184 to .294). They cover 49 of 58 (.845) and 51 of 58 (.879), under .925. So it does not end the row, but it is far over the share, and the plan does not say so.
- **`law_s` is quoted under the rule** ("at .0175 of 1,600"), although that cell does read raw zeros in other draws. So "a gated cell that reads no raw 0" must mean "draws in which the estimate reads no raw 0". As written, one raw 0 in one draw takes a whole cell out of the rule.
- C1 of the `SDR` fit, in sample, is gated in the same way and is not mentioned. The two engines have nearly equal committed rows there, so I expect the same reading. I did not run it.

**Smallest fix.** Two changes of wording. (a) "For an estimate whose interval, coverage or standard error a gate checks as a claim (not as a control, and not a comparator arm), count the draws in which it reads no raw 0 and which ...". (b) Name the cases that this leaves out: the `LTMLE` arms of `survival-ctmle`, the arm with the bound .01, and the ungated arms of `parametric-gformula`. Say that `SDR` at C1 is taken as `LTMLE`, or read it. This is a rule about whether the row goes on, so it should be fixed before the pilot. It moves no result.

### 2. Minor. `learner-assessment-longitudinal` is in the census results and not in the list of section 5a

`results.md`, in the same commit as rev 9, has two rows for its cell `LC`: the ratio withholds .25 of 20 draws of `always` and of the contrast, without a raw 0, and the 5% line none. The plan's table does not have the study. By section 5 the list decides which pages get a **Recorded before** note. The module also reads `estimate.ci` and `estimate.std_error` (lines 547 and 559), which raise on a withheld draw at the next rerun. These fits are the primary phase, "a sanity row no verdict reads", so no gate moves.

**Smallest fix.** Add the row and add the module to those that change to the plug-in numbers. When the second pass ends, compare the table with `results.md` by script.

### 3. Minor. The digest of the pilot leaves out the learners of most cells

`_code` hashes the library and `tests/studies/*cumulative_bound_*.py`. `CellMeans` and `CellProbabilities` come from `tests/discrete_law_hazard_time_varying.py`, which neither pattern matches. They fit every nuisance on the laws `thin`, `grid`, `hazard` and `shared`. After an edit there, a second call into the same folder returns the old rows. The docstring says that "no call reads a block that another design wrote".

**Smallest fix.** Add that file to `study_files`.

### 4. Minor. A cell in which every fit raises gets no decision

`decisions` goes over the cells that have rows. I made every fit of R1 raise beside a sound R4. The decisions table then held R4 only, with "declare", and R1 was absent. With R1 alone, the call ends with `KeyError: 'cell'` and no table is written. The plan says that a cell in which a fit raised goes back to the design review.

The failures are still counted on the console, and in the first case also in `failures.csv`, so a careful reader would see it.

**Smallest fix.** Go over the cells of `rows` and of `failures`, and give a cell without rows the decision "design review". Give the empty frame of a block its columns. Add this case to the test of the failing fit.

### 5. Nit. The share of discordant pairs in the design test has no source

`_loses_little` is called with .014 for all five cells, and no comment says where it comes from. It decides the paired gate: at E1 the probability is 1.000 at .014, .999 at .02, .96 at .03 and .89 at .04. On my draws the shown pairs disagree in 1 of 271 (E1) and 4 of 208 (E2). So the value fits E1, and E2 is likely near .02, where it still passes. State the source, and take .02 or more for E2.

### 6. Nit. `rows.parquet` carries neither the stream nor the digest

The tables have both, but the rows do not, and each call writes over the file. After a second pilot nobody can tell which design a copied `rows.parquet` came from. Add the two columns there too.

### 7. Nit. The design test counts all draws of D1

Its control reads only the draws where both levels pass, 52 of 60 in my fits, and the test takes all 6,000. The probability is 1.000 with 1,500 draws as well, so only the comment is wrong.

## Checks with no finding

- **Plan against module.** Law, bound, rows, folds, engine, estimate, role, draws and pilot draws of every cell agree with section 5, and so do the lines of all gates and the pilot's two floors.
- **Docstrings.** The gate table of the study module agrees with `cell_gates`. The pilot's .99 at .946 and .91 at .938 are right (.987 and .913).
- **Statuses.** "Withheld" is now any estimate without inference. In about 1,200 fitted pairs the only status besides the shown one was the truncation status.
- **E1 and E2 sit on the cut.** .387 of 700 draws of E1 and .52 of 399 draws of E2 are shown, inside .15 to .85.
- **D1.** On the 52 draws where both levels pass, the clipped contrast covers .81 and the unclipped one .96, and all are withheld by their own ratio.
- **Failure files.** They are written before the rows, and the rows are moved into place last, so a stopped block is fitted again.
- **No gate or threshold was loosened.** The pilot's floor went from .943 to .938, before any pilot. It now follows from what the declared gate needs, and the gates did not move.

## Not checked

The references of C5, Z1 and E2 beyond the fits of the earlier review; the computed coverages of C4, C6, K1 to K3 and the .9373 of E1, which I took from that review; the band test and the lean-checkout tests of the three row builders; A1; the `SDR` reading at C1; the coverage of the draws that `survival-ctmle` loses; the census cells that still run; the declared driver, which is not written.
