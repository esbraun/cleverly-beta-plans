"""Enumerate declared studies. Inspect one design draw, never run an estimator."""

import json
import time
from pathlib import Path

from tests.studies.evidence.registry import registered

records = registered()
table = {}
for r in records:
    key = r.artifacts.name
    table[key] = {
        "slug": r.slug,
        "runner": r.runner_module,
        "policy": r.publication_policy,
        "sizes": {
            s: [r.n_of(s), r.replicates_of(r.implementation, s)] for s in r.scenarios
        },
    }
Path("../tmp/catalog.json").write_text(json.dumps(table, indent=1), encoding="utf8")
print(len(records))
for r in records:
    key = r.artifacts.name
    if key not in Path("../tmp/added.txt").read_text().split() and key not in (
        "medoutcon",
        "medshift",
        "riesz_regimen",
        "tmle3",
        "survtmle",
        "stremr",
    ):
        continue
    try:
        run = r.runner()
        seen = set()
        for s in r.scenarios:
            f, _ = run.draw_scenario(s, r.n_of(s), 0)
            desc = " ".join(f.columns)
            if desc not in seen:
                print(key, s, r.n_of(s), desc[:160])
                seen.add(desc)
    except (KeyError, ValueError, TypeError, AttributeError) as err:
        print(key, repr(err)[:100])
print(time.process_time())
