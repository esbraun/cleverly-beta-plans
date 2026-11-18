# Fix-17 study impact

Measured 2026-11-18 on cleverly-tmle main 5d34744c (main's `cox.py`) with
`rows/Fix-17/impact_probe.py`: a counter in `_loglik_parts` records every evaluated point
(Newton iterates and halving trials), the targeting walk is replaced by an exception, so only
the nuisance fits run. A fit's result can change under Fix-17 only if main evaluated a trial to
`+inf` or accepted a point above the bound (spread 568; the probe flags `|eta| > 280`, stricter).

| study law / engine | draws | Cox fits | `+inf` trials | fits flagged | largest `|eta|` |
| --- | ---: | ---: | ---: | ---: | ---: |
| continuous-time-survival, base law, default (primary seeds 0-599) | 600 | 288,000 | 0 | 0 | 28.6 |
| same, hazard wrong | 300 | 54,000 | 0 | 0 | 25.9 |
| same, censoring wrong | 300 | 99,000 | 0 | 0 | 28.6 |
| same, propensity wrong | 300 | 144,000 | 0 | 0 | 28.6 |
| same, no cross-fit | 300 | 14,400 | 0 | 0 | 27.9 |
| dependent-censoring law, default, n 1,000 | 300 | 144,000 | 0 | 0 | 28.3 |
| continuous-survival-functionals, primary seeds 0-599 | 600 | 288,000 | 0 | 0 | 27.9 |
| positivity law, n 1,000 (not a study cell) | 300 | 144,000 | 226 | 74 | 4e13 |
| positivity_4k reported cell, its own seeds 0-399 | 400 | 192,000 | 48 | 15 | 2e13 |

Reading: every gated row of both studies is result-neutral (no evaluated point within a
factor of 10 of the bound). The reported cell `positivity_4k` of continuous-time-survival (no
verdict) changes in 15 of its 192,000 fits. X6 (2026-11-18 01:05Z) restarts its
continuous-time-survival regeneration on a commit that includes Fix-17; the functionals
regeneration continues at 4736c5a3. No regeneration in the Fix-17 PR.
