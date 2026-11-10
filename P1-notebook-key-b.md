# Answer key and claim ledger: docs/examples/conditional-effects.ipynb (PR-b, M5), round 4 final

Not committed. This file is for the reader review in docs/development/writing-for-readers.md. The
page is new, so the ledger lists every claim on it.

Round 4 is commit 2172efe5 on p1-prb. It is a separate commit, so it can be dropped.

- **The change:** the coupon sample goes from 2,000 to 8,000 customers, and the round-3 findings are fixed.
- **Fit time:** the notebook runs in about 60 s, and the slow test in about 55 s.
- **Mechanical report:** PASS, 1,981 main-path words of 2,000.
  - One dropdown (the further conditions).
  - No small tables.
  - One "X, not Y", in stability-reading (kept).
- **Render:** scratchpad/nb-review/round4/.

Round 4 final is commit e8eb5d64, pushed to origin claude/p1-prb. It is at 1,995 main-path words, and its render is in scratchpad/nb-review/round4/final/.

Every number in the prose is in a stored output, with three exceptions that `UNPRINTED_DECIMALS` declares and the callback recomputes:
- 1.5 and 1.6, the curve divided by the truth at ages 51 and 56;
- 0.1, the robust standard error of the calibration slope.

The integer claims are checked too:
- the break-even age 51 is now printed (targeting);
- "under 2 after 65" rests on the printed true effect at 65, 0.019 (data);
- "2 points", "3 points" and "20%" are recomputed in `_check_assessment`.

## Quiz answers

- **Q1.** Which customers, by age, the retailer should send coupons to. The page answers it from how the coupon's effect on the chance of a purchase changes with age (title, plan).
- **Q2.** The effect falls from about 27 points at age 20 to under 1 point at 70. The truth runs from 24 to 1, so up to age 60 the curve runs 2 to 4 points high.
  - Rule: coupons for customers up to about 56 (62%).
  - Uncertainty: a rule learned on half the customers (up to 54) and scored on the other half earns 0.071 net purchases per customer, with a 95% interval of 0.046 to 0.096. The true value on that half, 0.053, is inside the interval.
  - In the simulation the full-data rule earns 0.0529, against 0.0543 for the best rule and 0.0286 for a coupon to everyone.
  - The decision rests on no hidden confounding. Both fits are labelled experimental, and the curve has no interval.
  - Before rolling out, run a randomized holdout (title, estimate-reading, targeting-reading, score-reading, interpret).
- **Q3.** The team sent more coupons to big spenders, who buy more anyway (and slightly more to older customers, whose buying does not depend on age).
  - The simple difference overstates the effect in every band: 0.350 against 0.224 for the youngest, 0.082 against 0.009 for the oldest.
  - It matters most for older customers, whose true effect is near zero (plan, association-reading).
- **Q4.** The conditions:
  - no hidden confounding, including that the coupon did not change the adjusted-for columns (cannot be checked);
  - overlap (can be shown but not proven; predicted chances 0.16 to 0.90, and values near 0 or 1 would be a warning);
  - well-defined treatment and no interference (cannot be checked; a coupon shared in a household breaks no interference);
  - method conditions not in the printed table: either the treatment model or the outcome model is right (double robustness; the data cannot confirm it; here the treatment model is right because assignment is logistic in spend and age), and the effect is smooth in age.

  The dropdown covers the other further conditions: three hold by construction, and "functions fixed before the fit" fails because cross-validation chooses the number of waves. That failure is one reason the fit is experimental (`summary(detail="full")`).
- **Q5.** What to change for your own data:
  - the data load, dropping the `true_uplift` lines;
  - the age bands;
  - the `PointTreatment` columns and the `Modifiers` domain;
  - the learners;
  - `COST`;
  - the `ages` and `grid` ranges.

  To score the rule, use the `score` cell: fit and pick the cutoff on one half, then run `RegimeContrast` of `Rule` against `Static(0)` on the other half and subtract the cost. A randomized holdout is the final check.
- **Q6.** Do not conclude any of these:
  - that the curve is the true curve for your data;
  - that the rule earns the same on new customers;
  - anything general about the method;
  - that the curve's exact values are precise (it runs 2 to 4 points high);
  - that the held-out score checks the confounding condition;
  - that the stability number is evidence against sampling noise;
  - that the method has been validated.
- **Q7 (page-specific).** Why can the curve recover the age pattern when the outcome model gives the coupon one shared coefficient?
  - The correction removes, on average, the part of the effect the outcome model missed, as long as the treatment model is right.
  - It refits the outcome model on the log-odds scale with an extra term in smooth functions of age (added for "with coupon", subtracted for "without"). The term is chosen so that the prediction errors balance along each function.
  - Each error is weighted by one over the chance of the option the customer got, plus for coupon customers and minus for the rest.
  - The treatment model is right here because assignment is logistic in spend and age.
  - The held-out errors read the curve clearly ahead of a constant effect and of the outcome model's smoothed effect (estimate-heading, identify-reading, assessment-reading).

## Claim ledger

| cell | claim | evidence |
| --- | --- | --- |
| title, estimate-reading | about 27 points at 20, under 1 at 70; truth 24 and 1; 2 to 4 points high up to 60; falls a little too steeply, slightly low after 70; the dip below zero at 80 is noise, read as zero | estimate output; `check`: monotone, gap in (0.02, 0.04) for ages up to 60, \|curve at 70\| < 0.01, curve at 80 < 0 |
| title, interpret | rule up to about 56 (targeted ages 18 to 56), 62% | targeting output; `check`: max targeted age in (55, 57) |
| title | rests on no hidden confounding; experimental because the theory does not cover how the shape is chosen, no study, no interval | `status_reason`; tech ref status section; `check`: status, inference_status, sieve mode cv |
| title, score-reading, interpret | half-split rule up to 54: estimated net 0.071, 95% interval 0.046 to 0.096; the only uncertainty measure for the decision | score output; `check`: cutoff in (50, 58), lower bound > 0, covers the truth |
| title, targeting | net = rise − 0.08 | definition; targeting code |
| setup-heading | a rerun prints the same numbers | every fit sets `random_state`; the execution stamp |
| plan | more coupons to big spenders, slightly more to older customers; big spenders buy more anyway | `simulate_coupons`: assignment logit −1 + 2.5 spend + 0.02 (age − 50); buying 0.15 + 0.4 spend + 0.02 visits |
| plan | the quantity is the CATE given age | `ConditionalContrast(Modifiers(["age"]))` |
| data-heading | 8,000 simulated customers | data output |
| data-reading | true effect from about 24 points to under 2 after 65, independent of spend and visits | `true_uplift`: 0.242 at 18, 0.019 at 65 |
| association-reading | spend 0.579 against 0.389; simple differences 0.350 against 0.224 and 0.082 against 0.009 | association output; `check`: gap > 0.05 in every band, oldest simple difference > 0.05 |
| identify-heading | `PointTreatment`: one treatment given once and one outcome after it; `ConditionalContrast` is the difference in purchase chance by age; `identify` returns the conditions and methods | docstrings; identify output |
| identify-reading | "unit" is a customer; "covariates" are the adjusted-for columns | identify output wording |
| identify-reading | no hidden confounding (with "not changed by the coupon") cannot be checked; household example | identify output condition text |
| identify-reading | overlap: chances 0.16 to 0.90; near 0 or 1 would be a warning | estimate output (`support().propensity_quantiles`); `check`: min > 0.1, max < 0.95 |
| identify-reading (dropdown) | overlap plus three conditions that hold by construction; "fixed before the fit" fails under a CV-chosen size and is one reason for the experimental label | `summary(detail="full")` Assumptions; `curve.sieve.mode == "cv"`; `status_reason` |
| identify-reading | either model right (double robustness), a method condition not in the table and not checkable from the data; the treatment model is right here; flexible learners are safer | EPL Theorem 3; logistic assignment in spend and age |
| identify-reading | smooth effect: a jump would be smoothed | sieve of cosines on the domain |
| estimate-heading | the outcome model alone gives an effect for each customer, and if that model is wrong, so is the effect | the plug-in effect is a function of the outcome model only |
| estimate-reading | the correction recovers the pattern because the treatment model matches how coupons were assigned | logistic assignment in spend and age; EPL Theorem 3 |
| estimate-heading | rows predicted by models trained without them, so a flexible model cannot score itself on memorized rows | cross-fitting in the nuisance fit |
| estimate-heading | correction: removes on average the part missed when the treatment model is right; extra term added to the coupon log-odds and subtracted from the no-coupon log-odds; errors weighted by 1/g of the observed option, plus and minus, balanced along each function; curve = refitted effect smoothed over age | `ep.py` docstring steps 2 and 3; EPL Theorem 3; `test_ep_exact.py` |
| estimate-heading | cosine waves; the first falls once over 18 to 80; the sieve is the set on offer; CV chooses how many | `Cosine` docstring; `Sieve.default`; `check`: `chosen == 1` |
| estimate (code comment) | out-of-fold predictions keep a flexible learner honest | cross-fitting |
| estimate-reading | one shared coupon coefficient misses the age pattern; the correction recovers it | outcome model is logistic with main terms; estimate output |
| estimate-reading | experimental (theory, no study); no interval; TMLE (targeted maximum likelihood estimation) on a line gives an interval for the closest straight line, and that interval is also experimental until its study runs | `status_reason`; user guide "What the curve estimates" and its status (coverage study declared, not run); tech ref ("every projection fit reads experimental") |
| assessment-heading | stand-in = outcome model's effect + weighted error for coupon customers, − for the rest; right on average when either model is right; folds | `effect_curves._pseudo_outcomes`; assessment output folds 5 |
| assessment-reading | intercept 0.008, slope 0.94; groups within 2 points of their stand-ins; too coarse at this size to see 3 to 4 point errors (group stand-in SE about 3 points, slope SE about 0.1); the curve is in fact about 20% too steep from 20 to 80; how to read a slope on real data | assessment output; `check`: slope in (0.85, 1.05), max group gap < 0.02, robust slope SE in (0.07, 0.15), group SEs in (0.02, 0.04), drop ratio (curve over truth, 20 to 80) in (1.15, 1.25); accuracy review round 4 `acc4.py` (truth slope 0.85) |
| assessment-reading | the curve reads clearly lower than constant and t_learner (smoothed the same way); dr_learner about the same; a common term is dropped; point readings | assessment output; `_risk` omits E τ²; `risk_comparison` uses `curve.model.design`; `check`: order, t − curve > 0.005, \|curve − dr\| < 0.001 |
| targeting-heading | $50 profit and a $4 coupon give 0.08 | 4 / 50 |
| targeting | COST comment: set from your own coupon cost over the profit per purchase | 4 / 50 |
| targeting-reading | almost all of the best gain, much more than for everyone; true break-even about 51 (printed); 1.5 to 1.6 times the truth from 51 to 56 | targeting output; `check`: rule > 0.95 × best, > 1.7 × all, break-even in (50.5, 51.5), ratios at 51 and 56 ≈ (1.5, 1.6); `UNPRINTED_DECIMALS` |
| targeting-reading, score | oldest age above the cost assumes the effect falls; `RegimeContrast` of a `Rule` against `Static(0)`; a regime is a plan for who gets the coupon; net with an interval | estimands guide "Known regimes"; score code |
| score (code comments) | `rule_kind="known"`: fixed before this fit, which the split makes true; psi is the estimate, support its status | estimands guide; `to_frame` columns |
| score-reading | one wave again; cutoff 54, close to 56; net 0.071 (0.046 to 0.096); truth 0.053 inside; experimental because no validation study covers this rule fit, with the interval computed as usual but not checked by simulation | score output; support reason "No registered study covers this configuration"; `check`: `first_curve.sieve.chosen == 1`, support experimental |
| interpret | close to the best, nearly twice the coupon-for-all gain; held-out range 0.046 to 0.096; rests on no hidden confounding, which a held-out score cannot check; a randomized holdout tests the rule without that condition | 0.0529 / 0.0286 = 1.85; score output; randomization makes assignment known |
| trial-heading | ratio scale; randomized, so the treatment model is right; `Cosine(..., 6)`, `size=1`; still experimental with no interval; adjustment can improve precision; predict returns the log ratio | docstrings; `check`: status, no_interval, sieve fixed |
| trial-reading | in this simulation, yes: from almost no change at the lowest severity to about half the risk at the highest, close to the truth except near 0.25 (0.92 against 0.82) | trial output; `check`: max error < 0.15, ratio at 0 > 0.9, ratio at 1 in (0.4, 0.6) |
| method-evidence | tests check the correction exactly on small populations; three studies planned, not run | `tests/unit/test_ep_exact.py`; tech ref |
| interpret | the page does not show that the curve is true for your data, that a rule earns the same on the next sample, or anything general about the method | one simulated sample; no study has run |
| stability-heading | the stability check returns to the coupon curve | stability code calls `curve.diagnostics` |
| stability-reading | 0.074, below the 0.5 warning; split sensitivity, not sampling noise; above a half calls for a simpler shape or more data | stability output (slow tier); `check_refits`: < 0.3 |

Rows dropped since round 3:
- the trial calibration slope (no longer on the page; accuracy M3);
- the coupon truth slope;
- "chances stay in (0, 1)";
- "another version can print different numbers".

## Not done here

The round-4 persona and accuracy reviews need fresh reviewers, and the coordinator runs them.
