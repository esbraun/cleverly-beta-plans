"""Draws of regimen_copy at one law. Arguments: name, seconds, processes, offset."""
import os, sys, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import regimen_copy as R
import numpy as np, pandas as pd
from multiprocessing import Pool

N, G = (0, 0, 0), (0, 0)
LAWS = {  # node-2 blip (1, L2, A1), node-1 effect (1, W1), effect of A1 on L2
    "null": dict(blip2=N, blip1=G),
    "study": dict(blip2=(-0.1, 1.2, -0.6), blip1=(0.3, 1.2), l2a=-0.8),
    "only1": dict(blip2=N, blip1=(0.3, 1.2)),                      # effect at node 1 only
    "only2": dict(blip2=(-0.1, 1.2, 0), blip1=G),                  # effect at node 2 only
    "weak": dict(blip2=(0, 0.15, 0), blip1=(0, 0.15)),
    "const05": dict(blip2=(0.05, 0, 0), blip1=(0.05, 0)),
    "const1": dict(blip2=(0.1, 0, 0), blip1=(0.1, 0)),
    "rare": dict(g1=(0.8, -2.5), g2=(-2, 0.3, 0.4)),               # a rare arm at both nodes, no effect
    "confounded": dict(g1=(3, -1), g2=(-0.2, 1.5, 0.8), main=(-0.2, 1.5, -0.5, 1)),
    "const2": dict(blip2=(0.2, 0, 0), blip1=(0.2, 0)),
}
CELLS = {k: dict(law=k) for k in LAWS}
CELLS |= {
    "null_v5": dict(law="null", V=5), "null_v20": dict(law="null", V=20),
    "null_n500": dict(law="null", n=500, V=5), "null_n8000": dict(law="null", n=8000),
    "null_mean": dict(law="null", node1="mean", node2="mean"),
    "const05_mean": dict(law="const05", node1="mean", node2="mean"),
    "const2_mean": dict(law="const2", node1="mean", node2="mean"),
    "null_mean1": dict(law="null", node1="mean"),
    "rare_known": dict(law="rare", known=True), "rare_n8000": dict(law="rare", n=8000),
    "rare_v5": dict(law="rare", V=5),
    "null_binary": dict(law="null", node1="binary", node2="binary"),
    "const05_binary": dict(law="const05", node1="binary", node2="binary"),
    "const1_binary": dict(law="const1", node1="binary", node2="binary"),
    "null_bic": dict(law="null", bic=True), "const2_bic": dict(law="const2", bic=True),
    "null_bic_v5": dict(law="null", bic=True, V=5), "const2_v5_bic": dict(law="const2", bic=True, V=5),
    "const1_mean": dict(law="const1", node1="mean", node2="mean"),
    "const1_mean_v5": dict(law="const1", node1="mean", node2="mean", V=5),
    "study_n500": dict(law="study", n=500, V=5),
}
FORMS = ("exact", "exactg", "kept")


def one(job):
    name, seed = job
    c = dict(CELLS[name]); R.set_law(**LAWS[c.pop("law")])
    n, V = c.pop("n", 2000), c.pop("V", 10)
    rng = np.random.default_rng([seed, 335])
    fold = rng.permutation(np.arange(n) % V)
    try:
        return R.fit(R.L.draw(n, seed), fold, V, forms=FORMS, **c)
    except np.linalg.LinAlgError:
        return None


def summary(d, label):
    e = d.psi - d.truth  # target: the value of the fit's own fold rules
    mse = np.mean(e**2); v = d["var"].mean(); row = dict(cell=label, draws=len(d))
    row |= dict(bias_sd=e.mean() / e.std(), needed=mse / v - 1, needed_se=(e**2).std() / v / len(d)**.5)
    row["today"] = R.covers(d.psi, d["var"], d.truth).mean()
    row["true_sd"] = R.covers(d.psi, d["var"] * mse / v, d.truth).mean()
    for f in FORMS:
        row |= {f"{f}_add": d[f].mean() / v, f"{f}_clip": np.maximum(d[f], 0).mean() / v}
        tot = d["var"] + np.maximum(d[f], 0)
        row[f"{f}_cov"] = R.covers(d.psi, tot, d.truth).mean()
        row[f"{f}_ratio"] = np.sqrt(tot).mean() / e.std()
        row[f"{f}_len"] = np.mean(np.sqrt(tot / d["var"]))
        row[f"{f}_sq_cov"] = R.covers(d.psi, d["var"] + d[f + "_sq"], d.truth).mean()
    return row


if __name__ == "__main__":
    name, secs, procs, off = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    t0, rows, bad = time.time(), [], 0
    with Pool(procs) as pool:
        def jobs():
            i = off
            while time.time() - t0 < secs:
                yield name, i; i += 1
        import itertools
        gen = jobs()
        while chunk := list(itertools.islice(gen, 16 * procs)):
            for r in pool.map(one, chunk, chunksize=4):
                rows.append(r) if r else None; bad += r is None
    d = pd.DataFrame(rows); d.to_csv(f"{sys.argv[5]}/{name}_{off}.csv", index=False)
    print(json.dumps({k: (round(float(v), 4) if not isinstance(v, str) else v) for k, v in summary(d, name).items()} | {"failed": bad}))
