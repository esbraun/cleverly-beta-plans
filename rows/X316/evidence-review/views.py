"""Count label checks and base-to-head changes by visit, from the raw captures.

usage: views.py <width-census directory>
"""
import collections, glob, gzip, json, os, re, sys

root = sys.argv[1]
def load(side):
    out = {}
    for path in glob.glob(f"{root}/shard-{side}-*/*.json.gz"):
        v = json.load(gzip.open(path))["value"]
        out[v["index"]] = v["capture"]
    return out
base, head = load("base"), load("head")
total, reason, opened, label = (collections.Counter() for _ in range(4))
before = collections.Counter()
odd = []
for i in head:
    for phase in ("report", "repeat"):
        a, b = base[i]["views"][phase], head[i]["views"][phase]
        assert a.keys() == b.keys()
        for name in b:
            visit = int(re.search(r"t=(\d)", name)[1])
            for j, (x, y) in enumerate(zip([a[name], *a[name]["components"]], [b[name], *b[name]["components"]], strict=True)):
                kind = "target" if name == "ate_regimen[arm2 vs arm0 @ t=3]" and j == 0 else "other"
                key = (phase, visit, kind)
                total[key] += 1
                before[key + (y["before"]["label"],)] += 1
                label[key + (x["after"]["label"], y["after"]["label"])] += 1
                reason[key] += x["after"]["reason"] != y["after"]["reason"]
                op = lambda v: [r for r in v["reads"] if v["decisions"].get(str(r), {}).get("open")]
                opened[key] += op(x) != op(y)
                if kind == "other" and visit == 3 and op(x) == op(y):
                    odd.append((i, phase, name, j))
for title, c in (("checks", total), ("pre-width", before), ("labels", label), ("reasons changed", reason), ("open lists changed", opened)):
    print(title, *sorted(c.items()), sep="\n  ")
print("neighbour with equal open lists", odd)
