set -e
rg -n 'transform_estimate|median_derived' src
rg -n 'def (contrast|ratio|repeat_spread|average)\(|smooth_contrast\(|ratio_contrast\(|median_estimates\(|interval_reference\(|estimate_interval\(|bound_limits\(|\.transform\.(forward|inverse)\(' src
rg -n 'def (loads?|dumps?|retarget|missingness_tilt)\(' src
