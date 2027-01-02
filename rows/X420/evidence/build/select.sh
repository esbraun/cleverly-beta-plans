set -eu
e=$1
rg -l 'transform_estimate|median_derived|median_estimates|ParameterEstimate|\.contrast\(|\.ratio\(|repeats=|_split_added|_split_withheld|memory_guard' tests/unit -g 'test_*.py' | sort >"$e/candidates.txt"
{
rg -l 'transform_estimate|median_derived|median_estimates|_split_added|_split_withheld' tests/unit -g 'test_*.py'
printf '%s\n' tests/unit/test_{point,baseline,structural,blip,longitudinal*}_memory_guard*.py tests/unit/test_{serialization,inference_status_registry,correlated_contrast_interval,repeated_leverage}.py
} | sort -u >"$e/selected.txt"
comm -23 "$e/candidates.txt" "$e/selected.txt" >"$e/deferred.txt"
