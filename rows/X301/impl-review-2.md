merge

0 blockers, 0 majors, 0 minors, 0 nits.

# X301 repeat implementation review

Plans 3833d10f0674f3152601b649894504ee23457e68.
Library 139376f2ca65de293aa025cd36bf5d6ecb3e0d17..dd00d35cd450aa8c17f3c894dfe487ee17aee141.

Finding 1 is resolved. Both engines now describe the inference gate by fitted dictionary kind. The point docstring correctly says projection error can leave a term linear in regression error. If the span contains the true weight, that contribution vanishes even though the fixed-kind gate still withholds the interval. This covers the wrapped full categorical tensor as well as a smaller span containing the weight.

The R-D4 advice now limits the withholding claim to kind `fixed`. The relative link matches the heading at docs/technical-reference/riesz-tmle.md line 277. The patch changes only comments, docstrings and documentation. No executable logic or test assertions changed. This repeat review covered the remediation only. No tests or studies were run.
