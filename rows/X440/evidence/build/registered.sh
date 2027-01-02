set -eu
cd tests/studies
rg -l 'ParametricGFormula' -g '*.py' | sort
rg -n 'Incremental\(|"odds_x2"|ey_regimen\[odds x2\]|ParametricGFormula\(|regimens\(law, static_only|law == "G[15]"' canonical_parametric_gformula.py
rg -n 'nice_g[15]_odds_x2|study.fit\(' parametric_gformula_properties.py
rg -n 'plans="tilt"|Design\("gformula"' _design_width_longitudinal_law.py
sed -n '532,537p;561,569p' refuter_calibration_longitudinal.py
rg -n 'diagnostics\.|\.fits\[|cumulative_(unbounded|numerator)|\.policy\b|\.assess\(' canonical_parametric_gformula.py parametric_gformula_properties.py || echo 'No direct diagnostic reader in the g-formula cells'
