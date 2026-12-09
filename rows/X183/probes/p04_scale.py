"""X183 p04: C6 time and peak memory of every generator at n=1e4 and 1e5 (n_teams 2e3/2e4).

Run: OMP_NUM_THREADS=1 python p04_scale.py > out/p04_scale.txt  (cleverly-tmle 828bb2c7, 4-core box)
Each cell runs in a fresh subprocess so peak RSS is per call.
"""
from __future__ import annotations

import json
import subprocess
import sys

import cleverly.datasets as d

GENS = sorted(k for k in dir(d) if k.startswith("make_")) + ["navigation_data"]
CHILD = r"""
import json, resource, sys, time, warnings
warnings.simplefilter("ignore")
import cleverly.datasets as d
g, n = sys.argv[1], int(sys.argv[2])
arg = {"make_team_readmission": "n_teams", "make_biased_sample": "n_population"}.get(g, "n")
kw = {arg: n}
if g == "make_team_readmission":
    kw["team_size"] = 5
base = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
t = time.perf_counter()
r = getattr(d, g)(seed=1, **kw)
dt = time.perf_counter() - t
peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
print(json.dumps({"s": dt, "rows": len(r[0]), "peak_mb": peak / 1024, "import_mb": base / 1024}))
"""
print(f"{'generator':32s} {'n':>7s} {'rows':>9s} {'sec':>8s} {'peakMB':>8s} {'importMB':>8s}")
for g in GENS:
    for n in ((2_000, 20_000) if g == "make_team_readmission" else (10_000, 100_000)):
        try:
            out = subprocess.run([sys.executable, "-c", CHILD, g, str(n)], capture_output=True,
                                 text=True, timeout=900)
            r = json.loads(out.stdout.strip().splitlines()[-1])
            print(f"{g:32s} {n:7d} {r['rows']:9d} {r['s']:8.2f} {r['peak_mb']:8.0f} {r['import_mb']:8.0f}", flush=True)
        except Exception as e:  # noqa: BLE001
            print(f"{g:32s} {n:7d} FAILED {type(e).__name__}: {str(e)[:100]} {out.stderr[-200:] if 'out' in dir() else ''}", flush=True)
