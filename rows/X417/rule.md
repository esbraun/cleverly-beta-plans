# X417: the rule to build

Written 2027-01-02, after the [build](build-report.md) stopped. It replaces the single cutoff of 1e-6 in the [review](review.md).

**The build was right to stop.** The review said that a row below 1e-6 has no practical weight. That fails when the outcome is very large: a weight of 5e-7 on a $2 million claim moves the estimate by more than its interval. The single cutoff is withdrawn.

## Rule: two cutoffs, because there are two questions

1. **Which rows does a coefficient read?** Keep today's cutoff of `max(1e-9, 100 ε κ)`, for the coordinates, the inverse, the blocks in which the loadings are solved, and the loadings. Loadings and refusals do not change.
2. **Which rows form a separate part for the level check?** Join rows through untrimmed coordinates above `max(1e-6, today's cutoff)` of the row's largest. Return these parts as `groups`.

Only `_row_support` changes, by about 15 lines. The estimator stays as it is. The [prototype](review-probes/two-cutoffs/prototype.patch) is against `3433b5da`. It is a sketch to check, not code to copy unread.

**It never shows an interval that is hidden today.** The rows read are the same. A higher cutoff has fewer links, so each new part lies inside an old one. If a level shows one value in an old part, it shows that value in every new part that holds the level, and at least one does. So every hit stays a hit, and the change can only add some.

## Results with the prototype

| check | result |
|---|---|
| the build's witness, prevalence 1 in 2 million | no claim: withheld in each of 3 orders. One or two claims: shown |
| single precision, and rounding to 8 or 6 decimals, 6 samples each | withholds the same 4 coefficients as double precision, in all |
| 300 simulated samples with single-precision columns | 67 with no cost in the group: none shown. The other 233: 225 shown and 217 cover, the same as in double precision |
| level check in 12 kinds of design, about 400 draws each, sparse yes/no outcome | none lost. 12 of 1,200 coefficients added with a lognormal term of log SD 4, none in the other 11 kinds |
| five weak-link designs, 48 orders and units each | always 4 parts (3 or 4 today) |
| `test_constant_level.py` | 187 pass. 4 fail: `test_bridge` at 1.01, which states the old cutoff for parts |

These are diagnostics, not registered studies.

## What stays open, and is accepted

- Columns rounded to 5 decimals or fewer, and single precision with an uncentred calendar year, still join. The docs sentence in the review covers them.
- Near a weight of 5e-9 the rows read can still depend on their order, as today. Such a row matters only when its outcome is around 10⁸ times the interval's width.
- A design built near 1e-6 can turn with its order. The turn can only add a withheld interval to those of today.

## Steps for the build

1. Change `_row_support`. In its docstring, say why there are two cutoffs.
2. Move the 1.01 and 0.99 cases of `test_bridge` to the cutoff for parts. Add a case at today's cutoff that a loading just above 1e-9 is still read.
3. Add two fitted tests: the single-precision group lines (fails if parts use 1e-9) and the build's witness with no claim and one claim (fails if loadings use 1e-6).
4. Check that loadings and refusals equal today's bit for bit, and that memory stays within X385's guard.
5. On the designs of X385's replayed studies, list each interval that becomes withheld. I did not run this. If a registered gate moves, stop and report.
6. Docs: the sentence from the review, and the two cutoffs in place of "near the relative tolerance".

No new study: no estimate, variance or critical value changes. An independent review follows the build, because the rule decides whether an interval is shown.

To run the scripts in [review-probes/two-cutoffs](review-probes/two-cutoffs/): apply the patch, put the patched `src` on `PYTHONPATH`, and set `TMLE` to that checkout, `PROBES` to `review-probes`, `WITNESS` to `evidence/build` and `BASE_SCOPE` to a copy of the unpatched `_model_scope.py`.
