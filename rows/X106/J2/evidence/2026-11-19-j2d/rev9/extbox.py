"""Rev 11b: the in-range predicate from the cells.  Fitted bounds per family (max of each FitCounts field over
fitted cells), and each checked extension as the box of its checked cells (max of every field), so a field
an extension row leaves out is bounded by what was checked.  Checked cells below 1.32 x peak are excluded.
Usage: extbox.py  (PYTHONPATH = the grid's src, J2D_MARGIN = 1.35)."""
import collections, dataclasses, json, os
from pathlib import Path
from cleverly.longitudinal import _memory_guard as G
G.MARGIN = float(os.environ.get("J2D_MARGIN", G.MARGIN))
HERE = Path(__file__).parent
G.CONSTANTS.update(json.load(open(HERE / "constants.json")))
exec(open(HERE / "packet10.py").read().split("grid = {}")[0].split("G.CONSTANTS.update")[0])  # imports only
FILES = ["g5", "g20a", "g20b", "g20c", "g100", "refit-5000", "refit-20000", "refit-100000", "sep", "rev10", "rev11", "bins", "bins-5k"]  # rev 11c: bins
rows = [json.loads(l) for f in FILES for l in open(HERE / f"{f}.jsonl")]
rows = [r for r in rows if r["status"] == "ok" and r.get("counts") and not r.get("default")]
src = open(HERE / "packet10.py").read()
exec(src[src.index("def fitted"):src.index("def key")])


def fields(r, c):
    return dict(n=c.n, T=c.n_times, plans=c.plans, causes=c.causes, folds=c.folds, width=c.width, bins=c.bins,
                paths=c.paths or 0, horizons=len(c.horizons), repeats=c.repeats, bootstrap=c.bootstrap,
                levels=r.get("levels", 2), censored=int(bool(r.get("censor"))), msm=int(c.msm))


fit = collections.defaultdict(lambda: collections.defaultdict(lambda: (10**9, 0)))
for r in rows:
    if fitted(r):
        c = counts(r)
        for k, v in fields(r, c).items():
            lo, hi = fit[c.family][k]; fit[c.family][k] = (min(lo, v), max(hi, v))
print("== fitted bounds")
for fam, d in sorted(fit.items()):
    print(fam, {k: v for k, v in d.items()})
groups = collections.defaultdict(lambda: collections.defaultdict(int))
print("\n== checked extensions (box of the checked cells, ratio >= 1.32)")
for r in rows:
    if fitted(r):
        continue
    c = counts(r)
    ratio = G.predicted_bytes(dataclasses.replace(c, jobs=1)) / r["peak"]
    f = fields(r, c)
    over = tuple(k for k, v in f.items() if not (fit[c.family][k][0] <= v <= fit[c.family][k][1]))
    if ratio < 1.32:
        print("excluded", c.family, over, round(ratio, 2)); continue
    if not over:
        continue
    g = groups[(c.family, over)]
    for k, v in f.items():
        g[k] = max(g[k], v)
    g["cells"] += 1; g["min_ratio"] = min(g.get("min_ratio", 9), round(ratio, 2)) if g["cells"] > 1 else round(ratio, 2)
for (fam, over), g in sorted(groups.items()):
    print(fam, over, dict(g))
