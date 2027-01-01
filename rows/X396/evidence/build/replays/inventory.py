from pathlib import Path
import cleverly
assert Path(cleverly.__file__).resolve().is_relative_to(Path("tmle/src").resolve())
"""Read small committed tables. No assumption of zero movement for missing draws."""

import csv
import json
import re
from pathlib import Path

from tests.studies.evidence.registry import property_record_files, registered

base = Path(__file__).parent
seen = []
for r in registered():
    sources = []
    for mod in (r.runner_module, r.properties_module):
        if not mod:
            continue
        f = r.artifacts.parents[2] / (mod.replace(".", "/") + ".py")
        if f.exists():
            sources.append(f.read_text(encoding="utf8"))
    src = "\n".join(sources)
    tags = []
    if re.search(r"""\brepeats["']?\s*[:=]\s*(?!1\b)\S""", src) or "repeated" in r.slug:
        tags.append("repeat")
    if "AdaptiveIPTW" in src or "adaptive-iptw" in r.slug:
        tags.append("AI")
    names = []
    for name in (
        "summary.csv",
        "properties.csv",
        "performance-tests.csv",
        "equivalence.csv",
    ):
        p = r.artifact(name)
        if not p.exists():
            continue
        with p.open(encoding="utf-8-sig") as f:
            for row in csv.DictReader(f):
                names.append(
                    [
                        name,
                        {
                            k: v
                            for k, v in row.items()
                            if k
                            in (
                                "scenario",
                                "estimand",
                                "property",
                                "cell",
                                "statistic",
                                "implementation",
                                "passed",
                                "metric",
                                "test",
                                "name",
                                "status",
                                "family",
                            )
                        },
                    ]
                )
    if any("repeat" in str(row).lower() for row in names):
        tags.append("table")
    missing = [n for n in property_record_files(r) if not r.artifact(n).exists()]
    info = dict(
        slug=r.slug,
        tags=tags,
        files=len(sources),
        rows=len(names),
        missing=missing,
        keys=list(r.scenarios),
        modules=[r.runner_module, r.properties_module],
    )
    seen.append(info)
    if tags:
        print(r.slug, tags, len(names), len(sources), str(list(r.scenarios))[:95])
with (base / "inventory.txt").open("w", newline="\n") as f:
    for item in seen:
        print(json.dumps(item), file=f)
old=[json.loads(s) for s in (base.parent/"inventory.txt").read_text().splitlines()]
assert [(x["slug"],x["rows"],x["tags"],x["keys"]) for x in old]==[(x["slug"],x["rows"],x["tags"],x["keys"]) for x in seen]
print("total",len(seen),sum(x["rows"] for x in seen),sum(bool(x["tags"]) for x in seen))
