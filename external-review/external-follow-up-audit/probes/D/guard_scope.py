"""Does the public no-drift path keep the drift subject's citation?"""
import json
import math
from pathlib import Path
import sys
import warnings

root = Path(sys.argv[1]).resolve()
sys.path[:0] = [str(root), str(root / "src")]

from tests.studies import survival_dr_tmle as study

SEED = 78022


def number(x):
    return float(x) if math.isfinite(x) else str(x)


def check(scenario, guard, expected):
    config, n = study.SCENARIOS[scenario]
    known = config == "known"
    item = dict(scenario=scenario, n=n, seed=SEED, guard=guard, expected=expected,
                targets=list(study.law.ESTIMANDS))
    with warnings.catch_warnings(record=True) as seen:
        warnings.simplefilter("always")
        try:
            item["phase"] = "draw"
            data = study.draw_from_seed(scenario, n, SEED)[0]
            item["phase"] = "fit"
            if guard == "hazard":
                result = study.fit(data, scenario, study.HAZARD)
            else:
                panel = study.container(data, treatment=known, censoring=known)
                model = study.SurvivalDRTMLE(study.law.ARMS, guard=guard, **study.settings(config))
                result = model.fit(panel)
            item["phase"] = "read"
            item["estimates"] = {}
            for name, e in result.estimates.items():
                s = e.support
                issued = bool(e.supplies_inference)
                item["estimates"][name] = dict(row=s.row, label=s.label, evidence=s.evidence,
                    limits=s.limits, reason=s.reason, inference=e.inference, issued=issued,
                    psi=number(e.psi), alpha=number(e.alpha), scale=e.scale,
                    ci=[number(x) for x in e.ci] if issued else None)
            item["phase"] = "returned"
        except Exception as exc:
            item.update(error=type(exc).__name__, message=str(exc))
        item["warnings"] = [[w.category.__name__, str(w.message)] for w in seen]
    print(json.dumps(item, allow_nan=False), flush=True)


for scene, row in [("both_4k", "G51.estimated"), ("known_4k", "G51.declared")]:
    check(scene, ("Q", "g"), row+" subject")
    check(scene, (), "hazard numerics, check citation vs hazard and full guard")
    check(scene, "hazard", "ordinary hazard evidence or experimental")
for guard in (("Q",), ("g",), ("g","Q")):
    check("both_4k", guard, "explicit refusal")
