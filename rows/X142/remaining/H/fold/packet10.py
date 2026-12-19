"""J2d rev 10 packet numbers: RSS against traced and margined draw (every RSS file), worker shares and the
parent multiple at j > 1 per family over F 3, 5, 10, and calibrated ranges of fitted and of checked cells.
Usage: packet10.py CONSTANTS.json  (PYTHONPATH = J2d src, J2D_MARGIN = 1.35)."""
import collections, json, os, sys
from pathlib import Path
from cleverly.longitudinal import _memory_guard as G
G.MARGIN = float(os.environ.get("J2D_MARGIN", G.MARGIN))

HERE = Path(__file__).parent
G.CONSTANTS.update(json.load(open(sys.argv[1])))
FILES = ["g5", "g20a", "g20b", "g20c", "g100", "refit-5000", "refit-20000", "refit-100000", "sep", "rev10", "rev11", "bins", "bins-5k", "bins-low", "bins-check", "dens", "dens-5k", "dens-20k", "dens-100k", "dens-check"]  # rev 11c: bins; rev 11d: dens
rows = [json.loads(l) for f in FILES for l in open(HERE / f"{f}.jsonl")]
ok = [r for r in rows if r["status"] == "ok" and r.get("counts")]
FAMILY = {"ltmle_eos": "ltmle", "ltmle_surv": "ltmle", "msm": "ltmle", "sdr": "sdr", "sdr_surv": "sdr",
          "ipsi": "ipsi", "ipsi_surv": "ipsi", "mtp": "ltmle_continuous", "sdr_mtp": "sdr_continuous",
          "hz_point": "hazard_one_node", "hz_back": "hazard_backward", "hz_path": "hazard_paths",
          "hz_policy": "hazard_paths", "hz_separable": "hazard_separable", "learned": "ltmle"}


def fitted(r):  # as fit.py
    if r["family"] == "rev10" and r["est"] == "hz_separable":
        return True
    return (r["family"] in ("im", "f10", "wide", "mtp", "msm", "hz_point", "hz_back", "hz_path", "hz_policy", "hz_sep", "big", "rev10_big", "rev11", "bins", "bins_low", "dens", "h_width", "h_tpair")
            or (r["family"] == "extra" and r["J"] > 1 and not r["censor"])) and r["repeats"] == 1 and not r["boot"] \
        and not r["censor"] and r["n_jobs"] == 1 and not r.get("default")


def counts(r):
    c = dict(r["counts"]); c["horizons"] = tuple(c["horizons"])
    if r["est"] == "hz_separable":
        c["family"] = "hazard_separable"
    if r.get("density") in ("index", "classifier") and not c["family"].endswith(r["density"]):  # rev 11d: the density route's family
        c["family"] = c["family"] + "_" + r["density"]
        if r["density"] == "classifier":
            c["bins"] = 0
    return G.FitCounts(**c)


def key(r):
    return (r["est"], r["T"], r["R"], r["folds"], r["H"], r.get("J", 1), r.get("B"), r["n"], r.get("P", 2), r.get("outcome", "glm"))


grid = {}
for r in ok:
    if r["repeats"] == 1 and not r["boot"] and not r["censor"]:
        grid.setdefault(key(r), r)
grid_any = {k[:-1]: v for k, v in grid.items()}  # the GLM and least-squares peaks agree (review 2), either twin
print("== cold RSS rise against the traced peak and the margined draw prediction")
worst = 0
for f in ("rss", "rss10", "rss10b"):
    for l in open(HERE / f"{f}.jsonl"):
        r = json.loads(l)
        r.setdefault("J", 1)
        g = grid.get(key({**r, "P": 2})) or grid_any.get(key({**r, "P": 2})[:-1])
        if r["status"] != "ok" or g is None:
            print(f, r["est"], r["n"], r["threads"], r["status"], "no traced twin"); continue
        pred = G.MARGIN * G.draw_bytes(counts(g))
        ratio = r["rss_rise"] / g["peak"]; worst = max(worst, ratio)
        bind = G.draw_bytes(counts(g)) / g["peak"]
        print(f"{f:7} {r['est']:12} T{r['T']} R{r['R']} F{r['folds']} {r['n']:>6} threads={r['threads']:7} draw/traced {bind:.2f}  rss/traced {ratio:.2f}  margined/rss {pred / r['rss_rise']:.2f}")
print(f"largest rss/traced: {worst:.2f}")
print("\n== workers (100k): per-worker RSS peak / one-worker traced peak; parent traced j>1 / j=1")
share = collections.defaultdict(float); parent = collections.defaultdict(lambda: 1.0)
for f in ("workers-100k", "workers-f5-100k", "workers-f10-100k"):
    w = [json.loads(l) for l in open(HERE / f"{f}.jsonl")]
    base = {(r["est"], r["T"], r["folds"], r.get("boot", 0)): r for r in w if r["n_jobs"] == 1}
    for r in w:
        if r["n_jobs"] == 1:
            continue
        b = base[(r["est"], r["T"], r["folds"], r.get("boot", 0))]
        s = r["worker_max"] / b["parent_traced"]; m = r["parent_traced"] / b["parent_traced"]
        if not r.get("boot"):
            fam = FAMILY[r["est"]]
            share[fam] = max(share[fam], s); parent[fam] = max(parent[fam], m)
        print(f"{r['est']:12} T{r['T']} F{r['folds']:>2} boot{r.get('boot', 0)} j{r['n_jobs']}  worker/draw {s:.2f}  parent j/1 {m:.2f}")
print("worker share w by family (max over F):", {k: round(v, 2) for k, v in sorted(share.items())})
print("parent multiple m by family (max over F, at least 1):", {k: round(v, 2) for k, v in sorted(parent.items())})
for label, which in (("fitted", True), ("checked", False)):
    print(f"\n== ranges of {label} cells per family")
    rng = collections.defaultdict(lambda: collections.defaultdict(set))
    for r in ok:
        if r.get("default") or fitted(r) != which:
            continue
        c = counts(r)
        for name, v in (("n", c.n), ("T", c.n_times), ("R", c.plans), ("J", c.causes), ("F", c.folds), ("p", c.width), ("B", c.bins), ("U", c.paths or 0), ("H", len(c.horizons))):
            rng[c.family][name].add(v)
    for fam, d in sorted(rng.items()):
        print(fam, {k: (min(v), max(v)) for k, v in d.items()})
