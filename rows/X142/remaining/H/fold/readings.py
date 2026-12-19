"""Part H readings: predicted_bytes (one job) / traced peak, shipped constants against the refit, on the
width, T-pair and off-shape cells and on the six sealed final cells. Usage: readings.py OUT_DIR SHIPPED.json REFIT.json"""
import dataclasses, glob, json, os, sys
from cleverly.longitudinal import _memory_guard as G
import fit_families
FINAL = {"a-lib-mtp-w60-B93-n2000-rss", "a-lib-sdr_mtp-w100-B40-n500-traced", "a-glm-sdr_mtp-w60-B40-n5000-traced",
         "a-glm-mtp-w60-B40-n5000-rss", "x-sdr_mtp-binned-w100-B93-n5000", "x-mtp-index-w100-B40-R4"}
def counts(r):
    c = dict(r["counts"]); c["horizons"] = tuple(c["horizons"]); c["pooled"] = tuple(tuple(p) for p in c.get("pooled") or ())
    c["family"] = fit_families.family(r)
    return dataclasses.replace(G.FitCounts(**c), jobs=1)
shipped = json.load(open(sys.argv[2])); refit = json.load(open(sys.argv[3]))
def ratio(c, peak, table):
    G.CONSTANTS.clear(); G.CONSTANTS.update(table)
    return G.predicted_bytes(c) / peak
rows = []
for p in sorted(glob.glob(os.path.join(sys.argv[1], "*.jsonl"))):
    cid = os.path.basename(p)[:-6]
    if cid[0] not in "wtx":
        continue
    ok = [json.loads(l) for l in open(p) if l.strip()]
    ok = [r for r in ok if r.get("status") == "ok" and r.get("counts")]
    if not ok:
        continue
    r = ok[-1]; c = counts(r)
    rows.append((cid, c.family, c.n, c.width, c.bins, ratio(c, r["peak"], shipped), ratio(c, r["peak"], {**shipped, **refit}), cid in FINAL))
print("id family n width counted_bins shipped refit")
for row in rows:
    print(f"{row[0]:40} {row[1]:24} {row[2]:>6} {row[3]:>4} {row[4]:>4} {row[5]:6.2f} {row[6]:6.2f}{'  FINAL' if row[7] else ''}")
fit = [r for r in rows if not r[7]]
print(f"\nwidth/T-pair/off-shape fitted cells {len(fit)}: shipped {min(r[5] for r in fit):.2f} to {max(r[5] for r in fit):.2f}; refit {min(r[6] for r in fit):.2f} to {max(r[6] for r in fit):.2f}")
fin = [r for r in rows if r[7]]
print(f"sealed final cells {len(fin)}: shipped {', '.join(f'{r[5]:.2f}' for r in fin)}; refit {', '.join(f'{r[6]:.2f}' for r in fin)}")
