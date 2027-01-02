import json
import re
import sys
from pathlib import Path

for p in sorted(Path(sys.argv[1], "docs/examples").glob("*.ipynb")):
    d = json.loads(p.read_text())
    lines = p.read_text().splitlines()
    ids = []
    for c in d["cells"]:
        s = "".join(c["source"])
        if c.get("outputs"):
            ids.append(c["id"])
        for i, t in enumerate(s.splitlines()):
            if re.search(
                r'(?i)experimental|supported|support_label|support_reason|support_evidence|support_limits|support column|OutcomeTailWarning|\.support\b(?!\()|\blabels?\b|_plugin|_support["\x27]|["\x27]support["\x27]',
                t,
            ):
                print(p.stem, c["id"], i, t)
    print(p.stem, len(ids), ",".join(ids), file=sys.stderr)
