"""Inventory registered study declarations without invoking a draw or a runner."""
from pathlib import Path
from functools import cache
import re
from tests.studies.evidence.registry import registered

@cache
def source(module):
    return Path(module).read_text() if module.endswith(".py") and Path(module).is_file() else ""

records = registered()
sites = set()
count = 0
for r in records:
    matched = {m for m in r.modules if m.startswith("tests/") and "/evidence/" not in m and re.search(r"\bDRTMLE\b",source(m))}
    if not matched:
        continue
    sites.update(matched)
    count += 1
    print(r.slug, len(r.scenarios), r.cells, ",".join(sorted({Path(m).stem for m in matched})))
print(len(records), "registrations", count, "candidate records", len(sites), "modules")
for m in sorted(sites):
    for i, line in enumerate(source(m).splitlines(),1):
        if re.search(r"\bDRTMLE\(|estimands\s*=|['\"]estimands['\"]\s*:|\bREQUESTS\s*=|\bESTIMANDS\s*=|effect_modification\s*=",line):
            print(Path(m).name, i, line.strip()[:140])
# Count literal narrow first-fit requests. List dynamic settings above for review.
# Reported targets can be a subset of a joint fit.
import ast
def narrow(module):
    for node in ast.walk(ast.parse(source(module))):
        if isinstance(node, ast.keyword) and node.arg == "estimands":
            values = [node.value]
        elif isinstance(node, ast.Dict):
            values = [v for k,v in zip(node.keys,node.values) if isinstance(k,ast.Constant) and k.value=="estimands"]
        else:
            continue
        for v in values:
            try:
                x = ast.literal_eval(v)
            except (TypeError, ValueError):
                continue
            if isinstance(x,str):
                x = (x,)
            if x and set(x) - {"ey_obs"} in ({"ey0"},{"ey1"}):
                yield (module, v.lineno, x)
hits = {m:list(narrow(m)) for m in sites}
print("literal candidates", [h for rows in hits.values() for h in rows])
print("registered scenarios with literal candidates", sum(len(r.scenarios) for r in records if any(hits.get(m) for m in r.modules)))
