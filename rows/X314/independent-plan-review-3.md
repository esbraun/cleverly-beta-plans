# X314 third independent review: the targeting fix and frozen acceptance

**Verdict: amend, then review again. The hold stays.** 2 blockers, 2 majors, 1 minor.

Read: [plan](plan.md) rev 7 and its later form rev 9 on plans main, [targeting repair](targeting-repair.md), [frozen
acceptance](frozen-acceptance.md), [targeting evidence](targeting-evidence.md), [boundary design](boundary-design.md) and
the answers in the [second review](independent-plan-review-2.md). The targeting repair and frozen acceptance are the same in
rev 7 and rev 9. The shared-route appendices added in revs 8 and 9 were not reviewed, except where finding 3 names them.

The fix already runs on the row's treatment branch, so I tested it there. The counts below are from 939ede429e8. The newest
commit, c9d4095755d, repeats findings 1 and 2: 31 of 100 ordinary fits and 20 of 30 canonical fits withheld.

In short: the free step cures the displacement on S. But the repair as specified refuses about a third to a half of ordinary
fits with default bounds, and most fits of the registered canonical study. Today's default returns all of those.

## What works

- **Draws 7, 35 and 44** now meet the tolerance, with final low-stratum ratios .93, .91 and .90. They were 15.7, 12.5 and 15.7.
- **No displacement.** Of the 292 and 248 fits returned on S4000 and S, none ends with a ratio over 3 or under 1/3.
- **The returned S fits are calibrated about as well as the loose reference:**

| Free step, automatic bounds | Fits | Withheld | Coverage EY1, ATE | Median SE/SD EY1, ATE | SE over twice the median |
| --- | ---: | ---: | ---: | ---: | ---: |
| S4000, all 400 pilot keys | 400 | **108** | .949, .945 | .883, .887 | 0 |
| S, pilot keys 0–279 | 280 | **32** | .944, .935 | .940, .937 | 0 |

The likelihood identity and the argument that exact roots share fitted probabilities are right. These say nothing about the
withheld fits.

## Findings

### 1. Blocker. Without a floor the free step runs away on single rows

Ordinary normal law of the boundary design (logit .8, .4, −.4), n = 2,000, 200 draws:

| Arm | Withheld | Coverage EY1, ATE | Mean SE/SD EY1, ATE | Largest ATE SE |
| --- | ---: | ---: | ---: | ---: |
| Today's default (e8935ffeb594, automatic) | **0** | .945, .925 | .986, .962 | .030 |
| The repair, automatic | **69** | .931, .916 of 131 | .959, .957 | .026 |
| The repair with the displacement check off | **57** | not compared | | |
| Today's code, loose (.0001, .9999) | 0 | .945, .930 | 1.209, 1.332 | .436 |

At n = 1,000 the repair withholds 102 of 200. The exact 99% interval is .42 to .60 there and .26 to .44 at n = 2,000.

**Cause.** The design column is $r/g$ at the current $g$. When a tilt lowers $g$ on a row, the next column for that row is
larger, so the next tilt lowers it faster. For one row with $r e=-c$ the logit follows $x\leftarrow x-c/g(x)$. From $g=.041$
with $c=.05$ this gives .012, .0002 and then less than $10^{-90}$. The old bound stopped this. The free step has nothing
that does. Draw 11 shows it on one production row: .041, .005, .000013. In draw 1 a training row reaches a column of 15,603
and a proposed logit change of 4,875 at round 3. The fit then ends in the numerical exclusion zone, which accounts for 43 of
the 69 losses and 50 of the 57. Almost all start in a training slab, where one row out of 1,800 stops the whole fit.

The loose arm on the last line shows the same weakness in another form: 12 of 200 ATE SEs exceed twice the median. An
inactive bound is not a safe target on ordinary data. The second review suggested it on the evidence of S alone.

Fix: the treatment step needs a limit on its own divisor, or a rule that stops one row's growth without ending the fit. Two
directions to derive and test:

- Keep the automatic bounded step, which works on the ordinary law, and change only what happens at the bad steps: do not take an exact root or a
  failed endpoint that moves the mechanism far. Say what the fit returns then. If that is always a withheld result, S loses many fits.
- Keep the free tilt, with one floored divisor in the design, the residual weight and the curve together. I tried a crude version, which floored the
  divisor in the design and curve only. It returned 12 of 12 ordinary draws, but one SE was about seven times the rest. So it needs a derivation, not a patch.

### 2. Blocker. With explicit bounds the new convergence test refuses solved steps

| Explicit bounds | Fits | Withheld by the repair | Withheld by today's code |
| --- | ---: | ---: | ---: |
| `canonical-drtmle`, the registered fit at (.01, .99), n = 3,000, first 20 draws of each regime | 60 | **44** (18, 6 and 20) | 0 |
| Ordinary law, (.01, .99), n = 2,000 | 40 | **40** | not run |
| Ordinary law, (.0001, .9999), n = 2,000 | 200 | **200** | 0 |

All 44 canonical losses are reported as `max_iter_reached`. On the ordinary law that reason covers 23 of 40 and 164 of 200,
and in every one of those 187 the mean score is already within $10^{-10}$. What fails is the new test $\|u\|_\infty\le\tau$,
with $u$ typically near $10^{-9}$. It bounds the largest row value, so rows with a large column make it much stricter than
the score test the solver stops on. The numeric route keeps the old stopping rule ([search and
acceptance](targeting-repair.md#search-and-acceptance), item 2) and so stops one step too early. The remaining losses are
mostly the log 3 rule on clipped rows, 14 of 40 and 21 of 200.

This decides two other claims. [Targeting evidence](targeting-evidence.md) says the 18 registrations stand provisionally, 17
of them with explicit bounds. Under this repair `canonical-drtmle` would lose most of its fits. And acceptance arm P uses
explicit bounds, so it cannot return its 400 keys.

Fix: let the numeric route keep iterating until it meets the new test, or set the test on the scale the solver stops on.
Then measure the log 3 rule separately on these panels.

### 3. Major. The displacement check stops sound fits over one or a few rows

On the ordinary law the check stopped 64 fits at n = 1,000 and 19 at n = 2,000. The offending group was **one row** in 50
and 17 of them, usually the only row under the old automatic limit, with an expected arm count near .01 to .02. A threefold
change there says nothing. On S4000 most of the 108 losses are the lowest 5% slice, and most go down, not up.

I reran with only the ratio check off. Of the first 87 S4000 keys, 22 that it had stopped then finished, and all 22 ATE
intervals cover. On the ordinary law 12 more finished and all 12 cover. No low-stratum ratio among the 22 was outside [.62,
1.00]. So on these laws the check costs fits and I saw no bad interval that it prevented. On S a few stops do look real:
groups with 14 to 17 treated and an inverse-weight mass 13 times too large, or .2.

The plan foresees that a tiny group can cost a fit and forbids tuning the limit after seeing results. This is the result
that calls for a redesign, before any acceptance reading. Fix: judge a group only when its expected and observed arm counts
can support a ratio, or use a change measured against its sampling error. State the minimum by derivation, and gate the
withheld share on ordinary laws. The same [1/3, 3] and log 3 rules now appear in [missing-data safety](missing-safety.md).
Do not extend them to other estimators before they are measured.

### 4. Major. Frozen acceptance cannot see findings 1 and 2, and cannot be passed as things stand

Every withheld key blocks acceptance, so S4000 fails with 108 losses. That rule is right. But the panels are S and S4000
only. A repair could pass both and still refuse ordinary fits, which is what the free step would do if only its S losses
were cured.

Fix: add to the frozen comparison, before the S panels are read, an ordinary panel (the normal law at 1,000 and 2,000,
automatic bounds) and an explicit-bound panel (the canonical registered fit, all three regimes). Require no more losses than
today's code, and coverage and SE ratios paired against today's default, which is the sound reference there. L is not: its
ordinary-law SEs have the outliers above.

The rest of the design holds up. I computed the coverage and SE-ratio gates for C against L at S4000 on the 292 returned
keys, on four of the masks (all, T(O), F(O), T(C)) and both targets, with 2,000 resamples. All 32 pass, and the ratios lie
between 1.00 and 1.03. So the margins do not reject a sound step by chance. One caution: withholding left 34 of the 44 T(O)
keys, under the minimum of 40.

### 5. Minor. Test the fit before proving more of it

Findings 1 and 2 appear in the first ten ordinary fits. Static reviews and small fixtures passed the same code repeatedly.
While the hold stands, name a pushed library commit in the row's status, and the reviewer can run the probe below on it. It
took minutes per panel on four cores.

## The second review's findings

| Finding | Status |
| --- | --- |
| 1. Displacement | Cured on returned S fits. The cure is not usable yet: findings 1 to 3 |
| 2. Bound reason on ordinary fits | Settled as a label: contact is now descriptive. The same cost returned as withholding, which is worse |
| 3. Cutoff chosen by the stress laws | Settled. S and SW are descriptive, and a policy needs a shortfall on the low law and its switch group |
| 4. Order of work | Settled |

The count rule, sizing and boundary design wait for the targeting choice. The availability forecast there needs a loss rate
near zero, so findings 1 to 3 come first.

## To clear the hold

A changed step, with findings 1 to 4 answered in the plan, that on the ordinary and canonical panels loses no more fits than
today's code, and that keeps draws 7, 35 and 44 and the S panels undisplaced.

## How to reproduce

[fit_probe.py](fit_probe.py) runs S, S4000 and the ordinary law, with today's or the changed library and with the ratio
check on or off. Seeds are the pilot's for S and 930000 + i with fold seed 940000 + i for the ordinary law. The canonical
count uses `draw_scenario(scenario, 3000, i)` and `fit_cleverly` from `tests/studies/canonical_drtmle.py` for i = 0 to 19.
Python 3.13, one BLAS thread per process. These are diagnostic counts on small panels, not evidence for a registered claim.

## Owner response

| Finding | Decision | Specification and check |
| --- | --- | --- |
| 1 | Adopt | [§§1–3](plan.md) and [projected step](treatment-options-10.md) limit cumulative odds before feedback, for production and each carried row. No change of divisor between design and curve. |
| 2 | Adopt | [Numeric diagnosis](numeric-options-10.md) reproduces early termination. Use the certified continuing free solve on both complete Q routes. Check explicit entry, projection and the separate scalar optimum. Reassess [evidence](targeting-evidence.md) on the actual diff. |
| 3 | Adopt | [Targeting repair](targeting-repair.md) replaces both empirical vetoes with a restriction on the update itself. Measure hypothetical vetoes separately. Pause all shared-route work and re-evaluate before any extension. |
| 4 | Adopt | [Frozen acceptance](frozen-acceptance.md) requires ordinary and canonical comparisons against the current default before sparse acceptance. No new losses or deletions. |
| 5 | Adopt | [§8](plan.md) requires an early pushed candidate and reviewer probe before further shared work. No launch under hold. |

These decisions are prospective. No empirical finding is cleared by the design alone.
