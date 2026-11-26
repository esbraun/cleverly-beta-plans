"""X106 D: the band cells under the refitted constants.  The guard's own counts carry the band setting
(``simultaneous``, ``n_multiplier``), so ``predicted_bytes`` includes the band term; prints predicted /
traced peak per cell, band on and off, and the 1.32 floor.
Usage: PYTHONPATH=<candidate src> band_check.py CONSTANTS.json band.jsonl [...]"""
import dataclasses, json, sys

from cleverly.longitudinal import _memory_guard as G

G.CONSTANTS.update(json.load(open(sys.argv[1])))
src = open(__file__.rsplit("/", 1)[0] + "/fit.py").read()
exec(src[src.index("def counts_of"):src.index("def fitted")])
low = {False: 9.0, True: 9.0}
high = {False: 0.0, True: 0.0}
for path in sys.argv[2:]:
    for line in open(path):
        r = json.loads(line)
        if r["family"] != "band":
            continue
        if r["status"] != "ok" or not r.get("counts"):
            print("not ok", r["est"], r["n"], r.get("error")); continue
        c = dataclasses.replace(counts_of(r), jobs=1)
        assert c.simultaneous == bool(r["sim"])
        ratio = G.predicted_bytes(c) / r["peak"]
        low[r["sim"]] = min(low[r["sim"]], ratio); high[r["sim"]] = max(high[r["sim"]], ratio)
        print(f"{c.family:24} n {c.n:>6} T {c.n_times} R {c.plans} sim {int(r['sim'])} in {int(G.in_range(c))}"
              f"  peak {r['peak']/2**20:8.1f} MiB  ratio {ratio:5.2f}")
print("band off: lowest", round(low[False], 2), "highest", round(high[False], 2))
print("band on:  lowest", round(low[True], 2), "highest", round(high[True], 2), " floor 1.32:", "pass" if low[True] >= 1.32 else "FAIL")
