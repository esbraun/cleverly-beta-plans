# X315 independent repeat of the sizing fixes

Queue as is for the two reviewed fixes. No blockers or should-fixes on the
restricted diff a3fdd2967c6..fbbda62f121. Static review only.

- forecast.py:187–218 now requires a clear centered failure and joint fixed-center
  pass. Ambiguity or ordinary-pass and finite-fail reversal suppresses selection.
- forecast_search.py:98–101,140 now takes the smaller of the two calibration
  products in each discordance scenario.
- Optional test suggestion at test_x315_safety_forecast.py:214 was to add
  .949999995 next to .950000005. The latter already distinguishes the
  erroneous switch. Leave the suggestion for the next boundary test edit.

This review does not cover the fit driver or authorize a study launch.
