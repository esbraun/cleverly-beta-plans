import dataclasses
import json
import pickle
import warnings

from tests.studies import learned_rule_fold_covariance_properties as f
from tests.studies import learned_rule_optimal_regret_properties as r
from tests.studies import refuter_calibration_longitudinal as l
from tests.studies import refuter_calibration_longitudinal_properties as p

with warnings.catch_warnings(record=True) as log:
    a = l.fit_cell("L1", p._draw("L1", 0), l.trial_seed("property_fit", "L1", 0))
    alias = l.CELLS["L1"].estimand
    report = l.refute(
        a, estimand=alias, tests=("subset",), n_replicates=20, random_state=405
    )
    print(
        type(report).__name__,
        hasattr(report, "configuration"),
        hasattr(report.tests[0], "configuration"),
    )
    cfg = l.fit_configuration(a, alias)
    assert cfg == pickle.loads(pickle.dumps(cfg))
    for names in [frozenset(), frozenset(["treatment", "outcome"])]:
        c = dataclasses.replace(cfg, uncounted_models=names)
        h = hash(c)
        try:
            json.dumps(dataclasses.asdict(c))
        except TypeError as e:
            print(
                e,
                json.loads(p.configuration_json(dataclasses.asdict(c)))[
                    "uncounted_models"
                ],
            )
        assert hash(c) == h and c == pickle.loads(pickle.dumps(c))
for m, name, i, sample, fold in [
    (f, "no_effect_500_rows", 198, 300672315, 1573024906),
    (r, "small_constant_effect", 16, 252912017, 1747746424),
]:
    cell = m.law.CELLS[name]
    with warnings.catch_warnings(record=True) as log:
        results = m.law.fit(cell, m.law.draw(cell, sample), fold)
        for result in results.values():
            for k, v in result.estimates.items():
                print(k, v, v.psi, v.inference, m.law.reported_inference(v))
    print(
        {
            type(w.message).__name__
            for w in log
            if not isinstance(w.message, FutureWarning)
        }
    )
