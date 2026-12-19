"""X142 I-b: the table-free families' worker share ``(F, w, m, c)``, by X157-F7's program.

Usage: ib_share.py CONSTANTS.json   (PYTHONPATH = cleverly-tmle src; run beside ib_fit.py)

The ``jobs`` records (resident, 2 and 4 workers, 3 and 10 folds, n 20,000 and 100,000) are read
through an adapter of ``fitshare.py``'s rows: G = P = the resident rise of parent and children
above the process before the fit (``rss_gap.py``'s ``rise``, the same baseline as X157's
``adjusted``), ``draw`` = ``draw_bytes`` under the I-b constants at the record's counts,
``band`` = ``band_bytes``.  X157's archived and drift rows do not apply.  Each fold count is fitted
on its own rows; a shape's two n give the growth constraint.  Prints the points, every row's
reading, and the JSON points on the last line.
"""
import json, os, sys
from pathlib import Path

from cleverly.longitudinal import _memory_guard as G

HERE = Path(__file__).resolve().parent
FITSHARE = Path(os.environ["FITSHARE"])  # cleverly-tmle tests/diagnostics/x106_j2d_memory/x157/fit
sys.path.insert(0, str(FITSHARE))
import fitshare as F  # noqa: E402

G.CONSTANTS.update(json.load(open(sys.argv[1])))
counts = {json.loads(l)["id"]: json.loads(l)["counts"] for l in open(HERE / "rss-counts.jsonl")}
rows = []
for path in sorted((HERE.parent / "out").glob("j-*.json")):
    r = json.load(open(path))
    c = dict(counts[r["id"]])
    c["horizons"] = tuple(c["horizons"])
    c["pooled"] = tuple(tuple(p) for p in c.get("pooled") or ())
    base = "ltmle_continuous" if c["estimator"] == "LTMLE" else "sdr_continuous"
    c["family"] = base + "_tablefree"
    fc = G.FitCounts(**c)
    label = {k: v for k, v in r["case"].items() if k not in ("family",)}
    rows.append({"family": fc.family, "folds": fc.folds, "n": fc.n, "jobs": fc.jobs,
                 "draw": G.draw_bytes(fc), "band": G.band_bytes(fc), "G": r["rise"], "P": r["rise"],
                 "source": "ib", "label": json.dumps(label, sort_keys=True), "id": r["id"]})
points = {}
for family in sorted({r["family"] for r in rows}):
    points[family] = []
    for folds in sorted({r["folds"] for r in rows if r["family"] == family}):
        group = [r for r in rows if r["family"] == family and r["folds"] == folds]
        points[family].append([folds, *F.fit(group, folds)])
print("family                      F      w      m  c (MiB)")
for family, pts in points.items():
    for f, w, m, c in pts:
        print(f"{family:26} {f:3} {w:6.3f} {m:6.3f} {c // F.MIB:6d}")
print("\nid                                        predict/rise")
low = 9e9
for r in sorted(rows, key=lambda r: r["id"]):
    ratio = F.MARGIN * F.unmargined(F.share(points[r["family"]], r["folds"]), r) / r["G"]
    low = min(low, ratio)
    print(f"{r['id']:42} {ratio:6.3f}")
print(f"\nlowest predict/rise {low:.3f}")
print(json.dumps(points))
