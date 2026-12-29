# X349 scope

**Problem.** A coefficient or contrast of a working model loses its interval when it reads a silent cell at all, however little of its variance lies there. A silent cell is one whose observed outcomes are all equal. An average over many modifier cells reads every cell, so with a rare outcome it is nearly always withheld, although its interval covers.

Found by [X343](../../archive/closed/2026-12-29-X343.md), whose measurement is kept in [x343-probe.md](x343-probe.md). `LTMLE(msm=)` with an identity link, 600 rows, risk .05, two binary modifiers and a model saturated over regimen and modifiers. Main shows the average effect in 43 of 299 fits, and the 256 withheld intervals cover .953. X343 withholds only when more than a tenth of the variance lies in silent rows, for the coefficients it adds. It leaves this rule alone, because relaxing it shows intervals that are withheld today.

**Where.** `Unread.loads` in `src/cleverly/inference/_projection_leverage.py` for longitudinal models, for the cells that `constant_cells` finds, and `_coefficients_on_constant_cells` in `src/cleverly/estimators/tmle.py` for point models.

**Not to relax.** Separated cells under a logit or log link: the coefficient has no finite value there, so any loading counts. Cells with no row at all: the error there is a bias.

**First step.** Compare the two rules on saturated models under the identity link, for a yes/no outcome and a cost, after X343 is on main. X345 adds a status by the same "any loading" rule and must be read with it.

**Severity.** Not set: no interval is wrong, but good ones are missing.
