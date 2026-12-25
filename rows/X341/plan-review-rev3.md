# X341 plan review of rev 3

**Verdict: implement.** All eight fixes are right in substance. What is left is wording in three places and one test case to name. None of it changes the rule, the rows or the code to write, so no further review is needed.

Read: the change from rev 2 to rev 3 (plans commits `352fcaaf` to `28b2440f`), the parts of plan.md that it touches, and the code at cleverly-tmle `d17551ff`. `interp` as in the plan.

| blocker | major | minor | nit |
| ---: | ---: | ---: | ---: |
| 0 | 0 | 2 | 2 |

## The eight fixes

| # | finding of the last review | fixed? |
| --- | --- | --- |
| 1 | a sentence about the marginal bound | Yes. `sensitivity.md:519` stands under the worst-case bounds and stays. `:579` is about the tilt and changes for the outcome model. `:491-496` is about the omitted-variable limits and gains the rule. The closing search leaves the other tools alone |
| 2 | the reference curve | Yes. The curve is right, and the new numbers match the file. How finding 5 reads them needs a change (finding 1 below) |
| 3 | the note on a bound | Yes. Both notes read correctly after each clause that can occur in them. One reader is still not named (finding 3 below) |
| 4 | `check_scope_containment` | Yes. The field stays out of `axes`, for the right reason, and section 4 checks every row that has it |
| 5 | three theory sentences | Yes in sections 1 and 2. The opening summary keeps the old wording (finding 4 below) |
| 6 | the default library | Yes, in sections 7 and 9 |
| 7 | two numbers | Yes. The forest drifts by .3846. The largest coverage errors in the table are .005, .010, .018, .027 and .041 at 4,000, 1,000, 400, 75 to 100 and 60 draws |
| 8 | two tests | Yes. Both are named in section 4 |

## New findings

### 1. Minor. With the new draws, "no clear shortfall" and "inside the study's band" say too much

Finding 5 gives .923 and .930 with an error of .009. These are 3.0 and 2.3 errors below .95. At the default strength the same fits cover .946 and .951. The 517 fits of rev 2 left this open; the 874 fits do not. The study's rule for its band is that the *interval* of the coverage lies inside .92 to .98 (`ovb-limit-plain.md:169`). About .923 a 95% interval runs from .906 to .941, so only the point is inside.

Section 1 repeats the claim: "A shortfall is measured for the `plain` rows only", and neither the learned-rule nor the tilt rows have "shown a clear shortfall". The decision does not depend on this. The rows lose the license either way, and the new numbers support that better.

**Fix.** In finding 5 write "the bias and a small shortfall on one law": S1 covers .945 at both ends, and X328's law covers .923 and .930, about .02 to .03 low, with the point inside .92 to .98 and its interval not. In section 1 write that a large shortfall is measured for the `plain` rows, a small one on one law for a learned rule, and none for the tilt. Any docs text taken from these sentences follows the same words.

### 2. Minor. The plan does not say that a quarter of the learned-rule fits have no limits

The rerun has 1,160 draws, and 874 of them have limits at the measured strength. In 284 the package withholds both limits, in the two I ran again because nu^2 of some fold is within 2 standard errors of 0. In 2 more draws it refuses the bound. The plan gives "874 licensed fits" alone.

The fits left out are not like the others. Over all 1,158 fits with a bound the ends move in by .35 and .39 SE, against .22 and .23 among the 874. So the shift in finding 5 is that of the fits that print limits, not of the bound in general.

**Fix.** Add to finding 5: "of 1,160 draws; in 284 the package withholds the limits (where nu^2 of a fold is too close to 0), and in 2 it refuses the bound. Over all 1,158 bounds the ends move in by .35 and .39 SE". `summarize.py` can stay as it is if the header of the file states the count.

### 3. Nit. One reader of the new cause is not named

`_tipping_qualification` (`src/cleverly/assessment.py:6073`) also prints `CROWDING_CLAUSES`. It takes the new kinds without a change in code. Its test, `test_the_tipping_row_names_the_covariates` in `test_crowded_fits_registry.py`, covers one kind only. The file is on the list of section 4, but the case is not.

**Fix.** Add to the tilt line of the table in section 4: the tipping row of the same fit names `flexible_outcome`.

### 4. Nit. The opening summary keeps the wording that section 1 corrected

It says that "a row covers a fit only when the model whose squared error its interval carries has a column count". The plug-in row counts the treatment model for a first-order term, as section 2 now says. The last clause but one of "Why the nuisance standard allows it" ("only to the models whose square is in the interval") has the same fault.

**Fix.** In both places write "the models that the row names (section 1)".

## Checks

1. **The curve.** For each row the residual term, the plug-in term and the moment of nu^2 now read the rule of the row's own fold. That rule is 0 or 1, so `own / g` equals the square that stood there before. The mean over the folds stays in `lost` and `nu`, which define the target. The point estimate drifts by -.010 SE (error .007) over 1,160 fits, against -.198 with the old curve.
2. **The raw file.** Four seeds run again, two of them with withheld limits, repeat the file exactly. Its first 664 draws give .925 and .921 over 517 fits, as before. `summarize.py` on the raw files gives a byte-identical `summary.csv`.
3. **The numbers.** Ends +.221 and -.229 (errors .011 and .012), coverage .923 and .930 (error .009), 874 fits, all licensed. The estimate is off by .00 among those 874.
4. **The three kinds.** They are enough: over the rows with the cap, `counted_models` holds the treatment, the intermediate or the outcome, and no row holds the response. No fixed text for "flexible" alone is left in the plan. The readers of a cause are `_crowding_fault`, `studied_tilts`, the tilt's summary note, `_tipping_qualification`, `limit_cause_clauses` with its two users, and `_limit_notes`. All but one are named. The two clauses that change their words are held by tests through the constant, so no test text breaks.
5. **The tests.** `flexible_treatment` and `flexible_intermediate` have a witness on a bound, and `flexible_outcome` on a tilt and through the optimal rule. The line "each kind, alone" covers the rest.

## Not checked

The parts of the plan that rev 3 did not touch, the full test suite, the docs build, the notebooks, and any code of the change, which does not exist yet. No long simulation was run.

## Remediation

All four are fixed in the plan as proposed: finding 5, sections 1 and 4, "In short" and the paragraph on the nuisance standard. `row.md` is current.
