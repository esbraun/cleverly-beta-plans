"""J2d rev 9 packet numbers from the committed runs: RSS against the margined prediction, worker shares,
calibrated ranges. Usage: packet.py CONSTANTS.json  (PYTHONPATH = J2d src)."""
import collections, json, sys
from pathlib import Path
from cleverly.longitudinal import _memory_guard as G
import os as _os
G.MARGIN = float(_os.environ.get("J2D_MARGIN", G.MARGIN))  # rev 10: 1.35

HERE = Path(__file__).parent
G.CONSTANTS.update(json.load(open(sys.argv[1])))
FILES = ["g5", "g20a", "g20b", "g20c", "g100", "refit-5000", "refit-20000", "refit-100000", "sep"]
rows = [json.loads(l) for f in FILES for l in open(HERE / f"{f}.jsonl")]
ok = [r for r in rows if r["status"] == "ok" and r.get("counts")]


def counts(r):
    c = dict(r["counts"]); c["horizons"] = tuple(c["horizons"])
    if r["est"] == "hz_separable":
        c["family"] = "hazard_separable"
    return G.FitCounts(**c)


def key(r):
    return (r["est"], r["T"], r["R"], r["folds"], r["H"], r["J"], r["B"], r["n"], r.get("P", 2))


grid = {key(r): r for r in ok if r["repeats"] == 1 and not r["boot"] and not r["censor"]}
print("== cold RSS rise against the traced peak and the margined draw prediction")
for l in open(HERE / "rss.jsonl"):
    r = json.loads(l)
    g = grid.get(key({**r, "P": 2}))
    if r["status"] != "ok" or g is None:
        print(r["est"], r["n"], r["threads"], r["status"], "no traced twin"); continue
    pred = G.MARGIN * G.draw_bytes(counts(g))
    print(f"{r['est']:11} {r['n']:>6} threads={r['threads']:7} rss/traced {r['rss_rise'] / g['peak']:.2f}  margined/rss {pred / r['rss_rise']:.2f}")
print("\n== workers (100k): per-worker RSS peak / one-worker traced peak, parent traced j>1 / j=1")
w = [json.loads(l) for l in open(HERE / "workers-100k.jsonl")]
base = {(r["est"], r["T"], r["folds"], r.get("boot", 0)): r for r in w if r["n_jobs"] == 1}
share = collections.defaultdict(float)
for r in w:
    if r["n_jobs"] == 1:
        continue
    b = base[(r["est"], r["T"], r["folds"], r.get("boot", 0))]
    s = r["worker_max"] / b["parent_traced"]
    if not r.get("boot"):
        g = grid.get(key({**r, "J": r.get("J", 1), "B": r.get("B"), "P": 2, "n": 100000}))
        fam = counts(g).family if g else r["est"]
        share[fam] = max(share[fam], s)
    print(f"{r['est']:10} T{r['T']} F{r['folds']} boot{r.get('boot', 0)} j{r['n_jobs']}  worker/draw {s:.2f}  parent j/1 {r['parent_traced'] / b['parent_traced']:.2f}")
print("worker share by family (max):", {k: round(v, 2) for k, v in share.items()})
print("\n== calibrated ranges (fitted cells) per family")
rng = collections.defaultdict(lambda: collections.defaultdict(set))
for r in ok:
    c = counts(r)
    for name, v in (("n", c.n), ("T", c.n_times), ("R", c.plans), ("J", c.causes), ("F", c.folds), ("p", c.width), ("B", c.bins), ("U", c.paths or 0), ("H", len(c.horizons))):
        rng[c.family][name].add(v)
for fam, d in sorted(rng.items()):
    print(fam, {k: (min(v), max(v)) for k, v in d.items()})
