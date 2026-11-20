"""Rev 11e: the band term against the band cells.  predicted = predicted_bytes (installed constants, jobs 1)
+ BAND, BAND = 2 * block(n) * 8 n when simultaneous; prints predicted / traced peak per cell, band on and off.
Usage: PYTHONPATH=<candidate src> band_check.py band.jsonl [...]"""
import dataclasses, json, sys
from cleverly.inference.multiplier import DEFAULT_N_REPLICATES, _block_size
from cleverly.longitudinal import _memory_guard as G
src = open(__file__.rsplit("/", 1)[0] + "/packet10.py").read()
exec(src[src.index("def counts"):src.index("def key")] if "def key" in src else "")
low = {False: 9.0, True: 9.0}
for path in sys.argv[1:]:
    for line in open(path):
        r = json.loads(line)
        if r["status"] != "ok":
            print("not ok", r["est"], r["n"], r.get("error")); continue
        c = dataclasses.replace(counts(r), jobs=1)
        reps = DEFAULT_N_REPLICATES  # the estimators' default n_multiplier
        band = 2 * _block_size(c.n, reps) * 8 * c.n if r["sim"] else 0
        pred = G.predicted_bytes(c) + band
        ratio = pred / r["peak"]; low[r["sim"]] = min(low[r["sim"]], ratio)
        print(f"{c.family:28} n {c.n:>6} T {c.n_times} R {c.plans} sim {int(r['sim'])}  peak {r['peak']/2**20:8.1f} MiB  band {band/2**20:6.1f}  ratio {ratio:5.2f}")
print("lowest, band off:", round(low[False], 2), " band on:", round(low[True], 2), " floor 1.32:", "pass" if low[True] >= 1.32 else "FAIL")
