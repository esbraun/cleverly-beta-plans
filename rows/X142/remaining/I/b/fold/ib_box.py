"""X142 I-b: the table-free families' lines of ``extbox.out`` (part H's ``extbox.py`` logic).

Usage: ib_box.py CONSTANTS.json > extbox-ib.out   (PYTHONPATH = cleverly-tmle src)

Fitted bounds: each FitCounts field's range over the fitted traced cells at up to 100,000 units.
The fitted cells above 100,000 units (the scale set) ran only at some shapes, so they are not
bounds: they form extension boxes like checked cells (design rev 3.1, "Fit"; review 1 finding 7),
so a fit above 100,000 units is in range only within the shapes measured there.  Checked
extensions: the box of the checked traced cells outside the bounds (ratio >= 1.32), grouped by the
fields they leave.  Then the floor check: no checked cell inside a bound reads below 1.32.
"""
import collections, contextlib, dataclasses, io, json, os, runpy, sys

HERE = os.path.dirname(os.path.abspath(__file__))
out = sys.argv[1]
argv = sys.argv
sys.argv = ["ib_fit.py", os.path.join(HERE, ".ib_box-constants.json")]
with contextlib.redirect_stdout(io.StringIO()):
    g = runpy.run_path(os.path.join(HERE, "ib_fit.py"))
os.remove(sys.argv[1])
G, rows = g["G"], g["rows"]
G.CONSTANTS.update(json.load(open(out)))


LARGEST_BOUND = 100000


def boxed(r):
    return r["_kind"] == "checked" or (r["_kind"] == "fitted" and r["_counts"].n > LARGEST_BOUND)


def fields(r, c):
    return dict(n=c.n, T=c.n_times, plans=c.plans, causes=c.causes, folds=c.folds, width=c.width, bins=c.bins,
                paths=c.paths or 0, horizons=len(c.horizons), repeats=c.repeats, bootstrap=c.bootstrap,
                levels=r.get("levels", 2), censored=int(bool(r.get("censor"))), msm=int(c.msm))


traced = [r for r in rows if r["mode"] == "traced" and r["_kind"] in ("fitted", "checked")]
fit = collections.defaultdict(lambda: collections.defaultdict(lambda: (10**9, 0)))
for r in traced:
    if r["_kind"] == "fitted" and r["_counts"].n <= LARGEST_BOUND:
        c = r["_counts"]
        for k, v in fields(r, c).items():
            lo, hi = fit[c.family][k]
            fit[c.family][k] = (min(lo, v), max(hi, v))
print("== fitted bounds")
for fam, d in sorted(fit.items()):
    print(fam, {k: v for k, v in d.items()})
groups = collections.defaultdict(lambda: collections.defaultdict(int))
bad = []
print("\n== checked extensions (box of the checked cells, ratio >= 1.32)")
for r in traced:
    if not boxed(r):
        continue
    c = r["_counts"]
    ratio = G.predicted_bytes(dataclasses.replace(c, jobs=1)) / r["_value"]
    f = fields(r, c)
    over = tuple(k for k, v in f.items() if not (fit[c.family][k][0] <= v <= fit[c.family][k][1]))
    if ratio < 1.32:
        if not over:
            bad.append((r["id"], round(ratio, 3)))
        print("excluded", c.family, over, round(ratio, 2))
        continue
    if not over:
        continue
    grp = groups[(c.family, over)]
    for k, v in f.items():
        grp[k] = max(grp[k], v)
    grp["cells"] += 1
    grp["min_ratio"] = min(grp.get("min_ratio", 9), round(ratio, 2)) if grp["cells"] > 1 else round(ratio, 2)
for (fam, over), grp in sorted(groups.items()):
    print(fam, over, dict(grp))
print("\n== floor check (checked cells inside the range below 1.32):", "none" if not bad else bad)
sys.exit(1 if bad else 0)
