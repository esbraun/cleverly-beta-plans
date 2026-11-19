"""J2d rev 9: refit every grid cell the unpenalized GLM refused as singular with a least-squares
outcome regression (``outcome="linear"``), same counts otherwise. Usage: refit.py N OUT.jsonl SRC.jsonl ...

Declared before the grid ended (runs.sh). Same recording as grid.py (it imports grid.py's loop
pieces by running the same code path on the listed cases).
"""
import json, sys
n, out, srcs = sys.argv[1], sys.argv[2], sys.argv[3:]
cases = []
for p in srcs:
    for l in open(p):
        r = json.loads(l)
        if str(r["n"]) == n and r["status"] == "refused" and "singular" in (r["error"] or "") and not r["est"].startswith("hz_"):
            c = {k: r[k] for k in r if k not in ("n", "status", "error", "peak", "retained", "seconds", "counts", "guard_calls")}
            c["outcome"] = "linear"
            cases.append(c)
json.dump(cases, open(out + ".cases.json", "w"))
sys.argv = ["grid.py", n, out, "@" + out + ".cases.json"]
exec(open(__file__.rsplit("/", 1)[0] + "/grid.py").read())
