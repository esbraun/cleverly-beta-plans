for d in base driver tmle; do
 echo "$d"
 for f in "$d"/src/cleverly/{estimators/tmle,inference/{_hidden,influence,results},sensitivity/_tilt_targeting}.py; do
 grep -nHE 'def (_apply_bound|_pay_ratio|_level_difference|_with_arm_components|_mar_surfaces|observed_variance|ratio_contrast|_mar_bound|_full_levels|_assemble_difference|_policy_union)|class (_PolicyInterval|_Mar)' "$f"
 done
done
