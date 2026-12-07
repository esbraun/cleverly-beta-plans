# X180 coverage

Pinned cleverly-tmle commit: main `4e57880a`. Verdicts: pass, a finding id, or not applicable
with the reason. Checks are exact unless marked. Probes are in `probes/` (see its README).

## C1 Promise inventory

| item | verdict |
| --- | --- |
| promises listed with their checks | pass: `promises.md`, 25 promises, each with a probe or an existing test |
| tutorial `plots` runs | pass: slow-tier notebook test, 1 passed (28 s) |

## C2 Correctness against the promise

| item | verdict |
| --- | --- |
| forest draws the result's own psi and interval (exact) | pass: p13, 800 drawn points and intervals across every matrix family forest draws, 0 differ from `to_frame` |
| curve draws the result's own values and bands (exact) | pass: findings review 1 matched every point to its time, level, scale and regimen (risk, survival, RMST and RMTL by hand, difference sign, two-cause continuous-time panels, effect curves with `by=` and `at=`, dose-response); p14, 724 drawn values over 66 families; unmatched values are the effect-curve grid (evaluated from the fit's own coefficients), panel row positions, and simultaneous-band limits, which p14b matches to `simultaneous.to_frame()` |
| no silent refit (exact) | pass: p01 and p07, a counting wrapper on every learner class the fits use records 0 fits during 295 plot calls on 100 families and every sensitivity and confounding plot |
| known-truth, oracle, TMLE against one-step, Monte Carlo smoke | not applicable: plots compute no estimate; `truth=` drawing is checked under C3 |
| path agreement: `result.plot()` against the named function | pass: p01, the shortcut gives the same outcome as `forest` or `curve` on every family |
| invariances: input order of policies, doses, horizons, levels | pass: p03 (policies in any order sort; dose and horizon grids must be increasing and say so); `levels=` order pinned in `test_plotting_curves.py` (1489-1541) |
| nonzero witness | not applicable: no term vanishes at the truth in a drawing |

## C3 Input edge cases

| item | verdict |
| --- | --- |
| a result with no estimates | X180-F1 |
| NaN, inf, zero and negative variance; NaN and inf psi; very large values; 1,000 rows | pass with a note: p05 draws each without a crash, non-finite limits print "-"; a NaN variance built by hand gets no note, but no fit route was found that reports one outside the withheld-inference status, which does carry its note (P3) |
| non-finite `truth=` | pass (refused with a named reason; leaves a figure: X180-F2) |
| column names with `$` | X180-F4 |
| string arm labels on a per-level curve | pass: `levels=` required and pinned in `test_plotting_curves.py` |
| single-value and unsorted sensitivity grids, a 2 x 2 and a 200 x 200 contour, a one-level simulated grid | pass: p07 |
| zipper with 12, 1,000, 10,000 replications | pass: p08 |
| `cause=` on a one-event fit | X180-F5 |
| `truth=` on the survival view | X180-F6 |
| options of a fit over time on a curve without one; unknown `labels=` keys | X180-F7 (nit) |

## C4 Errors and refusals

| item | verdict |
| --- | --- |
| every plot on every matrix family draws or refuses with a reason | pass on 100 families (p01, and the matrix test itself), except the empty results of X180-F1 |
| a refusal leaves no figure behind | X180-F2 |
| documented exceptions | pass: forest, curve, sensitivity, confounding, zipper raise the types their Raises sections list (p02, p05, p07) |
| C4 fuzzer reading | pass: the X145 fuzz run's only plot crashes are the empty results (X180-F1) |

## C5 Support-label honesty

| item | verdict |
| --- | --- |
| notes say experimental exactly when a drawn estimate or band is | pass: p12, 161 figures; the 6 disagreements with a label-only reading are all a band or a bootstrap interval that is experimental while the drawn estimate is supported: curve notes name the experimental band, forest draws the supported Wald interval and correctly says nothing |
| notes agree with `summary()` | pass: same sweep; summary adds statements for numbers the figure does not draw (bootstrap BCa interval, restricted means on a risk curve) |

## C6 Scale

| item | verdict |
| --- | --- |
| a plot from a fitted result under 30 s and 1 GB | pass: harness R0 point TMLE (n = 100,000, p = 100, L0) plot stage 0.40 s; matrix families at most 0.18 s; effect curve at n = 100,000: 0.22 s draw, 1.1 s SVG (3.5 MB), +35 MB RSS; zipper at 10,000 replications 1.0 s draw, 1.9 s SVG (5.1 MB) |
| display limits | pass: `max_rug_points=500` and `max_intervals=200` cut SVG to 0.1 and 0.2 MB with the same notes' numbers (p08, p09) |
| a loop of plots | X180-F3 (60 open figures, about 600 MB, when not closed) |
| scaling rows | not applicable: X180 feeds no scaling row |

## C7 API consistency

| item | verdict |
| --- | --- |
| rcParams unchanged after each plot | pass: p01 (295 calls), p07, p08 |
| no figure beyond the returned one | pass: p01 (0 extra on 295 calls), p07, p08 |
| returned figure registration documented | X180-F3 |
| `style()` restores rcParams, also after an exception | pass: p10 |
| `notes()` on a figure not made by cleverly | pass: returns `()` |
| shared keywords and `ax=` | pass: p10 (two scales on a caller's axes refuse, one draws) and test_plotting_core |
| labels name the user's columns | X180-F4 |
| NumPy global RNG, warning filters | pass: plots draw no random numbers; p01 records no warning-filter change (X148 swept filters on 101 families) |

## T13 Plots

| item | verdict |
| --- | --- |
| draws from the fitted result, no silent refit | pass (C2) |
| pointwise against simultaneous labels; experimental labels | pass: keys read "95% pointwise interval" and "95% simultaneous band" (p03b, p11); experimental in notes (C5) |
| x values sorted (CDR-006 class) | pass (p03) |
| NaN and refused cells | pass (p05, p07); empty results X180-F1 |
| palette contrast | pass: slots 4.42, 3.20, 2.82 on white; slot 3 carries a coloured glyph and an ink name on every three-series figure drawn (p11) |
| returns a figure without `plt.show()`, no stray open figures | pass for successful calls; X180-F2 for refusals; X180-F3 for the docs |
| time at the reference size | pass (C6) |
