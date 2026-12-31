# X388 independent plan review check

**Amendments accepted. Ready to build** against cleverly-tmle `f692d5fe2474410363e82ca6718dda70aaa77f76`. Python 3.13, NumPy 2.5.5, one numerical thread. The [decision](decision.md) covers equality and bootstrap selection. Study disposition is closed.

| Finding | Verdict and measurement | Rev 2 |
| --- | --- | --- |
| B1 | Confirmed. [References](probes/references.py) reduced false exact point slopes from 20/20 to 0/20 at 1e12. Seed 1 gives .5388144594 per SD. Both readers falsely zeroed the intercept at 1e-12 and the slope at 1e12. | Test rows in column-length units, separately per horizon. All 7 codings agree for each reader. |
| M1 | Confirmed. [a1](independent-review/a1.py), [a3](independent-review/a3.py) at 45000.13+Z, n=60000 gave 6.415e-8 coefficient error and .68455% slope SE error. [c1](independent-review/c1.py) found 905/3771 raw design passes with failing solve Gram, maximum mapped move 1.211e-9. | Select refinement locally. No carried state or QR fit path. |
| Minor 1 | Confirmed. [px](independent-review/px.py) with two folds, six codings, no extra training rescale, max coefficient error 1.7e-10 and curve gap 6.2e-8. | Scale features before products. Keep fold regressions and estimated moment solve. |
| Minor 2 | Confirmed. [a3](independent-review/a3.py) gave scaled reciprocal conditions 7.9e-13, 8.0e-11, 5.7e-13 for quadratic kelvin, birth and calendar year, .28 after centering. | Preserve refusal. Add centering advice to error and docs. |
| Minor 3 | Confirmed. [a2](independent-review/a2.py) with a:V refused the weighted log sample at 20000.13 while logit seed 388 passed there and failed at 45000.13. | Give no single distance in the docs. |
| Minor 4 | Confirmed. [g1](independent-review/g1.py) over 5 links or scales × 7 codings had maximum per-SD slope and curve gaps 1.5e-8 and 1.2e-6. | Name all five independent solves in the route table and leave them alone. |

## Counterexamples sought

[Challenge](probes/challenge.py) compared the simpler solve and weighted QR on the same rows. Seed 3988, n=9 and 960, lognormal and zero weights, unequal cell weights, groups modulo 17, identity, log and logit, including reversed units. Both converged in 33/33 admitted cases. At 49999+Z the scaled reciprocal condition was 9.75e-11 for nine rows and 1.058e-10 for 960. The three rejected cases failed admission before comparing solves. The simpler maximum mapped coefficient error was 2.55e-12 and relative cluster-sum SD error 2.1e-6. The 61-tile hard law missed by 1.82e-12. Weighted log ratio, log and logit on the known law missed by at most 1.71e-14.

A public fit with 612 rows, 17 clusters, a 12-row stratum, weights including zeros and an interaction kept the same withholding status with both methods. Across codings the simpler stratum slopes moved by less than 8e-14 and the diagnostic SE by less than 2e-7. Law Q with three folds at 315−.75Z had coefficient/curve gaps 2.47e-11/9.63e-9 versus 1.75e-11/6.29e-9 with QR. Negative scales −1e±12 passed too. No fit failed its control where QR passed. The recoded kelvin hazard curve gap was 2.2e-7 here, larger than the review's 7e-8. Keep the original unit-law derivative test and a separate mapped hazard comparison. The single-split CV option of a2 was refused at configuration. With four folds and two repeats the largest estimate or endpoint move across the three ordinary origins and 1e±12 was 2.2e-10 SE. The [fold fixture](probes/refits.py) succeeded, and the stratum recovered 24 draws, leaving 18/60 failures and matching interval and contrast [.537127, 1.276503].

## Zero and constant checks

Searched `src/cleverly` for exact zero, constant, loading, relative maximum, `ptp`, `isclose` and `allclose` tests and traced projection consumers.

- One further false statement reproduced. `msm.py:2594` accepts a binary modifier at 1e-12 as constant. At 1e-13 the fitted continuous example had maximum design gap 3.426e-13 and per-SD slope .45458. `working_model_means` returned [.185997, .418382] from the first row while unit 1 raised the correct capability error. Requiring actual equality restored the capability error.
- `estimators/tmle.py:13395` compares within each inverse row. `_model_scope.py` scales by column and compares within term. `estimators/_projection_rank.py:449-472` uses exact extrema and equality. `inference/_projection_leverage.py:2103` normalizes columns, and `inference/_silent_outcomes.py:194,405` compares whitened rows or a single contrast. Keep these.
- `longitudinal/_prefix.py:441,555` has component floors covered by scaling before products. `effect_modification.py:694` checks a named intercept or closeness to one within one column for labeling and heterogeneity. It does not compare terms in different units. `validation/refute.py:1752` checks one negative control. Leave both outside this rank repair.
- In the placebo diagnostic alone, solving the scaled rounded Gram lost the genuine a and a:V zeros at 310±.5. Using the weighted triangular factor as in [m1](independent-review/m1.py) recovered both. This diagnostic tests an operator with many right-hand sides. The fit still uses the simpler solve. On the public 20-draw placebo at 1e12 the incorrect t statistic +62.31 gave way to a computed reference of 5.3881e-13 and no verdict.

## Reproduction

Put absolute `tmle/src` and `tmle` first on PYTHONPATH and disable bytecode. From the shared parent run [amend.py](probes/amend.py) with each argument list below. It applies [simpler.patch](independent-review/simpler.patch) in memory only in simple mode. For the refit check import and call `refits.run()` under that same patch before the old trial installs its own changes.

- `simple a3 c1 g1 a1 px a2`
- `simple references challenge`
- `qr challenge`

These are numerical probes. Full suite, production mask restoration, all-cause replay and the final build tests remain for implementation. No study count or rerun.
