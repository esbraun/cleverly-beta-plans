git rev-parse HEAD
git log -8 --no-merges --oneline -- src/cleverly/longitudinal/gformula.py
rg -n 'fit\.(policy|cumulative_numerator|cumulative_unbounded)|def tilted_plans|def _resolve_tilts|def _run_gformula|def _regimen_fit|tilted_plans\(' src/cleverly
rg -n 'tilt|overlap' docs/technical-reference/parametric-gformula.md
