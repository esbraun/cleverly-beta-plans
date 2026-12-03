import sys, pickle, numpy as np
rec = pickle.load(open("/tmp/claude-0/x139-walk/cap_400_disc.pkl", "rb"))
r = [r for r in rec if r["kw"].get("walk", True)][-1]
p, s = r["problem"], r["initial"]
ex = {}
for i in range(p.size):
    ex.setdefault(s.exits[:, i].tobytes(), []).append(i)
for k, rows in ex.items():
    ws = {p.slot_weight[i].tobytes(): i for i in rows}
    if len(ws) > 1:
        a, b = list(ws.values())[:2]
        d = np.abs(p.slot_weight[a] - p.slot_weight[b]); m = np.max(np.abs(p.slot_weight[a]))
        print("class with", len(ws), "weights; rows", a, b, "max rel diff", d.max() / m, "count", len(rows))
        sizes = {}
        for i in rows: sizes[p.slot_weight[i].tobytes()] = sizes.get(p.slot_weight[i].tobytes(), 0) + 1
        print(" sizes", list(sizes.values()))
