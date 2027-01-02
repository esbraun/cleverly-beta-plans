from pathlib import Path
import json
from collections import Counter
from hashlib import sha256

here = Path(__file__).parent
raw = (here / "base.jsonl").read_bytes()
assert raw == (here / "tmle.jsonl").read_bytes()
print("Identical", len(raw), sha256(raw).hexdigest())
rows = [json.loads(line) for line in raw.splitlines()]
reports = [d for k, d in rows if isinstance(d, dict)]
warnings = [d for k, d in rows if isinstance(d, list)]
values = [v for d in reports for v in d.values()]
print(
    len(warnings),
    "fits,",
    len(reports),
    "snapshots,",
    len(values),
    "estimates,",
    sum(map(len, warnings)),
    "warnings",
)
print("Restored means", Counter(v[1] for v in values if v[-1]))
print("Fresh reports")
for name, d in rows:
    if isinstance(d, dict) and not any(
        x in name for x in (" saved", " draw", " retarget", " replay")
    ):
        print(name, len(d), [k for k, v in d.items() if v[-1]])
