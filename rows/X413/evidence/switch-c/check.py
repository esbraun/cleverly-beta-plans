import json
import re
import sys
from pathlib import Path

bad = []
for p in sorted(Path(sys.argv[1], "docs/examples").glob("*.ipynb")):
    for c in json.loads(p.read_bytes())["cells"]:
        s = "".join(c["source"])
        if c["cell_type"] == "code":
            for line in s.splitlines():
                if (
                    "unsupported" not in line
                    and not line.strip().startswith("#")
                    and re.search(
                        r'\.support\.(label|reason|row)|["\x27](bootstrap_support|support_reason|support|support_evidence|support_limits)["\x27]|\.status\b|\.label\b|_plugin|experimental|supported',
                        line,
                    )
                    and not re.search(r"\.report\(|\.diagnostics\.|\.check\(", line)
                ):
                    bad.append((p.stem, c["id"], line))
for row in bad:
    print(*row)
if bad:
    sys.exit(f"{len(bad)} label reads")
