# X441: independent review of plan rev 1

2027-01-02, on a0147fe7. **Result: 0 blockers, 1 major, 3 minors. The rule is cleared. Once the study below
is in the plan, no second reading is needed.** The build waits for X426, X428 and X433.

## The rule

Rule D is right. Its radius `r` solves `P(|N(D, S'²)| > r) = α`: it is the half-length of the shortest symmetric
interval that covers at the worst shift `D` with noise `S'`. With a large `D` it is `D + 1.645 S'` and not
`D + 1.96 S'`, since only one tail is left. That is why it costs less than dropping the credit from today's reach.

I wrote it separately from the closed form `r = S' sqrt(χ²₁(D²/S'²)⁻¹(1 − α))` (noncentral chi-square quantile) in
X426's build and drew new smoke keys ([patch](evidence/review/trial.patch)). Treated risk, cells of `small12` unless named:

| fits | rule | draws | covers | nobody responds | median width |
| --- | --- | ---: | ---: | ---: | ---: |
| in sample | D | 549 | 95.5% | 95.3% | .0396 |
| five stacked folds | today | 317 | 91.5% | 89.3% | .0352 |
| five stacked folds | D | 341 | 96.5% | 95.5% | .0420 |
| rows in clusters of four | today | 535 | 93.8% | 94.0% | .0404 |
| rows in clusters of four | D | 515 | 94.6% | 95.0% | .0447 |
| `small8`, in sample | D | 509 | 95.5% | 95.8% | .0345 |
| `small8`, five stacked folds | D | 328 | 96.6% | 96.1% | .0361 |

The `small8` figure of 93.3% in the plan (280 of 300) was a low draw.

**The credit taken off twice.** The accounting is right, also for PAR and PAF: at an empty cut the shortfall is
`min(E, z²C)`. I agree to leave PAR, PAF, differences and ratios alone. Their registered cells pass with the credit as it is
(X428, X433; 94% to 96% here), and dropping it costs 14% to 19% of width in ordinary data.

**Price.** Median 1.02 and 95th percentile 1.23 in the moderate smooth law is acceptable. Publish both.

## Major: the study is too large and misses the usual fit

The rule only widens a risk. A cell where that risk already passes cannot fail, and needs no draw.

- Drop `ordinary`, `stacked extrap` and `reverse`. The first has no empty cut, so its limits are equal. The second covers
  99.9% today. The third is the same calculation: on 300 draws with all outcomes reversed every limit mirrors to 7e-15. Make the mirror a unit test.
- Drop the separate control. Compute today's rule on each draw of `small12` and require that it misses the line on
  the same draws. X426 read 89.6% for it.
- Add `small12` and `small8` with five stacked folds. Folds are the default, and no cell of the plan has them where the rule acts.
- `moderate` and `poor` are for widths: 4,000 draws each.

That leaves five gated cells of 16,000 (`small12`, `small8`, grouped `small12`, and the two with folds) plus 8,000 draws, 88,000 in all against
144,000. The gates stay at 14,809. Work out the joint power again; my draws suggest .946 or more for each, and grouped `small12` is the lowest.

## Minors

1. **Name the source.** This radius is the bias-aware critical value of Armstrong and Kolesár (Econometrica 2018, "Optimal inference in a
   class of regression models", `cv_α(t)`). Cite it in `inference.md`. Use `scipy.stats.ncx2.ppf` as the independent check in the tests instead of a second bisection. It agrees with the
   normal tails to 4e-12 for `D/S'` up to 1e5 and gives nan at 1e8, so the library keeps the bisection.
2. **Several levels.** A regime that mixes levels adds one allowance per level as squares. If nobody responds in two levels at once, the
   shifts add and not their squares. That is so today as well. State it as a limit.
3. **Other outputs.** In the clustered and `small8` draws the natural ratio covers 92.1% to 92.3% and the RR 92.5% to 94%. The study records them: put them in the report
   by name.
