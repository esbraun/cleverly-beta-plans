# X445: independent review of plan rev 1

2027-01-02, on [plan.md](plan.md) at 54fe74de and the library at c0932d07 (PR 1427's probe, before its repair). 0 blockers, 3 majors, 4 minors. The
route is right: recompute the allowance on the combined curve. The bound from the inputs' own allowances is indeed
not conservative, and the plan's algebra agrees with `_mar_bound` at `(1, -1)`. The build can start once the three majors are in the plan; no second review of the plan is needed if they go in as written.

## Majors

**1. The rule is too narrow when one risk dominates.** X441 showed that a single risk covers 89.4% when the noise of the
followers is credited twice, and added a term without that credit (`free` in `_mar_bound`). The general kernel in section 2
leaves this term to the fitted level. A contrast near one level then has X441's fault back. Own draws, in sample,
n = 2,000, a marked group of 1.2% or 0.8% of whose treated members 2% respond (risk .9, everyone else .05). Coverage and mean width:

| slopes of `ey1, ey0` | 1.2%, today | 1.2%, plan | 1.2%, with the term | 0.8%, plan | 0.8%, with the term |
| --- | --- | --- | --- | --- | --- |
| (1, .01) | 73.3% | 91.7%, .0398 | 94.6%, .0431 | 90.5%, .0328 | 94.6%, .0375 |
| (1, .1) | 74.2% | 92.2%, .0399 | 94.8%, .0432 | 90.6%, .0329 | 95.0%, .0376 |
| (1, .3) | 75.1% | 92.9%, .0412 | 95.1%, .0442 | 91.6%, .0343 | 95.0%, .0386 |
| (.7, .3) | 76.8% | 93.2%, .0299 | 95.2%, .0317 | 92.1%, .0250 | 95.1%, .0278 |
| (.5, .5) | 83.5% | 94.9%, .0265 | 95.1%, .0268 | 93.6%, .0232 | 94.4%, .0240 |
| (1, -.5) | 78.2% | 94.3%, .0436 | 95.4%, .0460 | 93.0%, .0367 | 95.4%, .0404 |
| (1, -.99) | 85.7% | 95.7%, .0529 | 95.7%, .0534 | 96.1%, .0462 | 96.4%, .0477 |

2,000 and 1,600 draws, so one standard error is about 0.5 points. The fitted risk covers 95.9% and 95.8%, the fitted difference 95.8% and 96.1%.

Change: per arm take `max(free, best / z² - C_a)`, where `free` is the largest `(_empty_radius(d, s, z, alpha) / z)² - s²` over the empty
prefixes, with the combined `d` and `s`. Use it for all slopes except the exact opposite pair, which keeps the fitted
difference's rule. Price on X441's two smooth laws (160 draws each, n = 2,000, in sample), standard error against no allowance at all, median and 95th percentile: with
ordinary overlap (1, .1) goes from 1.01 and 1.23 to 1.06 and 1.42, and (.5, .5) from 1.00 and 1.26 to 1.06 and 1.30. With moderate overlap the medians go
from 1.61 to 1.67 and from 1.55 to 1.58. Scripts: [cov.py](evidence/review/cov.py), [price.py](evidence/review/price.py).

**2. The gradient alone decides whether the allowance is there.** The plan pays a nonlinear function only for one slope or an
opposite pair, and leaves every other one without it. A finite test cannot prove linearity, so a linear function that fails it by rounding would lose
the allowance. Pay by the gradient for every function. The test then decides two things only: the form of the interval
(the fitted range and components, or a symmetric interval) and the note that a nonlinear movement is unchecked. This
is the principle of the repair in PR 1427, and it removes the plan's wait for a proof of the test. The log risk ratio built by hand still
misses often (48 of 80); the note and `ratio()` are the answer there, as the plan says.

**3. The study cannot see major 1, and it is small.** Its contrasts are the mean, (1, -.99) and (1, -.5, -.5), which pass with or without the term.

- Add (1, .1) in every law, and add X441's `small8` as a law.
- Draw 4,000 per law. The floor of 3,724 hits rejects 92% at .005; a true 94% passes with .992, against .743 with 1,800 draws.
- Keep the control (the mean in `small12` without the replay, 83.5% here). Report (1, .1) without the term as a descriptive line, since
  92% sits on the floor and cannot be a control.
- At .13 s per draw this is about 0.6 CPU-hours. Reserve 1.5.

## Minors

1. `ey_obs - ey0` without clusters differs from the fitted PAR by .0051 in its limits, not in its standard error. It belongs here, by
   the adapter of section 2, and not in PR 1427, unless that repair already goes through the adapter.
2. The two DR-TMLE standard errors are not a fault. Here `shape.py` gives .005528 and .007865, as in the plan, so the
   laptop's .005420 and .007743 come from its library versions. Let no test hold these digits; compare the two routes in one run.
3. "Three-arm" coverage splits the controls at random. Also compare one draw where the split follows the covariate, because there two
   inputs share a deciding group.
4. Keep the findings of inputs with a zero slope for X413, as planned.

## The special cases

The single level stays (range interval and its own `_empty_radius` on the logit scale). The exact opposite pair stays (fitted limits, and no
component form under fold evaluation). PAR stays with its adapter. Nothing else needs a case of its own.
