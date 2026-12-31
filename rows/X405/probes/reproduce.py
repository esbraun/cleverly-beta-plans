"""Single registered draws. Never write study artifacts."""

import json

from tests.studies import (
    learned_rule_fold_covariance_properties as fold,
)
from tests.studies import (
    learned_rule_optimal_regret_properties as regret,
)
from tests.studies import (
    refuter_calibration_band_properties as band,
)
from tests.studies import (
    refuter_calibration_longitudinal_properties as longitudinal,
)
from tests.studies import (
    refuter_sampled_properties as sampled,
)

for m in longitudinal, band, sampled:
    key = m.payloads()[0]
    rows = m._replicate(*key, m._draw(*key))
    print(
        m.__name__,
        key,
        len(rows),
        json.loads(rows[0]["configuration"])["uncounted_models"],
    )

for m, name, indices in [
    (fold, "no_effect_500_rows", [198]),
    (regret, "small_constant_effect", [16]),
]:
    keys = m.payloads(max(indices) + 1, settings=(name,))
    for i in indices:
        key = keys[i]
        try:
            m._replication(key, m._draw(key))
        except RuntimeError as e:
            if "rule L4" not in str(e):
                raise
            print(key, str(e)[:250])
            break
    else:
        print(name, "no failure")
