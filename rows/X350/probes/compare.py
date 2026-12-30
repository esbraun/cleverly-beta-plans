"""compare.py main.jsonl proto.jsonl: the counts that limits.md judges."""
import json, sys, collections
A, B = ([json.loads(x) for x in open(p)] for p in sys.argv[1:3]); c = collections.Counter(); bad = []
SHOWN = {"influence_curve"}
close = lambda u, v: u == v or (isinstance(u, float) and isinstance(v, float) and (abs(u - v) <= 1e-9 or (u != u and v != v)))
eq = lambda x, y: x is y or (x is not None and y is not None and len(x) == len(y) and all(close(u, v) for u, v in zip(x, y)))
num = lambda x, y: all(close(u, v) for u, v in zip(x[:2], y[:2]))
for a, b in zip(A, B, strict=True):
    assert a["i"] == b["i"]; ca, cb, an = a["causes"], b["causes"], b["any"]
    if isinstance(ca, list): c["refused by both" if isinstance(cb, list) and ca == cb else "REFUSAL DIFFERS"] += 1; continue
    full = b["full"]; many = len(b["seen"]) > 1; c["fits"] += 1; c[f"fits full={full}, causes seen {'2+' if many else '0-1'}"] += 1
    own = [k for k in ca if "regimen[" in k]
    if not all(eq(ca[k], cb[k]) for k in own): c["L1 A REPORTED ESTIMATE MOVED"] += 1; bad.append(("L1", b["i"]))
    der = [k for k in ca if k not in own and k != "table"]
    if any(ca[k] and cb[k] and not num(ca[k], cb[k]) for k in der): c["L1 A NUMBER MOVED"] += 1; bad.append(("L1n", b["i"]))
    if not full:
        if not all(eq(ca[k], cb[k]) for k in ca): c["L2 A STATUS MOVED IN A SAMPLE THAT IS NOT FULL"] += 1; bad.append(("L2", b["i"]))
        continue
    if an["T"][0] == "error" : continue
    for k in ("T", "S", "logT", "seen", "dT", "rmst", "drmst"):
        if not cb[k]: continue
        c[f"full: {k}"] += 1; c[f"full: {k} shown by main"] += ca[k][2] in SHOWN
        if cb[k][2] in SHOWN: c[f"L3 {k} SHOWN"] += 1; bad.append(("L3", k, b["i"]))
        if k in ("T", "dT", "rmst", "drmst") and an[k][2] in SHOWN: c[f"L4 THE ANY-EVENT FIT SHOWS {k}"] += 1; bad.append(("L4", k, b["i"]))
    if cb["table"][1] == cb["table"][1]: c["L3 table SHOWN"] += 1; bad.append(("L3 table", b["i"]))
    for k in ("1-2", "last visit"):
        if cb.get(k): c[f"full: {k}"] += 1; c[f"full: {k} shown by main"] += ca[k][2] in SHOWN; c[f"full: {k} shown by prototype"] += cb[k][2] in SHOWN
for k in sorted(c): print(f"{c[k]:6d}  {k}")
print("cases:", bad[:20])
