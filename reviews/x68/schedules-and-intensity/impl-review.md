# Implementation review: schedules-and-intensity

Reviewer: a fresh Opus medium agent, read-only, on cleverly-tmle 81741f61. Verdict: one blocking
finding, one major, four minor; the laws and truths are correct. All fixed in the next commit.

Checked and correct: the 13 dataset tests, the notebook rows of `test_documentation_runtime.py`,
the refit and registry tests, prose and link tests, ruff, ruff format and mypy. Quadrature: 40 to
80 Hermite nodes moves the schedule truths by at most 7e-15; doubling the dose nodes moves the
dose truths by at most 1.3e-12. An independent reimplementation of the cap rule and success law
on 4M rows agrees with every plan mean. `_shifted` matches `Shift.apply`; the kink is placed
correctly; the tilt normalisation, the Beta parameterisation (mean m, phi 8), the categorical
draw, seeding, the three backends and n = 0 all work. `available()` lists ate-keyed generators
only, so leaving the new laws out is correct.

| # | where | class | finding | fix |
| --- | --- | --- | --- | --- |
| 1 | `docs/api/object-index.rst` | blocking | the four new functions were missing, so `test_the_categorised_pages_and_the_object_index_agree` failed | added next to `randomized_pilot_truth` |
| 2 | dataset tests, `_no_cap` | major | dropping only the hours cap passed (3.93 SE); the shipped caps bind on about 1.5% of rows | new `TIGHT_PLANS` with caps that bind on about a third of rows: the truth matches the Monte Carlo oracle, and dropping either cap alone fails |
| 3 | `_no_schedule_step` | minor | also flipped the covariate signs | now removes only the step |
| 4 | dataset test docstring | minor | overstated the dose-draw check | reworded: the dose draw is checked through current practice |
| 5 | `schedules.py` comment | minor | "mean and standard deviation" above SD constants | "standard deviation" |
| 6 | callback | minor | "stays positive" and the written ratios unchecked | asserts the sign, the third and sixth, the eighth of the 0.17 gap, and the fifteenth |

Not a defect: the refit pin appears both as `REFIT_CELLS` and in `EXPECTED_REFIT_CELLS` until
#507 lands.
