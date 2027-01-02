VERDICT: not clear, 0 blockers, 2 majors, 4 minors

Independent review of `plan-a2.md` rev 1 at plans `d89265a850a1232b30cd7840516026ff0b0abfae`, library `283c6af0`. Scripts and output: `evidence/plan-a2-review/`.

The plan is close. My own refit from 20 random starts gives its numbers: all starts agree, and the spent designs' worst
factors are 1.442, 1.185 and 1.184 (1.188 in the plan, from one start). The counts 23, 16 and 16, the table of pass probabilities
and the corner argument for screened designs hold. Each major needs a few more cells, not a new rule.

## Findings

1. **Major: one-hot designs near the lasso's limit have no fresh test** (section 2, linear lasso; section 5). The term with the binary
   share was learned on the `mixed` cells, whose binary columns are one-hot blocks. The new grid cells and tests use
   independent binary columns only. The two differ: at 501 x 320 I measure 0.24 s dense, 0.31 s independent binary and
   0.48 s one-hot. The form cannot tell the last two apart, so the gate could pass while the designs that gave the term, and that
   users' categorical data resemble, are never tested.
   Smallest fix: add fresh `mixed` tests (285 binary, 70 dense) at n = 557 and 641, and (85, 21 mid) at n = 169, lasso
   only. Each fit takes under a second. Say that the term stands for one-hot collinearity, with binary share as its proxy. The
   form itself can stay: with my ratios put into the added cells, the worst of them is 1.35 and the old one-hot cells stay
   within 0.87 to 0.95.
2. **Major: forests with mostly mid columns are priced up to 90,000 rows but tested up to 18,401** (section 5). The mid grid cells end at
   21,000 rows. The misses came from rows times mid columns, and nothing marks the fits above as extrapolated.
   I find the form plausible there: from 10,000 to 80,000 rows, time over n log n moves by at most 1.29x. That is my
   machine, not the gate. Smallest fix: one grid cell at 90,000 x 24, K = 64, and one test at 60,001 x 24, K = 96, for both
   forests. About 0.4 to 0.5 h in all. Keep the projection limit.
3. **Minor: rare outcome with mid columns has no test of its own** (section 2). The plan gives the width and rarity term to dense
   columns only. That is right as far as I can measure: at prevalence .02, mid columns take 0.83 to 0.85 of the balanced time and dense ones
   1.30 to 1.69. Add one classification test, 11,003 x 96 mid, K = 96, prevalence .04.
4. **Minor: say what the gate promises** (section 5, sensitivity). See the answer below. Add the rows for 1.45, 1.55 and 1.7.
5. **Minor: overlap with the cost build** (section 3, last bullet). The subtotal wording is already in `brief-costs.md`. Build A2 on
   the merged cost change and drop what it has done.
6. **Minor: new row counts.** Recheck that 557, 641, 169, 11,003 and 60,001 are disjoint from the grid, the spent designs and
   each other. 641 is already a test row count, so give the one-hot case 643 if keys would clash. Recompute hours and the count of tests.

## Is finding gross errors enough?

Yes, and no more repeats are needed. The declared tolerance is a factor of 1.5, and the library states a range of a factor of 3 on each
side: 1.5 for the model and 2 for other machines. A prediction that is 30% off lies inside the tolerance, so it should pass.
What counts is whether errors outside it are caught. With the observed repeat noise and a common error on all designs of a pair, a factor of
1.45 passes 19% of the time for the lasso, and a factor of 1.55 or more practically never for any pair. At a repeat SD of .10, over twice
the worst observed, 1.55 still practically never passes. One design alone at 1.7 is caught with probability .97.
More repeats would only sharpen a limit that the noise already resolves. What can escape is a kind of design that
nobody tests, so the money goes into findings 1 to 3. The docs must say "within a factor of 1.5 on the tested designs", never
"accurate" or "within 30%".

## Open questions of the plan

- Does mid work plateau? Not up to 80,000 rows in my runs. Keep the scan term.
- Is binary share causal? Mostly not: one-hot structure is. See finding 1.
- Cross-session accuracy stays unknown. SPREAD is an allowance, not a measured bound.

## Limits

I did not time on the calibration machine, run the engine captures or check every cited scikit-learn line. Weighted fits are outside
the plan's claim.

## Second reading, rev 2

VERDICT: clear. 0 blockers, 0 majors, 0 minors open. Read at plans 0c834336, changed parts only.

All six findings are met. The one-hot tests (557, 643 and 169 rows), the long mid cell and test (90,000 and 60,001 rows) and the rare mid
test (11,003 rows) are in the lists. The new row counts clash with nothing. The gate now has 25, 17 and 19 designs, 61 in all, and its
promise reads "within a factor of 1.5 on the tested designs". The projection is 9.54 hours and about USD 3.83.
One note for the builder: take the library pin and the line anchors from the merged cost change, not from b5160acf.
