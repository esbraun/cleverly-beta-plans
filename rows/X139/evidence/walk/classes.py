import sys, pickle, numpy as np
sys.path.insert(0, "/home/user/cleverly-tmle")
rec = pickle.load(open(sys.argv[1], "rb"))
walked = [r for r in rec if r["kw"].get("walk", True)]
for r in walked:
    p, s = r["problem"], r["initial"]
    c = p.size
    keys = {}
    for i in range(c):
        parts = [s.exits[:, i].tobytes(), p.slot_weight[i].tobytes()]
        if s.continuation is not None:
            parts.append(s.continuation[:, i].tobytes())
        keys.setdefault(b"".join(parts), []).append(i)
    # keys on hazards only (no weight), and on weight only
    kh = len({s.exits[:, i].tobytes() for i in range(c)})
    kw = len({p.slot_weight[i].tobytes() for i in range(c)})
    kl = len({s.continuation[:, i].tobytes() for i in range(c)}) if s.continuation is not None else 0
    print(f"c={c:4d} M={s.exits.shape[2]} classes={len(keys):4d} (exits {kh}, weight {kw}, lam {kl})")
