# Answer key and claim ledger: docs/examples/conditional-effects.ipynb (PR-b, M5)

Not committed. For the reader review in docs/development/writing-for-readers.md. The page is new,
so the ledger lists every scientific claim of the new page (there is no earlier version).

Mechanical report: PASS, 1,324 main-path words of 2,000, no dropdowns, no small tables, one
"X, not Y" (stability-reading, kept: the contrast is the point the stability ruling asks for).
Render: `python scripts/render_for_reader_review.py docs/examples/conditional-effects.ipynb
--output <dir>`.

## Quiz answers

- Q1. Which customers (by age) the retailer should send coupons to, from how the coupon's effect
  on the chance of a purchase changes with age (title, plan).
- Q2. The effect falls from about 24 points at age 20 to about 3 at 70. Targeting customers
  whose estimated gain beats the cost (ages 18 to 58) earns 0.0523 net purchases per customer,
  near the best possible 0.0546 and well above 0.0293 for a coupon to all. No confidence
  interval: the held-out checks are the evidence (title, estimate-reading, targeting-reading,
  interpret).
- Q3. The team sent coupons to big spenders, who buy more anyway, so the simple difference
  overstates the effect in every age band, most for older customers (association-reading).
- Q4. Age, spend and visits account for how coupons were assigned (no hidden confounding), every
  kind of customer had a chance of either option (overlap), well-defined treatment and no
  interference; none is checkable from these data (identify-reading, interpret).
- Q5. The `simulate_coupons(...)` line (load your data), the column names in `PointTreatment`,
  the modifier and its domain in `Modifiers`, the learners, and `COST` (code comments in data,
  identify, estimate, targeting).
- Q6. That the curve is the true curve for your data, that the rule earns the same on new
  customers, or anything general about the method from one simulated sample; also do not read
  the curve's exact values more firmly than its ranking, given the slope 0.76 (interpret,
  assessment-reading).
- Q7 (page-specific). Why can the curve be trusted to recover the age pattern when the outcome
  model is a plain logistic regression with one coupon term? Answer: the treatment model is
  right, and the correction step uses it to remove the outcome model's error
  (estimate-reading); the held-out checks then show the curve beats both a constant effect and
  the outcome model's own effect (assessment-reading).

## Claim ledger

| cell | claim | evidence |
| --- | --- | --- |
| title | effect about 24 points at 20 and 3 at 70; close to the true curve | estimate output; `check` asserts max error < 0.04 |
| title, targeting-reading | rule 0.0523, best 0.0546, all 0.0293 net purchases per customer | targeting output; `check` asserts rule > 0.9 best and > 1.5 all |
| plan | the quantity is the CATE given age | `ConditionalContrast(Modifiers(["age"]))` |
| data-reading | true effect from about 24 points (youngest) to under 2 after 65, independent of spend and visits | `true_uplift`: 0.242 at 18, 0.019 at 65 |
| association-reading | coupon customers spent more (0.579 vs 0.390); simple differences overstate (0.328 vs 0.224; 0.120 vs 0.009) | association output; `check` asserts gap > 0.05 in every band |
| identify-reading | three conditions printed, none checkable; overlap among the 5 further conditions | identify output |
| estimate-heading | EP method description: cross-fitted models, one weighted regression on smooth functions of age, CV chooses the number | `ep.py` module docstring; tech ref "The EP learner" |
| estimate-reading | 0.239 vs 0.239 at 20; 0.030 vs 0.011 at 70; high between 50 and 70; one function chosen | estimate output; `check` asserts `chosen == 1`, monotone |
| estimate-reading | outcome model has one coupon term; the right treatment model lets the correction recover the curve | simulation: logistic treatment model in spend and age is the true one; EPL Theorem 3 (DR) |
| estimate-reading | no interval because no theory gives one; experimental because CV size is outside the theory and no study has run | R1 refusal text; `ep_status` |
| assessment-reading | slope 0.76 means differences too large on average | `calibration()` docstring (line of D on (1, prediction)); `check` asserts 0.5 < slope < 1 |
| assessment-reading | curve error lowest (-0.0197 vs -0.0147, -0.0167); negative because a common term is dropped | assessment output; risk = E(theta - tau)^2 - E tau^2 |
| targeting-reading | ages 18 to 58, 64%; stops late because the curve runs high in the fifties | targeting output; estimate output at 50 and 60 |
| trial-reading | RR from 1.03 to 0.48 (true 0.45); slope 0.89; randomized so the treatment model is right | trial output; `check` asserts max error < 0.15 and 0.7 < slope < 1.3 |
| interpret | rule under about 58 earns almost the best and nearly twice the coupon-for-all gain | 0.0523 / 0.0293 = 1.78 |
| method-evidence | no study has run; three studies declared; tests check the correction exactly on small populations | `tests/unit/test_ep_exact.py`; tech ref status section |
| stability-reading | 0.208, below the 0.5 warning; split sensitivity, not sampling noise | stability output (slow tier); `check_refits` asserts < 0.3; ruling round 3 |

## Not done here

The persona review (a fresh reviewer per round, reader's view only) and the accuracy review
(a second reviewer with repository access) need reviewers that did not write the page. This
implementer cannot start subagents, so those two rounds are left to the coordinator.
