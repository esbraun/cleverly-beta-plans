"""Compare two or three outputs of live.py field by field: live_cmp.py A B"""
import collections, json, sys, glob
def load(p): return {x["i"]: x for q in glob.glob(p + ".*") for x in map(json.loads, open(q))}
T = "ate_regimen[arm2 vs arm0 @ t=3]"
a, b = load(sys.argv[1]), load(sys.argv[2]); assert a.keys() == b.keys()
c = collections.Counter(); stay = []
def walk(x, y, tag):
    for f in x:
        if f == "components":
            for j, (u, v) in enumerate(zip(x[f], y[f], strict=True)): walk(u, v, tag + f".component{j}")
        elif x[f] != y[f]: c[tag, f, *( (x[f], y[f]) if f == "label" else ())] += 1
for i in a:
    for f in ("warn", "fitwarn"): c[f + " differ"] += a[i][f] != b[i][f]
    c["limits differ"] += a[i]["limits"] != b[i]["limits"]
    for v in ("est", "rep"):
        assert a[i][v].keys() == b[i][v].keys()
        for k in a[i][v]: walk(a[i][v][k], b[i][v][k], f"{v} {k}")
    if b[i]["est"][T]["label"] != "supported": stay.append(i)
print(len(a), "fits"); [print(" ", *k, n) if isinstance(k, tuple) else print(" ", k, n) for k, n in sorted(c.items(), key=str)]
print("not supported in second:", stay, "column pairs:", {tuple(map(tuple, x["est"][T]["cols"])) for x in b.values()})
