# X417: independent review of the closing

**Verdict: do not close yet. 1 major.** The fault happens in an ordinary design, and a one-constant change repairs it. All three [probes](probes/) reproduce their numbers at `ce2f794c`. The review's own are in [review-probes](review-probes/).

## Major: columns stored in single precision switch the check off

Take two groups, each with its own line in V and its own treatment effect: terms 1, G, V, G·V and the same with treatment. G and V are standardized, and the product G·V is a stored column. All treated people in the small group have one outcome value. The design has a condition number of 3.

| how the columns are stored | of the 4 coefficients that read the group, how many lose their interval, in each of 6 samples |
|---|---|
| double precision | 4, 4, 4, 4, 4, 4 |
| single precision, or rounded to 7, 6 or 5 decimals | 0, 0, 1, 1, 0, 0 |
| rounded to 8 decimals | 4, 0, 4, 1, 4, 0 |
| rounded to 4 decimals | 0, 0, 0, 0, 0, 0 |

([rounding.py](review-probes/rounding.py))

The product's rounding (about 6e-8 in single precision) is above the cutoff of 1e-9. It joins the two groups, and the varying group then hides the constant one. The constant rows have an ordinary weight in the coefficient, so a real part of the variance is missing.

**Size.** 400 samples of 500 people, 2% of the treated in the small group with a cost, target the effect difference between the groups ([coverage.py](review-probes/coverage.py)). In 87 samples that group showed no cost at all.

| columns | intervals shown in those 87 | of these, cover |
|---|---:|---:|
| double precision | 0 | |
| single precision | 62 | 31 |
| single precision, cutoff 1e-6 | 0 | |

In the other 313 samples the three give the same result: 304 shown, 291 cover. So the missed withholding takes coverage of the shown intervals from .96 to .88. This is a diagnostic screen, not a registered study.

**Where it does not happen.** A 0/1 group column, or a product formed inside `design` from the fit's own columns, which the fit holds in double precision ([stored.py](review-probes/stored.py)). `ordinary.py` could not find the fault: it forms every term in double precision.

The [plan of X385](https://github.com/esbraun/cleverly-beta-plans/blob/8b4b913bf86e798d9122b8eaa03c108be2819f0e/rows/X385/plan.md) names the mechanism ("a rounding residual above τ can join groups and hide a flat level") but gives it no size and no repair.

## The constructed example is harmless

The 45 missed rows have a relative weight of at most 4.5e-9 in the coefficient. I replaced all their outcomes with random values between 0 and 10, three times ([weight.py](review-probes/weight.py)). The estimate moved from 5.02585 to at most 5.02589 and the interval as little. So those rows hide no variance that matters, and the scope need not ask that this interval be withheld. The harm is in the joined parts, not in the unread rows.

## A simple rule exists: raise the cutoff from 1e-9 to 1e-6

**Withdrawn on 2027-01-02.** The [build](build-report.md) found a design where this hides a real reading. Build [rule.md](rule.md) instead.

One constant in `_row_support`. The term for the condition number stays. 1e-6 lies above single-precision rounding, and a row below it has no practical weight.

| check | 1e-9 | 1e-6 |
|---|---|---|
| single precision, and rounding to 8, 7 or 6 decimals, 6 samples each | misses most | withholds in all |
| five weak-link designs, 192 orders and units each | two change their answer | none does |
| 900 ordinary designs: dummies, interactions, splines, near copies, lognormal, shared slope, kernel, calendar year | | same parts in all; one spline drops rows of relative weight under 1e-6 |
| order and units on those 900 | no change | no change |
| `test_constant_level.py` | | 187 pass, 4 fail: `test_bridge` at 1.01 states the old cutoff |

Memory does not change. Against the scope: conditions 1 and 2 were means to an answer that does not depend on order, which now holds for these designs. Condition 3 is met by distance from rounding. Condition 4 is met. Condition 5 is met except that the "rare" examples show their interval, which does no harm as said above.

**Limits.** Designs built near 1e-6 can still turn. Columns rounded to 5 decimals or fewer still join, and so does single precision with an uncentred calendar year. Two readings at two cutoffs, withholding if either finds a constant level, would be stricter but would also withhold for rows with no weight. I do not recommend it.

## The proposed sentence

True, but of little use: no user can tell that a link is near 1e-9, and it leaves out the case that they can meet. Use this after the change, which is also true today:

> Form interaction columns inside `design`, or store them in double precision. A stored product that was rounded can join two groups' lines, and a constant outcome in one group can then go unnoticed.

## What the row does next

1. After X385 merges: change the constant, move `test_bridge` to it, and add the single-precision design as a fitted test that fails at 1e-9.
2. Confirm on the designs of X385's replayed studies that no interval decision changes. No new study: no estimate, variance or critical value changes.
3. Add the sentence, and change "near the relative tolerance" on the same page to match.
4. An independent review, because the rule decides whether an interval is shown.

I raised the row to S2: an ordinary user can meet it, and the interval that it shows can miss.

Run the probes with `TMLE` set to a checkout of cleverly-tmle in a folder named `tmle`, and `PROBES` to the absolute path of `review-probes`.
