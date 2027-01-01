"""Read registered summary and gate tables only. Never sample."""
import csv
import re
from collections import Counter
from tests.studies.evidence.registry import registered

studies = registered()
seen = Counter()
hits = Counter()
terms = re.compile(r"rmst|rmtl|restricted[ _-]mean|time lost", re.I)
for s in studies:
    for f in ("summary.csv", "properties.csv", "performance-tests.csv", "equivalence.csv"):
        path = s.artifacts / f
        if not path.is_file():
            continue
        with path.open(newline="") as stream:
            for row in csv.DictReader(stream):
                seen[f] += 1
                if terms.search(" ".join(str(v) for v in row.values())):
                    hits[s.artifacts.name, f] += 1
print(len(studies), seen, hits)
from tests.studies.full_refit_bootstrap_properties import RMST_HORIZON
from tests.studies import point_survival_properties as point

# The two grid adapters read all visits before their restriction.
horizons = {"full_refit_bootstrap": RMST_HORIZON,
            "point_survival": int(point.LABELS["rmst_5"][2].split("@ t=")[1][:-1])}
assert {s for s, _ in hits} == set(horizons) | {"continuous_survival_functionals"}
print("grid candidates", horizons, "moved", sum(h == 2 for h in horizons.values()))
