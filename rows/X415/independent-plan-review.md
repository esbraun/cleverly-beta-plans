# X415: independent review of plan rev 1

**Verdict: amend, then implement.** 0 blockers, 2 majors, 5 minors. Read at plans `7eed5785`, code at cleverly-tmle `ab7b9df6`.

The plan's own numbers reproduce: every pair of `probes/check.py`, including the X410 failure on the fourth shuffle. The targeted cells for X382,
X388, X356, X381 and X410 are right and can stay as written. I did not rerun the three isolated reversions, which the build must repeat anyway.

The scripts are in [independent-review/](independent-review/), all seeded. Run them with cleverly-tmle's `src`, its root, `probes/` and that
folder on `PYTHONPATH`, and one numerical thread.

## Majors

**1. The one change that every estimator gets cannot fail because of the estimator.** B casts a 0/1 column to bool. The data container turns it back
into the same floats before any estimator code runs. `inert.py` hashed the inputs of every linear, logistic, GLM and Cox learner fit: they are
byte-identical on **28 of 28 routes** (462 fits for DR-TMLE alone), and the prototype's gap is exactly 0 on all 28. So for the 21 routes that get B alone, and
for the two that add one targeted pair or T, the battery tests little but the container. Scope asks for the listed changes on each public estimator, with a reason where one is left out.

The plan leaves the other cells out to avoid "arbitrary refits of scale-sensitive learners or randomized histories". Nearly all of them can be made fair:

| change | result on the routes the plan skips |
| --- | --- |
| S, shuffle inside cells of (every fold drawn at full n, every 0/1 column), library unpatched (`cell.py`, `sdr.py`) | 25 routes agree to 2e-8 SE or better, cross-fitted ones included. `gformula` differs by .034 SE: it simulates histories by row position. I did not run `curve_projection` |
| W, weights times 7 (`wide.py`, `sdr.py`) | agrees to 1e-8 SE on every route that takes weights. `survival_drtmle`, `atmle` and mediation refuse weights on both sides; the two continuous-time classes have no weight argument |
| Z, add 60 rows of weight 0 (`wide.py`) | points agree to 5e-9 SE with unpenalized learners, except dose response (finding 2), `survival_ctmle` (4e-4, its inner selection folds move) and the direct Riesz fit (below) |
| U, every covariate to 3 + 8W with standardized learners | agrees to 1e-7 SE, except where the covariate is also part of the declared rule, domain or basis (`analytic_regimen`, `curve_ep`, the blip intercept; the blip slope maps back) and `continuous_longitudinal`, whose default learners are penalized |
| Y to 7 + 4Y, and arms renamed to a, b (`y.py`) | exact on ordinary, ordered CTMLE and `atmle`; renaming is also exact on IPTW, DR-TMLE and both Riesz engines |
| continuous longitudinal: time times 8, and rows reversed inside each person (`clt.py`) | both exactly 0 |

The S, W, Z and U pairs for all routes but the two slowest groups took 43 s in total, so the CI budget is no obstacle.

*Smallest fix.* Replace B as the common change by S, W, Z and U wherever the table above allows, plus Y and A on continuous outcomes and named arms. Keep B for
one route per data container. Give each cell left out its reason in the table, in the test module, not only in the plan. S in CI needs no patch:
read the base fit's folds, reverse inside each cell, and assert that the second fit realizes the same folds by person.
Add the direct Riesz engine (`fit_direct_ate`) as its own row, because it has its own solver, dictionary scaling and penalty. U, W and renaming pass there.
S moves it .022 SE and Z .16 SE in my probe. I did not find out why: its inner folds are positional, and its penalty reads the row count. Explain both before choosing between a reason and a row.

**2. The battery as planned misses a wrong result that is on main today.** The plan reports "no new defect". Cell Z on dose response finds one: rows of weight 0
move the bin edges of the treatment density, because `bin_edges` takes unweighted quantiles (`learners/density.py:332`, called at
`estimators/dose_response.py:1914`). Adding 60 such rows to 500, in sample, 20 bins, unpenalized learners
([script](../X421/evidence/weight_zero_edges.py)):

| | largest move of a point | largest change of a standard error |
| --- | --- | --- |
| as shipped, 8 seeds of 8 | .012 to .235 SE | 2.4% to 14.8% |
| edges from rows of positive weight | 6e-6 SE or less | .01% (the n factor) |

It is now [X421](../X421/scope.md). *Fix here:* add the cell as a known failure that names X421. Do not repair it in this row.

## Minors

3. **X410's exception can go stale silently.** "If equal, pass and report" reports nothing, because a passing test is not read. Assert instead that at least one
   of the eight shuffles (four per recursion) still fails. When X410 lands that assertion fails and the entry goes.
4. **Learners for Z must be unpenalized.** scikit-learn's penalty is relative to the summed weight, and the library rescales weights to the row count, so a default logistic fit moves
   by 2e-4 to 1e-2 SE when rows of weight 0 are added. Use `C=np.inf` and a tight `tol`. The n to k correction of section 4 holds: for SDR it closes to 2e-15.
5. **Weights must not be whole numbers.** With `1 + i % 3` the library warns that the weights look like counts. Adding rows of weight 0 turns that warning off, and the warning comparison
   then fails for a reason that has nothing to do with the cell. Use for example 1.05, 1.35, 1.65.
6. **AdaptiveIPTW under Y.** Adding a constant to Y moves the ATE by 5e-4 (100: 6e-4), about .003 SE; a factor alone moves nothing (`iptw_shift.py`). The likely cause is the stopping rule, which compares
   the score with a scale that includes the level of Y. Fit that cell with a tight `tol`; if the gap stays, it needs a row.
7. **Strategies share a method but not their code.** The 28 routes leave eight collaborative engine tags uncovered (derivative, discrete, greedy, lasso, learners and three `oat` forms). The pinned engine set is
   right; list these eight beside it as reasons, or give S and W to the cheap ones.

## Checks with no finding

- All the code locators I opened in the plan (20) exist and say what it uses them for.
- The guard: over the 28 B builders, `universe()` leaves no method and no result class uncovered.
- Tolerance: 1e-6 SE has room. The widest clean gap in the added cells is 7e-8 SE (SDR under U).
- Rule, theory, studies, plots, docs: the row changes no estimator and runs no study.

## Open questions of the plan

- Wait for X413? No. Proceed on the base contract and switch when the labels retire.

## Next

Amend once: the table, the new cells and their reasons, X421 and the minors. I read only the amendment. If building the added cells finds another mismatch, it gets
its own row with severity and script, as the scope says.

# Second reading: rev 2

**Verdict: clear. Build it.** Read at plans main `a65a86bc2`, the amendment only. 0 blockers, 0 majors, 3 minors for the builder, none of which needs another revision.

All seven findings are answered. `amend.py` reproduces the numbers I checked: +.000313 for IPTW, +9.56e-6 (.000134 SE) for DR-TMLE, -.0189 SE for direct Riesz, and 3e-16 with a fixed dictionary. My explanation of finding 6 was wrong and the plan's is right:
the tilt direction depends on the origin. Following subjects by recorded folds is sound, because the test asserts the realized assignments and changes no generator.

**Rows.** IPTW's origin is [X422](../X422/scope.md), S3. The DR-TMLE stop and the direct dictionary are one row, [X423](../X423/scope.md), S3. Use these numbers in the strict entries.

**For the builder**

1. X410's entry allows a mismatch on order 4 only. Which order hits the tie can depend on the last bit of a sum, so on another numpy the entry would fail for no reason. Allow any of the four orders, still with a smaller SE, nested limits and
   at least one mismatch.
2. The windows of the other strict entries are narrow, above all DR-TMLE's 8e-6 to 11e-6 and IPTW's 2e-6. Keep the sign and an upper bound, take as lower bound ten times the cell's allowance (for the
   withheld IPTW points, 1e-5 absolute), and drop the rest. A repair still shows as a strict XPASS.
3. If X421 merges before this module, leave its entry out and keep the cell as an ordinary one.
