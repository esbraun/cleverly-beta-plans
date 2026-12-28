"""Compare neighbours.py outputs before and after."""
import json, sys
a, b = (json.load(open(q)) for q in sys.argv[1:3]); assert a.keys() == b.keys()
def flat(r, k): 
    if not isinstance(r, list): return {k: r}
    out = {k: r[:-1] if r and isinstance(r[-1], list) else r}
    if len(r) > 8 and isinstance(r[-1], list):
        for j, c in enumerate(r[-1]): out |= flat(c, f"{k}.component{j}")
    return out
for t in a:
    if isinstance(a[t], str) or isinstance(b[t], str): print(f"{t}: refused", a[t] == b[t], a[t] if isinstance(a[t], str) else ""); continue
    x, y = ({t: z[t]} if isinstance(z[t], list) else z[t] for z in (a, b)); fx = {}; fy = {}
    for k in x: fx |= flat(x[k], k); fy |= flat(y[k], k)
    new = []; other = []
    for k in fx:
        if fx[k] == fy[k]: continue
        if k.split(":")[0] in ("est", "rep") and fx[k][:4] == fy[k][:4] and fx[k][5] == fy[k][5] and fx[k][8:] == fy[k][8:]:
            (new if fx[k][4] != fy[k][4] else other).append(k + (f" {fx[k][4]}->{fy[k][4]}" if fx[k][4] != fy[k][4] else " reason"))
        else: other.append("NUMBERS " + k)
    rows = {v[5] for v in fy.values() if isinstance(v, list) and len(v) > 6}
    print(f"{t}: {rows} gains {[n for n in new if n.startswith('est')]} in repeat {len([n for n in new if n.startswith('rep')])}; other {other}")
