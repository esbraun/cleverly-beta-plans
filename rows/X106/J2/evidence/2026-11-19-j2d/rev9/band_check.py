"""Rev 11e: the band term against the band cells.  predicted = predicted_bytes (installed constants, jobs 1)
+ BAND, BAND = 2 * block(n) * 8 n when simultaneous; prints predicted / traced peak per cell, band on and off.
Usage: PYTHONPATH=<candidate src> band_check.py band.jsonl [...]"""
import dataclasses, json, os, sys
from cleverly.inference.multiplier import DEFAULT_N_REPLICATES, _block_size
from cleverly.longitudinal import _memory_guard as G
src = open(__file__.rsplit("/", 1)[0] + "/packet10.py").read()
exec(src[src.index("def counts"):src.index("def key")] if "def key" in src else "")
low = {False: 9.0, True: 9.0}
above = []
for path in sys.argv[1:]:
    for line in open(path):
        r = json.loads(line)
        if r["status"] != "ok" or not r.get("counts"):
            print("not ok", r["est"], r["n"], r.get("error")); continue
        c = dataclasses.replace(counts(r), jobs=1)
        reps = DEFAULT_N_REPLICATES  # the estimators' default n_multiplier
        band = 2 * _block_size(c.n, reps) * 8 * c.n if r["sim"] else 0
        if os.environ.get("J2D_BAND_INSIDE"):  # rev 11e amendment: the band inside MARGIN
            band = G.MARGIN * band
        pred = G.predicted_bytes(c) + band
        ratio = pred / r["peak"]; low[r["sim"]] = min(low[r["sim"]], ratio)
        if r["sim"] and ratio > 3.5:
            above.append((c.family, c.n, c.n_times, c.plans, round(r["peak"] / 2**20, 1), round(ratio, 2)))
        print(f"{c.family:28} n {c.n:>6} T {c.n_times} R {c.plans} sim {int(r['sim'])}  peak {r['peak']/2**20:8.1f} MiB  band {band/2**20:6.1f}  ratio {ratio:5.2f}")
if os.environ.get("J2D_BAND_INSIDE"):
    print("band-on cells above 3.5:", [x for x in above])
print("lowest, band off:", round(low[False], 2), " band on:", round(low[True], 2), " floor 1.32:", "pass" if low[True] >= 1.32 else "FAIL")
