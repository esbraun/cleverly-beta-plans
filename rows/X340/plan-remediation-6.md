# X340: answers to plan review 6

Plan rev 8 answers [plan-review-6.md](plan-review-6.md). Code: cleverly-tmle branch `claude/project-thread-qairtg`.

| finding | answer |
| --- | --- |
| 1, major: the joint-band cell of `law_s` raises | **Fixed.** `plugin_family` in `tests/studies/evidence/simultaneous.py` rebuilds the band over the declared family when an estimate is left out for this status, in every draw of the split, with the fit's own settings and seed. On a draw with nothing withheld the rebuilt band equals the shipped one bit for bit. Draw 2 of `band_s` is a test: 7 members shipped (critical value 2.597), 9 rebuilt (2.665). Every study with a joint band goes through this helper. Section 5 says so |
| 2, minor: the stop rule and the list of cells | **Fixed.** The rule has a size (5% of draws, without a raw 0), `law_s` is accepted by name, and section 5a lists every registered cell that loses an interval, with what its gate reads |
| 3, minor: the pages | **Fixed.** The note goes to each page of that list. The sentence of `eliminated-competing-events.md` is corrected |
| 4, minor: the engines differ | **Fixed.** A raw 0 counts when the row's weight and numerator are not 0, whatever its residual, on both routes. Both cases are tests |
| 5, minor: `NaN` and a numpy warning | **Fixed.** The infinite rows are set once, after the sum. Test 8 fits with `RuntimeWarning` as an error and reads the exact set of infinite rows |
| 6, minor: the remedy in the message | **Fixed** in `plain_reason`, `alternative` and the user guide |
| 7, minor: missing tests | **Fixed.** Added: the joint pass probability (.965, after the K cells went from 6,000 to 9,000 draws), the hazard cells of a working model, the coefficient without a ratio, the cluster jackknife, the retention 0, the trimmed fit, the restricted mean, the transform, a contrast of estimates without a ratio, and the check with the ratio switched off. Test 7 no longer promises a fit of main beside each engine: the suite's golden records hold that, and the plan says so |
| 8, nit: arms merged in the census table | the table's heading says that a row is the largest over the arms of its cell |
| 9, nit: logistic regression | **Fixed** on the docs page |
| 10, nit: leftover in `fit_mechanism` | **Fixed** |
