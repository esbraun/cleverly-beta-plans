# X404: independent review of plan rev 2

**Verdict: cleared for the build, with section 3 step 3 in the simpler form below.** Read at plans 8cd02cb3, only where rev 2 changed.
Library ab7b9df6, with codex/interval-reference at c285abc5. Blockers 0, majors 0, minors 3.

## Checked

| point | result |
| --- | --- |
| my first patch changes the method at correlation .3 in some units | right, and a fault of my patch: rounding in variance / d squared moves a correlation that sits exactly on the limit. It needs a tie to the last digit, so ordinary data will hardly meet it |
| choose the method from the unscaled inputs | right rule |
| shared rows add their variance twice at a moved end point without the interval_reference repair | right. With it the addition is .000658383 once, at d = 1 and at d = 7. The repair merges first |
| rev 1's major and three minors | closed: one factor, no second estimate, docstrings, shorter tests, the percentage-point example |

## Minors

1. **Keep the unit variance; do not rebuild it at each read.** Step 3 calls `linear_functional` inside `_mover_arms`, which every interval,
   p-value and summary reads several times. One build, interval and p-value called it 20 times. At 100,000 rows the p-value
   took 0.15 s instead of 0.0005 s. It also makes influence.py call results.py, which imports it. And after a copy with
   another variance, the choice would read the old variance and the limits the new one.
   Instead, `linear_functional` computes the unit variance once, when d is not 1, and the difference keeps it as a second private number.
   It is read only while it equals variance / d squared to a relative 1e-12. Otherwise the quotient is read, so a copy with
   another variance cannot use a stale one. That tolerance only asks whether the variance is still the same. It does not touch the limit of .3.
2. **Leave out the separate end point in risk units** (the end of step 3). With the factor kept by `replace`, `interval_reference` already gives
   the unit limits with and without the two risks (probes/factor.py, "explicit").
3. **The stored bootstrap sum (E:12927) may stay as it is.** The standard error and percentile limits already agree with the unit grid. Changing it is
   allowed, but not needed.

[one-factor-2.patch](review/one-factor-2.patch) has minor 1 and applies to main and to main with the repair. Run on the second:

| check | result |
| --- | --- |
| [cutoff.py](review/cutoff.py): correlation .29, .3, .31 in 47 units | 0 of 141 differ |
| units.py, boundary.py, replay.py | 120 comparisons, 300 pairs and the replay agree |
| probes/factor.py and probes/reference.py | pass |
| tests of restricted means, interval_reference, policy ratios and the hidden flag | 212 pass |
| the p-value at 100,000 rows, d = 7 | 0.0007 s |

Not run: the full suite.

## Build

Start from the commit that lands this file, once the interval_reference repair is on main. Take the patch as a start, not as the finished change. Section 4's cutoff fixture
stays, and add one test: a copy with another variance reads that variance in both the choice and the limits. No further reading of the plan is needed. The finished change gets its review
before the PR opens. It needs no study.
