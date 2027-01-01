import csv
import re
from tests.studies.evidence.registry import registered

records = registered()
hits = {}
cols = set()
rows = files = 0
matched = set()
counts = 0
warn = set()
for s in records:
    names = {e for group in s.scenarios.values() for e in group}
    if any(re.search(r"(^|[^a-z])(att|atc)($|[^a-z])", e.lower()) for e in names):
        hits[s.slug] = s
    for path in s.artifacts.glob("*.csv"):
        with path.open(encoding="utf8", newline="") as f:
            reader = csv.reader(f)
            head = next(reader, [])
            cols.update(
                c for c in head if "warn" in c.lower() or "propensity" in c.lower()
            )
            keys = [
                j
                for j, c in enumerate(head)
                if c in ("estimand", "parameter", "target")
            ]
            for row in reader:
                if not row:
                    continue
                rows += 1
                if any(j < len(row) and row[j].lower() in ("att", "atc") for j in keys):
                    matched.add(s.slug)
                    counts += 1
                    warn.update(c for c in head if "warn" in c.lower())
            files += 1
print(len(records), files, rows, sorted(cols))
print(len(hits), *sorted(hits))
print(counts, sorted(warn), *sorted(matched))
