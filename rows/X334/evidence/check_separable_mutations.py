"""Run the prior X334 controls and mutate the factor dispatch in memory."""
from check_repair_mutations import h, mutate
from tests.unit.test_separable_contrast_variance import (
    test_swapped_and_static,
    test_weighted_censored_trials_and_raw_order,
)

mutate("level chances", h, "_groups", "if one._factor_pair(zero):", "if False:", test_swapped_and_static)
mutate("same level", h, "_factor_gaps", "if a == b:", "if a == b: continue\n        if a == b:", test_swapped_and_static)
mutate("include deaths", h, "_factor_groups", "at &= ~trials.events[0][:, :t]", "pass", test_swapped_and_static)
mutate("trial total", h, "_factor_groups", "p.weights.sum()", "p.weights.sum() * t", test_swapped_and_static)
mutate("raw mechanism", h, "_factor_groups", "trials.raw[level]", "trials.bounded[level]", test_weighted_censored_trials_and_raw_order)
