"""Write one case file per held-out cell (heldout-case-N-I.json) so each runs in its own process."""
import json, sys
from pathlib import Path

E = Path(sys.argv[1])
for path in sorted(E.glob("cases-heldout-*.json")):
    n = path.stem.rsplit("-", 1)[1]
    for i, case in enumerate(json.loads(path.read_text())):
        (E / f"heldout-case-{n}-{i}.json").write_text(json.dumps([case]))
