"""After the miss of B1, not a new judgement: how far apart are two hazard fits of one sample? diagnose.py a.jsonl b.jsonl"""
import json, sys
A, B = ([json.loads(x) for x in open(p)] for p in sys.argv[1:3])
for a, b in zip(A, B, strict=True):
    g = [(abs(a[t][k][j] - b[t][k][j]) / (a[t][k][1] or 1), t, k, "estimate" if j == 0 else "se") for t in ("causes", "any") if isinstance(a[t], dict) for k in a[t] if "regimen[" in k for j in (0, 1)]
    s = [k for t in ("causes", "any") if isinstance(a[t], dict) for k in a[t] if "regimen[" in k and a[t][k][2:] != b[t][k][2:]]
    m = max(g)
    if m[0] > 1e-9 or s: print(a["i"], "n", a["n"], "K", a["K"], "full", a["full"], "static", a["static"], "weights", a["wt"], f"largest gap {m[0]:.2g} standard errors", m[1:], "status or label moved:", s)
