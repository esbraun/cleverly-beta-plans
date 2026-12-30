# Run from tmle. Include indirect rank-weight consumers and the other scale helpers.
rg -n -g '*.py' 'block_weights\(|group_weight\b|\("group_effect", edge\)|_shares\(' src/cleverly
rg -n -g '*.py' 'cumsum\(|np\.diff\(|\bcumulative\b.*> 0|\)\s*> 0| - .*\] > 0' src/cleverly
rg -n -g '*.py' 'constant_outcome_cells\(|_coefficients_on_constant_cells\(|\bone_value\(|constant_arm_rows\(' src/cleverly
