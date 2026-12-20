"""Read-only cross-check of G-main endpoint accounting and survival nominal tails."""
import json
import math
from pathlib import Path
import random
from scipy.stats import binom

random.seed(7121902)
root = Path("runs/G-main")
rows = [json.loads(s) for group in ("primary", "descriptive")
        for s in (root / f"summary-{group}.jsonl").read_text().splitlines()]
assert len({r["cell"] for r in rows}) == len(rows) == 9
assert sum(r["trials"] for r in rows) == 4100
for record in rows:
    cell = record["cell"]
    totals = {}
    assert record["base"] == 7121902
    for label, v in record["events"].items():
        support, rung, rule, role = label.split("|")
        key = (rule, role)
        totals[key] = totals.get(key, 0) + v["n"]
        assert 0 <= v["count"] <= v["n"]
        assert v["rate"] == v["count"] / v["n"]
        assert math.isclose(v["mcse"]**2, v["rate"]*(1-v["rate"])/v["n"], abs_tol=1e-14)
        if cell == "survival" and role == "null":
            print(json.dumps(dict(cell=cell, endpoint=label, n=v["n"], count=v["count"],
                                  reference=.05, nominal_tail=float(binom.sf(v["count"]-1,v["n"],.05)),
                                  separate_from_screen=True)))
    for (rule, role), n in totals.items():
        assert n == (500 if role in ("null", "null_tie") else 100), (cell, rule, role, n)
    if cell == "reassignment":
        for case, limit in (("null", 500), ("interaction",100)):
            assert sum(v["n"] for label, v in record["reassignment_by_tie"].items()
                       if label.split("|")[2] == case) == limit
    print(json.dumps(dict(cell=cell, totals={"|".join(k): v for k,v in totals.items()})))
