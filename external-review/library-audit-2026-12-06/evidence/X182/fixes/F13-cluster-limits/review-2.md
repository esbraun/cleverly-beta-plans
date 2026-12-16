# X182-F13 plan review 2 (Opus medium, 2026-12-09, on Rev 2 at b88c2f3)

Verdict: clean (no blocker or major). Review-1 findings 1 to 10 confirmed resolved; the
both-sides rule fits `options_covered` (`_support.py:852-860`) and `_named_axis` (`:3048`).
Minors, all applied in Rev 3:

1. Rounding widens by less than 0.015 of the mean, not 0.005, and the one-dropped-row allowance
   holds from about 200 rows; rounding functions named (ceil for limits, decimal half-up for the
   fit, never `round`).
2. by_rows and by_weight defined exactly (W_j sums, rows with w_i > 0, each maximum on its own);
   T-case-control.design-ii's weight number comes from the recompute.
3. G06 split from the T11 line (LTMLE cells start at J = 20).
4. The recompute runs `_cluster_imbalance` on each drawn cell, strata included.
5. `axis_words` lives in `_summary/_estimates.py:124`; an option-name map and the mixed-list
   rule added.
6. nit: T42's stream order stated; `support_cases.py` gains an unequal-size helper.
