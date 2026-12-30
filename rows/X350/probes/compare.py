"""compare.py main.jsonl proto.jsonl: the counts that B2 to B4 of limits-2.md judge. Numbers are judged by limit_b1.py."""
import json, sys, collections
A, B = ([json.loads(x) for x in open(p)] for p in sys.argv[1:3]); c = collections.Counter(); bad = []
SHOWN = {"influence_curve"}
for a, b in zip(A, B, strict=True):
    assert a["i"] == b["i"]; ca, cb, an = a["causes"], b["causes"], b["any"]
    if isinstance(ca, list): c["refused by both" if isinstance(cb, list) and ca == cb else "REFUSAL DIFFERS"] += 1; continue
    full = b["full"]; many = len(b["seen"]) > 1; c["fits"] += 1; c[f"fits full={full}, causes seen {'2+' if many else '0-1'}"] += 1
    if not full:
        if not all(k in cb and (ca[k] or [])[2:] == (cb[k] or [])[2:] for k in ca): c["L2 A STATUS MOVED IN A SAMPLE THAT IS NOT FULL"] += 1; bad.append(("L2", b["i"]))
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
