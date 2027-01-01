# X404: independent review of plan rev 1

**Verdict: amend, then implement.** The rule is right. The machinery in section 3 is much larger than the repair needs.
Plan last changed in plans 4120bba4, read at fd1ea8e1. Library at ab7b9df6.
Blockers 0, majors 1, minors 3.

## Checked

| claim | result |
| --- | --- |
| a fixed unit d multiplies the estimate, curve, standard error and both limits by d, so the rule must be chosen before the unit | right. I derived it before reading section 2: correlation, acceleration, degrees of freedom and logit limits of the two risks do not contain d. The same holds for every null, hence for the p-value |
| one visit below the restriction is the only case with a pair | right. Sums over two visits, also with spacings 1 and 3, already agree in every unit |
| exact law: 0.285 days of error, 0 after the repair | reproduced |
| 30 of 30 fits at n = 140 change, median 0.055 and largest 0.246 days, no zero crossed | reproduced. I did not rerun n = 1,000 |
| 253 studies, none moves | reproduced with probes/studies.py. Both grid candidates have horizon 5, on unit grids |
| no new study | right. The interval is the unit interval in another unit, so the evidence is equality |
| no time unit is inferred from a user's callback | right. Opposite slopes at one point do not show that a function is linear: log(p1/p0) has them whenever the risks are equal |

## Major 1. One factor on the difference is enough

Section 3 adds a second estimate inside the estimate. It then scales some thirty fields by d or twice by d, delegates about a dozen
methods, and mirrors support, status and component changes into the copy. Two risks follow:

- **A stale copy gives a wrong interval without an error.** The library changes estimates with `dataclasses.replace` in over a hundred
  places: status, support, level, point, variance. Each must update or drop the inner copy, and nothing fails when one does not.
- **The pair disappears from `components`.** The fit, the truncation replay and the levels held by a report of contrasts alone read that
  field directly (longitudinal/estimator.py:12905, 16912, 17100). Each needs the new accessor.

The cases that call for this, spacings of 1e-180 and 1e140, are not units of time. Other estimates fail there today too.

**Smallest repair tried:** [one-factor.patch](review/one-factor.patch), 38 lines added and 16 removed in two files. The difference keeps its two
unscaled risks as `components` and gets one private number, `_unit` = d.

1. `linear_functional` knows its weights. With two inputs, constant 0 and weights exactly d and -d, it passes d on. This is the one place
   that the fit, the later request, each repeated draw and the replay all go through, so no key or order is threaded.
2. Bounds are (-d, d). The point, curve and variance are divided by d where they are compared with the two risks. The MOVER limits
   and the hidden variance are multiplied by d and d squared. The skew-widened t needs nothing.
3. The two risks are subtracted before the multiplication. Otherwise two plans that agree at the first visit get a standard error
   of 3e-18 instead of 0, and some moved limits become 1e15 instead of undefined.

At d = 1 every step is the present arithmetic.

| tried, each against the unit grid: point, standard error, limits, two tests, limits at 90%, a moved point, hidden variance, rule, status, label | result |
| --- | --- |
| [units.py](review/units.py): d = 7, 1/7, 365.25; RMST, reversed RMTL, saved and loaded; plain, 3 repeats, weights of zero, 20 clusters, one fold, bounds (.2, .8), n = 40, constant outcome, bootstrap, plans sharing the first or second visit, rules sharing rows (with added variance); d = 3.2e-17, 1e9, 3.2e16 | 120 comparisons, largest gap 2e-16, same rule, status and label |
| [boundary.py](review/boundary.py): 300 random pairs, correlation -.2 to .95, n = 12 to 200, d from 1e-6 to 1e6 | 0 differ with the patch, 300 of 300 without |
| [replay.py](review/replay.py): replay at the fitted bound and at (.3, .7) | reproduced; gap 8e-17 |
| tests/unit/test_restricted_mean_estimand.py and test_interval_reference.py | 120 pass |

The first version of the patch, without step 3, also passed the two hidden-variance test files. Not run: the full suite.

**Amendment.** Replace section 3 by this form. Drop the time-scale record, the field-by-field scaling, the delegation, the mirroring and the
accessor. Limit the unit tests to spacings from 1e-17 to 1e17. The patch is a probe: the builder owns the code and may improve it.

## Minors

1. **Say what `components` now means.** On such a difference they are the two risks, and the estimate is d times their difference.
   Its docstring and that of `with_components` must say so.
2. **Shorten section 4.** Keep the exact law, both signs, reversed arms, two visits with spacings 1 and 3, the boundary at .3, shared rows
   with added variance, equal plans at the first visit, repeats, replay, save and load, and the moved endpoint. Keep two
   mutations: omit d from the variance that the correlation reads, and omit d squared from the hidden variance. The tests of field scaling, stale records and 1e-180 go with
   the record.
3. **The callback note needs an example.** A difference in percentage points, `100 * (p1 - p0)`, gets another interval than
   100 times the risk difference ([-16.79, 13.00] against [-18.44, 12.58]). The guide should tell the user to take the difference and multiply its limits.

## Open questions of the plan

Keep MOVER where the unit calculation selects it: yes. Keep named operations apart from callbacks: yes, and `linear_functional` is the line between them.
Variance outside the floating-point range: not needed.

## Next

One amendment, read by this reviewer only where it changed. If section 3 becomes the form above, the build may start from that commit once cleared.
