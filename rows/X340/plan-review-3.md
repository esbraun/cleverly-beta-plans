# X340 plan review 3

**Verdict: amend then implement.** No finding changes the rule, the study cells or a gate. Every fix is a sentence or a test case.

Plan read: rev 3 at cleverly-beta-plans `d9bb53645d6514fc18e430d8bc3c14fe9886da1d`, against review 2 and the diff from `bac58e62`. Only the changes of rev 3 were reviewed. Code: cleverly-tmle `36e56a91`. Date: 2026-12-25.

**Counts: 0 blockers, 0 major, 3 minor, 2 nits.**

6 of the 8 findings of review 2 are closed, and 2 are closed in part. My scripts were scratch under `/tmp/x340-review3`. The settings and results are given with each number. Paths are under `src/cleverly/` unless they start with `tests/`.

## The 8 findings of review 2

| # | state | evidence |
| --- | --- | --- |
| 1 `bound_ratio` is not the deciding ratio | in part | It is stored, uses the cluster codes, takes the smallest value over repeats and is `None` where the rule does not run. It is still not the deciding ratio of a contrast that a level withholds (finding 1 below) |
| 2 selection gate | closed | The absolute line, the draws, the pilot and the second reading are in section 5. The probabilities reproduce. One gap in the pilot rule: finding 4 |
| 3 raw zeros in `excess` | in part | The second pass works on the held design. As worded it fails on two other builders (finding 2), and its comparison with 0 is exposed to rounding (finding 3) |
| 4 A1 passes without the ratio | closed | The share with $R<.95$ has its own gate at .90 |
| 5 table of tests | closed | Both rows are there, and the whole fast suite runs in CI before the implementation review |
| 6 order in `smooth_contrast` | closed | With the status set before both steps, `result.contrast()` has the support record and `reference_df` of `ate_regimen` on an unclustered fit. On a fit with 30 clusters `reference_df` agrees. The support text differs there, because the levels carry their own cluster notes. Test 11 uses an unclustered law, so it can pass |
| 7 pass probabilities | closed | Tango's limit gives .992 at 4,100 pairs (loss .005, .013 discordant) and above .999 at 6,150 |
| 8 promises without a test | closed | Test 10 covers `summary()` and `assess()`, and test 3 the cells of two `msm=` fits |

## New findings

### 1. Minor. A contrast can be withheld with `bound_ratio` at .95 or more

Section 1 says that `bound_ratio` "holds the $R$ that decided its status". Section 3 keeps the rule that a contrast takes the status of a withheld level, and section 8 names that case. The field of such a contrast holds its own $R$, which is .95 or more. `summary()` then prints a passing ratio beside a withheld status, and the reason text points to `bound_ratio`. The second trigger has the same effect under `"auto"`.

The case is common near the cut. In the draws behind the plan's own tables, this share of contrasts is withheld by a level alone:

| configuration | share | withheld by its own $R$ |
| --- | --- | --- |
| law G, a0 0, slope .3, q .3, bound .10, 8,000 rows (the fit of E2), 150 draws | .27 | .51 |
| law D, p .2, g .18, bound .04, 16,000 rows, 200 draws | .24 | .70 |
| law F, bound .12, 4,000 rows (the fit of E1), 200 draws | .17 | .69 |

On the fits of E1 and E2 the median ratio of these contrasts is .958, and the largest is .971. The number is right. What section 1 and the reason text say about it is not.

**Remediation.** Define `bound_ratio` as the estimate's own $R$. Say in section 1, the field's docstring, the reason text and the docs that a contrast or a derived estimate is also withheld when a level it reads is, and that the second trigger does not read the ratio. Have the new warning and `summary()` name the level in that case. Test 9 already builds this contrast. Add the text to it.

### 2. Minor. The second pass marks rows that a policy walk and the backward pass do not read

The new text puts 1 on "those entries", the ones with a raw probability of 0. On the held design and the path slots, `_score_block` and `_path_score_block` then multiply by `q`, so a row off the plan drops out. On a policy's own walk and on the backward panels, `q_observed()` returns ones (`longitudinal/hazard.py:706`), and the numerator or the follower indicator sits inside `inverse`. Rev 2 said that `excess` is 0 where the numerator is 0. Rev 3 dropped that clause.

I ran the pass as written on fitted states. An entry that is marked with a residual gives $R=0$.

| route | raw zeros | rows marked, as written | rows marked, times the numerator |
| --- | --- | --- | --- |
| backward pass, `always`, 3,000 rows, a stratum that is never treated, cell-mean mechanism | 306 at node 1, none on a scored row | 306 | 0 |
| policy walk, a modified policy on a binary treatment | 1, put on a row at risk with numerator 0 | 1 at each horizon | 0 |

The first case is ordinary data. If a scored row is clipped anywhere in that fit, `always` is withheld with $R=0$ although no follower has a raw 0. Test 8 asks for "a hazard fit", and a held design passes it.

**Remediation.** The array of the second pass is the builder's own numerator, or follower indicator, on the entries with a raw 0, and `rho` times that on the later sub-nodes. It is 0 elsewhere. Run the off-plan case of test 8 on the held design, a policy walk and the backward pass. For separable effects, check the two factor terms one by one and not their sum.

### 3. Minor. "Not 0" is decided by rounding when a cause has an empty cell

The score term is a difference of two running sums. Where the exact term is 0 and the residual of another cause is not, the difference can be about $10^{-17}$ in place of 0. I took two causes on a held design with 1,500 rows, no event of cause 1 in arm 1 at nodes 2 and 3 (the empty cell that the library holds at 0), and raw zeros there. The term of cause 1 at horizon 3 is exactly 0 for these rows. The pass gives a nonzero value on 306 of them, and the largest is 1.4e-17. The smallest real term, for cause 2 in the same run, is .10. The incidence of cause 1 would get $R=0$ from rounding alone, and the result could change with the platform.

**Remediation.** Compare the absolute term with a small tolerance, such as $10^{-12}$, because the array and the residuals are of order 1. Add this case to test 8, with cause 1 keeping its ratio.

### 4. Nit. The pilot rule of E1 and E2 does not say what follows "more rows"

If the unclipped fit covers under .94 in the pilot, "the law gets more rows". More rows also move $R$: in E2 the bias grows against the standard error, so the cell can leave the cut. The plan does not ask for a new pilot in this sentence. It also does not say that the first pilot is still reported. A law whose unclipped fit truly covers .940 fails this condition in about half of the pilots (.52 pass at 4,000 draws), so the case is likely.

**Remediation.** Say that the changed cell gets a new pilot with new seeds, that every pilot is reported, and that a shown coverage under .925 in any of them reopens the plan.

### 5. Nit. Test 11 compares a ratio with a counterpart that does not exist

"The same for a ratio against its library counterpart" has no object. An `LTMLE` or `SDR` fit reports levels and differences and no ratio.

**Remediation.** Compare `ratio()` with `result.contrast(..., scale="ratio")`. With the status set before both steps, the two have the same status, `reference_df` and support record on an unclustered fit.

## Checks with no finding

- **The second pass on the held design.** A raw 0 on an arm-0 row marks `never` at all three horizons and never `always`. A raw 0 at node 3 on an arm-1 row whose event was at node 1 marks nothing. A raw 0 at node 3 on an arm-1 row at risk marks `always` at horizon 3 only. The first two hold with two competing causes, and a raw 0 at nodes 2 and 3 there marks `always` from horizon 2 on.
- **Trimmed hazard fits.** `_score_block` reads `weight` and not `inverse` there, so the second pass changes nothing. A trim that moves a ratio already withholds, so no status depends on it.
- **Builders of an estimate.** `make_estimate` is called for these fits in `_estimates` and its policy-weighted copy (four calls), for `msm=` coefficients, and in `smooth_contrast`, `transform_estimate` and `ratio_contrast`. `median_estimates` builds its own. The plan names each. The restamps, `as_reported` and `with_precedent_status` use `replace()` and keep both fields. `median_derived` goes through `median_estimates`, so a derived estimate of a repeated fit gets the smallest ratio too.
- **Order.** The combined curve and the cluster codes are at hand before `_derived_support` in both functions, so the step can be placed there.
- **Sizing.** All numbers reproduce. E1 at 6,150 shown draws: .924, .982, .997 at .938, .940, .942. E2 at 8,100: .978, .997, above .999. At 6,000 draws: .655, .978, above .999 at .935, .940, .945.
- **A favourable cell.** The condition of the pilot reads only the unclipped fit on all draws, and the declared run has new draws. The shown coverage can only reopen the plan. A thin law that passes the pilot by chance (.31 at a true .938) can fail the absolute line, and this also reopens the plan. So the errors go against the rule and not for it.
- **K2.** Its contrast is withheld by a level in .035 of 200 recorded draws, close to the .05 that "rule keeps" allows. In 800 new draws the share is .014 (95% limits .007 to .024), so the gate is safe. The 0 in the table of cells counts the contrast's own ratio only.
- **Boosted trees.** The table of section 6a matches the recorded draws. Its last column counts the contrast's own ratio.
- **Other sections.** Scope, routes, tests, docs and section 8 agree with the changes, except as said in findings 1 and 2.

## Remediation, plan rev 4

All 5 findings are adopted. None is a blocker or a major, so the review loop ends here.

| finding | section changed | what |
| --- | --- | --- |
| 1 | 1, 3, 4 | `bound_ratio` is the estimate's own $R$; the warning, the reason, the docstring and `summary()` name a withheld level; test 10 |
| 2 | 3, 4 | the second pass uses the builder's numerator; test 8 runs on three hazard routes |
| 3 | 3, 4 | a tolerance of $10^{-12}$, and the empty cell in test 8 |
| 4 | 5 | a changed cell gets a new pilot with new seeds, and every pilot is reported |
| 5 | 4 | `ratio()` is compared with `result.contrast(..., scale="ratio")` |
