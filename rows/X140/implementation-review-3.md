# X140 implementation review 3: price, memory factor and docs

Independent review in a fresh context of cleverly-tmle `6ec8c3c8..d50c1eed` (code) and
`394c8a57..d50c1eed` (docs). Verdict: merge after fixes. No sign that a result changed.

| # | severity | finding | fix |
| --- | --- | --- | --- |
| 1 | major | The survival guide's measured rows were run at horizon 1; the old table was at horizons 10 and (5, 10), and the page did not say so | Rows run again at those horizons, the page states them, output in `price/guide_table.out`. Three solve counts equal the old table's; the 20-column row makes 10,765 (10,763 printed), as the baseline code does |
| 2 | major | One Newton law for both kinds of fit: the stacked censoring fits ran 2.31 times their price at n 100,000, w 100 | A law of their own (check 1.14, held-out 0.88). Treatment fits keep the joint law (check 1.29), since their own law ran 2.76. Every example price restated |
| 3 | minor | The cost warning said the work grows faster than linearly in the units | "about linearly" |
| 4 | minor | Five mutations of the price's wiring, and a tripled constant, passed the tests | Tests of columns, terms, spread per term, horizons, levels, and one calibration timing per term |
| 5 | minor | Unpriced work not stated (fallback trials, repeated censoring predictions, cross-validation scores) | Stated in the module and on the page |
| 6-10 | nit | Stale docstrings, two record sets, "square of w" | Fixed |

## Repeat review

Of `d50c1eed..2314abe1`: every finding fixed, three minor points and four nits left. Fixed: a
check-cell timing now fails when the two Newton laws are swapped; tests cover the levels and nodes
of a whole fit's price; the guide says that further horizons cost much less than the first, that
the timed designs have 20 nodes, and that the check ratios are medians. Left as it is: a treatment
Newton constant divided by 3 passes, as the test's comment says (treatment fits are about 5% of
the Newton time).
