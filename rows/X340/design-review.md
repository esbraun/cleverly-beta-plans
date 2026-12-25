# X340 design review of `cumulative-bound-omission`

**Verdict: queue after fixes. Do not start the pilot yet.** The laws, the controls and the separation of the two rules are sound. The unclipped fit of C1, C2, C3 and C6 covers too little at 64,000 rows, so the study would almost surely end red for a reason that has nothing to do with the rule. The pilot's decision rule would also reject sound cells by chance, and its files can be reused after a cell has changed.

Code read: `78f1b166`. Plan: rev 8. Date: 2026-12-25. This was before the pilot, the declaration and the run.

**Counts: 3 blockers, 4 should-fix, 5 nits.**

Compute: about 16 minutes, one single-threaded process at a time, on the stream `design-review`. No draw of the pilot stream was made. File and line references are to `tests/studies/cumulative_bound_omission.py` ("study"), `..._pilot.py` ("pilot") and `tests/unit/test_cumulative_bound_omission_design.py` ("design test").

## How the numbers were found

On the laws `thin`, `hazard`, `grid` and `shared` each nuisance is a cell mean. In sample, the estimate, both standard errors and the ratio are then functions of the cell counts. I wrote these functions and simulated the counts, which gives 100,000 to 400,000 draws of a cell in seconds (2,800,000 for E1).

I compared the functions with the shipped fits on 13 draws (C1, C3, C6, K1, K3). The estimates agree to 4e-6 or better, the standard errors to a relative 5e-5, and the ratios to four decimals. The `SDR` fit agrees as well, so C3 has the numbers of C1. The functions for `grid` and `shared` are the same algebra. I did not compare them draw by draw. Fitted D1 draws agree with them (.93 unclipped, .88 with both levels at .95 or more, all withheld).

C2, C5, Z1, E2, R3 and A1 have no such form. For them I give fits, and say where a number is assumed.

## Each gated cell

"Reference" is the true coverage of the unclipped fit, and "declared" the probability that the coverage gates pass at the declared draws. "Pilot" is the probability that the pilot's floor of .943 lets the cell through. "Clipped coverage" is the control. Followers are the expected ones in the thin stratum at the last visit. For the cells marked (f), coverages are from that many fits.

| cell | reference | declared | pilot | clipped coverage, power of the control | withheld | smallest cell |
| --- | --- | --- | --- | --- | --- | --- |
| C1, C3 | **.935** | **.68** | **.08** | .796, above .999 | .999 | 32 followers, about 7 with `L2` 0 |
| C2 | not computed, .933 in the probe of 120 or fewer | as C1 or less | as C1 or less | .817 in the probe | 1.00 (3 f) | the same, in five folds |
| C4 | .947 | above .999 | .79 | .832, above .999 | 1.00 | about 33 followers of a regimen in the smallest `S`, `W` cell |
| C5 | .949 (117 f), .938 in the probe | above .99 if .943 | .53 if .943 | .385 (117 f), above .999 | 1.00 (117 f) | smooth covariates |
| C6 | **.932** | **.26** | **.02** | .802, above .999 | .999 | 23 followers, about 5 with `L2` 0 |
| Z1 | 1.00 (57 f), .960 to .973 in the reviews | above .999 if .95 | .93 if .95 | .895 (57 f), .818 on 903 draws of review 6 | 1.00 (57 f) | 12 treated rows in the thin part |
| K1 | .950 | above .999 | .93 | none | .010 | 1,176 followers |
| K2 | .947 | above .999 | .83 | none | .014 | as C4 |
| K3 | .950 | above .999 | .91 | none | .004 | about 830 followers |
| E1 | .948 | **.89** | .92 | none | .588 | as C4 |
| E2 | .948 (77 f) | above .99 if .940 shown | .88 if .947 | none | .42 (77 f) | smooth covariates |
| A1, 8,000 rows | not gated | shares only, near 1 | near 1 | none | 1.00 by status and by ratio (25 f each) | |
| A1, 32,000 rows | not gated | shares only, near 1 | near 1 | none | 1.00 by status and by ratio (3 f each) | |
| D1 | .935, not gated | above .999 | near 1 | .795 where both levels pass, above .999 | 1.00 | 46 followers over the two values of `Z` |

**All gated cells together, as designed: about .07.** This takes C2 as C1, C5 at .943, Z1 at .95 and E2 at .947 and .940 shown. The share gates and the controls cost nothing: K1 to K3 show .986 or more against .95, E1 and E2 lie well inside .15 to .85, and the 5% line shows every draw of C1, C2, C3, C5 and Z1 that I fitted. It withholds .991 of 117 draws of K1, against .90. The controls and D1 pass with probability above .999.

**All cells through the pilot, without "more rows": under .001** under the same assumptions. If the four thin cells had a true reference of exactly .95, like all others, it would still be only .46.

## Blockers

### 1. The references of C1, C2, C3 and C6 are too thin, and the joint pass probability is about .07 and not .965

- **Numbers.** At 64,000 rows the unclipped fit covers .9352 on C1 and C3, and .9316 on C6 (200,000 simulated draws, standard error .0006). The lower 99% limit at 6,000 draws clears .925 with probability .68 and .26.
- **Why the design test does not see it.** It puts every reference at `pilot.REFERENCE_FLOOR`, .943 (design test, lines 229 to 235). That is the value that the pilot is supposed to secure. No cell of this family has it.
- **C6 is the hazard cell that had not been probed.** Events at the first visit leave 23 followers in the thin stratum against 32 on C1.
- **What follows.** By the rules of section 5 the pilot sends these four cells to "more rows" with probability .92 for each of C1 and C3 and .98 for C6. The pilot of these cells is their most expensive part, and its answer is known now.

**Smallest fix.** Change the law before the pilot. A larger thin stratum adds followers at no cost in rows:

| C1 and C6 with g .1 and bound .05 | C1 reference, clipped, declared | C6 reference, clipped, declared |
| --- | --- | --- |
| p .05, 64,000 rows (now) | .935, .796, .68 | .932, .802, .26 |
| p .05, 128,000 rows | .944, .800, above .999 | .943, .808, .999 |
| p .05, 192,000 rows | .947, .802, above .999 | .946, .810, above .999 |
| p .2, 64,000 rows | .944, .571, .999 | .944, .593, above .999 |
| **p .2, 96,000 rows** | **.946, .570, above .999** | **.946, .594, above .999** |

All of these withhold .9999 or more of the draws. At p .2 and 96,000 rows I fitted two draws each of C1, C2 and C6: .6% to .8% of a row set is clipped (.15% now), the ratio is .38 to .46, all are withheld, and a pair takes 2.5 to 6 seconds. So the 5% line still shows every draw. If the smaller clipped share is part of the message, keep p .05 and take 192,000 rows. C2 has the same law, but its reference is cross-fitted, so it needs its own fits. **This changes the declaration.**

### 2. The pilot's floor decides on noise

The pilot declares a cell only when the open fit covers .943 of its 2,000 draws, or of 4,000 on E1 and E2 (pilot, lines 38 and 108).

- **Sound cells fail it.** A cell with a true reference of .95 fails in .07 of its pilots, one of .947 in .20, and one of .943 in about half. C4 fails in .21 and K2 in .17, although both pass their declared gate with probability above .999. With twelve such cells, at least one false "more rows" is expected even if every reference is .95 (probability .54).
- **"More rows" is not harmless.** It asks for a new law, a new stream and a new pilot, and more rows also move R on E1 and E2, which must stay on the cut. The loop has no end that is likely.

**Smallest fix.** Let the pilot ask for what the declared gate needs. The gate at 6,000 draws passes a true .940 with .98 and at 9,000 with .999. For the cells whose reference can be computed from cell counts (C1, C3, C4, C6, K1 to K3, E1), put that computation in the design test and let it place the cell. The pilot then only confirms that the fits agree with it. For C2, C5, Z1 and E2, take 4,000 pilot draws and a floor of .940: a true .947 passes with .98, a true .95 with above .99 and a true .935 with .10. State the chance that all cells pass the pilot. **This changes the pilot's declared rules.** The gates do not move.

### 3. A second pilot into the same folder silently returns the first pilot's rows

A block file is named by the cell and its first draw (pilot, line 58), and an existing file is taken as it is. Neither the cell's settings, the stream, the code nor the last draw is checked.

- **Run.** I fitted R4 with its 2,000 rows, set it to 3,000 rows and another stream, and called `fit` again with the same folder. It returned the rows of the first call: `n` 2,000 and the same estimates.
- **Why it matters here.** "More rows and a new pilot" is a declared step, and findings 1 and 2 make it likely. A cell could then be declared on numbers of the old law. `STREAM` is also a constant that no argument sets, so a new stream means a code edit that nothing in the folder records.

**Smallest fix.** Put a hash of the cell's fields, the stream, the draw range and the hashes of the study modules and of the library source in the file name or in the file, and refuse a file that does not match. Add `--stream`. Write the stream and the hash into the output tables. **This does not change the declaration.**

## Should-fix

### 4. E1 passes with probability .89, and a red there reopens the plan

At E1 the true coverage of the shown intervals is .9373 (2,400,000 simulated draws, .41 of them shown, standard error .0002). The unclipped fit covers .945 on the same draws. The design test and section 5 assume .940, for which the probability is .98.

- At 15,000 draws the absolute line passes with .87 at .937 and .90 at .9375. A red cell here is read as "the ratio picks bad draws, and the plan reopens". So the study has a chance of about .11 to reopen a sound rule.
- The paired line is safe: the loss is .008 and it passes with .99.
- The rule itself is sound here. The value is the .937 that section 2 derives for an interval at the cut.
- The pilot has the same fault on a small scale: with about 1,650 shown draws a value under .925 has probability .02 to .03.

**Smallest fix.** 25,000 draws for E1 give .99, and 30,000 give .996. A draw of E1 costs about .2 CPU-seconds, so this is under one CPU-hour. Put the shown coverage and loss of E1 in the design test as computed values. With this and the last line of the table in finding 1, the joint probability is .99 under the assumptions above. **This changes the declaration.**

### 5. D1 has no reference and does not compare with the unclipped fit

The D1 control only asks that the clipped contrast covers under .90 (study, lines 534 to 539, `against_open=False`). It has no `reference` gate. On synthetic rows in which both arms cover .80, both D1 gates pass. The claim is that the interval misses *because of the clipping*, and here nothing gated says so. The pilot does ask for a gap of .03, so the pilot and the gate also disagree.

The unclipped fit covers .935 on this law, and .931 on the draws where both levels pass (100,000 simulated draws). A few cells of a draw are empty in .009 of the draws. So a reference gate at the present size would pass with only .65.

**Smallest fix.** Use `against_open=True`. The clipped fit covers .795 on these draws, so the loss is .137 against the line of .03, and it passes with near certainty. For a reference gate, first add rows: the ratio of standard errors does not depend much on the number of rows. If no reference gate is wanted, say on the page that the unclipped fit covers .93 there. **This changes the declaration.**

### 6. The `withheld` gate does not show that the ratio withheld the interval

I checked the cause of the status in each cell. On numeric bounds the second trigger is off, because it needs a string bound (`src/cleverly/longitudinal/estimator.py`, line 6047), and no other status appeared in any clipped fit. On the cells that read a level (C1, C2, C3, C5, C6, Z1) the status can only come from the estimate's own ratio. **C4 is the exception.** It reads a contrast, and in every one of 100,000 simulated draws a level is under .95 too. A contrast takes the status of a withheld level. If the contrast's own ratio were dead, the gate would still pass: synthetic C4 rows with a ratio of 1 and the status set read "pass". The study asks for `below_cut` only on A1, for this very reason (study, lines 511 to 515).

**Smallest fix.** Ask for `below_cut` in the `withheld` gate of every cell and in the `derived` gate. It is 1.00 in C4 and D1, so it costs no probability. Nothing in the data changes. **This changes the declaration.**

### 7. One fit that raises stops the pilot for good

Nothing catches an error of a fit (pilot, lines 56 to 67 and 80 to 85).

- **Run.** I made one fit of R4 raise. The call ended with the error, the other 24 draws of such a block are lost (in my run, the other draw of a block of two), and no table was written. The second call fails at the same draw, since the seeds are fixed. `--cells` can only leave the whole cell out.
- No fit raised in about 1,000 pairs. That includes two draws of R2 with an empty cell, which gave finite numbers. So the risk is small, but the pilot is the place where it would first show. `method-benchmarking.md`, "Property fitting failures", describes what the declared run does: it records the loss and accounts for it.

**Smallest fix.** Record the draw, the arm and the error, go on, print the count for each cell, and let `decisions` return "design review" for a cell with a failure. Before the declaration, set `FAILURE_BOUND` and give each gate its rule in `PROPERTY_RULES`. The gates read coverages, shares and paired losses, for which rules exist, so nothing here blocks the registration. **The bound belongs to the declaration.**

## Nits

- **8. One word hides another.** A cell with a low reference and a red share prints only "design review", because the later rule overwrites the first (pilot, lines 107 to 122). I checked it on synthetic rows. Print all reasons. Every cell does get a decision, so none is left open. The reported cells always read "declare".
- **9. Another status would count as shown.** `withheld` is true for one status only (study, line 336). An estimate that some other status withholds would enter the shown intervals of K and E. None did in about 400 fitted pairs of K1, K3, E1 and E2. Record the status name and define "shown" as having an interval.
- **10. Shares in the design test.** It puts K1 at .91 shown, the probe at 4,000 rows. At 12,000 rows it is .990. At .91 the gate of .95 would fail, so the docstring "the shares sit far from their lines" contradicts its own table. Use .990, .986 and .996 for K1, K2 and K3, and put the shares and controls into the product.
- **11. Cost.** The plan says 27 CPU-hours. My timings on a shared machine give about 40 at the present sizes: pairs take 2.3 seconds on C1 and C3, 5.1 on C2, 2.9 on C6, about 1.4 to 2.3 on A1 at 8,000 rows and 6.4 at 32,000. The estimate must be redone after finding 1. A1 draws the same law twice, once for each estimate. One set of fits could serve both and save about 5 hours. Memory is no problem: at most 330 MB a process.
- **12. Test tier.** `tests/tiers.py` lists `cumulative_bound_rate_design` but not `cumulative_bound_omission_design`. `CLAUDE.md` asks that a new module that imports study code joins a tier list.

## Checks with no finding

- **Law and truths.** The simulated unclipped fits of `thin`, `hazard` and `grid` cover about .95 at the larger sizes against the module's truths, so these truths are right to a small part of a standard error. Positivity holds on every law. The earlier reviews checked the truths by a separate simulation, which I did not repeat.
- **C6 and K3, never piloted.** The hazard route behaves as the mean route does. On 27 new draws of C6 the ratio lies between .57 and .78, all are withheld and none has over .2% clipped. On 197 draws of K3 one is withheld, and the 5% line withholds .99.
- **Controls.** Each clipped fit loses at least .115 to its reference in truth, against a line of .03 (Z1: .10 in 57 fits, .13 to .15 in the reviews). C1, C3, C4 and C6 fail through the standard error, C5 through the bias, Z1 through raw zeros.
- **Vacuous checks.** On cell-mean laws the omitted curve has mean 0, so they test only the variance part of the ratio. C5 and E2 test the bias part, with a wrong outcome model, so both parts are covered. E1 and E2 have draws on both sides of the cut.
- **Reported cells.** R1: 27 of 27 withheld, .991 in the simulation. R2: .78 withheld, shown intervals cover .657 and the unclipped fit .658 on the same draws, as the plan says. .16 of its draws have an empty cell. R3: 27 of 27 withheld, .93 covered. R4: 60 of 147 draws hold a raw 0, and exactly these are withheld.
- **Seeds.** A seed is a SHA-256 hash of the study, the stream, the cell and the draw, so no key is another key with zeros behind it. The draw seed and the fit seed use separate bytes. Both arms share the fit seed, as they should. No cell shares draws with another, so a product of probabilities is right.
- **Sequential rule.** There is none, so no false-pass rate to check.
- **Linear remainder and nuisances.** The study claims no interval where the bound binds. No gate and no label reads a learner.
- **Comparator.** None exists, and the plan says so.
- **Red-cell reading and policy.** Section 5 declares the reading of every gate and that the study is gated.
- **Registration.** It does not exist yet, as planned. Nothing in the rows or gates prevents it.

Not checked: the reference of C2, C5, Z1 and E2 beyond the fits above, A1 at 32,000 rows beyond 6 draws, and the declared driver, which is not written.
