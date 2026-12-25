**Verdict: implement.**

# X140 plan review 5

Plan: `rows/X140/plan.md` rev 5, compared with rev 4 (plans commit `39385be2`). Code: cleverly-tmle `eccc61e2`. Scope: the changed sentences of section 3 part B, section 4 and section 5, and the code they describe. Unchanged work was not reviewed again.

**Counts:** blocker 0, major 0, minor 0, nit 3.

All five findings of review 4 are closed. The new B-wide limits can be met by a correct build. The nits are small wording changes and need no new review.

## Findings of review 4

| finding | state |
| --- | --- |
| 1, the B-wide limit | closed. The mix of moves, the accepted terms, the horizons and the clock are stated. The Newton fits have their own limit. Both limits leave a margin (see below) |
| 2, the memory test | closed. A quarter and a half both hold (see below). The memory paragraph names the design |
| 3, the retention assertion | closed. The edit is named, and the new assertion is true on the test's data |
| 4, a fallback trial that wins | closed. The bound on live positions still holds by reading. Nit 1 covers a rescored pass |
| 5, details for the implementer | closed. All four are in section 3 and agree with the code. `q` has a level axis and no node axis, so only its level is cut |

## Checks

One BLAS thread, on the review machine, with the prototype of `exact_common.py`.

**B-wide, trials.** n 100,000, T 20, 5 accepted treatment terms and 30 accepted censoring terms, treatment included. I ran 3 trials of each kind and scaled their times to 20 and 20 plus one shipped solve. The panel had 40 covariates, not 100. The censoring coefficients were partly set by hand, so no large fit was needed. Every risk was equal to the shipped one.

| horizon | first trial | treatment trial | censoring trial | shipped trial | ratio, limit 0.25 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 5 | 0.71 s | 0.27 s | 0.36 s | 5.57 s | 0.08 |
| 10 | 0.89 s | 0.43 s | 0.56 s | 5.50 s | 0.12 |
| 20 | 1.28 s | 0.73 s | 0.94 s | 5.16 s | 0.19 |

The three horizons first ran side by side. Horizon 20 then ran alone, and the table gives that run. Side by side it gave 0.20.

**B-wide, fits.** n 100,000, 50 columns, 1,018,112 stacked rows. The shipped fit took 10.9 s and 12.8 s in two runs. One sweep a step plus the aliasing pass gave ratios of 0.74 and 0.76. The limit is 0.90. The coefficients were equal.

**Memory test.** T 40, horizon 5, traced peak of a trial over that of `position()`:

| n | first trial, limit 0.50 | later treatment trial, limit 0.25 | later censoring trial, limit 0.25 |
| --- | ---: | ---: | ---: |
| 400 | 0.25 | 0.07 | 0.10 |
| 2,000 | 0.25 | 0.07 | 0.11 |
| 20,000 | 0.27 | 0.05 | 0.12 |

So the test does not depend on the n it picks.

**Retention test.** I ran the test's altered rule on its own data. Four accepted moves with a restart were not the first minimum of their pass, and `rebuilt` was 4. The new assertion therefore has cases to check. The default for `full` keeps the three-number `_PathCounts` of the other test valid.

## Findings

### 1. Nit: the rescoring must skip every fallback trial, not only the winner

**Where.** Section 3, "Winner and self-check": "scored again by `position()`, without repeating the trial already built".

**Evidence.** A pass can hold several trials that needed the fallback. `position()` has scored each of them already. The text skips one trial only. Taken literally, a rescoring would call `position()` twice for the others, against the rule "no key repeats" in section 4. The result would still be right. The best fallback position is kept, so no arrays are missing.

**Fix.** Write "without repeating any trial that `position()` has already scored in the pass".

### 2. Nit: the B-wide fixture leaves a few choices open

**Where.** Section 5, row "B-wide, trials".

**Evidence.** The row does not name the arm, the branch, the start state or which covariates are accepted and tried. It also does not say whether the 30 censoring terms include the treatment term. My runs used arm 1, the full branch, the first-pass start and the first covariates. They leave a margin of about a quarter at horizon 20, so these choices should not decide the cell.

**Fix.** Name those four choices, for example the ones used here, and say whether the treatment term counts.

### 3. Nit: say what a failed fit limit drops

**Where.** Section 5: "A failed primary limit drops that part".

**Evidence.** The fit cell measures B3 alone. As written, a failure there would drop all of part B, also when every trial cell passes.

**Fix.** Add: "The fit limit decides B3 only. If it fails, B3 is dropped and the other B cells run again without it."

## Not checked

- B-wide was not run with 100 covariates, with all 40 trials, or with fitted coefficients for every term.
- All B-wide trials here stopped after 2 iterations. A design with more iterations was not timed at this size.
- The new pass code does not exist yet, so the rule for the kept fallback position was checked by reading only.
- The other acceptance cells, part A and the documentation list were not reviewed again.

## Remediation

All three nits are accepted and fixed in plan rev 5 itself; none changes the design, so no further review is due.
